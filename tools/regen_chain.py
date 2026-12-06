#!/usr/bin/env python3
"""Regenerate the recorded chains on another emulator build, and prove them equal.

A save state loads only in the emulator version that saved it, so the states of this
project's recordings (build/startup-reference/fork-states, build/guided_play,
build/human_play; made on PCSX2 v2.9.114) do not load in a newer build.  The
recordings themselves survive, because everything is reachable from power-on:

  title   the title state under almost every recording is a cold boot with no input
          (fork_states.boot_title, 2026-10-09): the same boot on the build at
          PCSX2_AGENT_APP, saved there, compared with the stored machine.
  guided  every guided take, in chain order, each in a fresh process from the state
          THIS build saved for the take before it (g01: the regenerated title state),
          as each take was recorded and verified: load the state paused, arm the tick
          PC, the input log and the take's tables, install the take's input log as a
          vsync timeline, re-schedule its card re-seats, run its vsyncs, save the end.
  human   the same for the user's own takes (build/human_play), with their replay's
          launch (not paused: the take's start is the first vsync after the load).

Compared per take: the start machine (EE cycle, five region hashes), every row of every
table the take recorded (bytes: the tick's vsync and EE cycle and every word), the
applied input log, the end machine, the card image at the end.  A take that differs
stops the chain: the report names the first differing row.  Nothing is written into the
original folders; output goes to NEW folders beside them (--out), each take a complete
take folder again (state, tables, input log, cards, take.rec, start/end/verify.json),
with the engine's provenance side files.

    # macOS arm64 host (the emulator is x86_64 under Rosetta); decomp .venv; hidden, under the run lock
    .venv/bin/python tools/regen_chain.py title
    .venv/bin/python tools/regen_chain.py guided [--from g10] [--to g20]
    .venv/bin/python tools/regen_chain.py human test1 run1
    .venv/bin/python tools/regen_chain.py report

Everything written here comes from the game that ran: ignored build/ folders only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pcsx2_session as session  # noqa: E402

session.fork_python()
from pcsx2dbg.launcher import LaunchConfig, Session  # noqa: E402

ROOT = session.ROOT
GUIDED = ROOT / 'build/guided_play'
HUMAN = ROOT / 'build/human_play'
OLD_TITLE = session.FORK_STATES / 'slot01_title'
STATES_OUT = ROOT / 'build/startup-reference/agent-states'
GUIDED_OUT = ROOT / 'build/guided_play_agent'
HUMAN_OUT = ROOT / 'build/human_play_agent'
RTC = '2026-01-01 00:00:00'
REGIONS = ['ee_ram', 'ee_scratch', 'vu0_data', 'vu1_data', 'iop_ram']
TITLE_TICK_STOPS = 1314          # the loop top the cold boot reaches first, then 1313 ticks (snapshot.json fork_tick)
PAD1_BINDS = ('Up', 'Right', 'Down', 'Left', 'Triangle', 'Circle', 'Cross', 'Square', 'Select', 'Start', 'L1', 'L2',
              'R1', 'R2', 'L3', 'R3', 'LUp', 'LRight', 'LDown', 'LLeft', 'RUp', 'RRight', 'RDown', 'RLeft')
INPUT_OFF = {'InputSources': {'Keyboard': 'false', 'SDL': 'false', 'Mouse': 'false'},
             'Pad1': {k: '' for k in PAD1_BINDS}}
LOCK_WAIT = 7200.0


def num(v) -> int:
    return int(v, 16) if isinstance(v, str) else int(v or 0)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=1) + '\n')


def clone(src: Path, dst: Path) -> None:
    """A copy that shares its blocks with the source where the file system can (APFS)."""
    if subprocess.run(['cp', '-c', str(src), str(dst)], capture_output=True).returncode != 0:
        shutil.copyfile(src, dst)


def machine(c) -> dict:
    st = c.call('state')
    h = c.call('hash_regions', regions=REGIONS)
    return dict(vsync=num(st['vsync']), tick=num(st['tick']), ee_cycle=num(st['ee_cycle']),
                iop_cycle=num(st.get('iop_cycle')), pc=st['pc'], hashes=h['regions'])


def identity(c) -> dict:
    """The build, its timing model and its configuration, as the engine reports them."""
    hello = c.call('hello')
    out = session.fork_identity(hello, session.FORK_APP)
    try:
        cf = c.call('config')
        out['config_keys'] = cf.get('keys')
    except Exception as e:  # noqa: BLE001  (an engine before 0.10.0)
        out['config_keys'] = f'not reported: {e}'
    out['game'] = hello.get('game')
    return out


def base_config(**kw) -> LaunchConfig:
    return LaunchConfig(**{**session.fork_launch_defaults(), 'iso': session.DEFAULT_ISO, 'rtc': RTC,
                           'unlimited': True, **kw})


def wait_no_emulator() -> None:
    while session.emulator_running():       # a run that predates the lock
        time.sleep(2)


# -- the title state ------------------------------------------------------------------

def title(args) -> int:
    out = args.out / 'slot01_title'
    if out.exists():
        sys.exit(f'{out} exists: a regenerated state is never overwritten')
    want = json.loads((GUIDED / 'g01_title_newgame/start.json').read_text())     # slot01 as the old fork loaded it
    snap = json.loads((OLD_TITLE / 'snapshot.json').read_text())
    # As fork_states.boot_title launched: a cold boot of the disc's own ELF, the ini's MTVU, software
    # renderer, upstream blocks; the VM runs until the client halts it, then the tick PC is armed.
    cfg = base_config(renderer=13, upstream_blocks=True, lease_s=1800)
    res: dict = dict(what='slot01_title', how='cold boot, fixed clock, fast boot, no input, tick PC armed after the '
                     f'first halt, {TITLE_TICK_STOPS} tick stops one at a time')
    t0 = time.time()
    with Session(label='regen_chain title', lock_wait=LOCK_WAIT) as s:
        wait_no_emulator()
        inst = s.launch('title', cfg)
        try:
            c = inst.client()
            c.wait_vm(120)
            session.check_fork_server(c.call('hello'))
            c.call('halt')
            res['halted_at'] = {k: c.call('state').get(k) for k in ('vsync', 'tick', 'ee_cycle')}
            c.call('pad_set', clear=True)
            c.call('set_tick_pc', pc=session.LOOP_TOP)
            for k in range(TITLE_TICK_STOPS):
                r = c.call('run', until={'ticks': 1}, timeout_s=900, timeout=960)
                if (r.get('stop') or {}).get('reason') != 'tick':
                    raise RuntimeError(f'tick stop {k}: {r.get("stop")}')
            got = machine(c)
            counter = int.from_bytes(bytes.fromhex(c.call('mem_read', space='ee', addr=session.FRAME_COUNTER,
                                                          len=4)['hex']), 'little')
            res.update(machine=got, loop_counter=counter, **identity(c))
            sv = c.call('state_save', path='slot01_title.p2s', timeout=300)
            res['save_version'] = sv.get('save_version')
            out.mkdir(parents=True)
            session.collect(Path(inst.root), 'slot01_title.p2s', out / 'state.p2s')
        finally:
            s.shutdown('title')
    from parse_pcsx2_state import extract_zstd_entry
    ee = hashlib.sha256(extract_zstd_entry(out / 'state.p2s', 'eeMemory.bin')).hexdigest()
    res['equal'] = dict(ee_cycle=got['ee_cycle'] == want['ee_cycle'], hashes=got['hashes'] == want['hashes'],
                        vsync=got['vsync'] == snap['fork_vsync'], tick=got['tick'] == snap['fork_tick'],
                        loop_counter=counter == snap['main_loop_counter'], ee_ram_sha256=ee == snap['ee_sha256'])
    res['identical'] = all(res['equal'].values())
    res['original'] = dict(state='build/startup-reference/fork-states/slot01_title/state.p2s',
                           ee_cycle=want['ee_cycle'], hashes=want['hashes'], fork_vsync=snap['fork_vsync'],
                           fork_tick=snap['fork_tick'], ee_sha256=snap['ee_sha256'], fork_rev=snap.get('fork_rev'))
    res['state'] = dict(file='state.p2s', sha256=sha(out / 'state.p2s'), bytes=(out / 'state.p2s').stat().st_size)
    res['seconds'] = round(time.time() - t0, 1)
    write_json(out / 'regen.json', res)
    print(f'slot01_title: {"IDENTICAL" if res["identical"] else "DIFFERS"} {res["equal"]} '
          f'(EE cycle {got["ee_cycle"]}, save version {res["save_version"]}, {res["seconds"]} s) -> {out}', flush=True)
    return 0 if res['identical'] else 1


# -- a take ---------------------------------------------------------------------------

def records(path: Path) -> list:
    data = path.read_bytes()
    return [struct.unpack_from('<IIH4B', data, i) for i in range(0, len(data) - 31, 32)]


def card_events(path: Path) -> list:
    data = path.read_bytes()
    return [dict(at_vsync=struct.unpack_from('<I', data, i)[0], port=data[i + 17], slot=data[i + 18],
                 frames=struct.unpack_from('<H', data, i + 20)[0])
            for i in range(0, len(data) - 31, 32) if data[i + 16] & 1]


def guided_timeline(rows: list, base_vsync: int, shift: int) -> list:
    """record_guided_run.timeline: the log as entries indexed by vsync from the take's start."""
    entries, last = [], None
    for row in rows:
        if row[2:] != last:
            entries.append([max(row[0] - base_vsync + shift, 0), *row[2:]])
            last = row[2:]
    return entries


