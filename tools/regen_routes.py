#!/usr/bin/env python3
"""Regenerate the state-rooted route recordings on another emulator build, open loop.

The save states of the route oracle sets (build/startup-reference/fork-states slots 02..04 and
08/12/14, the canonical route chain build/fork_refs/{s87,c10,aimfire}, the level recordings
build/fork_refs/levels-recordings-*, boss_fight_20261030, area15_arrival_20261030) were made on
PCSX2 v2.9.114 and load only in that version.  Each was recorded CLOSED LOOP (a policy read memory
every tick), but what reached the emulator is stored, so this tool repeats it OPEN LOOP, one item
per fresh process, from the state the target build saved for the item before it, and compares.

What one route beat did (tools/route_capture.run_beat; the port's capture_boss_fight /
capture_area15_arrival are the same shape), and what this tool repeats, in order:
  1. a session on the source state (pcsx2_session.ForkSession: hidden, paused load, `-elf`, the
     tick PC at the loop top, the pad cleared, renderer and MTVU as the beat's launch.log says,
     upstream blocks, split probe blocks), aligned by one tick stop (a state saved at the loop top
     stops at once without executing);
  2. `lead_in_frames` whole frames with the pad as the session left it (cleared);
  3. route_capture.Route: row 0 read, then for every beat frame f the pad changes the trace lists
     at f (`inputs`, in order: Route.set_pad sends only changes, so the list is exactly what was
     sent), with the trace's `v263_pad_corrections` applied as Route applied them, then one frame;
     `frames` includes the recorded tail;
  4. the pad set to neutral and the exact `state_save` (ForkSession.snapshot).
Reads (PINE / step_ticks prefetch) do not run the machine.  No recorded set armed a probe, a
breakpoint or a memory write on these beats (teleports are empty in every trace; the levels
policy refused writes); the recorders' optional diagnostics (route_lanes --rand-log /
--hash-capture, capture_boss_fight's replay tables) were separate runs, not these beats.

Items besides route beats:
  slots/opening  fork_states.opening_pass from slot01_title: Cross at tick 125, neutral pads at
                 9, 129, 249 and at the NEW GAME commit (267), the movie played, snapshots at
                 843 / 1867 / 1987 in the same run -> slot02_opening, slot03_fade_in,
                 slot04_first_control (the base and phase generations were the same inputs and
                 have equal EE memory: the phase keys are clones of the regenerated files).
  slots/status   fork_states.cmd_status (phase generation) from route 02_elevator_refusal: its
                 logged inputs (fork-states/logs/phase/status/trace.json), snapshots at frames
                 427 / 469 / 485 -> phase/slot08_battery_prompt, slot12_status_root,
                 slot14_status_hub.
  area15_arrival_20261030/s87/route_a15a/a15a_src  the port's capture_area15_arrival: from
                 a19d_19_flights, 2 frames, then a19d_20_door50's inputs for frames 0..525.

Compared per item: per frame, every row field the trace recorded that route_capture.decode also
produces (counter, position, camera, phase, owners ...), and at each save point the snapshot's
EE RAM sha256 (`ee_sha256`), the scratchpad and GS images by sha256 (against the original
folder's files), main_loop_counter, vsync_counter, fork_vsync, fork_tick, frame_index, field and
the displayed field's hash.  An item that differs stops its branch: its descendants are
reported as blocked.

Output (ignored, disc-derived, never inside the original folders):
  build/fork_refs_agent/<path under build/fork_refs>/   state.p2s, state.p2s.json, regen.json
  build/startup-reference/agent-states/<manifest key>/  the slots: state.p2s(.json), regen.json
  build/pcsx2_agent_migration/routes/validate/<item>/regen.json   --old-base validation (the
      original source states on the old-base build; no state kept)
The big data files (eeMemory.bin, gs.bin, scratchpad.bin, original.png) are not written again:
equal by sha256 means the original files ARE the regenerated data.

    # macOS arm64 host, decomp .venv; hidden, under the run lock build/.pcsx2.lock
    .venv/bin/python tools/regen_routes.py list [--set s87]
    .venv/bin/python tools/regen_routes.py run --old-base --only s87/route/00_panel_no_battery
    .venv/bin/python tools/regen_routes.py run [--set slots,s87] [--from ITEM] [--only ITEM,...] [--limit N]
    .venv/bin/python tools/regen_routes.py report [--old-base]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OLD_BASE_APP = (Path(os.environ.get('PCSX2_AGENT_REPO') or Path.home() / 'Developer/pcsx2-agent')
                / 'build-x64-base-v2.9.114/pcsx2-qt/PCSX2.app')
if '--old-base' in sys.argv:                       # read by pcsx2_session at import
    os.environ['PCSX2_AGENT_APP'] = str(OLD_BASE_APP)
sys.path.insert(0, str(HERE))
import pcsx2_session as session  # noqa: E402
from pcsx2_session import ForkSession, PAD  # noqa: E402

REFS = ROOT / 'build/fork_refs'
FORK_STATES = ROOT / 'build/startup-reference/fork-states'
STATES_OUT = ROOT / 'build/startup-reference/agent-states'
REFS_OUT = ROOT / 'build/fork_refs_agent'
WORK = ROOT / 'build/pcsx2_agent_migration/routes'
VALIDATE_OUT = WORK / 'validate'
SETS = ['slots', 's87', 'c10', 'aimfire', 'levels', 'boss_fight_20261030', 'area15_arrival_20261030']
LOCK_WAIT = 4 * 3600.0
BOUNDARY_TIMEOUT = 900.0          # a blocking movie plays inside one tick
SNAP_KEYS = ('main_loop_counter', 'vsync_counter', 'fork_vsync', 'fork_tick', 'frame_index', 'field')
CARD_GROUPS = ('route_k00', 'route_k01')   # levels-recordings-20261102-1: run with a constructed card
OPENING_PADS = {9: 0, 125: PAD['CROSS'], 129: 0, 249: 0, 267: 0}
OPENING_SAVES = {843: 'slot02_opening', 1867: 'slot03_fade_in', 1987: 'slot04_first_control'}
STATUS_SAVES = {427: 'phase/slot08_battery_prompt', 469: 'phase/slot12_status_root',
                485: 'phase/slot14_status_hub'}
A15_SRC = 'area15_arrival_20261030/s87/route_a15a/a15a_src'
A19D = 'levels-recordings-20261018-19/s87/route_a19d'


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, indent=1) + '\n')
    tmp.replace(path)


def clone(src: Path, dst: Path) -> None:
    """A copy sharing its blocks with the source (APFS clone)."""
    import subprocess
    if subprocess.run(['cp', '-c', str(src), str(dst)], capture_output=True).returncode != 0:
        shutil.copyfile(src, dst)


# -- the items ------------------------------------------------------------------------

class Item:
    """One regeneration unit: a session from one source state, one or more save points."""

    def __init__(self, key: str, kind: str, set_name: str, source: str | None, outputs: dict,
                 originals: dict, trace: Path | None = None, why_not: str | None = None,
                 recorded_source: Path | None = None):
        self.key, self.kind, self.set, self.source = key, kind, set_name, source
        self.recorded_source = recorded_source     # the file the recording loaded (validation runs)
        self.outputs = outputs          # save point -> output key (a fork_refs path or a manifest key)
        self.originals = originals      # output key -> original folder
        self.trace, self.why_not = trace, why_not


def set_of(rel: str) -> str:
    top = rel.split('/')[0]
    return 'levels' if top.startswith('levels-recordings-') else top


def beat_folders() -> list[Path]:
    tops = [REFS / s for s in ('s87', 'c10', 'aimfire', 'boss_fight_20261030', 'area15_arrival_20261030')]
    tops += sorted(REFS.glob('levels-recordings-*'))
    out = []
    for top in tops:
        for t in sorted(top.rglob('trace.json')):
            if {'_failed', '_attempts', 'logs'} & set(t.relative_to(top).parts[:-1]):
                continue
            out.append(t.parent)
    return out


def discover() -> tuple[dict[str, Item], list[str]]:
    """Every item, keyed; and the keys in an order where every source comes first."""
    items: dict[str, Item] = {}
    folders = beat_folders()
    by_inode = {}
    for f in folders:
        if (f / 'state.p2s').exists():
            by_inode[(f / 'state.p2s').stat().st_ino] = str(f.relative_to(REFS))
    for key in ('slot01_title', 'slot04_first_control'):
        by_inode.setdefault((FORK_STATES / key / 'state.p2s').stat().st_ino, 'slot:' + key)
    by_inode.setdefault((FORK_STATES / 'phase/slot04_first_control/state.p2s').stat().st_ino,
                        'slot:slot04_first_control')
    items['slots/opening'] = Item('slots/opening', 'opening', 'slots', 'slot:slot01_title',
                                  {t: k for t, k in OPENING_SAVES.items()},
                                  {k: FORK_STATES / k for k in OPENING_SAVES.values()},
                                  recorded_source=FORK_STATES / 'slot01_title/state.p2s')
    status_trace = FORK_STATES / 'logs/phase/status/trace.json'
    items['slots/status'] = Item('slots/status', 'status', 'slots', 's87/route/02_elevator_refusal',
                                 dict(STATUS_SAVES), {k: FORK_STATES / k for k in STATUS_SAVES.values()},
                                 trace=status_trace,
                                 recorded_source=REFS / 's87/route/02_elevator_refusal/state.p2s')
    items['slots/roger'] = Item('slots/roger', 'none', 'slots', None, {},
                                {'slot15_roger_encounter': FORK_STATES / 'slot15_roger_encounter'},
                                why_not='memory write: the player position is written (teleport into '
                                        'the Roger trigger); no pad path')
    for f in folders:
        rel = str(f.relative_to(REFS))
        d = json.loads((f / 'trace.json').read_text())
        if not (f / 'state.p2s').exists():
            items[rel] = Item(rel, 'none', set_of(rel), None, {}, {rel: f},
                              why_not='no state: a copy of another recording\'s rows (a19d_20_door50\'s '
                                      'tail), nothing to regenerate')
            continue
        src = session.recorded_path(d['source_state'])
        source = by_inode.get(src.stat().st_ino) if src.exists() else None
        why = None
        if any(g in f.parts for g in CARD_GROUPS):
            why = 'constructed card: the run put a constructed memory card in slot 1 (route_capture.SESSION_KW)'
        elif d.get('teleports'):
            why = 'memory write (teleport)'
        elif source is None:
            why = f'source state not found among the regenerable items: {src}'
        items[rel] = Item(rel, 'beat' if why is None else 'none', set_of(rel), source,
                          {d['frames']: rel}, {rel: f}, trace=f / 'trace.json', why_not=why,
                          recorded_source=src if src.exists() else None)
    a15 = items.get(A15_SRC)
    if a15 is None:
        f = REFS / A15_SRC
        items[A15_SRC] = Item(A15_SRC, 'a15src', 'area15_arrival_20261030', f'{A19D}/a19d_19_flights',
                              {526: A15_SRC}, {A15_SRC: f}, trace=REFS / A19D / 'a19d_20_door50/trace.json',
                              recorded_source=REFS / A19D / 'a19d_19_flights/state.p2s')
    # order: depth-first from the roots, sources first
    order, seen = [], set()

    def visit(k: str) -> None:
        if k in seen or k not in items:
            return
        seen.add(k)
        s = items[k].source
        if s and s in items:
            visit(s)
        order.append(k)
    for k in sorted(items, key=lambda k: (SETS.index(items[k].set), k)):
        visit(k)
    return items, order


def source_item(items: dict, src: str | None) -> str | None:
    """The item whose output a source names (a slot key or a beat path)."""
    if src is None:
        return None
    if src == 'slot:slot01_title':
        return None
    if src == 'slot:slot04_first_control':
        return 'slots/opening'
    for k, it in items.items():
        if src in it.outputs.values():
            return k
    return None


def out_dir(output: str, old_base: bool) -> Path:
    if old_base:
        return VALIDATE_OUT / output.replace('/', '__')
    if output.startswith('slot') or output.startswith('phase/'):
        return STATES_OUT / output
    return REFS_OUT / output


def source_state(src: str, old_base: bool, items: dict) -> Path:
    """The state an item starts from: the original (validation) or this build's regenerated one."""
    if src.startswith('slot:'):
        key = src[5:]
        if old_base:
            return FORK_STATES / key / 'state.p2s'
        return STATES_OUT / key / 'state.p2s'
    if old_base:
        if src.startswith('phase/') or src.startswith('slot'):
            return FORK_STATES / src / 'state.p2s'
        return REFS / src / 'state.p2s'
    return out_dir(src, False) / 'state.p2s'


