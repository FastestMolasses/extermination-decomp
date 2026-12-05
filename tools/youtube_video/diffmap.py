"""diffmap.py - where in the port-recorded video the port differs from the original (FULL_RUN_PLAN 8.9).

    python3 tools/youtube_video/diffmap.py known              # the documented residuals as places (no decoding)
    python3 tools/youtube_video/diffmap.py measured TAKE...   # port take vs the original's PCSX2 archive, per frame / per second
    python3 tools/youtube_video/diffmap.py measured TAKE --port-dir DIR --out-dir DIR2   # a scratch re-record of a take
    python3 tools/youtube_video/diffmap.py report             # DIFFERENCES.md + differences.json from the two above
    python3 tools/youtube_video/diffmap.py all                # port_run.py manifest, measured for every take that has an
                                                              # original archive (g01, g75..g80), then report

`known`: tools/youtube_video/diffmap_known.json (FINISH_LINE.md residuals L09 / L10, section 32; project facts) resolved
against the kept chain's timelines (build/guided_play/<take>/timeline.json: the location events give area / sub per
original vsync) and the port archives (build/youtube_video/port_native/<take>/native.json: caption vsync per frame, GPU-drawn
frame runs). `measured`: the port's pictures and sound against build/youtube_video/native/<take> (the original, same
format) with port_compare.py's constant field offset (searched -6..6), one decode chunk at a time; it writes
build/youtube_video/diffmap/measured/<take>.json (per-frame share of differing pixels, per-second sound correlation and
level) and nothing else, so the thresholds below can change without decoding again. `report` turns them into stretches
(picture: share of pixels differing >= PIC_MIN; sound: correlation < SND_CORR or level off by > SND_DB) and maps every
(take, original vsync) to the video time: the video is the concatenation of every take's frames in chain order at
59.94 (compose.py --manifest: master frame f = the run's frame f), so a time is (frames before the take + the frame's
index) / 59.94. A take the port has not finished yet is placed by the original's vsync count (flagged estimated).

Reads and writes only under build/youtube_video/diffmap/ (or --out-dir); never touches port_native/ or native/. Derived from the user's
disc in its outputs (times, shares, no pixels or audio): kept under ignored build/, never committed.
"""
from __future__ import annotations

import argparse
import bisect
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
YT = ROOT / 'build/youtube_video'
PORT = YT / 'port_native'
ORIG = YT / 'native'
OUT = YT / 'diffmap'
GUIDED = ROOT / 'build/guided_play'
KNOWN = HERE / 'diffmap_known.json'
VENV_PY = ROOT / '.venv/bin/python' if (ROOT / '.venv/bin/python').exists() else Path(sys.executable)
FPS = 60000 / 1001

PIC_MIN = 0.001      # a frame differs when 0.1% of its pixels do (the common baseline: median 0.026%, p90 0.063%)
PIC_MAJOR = 0.01     # 1% of the pixels: a clearly visible difference
SND_CORR = 0.5       # a second of sound differs when its best-lag correlation is under this (baseline 0.61..0.93)
SND_DB = 6.0         # ... or the port's level is off by more than this many dB
MERGE_GAP = 30       # frames (pictures) / seconds (sound): stretches closer than this merge
CHUNK = 300


# --- the chain and the video clock -------------------------------------------------------------------------------

def chain() -> list:
    return [t['name'] for t in json.loads((GUIDED / 'chain.json').read_text())['takes']]


def chain_vsyncs() -> dict:
    return {t['name']: t['pacing']['vsyncs'] for t in json.loads((GUIDED / 'chain.json').read_text())['takes']}


def port_meta(take: str, require_done: bool = True):
    f = PORT / take / 'native.json'
    pj = PORT / take / 'port.json'
    if not f.exists() or (require_done and (not pj.exists() or json.loads(pj.read_text()).get('partial'))):
        return None
    return json.loads(f.read_text())


