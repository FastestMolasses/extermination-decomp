"""capture.py - one window of a kept guided take, captured exactly from the fork:
every displayed GS field (one per vsync) and the emulated-time SPU2 audio.

    .venv/bin/python tools/youtube_video/capture.py g09_storage_boss --from 13300 --to 20620

How (docs/FULL_RUN_PLAN.md 8.9):
  * The take's own pad (input.log as an input_timeline, as `record_guided_run.py show`
    and `replay` play it) from its start.json state, in its own block mode and on a
    scratch copy of its start card, hidden and uncapped, software renderer 13 (only
    it keeps the rendered pixels in GS memory, so the displayed field is exact).
  * At take vsync FROM: the frame store (`capture_start`, fields on, hash-only of
    gs_priv, no state keyframes: identical to a capture-free run, the fork's
    DETERMINISM.md), the audio tap (48 kHz s16, with a per-vsync marks file) and a
    loop-top watch table `draw` (the frame lists' two draw environments, for the
    half line each field was drawn on, and the player's health / infection).
  * At take vsync TO everything stops; the run then goes on to the take's last vsync
    and the machine (region hashes + EE cycle) is compared with end.json: an equal
    end proves the captured stretch is the kept take's, exactly.

The kept take is only read. Output: build/youtube_video/capture/<take>_<from>_<to>/
(store/, audio.wav + .marks, draw.tbl + .json, capture.json). Everything there is
derived from the user's disc: build/ is ignored, never committed.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import struct
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
os.environ.setdefault('GUIDED_REPLAY_RENDERER', '13')      # read by GuidedSession.take_renderer (replay mode)
import record_guided_run as rgr  # noqa: E402
import record_original_play as rop  # noqa: E402

ROOT = rgr.ROOT
OUT = ROOT / 'build/youtube_video/capture'
# The frame lists' draw environments (tools/video_compare/ps2_fork.py: DRAW_CTX, SLOT_BYTES, ENV_OFFS):
# *D_00275674 + slot * 0x190 + 0x40 holds context 1's (FRAME_1, XYOFFSET_1) A+D pairs.
DRAW_CTX = 0x00275674
SLOT_BYTES = 0x190
ENV1 = 0x40
VITALS = 0x008104D0                 # player +0x220 health, +0x228 infection (timeline.EV_SPANS)


def draw_spans(base: int) -> list:
    return [dict(name='counter', src='ee', addr='0x70003B64', len=4),
            dict(name='ctx', src='ee', addr=f'{DRAW_CTX:#010x}', len=4),
            dict(name='env0', src='ee', addr=f'{base + ENV1:#010x}', len=0x30),
            dict(name='env1', src='ee', addr=f'{base + SLOT_BYTES + ENV1:#010x}', len=0x30),
            dict(name='vitals', src='ee', addr=f'{VITALS:#010x}', len=12)]


def capture(take_name: str, v0: int, v1: int, renderer: int) -> Path:
    os.environ['GUIDED_REPLAY_RENDERER'] = str(renderer)
    t = rgr.take_dir(take_name)
    start, end = (json.loads((t / f).read_text()) for f in ('start.json', 'end.json'))
    n = end['vsync'] - start['vsync']
    if not 0 <= v0 < v1 <= n:
        sys.exit(f'{take_name}: window {v0}..{v1} outside the take (0..{n})')
    out = OUT / f'{take_name}_{v0}_{v1}'
    if out.exists():
        sys.exit(f'{out} exists: remove it (absolute path) or pick another window')
    out.mkdir(parents=True)
    session_dir = out / 'session'
    session_dir.mkdir()
    card = t / 'card_start.ps2'
    rep = dict(take=take_name, window=[v0, v1], take_vsyncs=n, renderer=renderer, blocks=rgr.blocks_of(start))
    t0 = time.monotonic()
    with rgr.GuidedSession(Path(start['state_abs']), session_dir, card if card.exists() else None, 'replay',
                           blocks=rgr.blocks_of(start)) as s:
        c = s._client
        got0 = s.start_machine
        if not rgr._same_machine(got0, start):
            sys.exit(f'{take_name}: the session is not on the take\'s start machine')
        base = got0['vsync']
        c.call('input_timeline', entries=rgr.timeline(rop.records(t), start['vsync']), index='vsync', mode='replace')
        events = rop.card_events(t)
        for e in events:
            c.call('card_reseat', **dict(e, at_vsync=e['at_vsync'] - start['vsync'] + base))
        rep['card_reseats'] = len(events)
        if v0:
            c.call('run', timeout=86400 + 60, until={'vsyncs': v0}, timeout_s=86400)
        ctx = struct.unpack('<I', s.read(DRAW_CTX, 4))[0]
        rep['draw_ctx'] = hex(ctx)
        c.call('table_add', name='draw', path='draw.tbl', trigger='tick', spans=draw_spans(ctx))
        rep['audio_start'] = c.call('audio_tap', action='start', path='audio.wav')
        rep['capture_start'] = c.call('capture_start', dir='store', fields=True, contents=False, state_every=0,
                                      keyframe_every=600, regions=['gs_priv'])
        t1 = time.monotonic()
        c.call('run', timeout=86400 + 60, until={'vsyncs': v1 - v0}, timeout_s=86400)
        rep['capture_stop'] = c.call('capture_stop')
        rep['audio_stop'] = c.call('audio_tap', action='stop')
        c.call('table_remove', name='draw')
        rep['capture_seconds'] = round(time.monotonic() - t1, 1)
        for name in ('audio.wav', 'audio.wav.marks', 'draw.tbl', 'draw.tbl.json'):
            shutil.copyfile(s.root / name, out / name)
        shutil.copytree(s.root / 'store', out / 'store')
        if v1 < n:
            c.call('run', timeout=86400 + 60, until={'vsyncs': n - v1}, timeout_s=86400)
        got = rop.machine(c)
        rep['end_machine_exact'] = rgr._same_machine(got, end)
        rep['end'] = got
    rep['seconds'] = round(time.monotonic() - t0, 1)
    (out / 'capture.json').write_text(json.dumps(rep, indent=1, default=str) + '\n')
    print(f'{take_name} {v0}..{v1}: {"EXACT" if rep["end_machine_exact"] else "END DIFFERS"} '
          f'(capture {rep["capture_seconds"]} s, all {rep["seconds"]} s) -> {out}', flush=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('take')
    ap.add_argument('--from', dest='v0', type=int, required=True, help='first take vsync captured')
    ap.add_argument('--to', dest='v1', type=int, required=True, help='take vsync where the capture stops')
    ap.add_argument('--renderer', type=int, default=13, help='13 software (exact GS memory pixels, default)')
    a = ap.parse_args()
    out = capture(a.take, a.v0, a.v1, a.renderer)
    return 0 if json.loads((out / 'capture.json').read_text())['end_machine_exact'] else 1


if __name__ == '__main__':
    sys.exit(main())