def verdict(output: str, old_base: bool) -> dict | None:
    p = out_dir(output, old_base) / 'regen.json'
    return json.loads(p.read_text()) if p.exists() else None


# -- configuration from the recording --------------------------------------------------

def launch_info(folder: Path, name: str, trace: Path | None) -> dict:
    """MTVU and renderer of the recording session, from its launch.log (the newest one at or
    before the trace, in a `logs/<name>/` folder of the set)."""
    if trace is None:
        return {}
    t_mtime = trace.stat().st_mtime
    cands = []
    p = folder
    for _ in range(4):
        p = p.parent
        d = p / 'logs' / name / 'launch.log'
        if d.exists():
            cands.append(d)
    best = None
    for c in cands:
        m = c.stat().st_mtime
        if m <= t_mtime + 5 and (best is None or m > best.stat().st_mtime):
            best = c
    if best is None and cands:
        best = cands[0]
    if best is None:
        return {}
    h = json.loads(best.read_text()).get('hello', {})
    return dict(launch_log=str(best.relative_to(ROOT)), mtvu=h.get('mtvu'), renderer=h.get('renderer'),
                blocks=json.loads(best.read_text()).get('blocks', 'upstream'))


# -- comparisons ----------------------------------------------------------------------

def row_diff(want: dict, got: dict) -> list[str]:
    return [k for k in want if k != 'f' and k in got and want[k] != got[k]]