class Clock:
    """(take, original vsync) -> video frame. Finished port takes are exact (the caption vsync per frame);
    unfinished ones are estimated from the original's vsync count."""

    def __init__(self):
        self.order = chain()
        vs = chain_vsyncs()
        self.take = {}
        at = 0
        for t in self.order:
            m = port_meta(t)
            if m:
                caps = [f[2] for f in m['frames']]
                self.take[t] = dict(start=at, n=len(caps), caps=caps, exact=True, meta=m)
                at += len(caps)
            else:
                self.take[t] = dict(start=at, n=vs[t], caps=None, exact=False, meta=None)
                at += vs[t]
        self.total = at
        self.done = sum(1 for t in self.take.values() if t['exact'])
        self.estimated_from = next((t for t in self.order if not self.take[t]['exact']), None)

    def frame(self, take: str, vsync: float):
        """(video frame, exact?) of the first frame at or after the original vsync."""
        c = self.take[take]
        if c['caps'] is not None:
            i = min(bisect.bisect_left(c['caps'], vsync), c['n'] - 1)
            return c['start'] + i, True
        return c['start'] + min(int(vsync), c['n'] - 1), False

    def frame_of_v(self, take: str, v: int):
        c = self.take[take]
        return c['start'] + v - 1, c['exact']


def timecode(f: float) -> str:
    sec = int(f * 1001 / 60000)
    ff = int(round(f - sec * FPS))
    ff = min(max(ff, 0), 59)
    return f'{sec // 3600}:{sec // 60 % 60:02d}:{sec % 60:02d}.{ff:02d}'


# --- known residuals -----------------------------------------------------------------------------------------------

def area_stretches() -> dict:
    """take -> [(vsync0, vsync1, area, sub)] from the timeline's location events."""
    out = {}
    for t in chain():
        tl = json.loads((GUIDED / t / 'timeline.json').read_text())
        loc = sorted((e['vsync'], e['area'], e.get('sub', 0)) for e in tl['events'] if e['kind'] == 'location')
        rows = []
        if loc and loc[0][0] > 0:       # a take that opens inside the previous take's area (g46)
            loc.insert(0, (0, loc[0][1], loc[0][2]))
        for i, (v, a, s) in enumerate(loc):
            rows.append((v, loc[i + 1][0] if i + 1 < len(loc) else tl['vsyncs'], a, s))
        out[t] = rows
    return out


def gpu_runs(clock: Clock, min_frames: int = 45) -> list:
    """Runs of consecutive GPU-drawn ('full') frames of the finished port takes: (take, v0, v1, frames)."""
    runs = []
    for t, c in clock.take.items():
        if not c['exact']:
            continue
        i = 0
        fr = c['meta']['frames']
        while i < len(fr):
            if fr[i][1] == 'full':
                j = i
                while j + 1 < len(fr) and fr[j + 1][1] == 'full':
                    j += 1
                if j - i + 1 >= min_frames:
                    runs.append((t, fr[i][0], fr[j][0], j - i + 1))
                i = j + 1
            else:
                i += 1
    return runs


def span(clock: Clock, take: str, f0: int, f1: int, exact: bool) -> dict:
    return dict(take=take, video_start=timecode(f0), video_end=timecode(f1 + 1), frame_start=f0, frame_end=f1,
                seconds=round((f1 + 1 - f0) / FPS, 2), estimated=not exact)


def merge_spans(rows: list, gap: int = 1) -> list:
    """Merge rows (dicts with frame_start / frame_end) that touch (across take boundaries too)."""
    rows = sorted(rows, key=lambda r: r['frame_start'])
    out = []
    for r in rows:
        if out and r['frame_start'] <= out[-1]['frame_end'] + gap:
            o = out[-1]
            o['frame_end'] = max(o['frame_end'], r['frame_end'])
            o['takes'] = sorted(set(o['takes']) | set(r['takes']))
            o['areas'] = sorted(set(o['areas']) | set(r.get('areas', [])))
            o['estimated'] = o['estimated'] or r['estimated']
        else:
            out.append(dict(r))
    for o in out:
        o['video_start'], o['video_end'] = timecode(o['frame_start']), timecode(o['frame_end'] + 1)
        o['seconds'] = round((o['frame_end'] + 1 - o['frame_start']) / FPS, 2)
    return out


