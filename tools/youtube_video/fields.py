"""fields.py - a capture's displayed fields as the Original profile shows them.

    .venv/bin/python tools/youtube_video/fields.py frames CAPTURE_DIR --from V --count N > raw
    .venv/bin/python tools/youtube_video/fields.py meta CAPTURE_DIR

`frames` writes N raw 512x448 RGB24 pictures to stdout, one per vsync from take
vsync V: each 512x224 field line-doubled at its own interlaced height (the field
drawn on the half line one line lower, so the half-line offset cancels and the
picture does not bob; row 0 is then the display's black background). Nearest
neighbour, nothing blended (the port's Original profile, docs/PORT_PROFILES.md
and FIDELITY_FEATURES.md "Each field shown at its interlaced height").

The half line of a field comes from the draw environment that drew it: the
capture's loop-top table `draw` holds the frame lists' two context-1 environments
(FRAME_1 FBP, XYOFFSET_1); the field's DISPFB2 FBP names the slot that drew into
that buffer, and its OFY (1/16 px) ends in .0 or .5. A field no slot names (a
movie, a load) is shown on the whole line.

`meta` prints JSON: the take vsync base, per frame [take vsync, half line, health,
infection], and the audio marks' sample index per take vsync. Run with the decomp
.venv python (zstandard).
"""
from __future__ import annotations

import argparse
import bisect
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT.parent / 'pcsx2-fork/extermination/python'))
from pcsx2dbg.pxfs import Store  # noqa: E402
from pcsx2dbg.tables import Table  # noqa: E402

W, H = 512, 224


def env(blob: bytes) -> tuple[int, int | None]:
    """A context-1 (FRAME_1, XYOFFSET_1) A+D block -> (FBP, half line 0 / 1, or None)."""
    q = struct.unpack('<6Q', blob)
    if q[1] != 0x4C or q[5] != 0x18:
        return -1, None
    return q[0] & 0x1FF, {0: 0, 8: 1}.get((q[4] >> 32) & 0xF)


class Capture:
    def __init__(self, folder: Path):
        self.dir = Path(folder)
        self.info = json.loads((self.dir / 'capture.json').read_text())
        self.base = self.info['end']['vsync'] - self.info['take_vsyncs']    # agent vsync - take vsync
        self.store = Store(self.dir / 'store')
        self.fields = [f for f in self.store.fields() if f['circuit'] == 2] or self.store.fields()
        self.by_vsync = {f['vsync'] - self.base: f for f in self.fields}
        rows = Table(self.dir / 'draw.tbl').rows()
        self.draw_v = [r['vsync'] - self.base for r in rows]
        self.draw = [(env(r['env0']), env(r['env1']), struct.unpack('<3f', r['vitals'])) for r in rows]
        m = (self.dir / 'audio.wav.marks').read_bytes()
        self.marks = {struct.unpack_from('<I', m, o)[0] - self.base: struct.unpack_from('<Q', m, o + 24)[0]
                      for o in range(32, len(m) - 31, 32)}
        self._chunks: dict = {}

    def span(self) -> tuple[int, int]:
        vs = sorted(self.by_vsync)
        return vs[0], vs[-1] + 1

    def row_for(self, v: int):
        i = bisect.bisect_right(self.draw_v, v) - 1
        return self.draw[i] if i >= 0 else None

    def line(self, v: int) -> int | None:
        f, row = self.by_vsync[v], self.row_for(v)
        if row is None:
            return None
        fbp = f['regs'][5] & 0x1FF                      # DISPFB2 as the EE wrote it
        hits = [ln for (b, ln) in row[:2] if b == fbp]
        return hits[0] if len(hits) == 1 else None

    def vitals(self, v: int) -> tuple[float, float]:
        row = self.row_for(v)
        return (row[2][0], row[2][2]) if row else (0.0, 0.0)

    def rgb(self, v: int):
        import numpy as np
        import zstandard
        f = self.by_vsync[v]
        path = self.dir / 'store/fields' / f"{f['chunk']:06d}.dat"
        mm = self._chunks.get(path)
        if mm is None:
            mm = self._chunks[path] = path.read_bytes()
        raw = zstandard.ZstdDecompressor().decompress(mm[f['off']:f['off'] + f['len']], max_output_size=f['raw_len'])
        return np.frombuffer(raw, np.uint8).reshape(f['h'], f['w'], 4)[..., :3]

    def picture(self, v: int):
        """The 512x448 Original-profile picture of take vsync v."""
        import numpy as np
        fld = self.rgb(v)
        out = np.zeros((2 * fld.shape[0], fld.shape[1], 3), np.uint8)
        if self.line(v) == 1:
            out[1::2] = fld
            out[2::2] = fld[:-1]
        else:
            out[0::2] = fld
            out[1::2] = fld
        return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('frames', 'meta'))
    ap.add_argument('capture', type=Path)
    ap.add_argument('--from', dest='v0', type=int)
    ap.add_argument('--count', type=int)
    a = ap.parse_args()
    cap = Capture(a.capture)
    if a.cmd == 'meta':
        lo, hi = cap.span()
        frames = [[v, cap.line(v), *[round(x, 2) for x in cap.vitals(v)]] for v in range(lo, hi)]
        json.dump(dict(base=cap.base, span=[lo, hi], frames=frames,
                       marks={str(k): s for k, s in sorted(cap.marks.items())}), sys.stdout)
        return 0
    out = sys.stdout.buffer
    for v in range(a.v0, a.v0 + a.count):
        out.write(cap.picture(v).tobytes())
    out.flush()
    return 0


if __name__ == '__main__':
    sys.exit(main())