class Rows:
    """Per-frame comparison of the replayed rows with the recorded ones."""

    def __init__(self, recorded: list | None, offset: int = 0):
        self.rec, self.offset = recorded, offset
        self.compared = 0
        self.first = None
        self.keys: set = set()

    def check(self, f: int, row: dict) -> None:
        if self.rec is None or self.first is not None:
            return
        i = f + self.offset
        if i >= len(self.rec):
            return
        want = self.rec[i]
        bad = row_diff(want, row)
        self.keys |= {k for k in want if k in row and k != 'f'}
        if bad:
            self.first = dict(frame=f, keys=bad[:12],
                              recorded={k: want[k] for k in bad[:4]}, replayed={k: row[k] for k in bad[:4]})
        else:
            self.compared += 1

    def result(self) -> dict:
        return dict(compared=self.compared, recorded=None if self.rec is None else len(self.rec),
                    fields=len(self.keys), first_difference=self.first)


def compare_snapshot(info: dict, tmp: Path, orig: Path, mtvu: bool | None) -> dict:
    want = json.loads((orig / 'snapshot.json').read_text())
    # snapshots before 2026-10-10 kept the displayed field's facts under "field" (a dict): not the game word
    eq = {k: info.get(k) == want.get(k) for k in SNAP_KEYS if k in want and not isinstance(want[k], dict)}
    eq['ee_sha256'] = info['ee_sha256'] == want['ee_sha256']
    shas = dict(ee=info['ee_sha256'], scratchpad=sha(tmp / 'scratchpad.bin'), gs=sha(tmp / 'gs.bin'))
    if (orig / 'scratchpad.bin').exists():
        eq['scratchpad'] = shas['scratchpad'] == sha(orig / 'scratchpad.bin')
    iop_diff = None
    if (orig / 'state.p2s').exists() and (tmp / 'state.p2s').exists():
        # IOP memory, read out of both state files (the snapshots keep no IOP image): added
        # 2026-12-06 after five beats with equal EE memory turned out to differ here.
        from adopt_regenerated import raw_entry  # noqa: PLC0415
        a, b = raw_entry(orig / 'state.p2s', 'iopMemory.bin'), raw_entry(tmp / 'state.p2s', 'iopMemory.bin')
        eq['iop_memory'] = a == b
        if a != b:
            d = [i for i in range(min(len(a), len(b))) if a[i] != b[i]]
            iop_diff = dict(bytes=len(d), offsets=d[:24])
    gs_eq = sha(orig / 'gs.bin') == shas['gs'] if (orig / 'gs.bin').exists() else None
    gs_diff = None
    if gs_eq is False:           # where: the image is a small register header + the 4 MiB local memory
        a, b = (orig / 'gs.bin').read_bytes(), (tmp / 'gs.bin').read_bytes()
        diff = [i for i in range(min(len(a), len(b))) if a[i] != b[i]] if len(a) == len(b) else None
        head = len(a) - (4 << 20)
        gs_diff = dict(sizes=[len(a), len(b)]) if diff is None else dict(
            bytes=len(diff), first=diff[0], last=diff[-1], header_bytes=sum(1 for i in diff if i < head),
            header_offsets=[i for i in diff if i < head][:16])
    wf, gf = want.get('gs_field') or want.get('field'), info.get('gs_field') or {}
    field_eq = (isinstance(wf, dict) and wf.get('rgba_xxh3') == gf.get('rgba_xxh3')) if wf else None
    # The GS local memory image is reported, not judged: on the old-base build itself, replays whose
    # EE RAM, scratchpad, counters, every row and the displayed field equal the recording still
    # differ in ~100 KB of GS memory outside the displayed buffer (validation 2026-12-06, route 00,
    # 13, br_03, slot03), so the recorded gs.bin is one host-timed sample.  With MTVU on the
    # displayed field follows host timing too (pcsx2_session.ForkSession).
    info_only = dict(gs=gs_eq)
    if mtvu:
        info_only['displayed_field'] = field_eq
    elif field_eq is not None:
        eq['displayed_field'] = field_eq
    return dict(equal=eq, informational=info_only, sha256=shas, gs_difference=gs_diff, iop_difference=iop_diff,
                recorded={k: want.get(k) for k in SNAP_KEYS + ('ee_sha256',)},
                replayed={k: info.get(k) for k in SNAP_KEYS + ('ee_sha256',)})