def known(clock: Clock) -> list:
    spec = json.loads(KNOWN.read_text())['spots']
    stretches = area_stretches()
    out = []
    for s in spec:
        w, rows = s['where'], []
        if w['type'] == 'exact':
            f0, e0 = clock.frame(w['take'], w['vsync'][0])
            f1, e1 = clock.frame(w['take'], w['vsync'][1])
            rows.append(dict(takes=[w['take']], areas=[], frame_start=f0, frame_end=f1, estimated=not (e0 and e1)))
        elif w['type'] == 'area':
            for t, st in stretches.items():
                for v0, v1, a, sub in st:
                    if a in w['areas'] and ('sub' not in w or sub == w['sub']) and v1 > v0:
                        f0, e0 = clock.frame(t, v0)
                        f1, e1 = clock.frame(t, v1 - 1)
                        rows.append(dict(takes=[t], areas=[a], frame_start=f0, frame_end=f1, estimated=not (e0 and e1)))
        elif w['type'] == 'takes':
            for t in w['takes']:
                c = clock.take[t]
                rows.append(dict(takes=[t], areas=[], frame_start=c['start'], frame_end=c['start'] + c['n'] - 1,
                                 estimated=not c['exact']))
        elif w['type'] == 'gpu_pages':
            for t, v0, v1, n in gpu_runs(clock):
                f0, _ = clock.frame_of_v(t, v0)
                f1, _ = clock.frame_of_v(t, v1)
                rows.append(dict(takes=[t], areas=[], frame_start=f0, frame_end=f1, estimated=False))
        spans = merge_spans(rows) if rows else []
        out.append(dict(s, spans=spans))
    return out


# --- measured -------------------------------------------------------------------------------------------------------

def decode(folder: Path, v0: int, n: int) -> np.ndarray:
    raw = subprocess.run(['nice', '-n', '10', str(VENV_PY), str(HERE / 'fields.py'), 'frames', str(folder), '--from', str(v0),
                          '--count', str(n)], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(n, 448, 512, 3)


def wav_samples(path: Path) -> np.ndarray:
    with wave.open(str(path), 'rb') as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)


def best_lag(x, y):
    """Offset of x inside y (len(y) >= len(x)) with the highest normalised correlation."""
    n = 1 << (len(y) + len(x)).bit_length()
    c = np.fft.irfft(np.fft.rfft(y, n) * np.conj(np.fft.rfft(x, n)), n)[:len(y) - len(x) + 1]
    e = np.sqrt(np.convolve(y ** 2, np.ones(len(x)), 'valid')) * np.linalg.norm(x) + 1e-9
    k = int(np.argmax(c / e))
    return k, float(c[k] / e[k])


def pick_delay(pm, om, port_dir: Path, orig_dir: Path) -> int:
    """port_compare's constant field offset: the d in -6..6 (port caption vsync c shows the original's field at c + d)
    with the most identical pictures over three 40-frame samples; ties keep the documented +3."""
    fr, lo, hi = pm['frames'], *om['span']
    score = {d: 0 for d in range(-6, 7)}
    for p in (0.25, 0.5, 0.75):
        i0 = int(len(fr) * p)
        sel = fr[i0:i0 + 40]
        c0, c1 = sel[0][2], sel[-1][2]
        if c0 - 6 < lo or c1 + 6 >= hi:
            continue
        port = decode(port_dir, sel[0][0], len(sel))
        orig = decode(orig_dir, c0 - 6, c1 - c0 + 13)
        for d in score:
            score[d] += sum(1 for k, f in enumerate(sel) if np.array_equal(port[k], orig[f[2] + d - (c0 - 6)]))
    best = max(score.values())
    return 3 if best == 0 or score[3] == best else max(score, key=lambda d: (score[d], -abs(d - 3)))


