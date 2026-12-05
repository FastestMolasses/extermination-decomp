"""timeline.py - when each beat of a guided take ran, and what happened (docs/FULL_RUN_PLAN.md 8.8).

Every take of Claude's guided run (tools/record_guided_run.py) gets a
timeline.json beside its take.rec: the segment's beats with the game ticks they
started and ended on and a one-line objective each (segments.OBJECTIVES, else a
readable form of the beat name), and an events track (locations, pickups, item
uses, movies, scripted scenes, fights, saves, big heals) for the video's
captions and its chapter timestamps. The whole-run view (`chapters`) sums the
takes in chain order at 59.94 Hz, so a chapter's time is its place in the one
continuous recording.

Tick base: `tick` is the take's game-tick index from its start, i.e. the row of
rows.tbl and of take.rec's tick rows (take.rec's M rows, blocking movies, are not
ticks). threats.json's `t` is the monitor's own count, `tick + 3` on the kept
takes. `vsync` is vsyncs from the take's start (a movie or a load can run many
vsyncs inside one tick); video time is vsync / 59.94.

Sources of a timeline (each entry carries its `source`):
  live     written by the take itself (the beat boundaries the segment marked)
  rerun    a kept take's segment played again from its start state, hidden, its
           pad log identical to the kept input.log (record_guided_run.py backfill)
  derived  worked out offline (a kept take whose segment code drifted since; an
           event whose exact tick is not known)
Events from the ev table (pickups, uses, heals) are per tick: `live` / `rerun` /
`replay` (the kept pad log replayed). Locations, movies and scenes come from the
take's own rows.tbl / movie.tbl: `take`.

Area names: FULL_RUN_PLAN section 1 (the title cards, paraphrased, matched to the
public walkthrough's section names; a lead, never evidence). Item names: the item
catalog's (FULL_RUN_PLAN 3.4, 4).

Usage (decomp .venv python):
  .venv/bin/python tools/guided_run/timeline.py show g02_area11
  .venv/bin/python tools/guided_run/timeline.py chapters [--all]
  .venv/bin/python tools/guided_run/timeline.py refresh [take ...]       # after a rule here changed
  .venv/bin/python tools/record_guided_run.py backfill [take ...]      # kept takes (emulator, hidden)
Output lives in build/guided_play (ignored, derived from the user's disc).
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GP = ROOT / 'build/guided_play'
TICK_HZ = 59.94
FORMAT = 'guided-timeline/1'

# The ev table: one row per game tick (the same trigger as rows.tbl), read inside
# the emulator (no per-tick round trip, no effect on the game).
EV_SPANS = [dict(name='counter', src='ee', addr='0x70003B64', len=4),
            dict(name='inv', src='ee', addr='0x00810C64', len=0x60),      # C64 items, then the pools
            dict(name='vitals', src='ee', addr='0x008104D0', len=12)]     # player +0x220 health, +0x228 infection

# -- names ----------------------------------------------------------------------------

AREA_NAMES = {
    (11, None): 'Rear of Compound',
    (1, None): 'Section B',
    (0, 0): 'Section A', (0, 1): 'Section A', (0, 2): 'Section A, Security Room',
    (2, 0): 'Section C', (2, 1): 'Section C, supply room', (2, 2): 'Section C',
    (4, 0): 'Underground Storage', (4, 1): 'Storage / LV1 Lab Security',
    (22, None): 'Command Centre corridor',
    (6, None): 'Control Tower',
    (13, None): 'Front of Compound',
    (19, 0): 'Water Filtration Plant', (19, 1): 'B Wing ground facility',
    (15, 0): 'B Wing, infirmary and bar', (15, 1): 'B Wing roof',
    (3, 0): 'Section D', (3, 1): 'Section D, LV2 Lab access', (3, 2): 'Section D, LV2 Lab security',
    (7, None): 'LV1 Lab',
    (8, None): 'LV2 Lab',
    (14, None): 'Power Plant',
    (18, None): 'Transport plane',
    (17, None): 'Reactor roof',
    (16, None): 'Maximum Security',
    (20, None): 'Secret Naval Port',
    (21, None): 'Hovercraft',
}


def area_name(area: int, sub: int) -> str:
    return AREA_NAMES.get((area, sub)) or AREA_NAMES.get((area, None)) or f'AREA{area:02d} sub {sub}'


ITEM_NAMES = {
    0x00: 'tactical grip', 0x01: 'shotgun unit', 0x02: 'grenade launcher unit', 0x03: 'six-shot grenade launcher',
    0x04: 'flamethrower unit', 0x05: 'U.R.S. cover', 0x06: 'radar unit', 0x07: 'dot sight', 0x08: 'zoom scope',
    0x09: 'night vision scope', 0x0A: 'delta auto sight', 0x0B: 'interceptor unit', 0x0C: 'missile launcher A',
    0x0D: 'missile launcher B', 0x0E: 'missile launcher C', 0x0F: 'full-auto trigger group', 0x10: 'magazine',
    0x11: 'shells', 0x12: 'shells', 0x13: 'grenades', 0x14: 'grenades', 0x15: 'napalm', 0x16: 'missiles',
    0x17: 'suspension harness', 0x18: 'pulley harness', 0x19: 'climbing spikes', 0x1A: 'parka',
    0x1B: 'battery 6', 0x1C: 'battery 18', 0x1D: 'battery 24', 0x1E: 'recovery A', 0x1F: 'recovery B',
    0x20: 'MTS vaccine', 0x21: 'booster A', 0x22: 'booster B', 0x23: 'Alpha card', 0x24: 'Beta card',
    0x25: 'truck key', 0x26: 'train key', 0x27: 'crowbar', 0x28: "Gary's bomb", 0x2A: 'metal plate',
    0x2B: 'program disk', 0x2C: "Roger's knife",
}
for _i in range(15):
    ITEM_NAMES[0x2D + _i] = f'dog tag {_i + 1}'
SUPPLIES = set(range(0x10, 0x17)) | set(range(0x1E, 0x23))      # ammunition and healing: not chapters
HEALS = set(range(0x1E, 0x23))


def item_name(i: int) -> str:
    return ITEM_NAMES.get(i, f'item 0x{i:02X}')


# Fights: a beat that is the fight (start = its start, end = its end).
FIGHTS = {
    '_a04b_fight': ('Storage boss fight', 'Storage boss defeated'),
    '_g36_fight': ('Section A boss fight', 'Section A boss defeated'),
    '_g48_fight': ('Roger fight', 'Roger defeated'),
    '_g55_leapers': ('Leapers by the corridor', 'Both leapers down'),
    '_g67_exit': ('The leaper at the platform\'s foot', 'The leaper down'),
    '_g80_phase1': ('Final battle: the creature, first form', 'The first form defeated'),
    '_g82_fight': ('Final battle: the creature, second form', 'The second form defeated'),
    '_g89_fight': ('Final battle: the double', 'The double defeated'),
}
# Named movies and scenes: (take, n-th movie or scene of that take) -> label.
MOVIES = {('g01_title_newgame', 0): 'Opening movie', ('g75_area20_area21', 0): 'The hovercraft movie'}
SCENES = {('g47_area17_roger', 0): "Roger's death",
          ('g48_area17_cable', 0): "The Major's bridge",
          ('g48_area17_cable', 1): "The Major takes Gary's bomb",
          ('g48_area17_cable', 2): 'The console: the disk and the harness',
          ('g48_area17_cable', 3): 'The cable: the harness hooks on',
          ('g48_area17_cable', 4): 'The cable ride',
          ('g49_area11_area01', 0): 'The tower jump: east tower to the west tower',
          ('g49_area11_area01', 1): 'The exit fan: back into tunnel B',
          ('g56_area15_cindy', 0): 'Cindy takes the program disk',
          ('g62_area16_sub1', 0): 'The door panel drains the battery',
          ('g63_area16_recharge', 0): 'The bed room charger refills the battery',
          ('g64_area16_booth', 0): 'Falken at the hydraulic booth',
          ('g67_area16_out', 0): 'Back in the pit: the scene that unlocks door [48]',
          ('g70_area04_area13', 0): 'The lift ride up to the Front of Compound',
          ('g73_area04_area20', 0): 'The radio: the way to the dock through the security room',
          ('g73_area04_area20', 1): 'Arrival at the Secret Naval Port',
          ('g75_area20_area21', 0): 'Boarding the hovercraft',
          ('g75_area20_area21', 1): 'Arrival on the hovercraft',
          ('g77_area21_phase1', 0): 'Dennis: father and son',
          ('g77_area21_phase1', 1): 'The creature changes into its second form',
          ('g78_area21_phase2', 0): 'The second form falls'}   # (take, n-th scene of that take) -> label
END_SCENES = {1: 'The end: the credits', 3: 'The ending pictures'}   # end task 001AD740 states (GUIDED-69)
SCENE_MIN_S = 12.0           # a scripted stretch (selector set) at least this long is a scene event
                             # (a door's own stretch runs about 8.7 s)
LOCATION_HOLD = 30           # ticks a new area / sub must hold to count (loads flicker)
CHAPTER_KINDS = ('title', 'location', 'movie', 'scene', 'fight', 'pickup', 'save')
CHAPTER_GAP_S = 10.0         # YouTube: chapters at least 10 s apart
CHAPTER_SCENE_S = 20.0       # a scene is a chapter from this long (every scene stays an event)


# -- objectives -------------------------------------------------------------------------

_CODE = re.compile(r'^(?:[a-z]\d\d[a-z]?\d?|br|s\d|\d\d?|g\d\d)$')
_HEXY = re.compile(r'[0-9A-F]{5,}')


def humanize(beat: str) -> str:
    """A readable form of a beat name: '_a03e_door26' -> 'Door 26',
    'a01_s0_npc_first_talk' -> 'NPC first talk'."""
    parts = [p for p in beat.strip('_').split('_') if p]
    while len(parts) > 1 and _CODE.match(parts[0]):
        parts.pop(0)
    words = []
    for p in parts:
        p = _HEXY.sub('', p)
        if not p:
            continue
        m = re.match(r'^([a-zA-Z]+?)(\d+|[A-Z])$', p)
        if m and m.group(1).lower() not in ('a', 'b', 'c', 'g'):
            stem, num = m.groups()
            words += ['dog tag' if stem == 'tag' else stem, num]
        elif p == 'npc':
            words.append('NPC')
        else:
            words.append(p)
    text = ' '.join(words) or beat
    return text[0].upper() + text[1:]


def objective(beat: str, objectives: dict | None = None) -> str:
    if objectives and beat in objectives:
        return objectives[beat]
    return humanize(beat)


# -- reading a take -------------------------------------------------------------------------

def _table(path: Path):
    sys.path.insert(0, str(ROOT / 'tools'))
    import pcsx2_session as session
    if str(session.FORK_PY) not in sys.path:
        sys.path.insert(0, str(session.FORK_PY))
    from pcsx2dbg.tables import Table
    return Table(path).numpy()


def take_ticks(take: Path) -> dict:
    """Per tick of the take: counter, vsync from the start, area / sub / entry, the
    selector (scripts) and the phase, from rows.tbl (take.rec carries the same)."""
    start = json.loads((take / 'start.json').read_text())
    rows = _table(take / 'rows.tbl')
    v0 = start.get('vsync', 0)
    out = dict(counter=[], vsync=[], area=[], s8d=[], load=[], title=[], endst=[])
    for r in rows:
        out['counter'].append(struct.unpack('<I', r['counter'].tobytes())[0])
        out['vsync'].append(int(r['vsync']) - v0)
        a = r['area'].tobytes()
        out['area'].append((a[0], a[1], a[2]))
        spad, task0 = r['spad'].tobytes(), r['task0'].tobytes()
        out['s8d'].append(spad[1])
        out['load'].append(bool(r['bd8'].tobytes()[0]) or task0[9] == 5)
        # the end task 001AD740 (the slot's dispatcher mode 3): its state, else -1 (GUIDED-69, FULL_RUN_PLAN 69)
        out['endst'].append(task0[10] if task0[9] == 3 else -1)
        # take.rec's world test: area 0 is the title and AREA00, only the task tells them apart
        out['title'].append(not (a[0] or task0[9] == 5 or task0[11] or spad[1]))
    end = json.loads((take / 'end.json').read_text())
    out['end_vsync'] = end['vsync'] - v0
    return out


def tick_of_counter(tk: dict, counter: int) -> int:
    c = tk['counter']
    if not c:
        return 0
    k = counter - c[0]
    if 0 <= k < len(c) and c[k] == counter:
        return k
    try:
        return c.index(counter)
    except ValueError:
        return max(0, min(len(c) - 1, k))


def tick_of_vsync(tk: dict, vsync: int) -> int:
    import bisect
    return max(0, bisect.bisect_right(tk['vsync'], vsync) - 1)


# -- the timeline -------------------------------------------------------------------------

def beats_from_marks(tk: dict, marks: list, objectives: dict | None, source: str) -> list:
    """marks: [(beat, counter)] in run order (the counter when the beat began)."""
    n = len(tk['counter'])
    out = []
    for i, (beat, counter) in enumerate(marks):
        s = tick_of_counter(tk, counter)
        e = tick_of_counter(tk, marks[i + 1][1]) if i + 1 < len(marks) else n
        out.append(dict(beat=beat, objective=objective(beat, objectives), start_tick=s, end_tick=e,
                        start_vsync=tk['vsync'][s] if s < n else tk['end_vsync'],
                        end_vsync=tk['vsync'][e] if e < n else tk['end_vsync'], source=source))
    return out


_PASSAGE = re.compile(r'door|lift|hatch|exit|elevator|ladder|seal|slider|train|plane|tunnel|duct')


def pickups(tk: dict, ev_path) -> list:
    """(tick, item name) of every item count that rose, from an ev table."""
    out, prev = [], None
    for r in _table(ev_path):
        inv = r['inv'].tobytes()
        if prev is not None:
            t = tick_of_counter(tk, struct.unpack('<I', r['counter'].tobytes())[0])
            out += [(t, item_name(i)) for i in range(0x40) if inv[i] > prev[i]]
        prev = inv
    return out


def derive_rest(tk: dict, beats: list, rest: list, objectives: dict | None, got: list = ()) -> list:
    """Beats with no recorded start (a kept take whose segment code drifted since): the
    last recorded beat and `rest` share the ticks after the last recorded start. A beat
    whose objective is to take or use an item ends where that item's count changes (`got`:
    pickups()); a beat named for a passage (door, lift, ladder, ...) ends at the next area
    / sub / entry change; the others split what is left evenly. Every derived entry says so."""
    n = len(tk['counter'])
    s0 = beats[-1]['start_tick'] if beats else 0
    names = ([beats.pop()['beat']] if beats else []) + list(rest)
    changes = [k for k in range(max(s0, 1), n) if tk['area'][k] != tk['area'][k - 1] and not tk['load'][k]]
    ends: list = [None] * len(names)
    pos = s0
    for i, beat in enumerate(names):
        text = objective(beat, objectives)
        hit = next((t for t, item in got if t > pos and item in text), None) \
            if text.startswith(('Take', 'Find', 'Use booster')) else None
        if hit is not None:
            ends[i] = pos = hit + 1
        elif _PASSAGE.search(beat):
            nxt = next((k for k in changes if k > pos), None)
            if nxt is not None:
                ends[i] = pos = nxt
    ends[-1] = n
    out, start, i = [], s0, 0
    while i < len(names):
        j = next(k for k in range(i, len(names)) if ends[k] is not None)
        base, span = start, max(ends[j] - start, 0)
        for k in range(i, j + 1):
            e = ends[j] if k == j else base + span * (k - i + 1) // (j - i + 1)
            b = names[k]
            out.append(dict(beat=b, objective=objective(b, objectives), start_tick=start, end_tick=e,
                            start_vsync=tk['vsync'][min(start, n - 1)],
                            end_vsync=tk['vsync'][e] if e < n else tk['end_vsync'], source='derived'))
            start = e
        i = j + 1
    return beats + out


def _ev(tick, tk, kind, label, source, **kw):
    n = len(tk['vsync'])
    return dict(tick=tick, vsync=tk['vsync'][tick] if tick < n else tk['end_vsync'], kind=kind, label=label,
                source=source, **kw)


EV_KINDS = ('pickup', 'supply', 'use', 'supply-used', 'heal')     # from the ev table


def take_events(take: Path, tk: dict, ev_rows, ev_source: str, beats: list, keep: list | None = None,
                name: str | None = None) -> list:
    """The take's events. `keep`: ev-table events already worked out (refresh). `name`: the take's name when `take` is
    a try folder (the SCENES / MOVIES labels are keyed by the take's name, not tryNN)."""
    name = name or take.name
    events = list(keep or [])
    n = len(tk['counter'])
    # locations: every area / sub change that holds LOCATION_HOLD ticks (the title is not a place)
    cur, k = None, 0
    while k < n:
        a = tk['area'][k]
        key = (a[0], a[1])
        # the end task's NG+ reset rewrites the progress block's area bytes: not a place
        if key != cur and not tk['load'][k] and not tk['title'][k] and tk['endst'][k] < 0:
            hold = all((tk['area'][j][0], tk['area'][j][1]) == key for j in range(k, min(n, k + LOCATION_HOLD)))
            if hold:
                events.append(_ev(k, tk, 'location', area_name(*key), 'take', area=key[0], sub=key[1],
                                  entry=a[2], initial=cur is None))
                cur = key
        k += 1
    # movies (movie.tbl: the blocking movie flag per vsync)
    mpath = take / 'movie.tbl'
    if mpath.exists():
        mv = _table(mpath)
        v0 = json.loads((take / 'start.json').read_text()).get('vsync', 0)
        flags = [int(r['vsync']) - v0 for r in mv if struct.unpack('<I', r['movie'].tobytes())[0] == 1]
        groups = []
        for v in flags:
            if groups and v == groups[-1][1] + 1:
                groups[-1][1] = v
            else:
                groups.append([v, v])
        for i, (a, b) in enumerate(groups):
            t = tick_of_vsync(tk, a)
            beat = next((x for x in beats if x['start_tick'] <= t < x['end_tick']), None)
            label = MOVIES.get((name, i)) or 'Movie' + (f': {beat["objective"]}' if beat else '')
            events.append(dict(tick=t, vsync=a, kind='movie', label=label, source='take',
                               seconds=round((b - a + 1) / TICK_HZ, 1)))
    # scripted scenes: the selector set (not a load) for SCENE_MIN_S or longer; and the end task's credits (state 1)
    # and ending pictures (state 3), numbered with them in time order for the SCENES labels
    spans = []
    k = 0
    while k < n:
        if tk['s8d'][k] and not tk['load'][k] and tk['endst'][k] < 0:
            j = k
            while j < n and (tk['s8d'][j] or tk['load'][j]) and tk['endst'][j] < 0:
                j += 1
            spans.append((k, j))
            k = j
        elif tk['endst'][k] in END_SCENES:
            j = k
            while j < n and tk['endst'][j] == tk['endst'][k]:
                j += 1
            spans.append((k, j))
            k = j
        else:
            k += 1
    ns = 0
    for k, j in spans:
        secs = (tk['vsync'][j - 1] - tk['vsync'][k]) / TICK_HZ
        if secs >= SCENE_MIN_S:
            beat = next((b for b in beats if b['start_tick'] <= k < b['end_tick']), None)
            label = (SCENES.get((name, ns)) or END_SCENES.get(tk['endst'][k])
                     or 'Scene' + (f': {beat["objective"]}' if beat else ''))
            ns += 1
            events.append(_ev(k, tk, 'scene', label, 'take', seconds=round(secs, 1),
                              beat=beat['beat'] if beat else None))
    # fights: their beats
    for b in beats:
        if b['beat'] in FIGHTS:
            s, e = FIGHTS[b['beat']]
            events.append(_ev(b['start_tick'], tk, 'fight', s, b['source']))
            events.append(_ev(max(b['start_tick'], b['end_tick'] - 1), tk, 'fight', e, b['source']))
    # pickups, item uses and big heals: the ev table, per tick
    if keep is None and ev_rows is not None and len(ev_rows):
        prev = None
        hp_prev = None
        for i, r in enumerate(ev_rows):
            counter = struct.unpack('<I', r['counter'].tobytes())[0]
            t = tick_of_counter(tk, counter)
            inv = r['inv'].tobytes()
            hp, _x, inf = struct.unpack('<3f', r['vitals'].tobytes())
            if prev is not None and not tk['title'][t]:       # New Game fills the bag on the title
                for item in range(0x40):
                    a, b = prev[item], inv[item]
                    if b > a:
                        got = item_name(item)      # not `name`: that is the take's name (labels above)
                        kind = 'supply' if item in SUPPLIES else 'pickup'
                        label = f'Got {got}' + (f' x{b - a}' if b - a > 1 else '')
                        events.append(_ev(t, tk, kind, label, ev_source, item=item, count=b))
                    elif b < a:
                        kind = 'heal' if item in HEALS else 'use' if item not in SUPPLIES else 'supply-used'
                        events.append(_ev(t, tk, kind, f'Used {item_name(item)}', ev_source, item=item, count=b))
                pools = struct.unpack('<5H', inv[0x44:0x4E])
                old = struct.unpack('<5H', prev[0x44:0x4E])
                for pool, a, b in zip(('shells', 'grenades', 'napalm', None, 'missiles'), old, pools):
                    if pool and b > a:
                        events.append(_ev(t, tk, 'supply', f'Got {pool} +{b - a}', ev_source, count=b))
            if hp_prev is not None and hp - hp_prev >= 20 and not tk['title'][t]:
                events.append(_ev(t, tk, 'heal', f'Health {hp_prev:.0f} -> {hp:.0f}', ev_source,
                                  infection=round(inf, 1)))
            prev, hp_prev = inv, hp
    # saves: the take's card changed (the tick is not known: the take's end)
    cs, ce = take / 'card_start.ps2', take / 'card_end.ps2'
    if cs.exists() and ce.exists() and cs.read_bytes() != ce.read_bytes():
        events.append(_ev(n, tk, 'save', 'Game saved', 'derived'))
    events.sort(key=lambda e: (e['tick'], e['kind'] != 'location'))
    return events


def build(take: Path, marks: list | None, beats_source: str, ev_path: Path | None = None,
          ev_source: str = 'live', objectives: dict | None = None, extra: dict | None = None,
          beats: list | None = None, name: str | None = None) -> dict:
    """Write take/timeline.json. `marks` [(beat, counter)] or ready `beats`."""
    start = json.loads((take / 'start.json').read_text())
    tk = take_ticks(take)
    if beats is None:
        beats = beats_from_marks(tk, marks or [], objectives, beats_source)
    ev_rows = _table(ev_path) if ev_path is not None and Path(ev_path).exists() else None
    doc = dict(format=FORMAT, take=take.name, segment=start.get('segment'), stretch=start.get('stretch'),
               tick_hz=TICK_HZ, ticks=len(tk['counter']), vsyncs=tk['end_vsync'], beats_source=beats_source,
               events_source=ev_source if ev_rows is not None else 'take only',
               beats=beats, events=take_events(take, tk, ev_rows, ev_source, beats, name=name))
    if extra:
        doc.update(extra)
    (take / 'timeline.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


def refresh(name: str) -> dict:
    """Work out a timeline.json's take-table events again (locations, movies, scenes,
    fights, saves) after a rule here changed; its beats and ev-table events stay."""
    take = GP / name
    doc = json.loads((take / 'timeline.json').read_text())
    tk = take_ticks(take)
    keep = [e for e in doc['events'] if e['kind'] in EV_KINDS and not tk['title'][min(e['tick'], len(tk['title']) - 1)]]
    doc['events'] = take_events(take, tk, None, '', doc['beats'], keep=keep)
    (take / 'timeline.json').write_text(json.dumps(doc, indent=1) + '\n')
    return doc


# -- views --------------------------------------------------------------------------------

def clock(seconds: float) -> str:
    s = int(seconds)
    h, m, s = s // 3600, s // 60 % 60, s % 60
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m}:{s:02d}'


def chain_takes() -> list:
    chain = json.loads((GP / 'chain.json').read_text())
    return [t['name'] for t in chain['takes']]


def chain_offsets() -> dict:
    """vsyncs before each kept take in the one continuous recording."""
    off, total = {}, 0
    for name in chain_takes():
        off[name] = total
        s, e = (json.loads((GP / name / f).read_text()) for f in ('start.json', 'end.json'))
        total += e['vsync'] - s.get('vsync', 0)
    off['_total'] = total
    return off


def show(name: str, events: bool = True) -> int:
    path = GP / name / 'timeline.json'
    if not path.exists():
        print(f'{name}: no timeline.json')
        return 1
    doc = json.loads(path.read_text())
    off = chain_offsets().get(name, 0)
    print(f'{name}: {doc["stretch"]} ({doc["ticks"]} ticks, {clock(doc["vsyncs"] / TICK_HZ)}; beats: '
          f'{doc["beats_source"]}, events: {doc["events_source"]}); chain time starts {clock(off / TICK_HZ)}')
    for b in doc['beats']:
        print(f'  {clock(b["start_vsync"] / TICK_HZ):>7} [{clock((off + b["start_vsync"]) / TICK_HZ):>8}]  '
              f'{b["objective"]}  ({b["beat"]}, ticks {b["start_tick"]}..{b["end_tick"]}'
              f'{", derived" if b["source"] == "derived" else ""})')
    if events:
        print('  events:')
        for e in doc['events']:
            print(f'  {clock(e["vsync"] / TICK_HZ):>7} [{clock((off + e["vsync"]) / TICK_HZ):>8}]  '
                  f'{e["kind"]:<8} {e["label"]}{" *" if e["source"] == "derived" else ""}')
    return 0


def chapters(all_kinds: bool = False) -> list:
    """YouTube-style chapters over the chain: (seconds, label, derived)."""
    off = chain_offsets()
    out = [[0.0, ['Title screen, New Game'], False]]
    last_place = None
    missing = []
    for name in chain_takes():
        path = GP / name / 'timeline.json'
        if not path.exists():
            missing.append(name)
            continue
        doc = json.loads(path.read_text())
        for e in doc['events']:
            if not all_kinds and (e['kind'] not in CHAPTER_KINDS
                                  or e['kind'] == 'scene' and e.get('seconds', 0) < CHAPTER_SCENE_S):
                continue
            if e['kind'] == 'location':
                if e['label'] == last_place:
                    continue
                last_place = e['label']
            t = (off[name] + e['vsync']) / TICK_HZ
            derived = e['source'] == 'derived'
            if e['label'] == out[-1][1][-1]:
                continue
            if t - out[-1][0] < CHAPTER_GAP_S:
                labels = out[-1][1]
                what = e['label'].split(': ', 1)[-1]
                same = next((i for i, x in enumerate(labels) if x.split(': ', 1)[-1] == what and ': ' in x), None)
                if same is not None:              # a movie and a scene of one beat: the movie's label
                    if e['kind'] == 'movie':
                        labels[same] = e['label']
                elif len(labels) < 3 and e['label'] not in labels:
                    labels.append(e['label'])
                out[-1][2] = out[-1][2] or derived
            else:
                out.append([t, [e['label']], derived])
    if missing:
        print(f'(no timeline.json yet: {", ".join(missing)})', file=sys.stderr)
    return [(t, '; '.join(labels), d) for t, labels, d in out]


def print_chapters(all_kinds: bool = False) -> int:
    rows = chapters(all_kinds)
    for t, label, derived in rows:
        print(f'{clock(t)} {label}{" *" if derived else ""}')
    total = chain_offsets()['_total'] / TICK_HZ
    print(f'\n{len(rows)} chapters over {clock(total)} (59.94 Hz, the kept takes in chain order); '
          '* = a derived time (not a per-tick record)')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='command', required=True)
    p = sub.add_parser('show')
    p.add_argument('take')
    p.add_argument('--beats-only', action='store_true')
    p = sub.add_parser('chapters')
    p.add_argument('--all', action='store_true', help='every event kind, not only chapter kinds')
    p = sub.add_parser('refresh', help='re-derive the take-table events of timeline.json files (offline)')
    p.add_argument('takes', nargs='*')
    args = ap.parse_args()
    if args.command == 'show':
        return show(args.take, not args.beats_only)
    if args.command == 'refresh':
        for name in args.takes or [n for n in chain_takes() if (GP / n / 'timeline.json').exists()]:
            doc = refresh(name)
            print(f'{name}: {len(doc["events"])} events')
        return 0
    return print_chapters(args.all)


if __name__ == '__main__':
    sys.exit(main())
