"""script.py - the caption script of one kept take, as an editable data file.

    .venv/bin/python tools/youtube_video/script.py draft g09_storage_boss

writes (or refreshes) tools/youtube_video/scripts/<take>.json, format
`yt-captions/1`, all times in take vsyncs (chain time = (chain offset + vsync) / 59.94):

  objectives  one per beat, from the take's timeline.json (segments.OBJECTIVES)
  locations   the take's location events (the area name shown under the picture)
  events      the ticker: timeline.json pickups / supplies / heals / movies / scenes /
              fights, and threats.json (the monitor): hits, infections, melee swings
              and the first sighting of every non-bug threat within 600 ticks
  notes       "what Claude was thinking or trying": written by hand (or by an agent)
              from docs/FULL_RUN_PLAN.md and the beat docstrings in
              tools/guided_run/segments.py; every note names its `source`. A draft
              keeps the notes already in the file and refreshes the rest.

Every entry carries `source` so a caption can be traced to the run's records.
Nothing is invented: a note without a recorded source does not belong here.
Run with the decomp .venv python (reads the take's rows.tbl for threats' ticks).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GP = ROOT / 'build/guided_play'
SCRIPTS = HERE / 'scripts'
sys.path.insert(0, str(ROOT.parent / 'pcsx2-fork/extermination/python'))
from pcsx2dbg.tables import Table  # noqa: E402

TICKER_KINDS = ('pickup', 'supply', 'heal', 'use', 'movie', 'scene', 'fight', 'save')
NEAR_GAP = 600
BAG_REWRITE = 5          # item events on one tick from which they are the game's own bag rewrite
# a note's `tag`: where the thought comes from (shown above the note)
TAGS = {'plan': 'PLAN', 'scouting': 'LEARNED IN SCOUTING', 'monitor': 'THREAT MONITOR'}


def threat_events(take: Path) -> list:
    path = take / 'threats.json'
    if not path.exists():
        return []
    rows = Table(take / 'rows.tbl').rows()
    vs = [r['vsync'] for r in rows]

    def vsync(t: int) -> int:                # threats.json's t is the take's tick + 3 (FULL_RUN_PLAN 8.8)
        return vs[min(max(t - 3, 0), len(vs) - 1)] - vs[0]
    out, seen = [], {}
    for e in json.loads(path.read_text())['events']:
        k, v = e['kind'], vsync(e['t'])
        src = f"threats.json t {e['t']} {k}"
        if k == 'hit':
            near = ', '.join(n for n, _d in e.get('near', [])[:1])
            out.append(dict(vsync=v, kind='hit', text=f"Hit: -{e['lost']:g} health ({e['hp']:g} left)"
                            + (f', {near} closest' if near else ''), source=src))
        elif k == 'infected':
            out.append(dict(vsync=v, kind='infected', text=f"Infection up to {e['inf']:g}", source=src))
        elif k == 'melee':
            out.append(dict(vsync=v, kind='melee', text=f"Melee swing at a {e['what']}", source=src))
        elif k == 'near' and e['what'] != 'bug':
            if e['t'] - seen.get(e['what'], -10 ** 9) >= NEAR_GAP:
                out.append(dict(vsync=v, kind='near', text=f"{e['what'].capitalize()} within {e['d']:.0f} units",
                                source=src))
            seen[e['what']] = e['t']
    return out


def ticker(events: list) -> list:
    """timeline.json's ticker events. Five or more item events on one tick are not play: the game
    rewrote the bag (g80's New Game+ reset at 5:33, FULL_RUN_PLAN section 71); they become one line."""
    items = ('pickup', 'use', 'supply', 'heal')
    per_tick: dict = {}
    for e in events:
        if e['kind'] in items:
            per_tick.setdefault(e['tick'], []).append(e)
    out, done = [], set()
    for e in events:
        if e['kind'] not in TICKER_KINDS:
            continue
        group = per_tick.get(e['tick'], []) if e['kind'] in items else []
        if len(group) >= BAG_REWRITE:
            if e['tick'] not in done:
                done.add(e['tick'])
                out.append(dict(vsync=e['vsync'], kind='bag', text=f'The game rewrites the bag ({len(group)} items)',
                                source=f"timeline.json: {len(group)} item events on tick {e['tick']} (not play)"))
            continue
        out.append(dict(vsync=e['vsync'], kind=e['kind'], text=e['label'],
                        source=f"timeline.json {e['kind']} ({e['source']})"))
    return out


def draft(name: str) -> Path:
    take = GP / name
    tl = json.loads((take / 'timeline.json').read_text())
    path = SCRIPTS / f'{name}.json'
    old = json.loads(path.read_text()) if path.exists() else {}
    doc = dict(format='yt-captions/1', take=name, stretch=tl.get('stretch'), vsyncs=tl['vsyncs'],
               objectives=[dict(vsync=b['start_vsync'], until=b['end_vsync'], text=b['objective'],
                                source=f"timeline.json beat {b['beat']} ({b['source']})") for b in tl['beats']],
               locations=[dict(vsync=e['vsync'], text=e['label'], area=e.get('area'), sub=e.get('sub'),
                               source='timeline.json location') for e in tl['events'] if e['kind'] == 'location'],
               events=sorted(ticker(tl['events']) + threat_events(take), key=lambda e: e['vsync']),
               tags=old.get('tags', TAGS), notes=old.get('notes', []))
    SCRIPTS.mkdir(exist_ok=True)
    path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
    print(f'{path}: {len(doc["objectives"])} objectives, {len(doc["events"])} events, {len(doc["notes"])} notes')
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=('draft',))
    ap.add_argument('takes', nargs='+')
    a = ap.parse_args()
    for name in a.takes:
        draft(name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