def human_timeline(rows: list) -> list:
    """record_original_play.timeline."""
    entries, last = [], None
    for row in rows:
        if row[2:] != last:
            entries.append([max(row[0] - rows[0][0] - 1, 0), *row[2:]])
            last = row[2:]
    return entries


def table_rows(path: Path, meta: dict) -> tuple[bytes, int]:
    raw = path.read_bytes()[meta['header_size']:]
    return raw, len(raw) // meta['row_size']


def table_diff(old: Path, old_meta: dict, new: Path, new_meta: dict) -> dict:
    """Two pxtbl files row by row: the row header (seq, vsync, tick, flags, EE cycle) and every
    span the OLD table has (by name; the new one may hold more columns)."""
    a, na = table_rows(old, old_meta)
    b, nb = table_rows(new, new_meta)
    ra, rb = old_meta['row_size'], new_meta['row_size']
    new_spans = {s['name']: s for s in new_meta['spans']}
    missing = [s['name'] for s in old_meta['spans'] if s['name'] not in new_spans]
    out = dict(recorded=na, replayed=nb, compared=[s['name'] for s in old_meta['spans'] if s['name'] in new_spans],
               missing=missing, first_difference=None)
    if ra == rb and not missing and a == b:
        out['equal'] = out['words_equal'] = na
        return out
    pairs = [(s['name'], s['offset'], new_spans[s['name']]['offset'], s['len'])
             for s in old_meta['spans'] if s['name'] in new_spans]
    for i in range(min(na, nb)):
        x, y = a[i * ra:(i + 1) * ra], b[i * rb:(i + 1) * rb]
        hx, hy = struct.unpack_from('<IIIIQ', x, 0), struct.unpack_from('<IIIIQ', y, 0)
        timing = [h['name'] for k, h in enumerate(old_meta['row_header']) if hx[k] != hy[k]]
        words = [n for n, ox, oy, ln in pairs if x[ox:ox + ln] != y[oy:oy + ln]]
        at = dict(row=i, differs=timing + words, recorded=dict(vsync=hx[1], tick=hx[2], ee_cycle=hx[4]),
                  replayed=dict(vsync=hy[1], tick=hy[2], ee_cycle=hy[4]))
        if (timing or words) and out['first_difference'] is None:
            out['first_difference'] = at
        if timing and 'first_timing_difference' not in out:
            out['first_timing_difference'] = at
        if words:                                  # the row's own words: what the game computed
            out['first_word_difference'] = at
            break
    if out['first_difference'] is None and na != nb:
        out['first_difference'] = dict(row=min(na, nb), differs=['row count'])
    out['equal'] = min(na, nb) if out['first_difference'] is None else out['first_difference']['row']
    w = out.get('first_word_difference')
    out['words_equal'] = min(na, nb) if w is None else w['row']
    return out