# -- running --------------------------------------------------------------------------

def open_session(state: Path, log_dir: Path, cfg: dict, label: str) -> ForkSession:
    return ForkSession(state, log_dir=log_dir, mtvu=cfg.get('mtvu'), renderer=cfg.get('renderer') or 13,
                       upstream_blocks=True, probe_blocks='split', lock_wait=LOCK_WAIT,
                       boundary_timeout=BOUNDARY_TIMEOUT, lease_s=6 * 3600, label=label)


def save_point(s, it: Item, output: str, old_base: bool, cfg: dict, res: dict) -> dict:
    tmp = WORK / 'tmp' / output.replace('/', '__')
    if tmp.exists():
        shutil.rmtree(tmp)
    info = s.snapshot(tmp)
    cmp = compare_snapshot(info, tmp, it.originals[output], s.hello.get('mtvu'))
    cmp['identity'] = {k: info.get(k) for k in ('fork_rev', 'save_version')}
    out = out_dir(output, old_base)
    out.mkdir(parents=True, exist_ok=True)
    if old_base:
        cmp['state'] = dict(sha256=sha(tmp / 'state.p2s'), bytes=(tmp / 'state.p2s').stat().st_size, kept=False)
    else:
        for name in ('state.p2s', 'state.p2s.json'):
            if (tmp / name).exists():
                shutil.move(str(tmp / name), out / name)
        cmp['state'] = dict(file='state.p2s', sha256=sha(out / 'state.p2s'), bytes=(out / 'state.p2s').stat().st_size)
    shutil.rmtree(tmp)                           # the scratch snapshot (bins, png): absolute, ours
    cmp['gs_field'] = info.get('gs_field')
    res['saves'][output] = cmp
    return cmp


