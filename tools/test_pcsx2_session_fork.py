#!/usr/bin/env python3
"""ForkSession on pcsx2-agent: frame steps, settings, timing model, save versions.

Unit part (no emulator, < 1 s): a tick stop that executed nothing is not a frame
(a fork state saved at the main-loop top loads with the PC on the tick PC, and
the fork counts that tick at once); the settings export; the timing-model and
save-version helpers.

Live parts (hidden, under the run lock build/.pcsx2.lock, nothing left running;
outputs go to --out, a NEW folder):
  --boot       power-on boot of the disc on PCSX2_AGENT_APP (agent-debug by
               default): exact tick steps (the loop counter 0x70003B64 +1 per
               step), memory reads, a snapshot (state.p2s + snapshot.json), the
               instance's timing model, save version and configuration (the
               engine's `config`: fingerprint, reference deviations); then a
               state of another save version must be refused BEFORE a launch.
  --old-state  the old-base build (--old-app) loads fork state slot01_title with
               upstream blocks: the start machine (ee_cycle, region hashes) must
               equal build/guided_play/g01_title_newgame/start.json; 10 ticks.
  --live       state 04 stepped with align False/True (needs a build that loads
               the fork states: PCSX2_AGENT_APP=<the old-base build>).

    # macOS (arm64), decomp .venv
    .venv/bin/python tools/test_pcsx2_session_fork.py
    .venv/bin/python tools/test_pcsx2_session_fork.py --boot --old-state --out build/<task>/<new>
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pcsx2_session as ps  # noqa: E402


class FakeClient:
    """Replies to `run` with the queued stops, in order."""

    def __init__(self, stops: list[dict]):
        self.stops = list(stops)
        self.runs = 0

    def call(self, cmd: str, **_kw) -> dict:
        assert cmd == "run", cmd
        self.runs += 1
        return {"stop": self.stops.pop(0)}


def fake_session(start_cycle: int, stops: list[dict]) -> tuple[ps.ForkSession, FakeClient]:
    s = object.__new__(ps.ForkSession)   # no launch: only the stepping logic is under test
    s._client = FakeClient(stops)
    s._ee_cycle = start_cycle
    s.boundary_timeout = 30.0
    s.step_ticks = False                 # the `run {ticks: 1}` path (FakeClient has no step_ticks)
    return s, s._client


def tick(cycle: int) -> dict:
    return {"reason": "tick", "pc": "0x001aaf28", "ee_cycle": cycle}


def unit() -> list[tuple[str, bool]]:
    out = []
    # loaded at the loop top: the first stop executed nothing, the second is the frame
    s, c = fake_session(1000, [tick(1000), tick(5000)])
    s._resume_to_boundary()
    out.append(("zero-advance stop after a load is repeated", c.runs == 2 and s._ee_cycle == 5000))
    # an ordinary step: one run
    s, c = fake_session(5000, [tick(9000)])
    s._resume_to_boundary()
    out.append(("ordinary step is one run", c.runs == 1 and s._ee_cycle == 9000))
    # two stops without execution: an error, not a silent frame
    s, c = fake_session(5000, [tick(5000), tick(5000)])
    try:
        s._resume_to_boundary()
        out.append(("two zero-advance stops raise", False))
    except RuntimeError:
        out.append(("two zero-advance stops raise", c.runs == 2))
    # a stop that is not the tick (the host's timeout) is a transport failure, not a frame
    s, c = fake_session(5000, [{"reason": "timeout", "ee_cycle": 7000}])
    try:
        s._resume_to_boundary()
        out.append(("non-tick stop raises TransportError", False))
    except ps.TransportError:
        out.append(("non-tick stop raises TransportError", True))
    # settings: exported under the client's names before pcsx2dbg was imported
    env = ps.fork_environment()
    out.append(("PCSX2_AGENT_LOCK is the project's run lock", os.environ["PCSX2_AGENT_LOCK"] == str(ps.RUN_LOCK)))
    out.append(("keep root outside ~/Documents and the repos",
                "Documents" not in Path(env["PCSX2_AGENT_KEEP"]).resolve().parts))
    import pcsx2dbg.launcher as L
    out.append(("the client's defaults are the project's (bios, ini, lock)",
                (L.DEFAULT_BIOS_DIR, L.DEFAULT_INI, L.DEFAULT_LOCK) == (ps.FORK_BIOS_DIR, ps.FORK_INI, ps.RUN_LOCK)))
    d = ps.fork_launch_defaults()
    out.append(("launch defaults name app, bios, ini, probe blocks",
                d["app"] == ps.FORK_APP and d["bios_dir"] == ps.FORK_BIOS_DIR and d["ini"] == ps.FORK_INI
                and d["split_probe_blocks"] == (ps.PROBE_BLOCKS == "split")))
    # timing model helpers
    t = ps.fork_timing({"server_version": "0.11.0",
                        "emulator": {"canonical_blocks": True, "probe_blocks": "split", "timing_model": 2}})
    out.append(("fork_timing reads model 2", t == {"timing_model": 2, "probe_blocks": "split", "engine": "0.11.0"}))
    out.append(("fork_timing infers model 1 from upstream blocks",
                ps.fork_timing({"emulator": {"canonical_blocks": False}})["timing_model"] == 1))
    out.append(("probe_blocks_for: no metadata = split, model 3 = whole",
                ps.probe_blocks_for({}) == "split" and ps.probe_blocks_for({"timing": {"timing_model": 3}}) == "whole"))
    # save versions
    out.append(("an equal save version loads",
                ps.state_version_error(Path("x"), "0x9a590000", "0x9A590000", ps.FORK_APP) is None))
    why = ps.state_version_error(Path("x"), "0x9a590000", "0x9a5d0000", ps.FORK_APP)
    out.append(("another save version is refused, naming the old-base build",
                bool(why) and "PCSX2_AGENT_APP=" in why and "build-x64-base-v2.9.114" in why))
    return out


def no_emulator() -> None:
    """The emulator rules: never start beside another run (lock held or a PCSX2 process)."""
    if ps.RUN_LOCK.exists() or ps.emulator_running():
        sys.exit(f"another emulator run is on (lock {ps.RUN_LOCK} or a PCSX2 process): try again later")


def machine(c) -> dict:
    st = c.call("state")
    h = c.call("hash_regions", regions=["ee_ram", "ee_scratch", "vu0_data", "vu1_data", "iop_ram"])
    return {"vsync": st["vsync"], "tick": st["tick"], "ee_cycle": st["ee_cycle"], "pc": st["pc"],
            "hashes": h["regions"]}


def boot(out_dir: Path, ticks: int, report: dict) -> list[tuple[str, bool]]:
    out = []
    no_emulator()
    with ps.ForkSession(None, log_dir=out_dir / "boot", boundary_timeout=180.0) as s:
        c = s._client
        report["boot"] = {"app": str(s.app), "hello": s.hello, "identity": s.identity, "versions": s.versions,
                          "profile_check": s.profile_check, "root": str(s.root)}
        try:
            report["boot"]["config"] = c.call("config").get("config")
        except Exception as e:  # noqa: BLE001
            report["boot"]["config"] = {"error": str(e)}
        first = machine(c)
        c0 = s.u32(ps.FRAME_COUNTER)
        counters = s.step(ticks)
        after = machine(c)
        report["boot"].update(first=first, after=after, counter_start=c0, counter_end=counters[-1],
                              phase=ps.read_phase(s))
        out.append((f"power-on boot reached the loop top (pc {first['pc']})",
                    int(str(first["pc"]), 16) == ps.LOOP_TOP))
        out.append((f"step({ticks}): the loop counter +1 per step ({c0} -> {counters[-1]})",
                    counters == list(range(c0 + 1, c0 + ticks + 1)) and s.frames_stepped == ticks))
        out.append((f"engine ticks advanced by {ticks}", after["tick"] - first["tick"] == ticks))
        snap = s.snapshot(out_dir / "boot/snap")
        files = sorted(p.name for p in (out_dir / "boot/snap").iterdir())
        report["boot"]["snapshot"] = {"files": files, "save_version": snap.get("save_version"),
                                      "timing": snap.get("timing"), "config": snap.get("config")}
        out.append((f"snapshot files {files}",
                    {"state.p2s", "snapshot.json", "eeMemory.bin", "original.png"} <= set(files)))
        out.append(("snapshot.json records timing and config", "timing" in snap and "config" in snap))
        keep_dir = s.keep_dir
        report["boot"]["keep_dir"] = str(keep_dir)
    out.append(("no emulator left running", not ps.emulator_running() and not ps.RUN_LOCK.exists()))
    report["boot"]["keep_dir_left"] = keep_dir.exists()
    # a state of another save version: refused before a launch (the build's version is now known).
    # slot01_title was adopted in the new format (tools/adopt_regenerated.py), so the check uses
    # a state that has no regenerated copy and keeps the old base's save version.
    old_ver = ps.ROOT / "build/startup-reference/fork-states/beats/s87/route/00_panel_no_battery/state.p2s"
    if ps.state_info_version(old_ver) == snap.get("save_version"):
        out.append((f"{old_ver.name}: an old-version state to test with", False))
        return out
    try:
        with ps.ForkSession(old_ver, log_dir=out_dir / "refuse"):
            pass  # launched: the check fails, and the session is closed again
        out.append(("an old-version state is refused before the launch", False))
    except RuntimeError as e:
        report["refusal"] = str(e)
        out.append(("an old-version state is refused before the launch",
                    "save version" in str(e) and not ps.emulator_running()))
    return out


def old_state(out_dir: Path, app: Path, report: dict) -> list[tuple[str, bool]]:
    out = []
    no_emulator()
    ref = json.loads((ps.ROOT / "build/guided_play/g01_title_newgame/start.json").read_text())
    with ps.ForkSession(ps.fork_state("slot01_title"), log_dir=out_dir / "old_state", app=app,
                        upstream_blocks=True, align=False) as s:
        start = machine(s._client)
        counters = s.step(10)
        end = machine(s._client)
        report["old_state"] = {"app": str(app), "identity": s.identity, "start": start, "end": end,
                               "counters": counters, "reference": {k: ref[k] for k in ("ee_cycle", "hashes", "pc")}}
    out.append((f"old-base start ee_cycle {start['ee_cycle']} == g01 {ref['ee_cycle']}",
                start["ee_cycle"] == ref["ee_cycle"]))
    out.append(("old-base start hashes == g01", start["hashes"] == ref["hashes"]))
    out.append((f"10 ticks stepped ({counters[0]}..{counters[-1]})", len(counters) == 10))
    out.append(("no emulator left running", not ps.emulator_running() and not ps.RUN_LOCK.exists()))
    return out


def live() -> list[tuple[str, bool]]:
    out = []
    with tempfile.TemporaryDirectory(prefix="fork-session-test-") as tmp:
        for align in (False, True):
            with ps.ForkSession(ps.fork_state("04"), log_dir=Path(tmp) / f"align{int(align)}", align=align) as s:
                loaded = s.load_state_info
                c0 = s.u32(ps.FRAME_COUNTER)
                counters = s.step(3)
                out.append((f"align={align}: state 04 loaded at the loop top",
                            int(str(loaded.get("pc")), 16) == ps.LOOP_TOP))
                out.append((f"align={align}: step(3) advances the loop counter by 1, 1, 1 ({c0} -> {counters})",
                            counters == [c0 + 1, c0 + 2, c0 + 3] and s.frames_stepped == 3))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--live", action="store_true", help="also step fork state 04 (a build that loads it)")
    ap.add_argument("--boot", action="store_true", help="power-on smoke on PCSX2_AGENT_APP (see above)")
    ap.add_argument("--ticks", type=int, default=30, help="--boot: ticks to step")
    ap.add_argument("--old-state", action="store_true", help="slot01_title on the old-base build vs g01")
    ap.add_argument("--old-app", type=Path, default=ps.FORK_REPO / "build-x64-base-v2.9.114/pcsx2-qt/PCSX2.app")
    ap.add_argument("--out", type=Path, help="a NEW folder for the live parts' outputs")
    a = ap.parse_args()
    results = unit()
    report: dict = {}
    if a.boot or a.old_state:
        if a.out is None or a.out.exists():
            ap.error("--out must name a new folder")
        a.out.mkdir(parents=True)
    if a.boot:
        results += boot(a.out, a.ticks, report)
    if a.old_state:
        results += old_state(a.out, a.old_app, report)
    if a.live:
        results += live()
    if report:
        (a.out / "result.json").write_text(json.dumps(report, indent=1, default=str) + "\n")
    for name, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    passed = sum(ok for _, ok in results)
    print(f"{passed}/{len(results)} checks passed")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