def take_tables(take: Path, kind: str) -> dict:
    """{name: (reference table file, its meta)}: what the take recorded per tick and per vsync.
    A user's take played before the full columns existed holds them in its exact replay's tables."""
    out = {}
    for name in ('rows', 'movie', 'ev'):
        for prefix in (('replay_', '') if kind == 'human' else ('',)):
            meta, tbl = take / f'{prefix}{name}.tbl.json', take / f'{prefix}{name}.tbl'
            if meta.exists() and tbl.exists():
                out[name] = (tbl, json.loads(meta.read_text()))
                break
    return out


def regen_take(take: Path, state: Path, out: Path, kind: str, args) -> dict:
    if out.exists():
        sys.exit(f'{out} exists: a regenerated take is never overwritten')
    start, end = (json.loads((take / f).read_text()) for f in ('start.json', 'end.json'))
    recorded_blocks = start.get('blocks', 'upstream')
    # --blocks: an A/B control (another timing model than the take's); the default follows the take
    blocks = getattr(args, 'blocks', None) or recorded_blocks
    guided = kind == 'guided'
    renderer = args.renderer or (int(os.environ.get('GUIDED_REPLAY_RENDERER', '17')) if guided else 13)
    over = {k: dict(v) for k, v in INPUT_OFF.items()}
    cards = {}
    if guided:
        over['UI'] = {'StartPaused': 'true'}
        over['SPU2/Output'] = {'OutputMuted': 'true'}
    if (take / 'card_start.ps2').exists():
        cards = {1: take / 'card_start.ps2'}
        over['MemoryCards'] = {'Slot2_Enable': 'false'}
    cfg = base_config(statefile=state.resolve(), renderer=renderer, lease_s=86400, cards=cards, ini_overrides=over,
                      upstream_blocks=blocks == 'upstream',
                      split_probe_blocks=blocks != 'whole' and session.probe_blocks_for(start) == 'split',
                      **({'mtvu': False} if guided else
                         {'mtvu': args.mtvu == 'on'} if getattr(args, 'mtvu', None) else {}))
    log = take / 'input.log'
    rows = records(log)
    tables = take_tables(take, kind)
    res: dict = dict(take=take.name, kind=kind, blocks=blocks, recorded_blocks=recorded_blocks, renderer=renderer,
                     mtvu=getattr(args, 'mtvu', None) or ('off' if guided else 'ini'),
                     shift=args.shift if guided else -1,
                     original=str(take.relative_to(ROOT)),
                     start_state=dict(file=str(state), sha256=sha(state)))
    t0 = time.time()
    with Session(label=f'regen_chain {take.name}', lock_wait=LOCK_WAIT) as s:
        wait_no_emulator()
        inst = s.launch('take', cfg)
        try:
            c = inst.client()
            c.wait_vm(120)
            session.check_fork_server(c.call('hello'))
            c.call('halt')
            c.call('set_tick_pc', pc=session.LOOP_TOP)
            c.call('input_log', on=True, path='input.log')
            for name, (_tbl, meta) in tables.items():
                trig = meta['trigger']
                if trig == 'pc':                      # rows fire at the tick PC
                    if num(meta['trigger_pc']) != session.LOOP_TOP:
                        raise RuntimeError(f'{name}.tbl fires at {meta["trigger_pc"]}, not the tick PC')
                    trig = 'tick'
                c.call('table_add', name=name, path=f'{name}.tbl', trigger=trig,
                       spans=[dict(name=x['name'], src=x['src'], addr=x['addr'], len=x['len']) for x in meta['spans']])
            got0 = machine(c)
            res['start'] = dict(replay=got0, equal=dict(vsync=got0['vsync'] == start['vsync'],
                                                        ee_cycle=got0['ee_cycle'] == start['ee_cycle'],
                                                        pc=got0['pc'] == start['pc'], hashes=got0['hashes'] == start['hashes']))
            res.update(identity(c))
            if not all(res['start']['equal'].values()) and not getattr(args, 'blocks', None):
                res['identical'] = False
                res['reason'] = 'the replay does not start from the take\'s machine'
                return res
            entries = guided_timeline(rows, start['vsync'], args.shift) if guided else human_timeline(rows)
            c.call('input_timeline', entries=entries, index='vsync', mode='replace')
            ev = card_events(log)
            if ev:
                res['card_reseats'] = [c.call('card_reseat', **e).get('scheduled') for e in ev]
            t1 = time.time()
            c.call('run', timeout=86400 + 60, until={'vsyncs': end['vsync'] - start['vsync']}, timeout_s=86400)
            res['run_seconds'] = round(time.time() - t1, 1)
            got = machine(c)
            res['end'] = dict(replay=got, equal=dict(vsync=got['vsync'] == end['vsync'], tick=got['tick'] == end['tick'],
                                                     ee_cycle=got['ee_cycle'] == end['ee_cycle'],
                                                     pc=got['pc'] == end['pc'], hashes=got['hashes'] == end['hashes']))
            c.call('input_log', on=False)
            for name in tables:
                c.call('table_remove', name=name)
            sv = c.call('state_save', path='end.p2s', timeout=300)
            res['save_version'] = sv.get('save_version')
            out.mkdir(parents=True)
            root = Path(inst.root)
            session.collect(root, 'end.p2s', out / 'end.p2s')
            for f in sorted(root.iterdir()):
                if f.is_file():
                    shutil.move(str(f), out / f.name)
            if cards:
                found = sorted(Path(inst.scratch).rglob('Mcd001.ps2'))
                if len(found) != 1:
                    raise RuntimeError(f'the session\'s slot-1 card: {found}')
                shutil.copyfile(found[0], out / 'card_end.ps2')
        finally:
            s.shutdown('take')
    res['seconds'] = round(time.time() - t0, 1)
    res['tables'] = {}
    for name, (tbl, meta) in tables.items():
        res['tables'][name] = table_diff(tbl, meta, out / f'{name}.tbl', json.loads((out / f'{name}.tbl.json').read_text()))
        res['tables'][name]['reference'] = tbl.name
    if kind == 'human' and (take / 'rows.tbl.json').exists() and tables.get('rows', (None,))[0].name != 'rows.tbl':
        # the live take's own (narrower) rows against the same columns
        res['tables']['live_rows'] = table_diff(take / 'rows.tbl', json.loads((take / 'rows.tbl.json').read_text()),
                                                out / 'rows.tbl', json.loads((out / 'rows.tbl.json').read_text()))
    new_rows = records(out / 'input.log')
    res['inputs'] = dict(recorded=len(rows), replayed=len(new_rows), equal=rows == new_rows)
    if rows != new_rows:
        res['inputs']['first_difference'] = next((i for i, (x, y) in enumerate(zip(rows, new_rows)) if x != y),
                                                 min(len(rows), len(new_rows)))
    if cards:
        want = take / 'card_end.ps2'
        res['card_end'] = dict(sha256=sha(out / 'card_end.ps2'), recorded=sha(want) if want.exists() else None)
        res['card_end']['equal'] = res['card_end']['sha256'] == res['card_end']['recorded']
        if res['card_end']['equal']:               # the same bytes: share the original's blocks
            (out / 'card_end.ps2').unlink()
            clone(want, out / 'card_end.ps2')
        clone(take / 'card_start.ps2', out / 'card_start.ps2')
    words = all('first_word_difference' not in t and not t['missing'] and t['recorded'] == t['replayed']
                for t in res['tables'].values())
    res['identical'] = bool(all(res['start']['equal'].values()) and all(res['end']['equal'].values()) and res['inputs']['equal']
                            and all(t['first_difference'] is None and not t['missing'] for t in res['tables'].values())
                            and res.get('card_end', {}).get('equal', True))
    # identical: the machine at every row.  timing-only: every row's words equal, emulated time differs
    # (cycle counts, or the vsync a tick ran in).  game-visible: a row's words differ.
    res['verdict'] = 'identical' if res['identical'] else ('timing-only' if words else 'game-visible')
    # the folder as a take again: the original's descriptive fields, this build's machine and state
    prev = dict(state=str(state.relative_to(ROOT)) if ROOT in state.parents else str(state), state_abs=str(state))
    keep = ('after', 'card', 'segment', 'stretch', 'src', 'mode', 'guided', 'blocks')
    write_json(out / 'start.json', {**{k: got0[k] for k in ('vsync', 'tick', 'ee_cycle', 'pc', 'hashes')},
                                    **{k: start[k] for k in keep if k in start}, **prev,
                                    **{k: res[k] for k in ('timing', 'engine', 'build_save_version') if k in res},
                                    'regenerated_from': res['original']})
    write_json(out / 'end.json', {**{k: got[k] for k in ('vsync', 'tick', 'ee_cycle', 'pc', 'hashes')},
                                  **{k: end[k] for k in ('seconds', 'checkpoint', 'ok', 'reason', 'pacing') if k in end},
                                  'regenerated_from': res['original']})
    write_json(out / 'verify.json', dict(exact=res['identical'], shift=res['shift'], blocks=blocks,
                                         server_version=res.get('engine'),
                                         seconds=res.get('run_seconds'), take=end, replay=got,
                                         first_difference=next((t['first_difference'] for t in res['tables'].values()
                                                                if t['first_difference']), None),
                                         regenerated_from=res['original']))
    for name in ('timeline.json', 'threats.json'):       # captions and beats of the live take (not machine data)
        if (take / name).exists():
            shutil.copyfile(take / name, out / name)
    write_json(out / 'regen.json', res)
    return res