def replay(it: Item, items: dict, old_base: bool, drops: tuple = ()) -> dict:
    src_key = it.source
    state = it.recorded_source if old_base else source_state(src_key, False, items)
    if not state.exists():
        raise FileNotFoundError(f'{it.key}: source state {state} missing')
    folder = next(iter(it.originals.values()))
    cfg: dict = {}
    trace = json.loads(it.trace.read_text()) if it.trace else None
    if it.kind == 'beat':
        cfg = launch_info(folder, folder.name, it.trace)
    elif it.kind == 'opening':
        cfg = dict(mtvu=None, renderer=13, note='fork_states sessions: the ini\'s MTVU (on)')
    elif it.kind == 'status':
        cfg = dict(mtvu=None, renderer=13, note='fork_states sessions: the ini\'s MTVU (on)')
    elif it.kind == 'a15src':
        lg = REFS / 'area15_arrival_20261030/s87/logs/launch.log'
        if lg.exists():
            h = json.loads(lg.read_text()).get('hello', {})
            cfg = dict(launch_log=str(lg.relative_to(ROOT)), mtvu=h.get('mtvu'), renderer=h.get('renderer'))
    if cfg.get('mtvu') is None and it.kind in ('opening', 'status'):
        pass
    elif cfg.get('mtvu') is None:
        cfg['mtvu'] = False
        cfg['note'] = 'no launch.log found: route_capture\'s default (MTVU off)'
    res: dict = dict(item=it.key, kind=it.kind, old_base=old_base, config=cfg, source=src_key,
                     source_state=dict(file=str(state.relative_to(ROOT)), sha256=sha(state)),
                     original={o: str(p.relative_to(ROOT)) for o, p in it.originals.items()}, saves={})
    t0 = time.time()
    import route_capture as rc
    log_dir = WORK / 'logs' / ('old' if old_base else 'new') / it.key.replace('/', '__')
    with open_session(state, log_dir, cfg, f'regen_routes {it.key}') as s:
        res['identity'] = dict(s.identity)
        res['session'] = dict(mtvu=s.hello.get('mtvu'), renderer=s.hello.get('renderer'),
                              blocks='upstream' if s.upstream_blocks else 'canonical')
        if it.kind == 'opening':
            for n in range(max(it.outputs) + 1):
                if n in it.outputs:
                    save_point(s, it, it.outputs[n], old_base, cfg, res)
                    if n == max(it.outputs):
                        break
                if n in OPENING_PADS:
                    s.pad(OPENING_PADS[n])
                s.step(1)
            res['frames'] = s.frames_stepped
        else:
            if it.kind == 'beat':
                lead, frames, inputs = int(trace.get('lead_in_frames') or 0), trace['frames'], trace['inputs']
                fix = trace.get('v263_pad_corrections')
                rows = Rows(trace.get('rows'))
            elif it.kind == 'status':
                lead, frames, inputs, fix = 0, max(it.outputs), trace['inputs'], None
                rows = Rows(trace.get('rows'))
            else:                                    # a15src
                lead, frames, fix = 2, 526, None
                inputs = [i for i in trace['inputs'] if i['f'] < 526]
                rows = Rows(trace.get('rows'))
            res.update(lead_in=lead, frames=frames, inputs=len(inputs), pad_corrections=bool(fix),
                       replayed_dropouts=list(drops))
            fix = [{k: v for k, v in c.items() if k in ('kind', 'f', 'frames')} for c in (fix or [])]
            fix += [dict(kind='drop', f=f, frames=1, why='a pad read dropout of the recording') for f in drops]
            if lead:
                s.step(lead)
            r = rc.Route(s)
            if fix:
                r.pad_fix = fix
            r.begin()
            rows.check(0, r.rows[0])
            by_f: dict[int, list] = {}
            for i in inputs:
                by_f.setdefault(i['f'], []).append(i)
            for f in range(frames + 1):
                if f in it.outputs and it.kind != 'beat':
                    save_point(s, it, it.outputs[f], old_base, cfg, res)
                for i in by_f.get(f, ()):
                    r.set_pad(i['buttons'], i['lx'], i['ly'])
                if f == frames:
                    break
                r.step(1)
                rows.check(f + 1, r.rows[-1])
            if it.kind == 'beat':
                r.set_pad(0)                         # Route.save: neutral, then the snapshot
                save_point(s, it, it.outputs[frames], old_base, cfg, res)
            res['rows'] = rows.result()
            if rows.first is not None:          # the replayed rows of a differing run, for the diagnosis
                log_dir.mkdir(parents=True, exist_ok=True)
                tag = '_'.join(str(x) for x in drops) or 'plain'
                (log_dir / f'rows_{tag}.json').write_text(json.dumps(r.rows, separators=(',', ':')) + '\n')
                res['rows']['replayed_rows'] = str((log_dir / f'rows_{tag}.json').relative_to(ROOT))
            res['inputs_replayed_equal'] = r.inputs == [{k: i[k] for k in ('f', 'buttons', 'lx', 'ly')}
                                                        for i in inputs]
    res['seconds'] = round(time.time() - t0, 1)
    ok_saves = all(all(v['equal'].values()) for v in res['saves'].values())
    ok_rows = res.get('rows', {}).get('first_difference') is None
    res['identical'] = bool(res['saves']) and ok_saves and ok_rows
    if not res['identical']:
        res['differs'] = dict(rows=res.get('rows', {}).get('first_difference'),
                              saves={o: [k for k, v in c['equal'].items() if not v] for o, c in res['saves'].items()})
    return res


