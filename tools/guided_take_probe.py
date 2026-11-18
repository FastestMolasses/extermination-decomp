#!/usr/bin/env python3
"""guided_take_probe.py - replay a kept guided take hidden in the fork (exactly as
`record_guided_run.py verify` does, from its own start state, pad and card events) for
N vsyncs, with log probes on given PCs and an optional per-tick (or per-PC) table, and
copy the outputs (calls.bin, x.tbl, x.tbl.json) to <out_dir>.

This is the "tabulate every input the original reads" step of a port divergence hunt
(orchestrator skill section 8): the original's per-tick values to compare with the port's.
Lane PORT-A21-FINAL (2026-11-18) found g79's row-418 cause with it.

Usage (native arm64 macOS, decomp root; takes the run lock build/.pcsx2.lock):
  .venv/bin/python tools/guided_take_probe.py <take> <vsyncs> build/<task>/probe \
      --pcs 0x122bb8[,...] [--table 0x28A750:96:slots,...] [--trigger tick|vsync|<pc hex>]
Outputs are disc-derived: keep them under ignored build/<task>/, never commit them."""
import argparse, json, shutil, sys, time
from pathlib import Path
DECOMP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DECOMP / 'tools'))
import record_guided_run as rgr  # noqa
rop = rgr.rop

ap = argparse.ArgumentParser()
ap.add_argument('take'); ap.add_argument('vsyncs', type=int); ap.add_argument('out')
ap.add_argument('--pcs', default='')
ap.add_argument('--table', default='')
ap.add_argument('--trigger', default='tick')
a = ap.parse_args()
take = rgr.take_dir(a.take)
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
start = json.loads((take / 'start.json').read_text())
rows = rop.records(take)
card = take / 'card_start.ps2'
scratch = out / 'session'
scratch.mkdir(exist_ok=True)
with rgr.GuidedSession(Path(start['state_abs']), scratch, card if card.exists() else None, 'replay',
                       blocks=rgr.blocks_of(start)) as s:
    c = s._client
    got0 = s.start_machine
    assert got0['hashes'] == start['hashes'], 'start machine differs'
    c.call('input_timeline', entries=rgr.timeline(rows, start['vsync'], rgr.SHIFT), index='vsync', mode='replace')
    rop.schedule_card_events(c, take, s.server_version)
    if a.pcs:
        r = c.call('probe_add', pcs=[int(x, 16) for x in a.pcs.split(',')], action='log', path='calls.bin')
        print('probe', {k: r.get(k) for k in ('ids', 'warning', 'delay_slot_pcs')})
    if a.table:
        spans = []
        for item in a.table.split(','):
            addr, ln, name = item.split(':')
            spans.append(dict(name=name, src='ee', addr=addr, len=int(ln)))
        trig = a.trigger
        r = c.call('table_add', name='x', path='x.tbl', trigger=trig if trig in ('tick', 'vsync') else {'pc': int(trig, 16)}, spans=spans)
        print('table', r.get('warning'))
    t0 = time.time()
    c.call('run', timeout=86400 + 60, until={'vsyncs': a.vsyncs}, timeout_s=86400)
    print('ran', round(time.time() - t0, 1), 's')
    if a.pcs:
        c.call('probe_remove', all=True)
    if a.table:
        c.call('table_remove', name='x')
    rop.disarm(c, s.root, scratch, 'p_')
    for name in ('calls.bin', 'x.tbl', 'x.tbl.json'):
        if (s.root / name).exists():
            shutil.copyfile(s.root / name, out / name)
print('done', out)
