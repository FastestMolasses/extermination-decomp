#!/usr/bin/env python3
"""heightmap.py - floor heights of a port EMCL (tools/export_collision.py's container) for
route scouting: every polygon facing up (normal y > 0.5) rasterised on an x/z grid.

  python3 tools/guided_run/heightmap.py ../extermination-port/assets/area02/sub0/area02.emcl \
      --box 280,20,440,110 --step 4 [--below 30]   # ASCII map: the highest floor per cell
  python3 tools/guided_run/heightmap.py EMCL --at 316,96.4      # every floor over a point

Reads only the port's own exported assets (generated locally from the user's disc; never
committed). Prints heights, no geometry dump. Source: export_collision.py's EMCL v1 layout.
"""
from __future__ import annotations

import argparse
import struct


def load(path):
    b = open(path, 'rb').read()
    magic, _ver, nv, npoly, nidx, _flags = struct.unpack_from('<4sIIIII', b, 0)
    assert magic == b'EMCL'
    o = 0x30
    verts = [struct.unpack_from('<3f', b, o + 12 * i) for i in range(nv)]
    o += 12 * nv
    polys = []
    for i in range(npoly):
        nx, ny, nz, d, first, vc, pset, attr, cls = struct.unpack_from('<4fIBBBB', b, o + 24 * i)
        polys.append(((nx, ny, nz, d), first, vc, attr))
    o += 24 * npoly
    idx = struct.unpack_from(f'<{nidx}H', b, o)
    out = []
    for (n, first, vc, attr) in polys:
        ring = [verts[idx[first + k]] for k in range(vc)]
        out.append((n, ring, attr))
    return out


def floors(polys):
    for n, ring, attr in polys:
        if n[1] > 0.5 and len(ring) >= 3:
            yield n, ring, attr


def inside(ring, x, z):
    c = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, zi = ring[i][0], ring[i][2]
        xj, zj = ring[j][0], ring[j][2]
        if (zi > z) != (zj > z) and x < (xj - xi) * (z - zi) / ((zj - zi) or 1e-9) + xi:
            c = not c
        j = i
    return c


def y_at(n, ring, x, z):
    # the plane through the ring (sign of d not assumed: use a vertex)
    vx, vy, vz = ring[0]
    return vy - (n[0] * (x - vx) + n[2] * (z - vz)) / n[1]


def at(polys, x, z):
    return sorted((round(y_at(n, r, x, z), 2), a) for n, r, a in floors(polys) if inside(r, x, z))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('emcl')
    ap.add_argument('--box', help='x0,z0,x1,z1')
    ap.add_argument('--step', type=float, default=4.0)
    ap.add_argument('--below', type=float, default=1e9, help='ignore floors above this y (ceilings, upper levels)')
    ap.add_argument('--at', help='x,z')
    ap.add_argument('--walls', help='y0,y1: mark cells crossed by a wall (normal y < 0.3) spanning that band as #')
    a = ap.parse_args()
    polys = load(a.emcl)
    if a.at:
        x, z = (float(v) for v in a.at.split(','))
        print(at(polys, x, z))
        return
    x0, z0, x1, z1 = (float(v) for v in a.box.split(','))
    fl = [(n, r, attr, min(p[0] for p in r), max(p[0] for p in r), min(p[2] for p in r), max(p[2] for p in r))
          for n, r, attr in floors(polys)]
    wall_cells = set()
    if a.walls:
        w0, w1 = (float(v) for v in a.walls.split(','))
        for n, r, _attr in polys:
            if abs(n[1]) >= 0.3 or len(r) < 3:
                continue
            ys = [p[1] for p in r]
            if max(ys) < w0 or min(ys) > w1:
                continue
            for i in range(len(r)):
                (ax, _ay, az), (bx, _by, bz) = r[i], r[(i + 1) % len(r)]
                steps = int(max(abs(bx - ax), abs(bz - az)) / (a.step / 3)) + 1
                for k in range(steps + 1):
                    px, pz = ax + (bx - ax) * k / steps, az + (bz - az) * k / steps
                    wall_cells.add((round((px - x0) / a.step), round((pz - z0) / a.step)))
    z = z1
    print('z \\ x ' + ' '.join(f'{x0 + i * a.step:>4.0f}' for i in range(int((x1 - x0) / a.step) + 1)))
    while z >= z0:
        cells = []
        x = x0
        while x <= x1 + 1e-6:
            ys = [y_at(n, r, x, z) for n, r, _at, ax0, ax1, az0, az1 in fl
                  if ax0 <= x <= ax1 and az0 <= z <= az1 and inside(r, x, z)]
            ys = [y for y in ys if y <= a.below]
            if (round((x - x0) / a.step), round((z - z0) / a.step)) in wall_cells:
                cells.append('   #')
            else:
                cells.append(f'{max(ys):>4.0f}' if ys else '   .')
            x += a.step
        print(f'{z:>6.0f} ' + ' '.join(cells))
        z -= a.step


if __name__ == '__main__':
    main()