DROP_OFFSETS = (3, 2, 4)        # a neutral read at row R comes from a drop at beat input frame R - 3


def summary(res: dict) -> str:
    if res['identical']:
        return 'identical'
    fd = (res.get('rows') or {}).get('first_difference')
    if fd:
        return f'row {fd["frame"]} {fd["keys"][:4]}'
    return str((res.get('differs') or {}).get('saves'))


def dropout_search(it: Item, items: dict, a, res: dict) -> dict:
    """The old fork's recordings hold pad read dropouts that do not repeat (docs/PCSX2_FORK.md
    "Pad read dropouts": one frame where the game's pad read returned nothing; the fork's own
    were host-timed).  When a replay leaves the recorded rows at row R with nothing else
    different before, a one-frame neutral pad at R - 3 (then R - 2, R - 4) is tried, as
    route_capture's V263_PAD_CORRECTIONS replay v2.6.3 dropouts; kept only when EVERY row and
    the end machine are then equal.  Still pad input only; listed as replayed_dropouts."""
    drops: tuple = ()
    while (not res['identical'] and it.kind == 'beat' and a.dropouts and len(drops) < a.max_dropouts
           and (res.get('rows') or {}).get('first_difference')):
        row = res['rows']['first_difference']['frame']
        found = None
        for off in DROP_OFFSETS:
            f = row - off
            if f < 0 or f in drops:
                continue
            print(f'{it.key}: rows leave the recording at {row}; trying a recorded dropout at f{f}', flush=True)
            t = replay(it, items, a.old_base, drops + (f,))
            fd = (t.get('rows') or {}).get('first_difference')
            if t['identical'] or (fd and fd['frame'] > row):
                found = t
                drops = drops + (f,)
                break
        if found is None:
            res['dropout_search'] = dict(tried_at_row=row, offsets=DROP_OFFSETS, result='no single neutral frame '
                                         'makes the rows follow the recording')
            return res
        res = found
    return res