def measure(take: str, sound: bool = True) -> Path:
    port_dir, orig_dir = PORT / take, ORIG / take
    pm, om = json.loads((port_dir / 'native.json').read_text()), json.loads((orig_dir / 'native.json').read_text())
    lo, hi = om['span']
    fr = pm['frames']
    d = pick_delay(pm, om, port_dir, orig_dir)
    share, mad, mx = [], [], []
    for i0 in range(0, len(fr), CHUNK):
        sel = fr[i0:i0 + CHUNK]
        cs = [f[2] + d for f in sel]
        a, b = max(lo, min(cs)), min(hi - 1, max(cs))
        port = decode(port_dir, sel[0][0], len(sel))
        orig = decode(orig_dir, a, b - a + 1) if b >= a else None
        for k, c in enumerate(cs):
            if orig is None or not a <= c <= b:
                share.append(None)
                mad.append(None)
                mx.append(None)
                continue
            df = np.abs(port[k].astype(np.int16) - orig[c - a].astype(np.int16))
            share.append(round(float((df.max(axis=2) > 0).mean()), 6))
            mad.append(round(float(df.mean()), 3))
            mx.append(int(df.max()))
        print(f'{take}: pictures {min(i0 + CHUNK, len(fr))}/{len(fr)}', file=sys.stderr, flush=True)
        del port, orig
    res = dict(format='diffmap-measured/1', take=take, delay=d, frames=len(fr),
               line=[f[1] if f[1] == 'full' else 'f' for f in fr], caption=[f[2] for f in fr],
               differ=share, mad=mad, max=mx, blocks=[])
    if sound and (port_dir / 'audio.wav').exists() and (orig_dir / 'audio.wav').exists():
        P = wav_samples(port_dir / 'audio.wav').astype(np.float32)
        O = wav_samples(orig_dir / 'audio.wav').astype(np.float32)
        pmk = {int(k): v for k, v in pm['marks'].items()}
        omk = {int(k): v for k, v in om['marks'].items()}
        vs = sorted(pmk)
        pos = [pmk[v] for v in vs]
        n = 48000
        for s0 in range(pmk[vs[0]], pmk[vs[-1]] - n + 1, n):
            j = min(bisect.bisect_left(pos, s0), len(vs) - 1)
            v = vs[j]
            cap = fr[min(v - 1, len(fr) - 1)][2] + d
            if cap not in omk:
                continue
            os0 = omk[cap] + (s0 - pos[j])
            ylo = max(0, os0 - 4800)
            y = O[ylo:os0 + n + 4800].mean(axis=1)
            x = P[s0:s0 + n].mean(axis=1)
            if len(y) < len(x) + 1:
                continue
            if not np.any(x) and not np.any(y):
                res['blocks'].append(dict(v=v, corr=1.0, db=0.0, port_rms=0.0, orig_rms=0.0, lag=0))
                continue
            k, c = best_lag(x, y)
            yy = y[k:k + n]
            rp, ro = float(np.sqrt((x ** 2).mean())), float(np.sqrt((yy ** 2).mean()))
            db = 20 * np.log10((rp + 1e-3) / (ro + 1e-3))
            res['blocks'].append(dict(v=v, corr=round(c, 4), db=round(float(db), 2), port_rms=round(rp, 1),
                                      orig_rms=round(ro, 1), lag=ylo + k - os0))
        print(f'{take}: sound {len(res["blocks"])} seconds', file=sys.stderr, flush=True)
    outp = OUT / 'measured' / f'{take}.json'
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res))
    return outp


def stretches_of(res: dict, clock: Clock) -> dict:
    take = res['take']
    sh = res['differ']
    rows, cur = [], None
    for i, s in enumerate(sh):
        if s is not None and s >= PIC_MIN:
            if cur and i - cur[1] <= MERGE_GAP:
                cur[1] = i
                cur[2].append(i)
            else:
                cur = [i, i, [i]]
                rows.append(cur)
    pics = []
    for a, b, idx in rows:
        vals = [sh[i] for i in idx]
        gpu = sum(1 for i in idx if res['line'][i] == 'full')
        f0, ex = clock.frame_of_v(take, a + 1)
        f1, _ = clock.frame_of_v(take, b + 1)
        pics.append(dict(takes=[take], areas=[], frame_start=f0, frame_end=f1, estimated=not ex,
                         frames_differing=len(idx), peak_share=max(vals), mean_share=round(float(np.mean(vals)), 5),
                         peak_max_level=max(res['max'][i] for i in idx), gpu_frames=gpu,
                         vsync=[res['caption'][a], res['caption'][b]], major=max(vals) >= PIC_MAJOR,
                         note=('GPU-drawn run (movie / title / page): one constant offset cannot align a movie, '
                               'so this is not a measure of its pictures' if gpu >= 0.9 * len(idx) and len(idx) > 300 else '')))
    snd, cur = [], None
    for blk in res['blocks']:
        bad = blk['corr'] < SND_CORR or abs(blk['db']) > SND_DB
        if not bad:
            continue
        f0, ex = clock.frame_of_v(take, blk['v'])
        f1 = f0 + 47
        if cur and f0 - cur['frame_end'] <= MERGE_GAP * 60:
            cur['frame_end'] = f1
            cur['seconds_differing'] += 1
            cur['min_corr'] = min(cur['min_corr'], blk['corr'])
            cur['max_db'] = max(cur['max_db'], abs(blk['db']))
        else:
            cur = dict(takes=[take], areas=[], frame_start=f0, frame_end=f1, estimated=not ex, seconds_differing=1,
                       min_corr=blk['corr'], max_db=abs(blk['db']))
            snd.append(cur)
    for r in snd:
        if any(p['note'] and p['frame_start'] <= r['frame_end'] and r['frame_start'] <= p['frame_end'] for p in pics):
            r['note'] = 'inside a GPU-drawn movie run: the movie\'s sound is not aligned at one offset either'
    base = [b['corr'] for b in res['blocks']]
    ds = [s for s in sh if s is not None]
    return dict(take=take, delay=res['delay'], frames=res['frames'],
                baseline=dict(picture_median=float(np.median(ds)) if ds else None,
                              picture_p90=float(np.percentile(ds, 90)) if ds else None,
                              identical=sum(1 for s in ds if s == 0), compared=len(ds),
                              sound_corr_median=float(np.median(base)) if base else None, sound_seconds=len(base)),
                picture=pics, sound=snd)