def take_rec(out: Path, take: Path) -> dict | None:
    """take.rec (the port's recording of the take) derived from the regenerated tables, against
    the original's."""
    if not (take / 'take.rec').exists():
        return None
    try:
        import record_original_play as rop
        rop.write_rec(out, '')
    except Exception as e:  # noqa: BLE001
        return dict(written=False, error=str(e))
    return dict(written=True, equal=(out / 'take.rec').read_bytes() == (take / 'take.rec').read_bytes())


def show(res: dict) -> str:
    if 'end' not in res:
        return f'{res["take"]}: DIFFERS at the start ({res["start"]["equal"]})'
    t = ', '.join(f'{n} {v["equal"]}/{v["recorded"]}' + ('' if v['equal'] == v.get('words_equal', v['equal'])
                                                         else f' (words {v["words_equal"]})')
                  for n, v in res['tables'].items())
    first = next((dict(table=n, **v['first_difference']) for n, v in res['tables'].items() if v['first_difference']), None)
    word = next((dict(table=n, **v['first_word_difference']) for n, v in res['tables'].items()
                 if v.get('first_word_difference')), None)
    if word and word != first:
        first = dict(first=first, first_word_difference=word)
    return (f'{res["take"]}: {"IDENTICAL" if res["identical"] else "DIFFERS (" + res.get("verdict", "?") + ")"} ({res["blocks"]} blocks, renderer '
            f'{res["renderer"]}; rows {t}; end {"equal" if all(res["end"]["equal"].values()) else res["end"]["equal"]}'
            + (f'; card {"equal" if res["card_end"]["equal"] else "DIFFERS"}' if 'card_end' in res else '')
            + (f'; take.rec {"equal" if res["take_rec"].get("equal") else res["take_rec"]}' if res.get('take_rec') else '')
            + f'; {res.get("run_seconds")} s)' + (f'\n  first difference: {first}' if first else ''))