def finish(it: Item, res: dict, old_base: bool) -> None:
    """regen.json per output; the phase/base slot clones."""
    for output, cmp in res['saves'].items():
        doc = dict(res, output=output, this_save=cmp)
        doc.pop('saves', None)
        doc['identical'] = res['identical']
        write_json(out_dir(output, old_base) / 'regen.json', doc)
    if it.kind == 'opening' and not old_base:
        for key in OPENING_SAVES.values():
            src, dst = STATES_OUT / key, STATES_OUT / 'phase' / key
            if dst.exists():
                continue
            dst.mkdir(parents=True)
            for name in ('state.p2s', 'state.p2s.json'):
                if (src / name).exists():
                    clone(src / name, dst / name)
            doc = json.loads((src / 'regen.json').read_text())
            want = json.loads((FORK_STATES / 'phase' / key / 'snapshot.json').read_text())
            doc['phase_clone'] = dict(of=key, phase_ee_sha256_equal=want['ee_sha256'] == doc['this_save']['recorded'][
                'ee_sha256'], note='the base and phase generations ran the same inputs; equal EE memory')
            doc['original'] = {f'phase/{key}': str((FORK_STATES / 'phase' / key).relative_to(ROOT))}
            write_json(dst / 'regen.json', doc)


def line(it: Item, res: dict) -> str:
    saves = ', '.join(f'{o.split("/")[-1]} {"=" if all(c["equal"].values()) else "DIFF " + str([k for k, v in c["equal"].items() if not v])}'
                      for o, c in res['saves'].items())
    rows = res.get('rows')
    rs = f'rows {rows["compared"]}/{rows["recorded"]}' if rows else ''
    if rows and rows['first_difference']:
        rs += f' first diff frame {rows["first_difference"]["frame"]} {rows["first_difference"]["keys"][:6]}'
    return (f'{it.key}: {"IDENTICAL" if res["identical"] else "DIFFERS"} ({saves}; {rs}; mtvu '
            f'{res["session"]["mtvu"]}; {res["seconds"]} s)')


def state_of(items: dict, key: str, old_base: bool) -> str:
    """done / differs / blocked / ready / skip."""
    it = items[key]
    if it.kind == 'none':
        return 'skip'
    vs = [verdict(o, old_base) for o in it.outputs.values()]
    if all(v is not None for v in vs):
        return 'done' if all(v.get('identical') for v in vs) else 'differs'
    if old_base:
        return 'ready'
    src = source_item(items, it.source)
    if src is None:
        return 'ready' if source_state(it.source, False, items).exists() else 'blocked'
    st = state_of(items, src, False)
    return 'ready' if st == 'done' else 'blocked'


def selection(items: dict, order: list, a) -> list:
    keys = order
    if a.set:
        want = set(a.set.split(','))
        keys = [k for k in keys if items[k].set in want or k.split('/')[0] in want]
    if a.only:
        pre = a.only.split(',')
        keys = [k for k in keys if any(k == p or k.startswith(p.rstrip('/') + '/') for p in pre)]
    if a.first:
        if a.first not in keys:
            sys.exit(f'--from {a.first}: not in the selection')
        keys = keys[keys.index(a.first):]
    return keys


def cmd_list(a) -> int:
    items, order = discover()
    for k in selection(items, order, a):
        it = items[k]
        print(f'{state_of(items, k, a.old_base):8} {k}  <- {it.source}' + (f'  [{it.why_not}]' if it.why_not else ''))
    return 0