# --- the report ----------------------------------------------------------------------------------------------------

def fmt_spans(spans: list, limit: int = 60) -> str:
    rows = [f'{s["video_start"]}..{s["video_end"]}' + (' (est.)' if s['estimated'] else '') for s in spans[:limit]]
    return '; '.join(rows) + (f'; ... {len(spans) - limit} more' if len(spans) > limit else '')


def report() -> None:
    clock = Clock()
    ks = known(clock)
    meas = []
    for f in sorted((OUT / 'measured').glob('*.json')):
        meas.append(stretches_of(json.loads(f.read_text()), clock))
    meas.sort(key=lambda m: clock.take[m['take']]['start'])
    for m in meas:
        for key in ('picture', 'sound'):
            for r in m[key]:
                r.update(video_start=timecode(r['frame_start']), video_end=timecode(r['frame_end'] + 1),
                         seconds=round((r['frame_end'] + 1 - r['frame_start']) / FPS, 2))
    doc = dict(format='diffmap/1', video=dict(frames=clock.total, seconds=round(clock.total / FPS, 1),
                                              length=timecode(clock.total), takes_exact=clock.done,
                                              takes=len(clock.order), estimated_from=clock.estimated_from),
               thresholds=dict(picture_min_share=PIC_MIN, picture_major_share=PIC_MAJOR, sound_corr_below=SND_CORR,
                               sound_db_over=SND_DB, merge_gap=MERGE_GAP),
               known=ks, measured=meas)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'differences.json').write_text(json.dumps(doc, indent=1))
    L = ['# Where the port differs from the original in the video', '',
         f'The video is the port\'s recording of the whole guided run ({timecode(clock.total)} long when every take is '
         f'in; {clock.done} of {len(clock.order)} takes recorded so far'
         + (f', times after take {clock.estimated_from} are estimated from the original\'s vsync count and shift by a few '
            'frames at most per take until the port finishes them' if clock.estimated_from else '') + '). '
         'Times are H:MM:SS.ff (ff = frame of the second at 59.94).', '',
         '**Known** rows come from the port\'s documented residuals (port docs/FINISH_LINE.md L09 / L10), placed by the '
         'area or the exact take row they name: where the effect is on screen is approximate unless the row says exact. '
         '**Measured** rows come from comparing the port\'s take with the original\'s PCSX2 archive frame by frame and '
         'second by second (tools/youtube_video/diffmap.py; only takes with an original archive).', '']
    L += ['## 1. Exact spots (a named take and row)', '', '| Video time | Take / vsync | What differs | Size | Evidence |', '|---|---|---|---|---|']
    for s in ks:
        if s['where']['type'] == 'exact':
            for sp in s['spans']:
                L.append(f'| {sp["video_start"]}..{sp["video_end"]}{" (est.)" if sp["estimated"] else ""} | '
                         f'{s["where"]["take"]} {s["where"]["vsync"][0]}..{s["where"]["vsync"][1]} | {s["kind"]}: {s["what"]} | '
                         f'{s["size"]} | {s["evidence"]} |')
    L += ['', '## 2. Measured against the original', '']
    if not meas:
        L += ['(no take measured yet)', '']
    for m in meas:
        b = m['baseline']
        L += [f'### {m["take"]} (video {timecode(clock.take[m["take"]]["start"])}..'
              f'{timecode(clock.take[m["take"]]["start"] + clock.take[m["take"]]["n"])})', '',
              f'Field offset {m["delay"]:+d}; {b["compared"]} frames compared, {b["identical"]} identical, median share of '
              f'differing pixels {b["picture_median"]:.5f}, 90th percentile {b["picture_p90"]:.5f}; sound: {b["sound_seconds"]} '
              f'seconds, median correlation {b["sound_corr_median"]}. Rows below: frames over {PIC_MIN:.1%} of pixels '
              f'(merged within {MERGE_GAP} frames); seconds with correlation under {SND_CORR} or level off by over {SND_DB} dB.', '']
        if m['picture']:
            L += ['| Video time | Length | Picture: frames differing | Peak share of pixels | Largest level step | GPU-drawn frames | Note |',
                  '|---|---|---|---|---|---|---|']
            for r in m['picture']:
                L.append(f'| {r["video_start"]}..{r["video_end"]} | {r["seconds"]} s | {r["frames_differing"]} | '
                         f'{r["peak_share"]:.2%}{" (major)" if r["major"] else ""} | {r["peak_max_level"]} | {r["gpu_frames"]} | {r["note"]} |')
            L.append('')
        else:
            L += ['No picture stretch over the threshold.', '']
        if m['sound']:
            L += ['| Video time | Length | Sound: seconds differing | Lowest correlation | Largest level difference | Note |',
                  '|---|---|---|---|---|---|']
            for r in m['sound']:
                L.append(f'| {r["video_start"]}..{r["video_end"]} | {r["seconds"]} s | {r["seconds_differing"]} | '
                         f'{r["min_corr"]} | {r["max_db"]:.1f} dB | {r.get("note", "")} |')
            L.append('')
        else:
            L += ['No sound stretch over the threshold.', '']
    L += ['## 3. Known residuals, where each is on screen', '']
    for s in ks:
        if s['where']['type'] == 'exact':
            continue
        t = s['where']['type']
        L.append(f'### {s["id"]} ({s["kind"]}{", approximate" if s["approx"] else ""}{", wide" if s.get("wide") else ""})')
        L += ['', f'{s["what"]}. Size: {s["size"]}. Evidence: {s["evidence"]}.', '']
        if t in ('global', 'none'):
            L += ['Not tied to a place' + ('; not expected in the recorded run.' if t == 'none' else ' (no single time; state or everywhere).'), '']
        elif not s['spans']:
            L += ['No stretch yet (the port has not recorded it).' if t == 'gpu_pages' else 'No stretch of the run.', '']
        else:
            tot = sum(sp['seconds'] for sp in s['spans'])
            L += [f'{len(s["spans"])} stretches, {tot / 60:.1f} min in all: ' + fmt_spans(s['spans']), '']
    (OUT / 'DIFFERENCES.md').write_text('\n'.join(L) + '\n')
    print(f'wrote {OUT / "DIFFERENCES.md"} and differences.json')


