"""compose.py - "Claude plays Extermination (PS2)": a captured window of a kept take
composed into the YouTube layout, one mathematically lossless .mkv master.

    python3 tools/youtube_video/compose.py g09_storage_boss \
        --capture build/youtube_video/capture/g09_storage_boss_13300_20620 \
        --start 3:43 --seconds 120 --out build/youtube_video/clip_g09_storage_boss.mkv \
        --stills 3:47,4:33,5:03,5:27

Layout (1920x1080, 59.94 fps): the game picture in the centre, 1194x896: the
Original profile's 512x448 picture (fields.py: each field line-doubled at its own
interlaced height) at 4:3, rows doubled exactly, columns nearest neighbour; no
smoothing, no CRT effect, nothing drawn over it. Left panel: the objective, the
place, health and infection (read inside the emulator per tick), the event ticker.
Right panel: Claude's notes (scripts/<take>.json). Top: title and the run clock
(chain time); bottom: how the run was played.

Sound: the capture's audio tap (the original's SPU2 output, 48 kHz s16 stereo),
cut at the same vsyncs as the picture with the tap's per-vsync marks, stored as
PCM. Video: libx264rgb -qp 0 (or --codec ffv1), RGB, lossless.

Runs with a python that has Pillow and numpy (the system python3); the field
decoding runs in the decomp .venv (fields.py, zstandard) and streams raw pictures.
Output is derived from the user's disc: build/ only, never committed.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import textwrap
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GP = ROOT / 'build/guided_play'
VENV_PY = ROOT / '.venv/bin/python'
FFMPEG = '/opt/homebrew/bin/ffmpeg'
FPS_NUM, FPS_DEN = 60000, 1001
TICK_HZ = 59.94
RATE = 48000
W, H = 1920, 1080
PIC_W, PIC_H = 1194, 896                       # 4:3 (896 * 4 / 3 = 1194.7), rows exactly 2x the 448
PIC_X, PIC_Y = (W - PIC_W) // 2, (H - PIC_H) // 2
PANEL_PAD = 26
LP = (PANEL_PAD, PIC_X - PANEL_PAD)            # left panel x range
RP = (PIC_X + PIC_W + PANEL_PAD, W - PANEL_PAD)

BG = (13, 15, 19)
INK = (236, 236, 238)
DIM = (150, 154, 162)
FAINT = (96, 100, 108)
ACCENT = (224, 122, 79)                        # labels
TEAL = (110, 196, 180)
HP_COL, INF_COL = (98, 190, 120), (196, 92, 196)
RULE = (40, 44, 52)

AVENIR = '/System/Library/Fonts/Avenir Next.ttc'   # ships with macOS
MENLO = '/System/Library/Fonts/Menlo.ttc'
FACES = {'bold': 0, 'demi': 2, 'medium': 5, 'regular': 7}
FOOTER = ('Original PS2 picture and sound: an exact replay of the kept take in PCSX2.  Played by route scripts '
          'and controllers Claude wrote and tuned between takes, not live per-frame AI;  the notes quote its run log.')


def font(face: str, size: int):
    if face == 'mono':
        return ImageFont.truetype(MENLO, size, index=1)
    return ImageFont.truetype(AVENIR, size, index=FACES[face])


def clock(seconds: float) -> str:
    s = int(seconds)
    return f'{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}'


def parse_time(text: str) -> float:
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(text.split(':'))))


def chain_offset(name: str) -> int:
    """vsyncs before the take in the one continuous recording (timeline.chain_offsets)."""
    total = 0
    for t in json.loads((GP / 'chain.json').read_text())['takes']:
        if t['name'] == name:
            return total
        s, e = (json.loads((GP / t['name'] / f).read_text()) for f in ('start.json', 'end.json'))
        total += e['vsync'] - s.get('vsync', 0)
    raise KeyError(name)


def wrap(d: ImageDraw.ImageDraw, text: str, f, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


class Chrome:
    """Everything outside the picture, drawn with Pillow; cached by its visible state."""

    def __init__(self, script: dict, take_label: str, offset: int):
        self.s, self.take_label, self.offset = script, take_label, offset
        self.f = dict(title=font('demi', 30), title2=font('medium', 30), clock=font('mono', 34),
                      clock_lbl=font('demi', 15), label=font('demi', 16), obj=font('demi', 30),
                      place=font('medium', 24), small=font('regular', 18), ev=font('medium', 18),
                      ev_t=font('mono', 15), note=font('medium', 23), tag=font('demi', 14), foot=font('regular', 17),
                      meter=font('medium', 17))
        self.cache: dict = {}
        self.base = self._base()

    def _label(self, d, x, y, text, col=ACCENT):
        d.text((x, y), ' '.join(text), font=self.f['label'], fill=col)      # letter-spaced caps

    def _base(self) -> Image.Image:
        im = Image.new('RGB', (W, H), BG)
        d = ImageDraw.Draw(im)
        d.text((PANEL_PAD, PIC_Y // 2), 'Claude plays ', font=self.f['title2'], fill=DIM, anchor='lm')
        x = PANEL_PAD + d.textlength('Claude plays ', font=self.f['title2'])
        d.text((x, PIC_Y // 2), 'Extermination', font=self.f['title'], fill=INK, anchor='lm')
        x += d.textlength('Extermination ', font=self.f['title'])
        d.text((x, PIC_Y // 2), '(PS2, 2001)', font=self.f['title2'], fill=DIM, anchor='lm')
        lines = wrap(d, FOOTER, self.f['foot'], W - 2 * PANEL_PAD)
        y0 = PIC_Y + PIC_H + (H - PIC_Y - PIC_H) // 2 - (len(lines) - 1) * 12
        for i, ln in enumerate(lines):
            d.text((W // 2, y0 + i * 24), ln, font=self.f['foot'], fill=FAINT, anchor='mm')
        d.rectangle((PIC_X - 2, PIC_Y - 2, PIC_X + PIC_W + 1, PIC_Y + PIC_H + 1), outline=RULE, width=2)
        return im

    @staticmethod
    def _at(items: list, v: int):
        cur = None
        for it in items:
            if it['vsync'] <= v:
                cur = it
        return cur

    def state(self, v: int, hp: float, inf: float) -> tuple:
        obj = self._at(self.s['objectives'], v)
        loc = self._at(self.s['locations'], v)
        evs = tuple(i for i, e in enumerate(self.s['events']) if e['vsync'] <= v)[-5:]
        notes = tuple(i for i, n in enumerate(self.s['notes']) if n['vsync'] <= v < n['until'])[-3:]
        secs = int((self.offset + v) / TICK_HZ)
        return (id(obj), id(loc), evs, notes, secs, int(round(hp)), int(round(inf)))

    def render(self, v: int, hp: float, inf: float) -> np.ndarray:
        key = self.state(v, hp, inf)
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        im = self.base.copy()
        d = ImageDraw.Draw(im)
        # top right: the run clock (chain time)
        d.text((W - PANEL_PAD, PIC_Y // 2 + 2), clock((self.offset + v) / TICK_HZ), font=self.f['clock'], fill=INK,
               anchor='rm')
        cw = d.textlength('0:00:00', font=self.f['clock'])
        d.text((W - PANEL_PAD - cw - 14, PIC_Y // 2 + 2), 'R U N', font=self.f['clock_lbl'], fill=ACCENT, anchor='rm')
        # left panel
        x0, x1 = LP
        wdt = x1 - x0
        y = PIC_Y + 6
        self._label(d, x0, y, 'OBJECTIVE')
        y += 30
        obj = self._at(self.s['objectives'], v)
        for ln in wrap(d, obj['text'] if obj else '', self.f['obj'], wdt)[:4]:
            d.text((x0, y), ln, font=self.f['obj'], fill=INK)
            y += 38
        y = max(y + 26, PIC_Y + 220)
        self._label(d, x0, y, 'WHERE')
        y += 28
        loc = self._at(self.s['locations'], v)
        for ln in wrap(d, loc['text'] if loc else '', self.f['place'], wdt)[:2]:
            d.text((x0, y), ln, font=self.f['place'], fill=INK)
            y += 30
        d.text((x0, y + 2), self.take_label, font=self.f['small'], fill=DIM)
        y += 56
        self._label(d, x0, y, 'PLAYER')
        y += 30
        for name, val, col in (('Health', hp, HP_COL), ('Infection', inf, INF_COL)):
            d.text((x0, y), name, font=self.f['meter'], fill=DIM)
            d.text((x1, y), f'{val:.0f}', font=self.f['meter'], fill=INK, anchor='ra')
            y += 26
            d.rounded_rectangle((x0, y, x1, y + 10), radius=5, fill=RULE)
            fillw = int(round(wdt * max(0.0, min(val, 100.0)) / 100.0))
            if fillw > 0:
                d.rounded_rectangle((x0, y, x0 + max(fillw, 10), y + 10), radius=5, fill=col)
            y += 28
        y += 18
        self._label(d, x0, y, 'EVENTS')
        y += 30
        evs = [e for e in self.s['events'] if e['vsync'] <= v][-5:][::-1]
        for i, e in enumerate(evs):
            col = INK if i == 0 and v - e['vsync'] < 5 * TICK_HZ else (DIM if i < 2 else FAINT)
            d.text((x0, y + 3), clock((self.offset + e['vsync']) / TICK_HZ), font=self.f['ev_t'], fill=FAINT)
            tx = x0 + d.textlength('0:00:00 ', font=self.f['ev_t'])
            lines = wrap(d, e['text'], self.f['ev'], x1 - tx)[:2]
            for ln in lines:
                d.text((tx, y), ln, font=self.f['ev'], fill=col)
                y += 24
            y += 8
            if y > PIC_Y + PIC_H - 30:
                break
        # right panel: Claude's notes, newest first
        x0, x1 = RP
        y = PIC_Y + 6
        self._label(d, x0, y, "CLAUDE'S NOTES")
        y += 34
        notes = [n for n in self.s['notes'] if n['vsync'] <= v < n['until']][-3:][::-1]
        for i, n in enumerate(notes):
            tag = self.s.get('tags', {}).get(n.get('tag'), (n.get('tag') or '').upper())
            if tag:
                d.text((x0, y), ' '.join(tag), font=self.f['tag'], fill=TEAL if i == 0 else FAINT)
                y += 24
            for ln in wrap(d, n['text'], self.f['note'], x1 - x0):
                d.text((x0, y), ln, font=self.f['note'], fill=INK if i == 0 else DIM)
                y += 31
            y += 14
            if i + 1 < len(notes):
                d.line((x0, y, x1, y), fill=RULE, width=1)
                y += 18
            if y > PIC_Y + PIC_H - 60:
                break
        arr = np.asarray(im, dtype=np.uint8).copy()
        if len(self.cache) > 64:
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = arr
        return arr


def audio_slice(capture: Path, marks: dict, v0: int, n: int) -> tuple[bytes, dict]:
    """The tap's samples of take vsyncs v0 .. v0 + n (per-vsync marks), padded / trimmed to the video's
    exact length (n frames at 60000/1001 fps)."""
    with wave.open(str(capture / 'audio.wav'), 'rb') as w:
        assert w.getframerate() == RATE and w.getnchannels() == 2 and w.getsampwidth() == 2
        pcm = w.readframes(w.getnframes())
    s0, s1 = marks[str(v0)], marks.get(str(v0 + n))
    if s1 is None:
        s1 = len(pcm) // 4
    want = round(n * RATE * FPS_DEN / FPS_NUM)
    data = pcm[s0 * 4:s1 * 4]
    got = len(data) // 4
    data = data[:want * 4] + b'\0' * (4 * max(0, want - got))
    return data, dict(first_sample=s0, tap_samples=got, video_samples=want, adjusted=want - got)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('take')
    ap.add_argument('--capture', type=Path, required=True)
    ap.add_argument('--script', type=Path, help='default tools/youtube_video/scripts/<take>.json')
    ap.add_argument('--start', required=True, help='take time M:SS (rounded up to a whole vsync)')
    ap.add_argument('--seconds', type=float, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--stills', default='', help='take times M:SS[.s], comma separated: PNGs of the composed frame')
    ap.add_argument('--codec', choices=('x264rgb', 'ffv1'), default='x264rgb')
    ap.add_argument('--preset', default='veryfast', help='x264 preset (lossless either way; slower = smaller)')
    ap.add_argument('--threads', type=int, default=4)
    a = ap.parse_args()

    script = json.loads((a.script or HERE / 'scripts' / f'{a.take}.json').read_text())
    meta = json.loads(subprocess.run([str(VENV_PY), str(HERE / 'fields.py'), 'meta', str(a.capture)],
                                     check=True, capture_output=True).stdout)
    frames = {f[0]: f for f in meta['frames']}
    v0 = int(-(-parse_time(a.start) * TICK_HZ // 1))
    n = int(round(a.seconds * TICK_HZ))
    if v0 not in frames or v0 + n - 1 not in frames:
        sys.exit(f'window {v0}..{v0 + n} not inside the capture {meta["span"]}')
    stills = {int(round(parse_time(t) * TICK_HZ)): t for t in a.stills.split(',') if t}
    offset = chain_offset(a.take)
    start = json.loads((GP / a.take / 'start.json').read_text())
    chrome = Chrome(script, f'take {a.take.split("_")[0]}  ·  {start.get("stretch", "").split(" ")[0]}', offset)

    out = a.out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    work = out.parent / (out.stem + '_work')
    work.mkdir(exist_ok=True)
    pcm, ainfo = audio_slice(a.capture, meta['marks'], v0, n)
    wav = work / 'audio.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm)
    vcodec = (['-c:v', 'libx264rgb', '-qp', '0', '-preset', a.preset] if a.codec == 'x264rgb'
              else ['-c:v', 'ffv1', '-level', '3', '-pix_fmt', 'bgr0', '-g', '1', '-slices', '16', '-slicecrc', '1'])
    enc = subprocess.Popen([FFMPEG, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-framerate', f'{FPS_NUM}/{FPS_DEN}', '-i', '-', '-i', str(wav), '-map', '0:v', '-map', '1:a',
                            *vcodec, '-threads', str(a.threads), '-c:a', 'pcm_s16le',
                            '-metadata', f'title=Claude plays Extermination (PS2): {a.take}', str(out)],
                           stdin=subprocess.PIPE)
    src = subprocess.Popen([str(VENV_PY), str(HERE / 'fields.py'), 'frames', str(a.capture), '--from', str(v0),
                            '--count', str(n)], stdout=subprocess.PIPE)
    cols = ((np.arange(PIC_W) + 0.5) * 512 / PIC_W).astype(np.intp)
    rows = np.arange(PIC_H) // 2
    stills_dir = out.parent / 'stills'
    t0 = time.monotonic()
    for i in range(n):
        v = v0 + i
        raw = src.stdout.read(512 * 448 * 3)
        if len(raw) != 512 * 448 * 3:
            sys.exit(f'fields.py ended at frame {i}')
        pic = np.frombuffer(raw, np.uint8).reshape(448, 512, 3)
        _v, _line, hp, inf = frames[v]
        canvas = chrome.render(v, hp, inf).copy()
        canvas[PIC_Y:PIC_Y + PIC_H, PIC_X:PIC_X + PIC_W] = pic[rows][:, cols]
        enc.stdin.write(canvas.tobytes())
        if v in stills:
            stills_dir.mkdir(exist_ok=True)
            Image.fromarray(canvas).save(stills_dir / f'{out.stem}_{stills[v].replace(":", "m")}.png')
        if i % 600 == 0:
            print(f'{i}/{n} frames, {i / max(time.monotonic() - t0, 1e-6):.1f} fps', flush=True)
    src.wait()
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit('ffmpeg failed')
    rep = dict(take=a.take, take_vsyncs=[v0, v0 + n], frames=n, chain_start=clock((offset + v0) / TICK_HZ),
               audio=ainfo, codec=a.codec, seconds=round(time.monotonic() - t0, 1), bytes=out.stat().st_size,
               half_lines={str(k): sum(1 for i in range(n) if frames[v0 + i][1] == k) for k in (0, 1, None)})
    (work / 'compose.json').write_text(json.dumps(rep, indent=1) + '\n')
    print(json.dumps(rep))
    return 0


if __name__ == '__main__':
    sys.exit(main())
