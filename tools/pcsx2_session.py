#!/usr/bin/env python3
"""pcsx2_session.py — drive the ORIGINAL game in the MCP-enabled PCSX2 frame by frame.

Emulator (2026-10-09, the user's decision to retire PCSX2 v2.6.3): the
command line and open_original() default to the agent-debug fork
(ForkSession, docs/PCSX2_FORK.md) with the states of
build/startup-reference/fork-states/manifest.json; `--emulator legacy` (or
EXTERMINATION_PCSX2=legacy) keeps the v2.6.3 app described below until it is
retired.  OriginalSession itself stays the v2.6.3 session.

Since 2026-12-06 the fork is the general one, pcsx2-agent (its MIT client
`pcsx2dbg` at <PCSX2_AGENT_REPO>/agent/python).  Where it is and how it is
launched are SETTINGS, each an environment variable with a project default
(the block "Settings" below; every tool takes them from here):

  PCSX2_AGENT_REPO      ~/Developer/pcsx2-agent (the client: <repo>/agent/python)
  PCSX2_AGENT_APP       <repo>/build-x64/pcsx2-qt/PCSX2.app (agent-debug; the old-base
                        build <repo>/build-x64-base-v2.9.114/pcsx2-qt/PCSX2.app loads the
                        states made by the earlier fork, save version 0x9A59....)
  PCSX2_AGENT_BIOS_DIR  build/startup-reference/portable-data/bios
  PCSX2_AGENT_INI       build/startup-reference/inis/PCSX2.ini (the base ini of every
                        existing capture; the general fork has no default of its own)
  PCSX2_AGENT_ISO       Extermination-rebuilt.iso (DEFAULT_ISO)
  PCSX2_AGENT_PROFILE   config/pcsx2-agent-profile.json
  PCSX2_AGENT_KEEP      ~/Library/Application Support/pcsx2-agent/extermination/keep
                        (what the emulator writes; outside ~/Documents and every repo)
  PCSX2_AGENT_LOCK      ALWAYS build/.pcsx2.lock (one project, one run lock)
  PCSX2_AGENT_PROTECTED this repo's and the port's never-delete folders (appended to)
  PCSX2_AGENT_OWNER_LABEL  the caller label of sessions and locks (default: script name)
  EXTERMINATION_PROBE_BLOCKS  "split" (default: every launch keeps the earlier fork's
                        timing, timing models 1 and 2) or "whole" (model 3)

fork_environment() exports them under the client's names before `pcsx2dbg` is
imported (the client reads its defaults at import time).

Lockstep evidence for the native port: load one of the user's own save states,
advance exactly one main-loop frame at a time with a chosen pad state, read EE
memory between frames, and snapshot the full machine (eeMemory, GS, scratchpad
and the save state's embedded screenshot) at chosen frames.

Mechanism (no emulator rebuild needed):
  * frame boundary = a breakpoint at the main-loop top 0x001AAF28 (FINDINGS
    "ENGINE FRAME ANATOMY", step A). One resume -> the next hit = one frame;
    the main-loop counter 0x70003B64 advances by exactly one.
  * input = DebugServer pad_set (libpad mask order, applied at vsync above
    SIO2). Measured latency: a pad state set before step N first appears in
    the game's processed pad block (0x810E70) after step N+2. Save state 03
    still has player movement locked; state 04 accepts stick movement.
  * memory = Pine IPC reads; snapshots = Pine save to a FREE slot, then the
    zstd entries are extracted and the slot file is moved into the output
    directory so the user's existing save-state slots are never overwritten.

The emulator runs HIDDEN by default (launched with `open -g -j`, then kept
hidden through System Events while it boots) so automated captures never put
a window in front of the user; pass visible=True (or --visible) to watch.

Everything read or written here is derived from the user's own disc and stays
in gitignored build/ output. The source save state is hashed before and after
to prove it was not modified.

Example:
    from pcsx2_session import OriginalSession, PAD
    with OriginalSession('build/startup-reference/portable-data/sstates/'
                         'SCUS-97112 (0AE679AF).03.p2s') as s:
        s.step(30, ly=0x00)                      # hold left stick up 30 frames
        pos = s.read_f32(0x810350, 3)
        s.snapshot('build/s87/walk30')
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def extract_zstd_entry(*args, **kwargs):
    """parse_pcsx2_state.extract_zstd_entry, imported when first called: that module needs
    the `zstandard` package (the decomp's .venv has it), and tools that only want this
    module's settings or the fork's table readers (the port's comparers under the system
    python) must be able to import it without."""
    from parse_pcsx2_state import extract_zstd_entry as fn  # noqa: PLC0415
    return fn(*args, **kwargs)


REFERENCE = ROOT / "build/startup-reference"
DEFAULT_EMULATOR = REFERENCE / "PCSX2.app/Contents/MacOS/PCSX2"
ELF = ROOT / "config/SCUS_971.12"
SSTATES = REFERENCE / "portable-data/sstates"
SERIAL = "SCUS-97112 (0AE679AF)"
LOOP_TOP = 0x001AAF28


# -- Settings: where the emulator is and how it is launched (module docstring) ------------
def _setting(name: str, default: Path) -> Path:
    v = os.environ.get(name)
    return Path(v).expanduser() if v else Path(default)


PORT_ROOT = ROOT.parent / "extermination-recomp"
DEFAULT_ISO = _setting("PCSX2_AGENT_ISO", ROOT / "Extermination-rebuilt.iso")
FORK_REPO = _setting("PCSX2_AGENT_REPO", Path.home() / "Developer/pcsx2-agent")
FORK_APP = _setting("PCSX2_AGENT_APP", FORK_REPO / "build-x64/pcsx2-qt/PCSX2.app")
FORK_PY = FORK_REPO / "agent/python"
FORK_BIOS_DIR = _setting("PCSX2_AGENT_BIOS_DIR", REFERENCE / "portable-data/bios")
FORK_INI = _setting("PCSX2_AGENT_INI", REFERENCE / "inis/PCSX2.ini")
FORK_PROFILE = _setting("PCSX2_AGENT_PROFILE", ROOT / "config/pcsx2-agent-profile.json")
FORK_KEEP = _setting("PCSX2_AGENT_KEEP",
                     Path.home() / "Library/Application Support/pcsx2-agent/extermination/keep")
RUN_LOCK = ROOT / "build/.pcsx2.lock"
# ForkSession's scratch base (disposable: the emulator's data folder, BIOS copies, ISO
# clone); a "pcsx2-agent*" folder in the temp dir, which `pcsx2dbg.sessions list` scans.
SCRATCH_BASE = Path(os.environ.get("TMPDIR", "/tmp")) / "pcsx2-agent-session"
# Never-delete folders (CLAUDE.md "Temporary artifacts"): the fork's tools never use
# them as scratch or keep root and never delete from them.
PROTECTED = [ROOT / "build" / d for d in ("startup-reference", "fork_refs", "human_play", "guided_play",
                                         "drive_replay_guided", "drive_replay_takes")] \
    + [PORT_ROOT / "build" / d for d in ("beat_rands", "start_saves", "boss_fight")]
# Probe block shape of every launch (fork 0.8.0+; timing models in fork_timing below).
# "split" keeps the earlier fork's timing, under which every existing recording was made.
PROBE_BLOCKS = os.environ.get("EXTERMINATION_PROBE_BLOCKS", "split").strip().lower()
if PROBE_BLOCKS not in ("split", "whole"):
    raise ValueError(f'EXTERMINATION_PROBE_BLOCKS: "split" or "whole", not {PROBE_BLOCKS!r}')
FORK_SERVER_NAME = "pcsx2-agentdebug"    # `hello.server` of the general fork's DebugServer
EMULATOR_PROCESS = "PCSX2"               # the emulator's process name (pgrep -x)


def _protected_now() -> list[Path]:
    out = list(PROTECTED)
    pb = PORT_ROOT / "build"
    if pb.is_dir():                           # build/drive_replay*, build/rand_replay*
        out += sorted(p for p in pb.iterdir() if p.is_dir() and p.name.startswith(("drive_replay", "rand_replay")))
    return out


def _checked_keep_root(keep: Path) -> Path:
    """The keep root, refused under ~/Documents (macOS asks before an app may open files
    there, and a hidden emulator blocks on that question) and inside this repo or the port."""
    keep = Path(keep).expanduser()
    real = keep.resolve()
    for bad in ((Path.home() / "Documents").resolve(), ROOT.resolve(), PORT_ROOT.resolve()):
        if real == bad or bad in real.parents:
            raise ValueError(f"PCSX2_AGENT_KEEP must be outside {bad}: {keep}")
    return keep


_lock_warned = False


def fork_environment() -> dict[str, str]:
    """Export the settings under the names the fork's client reads, and return them.
    The client takes its defaults (lock, app, BIOS, ini, keep root) from the environment
    when it is IMPORTED, and its command-line helpers (`python3 -m pcsx2dbg.sessions`)
    read the same names, so this runs before every import of `pcsx2dbg`.
    PCSX2_AGENT_LOCK is always the project's lock (a warning names a value it replaced)."""
    global _lock_warned
    was = os.environ.get("PCSX2_AGENT_LOCK")
    if was and Path(was).expanduser() != RUN_LOCK and not _lock_warned:
        _lock_warned = True
        print(f"pcsx2_session: PCSX2_AGENT_LOCK was {was}; using the project's run lock {RUN_LOCK}",
              file=sys.stderr)
    prot = [str(p) for p in _protected_now()]
    for x in os.environ.get("PCSX2_AGENT_PROTECTED", "").split(os.pathsep):
        if x and x not in prot:
            prot.append(x)
    out = {"PCSX2_AGENT_LOCK": str(RUN_LOCK), "PCSX2_AGENT_APP": str(FORK_APP),
           "PCSX2_AGENT_BIOS_DIR": str(FORK_BIOS_DIR), "PCSX2_AGENT_INI": str(FORK_INI),
           "PCSX2_AGENT_PROFILE": str(FORK_PROFILE), "PCSX2_AGENT_KEEP": str(_checked_keep_root(FORK_KEEP)),
           "PCSX2_AGENT_PROTECTED": os.pathsep.join(prot)}
    os.environ.update(out)
    return out


def fork_python() -> Path:
    """Export the settings (fork_environment) and put the fork's client folder on
    sys.path; returns the folder.  Every tool that imports `pcsx2dbg` calls this first."""
    fork_environment()
    if str(FORK_PY) not in sys.path:
        sys.path.insert(0, str(FORK_PY))
    return FORK_PY


fork_python()
from pcsx2dbg.client import Client  # noqa: E402  (the fork's MIT client; GuardedClient below)


def fork_launch_defaults() -> dict:
    """The LaunchConfig fields every launch of this project passes: the emulator, the
    BIOS folder, the base ini (the general fork has no built-in BIOS folder or ini) and
    the probe block shape.  A tool that builds its own LaunchConfig starts from these:
    `LaunchConfig(**fork_launch_defaults(), iso=..., ...)`."""
    return {"app": FORK_APP, "bios_dir": FORK_BIOS_DIR, "ini": FORK_INI,
            "split_probe_blocks": PROBE_BLOCKS == "split"}


def emulator_running() -> bool:
    """Whether any PCSX2 emulator process exists (any build: `pgrep -x PCSX2`)."""
    return subprocess.run(["pgrep", "-x", EMULATOR_PROCESS], capture_output=True).returncode == 0


def fork_head() -> str | None:
    """The fork checkout's git HEAD (for capture provenance), or None."""
    r = subprocess.run(["git", "-C", str(FORK_REPO), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or None


def check_fork_server(hello: dict) -> dict | None:
    """Refuse a DebugServer that is not the general fork's (`hello.server`), or one this
    client cannot drive (the client's compatibility() rule).  Returns that rule's dict."""
    name = hello.get("server")
    if name is not None and name != FORK_SERVER_NAME:
        raise RuntimeError(f"the DebugServer calls itself {name!r}, not {FORK_SERVER_NAME!r}: "
                           f"PCSX2_AGENT_APP ({FORK_APP}) is not a pcsx2-agent build")
    from pcsx2dbg.client import compatibility
    vers = compatibility(hello.get("server_version"))
    if not vers.get("compatible", True):
        raise RuntimeError(f"the client at {FORK_PY} cannot drive this emulator build: {vers.get('note')}")
    return vers


# Timing models (fork 0.8.0, its agent/docs/DETERMINISM.md): how the engine shapes
# compiled blocks, which decides emulated timing to the cycle.
#   1  upstream blocks: the fork states, fork_refs, guided takes g01..g46, the user's takes
#   2  canonical blocks, an armed stop probe (the tick PC) SPLITS its block: guided g47..g80
#   3  canonical blocks, WHOLE probe blocks: the engine's default since 0.8.0
# A recording replays exactly only under the model that made it.
PROBE_BLOCKS_OF_MODEL = {1: "split", 2: "split", 3: "whole"}


def fork_timing(hello: dict) -> dict:
    """{"timing_model", "probe_blocks", "engine"} of an instance, from its whole `hello`."""
    emu = hello.get("emulator") or {}
    blocks = emu.get("probe_blocks") if emu.get("probe_blocks") in ("whole", "split") else "split"
    model = emu.get("timing_model")
    if not isinstance(model, int) or isinstance(model, bool):
        model = 1 if not emu.get("canonical_blocks", True) else (3 if blocks == "whole" else 2)
    return {"timing_model": model, "probe_blocks": blocks, "engine": hello.get("server_version")}


def fork_config(hello: dict) -> dict | None:
    """{"fingerprint", "reference"} of the emulation-affecting configuration an instance
    runs under (fork 0.10.0+), or None when the engine reports none."""
    emu = hello.get("emulator") or {}
    fp = emu.get("config_fingerprint")
    if not fp:
        return None
    ref = emu.get("reference_config")
    return {"fingerprint": str(fp), "reference": ref if isinstance(ref, bool) else None}


def probe_blocks_for(meta: dict | None) -> str:
    """The probe block shape to replay a recording with, from its own metadata
    (meta["timing"]); "split" when it does not say (made before this migration)."""
    timing = (meta or {}).get("timing")
    if isinstance(timing, dict):
        if timing.get("probe_blocks") in ("whole", "split"):
            return timing["probe_blocks"]
        if timing.get("timing_model") in PROBE_BLOCKS_OF_MODEL:
            return PROBE_BLOCKS_OF_MODEL[timing["timing_model"]]
    return "split"


def fork_identity(hello: dict, app: Path | None = None) -> dict:
    """What every recording made on an instance stores about it (new metadata keys):
    timing model, probe blocks, engine version, save version, configuration fingerprint
    and whether it is the fork's reference configuration, the emulator build."""
    emu = hello.get("emulator") or {}
    return {"timing": fork_timing(hello), "config": fork_config(hello),
            "engine": hello.get("server_version"), "build_save_version": emu.get("save_version"),
            "app": str(app or FORK_APP)}


# The save-state version of each emulator build this project has launched, so a state
# that cannot load is refused BEFORE a launch: {"<binary>|<size>|<mtime_ns>": "0x9a5d0000"}.
_BUILD_VERSIONS = FORK_KEEP.parent / "build_save_versions.json"


def _build_key(app: Path) -> str | None:
    binary = Path(app) / "Contents/MacOS/PCSX2" if Path(app).suffix == ".app" else Path(app)
    try:
        st = binary.stat()
    except OSError:
        return None
    return f"{binary.resolve()}|{st.st_size}|{st.st_mtime_ns}"


def build_save_version(app: Path) -> str | None:
    """The save version a build reported when this project last launched it, or None."""
    key = _build_key(app)
    try:
        return json.loads(_BUILD_VERSIONS.read_text()).get(key) if key else None
    except (OSError, ValueError):
        return None


def remember_build_save_version(app: Path, version: str | None) -> None:
    key = _build_key(app)
    if not key or not isinstance(version, str):
        return
    try:
        d = json.loads(_BUILD_VERSIONS.read_text())
    except (OSError, ValueError):
        d = {}
    if d.get(key) != version:
        d[key] = version
        _BUILD_VERSIONS.parent.mkdir(parents=True, exist_ok=True)
        _BUILD_VERSIONS.write_text(json.dumps(d, indent=1) + "\n")


def recorded_path(value: str | Path) -> Path:
    """A path a recording stored (a take's start.json `state` / `state_abs`, a trace's
    `source_state`): relative = under this repository; absolute = as it is when it exists,
    else the same path under this repository's build/ (a recording made before the
    repository moved names its old location; the recordings are never rewritten)."""
    p = Path(value)
    if not p.is_absolute():
        return ROOT / p
    if p.exists() or "build" not in p.parts:
        return p
    here = ROOT.joinpath(*p.parts[p.parts.index("build"):])
    if here.exists():
        return here
    # a regenerated tree that took the old tree's name once the old copy was removed
    plain = ROOT.joinpath(*[part[:-len("_agent")] if part.endswith("_agent") else part
                            for part in p.parts[p.parts.index("build"):]])
    return plain if plain.exists() else p


def state_info_version(state: Path) -> str | None:
    """The save version of exactly this file (no twin lookup)."""
    from pcsx2dbg.states import state_info
    return state_info(Path(state)).get("save_version")


def state_save_version(state: Path) -> str | None:
    """A state file's save version ("0x9a590000"), read with the fork's client."""
    from pcsx2dbg.states import state_info
    return state_info(recorded_state(state)).get("save_version")


def state_version_error(state: Path, state_ver: str | None, build_ver: str | None, app: Path) -> str | None:
    """None when the state loads in the build, else the message to raise."""
    if not state_ver or not build_ver or int(state_ver, 16) == int(build_ver, 16):
        return None
    old_base = FORK_REPO / "build-x64-base-v2.9.114/pcsx2-qt/PCSX2.app"
    return (f"{state} has save version {state_ver}; the emulator {app} loads only {build_ver}. "
            f"To load states made by the earlier fork, run with PCSX2_AGENT_APP={old_base} "
            "(the old-base build of the same fork), or make the state again on this build.")


def collect(root: Path, name: str, dst: Path) -> Path:
    """Move a file the emulator wrote (`root / name`, root = the instance's write root
    under the keep root) to `dst`, with a state's provenance side file (`<name>.json`,
    fork 0.10.0+) beside it.  Moved, not copied: a write root left empty at close lets
    the fork's launcher drop the keep folder, which no tool deletes otherwise."""
    src = Path(root) / name
    dst = Path(dst)
    shutil.move(str(src), dst)
    side = src.with_name(src.name + ".json")
    if name.endswith(".p2s") and side.exists():
        shutil.move(str(side), dst.with_name(dst.name + ".json"))
    return dst


def check_state_loads(state: Path, app: Path | None = None, hello: dict | None = None) -> str | None:
    """Raise RuntimeError when `state` cannot load in the build `app` (default FORK_APP):
    by the build's own `hello` when given (and remembered), else by the version this
    project saw the same build report before (None = not known yet: let it launch).
    Returns the state's save version."""
    app = Path(app or FORK_APP)
    ver = state_save_version(Path(state))
    if hello is not None:
        build = (hello.get("emulator") or {}).get("save_version")
        remember_build_save_version(app, build)
    else:
        build = build_save_version(app)
    why = state_version_error(Path(state), ver, build if isinstance(build, str) else None, app)
    if why:
        raise RuntimeError(why)
    return ver


FORK_STATES = REFERENCE / "fork-states"
FORK_MANIFEST = FORK_STATES / "manifest.json"
# Parallel lanes (tools/route_lanes.py).  The fork guide allows several
# instances under one run lock: a parent process holds the lock and starts
# workers with EXTERMINATION_FORK_LANE=k (1..40) and
# EXTERMINATION_FORK_LOCK_HELD=<the lock path>.  A lane's ForkSessions then
# neither take the lock nor wait for other emulators to exit (the other lanes
# are the parent's own), and launch on their own DebugServer port and PINE
# slot, so lanes never share a socket.
_lane_env = os.environ.get("EXTERMINATION_FORK_LANE")
FORK_LANE = int(_lane_env) if _lane_env else None
LANE_PORT_BASE, LANE_PINE_BASE = 21612, 28200
# Diagnostics only: EXTERMINATION_FORK_RENDERER=<n> changes ForkSession's
# default renderer (13 Software; 11 Null).  Captures keep 13: only it keeps
# rendered pixels in GS memory, and states saved under Null lack them.
# ForkSession's default for VU1-on-its-own-thread: None = the capture ini's value
# (on); env EXTERMINATION_FORK_MTVU=0/1 or route_capture --fork-mtvu overrides it.
_mtvu_env = os.environ.get("EXTERMINATION_FORK_MTVU")
FORK_MTVU = None if _mtvu_env in (None, "", "ini") else _mtvu_env.lower() in ("1", "true", "on")


def fork_sessions():
    """The fork's ownership module (pcsx2dbg.sessions, MIT): owner records, the
    owned run lock, list / stop / reap.  Never stop what you did not start."""
    fork_python()
    from pcsx2dbg import sessions
    return sessions


def owner_label(default: str = "pcsx2_session") -> str:
    """The caller label recorded with every session and lock this process takes:
    $PCSX2_AGENT_OWNER_LABEL, else the running script's name."""
    v = os.environ.get("PCSX2_AGENT_OWNER_LABEL")
    if v:
        return v
    return Path(sys.argv[0]).name if sys.argv and sys.argv[0] else default


def take_run_lock(lock: Path = RUN_LOCK, wait_s: float = 3600.0, label: str | None = None, poll: float = 2.0):
    """The run lock with an owner (mkdir + owner.json); returns the RunLock,
    whose release() refuses to remove a lock this process does not hold."""
    return fork_sessions().RunLock(Path(lock), label or owner_label()).acquire(wait_s, poll)


def fork_manifest() -> dict:
    if not FORK_MANIFEST.exists():
        raise FileNotFoundError(f"no fork-state manifest at {FORK_MANIFEST} "
                                "(regenerate with tools/fork_states.py)")
    return json.loads(FORK_MANIFEST.read_text())


# Which emulator the tools use when none is named: "fork" (the agent-debug fork,
# the default since 2026-10-09, the user's decision to retire v2.6.3) or
# "legacy" (the v2.6.3 app in build/startup-reference, until the lead retires it).
DEFAULT_BACKEND = os.environ.get("EXTERMINATION_PCSX2", "fork")

# Fork-state generations (docs/PCSX2_FORK.md "Phase-locked states"):
#   "base"  - the first regeneration (decomp 640fac0): same game points as the
#             v2.6.3 states, but the frame index / field phase is whatever the
#             fork's boot happened to give;
#   "phase" - the phase-locked chain: the same game points AND the same frame
#             index D_00810E80 and field D_00810E88 as the v2.6.3 states, so
#             a capture lands on the same drawing buffer and half line.
# Keys of the phase generation are "phase/<base key>" in the same manifest.
GENERATIONS = ("base", "phase")


def fork_state(name: str | Path, generation: str | None = None) -> Path:
    """The fork-saved state that replaces a v2.6.3 one.  `name` is a manifest
    key ("slot04_first_control", "route/14_roger_encounter"), an alias
    ("04", "slot04", "14_roger_encounter") or the old state's path (a user slot
    file or a build/s87/... beat snapshot).  An existing path that is not a
    v2.6.3 state the manifest knows is returned unchanged.

    generation: "base", "phase" or None = the manifest's "default_generation"
    (absent = "base").  "phase" resolves "phase/<key>" and raises if the
    phase-locked chain has no such state (a silent fallback would give a
    capture the wrong buffer); keys the manifest lists in "phase_free" (the
    title, which no capture pairs by phase) fall back to the base state."""
    m = fork_manifest()
    states, aliases = m["states"], m.get("aliases", {})
    generation = generation or m.get("default_generation", "base")
    if generation not in GENERATIONS:
        raise ValueError(f"generation {generation!r} not in {GENERATIONS}")
    key = str(name)
    p = Path(key)
    if p.suffix == ".p2s":
        rp = recorded_path(p).resolve()
        for k, v in states.items():
            old = v.get("old")
            if old and (ROOT / old).resolve() == rp and not k.startswith("phase/"):
                key = k
                break
        else:
            if rp.exists() or regenerated_twin(rp) is not None:
                return recorded_state(rp)
            raise KeyError(f"{name}: not a state the fork manifest replaces")
    if key.startswith("phase/"):
        generation, key = "phase", key[len("phase/"):]
    key = aliases.get(key, key)
    if generation == "phase":
        if "phase/" + key in states:
            key = "phase/" + key
        elif key not in m.get("phase_free", []):
            raise KeyError(f"{name}: no phase-locked state 'phase/{key}' in {FORK_MANIFEST} "
                           "(tools/fork_states.py boot --phase-lock, or generation='base')")
    if key not in states:
        raise KeyError(f"{name}: not in {FORK_MANIFEST} (keys: {', '.join(sorted(states))})")
    path = recorded_state((FORK_STATES / states[key]["file"]).resolve())
    if not path.exists():
        raise FileNotFoundError(path)
    return path


# Where each recorded tree was regenerated on another emulator base (docs/PCSX2_FORK.md "What
# was regenerated"): the same relative path under the twin tree.
REGENERATED_TREES = (
    (FORK_STATES / "phase/beats", ROOT / "build/fork_refs_agent"),   # hard links of build/fork_refs
    (FORK_STATES, REFERENCE / "agent-states"),
    (ROOT / "build/fork_refs", ROOT / "build/fork_refs_agent"),
    (ROOT / "build/guided_play", ROOT / "build/guided_play_agent"),
)


def regenerated_twin(state: Path) -> Path | None:
    """The state another emulator base regenerated for `state`, when one exists and its
    sidecar (regen.json beside it) says the regenerated machine is identical; else None."""
    state = Path(state).resolve()
    for old, new in REGENERATED_TREES:
        if old.resolve() in state.parents:
            twin = new / state.relative_to(old.resolve())
            try:
                ok = json.loads((twin.parent / "regen.json").read_text()).get("identical") is True
            except (OSError, ValueError):
                ok = False
            return twin if ok and twin.exists() else None
    return None


PREFER_REGENERATED = os.environ.get("EXTERMINATION_PREFER_REGENERATED") == "1"


def recorded_state(state: str | Path) -> Path:
    """The file to READ for a recorded state path (memory extracted from it, its version,
    its digest): the path itself while it exists; its identical regenerated twin once the
    other base's file is gone (the end state after the emulator move: one copy), or always
    with EXTERMINATION_PREFER_REGENERATED=1 (the proof run before the old copy is removed).
    A path with neither comes back unchanged, for the caller's own error."""
    p = recorded_path(state)
    if p.exists() and not PREFER_REGENERATED:
        return p
    twin = regenerated_twin(p)
    return twin if twin is not None else p


def state_for_build(state: Path, app: Path | None = None) -> Path:
    """`state`, or its regenerated twin when `state` was saved by another emulator base than
    the build `app` (default FORK_APP) and an identical twin for this build exists.  Without
    a known build version, or without a twin, `state` itself (check_state_loads then says
    why it cannot load)."""
    app = Path(app or FORK_APP)
    if not Path(state).exists():
        return recorded_state(state)
    build = build_save_version(app)
    ver = state_info_version(state)
    if not ver or not isinstance(build, str) or int(ver, 16) == int(build, 16):
        return Path(state)
    twin = regenerated_twin(state)
    if twin is not None and (state_info_version(twin) or "").lower() == build.lower():
        print(f"pcsx2_session: {state} is another base's state; loading its identical "
              f"regenerated twin {twin}", file=sys.stderr, flush=True)
        return twin
    return Path(state)


def resolve_state(state: str | Path, backend: str | None = None, generation: str | None = None) -> Path:
    """A state argument for either backend: on the fork, a manifest key, alias
    or old path through fork_state(); on the legacy app, a 2-digit user slot
    ("04") or a path."""
    backend = backend or DEFAULT_BACKEND
    if backend == "fork":
        return fork_state(state, generation)
    s = str(state)
    if len(s) == 2 and s.isdigit():
        return SSTATES / f"{SERIAL}.{s}.p2s"
    return Path(s)


def open_original(state: str | Path | None, backend: str | None = None, generation: str | None = None,
                  **kw) -> "OriginalSession":
    """An un-entered session on the default backend (`with open_original("04") as s:`).
    backend "fork" -> ForkSession (state resolved through the fork manifest;
    None = a cold boot), "legacy" -> OriginalSession on the v2.6.3 app."""
    backend = backend or DEFAULT_BACKEND
    if backend == "fork":
        return ForkSession(resolve_state(state, "fork", generation) if state is not None else None, **kw)
    if backend != "legacy":
        raise ValueError(f"backend {backend!r}: 'fork' or 'legacy'")
    return OriginalSession(resolve_state(state, "legacy"), **kw)


# The game's frame and field phase (docs/PCSX2_FORK_GS_DIFF.md section 5):
# D_00810E80 flips once per main-loop iteration and picks the drawing buffer
# (it equals the main-loop counter's parity in every capture so far);
# D_00810E88 is CSR FIELD sampled by the vsync handler and picks the half-line
# draw offset; 0x00810E90 is the game's vsync counter.
FRAME_INDEX = 0x00810E80
FIELD = 0x00810E88


def read_phase(s: "OriginalSession") -> dict:
    """The frame index, field, game vsync counter and main-loop counter now."""
    b = s.read(FRAME_INDEX, 0x14)
    return {"frame_index": b[0], "field": b[8], "vsync": struct.unpack_from("<I", b, 0x10)[0],
            "counter": s.u32(FRAME_COUNTER)}
FRAME_COUNTER = 0x70003B64
VSYNC_COUNTER = 0x00810E90

# libpad mask bits (DebugServer.cpp)
PAD = {
    "SELECT": 0x0001, "L3": 0x0002, "R3": 0x0004, "START": 0x0008,
    "UP": 0x0010, "RIGHT": 0x0020, "DOWN": 0x0040, "LEFT": 0x0080,
    "L2": 0x0100, "R2": 0x0200, "L1": 0x0400, "R1": 0x0800,
    "TRIANGLE": 0x1000, "CIRCLE": 0x2000, "CROSS": 0x4000, "SQUARE": 0x8000,
}


def _pad_equal(now: dict, hold: dict) -> bool:
    """step_ticks' `pad.now` against a hold (buttons may come back as a hex string)."""
    def num(v):
        return int(v, 0) if isinstance(v, str) else v
    return all(num(now.get(k)) == num(hold.get(k)) for k in ("buttons", "lx", "ly", "rx", "ry") if k in now)


class TransportError(BaseException):
    """A host or socket failure (timeout, reset, a reply that never came), never a game
    condition.  A BaseException on purpose: a beat's `except TimeoutError`, `except
    RuntimeError` or `except Exception` ("not reached", "try the next candidate") never
    swallows it, so it ends the try (record_guided_run.record_try records it) instead of
    being read as the game's answer.  GUIDED-19 saw replays differ at load average 22-30;
    docs/PIPELINE_PERF.md section 8."""


class DebugServer:
    def __init__(self, port: int = 21512):
        self.port = port

    def call(self, cmd: dict) -> dict:
        try:
            with socket.create_connection(("127.0.0.1", self.port), timeout=5) as s:
                s.sendall((json.dumps(cmd) + "\n").encode())
                data = b""
                while b"\n" not in data:
                    chunk = s.recv(65536)
                    if not chunk:
                        raise EOFError("DebugServer closed the connection")
                    data += chunk
        except (TimeoutError, OSError, EOFError) as e:
            raise TransportError(f"DebugServer {cmd.get('cmd')}: {type(e).__name__}: {e}") from None
        response = json.loads(data.split(b"\n")[0])
        if not response.get("ok"):
            raise RuntimeError(response)
        return response


# Commands that leave emulated memory as it is (everything else drops the prefetch cache).
NO_MEMORY_EFFECT = frozenset({
    "state", "hello", "hash_regions", "mem_read", "input_status", "gs_field", "state_save",
    "checkpoint_save", "checkpoint_list", "probe_list", "read_registers", "pad_set", "pad_press",
    "input_log", "table_add", "table_remove", "table_list", "set_tick_pc", "status"})


class GuardedClient(Client):
    """The DebugServer client with the driver's rules: a timeout or a dropped connection is
    a TransportError (the late reply of a timed-out request is never read as the next
    answer: the socket is closed, the next call reconnects), and `before(cmd)` runs first
    (the session flushes a pending pad and drops its prefetch cache there)."""

    def __init__(self, port: int, before=None):
        super().__init__(port)
        self.before = before

    def request(self, obj, timeout=None):
        if self.before is not None:
            self.before(obj.get("cmd") if isinstance(obj, dict) else None)
        try:
            return super().request(obj, timeout)
        except (TimeoutError, OSError, EOFError) as e:
            self.close()
            raise TransportError(f"DebugServer {obj.get('cmd')}: {type(e).__name__}: {e}") from None


class Pine:
    def __init__(self, path: str | Path | None = None, timeout: float = 5.0):
        self.path = str(path or Path(os.environ["TMPDIR"]) / "pcsx2.sock")
        self.timeout = timeout
        self.s = None
        self._open()

    def _open(self) -> None:
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        s.settimeout(self.timeout)
        s.connect(self.path)
        self.s = s

    def _recv(self, n: int) -> bytes:
        b = b""
        while len(b) < n:
            v = self.s.recv(n - len(b))
            if not v:
                raise EOFError("Pine closed")
            b += v
        return b

    def request(self, body: bytes) -> bytes:
        try:
            self.s.sendall(struct.pack("<I", len(body) + 4) + body)
            n = struct.unpack("<I", self._recv(4))[0]
            data = self._recv(n - 4)
        except (TimeoutError, OSError, EOFError) as e:
            # The reply may still arrive: it must never be read as the next request's answer.
            # A fresh socket (the late reply goes to the old one); this request fails.
            try:
                self.s.close()
            except OSError:
                pass
            try:
                self._open()
            except OSError:
                pass
            raise TransportError(f"Pine {body[:5].hex()}: {type(e).__name__}: {e}") from None
        if data[0]:
            raise RuntimeError(f"Pine rejected {body[:5].hex()}")
        return data[1:]

    def read(self, address: int, size: int) -> bytes:
        if size % 4 or address % 4:
            raise ValueError("Pine reads are 32-bit aligned")
        out = bytearray()
        for base in range(0, size, 0x4000):  # keep individual requests small
            n = min(0x4000, size - base)
            out += self.request(b"".join(struct.pack("<BI", 2, address + base + i)
                                         for i in range(0, n, 4)))
        return bytes(out)

    def save(self, slot: int) -> None:
        self.request(bytes((9, slot)))


COUNTER_BODY = struct.pack("<BI", 2, 0x70003B64)    # FRAME_COUNTER: read at every stop


class PrefetchPine(Pine):
    """Pine whose repeated word-read requests are answered from the reads of the last
    `step_ticks`.  The bodies requested between two steps (the sampler's, the monitor's:
    the same bytes every tick) are read inside the next step at its stop, in the same
    request; while the VM stays parked a request with an identical body is served from
    that data.  Any other command drops the cache (GuardedClient `before`), so a hit is
    always what a live read would return.  EXTERMINATION_READ_CHECK=1 reads live too and
    raises on any difference (the proof of equivalence)."""

    MAX_WORDS = 20000
    GAP = int(os.environ.get("EXTERMINATION_PREFETCH_GAP", "256"))

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.cache: dict[bytes, bytes] = {}
        self.seen: dict[bytes, None] = {}
        self._plans: dict[tuple, tuple] = {}
        self._key: tuple = ()
        self.check = os.environ.get("EXTERMINATION_READ_CHECK") == "1"
        # the counter always; the sampler's and monitor's bodies only with EXTERMINATION_PREFETCH=all
        # (measured 2026-11-16: reading ~1000 scattered words in the step costs more than the 4 PINE
        # round trips it saves; docs/PIPELINE_PERF.md section 8)
        self.prefetch_all = os.environ.get("EXTERMINATION_PREFETCH", "counter") == "all"
        self.hits = self.misses = 0

    @staticmethod
    def addrs(body: bytes) -> list[int] | None:
        if len(body) % 5:
            return None
        out = []
        for i in range(0, len(body), 5):
            if body[i] != 2:
                return None
            out.append(struct.unpack_from("<I", body, i + 1)[0])
        return out

    def invalidate(self) -> None:
        self.cache = {}

    def request(self, body: bytes) -> bytes:
        hit = self.cache.get(body)
        if hit is not None:
            self.hits += 1
            if self.check:
                live = super().request(body)
                if live != hit:
                    raise RuntimeError("prefetch cache differs from a live Pine read")
        else:
            self.misses += 1
            hit = super().request(body)
        if body == COUNTER_BODY or (self.prefetch_all and len(body) >= 40):
            self.seen[body] = None
            if len(self.seen) > 8:
                self.seen.pop(next(iter(self.seen)))
        return hit

    def _compile(self, bodies: tuple):
        """(runs, assembly) for a set of bodies, built once: runs = the (addr, len) reads, assembly
        = per body the (run index, offset, length) slices that rebuild its answer."""
        words: set[int] = set()
        parsed = {}
        for body in bodies:
            a = self.addrs(body)
            if a is not None:
                parsed[body] = a
                words.update(a)
        if len(words) > self.MAX_WORDS:
            return [], {}
        runs: list[list[int]] = []
        for a in sorted(words):
            if runs and a - (runs[-1][0] + runs[-1][1]) <= self.GAP:     # read a small gap too: fewer, longer runs
                runs[-1][1] = a + 4 - runs[-1][0]
            else:
                runs.append([a, 4])
        starts = [r[0] for r in runs]
        import bisect
        assembly = {}
        for body, a in parsed.items():
            parts: list[list[int]] = []
            for x in a:
                ri = bisect.bisect_right(starts, x) - 1
                off = x - runs[ri][0]
                if parts and parts[-1][0] == ri and parts[-1][1] + parts[-1][2] == off:
                    parts[-1][2] += 4
                else:
                    parts.append([ri, off, 4])
            assembly[body] = [(ri, off, n) for ri, off, n in parts]
        return [(a, n) for a, n in runs], assembly

    def plan(self) -> list[tuple[int, int]]:
        """The (addr, len) runs to read at the next stop: the bodies seen since the last step."""
        key = tuple(self.seen) + (COUNTER_BODY,)
        got = self._plans.get(key)
        if got is None:
            if len(self._plans) > 64:
                self._plans.clear()
            got = self._plans[key] = self._compile(key)
        self._key = key
        return got[0]

    def fill(self, runs, data, all_mapped: bool) -> None:
        """Make the stop's reads the cache for the bodies seen (then forget them)."""
        key = self._key
        self.seen = {}
        self.cache = {}
        if not all_mapped or not runs or len(data) != len(runs):
            return
        for body, parts in self._plans[key][1].items():
            self.cache[body] = b"".join(data[ri][off:off + n] for ri, off, n in parts)


class OriginalSession:
    def __init__(self, state: str | Path, emulator: Path = DEFAULT_EMULATOR,
                 iso: Path = DEFAULT_ISO, log_dir: Path | None = None,
                 ready_timeout: float = 45.0, visible: bool = False,
                 env: dict[str, str] | None = None,
                 data_dir: str | Path | None = None, renderer: int = 13):
        """env: extra environment variables for the emulator process ONLY
        (opt-in; empty = the unchanged launch). video_compare/ps2.py passes
        DYLD_FALLBACK_LIBRARY_PATH to a folder of FFmpeg libraries for
        PCSX2's Media Capture; they must be built for the emulator's
        architecture (this PCSX2 is x86_64). Nothing in the emulator install
        changes.

        emulator + data_dir (opt-in; data_dir None = the unchanged -portable
        launch of the legacy app, which reads and writes its own portable
        data): run another PCSX2 build, e.g. the local agent-debug fork
        (FORK_APP/Contents/MacOS/PCSX2), on
        a SCRATCH data folder.  data_dir must lie outside ~/Documents (each
        rebuilt, ad-hoc-signed app needs macOS permission for Documents files
        and, hidden, blocks on that prompt).  The session fills it from
        read-only copies of portable-data/bios and inis/PCSX2.ini (every
        [Folders] entry pointed inside it, PINE on slot 28011, no hotkeys,
        [EmuCore/GS] Renderer = `renderer`, 13 = software, the default here. The
        fork build does have a Metal renderer (17): both recorders,
        record_guided_run.py and record_original_play.py, launch it with
        Metal), copies the state and the ELF into it, APFS-clones
        the ISO into it (removed again on close) and launches with -datapath.
        Snapshots then go through <data_dir>/PCSX2/sstates; the emulator's
        log is <data_dir>/emulator.log (launch.log stays in log_dir).  The folder keeps
        BIOS copies: delete it after the session.  v2.6.3 states (version
        0x9A55) do not load in the fork (0x9A59); give it states it saved."""
        self.state = Path(state).resolve()
        if not self.state.exists():
            raise FileNotFoundError(self.state)
        self.data_dir = Path(data_dir).resolve() if data_dir else None
        if self.data_dir is not None:
            documents = (Path.home() / "Documents").resolve()
            if self.data_dir == documents or documents in self.data_dir.parents:
                raise ValueError(f"data_dir must be outside ~/Documents: {self.data_dir}")
            if self.data_dir == REFERENCE.resolve() or REFERENCE.resolve() in self.data_dir.parents:
                raise ValueError(f"data_dir must not be inside {REFERENCE} (user data)")
        self.renderer = renderer
        self.sstates = self.data_dir / "PCSX2/sstates" if self.data_dir else SSTATES
        self._iso_clone: Path | None = None
        self.emulator, self.iso = Path(emulator), Path(iso)
        self.log_dir = Path(log_dir) if log_dir else ROOT / "build/pcsx2_session"
        self.ready_timeout = ready_timeout
        self.proc: subprocess.Popen | None = None
        self.pid: int | None = None
        self.visible = visible
        self.env = dict(env or {})
        self.pine: Pine | None = None
        self.debug = DebugServer()
        self.frames_stepped = 0
        self._digest = hashlib.sha256(self.state.read_bytes()).hexdigest()
        self._record = None          # owner record (pcsx2dbg.sessions), see _register_owner
        self._pid_start = None

    # -- lifecycle -------------------------------------------------------
    def __enter__(self) -> "OriginalSession":
        try:
            return self._start()
        except BaseException:
            self.close()
            raise

    def _start(self) -> "OriginalSession":
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._log = open(self.log_dir / "launch.log", "w")
        if self.data_dir is None:
            args = ["-portable", "-fastboot", "-statefile", str(self.state), "-elf", str(ELF),
                    "-logfile", str(self.log_dir / "emulator.log"), str(self.iso)]
        else:
            state, elf, iso = self._prepare_data_dir()
            # the emulator's own log goes into data_dir too (a Documents path would block it)
            args = ["-datapath", str(self.data_dir), "-fastboot", "-statefile", str(state),
                    "-elf", str(elf), "-logfile", str(self.data_dir / "emulator.log"), str(iso)]
        if self.env:
            self._log.write(f"emulator environment additions: {self.env}\n")
            self._log.flush()
        if self.visible:
            self.proc = subprocess.Popen([str(self.emulator), *args],
                                         stdout=self._log, stderr=subprocess.STDOUT,
                                         env={**os.environ, **self.env} if self.env else None)
            self.pid = self.proc.pid
        else:
            bundle = self.emulator.parents[2]          # .../PCSX2.app
            before = set(self._emulator_pids())
            envargs = [a for k, v in self.env.items() for a in ("--env", f"{k}={v}")]
            subprocess.run(["open", "-g", "-j", "-n", *envargs, "-a", str(bundle), "--args", *args],
                           check=True, stdout=self._log, stderr=subprocess.STDOUT)
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline and self.pid is None:
                fresh = [p for p in self._emulator_pids() if p not in before]
                self.pid = max(fresh) if fresh else None
                time.sleep(0.05)
            if self.pid is None:
                raise RuntimeError("hidden emulator launch: process not found")
        self._register_owner()
        deadline = time.monotonic() + self.ready_timeout
        while time.monotonic() < deadline:
            if not self._alive():
                raise RuntimeError("emulator exited early")
            if not self.visible:
                self._hide()
            try:
                self.pine = Pine()
                if self.u32(FRAME_COUNTER) > 0:
                    break
            except (OSError, EOFError, RuntimeError):
                self.pine = None
            time.sleep(0.1)
        else:
            raise RuntimeError("original state did not become ready")
        if not self.visible:
            self._hide()
        self.debug.call({"cmd": "pause"})
        self.debug.call({"cmd": "pad_set", "clear": True})
        self.debug.call({"cmd": "set_breakpoint", "address": LOOP_TOP,
                         "description": "pcsx2_session frame boundary"})
        # Align to a frame boundary so every later step() is exactly one frame.
        self._resume_to_boundary()
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def _register_owner(self) -> None:
        """Owner record for the legacy app's emulator (pcsx2dbg.sessions; shown by
        `pcsx2_session.py --sessions`), so nobody mistakes it for an orphan.
        The PID's start time guards every later signal against PID reuse."""
        try:
            ss = fork_sessions()
            self._pid_start = ss.proc_start(self.pid)
            token = ss.new_token()
            sid = time.strftime("%Y%m%d-%H%M%S-") + f"{os.getpid()}-legacy-{os.urandom(2).hex()}"
            base = SCRATCH_BASE
            self._record = ss.SessionRecord.create(base, sid, None, ss.owner_identity(owner_label()),
                                                   ss.token_sha(token), None, kind="legacy")
            self._record.add_emulator("legacy", self.pid, self._pid_start, 21512, 28011)
        except Exception as e:  # noqa: BLE001  (the record is bookkeeping; the run goes on)
            self._record = None
            print(f"pcsx2_session: no owner record: {e}", file=sys.stderr)

    def _prepare_data_dir(self) -> tuple[Path, Path, Path]:
        """Scratch -datapath folder (opt-in, see __init__): read-only copies in,
        nothing written back.  Returns the local (state, elf, iso)."""
        root = self.data_dir / "PCSX2"
        folders = {"Bios": "bios", "Snapshots": "snaps", "Savestates": "sstates",
                   "MemoryCards": "memcards", "Logs": "logs", "Cheats": "cheats",
                   "Patches": "patches", "UserResources": "resources", "Cache": "cache",
                   "Textures": "textures", "InputProfiles": "inputprofiles", "Videos": "videos",
                   "DebuggerLayouts": "debuggerlayouts", "DebuggerSettings": "debuggersettings"}
        for sub in ("inis", *folders.values()):
            (root / sub).mkdir(parents=True, exist_ok=True)
        for f in sorted((SSTATES.parent / "bios").iterdir()):
            if f.is_file():          # copies: the BIOS writes its .nvm/.mec next to the image
                shutil.copyfile(f, root / "bios" / f.name)
        sets = {"Folders": {k: str(root / v) for k, v in folders.items()},
                "EmuCore": {"EnablePINE": "true", "PINESlot": "28011", "SaveStateOnShutdown": "false",
                            "EnableDiscordPresence": "false"},
                "EmuCore/GS": {"Renderer": str(self.renderer)},
                "UI": {"StartPaused": "false", "ConfirmShutdown": "false",
                       "SetupWizardIncomplete": "false", "PauseOnFocusLoss": "false"},
                "AutoUpdater": {"CheckAtStartup": "false"}}
        out, section, seen = [], "", set()
        for line in (REFERENCE / "inis/PCSX2.ini").read_text().splitlines():
            if line.startswith("[") and line.rstrip().endswith("]"):
                for k, v in sets.get(section, {}).items():
                    if (section, k) not in seen:
                        out.append(f"{k} = {v}")
                section = line.strip()[1:-1]
                out.append(line)
                continue
            key = line.split("=", 1)[0].strip()
            if section == "Hotkeys" and "=" in line:
                continue                 # no host hotkeys in an automated session
            if "=" in line and key in sets.get(section, {}):
                out.append(f"{key} = {sets[section][key]}")
                seen.add((section, key))
                continue
            out.append(line)
        for k, v in sets.get(section, {}).items():
            if (section, k) not in seen:
                out.append(f"{k} = {v}")
        (root / "inis/PCSX2.ini").write_text("\n".join(out) + "\n")
        state = self.data_dir / self.state.name
        shutil.copyfile(self.state, state)
        elf = self.data_dir / ELF.name
        shutil.copyfile(ELF, elf)
        iso = self.data_dir / self.iso.name
        if not iso.exists():
            subprocess.run(["cp", "-c", str(self.iso), str(iso)], check=True)   # APFS clone
            self._iso_clone = iso
        return state, elf, iso

    def close(self) -> None:
        if self._iso_clone is not None and self.pid is None:
            self._remove_iso_clone()
        if self.pid is None:
            return
        try:
            self.debug.call({"cmd": "remove_breakpoint", "address": LOOP_TOP})
            self.debug.call({"cmd": "pad_set", "clear": True})
            self.debug.call({"cmd": "pause"})
        except Exception:
            pass
        self._terminate()
        self.proc = None
        self.pid = None
        if getattr(self, "_record", None) is not None:
            self._record.delete()
            self._record = None
        self._remove_iso_clone()
        if hashlib.sha256(self.state.read_bytes()).hexdigest() != self._digest:
            raise RuntimeError(f"source save state changed: {self.state}")

    def _remove_iso_clone(self) -> None:
        clone, self._iso_clone = self._iso_clone, None
        if clone is not None and clone.is_file() and not clone.is_symlink():
            clone.unlink()

    # -- process helpers -------------------------------------------------------
    def _emulator_pids(self) -> list[int]:
        # anchored: only processes whose command starts with the emulator binary
        out = subprocess.run(["pgrep", "-f", "^" + str(self.emulator)], capture_output=True,
                             text=True).stdout.split()
        return [int(x) for x in out]

    def _alive(self) -> bool:
        if self.proc is not None:
            return self.proc.poll() is None
        try:
            os.kill(self.pid, 0)
            return True
        except OSError:
            return False

    def _hide(self) -> None:
        subprocess.run(["osascript", "-e", 'tell application "System Events" to set visible of '
                        f"(first process whose unix id is {self.pid}) to false"],
                       capture_output=True)

    def _terminate(self) -> None:
        if self.proc is not None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait()
            return
        start = getattr(self, "_pid_start", None)
        if start is not None and not fork_sessions().proc_alive(self.pid, start):
            return                        # our emulator is gone; the PID may be someone else's now
        try:
            os.kill(self.pid, signal.SIGTERM)
        except OSError:
            return
        for _ in range(50):
            if not self._alive():
                return
            time.sleep(0.1)
        if start is not None and not fork_sessions().proc_alive(self.pid, start):
            return
        try:
            os.kill(self.pid, signal.SIGKILL)
        except OSError:
            pass

    # -- stepping ----------------------------------------------------------
    def _paused(self) -> bool:
        status = self.debug.call({"cmd": "status"})
        return bool(status.get("data", status).get("paused"))

    def _resume_to_boundary(self, timeout: float = 5.0) -> None:
        self.debug.call({"cmd": "resume"})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self._paused():
                return
            time.sleep(0.003)   # tighter polling exhausts local TCP ports
        raise TimeoutError("frame boundary breakpoint did not hit")

    def pad(self, buttons: int | list[str] = 0, lx: int = 0x7F, ly: int = 0x7F,
            rx: int = 0x7F, ry: int = 0x7F) -> None:
        """Hold a full pad state until changed. Sticks: 0x00 = up/left, 0xFF = down/right."""
        if isinstance(buttons, (list, tuple)):
            buttons = sum(PAD[name] for name in buttons)
        self.debug.call({"cmd": "pad_set", "buttons": buttons, "lx": lx, "ly": ly,
                         "rx": rx, "ry": ry})

    def step(self, frames: int = 1, **pad) -> list[int]:
        """Advance whole main-loop frames; optional pad(...) keywords apply first.
        Returns the main-loop counter after each frame."""
        if pad:
            self.pad(**pad)
        counters = []
        for _ in range(frames):
            before = self.u32(FRAME_COUNTER)
            self._resume_to_boundary()
            after = self.u32(FRAME_COUNTER)
            if after != before + 1:
                raise RuntimeError(f"frame step skipped: {before} -> {after}")
            counters.append(after)
            self.frames_stepped += 1
        return counters

    # -- memory ------------------------------------------------------------
    def read(self, address: int, size: int) -> bytes:
        assert self.pine
        return self.pine.read(address, size)

    def u32(self, address: int) -> int:
        return struct.unpack("<I", self.read(address, 4))[0]

    def read_f32(self, address: int, count: int = 1) -> tuple[float, ...]:
        return struct.unpack(f"<{count}f", self.read(address, 4 * count))

    def write(self, address: int, data: bytes) -> None:
        self.debug.call({"cmd": "write_memory", "cpu": "ee", "address": hex(address),
                         "data": data.hex()})

    # -- snapshots -----------------------------------------------------------
    def snapshot(self, out_dir: str | Path, slot: int | None = None) -> dict:
        """Save the paused machine to a free slot, extract EE/GS/scratchpad and the
        embedded screenshot into out_dir, and move the slot file there too."""
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        serial = self.state.name.split(".")[0]
        if slot is None:
            used = {int(p.name.split(".")[-2]) for p in self.sstates.glob(f"{serial}.*.p2s")}
            slot = next(s for s in range(16, 64) if s not in used)
        target = self.sstates / f"{serial}.{slot:02d}.p2s"
        if target.exists():
            raise FileExistsError(target)
        assert self.pine
        self.pine.save(slot)
        deadline = time.monotonic() + 10
        size = -1
        while time.monotonic() < deadline:  # wait for the file to be complete
            if target.exists() and target.stat().st_size == size and size > 0:
                break
            size = target.stat().st_size if target.exists() else -1
            time.sleep(0.2)
        else:
            raise RuntimeError("save state was not written")
        for name, dst in (("eeMemory.bin", "eeMemory.bin"), ("GS.bin", "gs.bin"),
                          ("Scratchpad.bin", "scratchpad.bin")):
            (out / dst).write_bytes(extract_zstd_entry(target, name))
        with zipfile.ZipFile(target) as z:
            if "Screenshot.png" in z.namelist():
                (out / "original.png").write_bytes(z.read("Screenshot.png"))
        shutil.move(str(target), out / "state.p2s")
        info = {"source_state": str(self.state), "source_sha256": self._digest,
                "frames_stepped": self.frames_stepped,
                "main_loop_counter": self.u32(FRAME_COUNTER),
                "vsync_counter": self.u32(VSYNC_COUNTER),
                "frame_index": self.read(FRAME_INDEX, 4)[0], "field": self.read(FIELD, 4)[0],
                "ee_sha256": hashlib.sha256((out / "eeMemory.bin").read_bytes()).hexdigest()}
        (out / "snapshot.json").write_text(json.dumps(info, indent=2) + "\n")
        return info


class ForkV1Debug(DebugServer):
    """The fork's DebugServer with the legacy tools' stepping protocol.

    Tools written for the v2.6.3 app (route_census, c7cap_*, load_wait_probe,
    sfx_request_probe, gs_conformance) step by `resume` and then poll `status`
    until the VM is paused at the main-loop top or at one of their v1
    breakpoints.  On the fork the frame boundary is the tick PC, not a
    breakpoint, so here:
      resume -> an async `run {until: {ticks: 1}}` (it stops at the next loop
                top, or earlier at a v1 breakpoint / stop probe / memcheck);
      status -> `state` in the v1 shape {alive, paused, pc, cycles};
      pause  -> `halt`.
    Every other command (set_breakpoint, evaluate, read_registers, pad_set,
    write_memory, ...) goes to the fork's v1 parser unchanged."""

    def __init__(self, port: int, client, run_timeout: float = 3600.0, on_mutate=None):
        super().__init__(port)
        self.client = client
        self.on_mutate = on_mutate       # called before a command that may change emulated memory
        self.run_timeout = run_timeout
        self.last_run_seq = None
        self._resume_cycle = None        # EE cycle when the last resume was issued
        self._retried = False

    def _run(self) -> None:
        r = self.client.call("run", until={"ticks": 1}, timeout_s=self.run_timeout, **{"async": True})
        self.last_run_seq = r.get("run_seq")

    def call(self, cmd: dict) -> dict:
        name = cmd.get("cmd")
        if name in ("resume", "continue"):
            st = self.client.call("state")
            if not st.get("paused"):
                return {"ok": True}              # already running (a tool's stall kick)
            self._resume_cycle, self._retried = st.get("ee_cycle"), False
            self._run()
            return {"ok": True}
        if name == "status":
            st = self.client.call("state")
            paused = bool(st.get("paused"))
            if paused and self._resume_cycle is not None and st.get("ee_cycle") == self._resume_cycle \
                    and not self._retried:
                # A state saved at the loop top loads with the PC on the tick PC and the
                # fork counts that tick at once: the run stopped where it started without
                # executing.  That is not a frame (ForkSession._resume_to_boundary): run again.
                self._retried = True
                self._run()
                paused = False
            pc = st.get("pc")
            pc = pc if isinstance(pc, str) else f"0x{int(pc or 0):08x}"
            data = {"alive": True, "paused": paused, "pc": pc,
                    "cycles": int(st.get("ee_cycle") or 0) & 0xFFFFFFFF}
            return {"ok": True, "data": data, **data}
        if name == "pause":
            self.client.call("halt")
            return {"ok": True}
        if self.on_mutate is not None and name not in NO_MEMORY_EFFECT:
            self.on_mutate(name)
        return super().call(cmd)

    def call_many(self, cmds: list[dict], chunk: int = 200) -> None:
        """route_census's PersistentDebug.call_many: many v1 commands (breakpoint
        batches), arm them while paused."""
        with socket.create_connection(("127.0.0.1", self.port), timeout=60) as s:
            buf = b""
            for i in range(0, len(cmds), chunk):
                part = cmds[i:i + chunk]
                s.sendall("".join(json.dumps(c) + "\n" for c in part).encode())
                for _ in part:
                    while b"\n" not in buf:
                        data = s.recv(1 << 16)
                        if not data:
                            raise EOFError("DebugServer closed the connection")
                        buf += data
                    line, buf = buf.split(b"\n", 1)
                    resp = json.loads(line)
                    if not resp.get("ok"):
                        raise RuntimeError(resp)

    def close(self) -> None:
        pass


class ForkSession(OriginalSession):
    """OriginalSession on the agent-debug fork (the default backend since
    2026-10-09; docs/PCSX2_FORK.md).

    Same API (step, pad, read, write, snapshot, frames_stepped), launched
    through the fork's own pcsx2dbg launcher: hidden, on a fresh scratch
    folder outside ~/Documents (BIOS and ini copies, the ISO APFS-cloned, the
    write root inside it), software renderer, no frame limiter.  A frame step
    is one fork `run {until: {ticks: 1}}` with the tick PC at the main-loop top
    (the same boundary as the legacy breakpoint, one request instead of a
    resume-and-poll); memory reads stay on PINE (this instance's socket).
    snapshot() saves with the fork's exact `state_save` into the write root
    and takes original.png from `gs_field` (the displayed field).

    The state must be one this build can load: its save version must equal the
    build's (`hello.emulator.save_version`).  The states made by the earlier fork
    (0x9A59....) load only in the old-base build of pcsx2-agent
    (PCSX2_AGENT_APP=<repo>/build-x64-base-v2.9.114/pcsx2-qt/PCSX2.app); any other
    build is refused before the launch when its version is known from an earlier
    launch (build_save_version), else right after the launch.  fork_state()
    resolves the v2.6.3 names through build/startup-reference/fork-states/manifest.json.
    The session takes the run lock build/.pcsx2.lock itself (waiting up to
    `lock_wait` seconds for another run to finish) and releases it on close; the
    fork's launcher removes the disposable scratch (BIOS copies, data folder, ISO
    clone); no emulator is left running.

    Files the emulator writes land in the instance's write root (`self.root`, the
    client's Instance.root) under the keep root PCSX2_AGENT_KEEP, which no tool
    deletes; a keep folder whose write root is empty at close is removed by the
    launcher, so tools MOVE what they need out of `self.root` (snapshot() does).

    After the launch: `self.timing` (fork_timing), `self.emu_config` (fork_config; not
    `config`: subclasses have a config() method that builds their launch),
    `self.identity` (fork_identity: what recorders store), `self.versions`."""

    boundary_timeout = 30.0
    # run stops that end a step: the loop top, or a pause the caller armed
    STOP_REASONS = ("tick", "breakpoint", "probe", "memwatch", "pc")

    def __init__(self, state: str | Path | None, log_dir: Path | None = None, *,
                 app: Path = FORK_APP, iso: Path = DEFAULT_ISO, renderer: int = int(os.environ.get("EXTERMINATION_FORK_RENDERER", "13")),
                 scratch_base: Path | None = None, lock: Path | None = RUN_LOCK,
                 lock_wait: float = 3600.0, ready_timeout: float = 120.0,
                 lease_s: int = 1800, rtc: str = "2026-01-01 00:00:00", align: bool = True,
                 boundary_timeout: float | None = None, ini_overrides: dict | None = None,
                 mtvu: bool | None = None, label: str | None = None, step_ticks: bool | None = None,
                 upstream_blocks: bool | None = None, keep_base: Path | None = None,
                 probe_blocks: str | None = None, check_profile: bool = True,
                 **_ignored):
        """state None = a cold boot of the disc (fixed RTC `rtc`, so boots repeat).
        A state load starts paused ([UI] StartPaused), so nothing runs between
        the load and the first request.  align False = stay exactly on the loaded
        state (no first step); True = one `run {ticks: 1}` to the main-loop top
        (a state saved at the loop top stays where it is: the fork counts the
        tick at the loaded PC without executing).  Either way step(n) advances
        exactly n frames (see _resume_to_boundary).
        keep_base: the keep root (None = PCSX2_AGENT_KEEP).  probe_blocks: "split" |
        "whole" | None = EXTERMINATION_PROBE_BLOCKS ("split": the earlier fork's timing);
        a tool replaying a recording passes probe_blocks_for(<its metadata>).
        check_profile: check config/pcsx2-agent-profile.json against the running game
        (the fork's rule: serial, and crc when the profile names one)."""
        self.align = align
        # Block mode (DebugServer 0.4.0, docs/PCSX2_FORK.md "block modes"): canonical blocks are the
        # server's default, but everything recorded before 0.4.0 (states, fork_refs, the guided
        # takes g01..g46) replays exactly only with upstream block shapes.  None = upstream unless
        # EXTERMINATION_BLOCKS=canonical; a tool recording something new passes False explicitly.
        self.upstream_blocks = (os.environ.get("EXTERMINATION_BLOCKS", "upstream") != "canonical"
                                if upstream_blocks is None else bool(upstream_blocks))
        # step_ticks (DebugServer 0.3.0): the pad, the tick and the repeated reads in ONE request on
        # the session's connection (docs/PIPELINE_PERF.md section 8).  False (or env
        # EXTERMINATION_STEP_TICKS=0) = the earlier path: pad_set on a second connection,
        # run {ticks: 1}, every read over PINE.
        self.step_ticks = (os.environ.get("EXTERMINATION_STEP_TICKS", "1") != "0") if step_ticks is None else step_ticks
        if probe_blocks not in (None, "split", "whole"):
            raise ValueError(f'probe_blocks: "split", "whole" or None, not {probe_blocks!r}')
        self.probe_blocks = probe_blocks or PROBE_BLOCKS
        self.check_profile = check_profile
        self.keep_base = _checked_keep_root(Path(keep_base) if keep_base is not None else FORK_KEEP)
        self.timing: dict = {}
        self.emu_config: dict | None = None
        self.identity: dict = {}
        self.versions: dict | None = None
        self.profile_check: dict | None = None
        self.state_save_version: str | None = None
        self.game = None
        self._pending_pad: dict | None = None
        self.pad_unconfirmed = 0
        # The pad hold tripwire (GUIDED-38, FULL_RUN_PLAN 40): the hold this session last sent, and
        # every step whose stop found the controller holding something else (`pad.now` of the
        # step_ticks reply, free).  Only the session's own requests set the hold, so a difference is
        # something outside the session writing the controller between the hold's vsync and the
        # stop: the game may have read it, and input.log never shows it.  pad_strict (the guided
        # run) ends the try there with a TransportError (a host failure, not a game condition).
        self._hold: dict | None = None
        self.pad_interference: list[dict] = []
        self.pad_strict = False
        self.ini_overrides = dict(ini_overrides or {})   # {section: {key: value}} for the scratch ini
        # VU1 on its own thread (None = the capture ini's vuThread, which is on).  With it on,
        # VU1 runs on host timing: GS memory at a loop top can differ between two runs whose
        # EE state is identical (measured 2026-10-09, route beat 00), so pixel captures
        # turn it off (route_capture's --fork-mtvu).
        self.mtvu = FORK_MTVU if mtvu is None else mtvu
        if boundary_timeout:
            self.boundary_timeout = boundary_timeout
        self.state = recorded_path(state).resolve() if state is not None else None
        if self.state is not None and not self.state.exists():
            self.state = recorded_state(self.state).resolve()   # removed after the move: its twin
            if not self.state.exists():
                raise FileNotFoundError(self.state)
        self.rtc = rtc
        self.app, self.iso, self.renderer = Path(app), Path(iso), renderer
        self.state_requested = self.state
        if self.state is not None:
            self.state = state_for_build(self.state, self.app).resolve()
        self.emulator = self.app / "Contents/MacOS/PCSX2"
        self.scratch_base = Path(scratch_base or SCRATCH_BASE)
        documents = (Path.home() / "Documents").resolve()
        if documents in self.scratch_base.resolve().parents:
            raise ValueError(f"scratch must be outside ~/Documents: {self.scratch_base}")
        self.lock, self.lock_wait = (Path(lock) if lock else None), lock_wait
        self.log_dir = Path(log_dir) if log_dir else ROOT / "build/pcsx2_session"
        self.ready_timeout, self.lease_s = ready_timeout, lease_s
        self.data_dir = None
        self.sstates = None
        self.visible = False
        self.env = {}
        self.proc = None
        self.pid: int | None = None
        self.pine: Pine | None = None
        self.debug = DebugServer()
        self.frames_stepped = 0
        self.hello: dict = {}
        self._fs = None
        self._inst = None
        self._client = None
        self._locked = False
        self._snaps = 0
        self._iso_clone = None
        self._digest = hashlib.sha256(self.state.read_bytes()).hexdigest() if self.state else None
        self._ee_cycle = None   # EE cycle of the last stop (a tick stop without execution is not a frame)
        # ownership (pcsx2dbg.sessions): one token for the run lock and the launcher session
        self.label = label or owner_label()
        self.token = fork_sessions().new_token()
        self._runlock = None

    def _take_lock(self) -> None:
        """The run lock with this session's owner record (pcsx2dbg.sessions.RunLock:
        mkdir + owner.json; released only by this object)."""
        if self.lock is None:
            return
        rl = fork_sessions().RunLock(self.lock, self.label, self.token)
        try:
            rl.acquire(self.lock_wait, 2.0)
        except TimeoutError as e:
            raise RuntimeError(f"run lock {self.lock} still held after {self.lock_wait:.0f} s: {e}") from None
        self._runlock, self._locked = rl, True

    def _wait_no_emulator(self) -> None:
        """Runs that predate the lock (legacy route_capture) share PINE's socket
        and port 21512: never start while any PCSX2 emulator process exists."""
        deadline = time.monotonic() + self.lock_wait
        while emulator_running():
            if time.monotonic() > deadline:
                raise RuntimeError("another PCSX2 emulator is still running")
            time.sleep(2)

    def _check_state_version(self) -> None:
        """Refuse, before anything is launched, a state this build cannot load (its
        version is known when this project launched the same build before)."""
        if self.state is None:
            return
        self.state_save_version = check_state_loads(self.state, self.app)

    def _launch_config(self, LaunchConfig):
        """The LaunchConfig of this session (record_guided_run's GuidedSession overrides it)."""
        # A cold boot runs the disc's own boot ELF (an -elf override on a cold boot
        # leaves the EE in the kernel: "Failed to read ELF"); a state load gets
        # -elf and starts paused, so nothing runs before the first request.
        cfg = LaunchConfig(**fork_launch_defaults(), iso=self.iso, elf=ELF if self.state else None,
                           mtvu=getattr(self, "mtvu", None), upstream_blocks=self.upstream_blocks,
                           statefile=self.state, renderer=self.renderer, unlimited=True,
                           lease_s=self.lease_s, rtc=None if self.state else self.rtc,
                           ini_overrides={**({"UI": {"StartPaused": "true"}} if self.state else {}),
                                          **getattr(self, "ini_overrides", {})})
        cfg.app = self.app
        cfg.split_probe_blocks = getattr(self, "probe_blocks", PROBE_BLOCKS) == "split"
        return cfg

    def _after_hello(self, hello: dict) -> None:
        """Everything the session learns from `hello`: the server and client check, the
        timing model and configuration, the save version (a state this build cannot load
        ends the session here), and the profile against the running game."""
        self.versions = check_fork_server(hello)
        self.hello = hello.get("emulator", {})
        self.game = hello.get("game")
        self.timing = fork_timing(hello)
        self.emu_config = fork_config(hello)
        self.identity = fork_identity(hello, self.app)
        remember_build_save_version(self.app, self.hello.get("save_version"))
        if self.state is not None:
            why = state_version_error(self.state, self.state_save_version, self.hello.get("save_version"), self.app)
            if why:
                raise RuntimeError(why)
        want = getattr(self, "probe_blocks", None)
        if want in ("split", "whole") and self.timing["probe_blocks"] != want:
            raise RuntimeError(f"asked for {want} probe blocks, the instance runs {self.timing['probe_blocks']} "
                               f"(engine {self.timing['engine']}): rebuild the emulator and use its own client")
        if getattr(self, "check_profile", True) and FORK_PROFILE.exists():
            from pcsx2dbg.profile import Profile
            self.profile_check = Profile.load(FORK_PROFILE).require_game(hello)

    def _start(self) -> "ForkSession":
        fork_python()
        from pcsx2dbg.launcher import Session, LaunchConfig   # the fork's MIT launcher
        self._check_state_version()
        self.log_dir.mkdir(parents=True, exist_ok=True)
        lane = FORK_LANE
        if lane is not None:
            # a lane of tools/route_lanes.py: the parent holds the run lock
            held = os.environ.get("EXTERMINATION_FORK_LOCK_HELD")
            if not (1 <= lane <= 40) or not held or not fork_sessions().lock_held_by_ancestor(Path(held)):
                raise RuntimeError(f"lane {lane}: the run lock {held} is not held by this process's parent")
        else:
            self._take_lock()
            self._wait_no_emulator()
        self.scratch_base.mkdir(parents=True, exist_ok=True)
        self._fs = Session(scratch_base=self.scratch_base, lock=None, label=self.label, token=self.token,
                           held_lock=Path(os.environ["EXTERMINATION_FORK_LOCK_HELD"]) if lane is not None
                           else (self.lock if self._locked else None),
                           keep_base=getattr(self, "keep_base", None) or FORK_KEEP)
        self._fs.open()
        cfg = self._launch_config(LaunchConfig)
        if lane is not None:
            cfg.port, cfg.pine_slot = LANE_PORT_BASE + lane, LANE_PINE_BASE + lane
        self._inst = self._fs.launch("orig", cfg)
        self.pid = self._inst.pid
        self._client = c = self.make_client()
        # before anything can raise: close() clears the pad through self.debug, and the
        # default one talks to port 21512, which in a lane is another session's emulator
        self.debug = ForkV1Debug(self._inst.port, c, on_mutate=self._vm_mutated)
        try:
            c.wait_vm(self.ready_timeout)
        except BaseException:
            # a state the build cannot load never starts the VM: say so when hello can
            try:
                self._after_hello(c.call("hello"))
            except (Exception, TransportError) as e:
                if "save version" in str(e):
                    raise RuntimeError(str(e)) from None
            raise
        self._after_hello(c.call("hello"))
        self.load_state_info = c.call("state")
        c.call("halt")
        self.debug.call({"cmd": "pad_set", "clear": True})
        c.call("set_tick_pc", pc=LOOP_TOP)
        deadline = time.monotonic() + self.ready_timeout
        while True:
            try:
                # 60 s: a fork read under heavy host load (a parallel build) took over 5 s once
                self.pine = self.make_pine()
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(0.1)
        (self.log_dir / "launch.log").write_text(json.dumps(
            {"instance": self._inst.info(), "hello": self.hello, "state": str(self.state),
             "blocks": "upstream" if self.upstream_blocks else "canonical",
             **self.identity, "state_save_version": self.state_save_version, "versions": self.versions,
             "profile_check": self.profile_check, "root": str(self.root), "keep_dir": str(self.keep_dir)},
            indent=1) + "\n")
        self._ee_cycle = c.call("state").get("ee_cycle")
        if self.align:
            self._run_tick()
        return self

    # -- where the session's files are (the fork's agent/docs/SAFETY.md) --------------------
    @property
    def root(self) -> Path:
        """The instance's write root (the client's Instance.root, under the keep root):
        every path given to the emulator is relative to it.  Never build it by hand."""
        if self._inst is None:
            raise RuntimeError("no instance: the write root exists only while the session is open")
        return Path(self._inst.root)

    @property
    def keep_dir(self) -> Path:
        """The fork session's keep folder (<keep root>/<session id>)."""
        if self._fs is None:
            raise RuntimeError("no session: the keep folder exists only while the session is open")
        keep = getattr(self._fs, "keep_dir", None)
        return Path(keep) if keep is not None else self.root.parent

    # -- the driver's transport rules (docs/PIPELINE_PERF.md section 8) -------------------
    def make_client(self) -> GuardedClient:
        """The session's own DebugServer connection: a timeout or a drop is a TransportError."""
        return GuardedClient(self._inst.port, before=self._before_command)

    def make_pine(self) -> Pine:
        """PINE for memory reads (60 s: a fork read under heavy host load took over 5 s once);
        with step_ticks the repeated reads are prefetched at each stop."""
        cls = PrefetchPine if self.step_ticks else Pine
        return cls(self._inst.pine_socket, timeout=60.0)

    def _vm_mutated(self, cmd: str | None = None) -> None:
        if isinstance(self.pine, PrefetchPine):
            self.pine.invalidate()

    def _before_command(self, cmd: str | None) -> None:
        """Before every command on the session's connection: a pad set since the last step goes
        out before anything else runs the VM, and a command that may change memory drops the
        prefetch cache."""
        if cmd == "run":
            self.flush_pad()
        if cmd not in NO_MEMORY_EFFECT:
            self._vm_mutated(cmd)

    def pad(self, buttons: int | list[str] = 0, lx: int = 0x7F, ly: int = 0x7F,
            rx: int = 0x7F, ry: int = 0x7F) -> None:
        """With step_ticks the pad is held back and goes out inside the next step (the same
        transaction: it reaches the controller at the step's first vsync, as a pad_set sent
        while paused would).  Without it, the earlier pad_set."""
        if isinstance(buttons, (list, tuple)):
            buttons = sum(PAD[name] for name in buttons)
        if self.step_ticks:
            self._pending_pad = {"buttons": int(buttons), "lx": lx, "ly": ly, "rx": rx, "ry": ry}
            return
        super().pad(buttons, lx, ly, rx, ry)

    def flush_pad(self) -> None:
        """Send a held-back pad now (before a run that is not a step)."""
        p = self._pending_pad
        if p is not None and self._client is not None:
            self._client.call("pad_set", **p)
            self._pending_pad = None
            self._hold = p

    def _run_tick(self, timeout: float | None = None) -> dict:
        timeout = timeout or self.boundary_timeout
        if self.step_ticks:
            pad = self._pending_pad
            runs = self.pine.plan() if isinstance(self.pine, PrefetchPine) else []
            r = self._client.step_ticks(1, pad=pad, reads=runs or None, timeout_s=timeout, read_format="base64")
            now = (r.get("pad") or {}).get("now") or {}
            if pad is not None:
                self._pending_pad = None          # only a request that came back sent it
                self._hold = pad
                if now and (now.get("lx"), now.get("ly")) != (pad["lx"], pad["ly"]):
                    self.pad_unconfirmed += 1
            elif self._hold is not None and now and r.get("vsyncs_run", 1) and not _pad_equal(now, self._hold):
                stop = r.get("stop", {})
                self.pad_interference.append(dict(tick=stop.get("tick"), vsync=stop.get("vsync"),
                                                  hold=dict(self._hold), now=dict(now)))
                if self.pad_strict:
                    raise TransportError(f"the pad hold changed outside the session at tick {stop.get('tick')} "
                                         f"(vsync {stop.get('vsync')}): held {self._hold}, the controller {now}")
            if isinstance(self.pine, PrefetchPine):
                self.pine.fill(runs, r.get("data") or [], bool(r.get("reads_all_mapped", True)))
        else:
            r = self._client.call("run", until={"ticks": 1}, timeout_s=timeout, timeout=timeout + 60)
        stop = r.get("stop", {})
        if stop.get("reason") not in self.STOP_REASONS:
            # the host's wall clock ran out (or something else paused the VM): not a game condition
            raise TransportError(f"frame boundary not reached: {stop}")
        executed = stop.get("ee_cycle") != self._ee_cycle
        self._ee_cycle = stop.get("ee_cycle")
        stop["executed"] = executed
        return stop

    def _resume_to_boundary(self, timeout: float | None = None) -> None:
        """One whole frame: run to the next main-loop top.  A state saved at the
        loop top loads with the PC on the tick PC, and the fork counts that tick
        at once: the first run {ticks: 1} after such a load stops where it
        started, with no EE cycle executed.  That stop is not a frame, so the
        run is repeated (once: the next one always executes).  As on the legacy
        app, the run also ends at a v1 breakpoint, stop probe or memcheck the
        caller armed (step() then reports the skipped frame)."""
        if not self._run_tick(timeout)["executed"]:
            if not self._run_tick(timeout)["executed"]:
                raise RuntimeError("frame step: two tick stops without executing")

    def _paused(self) -> bool:
        return bool(self._client.call("state").get("paused"))

    def write(self, address: int, data: bytes) -> None:
        self._vm_mutated("write_memory")
        self.debug.call({"cmd": "write_memory", "cpu": "ee", "address": hex(address),
                         "data": data.hex()})

    def snapshot(self, out_dir: str | Path, slot: int | None = None) -> dict:
        """Exact fork save (state_save) of the paused machine into out_dir/state.p2s,
        plus eeMemory.bin, gs.bin, scratchpad.bin and original.png (gs_field)."""
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        self._snaps += 1
        rel = f"snap/{SERIAL}.snap{self._snaps:03d}.p2s"
        sv = self._client.call("state_save", path=rel, timeout=300)
        src = self.root / rel
        for name, dst in (("eeMemory.bin", "eeMemory.bin"), ("GS.bin", "gs.bin"),
                          ("Scratchpad.bin", "scratchpad.bin")):
            (out / dst).write_bytes(extract_zstd_entry(src, name))
        field = self._client.call("gs_field", path=f"snap/field{self._snaps:03d}.png")
        # moved, not copied: an empty write root lets the launcher drop the keep folder at close
        shutil.move(str(self.root / f"snap/field{self._snaps:03d}.png"), out / "original.png")
        shutil.move(str(src), out / "state.p2s")
        side = src.with_name(src.name + ".json")      # the fork's provenance side file (0.10.0+)
        if side.exists():
            shutil.move(str(side), out / "state.p2s.json")
        info = {"emulator": "fork", "fork_rev": self.hello.get("rev"), "fork_hash": self.hello.get("hash"),
                "save_version": sv.get("save_version"), "source_state": str(self.state),
                "source_sha256": self._digest, "frames_stepped": self.frames_stepped,
                "main_loop_counter": self.u32(FRAME_COUNTER), "vsync_counter": self.u32(VSYNC_COUNTER),
                "frame_index": self.read(FRAME_INDEX, 4)[0], "field": self.read(FIELD, 4)[0],
                "fork_vsync": sv.get("vsync"), "fork_tick": sv.get("tick"),
                # the displayed field's facts (gs_field); "field" above is D_00810E88
                "gs_field": {k: field.get(k) for k in ("width", "height", "psm", "rgba_xxh3", "renderer")},
                "ee_sha256": hashlib.sha256((out / "eeMemory.bin").read_bytes()).hexdigest(),
                # the instance (new keys, 2026-12-06): timing model, configuration, engine, build
                **self.identity}
        (out / "snapshot.json").write_text(json.dumps(info, indent=2) + "\n")
        return info

    def close(self) -> None:
        if self._fs is None and not self._locked:
            return
        try:
            if self._client is not None:
                try:
                    self.debug.call({"cmd": "pad_set", "clear": True})
                except (Exception, TransportError):
                    pass
                self._client.close()
            if self.pine is not None:
                try:
                    self.pine.s.close()
                except OSError:
                    pass
                self.pine = None
            if self._fs is not None:
                # shuts the instance down; the fork's launcher removes the disposable scratch
                # (BIOS copies, data folder, ISO clone) and keeps what the session wrote
                self._fs.close()
        finally:
            self._fs = self._inst = self._client = None
            self.pid = None
            if self._locked and self._runlock is not None:
                self._locked = False
                try:
                    self._runlock.release()      # refuses a lock this object does not hold
                except Exception as e:  # noqa: BLE001
                    print(f"pcsx2_session: run lock not released: {e}", file=sys.stderr)
        if self.state and hashlib.sha256(self.state.read_bytes()).hexdigest() != self._digest:
            raise RuntimeError(f"source save state changed: {self.state}")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(
        description="Step the original game and snapshot it.  Default emulator: the agent-debug "
                    "fork (docs/PCSX2_FORK.md); the v2.6.3 app stays available as --emulator legacy "
                    "until it is retired.")
    ap.add_argument("state", nargs="?", help="fork: a fork-states manifest key or alias (04, slot01, "
                                  "14_roger_encounter, phase/04) or an old v2.6.3 path the manifest "
                                  "replaces; legacy: a .p2s path or a 2-digit user slot (never modified)")
    ap.add_argument("--frames", type=int, default=1)
    ap.add_argument("--buttons", default="", help="comma list, e.g. CROSS,R1")
    ap.add_argument("--lx", type=lambda v: int(v, 0), default=0x7F)
    ap.add_argument("--ly", type=lambda v: int(v, 0), default=0x7F)
    ap.add_argument("--snapshot", help="output directory for a final snapshot")
    ap.add_argument("--visible", action="store_true", help="legacy only: show the emulator window")
    ap.add_argument("--emulator", default=DEFAULT_BACKEND,
                    help="'fork' (default; env EXTERMINATION_PCSX2): ForkSession on the agent-debug "
                         "fork, the state resolved through build/startup-reference/fork-states/"
                         "manifest.json, run lock and scratch automatic; 'legacy': the v2.6.3 app in "
                         "build/startup-reference (until the lead retires it); or a PCSX2 binary "
                         "path launched the legacy way (with --data-dir)")
    ap.add_argument("--generation", choices=["auto", *GENERATIONS], default="auto",
                    help="fork: which fork-state generation (auto = the phase-locked state when the "
                         "manifest has one, else the base state; see docs/PCSX2_FORK.md)")
    ap.add_argument("--data-dir", type=Path,
                    help="with a binary path: scratch -datapath folder outside ~/Documents")
    ap.add_argument("--renderer", type=int, default=13, help="[EmuCore/GS] Renderer (13 = software)")
    own = ap.add_argument_group("session ownership (never stop what you did not start; docs/PCSX2_FORK.md)")
    own.add_argument("--sessions", action="store_true",
                     help="list every recorded emulator session: owner PID/label/alive, age, emulator PIDs, "
                          "alive, and the run lock's holder; starts nothing")
    own.add_argument("--reap", action="store_true",
                     help="remove only sessions whose owner process is dead AND whose emulators are gone")
    own.add_argument("--reap-lock", action="store_true",
                     help="with --reap: also remove the run lock if its holder is dead and no recorded "
                          "emulator is alive")
    own.add_argument("--dry-run", action="store_true", help="with --reap: report only")
    own.add_argument("--stop", metavar="SESSION_ID",
                     help="stop a session you own (this process tree, or --token from its launch)")
    own.add_argument("--token", help="with --stop: the session's token")
    a = ap.parse_args()
    if a.sessions or a.reap or a.stop:
        ss = fork_sessions()
        if a.sessions:
            ss._print_table(ss.list_sessions())
        if a.reap:
            print(json.dumps(ss.reap(dry_run=a.dry_run, locks=a.reap_lock), indent=1))
        if a.stop:
            try:
                print(json.dumps(ss.stop_session(a.stop, a.token), indent=1))
            except (ss.OwnershipError, KeyError) as e:
                sys.exit(f"refused: {e}")
        sys.exit(0)
    if not a.state:
        ap.error("a state is required (or --sessions / --reap / --stop)")
    names = [b for b in a.buttons.split(",") if b]
    if a.emulator == "fork":
        gen = a.generation
        if gen == "auto":
            try:
                path = fork_state(a.state, "phase")
            except KeyError:
                path = fork_state(a.state, "base")
        else:
            path = fork_state(a.state, gen)
        print(json.dumps({"emulator": "fork", "state": str(path)}))
        session = ForkSession(path, renderer=a.renderer)
    else:
        emulator = DEFAULT_EMULATOR if a.emulator == "legacy" else Path(a.emulator)
        session = OriginalSession(resolve_state(a.state, "legacy"), emulator=emulator,
                                  visible=a.visible, data_dir=a.data_dir, renderer=a.renderer)
    with session as s:
        counters = s.step(a.frames, buttons=names, lx=a.lx, ly=a.ly)
        print(json.dumps({"counters": [counters[0], counters[-1]] if counters else [],
                          "phase": read_phase(s)}))
        if a.snapshot:
            print(json.dumps(s.snapshot(a.snapshot), indent=2))