def guided(args) -> int:
    chain = json.loads((GUIDED / 'chain.json').read_text())
    names = [t['name'] for t in chain['takes']]
    lo = next((i for i, n in enumerate(names) if n.startswith(args.first)), None) if args.first else 0
    hi = next((i for i, n in enumerate(names) if n.startswith(args.last)), None) if args.last else len(names) - 1
    if lo is None or hi is None:
        sys.exit('no such take')
    args.out.mkdir(parents=True, exist_ok=True)
    for name in names[lo:hi + 1]:
        take, out = GUIDED / name, args.out / name
        if (out / 'regen.json').exists():
            done = json.loads((out / 'regen.json').read_text())
            if not done.get('identical') and not (args.blocks and done.get('verdict') == 'timing-only'):
                print(f'{name}: an earlier regeneration differs; stopping (see {out}/regen.json)', flush=True)
                return 1
            print(f'{name}: already regenerated, identical', flush=True)
            continue
        after = json.loads((take / 'start.json').read_text()).get('after')
        state = ((args.prev or args.out) / after / 'end.p2s') if after else (args.states / 'slot01_title/state.p2s')
        if not state.exists():
            sys.exit(f'{name}: its start state {state} is not regenerated yet')
        res = regen_take(take, state, out, 'guided', args)
        if 'end' in res:
            res['take_rec'] = take_rec(out, take)
            write_json(out / 'regen.json', res)
        else:
            out.mkdir(parents=True, exist_ok=True)
            write_json(out / 'regen.json', res)
        print(show(res), flush=True)
        if not res['identical'] and not args.blocks:
            print(f'{name} differs: the chain stops here', flush=True)
            return 1
        if res.get('verdict') == 'game-visible':
            print(f'{name}: the game computed other words: the A/B chain stops here', flush=True)
            return 1
    return 0


