#!/usr/bin/env python3
"""Fold the regenerated save states into the recordings' own folders: one copy, old names.

After the emulator moved to another PCSX2 base (docs/PCSX2_FORK.md "The move to
pcsx2-agent"), every save state that could be regenerated identically sits in a twin tree
beside its recording:

    build/startup-reference/fork-states/  ->  build/startup-reference/agent-states/
    build/fork_refs/                      ->  build/fork_refs_agent/
    build/guided_play/                    ->  build/guided_play_agent/
    build/drive_replay_guided/            ->  build/drive_replay_guided_agent/   (tables)

The recordings' other files (rows, RAM images, traces, cards, input logs) are the data and
have no second copy to choose from; many tools find a capture by the path of its state
file.  So the end state is: the regenerated state file takes the old file's place, under
the old name, and the twin trees go away.  This tool does that for every pair it can
prove:

  report   check every pair and print the list; changes nothing.  A pair is proven when
           the twin's regen.json says identical AND the four memory images tools read out
           of a state file (eeMemory.bin, iopMemory.bin, Scratchpad.bin, SPU2.bin) are
           byte-equal in both files; in SPU2.bin, the host addresses the old base wrote
           into its voice structures (zero in the new base's file) are the one allowed
           difference, counted in the list.
  apply    for each proven pair: the regenerated file replaces the old one (atomic
           rename), every other name of the old file (hard links: the next beat's source,
           fork-states/phase/beats, the guided beats in fork_refs) is re-linked to it, and
           the twin's sidecars (state.p2s.json / end.p2s.json, regen.json) move beside it.
           Table files that only the regenerated drive-table tree holds move into the old
           tree.  Needs --yes.  The old-format files are gone afterwards and nothing can
           bring them back: run it only on the user's word.

Neither mode touches a state without a proven twin, any other file of a recording, or the
twin trees' remaining files (regenerated duplicates of the recording's tables and cards;
the report gives their size so they can be removed afterwards).

    # macOS arm64, decomp .venv (zstandard); no emulator
    .venv/bin/python tools/adopt_regenerated.py report
    .venv/bin/python tools/adopt_regenerated.py apply --yes
    .venv/bin/python tools/adopt_regenerated.py report --build build/<task>/copy/build   # a test copy

Reads disc-derived state files under the ignored build/; prints paths, sizes and verdicts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_TREES = (('startup-reference/fork-states', 'startup-reference/agent-states'),
               ('fork_refs', 'fork_refs_agent'),
               ('guided_play', 'guided_play_agent'))
TABLE_TREES = (('drive_replay_guided', 'drive_replay_guided_agent'),)
LINK_TREES = ('fork_refs', 'startup-reference/fork-states', 'guided_play', 'human_play')
MEMORY = ('eeMemory.bin', 'iopMemory.bin', 'Scratchpad.bin', 'SPU2.bin')
VERSION = 'PCSX2 Savestate Version.id'


def raw_entry(path: Path, name: str) -> bytes:
    """One entry of exactly this file (no twin lookup: both files of a pair are read)."""
    import struct
    import zstandard
    with zipfile.ZipFile(path) as z:
        info = z.getinfo(name)
        if info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            return z.read(name)
    with open(path, 'rb') as f:
        f.seek(info.header_offset)
        lfh = f.read(30)
        nlen, elen = struct.unpack('<HH', lfh[26:30])
        f.seek(info.header_offset + 30 + nlen + elen)
        comp = f.read(info.compress_size)
    return zstandard.ZstdDecompressor().decompress(comp, max_output_size=info.file_size)


SPU2_MACHINE = 0x210004        # the registers and the 2 MiB of sound RAM, before the core structures


def host_pointer_fields(old: bytes, new: bytes) -> int | None:
    """SPU2.bin of two saves of one machine: the old base serialized host addresses inside
    its voice structures (8-byte fields after the sound RAM; they differ between two saves
    of the SAME machine on the old base), the new base writes zero there.  Returns the
    number of such fields when that is the whole difference, else None."""
    if len(old) != len(new) or old[:SPU2_MACHINE] != new[:SPU2_MACHINE]:
        return None
    fields = sorted({i & ~7 for i in range(SPU2_MACHINE, len(old)) if old[i] != new[i]})
    if any(new[f:f + 8] != bytes(8) for f in fields):
        return None
    return len(fields)


def version_of(path: Path) -> str:
    try:
        return '0x%08x' % int.from_bytes(raw_entry(path, VERSION)[:4], 'little')
    except Exception as e:  # noqa: BLE001
        return f'unreadable ({type(e).__name__})'


def pairs(build: Path):
    for old_rel, new_rel in STATE_TREES:
        old_tree, new_tree = build / old_rel, build / new_rel
        if not new_tree.is_dir():
            continue
        for new in sorted(new_tree.rglob('*.p2s')):
            yield old_tree / new.relative_to(new_tree), new


def check(old: Path, new: Path) -> dict:
    res = dict(old=str(old), new=str(new), proven=False)
    try:
        res['regen_identical'] = json.loads((new.parent / 'regen.json').read_text()).get('identical') is True
    except (OSError, ValueError):
        res['regen_identical'] = False
    if not old.is_file():
        res['why'] = 'no old file at this path'
        return res
    if not res['regen_identical']:
        res['why'] = 'regen.json does not say identical'
        return res
    res['old_version'], res['new_version'] = version_of(old), version_of(new)
    res['old_bytes'] = old.stat().st_size
    differ = []
    for name in MEMORY:
        try:
            x, y = raw_entry(old, name), raw_entry(new, name)
        except KeyError:
            differ.append(name + ' (missing)')
            continue
        if x == y:
            continue
        fields = host_pointer_fields(x, y) if name == 'SPU2.bin' else None
        if fields is None:
            differ.append(name)
        else:
            res['spu2_host_pointer_fields'] = fields
    res['memory_differs'] = differ
    if differ:
        res['why'] = 'memory differs: ' + ', '.join(differ)
        return res
    if res['old_version'] == res['new_version']:
        res['why'] = 'both files have the same save version (already adopted?)'
        return res
    res['proven'] = True
    return res


def link_map(build: Path) -> dict:
    names = defaultdict(list)
    for rel in LINK_TREES:
        tree = build / rel
        if tree.is_dir():
            for f in tree.rglob('*.p2s'):
                if not f.is_symlink():
                    st = f.stat()
                    names[(st.st_dev, st.st_ino)].append(f)
    return names


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def tree_bytes(tree: Path) -> int:
    seen, total = set(), 0
    for f in tree.rglob('*'):
        if f.is_file() and not f.is_symlink():
            st = f.stat()
            if (st.st_dev, st.st_ino) not in seen:
                seen.add((st.st_dev, st.st_ino))
                total += st.st_size
    return total


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('mode', choices=['report', 'apply'])
    ap.add_argument('--build', type=Path, default=ROOT / 'build')
    ap.add_argument('--yes', action='store_true', help='apply: the user said so')
    ap.add_argument('--list', type=Path, help='report: also write the per-file list here (json)')
    a = ap.parse_args()
    build = a.build.resolve()
    if a.mode == 'apply' and not a.yes:
        sys.exit('apply replaces old-format state files for good; pass --yes when the user said so')
    links = link_map(build)
    results, proven, freed, done = [], 0, 0, set()
    log = build / 'adopted_regenerated.json'
    for old, new in pairs(build):
        res = check(old, new)
        if res['proven']:
            st = old.stat()
            key = (st.st_dev, st.st_ino)
            res['names'] = [str(p) for p in links.get(key, [old])]
            if key in done:              # another twin of the same old file (base and phase clones)
                res['proven'], res['why'] = False, 'the old file was already adopted from another twin'
            else:
                done.add(key)
                proven += 1
                freed += st.st_size
        results.append(res)
        if a.mode == 'apply' and res['proven']:
            res['old_sha256'], res['new_sha256'] = sha(old), sha(new)
            os.replace(new, old)
            for name in (new.name + '.json', 'regen.json'):
                src, dst = new.parent / name, old.parent / name
                if src.exists() and not dst.exists():
                    os.replace(src, dst)
            for other in res['names']:
                other = Path(other)
                if other != old:
                    tmp = other.with_name(other.name + '.adopt-tmp')
                    os.link(old, tmp)
                    os.replace(tmp, other)
            res['adopted'] = True
    tables = []
    for old_rel, new_rel in TABLE_TREES:
        old_tree, new_tree = build / old_rel, build / new_rel
        if not new_tree.is_dir():
            continue
        for f in sorted(p for p in new_tree.rglob('*') if p.is_file()):
            dst = old_tree / f.relative_to(new_tree)
            if not dst.exists():
                tables.append(str(dst))
                if a.mode == 'apply':
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(f, dst)
    not_proven = [r for r in results if not r['proven']]
    print(f'{build}')
    print(f'state pairs: {len(results)}; proven identical: {proven} ({freed / 2**20:.0f} MiB of old-format files); '
          f'not proven: {len(not_proven)}')
    reasons = defaultdict(int)
    for r in not_proven:
        reasons[r.get('why', '?')] += 1
    for why, n in sorted(reasons.items()):
        print(f'  not proven, {n}: {why}')
    print(f'table files only the regenerated tree holds: {len(tables)}' + (' (moved)' if a.mode == 'apply' else ''))
    for _old_rel, new_rel in STATE_TREES + TABLE_TREES:
        tree = build / new_rel
        if tree.is_dir():
            print(f'  {new_rel}: {tree_bytes(tree) / 2**20:.0f} MiB in it now' +
                  (' (regenerated duplicates of the recording\'s other files; removable)' if a.mode == 'apply' else ''))
    out = dict(mode=a.mode, when=time.strftime('%Y-%m-%d %H:%M:%S'), build=str(build), proven=proven,
               not_proven=len(not_proven), old_bytes=freed, tables=tables, states=results)
    if a.mode == 'apply':
        prior = json.loads(log.read_text()) if log.exists() else []
        log.write_text(json.dumps(prior + [out], indent=1) + '\n')
        print(f'log: {log}')
    elif a.list:
        a.list.write_text(json.dumps(out, indent=1) + '\n')
        print(f'list: {a.list}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