def cmd_run(a) -> int:
    items, order = discover()
    keys = selection(items, order, a)
    done = 0
    for k in keys:
        it = items[k]
        st = state_of(items, k, a.old_base)
        if a.redo and st in ('done', 'differs'):
            st = 'ready'                    # validation outputs only (refused for the new build)
        if st == 'skip':
            continue
        if st == 'done':
            print(f'{k}: already regenerated, identical', flush=True)
            continue
        if st == 'differs' and a.retry_differing and not a.old_base:
            stamp = time.strftime('%Y%m%d-%H%M%S')
            for o in it.outputs.values():          # this tool's own differing output, kept as a record
                d = out_dir(o, False)
                if (d / 'regen.json').exists():
                    (d / 'regen.json').rename(d / f'regen.differs-{stamp}.json')
                for name in ('state.p2s', 'state.p2s.json'):
                    if (d / name).exists():
                        (d / name).unlink()
            st = 'ready'
        if st == 'differs':
            print(f'{k}: an earlier regeneration differs (see its regen.json); branch stopped', flush=True)
            continue
        if st == 'blocked':
            print(f'{k}: blocked (its source {it.source} is not regenerated identical)', flush=True)
            continue
        if a.limit is not None and done >= a.limit:
            break
        free = shutil.disk_usage(ROOT).free
        if free < a.min_free_gb * (1 << 30):
            print(f'stopping: {free / (1 << 30):.1f} GiB free, under {a.min_free_gb} GiB', flush=True)
            return 2
        try:
            res = replay(it, items, a.old_base)
            tries = [summary(res)]
            # The fork's own pad read dropouts are host-timed and do not repeat (docs/PCSX2_FORK.md
            # "Pad read dropouts"): a replay that differs is run again as it was before anything else.
            while not res['identical'] and len(tries) < a.tries:
                print(f'{k}: differs ({tries[-1]}); running it again', flush=True)
                res = replay(it, items, a.old_base)
                tries.append(summary(res))
            res = dropout_search(it, items, a, res)
            res['attempts'] = tries + ([summary(res)] if res.get('replayed_dropouts') else [])
        except Exception as e:  # noqa: BLE001  (a session failure, not a verdict)
            print(f'{k}: ERROR {type(e).__name__}: {e}', flush=True)
            if a.stop_on_error:
                return 3
            continue
        finish(it, res, a.old_base)
        print(line(it, res), flush=True)
        done += 1
    return 0


def cmd_report(a) -> int:
    items, order = discover()
    keys = selection(items, order, a)
    per: dict = {}
    for k in keys:
        it = items[k]
        st = state_of(items, k, a.old_base)
        d = per.setdefault(it.set, {'identical': [], 'differs': [], 'skip': [], 'blocked': [], 'ready': []})
        d[{'done': 'identical'}.get(st, st)].append(k)
    size = sum(p.stat().st_size for p in list(REFS_OUT.rglob('state.p2s')) + list(STATES_OUT.rglob('state.p2s'))
               if p.is_file() and not p.is_symlink()) if not a.old_base else 0
    for s in SETS:
        d = per.get(s)
        if not d:
            continue
        print(f'{s}: identical {len(d["identical"])}, differs {len(d["differs"])}, not replayable {len(d["skip"])}, '
              f'blocked {len(d["blocked"])}, pending {len(d["ready"])}')
        for k in d['differs']:
            v = [verdict(o, a.old_base) for o in items[k].outputs.values()]
            v = next(x for x in v if x and not x.get('identical'))
            print(f'  DIFFERS {k}: {v.get("differs")}')
        reasons: dict = {}
        for k in d['skip']:
            reasons.setdefault(items[k].why_not, []).append(k)
        for why, ks in reasons.items():
            print(f'  not replayable ({len(ks)}): {why}: {", ".join(x.split("/")[-1] for x in ks[:12])}'
                  + (' ...' if len(ks) > 12 else ''))
    if size:
        print(f'states written: {size / (1 << 20):.0f} MiB (agent-states includes the coordinator\'s title)')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='command', required=True)
    for name, fn in (('list', cmd_list), ('run', cmd_run), ('report', cmd_report)):
        p = sub.add_parser(name)
        p.add_argument('--set', help=f'comma list of {SETS} (or a top folder of build/fork_refs)')
        p.add_argument('--only', help='comma list of item keys or key prefixes')
        p.add_argument('--from', dest='first', help='start at this item (in chain order)')
        p.add_argument('--old-base', action='store_true',
                       help='validation: the ORIGINAL source states on the old-base build (no state kept)')
        if name == 'run':
            p.add_argument('--limit', type=int, help='at most N items this run')
            p.add_argument('--min-free-gb', type=float, default=8.0)
            p.add_argument('--stop-on-error', action='store_true')
            p.add_argument('--dropouts', action='store_true',
                           help='diagnosis only: search for a pad read dropout of the RECORDING (a neutral '
                                'frame it had and the replay lacks); off by default, since a match found '
                                'this way adds input the recording did not send')
            p.add_argument('--max-dropouts', type=int, default=3)
            p.add_argument('--redo', action='store_true', help='with --old-base: run validated items again')
            p.add_argument('--tries', type=int, default=3, help='plain replays of an item that differs')
            p.add_argument('--retry-differing', action='store_true',
                           help='run again the items whose regeneration differed (their regen.json is kept '
                                'as regen.differs-<time>.json, their state removed)')
        p.set_defaults(run=fn)
    a = ap.parse_args()
    if getattr(a, 'redo', False) and not a.old_base:
        ap.error('--redo is for --old-base validation only: a regenerated state is never overwritten')
    return a.run(a)


if __name__ == '__main__':
    sys.exit(main())