def human(args) -> int:
    args.out.mkdir(parents=True, exist_ok=True)
    code = 0
    for name in args.takes:
        take, out = HUMAN / name, args.out / name
        if (out / 'regen.json').exists():
            print(f'{name}: already regenerated ({"identical" if json.loads((out / "regen.json").read_text()).get("identical") else "DIFFERS"})')
            continue
        res = regen_take(take, args.states / 'slot01_title/state.p2s', out, 'human', args)
        if 'end' in res:
            res['take_rec'] = take_rec(out, take)
        else:
            out.mkdir(parents=True, exist_ok=True)
        write_json(out / 'regen.json', res)
        print(show(res), flush=True)
        code |= 0 if res['identical'] else 1
    return code


def report(args) -> int:
    for label, folder in (('guided', GUIDED_OUT), ('human', HUMAN_OUT)):
        done = sorted(folder.glob('*/regen.json'))
        if not done:
            continue
        rs = [json.loads(p.read_text()) for p in done]
        ok = [r for r in rs if r.get('identical')]
        ticks = sum(r['tables']['rows']['equal'] for r in rs if 'tables' in r and 'rows' in r['tables'])
        vsyncs = sum(r['inputs']['replayed'] for r in rs if 'inputs' in r)
        print(f'{label}: {len(ok)} of {len(rs)} regenerated takes identical; {ticks} ticks and {vsyncs} vsyncs compared')
        for r in rs:
            if not r.get('identical'):
                print('  ' + show(r))
    t = STATES_OUT / 'slot01_title/regen.json'
    if t.exists():
        r = json.loads(t.read_text())
        print(f'title state: {"identical" if r["identical"] else "DIFFERS"} {r["equal"]}')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='command', required=True)
    p = sub.add_parser('title')
    p.add_argument('--out', type=Path, default=STATES_OUT)
    p.set_defaults(run=title)
    p = sub.add_parser('guided')
    p.add_argument('--from', dest='first', metavar='gNN')
    p.add_argument('--to', dest='last', metavar='gNN')
    p.add_argument('--out', type=Path, default=GUIDED_OUT)
    p.add_argument('--states', type=Path, default=STATES_OUT)
    p.add_argument('--prev', type=Path, help='take each start state from this regenerated chain instead of --out '
                   '(an A/B control written to a scratch --out)')
    p.add_argument('--renderer', type=int)
    p.add_argument('--blocks', choices=['upstream', 'canonical', 'whole'],
                   help='A/B control: run under this block model instead of the take\'s (whole = timing model 3)')
    p.add_argument('--shift', type=int, default=-1)
    p.set_defaults(run=guided)
    p = sub.add_parser('human')
    p.add_argument('takes', nargs='+')
    p.add_argument('--out', type=Path, default=HUMAN_OUT)
    p.add_argument('--mtvu', choices=['on', 'off'], help='a control: VU1 on its own thread or not (default: the base '
                   'ini\'s value, on, as the takes were played and verified)')
    p.add_argument('--states', type=Path, default=STATES_OUT)
    p.add_argument('--renderer', type=int)
    p.add_argument('--blocks', choices=['upstream', 'canonical', 'whole'])
    p.add_argument('--shift', type=int, default=-1)
    p.set_defaults(run=human)
    p = sub.add_parser('report')
    p.set_defaults(run=report)
    args = ap.parse_args()
    return args.run(args)


if __name__ == '__main__':
    sys.exit(main())