def run_all() -> None:
    subprocess.run([sys.executable, str(HERE / 'port_run.py'), 'manifest'], check=True)
    for t in chain():
        if (ORIG / t / 'native.json').exists() and (PORT / t / 'port.json').exists() and port_meta(t):
            if not (OUT / 'measured' / f'{t}.json').exists():
                measure(t)
    report()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('known', 'measured', 'report', 'all'))
    ap.add_argument('takes', nargs='*')
    ap.add_argument('--no-sound', action='store_true')
    ap.add_argument('--port-dir', type=Path, help='measured: the port archives\' folder (default port_native/), '
                                                  'for a scratch re-record of a take')
    ap.add_argument('--out-dir', type=Path, help='measured: write OUT/measured/<take>.json here instead of diffmap/ '
                                                 '(keeps the run\'s own measurements)')
    a = ap.parse_args()
    global PORT, OUT
    if a.port_dir or a.out_dir:
        if a.cmd != 'measured':
            sys.exit('--port-dir / --out-dir are for measured only')
        PORT = a.port_dir.resolve() if a.port_dir else PORT
        OUT = a.out_dir.resolve() if a.out_dir else OUT
    if a.cmd == 'known':
        clock = Clock()
        for s in known(clock):
            print(f'{s["id"]:22} {s["kind"]:8} {len(s["spans"]):3} stretches', fmt_spans(s['spans'], 4))
    elif a.cmd == 'measured':
        for t in a.takes:
            print(measure(t, not a.no_sound))
    elif a.cmd == 'report':
        report()
    else:
        run_all()
    return 0


if __name__ == '__main__':
    sys.exit(main())
