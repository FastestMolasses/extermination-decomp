"""segments.py - the guided run's segments, one per take (docs/FULL_RUN_PLAN.md 8.2).

Each segment drives a route_capture.Route over the live GuidedSession (one
main-loop tick per step, pad only) and decides from emulated memory only, so a
take plays the same hidden or visible. Sources (src) are our own: route_capture's
beat functions and path constants (closed loop: re-steered live from wherever
the chain stands), fork_states' title driver, the route docs, code reads, or
"new" (scouted by this run). Nothing comes from the user's own recordings.

The beat functions are reused unchanged except for their counter pins (br_pin,
dmg_pin, opt_pin): those wait for the main-loop counter of the source snapshot a
beat was first recorded from, which means nothing in the continuous chain, so
they are no-ops here.
"""
from __future__ import annotations

import math
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import route_capture as rc  # noqa: E402

for _pin in ('br_pin', 'dmg_pin', 'opt_pin'):
    setattr(rc, _pin, lambda r, beat: r.set_pad(0))


def health(r) -> float:
    import struct
    return struct.unpack('<f', r.s.read(rc.PLAYER + 0x220, 4))[0]


class Segment:
    attempt = 0
    varied = ''

    def __init__(self, name, stretch, src, run, done, floor=(0.0, 100.0)):
        self.name, self.stretch, self.src = name, stretch, src
        self._run, self._done, self._floor = run, done, floor

    def run(self, r, info):
        return self._run(self, r, info)

    def done(self, r, s):
        return self._done(self, r, s)

    def floor(self, cp):
        hp_min, inf_max = self._floor
        if cp.get('hp', 0) < hp_min:
            return False, f'health {cp.get("hp")} < {hp_min}'
        if cp.get('inf', 0) > inf_max:
            return False, f'infection {cp.get("inf")} > {inf_max}'
        return True, ''


# -- S01: the title, New Game, the opening, first control ----------------------------

def title_to_new_game(r, info, budget=None):
    """fork_states.title_inputs (route_census's title driver), closed loop: Cross
    when the fade is clear, every 120 ticks, released at n % 120 == 9, until the
    area byte leaves 0 (NEW GAME committed). `budget` caps the ticks (the probe)."""
    info['target'] = 'title: NEW GAME'
    n = 0
    while r.rows[-1]['area'][:2] == '00':
        if n % 120 == 5 and r.rows[-1]['fade'][:8] == '00000000':
            r.set_pad(rc.PAD['CROSS'])
        elif n % 120 == 9:
            r.set_pad(0)
        r.step(1)
        n += 1
        if budget is not None and n >= budget:
            return False
        if n > 4000:
            raise TimeoutError('NEW GAME not committed in 4000 ticks')
    r.set_pad(0)
    return True


def s01_run(seg, r, info):
    mark(r, info, '_title')
    title_to_new_game(r, info)
    info['target'] = 'the New Game movie and the AREA11 opening (the movie plays inside one tick)'
    mark(r, info, '_opening')
    r.until(rc.cutscene, 4000)
    r.until(rc.in_control, 8000)
    info['target'] = 'first control'
    mark(r, info, '_first_control')
    r.idle(30)


def s01_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '0b' and rc.in_control(row)
    return ok, 'first control in AREA11' if ok else f'not in control: {rc.summary(row)}'


# -- the probe (FULL_RUN_PLAN 9 step 1): a scripted pad for N seconds ---------------

def probe_run(seg, r, info):
    budget = int(seg.seconds * 59.94)
    if not title_to_new_game(r, info, budget):
        return
    # past NEW GAME: a varied pad (sticks, buttons) for the rest, ignored by the
    # opening's cutscene where it runs but logged like any input
    while len(r.rows) < budget:
        k = len(r.rows)
        a = k / 37.0
        r.set_pad(rc.PAD['SQUARE'] if k % 97 < 3 else 0, int(128 + 100 * math.sin(a)), int(128 + 100 * math.cos(a)))
        r.step(1)
    r.set_pad(0)


def probe_done(seg, r, s):
    return True, 'probe'


# -- S02: AREA11, the rear entrance --------------------------------------------------

def beats(*variants, lead_in=0, guard=None, heal_below=50.0):
    """route_capture beat functions by name, in order (closed loop). With several
    variants, try n plays variant min(n, last) (seg.varied records which).
    lead_in: neutral ticks first (after the opening the player cannot move until
    about 72 ticks past first control, measured: a walk started earlier reads as
    stuck)."""
    table = {}
    for _name in dir(rc):                    # every route group's beat list (BEATS, A01_BEATS, ...)
        group = getattr(rc, _name)
        if _name.endswith('BEATS') and isinstance(group, list):
            table.update({b[0]: b[2] for b in group if isinstance(b, tuple) and len(b) == 3 and callable(b[2])})
    table['_settle'] = settle_beat
    table['_plateau_to_crevice'] = plateau_to_crevice
    table['_a01_out'] = a01_out
    table['_a00_cage_door'] = a00_cage_door
    table['_a02_tag5'] = a02_tag5
    table['_a02_panel'] = a02_panel
    table['_a06_booster'] = a06_booster
    table['_a06_south'] = a06_south
    table['_a06b_jump'] = a06b_jump
    table['_a06_crate_south_door2'] = a06_crate_south_door2
    table['_a04b_shotgun'] = a04b_shotgun
    table['_a04b_door45'] = a04b_door45
    table['_a04b_reader'] = a04b_reader
    table['_a04b_room_items'] = a04b_room_items
    table['_a04b_fight'] = a04b_fight
    table['_a04b_drop'] = a04b_drop
    table.update(EXTRA_BEATS)                # S10 on: registered next to their beats

    def run(seg, r, info):
        names = variants[min(seg.attempt, len(variants) - 1)]
        seg.varied = f'variant {min(seg.attempt, len(variants) - 1)}: ' + ','.join(names)
        if lead_in:
            info['target'] = f'{lead_in} idle ticks'
            mark(r, info, '_lead_in')
            r.idle(lead_in)
        for n in names:
            info['target'] = n
            seg.at = n
            # as route_capture.run_beat: each beat starts with one fresh row (its
            # sampler switch re-reads rows[0]); main-line beats on the default sampler
            sampler = rc.Sampler(r.s)
            r.sampler, r.now = sampler, (lambda sm=sampler: rc.decode(sm.raw()))
            r.rows = [dict(r.now(), f=r.frame_index)]
            mark(r, info, n)
            if guard is not None and hasattr(r, 'guarded'):
                with r.guarded(heal_below=heal_below, allow=guard):
                    table[n](r)
            else:
                table[n](r)
    return run


def mark(r, info, beat: str) -> None:
    """The timeline (timeline.py): a beat starts at the main-loop counter of the
    route's newest row. It reads nothing and sends nothing, so the take's pad is
    the same with or without it."""
    info.setdefault('marks', []).append((beat, r.rows[-1]['counter']))


def settle_beat(r):
    """Between two beats: out of a ledge or ladder action (8, 0x10, 0x11) and back to
    plain control (the ladder foot left the player in action 8 in g02's try 1)."""
    for _ in range(600):
        row = r.rows[-1]
        if rc.in_control(row) and row['clip'] == 0:
            break
        if row['m1F0'] in (8, 0x10):
            r.set_pad(0, 0x7F, 0xFF)             # stick back: let go of the ledge
        else:
            r.set_pad(0)
        r.step(1)
    r.set_pad(0)
    rc.settle(r, 20)


def a01_out(r):
    """Out of AREA01's control room by its door (route_capture a01_door_out_of_control)."""
    rc.use_a01_sampler(r)
    rc.a01_door_out_of_control(r)


def a00_cage_door(r):
    """Before a00_04: walk at full stick to the cage door [55]'s Use point (209.5, -1681.5)
    (a00_04's half-stick approach is capped at 200 ticks; the chain's a00_03 ended further
    away than the beat's source and the approach stopped 5 units short; dry run 2026-11-16)."""
    rc.use_a00_sampler(r)
    rc.walk_path(r, [(209.5, -1681.5)], tol=1.0, limit=600)
    r.set_pad(0)
    rc.settle(r, 10)


def nearest_bug(r) -> float:
    """The distance to the nearest live bug / leaping bug / worm (the monitor's last read)."""
    from threats import POLICY
    sn = r.monitor.last
    if sn is None:
        return 1e9
    d = [math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]) for _s, b, hp, p in sn.actors
         if POLICY[b][2] == 'melee' and hp > 0 and abs(p[1] - sn.pos[1]) < 12]
    return min(d) if d else 1e9


def clear_bugs(r, radius: float = 14.0, quiet: int = 40, limit: int = 600) -> None:
    """Stand (the monitor melees what comes into reach) until no bug has been within
    `radius` for `quiet` ticks, or `limit` ticks: before a Use that a bite would take."""
    calm = 0
    with r.guarded(allow={'rock', 'melee'}):
        for _ in range(limit):
            r.set_pad(0)
            r.step(1)
            calm = calm + 1 if nearest_bug(r) > radius else 0
            if calm >= quiet:
                break


def a02_tag5(r):
    """Dog tag 5 (AREA02 sub 0 g[17], (316, 15.9, 96.4); FULL_RUN_PLAN 4) from a02_03's end on
    the east platform (y 15): north up the lane between the crate stacks (EMCL height map, x
    310..320; scouted hidden from a02_03's fork_refs end, 2026-11-16: taken, C64 0x31), Use
    facing +z from (316, 93.4), the page closed with Triangle; back south to (314, 48)."""
    rc.use_a02_sampler(r)
    rc.walk_path(r, [(314, 46), (316, 70), (316, 88)], tol=1.2, limit=400)
    r.set_pad(0)
    clear_bugs(r, 12.0, 30, 300)
    with r.calm():
        rc.approach(r, 316.0, 93.4)
        rc.face(r, 0.0)
        tags0 = r.s.read(0x810C90, 16)[5]
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['ui'][2:4] == '03', 900)
        r.idle(90)
        r.press('TRIANGLE', 2)
        r.until(rc.in_control, 900)
        rc.settle(r, 10)
    if r.s.read(0x810C90, 16)[5] == tags0:
        raise RuntimeError('dog tag 5 not taken: ' + rc.summary(r.rows[-1]))
    rc.walk_path(r, [(316, 70), (314, 48)], tol=1.5, limit=400)
    r.set_pad(0)


def a02_panel(r):
    """a02_04_panel with the bugs cleared before the Use: its walk, then up to five rounds of
    (stand while the monitor melees any bug within 14, then calm: approach, face, Use, the
    battery prompt's Yes). Two dry runs (2026-11-16) failed the Use with a bug biting at
    (428, 15, 94) while the monitor's melee turned the player."""
    rc.use_a02_sampler(r)
    rc.walk_path(r, [(330, 45), (380, 55), (425, 58), (425, 88)], tol=1.5, limit=300)
    r.set_pad(0)
    rc.settle(r, 5)
    for attempt in range(5):
        clear_bugs(r)
        try:
            with r.calm():
                rc.approach(r, 424.5, 94.0)
                for _ in range(6):
                    try:
                        rc.face(r, 0.0)
                        break
                    except TimeoutError:
                        if r.rows[-1]['m1F0'] not in rc.A04_GRABS:
                            raise
                        rc.a04_shake(r)
                        r.until(rc.in_control, 1200)
                        rc.approach(r, 424.5, 94.0)
                rc.use_press(r, lambda row: not rc.in_control(row))
                rc.next_prompt_yes(r)
            break
        except (TimeoutError, RuntimeError):
            if attempt == 4:
                raise
            r.set_pad(0)
            r.until(rc.in_control, 1500)
    rc.next_control_kept(r, 3000, 60)
    rc.settle(r, 10)
    if r.rows[-1]['locks'][6:8] != '08':
        raise RuntimeError('D_00810841[2] bit 3 not set: ' + rc.summary(r.rows[-1]))


def take_item(r, x: float, z: float, yaw: float, what: str, require: bool = False) -> bool:
    """Calm: approach (x, z), face `yaw`, Use (a04_use: a grab's press is retried), close the
    item page with Triangle. True when the inventory changed."""
    inv0 = r.s.read(0x810C60, 0x60)
    with r.calm():
        rc.a04_use(r, x, z, yaw, lambda row: not rc.in_control(row))
        # the take's page (ui byte 1 = 3) is closed with Triangle; then control must hold 40
        # ticks (a door Use right after the shells' take was refused five times, 2026-11-16)
        for _ in range(1200):
            row = r.step(1)
            if row['ui'][2:4] == '03':
                r.idle(90)
                r.press('TRIANGLE', 2)
            if len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:]):
                break
        rc.settle(r, 10)
    got = r.s.read(0x810C60, 0x60) != inv0
    if require and not got:
        raise RuntimeError(f'{what} not taken: ' + rc.summary(r.rows[-1]))
    return got


HEAL_KINDS = {0x1E: 0, 0x1F: 1, 0x20: 2, 0x21: 3, 0x22: 4}


def settle_clips(r, frames: int, clips=(0,)) -> None:
    """rc.settle with the idle clips allowed (AREA14 at infection 96: standing plays clip 20, never 0)."""
    r.idle(frames)
    r.until(lambda row: rc.in_control(row) and row['clip'] in clips, 600)


def use_healing(r, item: int, move: str = 'DOWN', clips=(0,), mounted: bool = False) -> tuple:
    """Use a healing item (C64 0x1E..0x22) from the status screen's HEALING page (002160B0, BM):
    the page lists kinds 0..4 whose counts D_00810C82..86 are not 0, cursor 0 first; `move` is
    pressed once per entry before the item's. Kind 3 (booster A, 0x21): health +30 and infection
    -30 (floored at 0; unchanged while the infected latch D_00810707 is 1); kind 4 (booster B):
    100 / 0. Then the confirm dialog (state 4: LEFT for yes, Cross) as sixteenth_heal_30.
    Returns (health, infection) before and after; raises if the count did not drop."""
    import struct
    def heal_counts():
        return r.s.read(0x810C80, 8)[2:7]
    counts = heal_counts()
    kinds = [k for k in range(5) if counts[k]]
    if HEAL_KINDS[item] not in kinds:
        raise RuntimeError(f'item {item:#x} not held')
    idx = kinds.index(HEAL_KINDS[item])

    def hi():
        return tuple(round(v, 1) for v in struct.unpack('<2f', r.s.read(rc.PLAYER + 0x220, 4) + r.s.read(rc.PLAYER + 0x228, 4)))
    before = hi()
    with r.calm():
        r.set_pad(0)
        if not mounted:
            settle_clips(r, 10, clips)
        rc.a15b_status_open(r)
        rc.a15b_status_pick(r, 0x00, 0x7F)            # ITEM
        rc.a15b_status_pick(r, 0x00, 0x7F)            # ITEM hover 5: HEALING
        r.step(20)
        for _ in range(idx):
            r.press(move, 2)
            r.step(20)
        r.press('CROSS', 2)
        r.until(lambda row: row['ui'][10:12] == '04', 200)
        r.step(30)
        r.press('LEFT', 2)
        r.step(20)
        r.press('CROSS', 2)
        for _ in range(900):
            r.step(1)
            if heal_counts()[HEAL_KINDS[item]] < counts[HEAL_KINDS[item]]:
                break
        r.step(150)
        for _ in range(8):
            if r.rows[-1]['ui'][2:4] == '00' and r.rows[-1]['t130'][2:4] == '00':
                break
            r.press('TRIANGLE', 2)
            r.step(30)
        if mounted:      # GUIDED-57: on the Gatling the page closes back to the seat (action 0x38)
            r.until(lambda row: row['m1F0'] == 0x38 and row['ui'][2:4] == '00' and row['spad'][2:4] == '00', 900)
        else:
            r.until(rc.in_control, 900)
            settle_clips(r, 5, clips)
    after = hi()
    now = heal_counts()
    if now[HEAL_KINDS[item]] >= counts[HEAL_KINDS[item]]:
        raise RuntimeError(f'item {item:#x} not used (counts {counts.hex()} -> {now.hex()}): {before} -> {after}')
    if any(now[k] != counts[k] for k in range(5) if k != HEAL_KINDS[item]):
        raise RuntimeError(f'another item used (counts {counts.hex()} -> {now.hex()})')
    return before, after


def use_healing38(r, item: int, move: str = 'DOWN') -> tuple:
    """use_healing from the Gatling seat (action 0x38): the status page's gate 001AE7E0 reads only global flags."""
    return use_healing(r, item, move, mounted=True)


LOWER_UNITS = 0x810C64          # C64 0x00..0x04: the lower U.R.S. units held (1 shotgun, 3 six-shot grenade launcher)
FITTED = 0x810CA6               # D_00810CA6: the fitted lower unit (00218D90 commits the list entry here)


def fit_lower_unit(r, unit: int, clips=range(4096)) -> int:
    """GUIDED-65: fit a lower U.R.S. unit from the status page (C: the hub's right hover enters the SPR4 SCREEN
    00211970, whose hover 6 (lower left) is LOWER U.R.S. 00218D90: a list of the held units C64 0..4 in index order,
    the cursor on entry 0; DOWN moves it (0020B210); Cross on an entry other than the fitted one opens the prompt on
    No, LEFT then Cross commits D_00810CA6). Returns the fitted unit; raises if it did not change.
    GUIDED-66: Pine reads are 32-bit aligned, so both bytes come from aligned words."""
    held = r.s.read(LOWER_UNITS, 8)[:5]
    units = [i for i in range(5) if held[i]]
    if unit not in units:
        raise RuntimeError(f'unit {unit} not held: {held.hex()}')
    if r.s.read(FITTED & ~3, 4)[FITTED & 3] == unit:
        return unit
    with r.calm():
        r.set_pad(0)
        settle_clips(r, 10, clips)
        rc.a15b_status_open(r)
        rc.a15b_status_pick(r, 0xFF, 0x7F)            # SPR4 SCREEN (hover 2 = right)
        r.step(30)
        for lx, ly in ((0x30, 0xE0), (0x00, 0xFF), (0x50, 0xFF), (0x00, 0xC8)):   # hover 6: LOWER U.R.S.
            r.set_pad(0, lx, ly)
            r.step(12)
            b4, b8 = r.s.u32(0x2821B4), r.s.u32(0x2821B8)
            if b4 == 1 and b8 == 2:
                break
        else:
            raise RuntimeError(f'LOWER U.R.S. not hovered: {b4} {b8}')
        r.set_pad(rc.PAD['CROSS'], lx, ly)
        r.step(2)
        r.set_pad(0)
        r.step(90)
        for _ in range(units.index(unit)):
            r.press('DOWN', 2)
            r.step(20)
        r.press('CROSS', 2)
        r.step(30)
        r.press('LEFT', 2)
        r.step(20)
        r.press('CROSS', 2)
        r.step(60)
        for _ in range(10):
            if r.rows[-1]['ui'][2:4] == '00' and r.rows[-1]['t130'][2:4] == '00':
                break
            r.press('TRIANGLE', 2)
            r.step(30)
        r.until(rc.in_control, 900)
        settle_clips(r, 5, clips)
    got = r.s.read(FITTED & ~3, 4)[FITTED & 3]
    if got != unit:
        raise RuntimeError(f'unit {unit} not fitted: D_00810CA6 = {got}')
    return got


def a08_booster(r):
    """S16's first act: booster A (C64 0x21, held since S08) at AREA08's lift arrival, where no
    creature stands: 65 / 70 -> 95 / 40 by 002160B0's kind 3 (BM)."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    use_healing(r, 0x21)


def a08_boxes(r):
    """a08_01_magazine's first half: [41] broken from the east (0x7ACEB0), then the melee from
    (325, 654) that breaks [38] / [42] and drops [40] / [43] (0x7AD490): the west room open."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(337.5, 651.5)], tol=1.0, limit=120)
    r.set_pad(0)
    r.step(4)
    rc.a13_face(r, -math.pi / 2, tol=0.15)
    rc.sixteenth_melee_until(r, 0x7ACEB0)
    r.step(6)
    rc.sixteenth_run(r, [(328, 653), (325, 654)], tol=1.0, limit=60, soft=True)
    r.set_pad(0)
    r.step(4)
    rc.a13_face(r, -math.pi / 2, tol=0.15)
    for _ in range(5):
        if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
            rc.a19d_rock(r, 200)
            rc.a13_face(r, -math.pi / 2, tol=0.15)
        r.press('CIRCLE', 2)
        for _ in range(45):
            r.step(1)
            if r.s.read(0x7AD490 + 4, 4)[0] != 4:
                break
        if r.s.read(0x7AD490 + 4, 4)[0] not in (4, 1):
            break
    r.step(30)


def shells(r) -> int:
    return struct.unpack('<H', r.s.read(0x810CA8, 4)[:2])[0]


def a08_switch(r):
    """a08_02_switch made calm (the monitor's melee at the Use point was answered with bites:
    1,700 ticks and +30 infection there in a scout); grabs are still rocked off by the walk."""
    with r.calm():
        rc.a08_beat_switch(r)


def a08_slider(r):
    """a08_03_slider, calm: the gap between the boxes (z 653..661 at x 302..316) passes the bug
    home 0x825100[9] (298.2, 658.9); a bug body stops the walk (about 5 units: the monitor's
    'near bug 5.0'), so the gap is tried along three lines; with the monitor's melee a scout
    stood there 180 ticks and took two bites."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    with r.calm():
        for path in ([(288, 661), (300, 658), (318, 655)], [(290, 659), (302, 657.5), (318, 655)],
                     [(288, 661), (303, 659.5), (318, 655)]):
            rc.sixteenth_run(r, path, tol=1.5, limit=150, soft=True)
            if r.rows[-1]['pos'][0] > 312:
                break
        rc.sixteenth_run(r, [(318, 655), (335, 650), (350, 646)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 352.3, 645.5, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)
    with r.guarded(allow={'rock'}):
        rc.sixteenth_run(r, [(375, 625), (375, 580), (345, 578), (336, 545), (335, 538)], tol=1.2, limit=240)
    r.set_pad(0)
    with r.calm():
        r.step(4)
        rc.a19d_go_rock(r, 335, 535.5, tol=0.6)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        r.until(lambda row: row['area4'][:4] == '0802', 900)
        rc.a19c_until_control(r, 1500)


def a08_back(r):
    """a08_06_back with the lift part calm and retried: the bug of the lift room (home
    0x825100[8], (414.8, 673.1)) bit twice at the outer button [27] while the monitor swung at
    it, and the walk into the car then stopped 3 units short of the inner button [28] (the car
    not yet there): the walk to (367.5, 705) is retried after 60-tick waits."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    with r.calm():
        rc.sixteenth_run(r, [(166, 88), (172, 95.5), (174, 95.5)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 173.8, 95.3, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)
    with r.guarded(allow={'rock', 'heal'}):
        rc.sixteenth_run(r, [(190, 105), (190, 118), (160, 118), (146, 120), (150, 135), (188, 140), (190, 165),
                             (197, 165)], tol=1.2, limit=300)
    r.set_pad(0)
    with r.calm():
        r.step(4)
        rc.a19d_go_rock(r, 197.5, 165, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        r.until(lambda row: row['area4'][:4] == '0802', 900)
        rc.a19c_until_control(r, 1500)
    with r.guarded(allow={'rock'}):
        rc.sixteenth_run(r, [(250, 165), (330, 165), (350, 175), (351, 300), (351, 328)], tol=1.2, limit=500)
    r.set_pad(0)
    with r.calm():
        r.step(4)
        rc.a13_face(r, 0.0, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        r.until(lambda row: row['area4'][:4] == '0800', 900)
        rc.a19c_until_control(r, 1500)
        rc.sixteenth_run(r, [(345, 578), (375, 580), (375, 640), (392, 668), (395, 673)], tol=1.2, limit=300)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 395, 674.5, tol=0.6)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, 0.0, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)
        r.step(90)
        for _ in range(8):
            rc.sixteenth_run(r, [(385, 678), (380, 692), (372, 703)], tol=1.2, limit=240, soft=True)
            r.set_pad(0)
            r.step(4)
            rc.a19d_go_rock(r, 367.5, 705, tol=0.5, limit=200)
            r.set_pad(0)
            px, _py, pz = r.rows[-1]['pos']
            if math.hypot(px - 367.5, pz - 705) <= 0.8:
                break
            r.idle(60)
        r.step(3)
        rc.a13_face(r, -math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=6)
        r.until(lambda row: row['area4'][:2] == '03', 1500)
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 10)


def a08_ceiling(r):
    """a08_04_ceiling made calm (the monitor's melee answered the sub-2 bugs at the slider [9]
    with bites: a dry run stood there 2,000 ticks, 50 -> 100 infection); the beat rocks grabs
    off itself (sixteenth_run, sixteenth_trav)."""
    with r.calm():
        rc.a08_beat_ceiling(r)


def a03c_duct(r):
    """a03c_01_duct with its two curtains (001C1030; the beat's fixed nodes 0x7A8830 at x 677 and
    0x7A8540 at x 639.6 are the route's own sub-1 load) found in the live pool: each the
    001C1030 node nearest its x on the corridor (z about 647.5)."""
    rc.use_sixteenth_sampler(r)
    curtains = live_nodes(r, 0x1C1030)
    live = {}
    for fixed, x in ((0x7A8830, 677.0), (0x7A8540, 639.6)):
        near = sorted((math.hypot(p[0] - x, p[2] - 647.5), n) for n, p in curtains)
        if not near or near[0][0] > 15:
            raise RuntimeError(f'no curtain near x {x}: {[(hex(n), p) for n, p in curtains]}')
        live[fixed] = near[0][1]
    orig = rc.sixteenth_cut
    rc.sixteenth_cut = lambda rr, owner: orig(rr, live.get(owner, owner))
    try:
        rc.a03c_beat_duct(r)
    finally:
        rc.sixteenth_cut = orig


def shotgun_near(r, behs, radius: float = 20.0, keep: int = 2, per: int = 2, dy: float = 5.0) -> int:
    """While a live actor running one of `behs` is within `radius` (|dy| < `dy`: a scout's four
    shells at a leaper on the deck 10 below all missed) and more than
    `keep` shells are left: face it, R1 (the lock), Square (a shell; one pellet's damage lands:
    42 under 20 units, a 25 hit stuns a leaper ~24 frames, C), at most `per` shells an actor.
    Returns the shells fired."""
    fired, per_actor = 0, {}
    for _ in range(12):
        sn = r.monitor.read()
        near = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, b, hp, p) for s_, b, hp, p in sn.actors
                      if b in behs and hp > 0 and abs(p[1] - sn.pos[1]) < dy)
        near = [t for t in near if t[0] < radius and per_actor.get(t[1], 0) < per]
        if not near or shells(r) <= keep:
            break
        d, slot, beh, hp0, p = near[0]
        per_actor[slot] = per_actor.get(slot, 0) + 1
        with r.calm():
            if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
            rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.25, limit=20)
            r.set_pad(rc.PAD['R1'])
            r.step(30)                          # the stance first (12 ticks fired nothing)
            r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
            r.step(2)
            r.set_pad(rc.PAD['R1'])
            r.step(30)
            r.set_pad(0)
            r.step(4)
        fired += 1
        r.monitor.log('shotgun', slot=slot, d=round(d, 1), hp0=hp0,
                      hp=next((a[2] for a in r.monitor.read().actors if a[0] == slot), None))
    return fired


def a03d_seal(r):
    """a03d_00_seal with the leapers (0013D2D0) answered by the shotgun. The beat waited at (412,
    735) for the deck leaper's leap to land (-20) to free the corner; here it is met at (440, 735)
    instead, facing -x, and shot when it comes inside 22 on the same level (a scout: two shells
    killed it, no hit taken; R1 must be held about 30 ticks before Square fires). The seal [23]
    is broken between shotgun answers (a dry run stood there with two leapers 13 and 20 units
    away: 75 -> 95). Two shells are kept."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    leapers = {0x13D2D0}
    rc.sixteenth_run(r, [(440, 735)], tol=1.2, limit=200)
    r.set_pad(0)
    with r.calm():
        rc.a13_face(r, -math.pi / 2, tol=0.1)
    killed = 0
    for _ in range(500):
        sn = r.monitor.read()
        before = {s_ for s_, b, hp, p in sn.actors if b in leapers and hp > 0}
        if shotgun_near(r, leapers, 22.0, keep=2, per=2):
            after = {s_ for s_, b, hp, p in r.monitor.read().actors if b in leapers and hp > 0}
            killed += len(before - after)
            if killed:
                break
            continue
        r.step(1)
    hp0 = r.rows[-1]['hp']
    if not killed:                       # the beat's way: let the leap land, then pass south of it
        rc.sixteenth_run(r, [(412, 735)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(6)
        for _ in range(400):
            r.step(1)
            if r.rows[-1]['hp'] < hp0:
                break
    for _ in range(80):
        if r.rows[-1]['m1F0'] in (0, 1):
            break
        if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
            rc.a19d_rock(r, 100)
            continue
        r.step(1)
    rc.sixteenth_run(r, [(405, 742.5), (390, 742), (381, 733), (376, 716), (378, 664), (372, 637), (330, 628),
                         (300, 628), (262, 636), (242, 634), (236, 634)], tol=2.0, limit=200)
    r.set_pad(0)
    leapers = {0x13D2D0}
    for _ in range(10):
        shotgun_near(r, leapers, 22.0, keep=2)
        with r.calm():
            r.step(2)
            rc.a19d_go_rock(r, 235, 633.5, tol=0.5, limit=120)
            r.set_pad(0)
            r.step(3)
            rc.a13_face(r, -math.pi / 2, tol=0.08)
            r.press('CIRCLE', 2)
            for _ in range(40):
                r.step(1)
                if int(r.rows[-1]['lk'][8:10], 16) & 1:
                    break
        if int(r.rows[-1]['lk'][8:10], 16) & 1:
            break
    else:
        raise TimeoutError('seal not broken: ' + rc.summary(r.rows[-1]))
    r.step(30)
    shotgun_near(r, leapers, 22.0, keep=2)


def a03d_door24(r):
    """a03c_03_door24 (door [24] from (235, 637) facing -x: AREA04 entry 2) with the leapers
    answered by the shotgun first and the Use retried: a dry run's leaper knocked the player off
    the Use point twice (-20 each) and the Cross was not taken."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    leapers = {0x13D2D0}
    for _ in range(8):
        shotgun_near(r, leapers, 22.0, keep=0, per=3)
        with r.calm():
            for _ in range(60):
                if r.rows[-1]['m1F0'] in (0, 1):
                    break
                if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                    rc.a19d_rock(r, 100)
                    continue
                r.step(2)
            rc.a19d_go_rock(r, 235, 637, tol=0.5, limit=150)
            r.set_pad(0)
            r.step(2)
            rc.a13_face(r, -math.pi / 2, tol=0.1)
            r.idle(3)
            r.press('CROSS', 2)
            for _ in range(40):
                r.step(1)
                if r.rows[-1]['spad'][2:4] != '00':
                    break
        if r.rows[-1]['spad'][2:4] != '00':
            break
    else:
        raise TimeoutError('door [24] not taken: ' + rc.summary(r.rows[-1]))
    with r.calm():
        r.until(lambda row: row['area4'][:2] == '04', 1500)
        rc.a19c_until_control(r, 3000)


def a04d_door73(r):
    """a04d_01_door73 with its box [40] (001551B0 at (368.1, 224.6); the beat's fixed node 0x7ACBC0
    is the route's own sub-1 load) found in the live pool."""
    rc.use_sixteenth_sampler(r)
    box = find_node(r, 0x1551B0, 368.1, 224.6, radius=8.0)
    orig = rc.sixteenth_melee_until
    rc.sixteenth_melee_until = lambda rr, owner, tries=6: orig(rr, box if owner == 0x7ACBC0 else owner, tries)
    try:
        rc.a04d_beat_door73(r)
    finally:
        rc.sixteenth_melee_until = orig


def push_run(r, points, tol: float = 1.5, limit: int = 300, side: float = 7.0) -> None:
    """sixteenth_run that steps round a body in the way (a bug stops the walk like a solid about
    5 units round): when 30 ticks bring the player less than 1 unit closer, a sidestep of `side`
    units to the left, then the right, then the point again; four sidesteps a point at most."""
    for x, z in points:
        steps, last, ticks = 0, None, 0
        while True:
            row = r.rows[-1]
            if row['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
                continue
            px, _py, pz = row['pos']
            d = math.hypot(x - px, z - pz)
            if d <= tol:
                break
            if ticks % 30 == 0:
                if last is not None and last - d < 1.0:
                    if steps >= 4:
                        raise TimeoutError(f'not reached ({x}, {z}): ' + rc.summary(row))
                    ux, uz = (x - px) / d, (z - pz) / d
                    sgn = 1 if steps % 2 == 0 else -1
                    sx, sz = px - uz * side * sgn, pz + ux * side * sgn
                    rc.sixteenth_run(r, [(sx, sz)], tol=1.5, limit=40, soft=True)
                    steps += 1
                last = d
            ticks += 1
            if ticks > limit * 2:
                raise TimeoutError(f'not reached ({x}, {z}): ' + rc.summary(row))
            r.stick_toward(x, z, 1.0)
            r.step(1)
    r.set_pad(0)


def a07_vaccine(r):
    """AREA07 sub 3, on the way back from door [11] (a07b_05's walk, here with push_run: a dry
    run's walk stopped at (162, 140) against the bugs): the MTS vaccine g[1] (0015AFA0, C64 0x20,
    at (167.9, 232.3, 158.3)) on the north face of the block at x 161..171, z 151..157 (EMCL y 244;
    area_overview AREA07 sub 3), taken from (167.9, 165.5) facing -z (a walk to z 163 stopped at
    z 164.85), then the slider [10] (197.5, 165) facing +x: sub 2 entry 1. A Use there takes the
    nearer of g[1] and recovery A g[2] (165.4, 232.4, 158.2): Uses until the vaccine is held (an
    earlier line that stood there for both took 1,700 ticks among the bugs: 75 -> 100). EMCL: a walled
    strip (z 145..160, x 130..172) parts the room; the way north is the gap x 175..200, past the
    generator pad at (176, 145.2) on its east side (x 192)."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    with r.guarded(allow={'rock', 'heal'}):
        push_run(r, [(190, 105), (190, 118), (160, 118), (146, 120), (142, 126), (146, 133), (160, 137), (190, 139), (192, 152),
                     (188, 165), (170, 166)], tol=1.5)
    r.set_pad(0)
    got = []
    for x in (167.9, 169.5, 166.0):            # one Use takes the nearer of g[1] / g[2] (a scout took g[2])
        if r.s.read(0x810C84, 4)[0]:
            break
        got.append(take_item(r, x, 165.5, math.pi, 'the vaccine'))
    with r.guarded(allow={'rock', 'heal'}):
        push_run(r, [(185, 166), (194, 165)], tol=1.2)
    r.set_pad(0)
    with r.calm():
        r.step(4)
        rc.a19d_go_rock(r, 197.5, 165, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        r.until(lambda row: row['area4'][:4] == '0702', 900)
        rc.a19c_until_control(r, 1500)
    if not r.s.read(0x810C84, 4)[0]:
        raise RuntimeError(f'the vaccine not taken ({got}): ' + rc.summary(r.rows[-1]))


def a07b_back_door11(r):
    """a07b_05_back's first half: g[0] (item 0x62) from (174, 80.2), door [11] from the west
    (173.8, 95.3) facing +x; the stair and the slider are _a07_vaccine's."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    with r.calm():
        rc.sixteenth_run(r, [(171, 82), (174, 80.5)], tol=1.0, limit=120, soft=True)
        r.set_pad(0)
        r.step(4)
        rc.a13_face(r, math.atan2(175.2 - r.rows[-1]['pos'][0], 72.4 - r.rows[-1]['pos'][2]), tol=0.1)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00' or row['ui'][2:4] == '03', tries=4, wait=30)
        rc.a15b_close_page(r, 600)
        r.until(rc.in_control, 600)
        rc.a13_settle(r, 5)
        rc.sixteenth_run(r, [(172, 95.5), (174, 95.5)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 173.8, 95.3, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)


def a07b_duct_back(r):
    """a07b_06_duct without its HEALING page at the south mouth (it waits for health to rise:
    the monitor heals instead)."""
    orig = rc.sixteenth_heal_30
    rc.sixteenth_heal_30 = lambda rr: None
    try:
        rc.a07b_beat_duct_back(r)
    finally:
        rc.sixteenth_heal_30 = orig


def a07_bed(r):
    """From sub 0 entry 5 (335, 220, 541): the corridor north (x 362..388), door [14] (= AREA08's
    [17]) from (366.2, 646) facing -x, the west room, the slider [8] (001BB860 at (302.5, 220,
    655), yaw pi/2) from (309, 655) facing -x, the bed [21] (00159620 at (269.5, 220, 654.5), yaw
    0, with 001C4AF0 [22] at the same place: walks at z 650..672 all stopped at x 280.4, so the
    pair stands in a closed space about 9 units round) from (280.6, 654.5) facing -x (a scout's
    Use there opened the prompt after the bed's action 0x41), its
    prompt's Yes with the vaccine: health 100, infection 0 (a15b_03's steps). Back out by the
    slider and door [14] to the corridor for a07b_07."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    with r.guarded(allow={'rock', 'heal'}):
        rc.sixteenth_run(r, [(336, 560), (345, 578), (375, 580), (375, 625), (370, 648)], tol=2.0, limit=300)
    r.set_pad(0)
    with r.calm():
        r.step(4)
        rc.a19d_go_rock(r, 366.2, 646.0, tol=0.5)
        r.set_pad(0)
        r.step(4)
        rc.a13_face(r, -math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)
        rc.sixteenth_run(r, [(340, 652), (320, 655), (311, 655)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 309.0, 655.0, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, -math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)
        rc.sixteenth_run(r, [(290, 655), (282, 654.5)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 280.6, 654.5, tol=0.6, limit=120)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        rc.a13_face(r, -math.pi / 2, tol=0.08)
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['ui'][2:4] == '03' and row['ui'][10:12] == '04', 1500)
        r.idle(30)
        r.press('LEFT', 2, after=20)
        r.press('CROSS', 2)
        r.until(lambda row: row['hp'] >= 99.9 and row['inf'] == 0.0, 1500)
        r.until(rc.in_control, 1500)
        rc.a13_settle(r, 10)
        rc.sixteenth_run(r, [(288, 655), (295.5, 655)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 296.0, 655.0, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)
        rc.sixteenth_run(r, [(320, 655), (340, 650), (350, 646)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 352.3, 645.5, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        rc.a19c_until_control(r, 1500)
        rc.sixteenth_run(r, [(375, 625), (375, 580), (345, 578), (336, 560)], tol=2.0, limit=300)
        r.set_pad(0)


MOUND_STAND = (283.0, 664.0)


def a08_mound(r):
    """The hive mound (001BF6B0, +0x34 = 80; it launches bugs every 300..660 frames while it tracks
    the player: C) at (265, 227.6, 669.4) stands 5 units from the switch [21]'s Use point and 35
    from the magazine's box: the bugs it sends bit 6 times there in a scout (40 -> 100 infection).
    Killed first with the shotgun: from MOUND_STAND (about 19 units: 42 a pellet under 20, 35 under
    50) facing it, R1 held and Square every 50 ticks until its +0x34 is 0 (a04b_fight's loop); a
    grab is rocked off. Shells 6 at the start."""
    rc.use_sixteenth_sampler(r)
    mound = live_nodes(r, 0x1BF6B0)
    if not mound:
        return
    node, (mx, _my, mz) = mound[0]
    with r.guarded(allow={'rock', 'melee'}):
        rc.sixteenth_run(r, [(316, 656), (300, 659), MOUND_STAND], tol=1.2, limit=300)
    r.set_pad(0)
    with r.calm():
        rc.a13_face(r, math.atan2(mx - r.rows[-1]['pos'][0], mz - r.rows[-1]['pos'][2]), tol=0.1)
        tick = 0
        for _ in range(1500):
            hp = struct.unpack('<h', r.s.read(node + 0x34, 4)[:2])[0]
            if hp <= 0 or r.s.u32(node + 0x10) != 0x1BF6B0:
                break
            if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                r.set_pad(0)
                rc.a19d_rock(r, 200)
                rc.a13_face(r, math.atan2(mx - r.rows[-1]['pos'][0], mz - r.rows[-1]['pos'][2]), tol=0.1)
                tick = 0
                continue
            if r.s.read(0x810CA8, 4)[0] == 0:
                raise RuntimeError('out of shells; the mound at ' + str(hp))
            tick += 1
            buttons = rc.PAD['R1']
            if tick >= 30 and tick % 50 < 2:
                buttons |= rc.PAD['SQUARE']
            r.set_pad(buttons)
            r.step(1)
        else:
            raise TimeoutError('the mound still alive: ' + rc.summary(r.rows[-1]))
        r.set_pad(0)
        r.step(20)


def a08_magazine(r):
    """a08_01_magazine's second half: [37] (0x7AC2F0) broken from the south facing +z and its g[3]
    (item 0x10, +30 rounds), the bugs left to the monitor."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.guarded(allow={'rock', 'melee'}):
        rc.sixteenth_run(r, [(300, 656)], tol=1.2, limit=200)
    r.set_pad(0)
    r.step(4)
    rc.a13_face(r, 0.0, tol=0.15)
    if r.s.read(0x7AC2F0 + 4, 4)[0] == 4 and r.s.u32(0x7AC2F0 + 0x10) == 0x1551B0:
        rc.sixteenth_melee_until(r, 0x7AC2F0)
        r.step(40)
    rc.a19e_take(r, 299.7, 667.5, (299.7, 661.5))


def a08_recharger(r):
    """After a08_05 (the terminal [13], Use point (161.5, 81)): the recharger [8] (00159210 model
    0x2C at (143.8, 257, 72.4), yaw 0, beside it on the same wall: area_overview AREA08 sub 3
    placements) from (143.8, 79) facing -z, round the block x 146..152, z 77..83 (EMCL, y 260)
    by z 86.5; the prompt's Yes: the 18-gauge pack's charge rises to
    its capacity 0x24 (001C40B0). Back to the terminal's Use point for a08_06."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    cap = 0x24
    with r.calm():
        rc.sixteenth_run(r, [(156, 86.5), (143.8, 86.5)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)
        rc.a13_use(r, 143.8, 79.0, math.pi, lambda row: not rc.in_control(row) or row['spad'][2:4] != '00')
        rc.next_prompt_yes(r)
        r.until(lambda row: row['charge'] >= cap, 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)
        rc.sixteenth_run(r, [(143.8, 86.5), (156, 86.5), (161.5, 84)], tol=1.2, limit=200)
        r.set_pad(0)
        r.step(4)


def a06_booster(r):
    """Inside the keypad room after a06_02: g[2], booster A (C64 0x21) at (-343.7, 60, -674.5) by
    the room's south wall. Something stops the player at z about -668 there (not in the EMCL);
    scouted hidden from a06_02's fork_refs end (2026-11-16): Use from (-340, -667.5) facing the
    item (south-west) takes it."""
    rc.use_a06_sampler(r)
    rc.a04_go(r, [(-332, -662), (-340, -666)])
    take_item(r, -340.0, -667.5, math.atan2(-3.7, -7.0), 'booster A g[2]')
    rc.a06_settle(r, 5)
def a06_crate_south_door2(r):
    """a06_01_crate_door2 with the south corridor (a06_south: the vaccine g[8], dog tag 4) walked
    between the corridor and door [2], so that a06b's jump follows the room at once."""
    rc.use_a06_sampler(r)
    rc.next_long_frames(r)
    how = rc.a04_go(r, rc.A06_PAD_TO_CRATE, limit=300)
    if how != 'ok':
        raise RuntimeError('the crate not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a06_face(r, -math.pi / 2)
        for _ in range(4):
            if not rc.a00_crate_alive(r, rc.A06_OWNERS['crate_r31']):
                break
            r.press('SQUARE', 2, after=40)
    if rc.a00_crate_alive(r, rc.A06_OWNERS['crate_r31']):
        raise RuntimeError('the crate [31] not broken: ' + rc.summary(r.rows[-1]))
    r.idle(60)
    how = rc.a04_go(r, rc.A06_CORRIDOR_WEST, limit=300)
    if how != 'ok':
        raise RuntimeError('the corridor not crossed (' + how + '): ' + rc.summary(r.rows[-1]))
    a06_south(r)
    rc.use_a06_sampler(r)
    rc.a06_settle(r, 10)
    rc.a06_use(r, -355.0, -654.5, math.pi / 2, rc.a04_program)
    r.until(lambda row: row['area4'][:6] == '060001', 1500)
    rc.a06_control(r, 3000, 40)
    rc.a06_settle(r, 10)


def a06_south(r):
    """From door [2]'s outside (entry 2): g[8], an MTS vaccine at (-366.3, 60.4, -652) in the
    west corridor (Use facing -x), then dog tag 4 (g[4], (-304.1, 60.2, -684.5)) at the east end
    of the corridor south of the room (EMCL: floor 60 over x -356..-300, z -700..-682; west
    corridor x -368..-356): Use facing +z; back to (-362, -654) for a06b_00."""
    rc.use_a06_sampler(r)
    rc.a04_go(r, [(-362, -652)])
    take_item(r, -362.8, -652.0, -math.pi / 2, 'MTS vaccine g[8]')
    rc.a04_go(r, [(-362, -670), (-362, -692), (-330, -692), (-305, -690)])
    take_item(r, -304.1, -688.0, 0.0, 'dog tag 4 g[4]')
    rc.a04_go(r, [(-330, -692), (-362, -692), (-362, -670), (-362, -654)])
    rc.a06_settle(r, 5)


JUMP_TZ = float(__import__('os').environ.get('GUIDED_JUMP_TZ', '-586.5'))   # the route beat aimed at -584


def a06b_jump(r):
    """a06b_00_trigger_jump with the bugs cleared at the run-up and the jump calm: a dry run
    (2026-11-16) was bitten at the run-up (-297, 60, -595) and the jump fell into the pit."""
    rc.use_a06_sampler(r)
    rc.next_long_frames(r)
    rc.a04_go(r, rc.A06B_TO_JUMP, limit=300)
    # a bite during the run-up turns the jump into a walk onto the beam's quad (two dry runs fell
    # at (-236.7, 19.2, -580.8) after a bite at (-297, 60, -595)); but standing to clear the bugs
    # there fails too: the generator pad [54] (-330.7, -601.5) keeps spawning them (a dry run
    # stood 6,000 ticks and ended at 22 / 100). So: no detour before the jump (the south corridor
    # is taken before door [2], a06_crate_south_door2), a short melee only when a bug is in reach
    for _ in range(2):
        if nearest_bug(r) > 10.0:
            break
        clear_bugs(r, 10.0, 20, 120)
    with r.calm():
        rc.approach(r, -297.2, -594.9, tol=0.3)
        rc.a06_face(r, math.atan2(57.0, 13.0), tol=0.05)
    with r.calm():
        rc.a06b_running_jump(r, -281.0, -240.0, JUMP_TZ)
        rc.a06_settle(r, 10)
    row = r.rows[-1]
    if row['s768'][:2] != '00' or row['pos'][0] < -240 or row['pos'][1] < 50:
        raise RuntimeError('the jump did not land past the beam\'s quad: ' + rc.summary(row))
    how = rc.a04_go(r, rc.A06B_TO_EAST_FLOOR, tol=1.0, limit=400)
    if how != 'ok':
        raise RuntimeError('the east floor not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a06_settle(r, 10)
    if r.rows[-1]['s768'][:2] != '00':
        raise RuntimeError('the beam collapsed: ' + rc.summary(r.rows[-1]))


def a04b_door45(r):
    """a04b_00_door45 with the Use retried from the north: a dry run (2026-11-16) stood at (440.3,
    114.5) south of the Use point and five presses were not taken; a scout from the same chain
    state walked the same path and the Use took at once."""
    rc.use_a04b_sampler(r)
    rc.next_long_frames(r)
    how = rc.a04_go(r, rc.A04B_BALCONY_TO_CONVEYOR + rc.A04B_CONVEYOR_DOWN + rc.A04B_HALL_TO_DOOR45, limit=600)
    if how != 'ok':
        raise RuntimeError('door [45] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    for attempt in range(4):
        try:
            with r.calm():
                # a04_use with 'out of control' (as the scout whose Use took), not a06_use's
                # door-program predicate (five presses not taken from (440.3, 114.5), twice)
                rc.a04_use(r, 440.0, 116.0, math.pi, lambda row: not rc.in_control(row) or rc.a04_program(row),
                           tries=3)
            break
        except TimeoutError:
            if attempt == 3:
                raise
            rc.a04_go(r, [(440, 128)], limit=200)
    r.until(lambda row: row['area4'][:6] == '040009', 1500)
    rc.a06_control(r, 3000, 40)
    rc.a06_settle(r, 10)


def a04b_reader(r):
    """a04b_03_reader with the balcony's bugs met first: a bite knocked the player north of the
    reader [50]'s Use point and the press took the document g[1] (0x4A, 15 units north) instead;
    going for the document (blocked at (550.3, 300.1)) under bites cost 90 -> 48 / 100 (scouts
    2026-11-16). So: a short melee when a bug is in reach (never a long stand), then the Use
    from the south side, retried from (548, 280)."""
    rc.use_a04b_sampler(r)
    rc.next_long_frames(r)
    how = rc.a04_go(r, rc.A04B_HALL_TO_BALCONY[:-1] + [(548, 280)], limit=600)
    if how != 'ok':
        raise RuntimeError('the balcony not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    for attempt in range(4):
        if nearest_bug(r) < 9.0:
            clear_bugs(r, 9.0, 15, 180)
        with r.calm():
            rc.a04_use(r, 553.0, 284.0, math.pi / 2, lambda row: not rc.in_control(row), tries=3)
        rc.a04b_control(r, 12000, 60)
        rc.a06_settle(r, 10)
        if int(r.rows[-1]['l845'], 16) & 0x80:
            return
        rc.a04_go(r, [(548, 280)], limit=200)
    raise RuntimeError('D_00810845 bit 7 not set: ' + rc.summary(r.rows[-1]))

def boss_module():
    """The port's tools/capture_boss_fight.py (our own fork recording of the first boss fight,
    2026-10-30: beat_shotgun, beat_fight_shotgun, beat_drop), imported for its beat functions."""
    port_tools = Path(__file__).resolve().parents[3] / 'extermination-recomp/tools'
    if str(port_tools) not in sys.path:
        sys.path.insert(0, str(port_tools))
    import capture_boss_fight as cbf
    return cbf


def a04b_shotgun(r):
    """The SHOTGUN UNIT (s0 g[4], (416.1, 15, 102.2)) from a04b_01's end: the take, the V.U.R.S.
    page, fitted (capture_boss_fight.beat_shotgun; D_00810CA6 = 1)."""
    with r.calm():
        boss_module().beat_shotgun(r)


def a04b_room_items(r):
    """Door [45]'s room (overview deferred group 0x826930): the zoom scope g[2] at (434.1, 15, 79.8)
    in the pocket x 431..454, z 77..83 (blocked from the south at x 433; scouted hidden from the
    chain's state after the shotgun, 2026-11-16: taken from (442, 78.6) facing -x), the shells g[7]
    at (467.5, 22.5, 54.6) on the box x 466..472 (taken from (461.6, 56) facing +x: 6 -> 12)."""
    rc.use_a04b_sampler(r)
    rc.a04_go(r, [(412, 74), (445, 74), (446, 79.8)])
    take_item(r, 442.0, 78.6, -math.pi / 2, 'zoom scope g[2]')
    rc.a04_go(r, [(445, 74), (455, 72), (462.5, 60), (462.5, 56)])
    take_item(r, 461.6, 56.0, math.pi / 2, 'shells g[7]')
    rc.a04_go(r, [(455, 70)])
    r.set_pad(0)
    # door [45]'s Use from inside was refused (twice, from (440.2, 101.5)) right after these
    # takes, and taken after 600 idle ticks (scout ui_watch, 2026-11-16; the room has no creature)
    r.idle(600)
def a04b_fight(r):
    """The storage creature (0012E3A0, 200 HP) from a04b_03's end: R1 held and Square (the
    shotgun) every 50 ticks until it dies, [3]'s second stage, control (the loop of the port's
    capture_boss_fight.beat_fight_shotgun; FULL_RUN_PLAN 3.3). The creature and the bugs are
    found in the live pool (the route's node addresses differ in this chain: a scout read [3]'s
    +0x240 as 0 and died waiting, 2026-11-16); a recovery item is used under 40."""
    import struct
    from threats import POOL, STRIDE
    cbf = boss_module()
    sn = r.monitor.last
    if sn is not None and sn.hp < 80 and (sn.heal_a or sn.heal_b):
        r.monitor.heal(r, sn)                 # rule 3.1.6: a boss at full health
    node = None
    with r.guarded(allow={'rock', 'melee'}):
        for _ in range(1800):
            sn = r.monitor.last
            big = [(math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), slot) for slot, b, hp, p in sn.actors
                   if b == 0x12E3A0 and hp > 0] if sn else []
            if big:
                node = POOL + min(big)[1] * STRIDE
                break
            r.set_pad(0)
            r.step(1)
    if node is None:
        raise RuntimeError('the creature did not appear: ' + rc.summary(r.rows[-1]))
    cbf.CREATURE = node
    bugs = [a for a in range(POOL, POOL + STRIDE * 256, STRIDE)
            if a >= 0x7BA000 and r.s.u32(a + 0x10) == 0x12A5D0 and r.s.read(a, 4)[0]][:4]
    while len(bugs) < 4:
        bugs.append(bugs[-1] if bugs else node)
    cbf.BUGS = dict(zip(('bug_a', 'bug_b', 'bug_c', 'bug_d'), bugs))
    cbf.set_nodes()
    cbf.use_sampler(r)
    with r.calm():
        cx, _cy, cz = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        rc.a06_face(r, math.atan2(cx - r.rows[-1]['pos'][0], cz - r.rows[-1]['pos'][2]))
        tick = 0
        for _ in range(12000):
            c, st = cbf.creature(r.s), cbf.story(r.s)
            if c['hp'] == 0 and c['state'] == 2:
                break
            if st['hp'] <= 0:
                raise RuntimeError(f'the player died: {c} {st}')
            if r.rows[-1]['m1F0'] in rc.A04_GRABS:
                rc.a04_shake(r)
                continue
            m = r.monitor.last
            if m is not None and m.hp < 40 and (m.heal_a or m.heal_b) and r.monitor.cool.get(-1, 0) <= r.monitor.tick:
                r.monitor.heal(r, m)
                continue
            tick += 1
            buttons = rc.PAD['R1']
            if tick >= 30 and tick % 50 < 2:
                buttons |= rc.PAD['SQUARE']
            r.set_pad(buttons)
            r.step(1)
        else:
            raise TimeoutError('the creature still alive: ' + str(cbf.creature(r.s)))
        r.set_pad(0)
        for _ in range(1500):
            r.step(1)
            if cbf.story(r.s)['counter'] == 0xFF and rc.in_control(r.rows[-1]):
                break
        else:
            raise TimeoutError('no control after the creature: ' + rc.summary(r.rows[-1]))

def a04b_drop(r):
    """The creature's drop (dog tag 1 at (544.9, 55, 255.7); capture_boss_fight.beat_drop), then
    the lift [51]'s inner button [54] (beat_lift's walk and Use) retried until the area changes:
    a dry run's Use right after the tag's take did not start the ride in 3000 ticks (as door
    [45] refused Uses right after the room's takes)."""
    cbf = boss_module()
    with r.calm():
        cbf.beat_drop(r)
    cbf.use_sampler(r)
    how = rc.a04_go(r, [(552, 272), (561, 262), (566, 250), (566, 244)], limit=300)
    if how != 'ok':
        raise RuntimeError('button [54] not reached: ' + how)
    for attempt in range(8):
        with r.calm():
            rc.approach(r, 566.0, 243.0)
            rc.a06_face(r, -math.pi / 2)
            r.press('CROSS', 2)
            for _ in range(240):
                r.step(1)
                if r.rows[-1]['area4'][:2] == '0d' or rc.a04_program(r.rows[-1]) or r.rows[-1]['fade'][:8] != '00000000' or abs(r.rows[-1]['pos'][1] - 54.9) > 1.5:
                    break
        if r.rows[-1]['area4'][:2] == '0d' or rc.a04_program(r.rows[-1]) or r.rows[-1]['fade'][:8] != '00000000' or abs(r.rows[-1]['pos'][1] - 54.9) > 1.5:
            break
        r.idle(60)
    r.until(lambda row: row['area4'][:2] == '0d', 3000)
    rc.a04b_control(r, 3000, 60)
    rc.a06_settle(r, 10)
def plateau_to_crevice(r):
    """From the plateau ladder's foot (477.5, 270, 403; br_13's end) south over the 270
    plateau to where 12_crevice_jump starts (its walk begins at (485, 275)): the points of
    11_crevice_prompt's own plateau walk (the prompt itself plays once, before br_11)."""
    rc.walk_path(r, [(476, 396), (478, 388)], tol=1.2)
    r.set_pad(0)
    rc.settle(r, 5)
    # the pipe (top 280) crosses the plateau diagonally (z 360..385 at x 470..490; the
    # EMCL height map): onto it facing south, then off its south side back to 270
    for _ in range(40):
        r.stick_toward(478, 340, 0.6)
        r.step(1)
    r.set_pad(0)
    if r.rows[-1]['pos'][1] < 276:
        rc.settle(r, 5)
        rc.climb(r, math.pi)
    rc.walk_path(r, [(478, 352), (474, 320), (470, 292)], tol=1.5)
    r.set_pad(0)
    rc.settle(r, 5)
    # the second pipe (280, z 275..290): its end climbed facing -z at (470, 292), then along
    # it as 11_crevice_prompt does ((475, 284), (490, 286))
    if r.rows[-1]['pos'][1] < 276:
        rc.approach(r, 472.0, 291.5, tol=0.6)
        rc.face(r, math.pi)
        rc.use_press(r, lambda row: row['m1F0'] == 8, tries=4, wait=30)
        r.until(rc.in_control, 300)
        rc.settle(r, 10)
    rc.walk_path(r, [(475, 284), (490, 286)], tol=1.5)
    r.set_pad(0)
    rc.settle(r, 10)


# The main line (FIRST_LEVEL_ROUTE.md beats 01..08, 10..15), with the BRANCH pass's
# pickups on the way (CAPTURES_C10.md: the ledge ammunition, the map, the plateau
# ladder to the tower's healing item and back). The cage key (br_09) is left out:
# it ends on the cage floor and 10_cage_roof_roger cannot start from there (dry
# run 2026-11-04); it needs a way back up first. Visible try 1 (2026-11-04) took the
# ledge ammunition, the map and the tower's item, then 12_crevice_jump could not
# start from the plateau ladder's foot (the player still in the ledge action 8): the
# variant now walks 11_crevice_prompt again after br_13 (not yet rehearsed). g02
# was kept with the main line (variant 1).
S02_MAIN = ('01_battery', '02_elevator_refusal', '03_panel_power', '04_elevator_ride', '05_boxes',
            '06_hill_slide', '07_truck_preview', '08_truck_crossing', '10_cage_roof_roger',
            '11_crevice_prompt', '12_crevice_jump', '13_east_tower', '14_roger_encounter', '15_level_exit')
S02_PICKUPS = ('01_battery', '02_elevator_refusal', '03_panel_power', '04_elevator_ride', '05_boxes',
               'br_00_ledge_ammo', '06_hill_slide', 'br_01_map_item', '07_truck_preview', '08_truck_crossing',
               '10_cage_roof_roger', '11_crevice_prompt', 'br_11_plateau_ladder_up',
               'br_12_tower_ammo', 'br_13_plateau_ladder_down', '_settle', '_plateau_to_crevice', '12_crevice_jump',
               '13_east_tower',
               '14_roger_encounter', '15_level_exit')


def s02_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '01' and rc.in_control(row)
    return ok, 'AREA01 arrival' if ok else f'not at the AREA01 arrival: {rc.summary(row)}'


# S03, AREA01 sub 0 (SECOND_LEVEL_ROUTE.md a01_00..07 with the side beats a01_s0 (the NPC's
# first talk), a01_s2 (the control room's two pickups), a01_s5 (the duct's item) and a01_s1
# (the DATA BASE pickup in the tunnel)); the threat monitor rocks grabs, melees bugs and
# heals under 50.
S03 = ('a01_s0_npc_first_talk', 'a01_s2_control_room_items', 'a01_s5_duct', '_a01_out', 'a01_00_train_room',
       'a01_01_tunnel', 'a01_s1_sentry_doc', 'a01_02_shaft_landing', 'a01_03_shaft_locked', 'a01_04_return_north',
       'a01_05_npc_bridge_talk', 'a01_06_return_south', 'a01_07_level_exit')
S03_MAIN = ('a01_00_train_room', 'a01_01_tunnel', 'a01_02_shaft_landing', 'a01_03_shaft_locked',
            'a01_04_return_north', 'a01_05_npc_bridge_talk', 'a01_06_return_south', 'a01_07_level_exit')


def s03_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '00' and rc.in_control(row)
    return ok, 'AREA00 arrival' if ok else f'not at the AREA00 arrival: {rc.summary(row)}'


# S04, AREA00 subs 0 / 1 (THIRD_LEVEL_ROUTE.md a00_00..10) back to AREA01.
S04 = ('a00_00_descend', 'a00_01_door51_locked', 'a00_02_south_route', 'a00_03_padlock', '_a00_cage_door', 'a00_04_cage_terminal',
       'a00_05_ferry_deck', 'a00_06_cab_roof', 'a00_07_duct_to_ne_room', 'a00_08_switch', 'a00_09_ne_room_out',
       'a00_10_progression_exit')


def s04_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '01' and rc.in_control(row)
    return ok, 'AREA01 arrival from AREA00' if ok else f'not back in AREA01: {rc.summary(row)}'


# S05, AREA01 -> AREA02 (FOURTH_LEVEL_ROUTE.md a01r_00..03 with the side pickup a01r_s0, then the
# supply-room bed a02_s0, a02_00..03, dog tag 5, the panel, a02_05 to AREA04 entry 0). The
# bridge's bugs are the event's group 0x829220 (three placed at the bridge's south foot); the
# monitor's melee kept them to one bite and the bed cures it. Kept by GUIDED-3 as g05 (100 / 40;
# FULL_RUN_PLAN section 12). Floor 70 / 60.
S05 = ('a01r_00_to_train_room', 'a01r_01_event', 'a01r_s0_pickup', 'a01r_02_bridge', 'a01r_03_door16',
       'a02_s0_mts_bed', 'a02_00_duct', 'a02_01_switch', 'a02_02_ladder_escape', 'a02_03_over_wreck', '_a02_tag5',
       '_a02_panel', 'a02_05_progression_exit')
S05_MAIN = tuple(n for n in S05 if n != 'a01r_s0_pickup')


def s05_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '04' and rc.in_control(row)
    return ok, 'AREA04 arrival' if ok else f'not at the AREA04 arrival: {rc.summary(row)}'


# S06, AREA04 sub 0, storage's first visit (FIFTH_LEVEL_ROUTE.md a04_00..05 with the store
# room's shelf pickup a04_s2), to AREA22.
# The crate cluster east of the arrival (crates [6], [9], [11], [12], [15], [16], [20], [25] round three
# generator pads [83], [84], [87]) holds recovery A g[5]; recovery A g[3] is in crate [17] and the
# AREA22 shells g[3] / vaccine g[1] in crates [4] / [5] (overview placements 0x1551B0 at the items'
# positions): left out. A scout (2026-11-16, from g05's end) walked toward g[5]: a bug on the back
# (0x3B) at (460, 329), then bites (0x3E) during every melee swing (0x36) as the pads kept spawning
# bugs, infection 40 -> 90 in 800 ticks; the S06 dry run with the detour ended at 44 / 100.
S06 = ('a04_00_door45_event', 'a04_01_door40', 'a04_s2_pickup', 'a04_02_console', 'a04_03_back_to_hall',
       'a04_04_conveyor', 'a04_05_progression_exit')
S06_MAIN = tuple(n for n in S06 if n != 'a04_s2_pickup')
# S07, AREA22 -> AREA01's upper floor -> AREA06 (SIXTH_LEVEL_ROUTE.md a22_00..02, SEVENTH a01u_00..02).
S07 = ('a22_00_door7', 'a22_01_corridor', 'a22_02_progression_exit', 'a01u_00_gap_jump', 'a01u_01_catwalk_event',
       'a01u_02_progression_exit')


# S08, AREA06 (SEVENTH_LEVEL_ROUTE.md a06_00..03, EIGHTH a06b_00..01): the beam, the crate and door
# [2], the keypad (D_00810845 bit 5), out, then not the beam's collapse: the running jump over its
# quad back east and door [1] to AREA01 entry 7. Pickups added (overview deferred group 0x826000):
# booster A g[2], the vaccine g[8], dog tag 4 g[4] (recovery A g[10] is in crate [32]: left out).
S08 = ('a06_00_beam', '_a06_crate_south_door2', 'a06_02_keypad', '_a06_booster', 'a06_03_room_out', '_a06b_jump',
       'a06b_01_door1')
S08_MAIN = ('a06_00_beam', 'a06_01_crate_door2', 'a06_02_keypad', 'a06_03_room_out', '_a06b_jump', 'a06b_01_door1')


# S09, AREA01 -> AREA22 -> AREA04 sub 0 (storage, second visit) -> AREA13 (EIGHTH_LEVEL_ROUTE.md
# a01v_00..02, a22b_00..01, a04b_00..03) with the boss fight recorded on the fork
# (capture_boss_fight.py's shotgun group g0..g5): the shotgun, the zoom scope and shells behind
# door [45], the NPC's card, the reader, the creature killed (dog tag 1 drops), the lift.
# Floor 30 / 100 (section 3.6 says 60 / 40): the chain enters at 90 / 60, the reader's generator
# pad and the creature's spit (+10 each) take infection to 100 in every scout (the fork recording
# entered at 100 / about 20 and ended at 100 / 50); booster B (AREA13 g[3], health 100 and
# infection 0) lies free 92 units from the AREA13 arrival, the first thing S10 takes.
S09 = ('a01v_00_catwalk_east', 'a01v_01_gap_jump', 'a01v_02_door18', 'a22b_00_to_door7', 'a22b_01_door6',
       '_a04b_door45', 'a04b_01_npc', '_a04b_shotgun', '_a04b_room_items', 'a04b_02_door45_out',
       '_a04b_reader', '_a04b_fight', '_a04b_drop')


# -- S10: AREA13 (NINTH a13_00..03, ELEVENTH a13c_00..05, TWELFTH a13d_00..07) -----------------

def find_node(r, beh: int, x: float, z: float, radius: float = 6.0) -> int:
    """The live pool node running `beh` nearest (x, z) (within `radius`)."""
    import struct
    from threats import POOL, STRIDE
    best = None
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        if r.s.u32(node + 0x10) != beh:
            continue
        px, _py, pz = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        d = math.hypot(px - x, pz - z)
        if d <= radius and (best is None or d < best[0]):
            best = (d, node)
    if best is None:
        raise RuntimeError(f'no node running {beh:#x} near ({x}, {z})')
    return best[1]


def g13_owners(r):
    """The chain loads AREA13 once (from the AREA04 lift, as NINTH's a13_00 did); ELEVENTH /
    TWELFTH (a13c, a13d) were recorded on its second load, where later nodes sit lower. The two
    owners those beats read ([44], the hatch [63]; both hatches run 0x826850) are found in the
    live pool by behaviour and position (route_capture's owner comments)."""
    for key, beh, x, z in (('r44_823E90', 0x823E90, 798.4, 1149.5), ('hatch_r63', 0x826850, 1081.0, 845.0)):
        try:
            rc.A13C_OWNERS[key] = rc.A13D_OWNERS[key] = find_node(r, beh, x, z)
        except RuntimeError:
            if key == 'hatch_r63':
                raise                     # [44] changes after the blast; it is read only before
    for owners, spans in ((rc.A13C_OWNERS, 'A13C_SPANS'), (rc.A13D_OWNERS, 'A13D_SPANS')):
        out = [sp for sp in rc.A13_SPANS if ':' not in sp[0]]
        for name, base in owners.items():
            out += [(name + ':h', base, 0x10), (name + ':p', base + 0xB0, 0x10), (name + ':s', base + 0x1F0, 0x10),
                    (name + ':t', base + 0x2DC, 0x14), (name + ':c', base + 0x10, 0x4), (name + ':r', base + 0xC0, 0x10)]
        setattr(rc, spans, out)


def a13_take(r, x: float, z: float, yaw: float, what: str, require: bool = True) -> bool:
    """An AREA13 pickup (outdoors the idle player plays the cold clips, so a13 settling):
    a13c_take's press until the program takes the player, the page closed (a13_control)."""
    inv0 = r.s.read(0x810C60, 0x60)
    with r.calm():
        rc.a13c_take(r, x, z, yaw)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)
    got = r.s.read(0x810C60, 0x60) != inv0
    if require and not got:
        raise RuntimeError(f'{what} not taken: ' + rc.summary(r.rows[-1]))
    return got


def a13_recharger(r):
    """The recharger [60] from inside the east room (a13_03's end; a13c_00 entered it from
    outside after the detour): Use facing +x from (769, 1238), the prompt's Yes, charge 0 -> 12."""
    g13_owners(r)
    rc.use_a13c_sampler(r)
    rc.next_long_frames(r)
    with r.calm():
        rc.a13c_walk(r, [(772, 1250), (769, 1240)], 'the recharger')
        rc.a13_use(r, 769.0, 1238.0, math.pi / 2, lambda row: not rc.in_control(row) or row['spad'][2:4] != '00')
        rc.next_prompt_yes(r)
        r.until(lambda row: row['charge'] >= 12, 1200)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)


def a13_to_machine_tag12(r):
    """a13c_01_to_machine with dog tag 12 (g[10], (772.5, 215.3, 1232.6)) on the roof between the
    ladder and the walkway (A13C_ROOF_TO_MACHINE passes (772, 1218), 14.6 from it)."""
    rc.use_a13c_sampler(r)
    rc.next_long_frames(r)
    rc.a04_go(r, [(766, 1255), (762, 1262)], limit=200)
    rc.a13_use(r, 772.5, 1263.0, math.pi / 2, rc.a04_program)
    r.until(lambda row: row['area4'][:6] == '0d0009', 1500)
    rc.a13_control(r, 3000, 40)
    rc.a13_settle(r, 10)
    rc.a13c_roof_ladder(r, [(795, 1222), (770, 1190), (740, 1180), (728, 1195), (723.7, 1199)])
    rc.a13c_walk(r, [(745, 1222), (764, 1217), (772, 1218), (772.5, 1226)], 'to dog tag 12')
    a13_take(r, 772.5, 1228.5, 0.0, 'dog tag 12')
    # back west first: from the tag straight to (778, 1212) the walk circled that point (scout)
    rc.walk_path(r, [(770, 1222), (764, 1217)], tol=1.5, limit=200)
    rc.a13c_walk(r, rc.A13C_ROOF_TO_MACHINE[2:], 'the walkway')
    rc.a04_go(r, [(802.4, 1157)], limit=100, tol=0.8)
    rc.a13_settle(r, 5)
    rc.a13_face(r, math.pi)


def a13_cure_napalm(r):
    """a13c_04_cure with the napalm g[9] ((646.7, 185.1, 1306.6), free) on the stair's landing,
    which the stair walk passes at (648, 1306.5): taken facing -x, then the booster B g[3] at the
    stair's foot (its HEALING page: Yes, health 100, infection 0)."""
    rc.use_a13c_sampler(r)
    rc.next_long_frames(r)
    rc.a13c_roof_ladder(r, [(725, 1150), (745, 1165), (740, 1180), (728, 1195), (723.7, 1199)])
    rc.a13c_walk(r, rc.A13C_ROOF_TO_STAIR, "the roof's north-west")
    rc.a13c_walk(r, rc.A13C_STAIR_DOWN[:7], 'the stair to the landing')
    a13_take(r, 650.0, 1306.6, -math.pi / 2, 'napalm g[9]', require=False)
    rc.a13c_walk(r, [(648, 1306.5)] + rc.A13C_STAIR_DOWN[7:], 'the stair')
    with r.calm():
        rc.a13c_take(r, 692.0, 1334.8, math.pi / 2)
        r.until(lambda row: row['ui'][2:4] == '03' and row['ui'][8:12] == '0701', 900)
        r.idle(60)
        r.press('CROSS', 2)
        r.until(lambda row: row['ui'][10:12] == '04', 120)
        r.idle(10)
        r.press('LEFT', 2, after=20)
        if r.rows[-1]['ui'][12:14] != '00':
            raise RuntimeError('prompt cursor not on Yes: ' + rc.summary(r.rows[-1]))
        r.press('CROSS', 2)
        r.until(lambda row: row['hp'] >= 99.0, 600)
        for _ in range(6):
            r.press('TRIANGLE', 2)
            r.step(90)
            if rc.in_control(r.rows[-1]) and r.rows[-1]['spad'][2:4] == '00':
                break
        rc.a13c_control(r, 1500)
    if r.rows[-1]['inf'] > 0.5:
        raise RuntimeError('infection not cured: ' + rc.summary(r.rows[-1]))


def a13_flamethrower(r):
    """From a13c_06's end (the region south of the pipe fence, (640, 900)): west to the napalm g[1]
    ((564.6, 156.6, 904.9), taken facing -x from (568.5, 904.9)), north up the slope to the
    flamethrower unit g[2] ((570, 173.7, 1075.9), taken from (571, 1071)), back to (640, 900).
    Scouted hidden 2026-11-16 from the chain's own state: 1,160 ticks, no creature near. The two
    beasts [7]'s area spawns (00141D20) roam x 590..640, z 770..830: a walk south toward the
    missile launcher A g[0] (650, 169.4, 704.6) was grabbed twice (100 -> 45) and is left out."""
    with r.guarded(allow={'rock', 'melee'}):
        rc.walk_path(r, [(600, 905), (572, 905)], tol=1.2, limit=400)
    r.set_pad(0)
    a13_take(r, 568.5, 904.9, -math.pi / 2, 'napalm g[1]', require=False)
    with r.guarded(allow={'rock', 'melee'}):
        rc.walk_path(r, [(585, 960), (585, 1030), (572, 1068)], tol=1.2, limit=400)
    r.set_pad(0)
    a13_take(r, 571.0, 1071.0, -0.46, 'the flamethrower unit g[2]')
    with r.guarded(allow={'rock', 'melee'}):
        rc.walk_path(r, [(590, 1000), (610, 930), (640, 900)], tol=1.2, limit=400)
    r.set_pad(0)


def a19_tag11(r):
    """Dog tag 11 (AREA19 sub 0 g[10], (1071.1, 190.2, 990.8)) on the y-190 platform under the
    walkway, from a19b_01's end (the platform's south-east): round the ladder's post (x 1068..1074,
    z 974..977; EMCL height map), taken facing -x, back to where a19b_02 starts."""
    rc.use_a19b_sampler(r)
    # walk_path at full stick circled the point (a scout); a13d_go eases the stick. Two bugs
    # come here: the monitor melees them before the calm Use (a bug on the back during the
    # take's retries ended in a running jump off the platform's west edge, a scout).
    with r.guarded(allow={'rock', 'melee'}):
        rc.a13d_walk(r, [(1083, 968), (1083, 986)], 'round the ladder post')
        rc.a13d_go(r, 1076.5, 990.8, tol=0.8, limit=150)
    r.set_pad(0)
    clear_bugs(r, 14.0, 40, 600)
    a13_take(r, 1075.5, 990.8, -math.pi / 2, 'dog tag 11')
    # right after the take a walk south stopped at (1083, 982.5) (a scout; ui 06 03 still up):
    # retried point by point
    with r.guarded(allow={'rock', 'melee'}):
        for x, z in [(1083, 986), (1083, 976), (1082, 968)]:
            for _ in range(4):
                if rc.a13d_go(r, x, z, tol=1.2, limit=200) == 'ok':
                    break
                r.idle(30)
    r.set_pad(0)
    if r.rows[-1]['pos'][2] > 972:
        raise RuntimeError('not back at the ladder: ' + rc.summary(r.rows[-1]))


def a19c_ladder959_g14(r):
    """a19c_06_ladder959 with the recovery A g[14] ((956.8, 210.4, 826.1), free) on the y-210 floor
    (EMCL: x 930..968, z 821..877), 40 units off the walk to the ladder: taken facing -z from
    (956.8, 830), then the ladder at z 859.5 to sub 1 entry 7."""
    rc.use_a19b_sampler(r)
    rc.next_long_frames(r)
    rc.a13d_walk(r, [(1005, 833), (985, 838), (980, 850), (978, 868), (975, 887), (960, 887.5), (940, 887.5),
                     (925, 887.5), (915, 885), (915, 870), (940, 860), (956.8, 834)], 'to the recovery A g[14]')
    rc.a13d_go(r, 956.8, 830.5, tol=0.8, limit=150)
    a13_take(r, 956.8, 830.5, math.pi, 'recovery A g[14]', require=False)
    rc.a13d_walk(r, [(945, 860), (925.1, 867)], 'to the ladder at z 859.5')
    rc.a13d_go(r, 925.1, 865.0, tol=0.8, limit=100)
    rc.a13_settle(r, 5)
    rc.a13_face(r, math.pi)
    rc.a19_press_until(r, lambda row: row['m1F0'] in (0x15, 0x16, 0x17))
    r.set_pad(0, 0x7F, 0x00)
    r.until(lambda row: row['area4'] == '13010713', 3000, 0, 0x7F, 0x00)
    r.set_pad(0)
    rc.a19c_until_control(r, 3000)


def live_nodes(r, beh: int) -> list:
    """Every live pool node running `beh`, with its position."""
    import struct
    from threats import POOL, STRIDE
    out = []
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        if r.s.u32(node + 0x10) == beh:
            out.append((node, struct.unpack('<3f', r.s.read(node + 0xB0, 12))))
    return out


# A19D_OWNERS' static owners: behaviour and position in the route's sub-1 load (a19c_07's end
# snapshot); [34] (0x8279E0) stands at the origin, found by behaviour alone.
A19D_STATIC = (('r35_827430', 0x827430, 831.4, 877.8), ('r36_826C10', 0x826C10, 835.5, 878.5),
               ('r37_826840', 0x826840, 819.0, 836.2), ('r38_826570', 0x826570, 890.0, 836.2),
               ('r39_823D10', 0x823D10, 848.0, 920.0), ('r40_823780', 0x823780, 870.0, 910.0),
               ('r46_829A70', 0x829A70, 841.4, 956.3), ('seal48_1581A0', 0x1581A0, 980.7, 940.6),
               ('door49_1BC350', 0x1BC350, 973.0, 940.0))


def a19d_owners(r):
    """The FOURTEENTH beats (a19d) read fixed node addresses of the route's own sub-1 load; the
    chain's load puts them elsewhere. Each owner is found in the live pool by behaviour and
    position: the creatures (0012E3A0) by the nearest to where the route met them (A west of
    the fire near (819.5, 909.2), B south near (809.8, 843.0)); an owner not found is dropped
    (the row decoder then skips it)."""
    found = {}
    for key, beh, x, z in A19D_STATIC:
        try:
            found[key] = find_node(r, beh, x, z)
        except RuntimeError:
            pass
    r34 = live_nodes(r, 0x8279E0)
    if r34:
        found['r34_8279E0'] = r34[0][0]
    beasts = live_nodes(r, 0x12E3A0)
    for key, x, z in (('beastA_12E3A0', 819.5, 909.2), ('beastB_12E3A0', 809.8, 843.0)):
        left = [(math.hypot(p[0] - x, p[2] - z), n) for n, p in beasts if n not in found.values()]
        if left:
            found[key] = min(left)[1]
    bugs = sorted(live_nodes(r, 0x12A5D0))
    for key, (n, _p) in zip(('bugA_12A5D0', 'bugB_12A5D0', 'bugC_12A5D0'), bugs):
        found[key] = n
    for key in ('r36_826C10', 'r37_826840'):          # the creatures' beats fail on their own
        if key not in found:
            raise RuntimeError(f'a19d owner {key} not in the live pool')
    rc.A19D_OWNERS.clear()
    rc.A19D_OWNERS.update(found)
    spans = [sp for sp in rc.A19D_SPANS if ':' not in sp[0]]
    for name, base in found.items():
        spans += [(name + ':h', base, 0x10), (name + ':p', base + 0xB0, 0x10), (name + ':s', base + 0x1F0, 0x10),
                  (name + ':t', base + 0x2DC, 0x14), (name + ':c', base + 0x10, 0x4), (name + ':r', base + 0xC0, 0x10),
                  (name + ':k', base + 0x30, 0x10)]
    rc.A19D_SPANS[:] = spans


def a15_tag9(r):
    """Dog tag 9 (AREA15 sub 1 g[6], 0015AFA0, (863.4, 290.1, 973.3), free; the crates [12] / [13]
    stand 30 units west) on sub 1's y-290 floor, from entry 0 before [4]'s event. EMCL walls (y
    291..300): a wall at z 939 closes the entry's area to the north and the room under the
    mezzanine (x 780..860, z 870..950) stands between, so the walk goes round it: south through x
    865..885, west along z 850..865, north along x 765..775, east along the corridor z 955..975 to
    the tag, taken facing +x; back the same way to (898, 925)."""
    rc.use_a15b_sampler(r)
    rc.next_long_frames(r)
    rc.a19d_rock(r, 200)
    rc.a13_settle(r, 3)
    loop = [(895, 920), (876, 915), (876, 890), (876, 858), (850, 857), (820, 857), (790, 858), (771, 862),
            (770, 890), (770, 920), (770, 945), (772, 963), (800, 965), (830, 965), (852, 968)]
    with r.guarded(allow={'rock', 'melee'}):
        for x, z in loop:
            rc.a19d_go_rock(r, x, z, tol=1.5)
        rc.a13d_go(r, 859.8, 973.3, tol=0.6, limit=150)
    r.set_pad(0)
    got = take_item(r, 859.8, 973.3, math.pi / 2, 'dog tag 9')
    with r.guarded(allow={'rock', 'melee'}):
        for x, z in loop[::-1] + [(898, 925)]:
            rc.a19d_go_rock(r, x, z, tol=1.5)
    r.set_pad(0)
    if not got:
        raise RuntimeError('dog tag 9 not taken: ' + rc.summary(r.rows[-1]))


def a03b_item2a(r):
    """a03b_03_item2a with every page closed: g[3]'s Use from its south side facing -z, [22]'s
    script (flag 0x29, C64 0x2A, CC3 0x12). Its pages open one after the other; the route's one
    close left the second open (in_control timed out, two dry runs), so Triangle is pressed
    while any page is up until control holds 40 ticks. The item 0x1F heal is left to the
    monitor (the beat's own heal refuses near full health)."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(655, 695), (651.3, 686)], tol=1.0)
    for _ in range(40):
        if r.rows[-1]['pos'][2] <= 684.2:
            break
        r.stick_toward(651.3, 676, 0.5)
        r.step(1)
    rc.a13_settle(r, 5)
    rc.a13_face(r, math.pi, tol=0.08)
    rc.a19_press_until(r, lambda row: rc.flag(row, 0x29) != '00' or row['spad'][2:4] != '00', tries=4)
    rc.a15b_close_page(r, 6000)
    for _ in range(3000):
        row = r.step(1)
        if row['ui'][2:4] == '03':
            r.idle(60)
            r.press('TRIANGLE', 2)
            r.step(25)
            continue
        if len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:]):
            break
    else:
        raise TimeoutError('no control after [22]: ' + rc.summary(r.rows[-1]))
    rc.a13_settle(r, 10)


def a03b_tag3(r):
    """Dog tag 3 (AREA03 sub 1 g[7], (641.5, 25.2, 676.7), free) 12 units south-west of g[3]'s Use
    point (651.3, 684): EMCL walls (y 26..34) leave the pocket x 639..645, z 677..686 open from
    the north; taken facing -z from (641.8, 679.6), back to the Use point."""
    rc.use_sixteenth_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    with r.guarded(allow={'rock', 'melee'}):
        for x, z in [(647, 685), (642.5, 682)]:
            rc.a19d_go_rock(r, x, z, tol=1.0, limit=200)
        rc.a13d_go(r, 641.8, 679.6, tol=0.5, limit=120)
    r.set_pad(0)
    take_item(r, 641.8, 679.6, math.pi, 'dog tag 3')
    with r.guarded(allow={'rock', 'melee'}):
        for x, z in [(643, 684), (651.3, 686)]:
            rc.a19d_go_rock(r, x, z, tol=1.0, limit=200)
    r.set_pad(0)


def a19d_alcove(r):
    """a19d_04_alcove without its three climb tries at x 795.4 (an exploration lead that starts
    no climb): straight along the lift's west side into the alcove. The bugs live there; the
    tries' standing cost 20 -> 60 infection in a dry run."""
    rc.use_a19d_sampler(r)
    rc.next_long_frames(r)
    rc.a13_settle(r, 5)
    rc.a19d_walk13(r, [(792, 890), (795.5, 878), (797, 855), (812, 850), (819, 842)])


# -- S20: AREA04 sub 1's hall to the upper level and door [44] (B1; GUIDED-8, FULL_RUN_PLAN 16) --
# The line found by scouts (scouts.py b1_upper, b1_crate, b1_west, jump_south): the console [69]
# raises the platform [68] (flag 0x65), the console [37] the lift [36]; the lift, the pillar, the
# forklift crate [39] (0x825D60, top 68.9; it closes the strip north of the pillar), down onto the
# north balcony, round the boxes (001551B0) to the static crates, the two west-balcony boxes broken
# by melee, south onto the raised platform, the running jump south from its edge (0015EC50 reads
# the gap's floor, not the landing: 60 units, landed at z 334.5 in the scout), door [44].

def heal_a(r, below: float = 70.0, clips=(0,)) -> None:
    """Recovery A (C64 0x1E, +30) when health is at or under `below` (else B, if no A). `clips`: the idle clips
    the settle accepts (hurt: 10 / 20)."""
    hp = r.monitor.read().hp
    if hp > below:
        return
    counts = r.s.read(0x810C80, 8)[2:7]
    item = 0x1E if counts[0] else (0x1F if counts[1] else None)
    if item is not None:
        use_healing(r, item, clips=clips)


B1_LEAPERS = {0x13D2D0}
POLICY_ANSWERED = {0x13D2D0, 0x147390, 0x12A5D0, 0x128C10}   # leaper, gunners, bugs


B1_SHOOT = False   # g20 try 1 fired 7 shells at the leaper for one hit (42): standing costs more


def b1_answer(r, radius: float = 15.0) -> bool:
    """The hall's leaper (0013D2D0, 100 HP; a hit -10 and +15 infection) inside `radius` on the
    player's level and the nearest creature by 3 or more: the shotgun (shotgun_near: up to three
    shells, none kept). The R1 lock takes the nearest target: a scout's shells with a gunner
    (00147390) nearer than the leaper all missed it (one of four landed, 42). True when fired."""
    if not B1_SHOOT or shells(r) <= 0:
        return False
    sn = r.monitor.read()
    near = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), b) for _s, b, hp, p in sn.actors
                  if hp > 0 and abs(p[1] - sn.pos[1]) < 8.0 and b in POLICY_ANSWERED)
    if not near or near[0][1] not in B1_LEAPERS or near[0][0] > radius:
        return False
    if len(near) > 1 and near[1][0] - near[0][0] < 3.0:
        return False
    return shotgun_near(r, B1_LEAPERS, radius, keep=0, per=1) > 0


def b1_walk(r, pts, tol: float = 1.5, limit: int = 1500) -> None:
    """The hall's floor walks under the monitor (rock, heal, shoot): the leaper answered by the
    shotgun when it closes, a grab rocked, and a body in the way stepped round (a dry run stood
    700 ticks at (382, 187) against one, 60 -> 0, the walk calm). Ticks are counted here: a
    beat's first row carries f = 0 in a take, so rows' f cannot time a beat's first walk."""
    for x, z in pts:
        n, side, last, mark = 0, 1.0, None, 0
        while True:
            row = r.rows[-1]
            if row['hp'] <= 0:
                raise RuntimeError('dead: ' + rc.summary(row))
            px, _py, pz = row['pos']
            d = math.hypot(x - px, z - pz)
            if d <= tol:
                break
            if n > limit:
                raise TimeoutError(f'not reached ({x}, {z}): ' + rc.summary(row))
            if b1_answer(r):
                n += 20
                continue
            if row['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
                n += 30
                continue
            if n - mark >= 40:
                if last is not None and last - d < 1.0:      # stuck: a sidestep of 7, alternating
                    ux, uz = (x - px) / d, (z - pz) / d
                    sx, sz = px - uz * 7.0 * side, pz + ux * 7.0 * side
                    side = -side
                    for _ in range(25):
                        r.stick_toward(sx, sz, 1.0)
                        r.step(1)
                    n += 25
                last, mark = d, n
            r.stick_toward(x, z, 1.0)
            r.step(1)
            n += 1
        r.set_pad(0)


def b1_wait(r, pred, limit: int) -> None:
    """Stand until `pred` (rows), the leaper answered meanwhile."""
    for _ in range(limit):
        if pred(r.rows[-1]):
            return
        if not b1_answer(r):
            r.set_pad(0)
            r.step(1)


def b1_use(r, x: float, z: float, yaw: float, tries: int = 3) -> None:
    """l18_use at a console, retried with the leaper answered between (a dry run stood 1,000
    ticks at the console [37] under the creatures when one Use was not taken: 70 -> 0)."""
    for k in range(tries):
        try:
            with r.calm():
                rc.l18_use(r, x, z, yaw, lambda row: row['spad'][2:4] != '00')
                r.until(lambda row: rc.in_control(row), 900)
            return
        except (TimeoutError, RuntimeError):
            if k == tries - 1:
                raise
            b1_answer(r)
            b1_walk(r, [(x, z)], tol=1.0, limit=200)


def b1_console69(r):
    """From the hall's entry 8 by the west walk (a04e_01's line) to the console [69] (0x825510 cls
    0x88 at (320, 29.9, 342.5)); counter 0x65 = 1 (script 0x82BD60) is enough: the platform's own
    script 0x82C060 raises it and sets flag 0x65 without the player (C); leave at once."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    b1_walk(r, sc.B1_WEST[:-3] + [(338, 300), (330, 333)])
    b1_use(r, 326.5, 342.5, -math.pi / 2)
    if r.s.read(0x81083C, 4)[1] == 0:
        raise RuntimeError('the console [69] did not take the Use: ' + rc.summary(r.rows[-1]))
    heal_a(r, 60.0)          # the status screen stops the game: a heal costs no exposure


def b1_console37(r):
    """East of the pit (the raised platform leaves it open) north to the console [37] (0x825880
    at (368.1, 29.9, 151.8)): the lift [36] rises 10 after its countdown (0x825B00, C)."""
    rc.use_sixteenth_sampler(r)
    b1_walk(r, [(345, 330), (362, 300), (362, 240), (365, 205), (360, 178), (357, 160)])
    b1_use(r, 362.5, 151.8, math.pi / 2)
    heal_a(r, 60.0)
    b1_wait(r, lambda row: r.s.read(0x810834, 4)[0] == 1, 400)


def b1_lift_pillar(r):
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    res = {}
    if r.s.read(0x810834, 4)[0] != 1:
        raise RuntimeError('the lift [36] is not up (D_00810834): ' + rc.summary(r.rows[-1]))
    b1_walk(r, [(358, 165), (358, 180), (366, 191), (377.5, 190)], tol=1.2)
    if not sc.climb_until(r, res, 'clift', [((377.5, 190), (377.5, 182, math.pi))], 24):
        raise RuntimeError('the lift [36] not climbed: ' + rc.summary(r.rows[-1]))
    heal_a(r, 60.0)          # the gunners still reach the lift's top
    if not sc.climb_until(r, res, 'cpillar', [((383.5, 177), (390, 177, math.pi / 2))], 50, push=15):
        raise RuntimeError('the pillar not climbed: ' + rc.summary(r.rows[-1]))
    heal_a(r, 45.0)          # up here only the gunners' shots reach: keep the items


def b1_crate39(r):
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res = {}
    if not sc.climb_until(r, res, 'c39', [((396, 171.5), (396, 166, math.pi))], 56, rounds=2, push=10):
        raise RuntimeError('the crate [39] not climbed: ' + rc.summary(r.rows[-1]))
    # off its west side onto the north balcony; round the boxes at (370.6, 149.2) and (341.2,
    # 161.9) by z 160 and the west edge; to the passage east of the static crates (69)
    sc.walk_report(r, res, 'w', [(396, 160), (388, 150), (383, 160), (360, 161), (352, 150), (330, 147),
                                 (328, 175), (339, 178), (339, 190.5)], tol=1.0, limit=250)
    row = r.rows[-1]
    if row['pos'][1] < 50 or math.hypot(row['pos'][0] - 339, row['pos'][2] - 190.5) > 2.0:
        raise RuntimeError('the west balcony not reached: ' + rc.summary(row))
    heal_a(r, 45.0)


def b1_boxes(r):
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    res = {}
    for bx, bz, sx, sz in sc.B1_BOXES:
        sc.break_box(r, res, 'boxes', bx, bz, sx, sz)
    sc.walk_report(r, res, 'w', [(340, 212), (336, 228), (335, 240)], tol=1.2, limit=250)
    if abs(r.rows[-1]['pos'][2] - 240) > 2 or r.rows[-1]['pos'][1] < 50:
        raise RuntimeError('the raised platform not reached: ' + rc.summary(r.rows[-1]))
    heal_a(r, 45.0)


def b1_jump(r):
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    if r.s.read(0x8107BC, 4)[1] != 1:
        raise RuntimeError('the platform [68] is not up (flag 0x65): ' + rc.summary(r.rows[-1]))
    sc.jump_south(r, {}, 'jump', 335.0, 240.0, 274.0)
    row = r.rows[-1]
    if row['pos'][1] < 50 or row['pos'][2] < 330:
        raise RuntimeError('the jump did not reach door [44]\'s deck: ' + rc.summary(row))


def b1_door44(r):
    """Door [44] (001BC350 model 3 at (320, 54.9, 360.5), yaw +pi/2): Use facing -x: AREA03 entry 0
    sub 1."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        rc.sixteenth_run(r, [(334, 345), (325, 360.5)], tol=0.8, limit=200, soft=True)
        rc.l18_door(r, 325.0, 360.5, -math.pi / 2, '03')


# -- S21: AREA03 sub 1 -> sub 0 -> AREA19 -> the tower's [53] (GUIDED-9, FULL_RUN_PLAN 17) ---------
# Read before scouting: AREA03's door table (WORLD_GRAPH: sub 1 [25] -> sub 0 entry 0, sub 0 [15] ->
# AREA19 entry 0); the lift's buttons 0x825DF0 [10] / 0x8265D0 [12] (C: [12] opens the bottom
# doors by D_00275CA0, use point 0x828FD0; [10] rides, use point 0x828B90); 0015AE20 (C): a pickup
# taken in the crawl (player action 0x2D) plays its own script, so the duct's dog tag 13 is taken
# crawling; AREA19 [53] 0x827550 (C): no Use, the y-450 landing inside 0x82F820 (x 897..914, z
# 945..962) with flag 0x25 set and 0x26 clear starts script 0x82D590, then C64 0x24.

LEAPER = 0x13D2D0


def c64(r, item: int) -> int:
    """The inventory byte C64 + item (read 32-bit aligned from D_00810C64)."""
    return r.s.read(0x810C64, 0x60)[item]


def lw_answer(r, radius: float = 18.0, keep: int = 0, pistol: bool = False) -> bool:
    """A leaper (0013D2D0, 60 HP here) inside `radius` on the player's level: the shotgun (two shells
    kill it, S17) while more than `keep` are held, else a pistol burst by the monitor's own shoot
    (R1 + Circle) only with `pistol` (its rounds missed the leapers in every scout: 0 of 16, and
    beside pods the lock takes a pod). True when it fired."""
    sn = r.monitor.read()
    near = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, b, hp, p) for s_, b, hp, p in sn.actors
                  if b == LEAPER and hp > 0 and abs(p[1] - sn.pos[1]) < 5.0)
    if not near or near[0][0] > radius:
        return False
    if shells(r) > keep:
        return shotgun_near(r, {LEAPER}, radius, keep=keep, per=2) > 0
    if not pistol:
        return False
    if sn.mag + max(sn.reserve, 0) <= 0 or r.monitor.cool.get(near[0][1], 0) > r.monitor.tick:
        return False
    if sn.action != 0:
        return False
    r.monitor.shoot(r, near[0][1], LEAPER, 22.0, limit=10)
    return True


def lw_walk(r, pts, tol: float = 1.5, limit: int = 1500, keep: int = 0, radius: float = 18.0,
            answer: bool = True) -> None:
    """b1_walk with the leapers answered by lw_answer (the shotgun, then the pistol); answer=False
    runs on (beside pods the R1 lock takes a pod: two shells at a leaper there missed)."""
    for x, z in pts:
        n, side, last, mark = 0, 1.0, None, 0
        while True:
            row = r.rows[-1]
            if row['hp'] <= 0:
                raise RuntimeError('dead: ' + rc.summary(row))
            px, _py, pz = row['pos']
            d = math.hypot(x - px, z - pz)
            if d <= tol:
                break
            if n > limit:
                raise TimeoutError(f'not reached ({x}, {z}): ' + rc.summary(row))
            if row['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
                n += 30
                continue
            if answer and row['m1F0'] == 0 and lw_answer(r, radius, keep):
                n += 20
                continue
            if n - mark >= 40:
                if last is not None and last - d < 1.0:
                    ux, uz = (x - px) / d, (z - pz) / d
                    sx, sz = px - uz * 7.0 * side, pz + ux * 7.0 * side
                    side = -side
                    for _ in range(25):
                        r.stick_toward(sx, sz, 1.0)
                        r.step(1)
                    n += 25
                last, mark = d, n
            r.stick_toward(x, z, 1.0)
            r.step(1)
            n += 1
        r.set_pad(0)


def a03e_heal(r):
    """CP20 stands at 50: recovery A first (the status screen stops the game)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    heal_a(r, 60.0)


def leaper_ambush(r, x: float, z: float, yaw: float, wait: int = 900, fire_at: float = 19.0,
                  dy: float = 6.0, give_up: float = 80.0) -> dict:
    """Stand at (x, z) facing `yaw` with R1 held (the lock stance ready) and fire the shotgun
    (Square) when a leaper comes inside `fire_at` on the player's level; until no live leaper is
    within `give_up`, the shells are out or `wait` ticks pass. (A walk into the passage let the
    leaper land two leaps, -20 each, before a shell could fire: the stance takes ~30 ticks.)"""
    out = dict(shots=0, hits=[])
    with r.calm():
        rc.a19d_go_rock(r, x, z, tol=1.0, limit=300)
        r.set_pad(0)
        rc.a13_face(r, yaw, tol=0.1)
        r.set_pad(rc.PAD['R1'])
        last_fire = -999
        for t in range(wait):
            sn = r.monitor.read()
            if sn.action in rc.A19D_GRABS:
                rc.a19d_rock(r, 100)
                r.set_pad(rc.PAD['R1'])
                continue
            live = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, hp, p) for s_, b, hp, p in sn.actors
                          if b == LEAPER and hp > 0)
            if shells(r) <= 0 or ((not live or live[0][0] > give_up) and t > 200):
                break
            if not live or live[0][0] > give_up:
                pass
            elif (live[0][0] < fire_at and abs(live[0][3][1] - sn.pos[1]) < dy and t - last_fire > 32
                  and t > 30):
                r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                r.step(10)
                last_fire = t
                out['shots'] += 1
                r.monitor.log('ambush', slot=live[0][1], d=round(live[0][0], 1), hp0=live[0][2],
                              hp=next((a[2] for a in r.monitor.read().actors if a[0] == live[0][1]), None))
                continue
            r.step(1)
        r.set_pad(0)
        r.step(4)
    return out


def a03e_passage(r):
    """Entry 0 east through the y-40 passage (z 627..651; a leaper stands in it) and up onto the
    y-55 deck at the duct's mouth (a03c_02's way, reversed). The passage's leaper is met from the
    slope's top at y 55 (an ambush) before the walk goes down."""
    rc.use_sixteenth_sampler(r)
    leaper_ambush(r, 262.0, 639.0, math.pi / 2, wait=700)
    lw_walk(r, [(266, 639), (300, 639), (330, 639), (360, 639), (374, 642), (378, 664), (376, 700),
                (377, 720), (383, 731), (392, 735.5), (430, 735.5), (470, 735.5), (484, 735.5)], keep=0)
    heal_a(r, 50.0)


def crawl_to(r, axis: int, target: float, sign: int, limit: int = 3000) -> None:
    """Stick up in the crawl (0x2D) until pos[axis] passes `target` (sixteenth_crawl_to with a
    bigger budget)."""
    for _ in range(limit):
        row = r.rows[-1]
        if (row['pos'][axis] - target) * sign >= 0 or row['m1F0'] != 0x2D:
            break
        r.set_pad(0, 0x7F, 0x00)
        r.step(1)
    r.set_pad(0)
    r.step(5)


def crawl_exit(r, limit: int = 1500) -> None:
    """Stick up until the crawl ends at a hatch (action 0x2E, then the hang 0x2C).
    sixteenth_crawl_out stops at its first check when the action is not 0x2D, and right after a
    turn it is not: a scout stood 400 ticks at (557, 731.3) with the stick released."""
    for n in range(limit):
        m = r.rows[-1]['m1F0']
        if m in (0x2E, 0x2C) or (n > 30 and m not in (0x2D,)):
            break
        r.set_pad(0, 0x7F, 0x00)
        r.step(1)
    else:
        raise TimeoutError('the crawl did not end: ' + rc.summary(r.rows[-1]))
    r.set_pad(0)


def a03e_tag13(r):
    """Dog tag 13 (AREA03 sub 1 g[8], (521.4, 55.1, 840.7)) lies in the duct: the mouth's square
    (x 491.6..497.5, z 732..739) facing +x, east along z 735.7 to x 556.9, north (+z) past the
    junction at z 802.5 to the z-840 branch (EMCL: x 406..560), west to the tag: a Use in the crawl
    (0015AE20 plays the crawl's take script while the action is 0x2D). Back the same way and out
    of the mouth (a03c_01 left by it)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        for _ in range(80):
            if r.rows[-1]['pos'][0] >= 491.8:
                break
            r.stick_toward(496, 735.5, 0.7)
            r.step(1)
        rc.a13_settle(r, 5)
        rc.a13_face(r, math.pi / 2)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x2C, 0x2D))
        r.until(lambda row: row['m1F0'] == 0x2D, 300)
        r.idle(90)
        crawl_to(r, 0, 556.9, 1)
        r.step(10)
        rc.a01_turn_crawl(r, 0.0)
        crawl_to(r, 2, 840.4, 1)
        r.step(10)
        rc.a01_turn_crawl(r, -math.pi / 2)
        inv0 = r.s.read(0x810C60, 0x60)
        crawl_to(r, 0, 527.0, -1)
        got = False
        for _ in range(8):
            r.press('CROSS', 2)
            for _ in range(60):
                row = r.step(1)
                if row['ui'][2:4] == '03' or r.s.read(0x810C60, 0x60) != inv0:
                    break
            if r.s.read(0x810C60, 0x60) != inv0 or r.rows[-1]['ui'][2:4] == '03':
                got = True
                break
            # not yet in reach: a little nearer
            for _ in range(6):
                r.set_pad(0, 0x7F, 0x00)
                r.step(1)
            r.set_pad(0)
            r.step(5)
        seen = []
        for k in range(40):
            r.idle(60)
            row = r.rows[-1]
            seen.append(row['ui'])
            if row['ui'][2:4] == '00' and all(x['ui'][2:4] == '00' for x in r.rows[-40:]):
                break
            r.press(('TRIANGLE', 'CROSS')[k % 2], 2)
        r.monitor.log('crawl-take-pages', seen=seen[:12])
        if r.rows[-1]['ui'][2:4] != '00':
            raise RuntimeError('the crawl take\'s page stays up: ' + rc.summary(r.rows[-1]))
        if c64(r, 0x39) == 0:
            raise RuntimeError(f'dog tag 13 not taken (pressed: {got}): ' + rc.summary(r.rows[-1]))
        rc.a01_turn_crawl(r, math.pi / 2)
        crawl_to(r, 0, 556.9, 1)
        r.step(10)
        # south past the z-735 junction to the hatch over door [26]'s room (a03b_04's exit): the
        # crawl moves in strides of about 4.5 and stopped 3.4 past the junction, where the turn
        # west found the wall (a scout); the hatch's drop avoids the deck and its leaper
        rc.a01_turn_crawl(r, math.pi)
        crawl_exit(r)
        rc.sixteenth_hatch_drop(r)


def a03e_door26(r):
    """Door [26] (001BC350, room move id 2) from (561.9, 668) facing -z (a03b_05's way): sub 1
    entry 3 in the corridor (556.9, 25, 647.5). The corridor's leaper (about (522, 641)) is met by
    an ambush there, facing -x."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        try:
            rc.sixteenth_run(r, [(561.9, 680), (561.9, 668)], tol=0.8, limit=120)
        except TimeoutError:
            pass                                    # the door stops the walk at z 669.4
        rc.a13_settle(r, 5)
        rc.a13_face(r, math.pi, tol=0.08)
        rc.a19_press_until(r, lambda row: row["spad"][2:4] != "00", tries=4)
        rc.a19c_until_control(r, 1500)
    # no stand here: the corridor's leaper (asleep at about (522, 641)) spat twice (+20
    # infection each) while an ambush waited for it, and its fight woke the block's leaper (two
    # scouts: 80 / 30 -> 0 / 100). The run goes straight past it to door [25].


def a03e_tag7(r):
    """Dog tag 7 (AREA03 sub 1 g[2], (452.2, 25.2, 718.2)) in the y-25 room north of the corridor (EMCL: the room
    x 440..496, z 700..716 is entered by the lane x 484..496 from the band z 658..676). GUIDED-31: run after
    `_g55_leapers` (both of the band's leapers dead), from about (498, 650): the lane, the box 001551B0 at (486.5, 25,
    687) broken by melee from (489, 677) (GUIDED-29), the tag facing +z, then straight back south-east to (497, 652)
    (not through the band's west part)."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    lw_walk(r, [(490, 656), (488, 668), (489, 675)], keep=0)
    heal_a(r, 50.0, (0, 10, 20))
    sc.break_box(r, {}, 'box', 486.5, 687.0, 489.0, 677.0)
    lw_walk(r, [(490, 692), (488, 706), (470, 709), (456, 710)], keep=0)
    take_item(r, 452.2, 713.5, 0.0, 'dog tag 7')
    if c64(r, 0x33) == 0:
        raise RuntimeError('dog tag 7 not taken: ' + rc.summary(r.rows[-1]))
    lw_walk(r, [(470, 709), (488, 706), (490, 692), (489, 676), (492, 662), (497, 652)], keep=0)
    heal_a(r, 50.0, (0, 10, 20))


def leaper_fight(r, slot: int, fire_at: float, wait: int, stance: int = 30) -> None:
    """GUIDED-31: the R1 stance held facing the leaper in pool `slot` and Square whenever it is within `fire_at` on
    the player's level (at most every 32 ticks; a Square during the pump is not taken) until it dies, the shells
    are out or `wait` ticks pass. Calm (the monitor only logs)."""
    import struct
    from threats import POOL, STRIDE
    last = -999
    with r.calm():
        r.set_pad(rc.PAD['R1'])
        for t in range(wait):
            b = r.s.read(POOL + slot * STRIDE, 0xC0)
            hp = struct.unpack_from('<h', b, 0x34)[0]
            x, y, z = struct.unpack_from('<3f', b, 0xB0)
            sn = r.monitor.read()
            if hp <= 0 or shells(r) <= 0:
                break
            if sn.action in rc.A19D_GRABS:
                rc.a19d_rock(r, 100)
                r.set_pad(rc.PAD['R1'])
                continue
            d = math.hypot(x - sn.pos[0], z - sn.pos[2])
            if d < fire_at and abs(y - sn.pos[1]) < 5 and t - last > 32 and t > stance:
                r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                last = t
                r.monitor.log('leaper_fight', slot=slot, d=round(d, 1), hp0=hp)
                continue
            r.step(1)
        r.set_pad(0)
        r.step(4)
        r.until(lambda row: row['m1F0'] == 0, 120)


def live_leaper(r, x: float, z: float, radius: float, ymax: float = 1e9) -> int:
    """The pool slot of the live leaper (0013D2D0) nearest (x, z) within `radius` (and y <= ymax)."""
    sn = r.monitor.read()
    near = sorted((math.hypot(p[0] - x, p[2] - z), s_) for s_, b, hp, p in sn.actors
                  if b == LEAPER and hp > 0 and p[1] <= ymax and math.hypot(p[0] - x, p[2] - z) < radius)
    if not near:
        raise RuntimeError(f'no live leaper within {radius} of ({x}, {z}): ' + rc.summary(r.rows[-1]))
    return near[0][1]


def g55_leapers(r):
    """S32 (1) (GUIDED-31): door [26]'s arrival (556.9, 25, 647.5). The corridor's leaper sleeps at (521.8, 641.4):
    walk at it to 16 units (it wakes on 90 frames of sight, 001418F0, so it is still asleep), the stance, three hits
    of 42 kill it (the hits stun it). The block's leaper (woken during the passage) has calmed by then at about (432,
    25, 647); from (505, 650) facing west it sees the player (80 off its facing), comes and is shot from 21 units.
    No hit taken in the scouts."""
    rc.use_sixteenth_sampler(r)
    slot = live_leaper(r, 521.8, 641.4, 8.0)
    with r.calm():
        for _ in range(400):
            sn = r.monitor.read()
            p = next(a[3] for a in sn.actors if a[0] == slot)
            if math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]) <= 16.0:
                break
            r.stick_toward(p[0], p[2], 1.0)
            r.step(1)
        r.set_pad(0)
        r.step(1)
        sn = r.monitor.read()
        p = next(a[3] for a in sn.actors if a[0] == slot)
        face_c(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.15, limit=20)
    leaper_fight(r, slot, 19.0, 600)
    slot = live_leaper(r, 445.0, 665.0, 60.0, ymax=47.0)
    with r.calm():
        r.step(30)
        walk_c(r, [(505.0, 650.0)], tol=1.0)
        face_c(r, -1.6, tol=0.15)
    leaper_fight(r, slot, 22.0, 900)
    left = [s_ for s_, b, hp, p in r.monitor.read().actors if b == LEAPER and hp > 0 and 415 < p[0] < 600 and 600 < p[2] < 720
            and p[1] < 47]
    if left:
        raise RuntimeError(f'the band\'s leapers not dead: {left}: ' + rc.summary(r.rows[-1]))


def a03e_door25(r, pts=((530, 652), (497, 652), (474, 640), (462, 626), (445, 612), (436, 606))):
    """The corridor west, south of the pods' zones ((456, 640.5), (478.6, 619.2): 17) and 35 or more
    from the block (440..476, 684..696) where the last leaper stands; door [25] (001BC350 at (437,
    25, 600.5), id 0x81) facing -z: AREA03 sub 0 entry 0. (Dog tag 7 is left for S23, which
    arrives at entry 1 beside its room: a scout's walk to it woke the block's leaper, two leaps and
    two bites, 80 / 30 -> 40 / 70, the shotgun's last shell and six pistol rounds all missed.)"""
    rc.use_sixteenth_sampler(r)
    # the pods' zones overlap (31 apart, 17 each): the way west keeps out of (478.6, 619.2)'s and
    # crosses about 20 units of (456, 640.5)'s (one strike, -5, at most)
    lw_walk(r, list(pts), answer=False)
    for _ in range(6):
        lw_answer(r)
        with r.calm():
            rc.a19d_go_rock(r, 435.0, 606.0, tol=0.6, limit=200)
            r.set_pad(0)
            r.step(3)
            rc.a13_face(r, math.pi, tol=0.08)
            r.idle(3)
            r.press('CROSS', 2)
            for _ in range(40):
                r.step(1)
                if r.rows[-1]['spad'][2:4] != '00':
                    break
        if r.rows[-1]['spad'][2:4] != '00':
            break
    else:
        raise TimeoutError('door [25] not taken: ' + rc.summary(r.rows[-1]))
    with r.calm():
        r.until(lambda row: row['area4'][:4] == '0300', 1500)
        rc.a19c_until_control(r, 3000)


def a03f_sub0(r, tag6=None):
    """AREA03 sub 0 from entry 0 to the lift's foot, a03b_00's way reversed (the corridor, the
    stair 32 down, round the fallen beam's west end, the ramp down to y -25), past the six
    leapers without a stop (S15 passed them the other way with no leap: they need 90 frames of
    sight to wake; C, 001418F0). Dog tag 6 (sub 0 g[1], (357.8, 0.2, 502.3)) lies beside the
    stair's foot: taken facing -z from (357.8, 506.5)."""
    rc.use_sixteenth_sampler(r)
    lw_walk(r, [(432, 545), (428, 524), (414, 515), (390, 516), (370, 516), (358, 508)], answer=False)
    if (A03F_TAG6 if tag6 is None else tag6):
        take_item(r, 357.8, 506.5, math.pi, 'dog tag 6')
        if c64(r, 0x32) == 0:
            raise RuntimeError('dog tag 6 not taken: ' + rc.summary(r.rows[-1]))
    lw_walk(r, [(345, 518), (300, 518), (270, 518), (256, 510), (254, 490), (262, 466), (300, 456), (345, 456),
                (372, 462), (425, 462), (440, 462), (480, 462), (510, 442), (530, 420), (541, 414)], answer=False)
    heal_a(r, 50.0)


A03F_TAG6 = True


def a03f_lift(r):
    """The lift up: the bottom doors [8] stand open while D_00275CA0 is clear (0x8256E0, C); else
    [12] (0x8265D0, C; use point 0x828FD0: (533.5, -25, 420.1), facing +0.785) opens them. In the
    car [10] (0x825DF0, C; use point 0x828B90: (552.5, -25, 416.8)) facing -2.356: script 0x8282D0,
    the ride, a room move to entry 3 (554, 79.5, 417.5). Then a03_00's walk reversed to the slider
    [15] (001BB860 at (619, 80, 323.1), id 0x86): AREA19 entry 0."""
    rc.use_sixteenth_sampler(r)

    def use_at(x, z, yaw, done, what):
        for _ in range(8):
            if done():
                return
            lw_answer(r)
            with r.calm():
                rc.a19d_go_rock(r, x, z, tol=0.6, limit=200)
                r.set_pad(0)
                r.step(3)
                rc.a13_face(r, yaw, tol=0.1)
                r.idle(3)
                r.press('CROSS', 2)
                for _ in range(40):
                    r.step(1)
                    if r.rows[-1]['spad'][2:4] != '00':
                        break
                if r.rows[-1]['spad'][2:4] != '00':
                    rc.a19c_until_control(r, 1500)
            if done():
                return
        raise TimeoutError(what + ' not taken: ' + rc.summary(r.rows[-1]))

    use_at(533.5, 420.1, 0.785, lambda: r.s.read(0x275CA0, 4)[0] == 0, 'the button [12]')
    lw_walk(r, [(541.5, 414), (545, 420), (551, 423)], tol=0.8, limit=300)
    use_at(552.5, 417.5, -2.356, lambda: r.rows[-1]['spad'][2:4] != '00' or r.rows[-1]['area4'][:6] == '030003',
           'the button [10]')
    with r.calm():
        r.until(lambda row: row['area4'][:6] == '030003', 1500)
        rc.a19c_until_control(r, 1500)
    a03f_top(r)


def a03f_top(r, clips=(0,)):
    """a03f_lift after the ride (entry 3): heal at 50, out of the car, the tunnel to the slider [15]: AREA19 entry 0.
    `clips`: the idle clips the heal's settle accepts (hurt: 10 / 20)."""
    heal_a(r, 50.0, clips)
    # out of the car (a dry run's walk passed (553, 404) on the far side and stood at (557.6,
    # 395.9) unable to turn back to it): soft points to the car's doorway, then a03_00's line
    for p in [(545, 420), (541.5, 413), (545.3, 407.9)]:
        try:
            lw_walk(r, [p], tol=1.5, limit=150, answer=False)
        except TimeoutError:
            pass
    # the tunnel runs diagonally (EMCL walls along x + z): its centre line, not a03_00's points
    lw_walk(r, [(553, 394), (567, 375), (590, 352), (606, 336), (612.5, 329.5)], tol=1.5, answer=False)
    with r.calm():
        rc.a19d_go_rock(r, 613.0, 329.0, tol=0.6)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 2.356, tol=0.08)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        r.until(lambda row: row['area4'][:2] == '13', 3000)
        rc.a19c_until_control(r, 20000)


def a19f_ladder694(r):
    """AREA19 entry 0 (1022, 265, 1103) along the y-265 deck (a19e_06's walk reversed) to the ladder
    694 facing -z (a19d_16): sub 1 entry 8 in the stair tower."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(1017, 1090), (1017, 1050), (1017, 1000), (1017, 967), (990, 967), (950, 967), (920, 967),
                (907, 966)], answer=False)
    with r.calm():
        rc.a13d_go(r, 906.7, 964.5, tol=0.4, limit=100)
        rc.a13_settle(r, 3)
        rc.a13_face(r, math.pi)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x15, 0x16, 0x17))
        r.set_pad(0, 0x7F, 0x00)
        r.until(lambda row: row['area4'][:4] == '1301', 3000, 0, 0x7F, 0x00)
        r.set_pad(0)
        rc.a19c_until_control(r, 3000)


def a19f_tower53(r):
    """The tower's pocket east under the flights and the flights to the y-450 landing (a19d_17 /
    a19d_19's points); inside 0x82F820 (x 897..914, z 945..962) at y 445..460 [53] (0x827550, C)
    starts script 0x82D590 by itself (flag 0x25 set, 0x26 clear), then C64 0x24."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(907, 947), (930, 948), (965, 949), (982, 958)] + rc.A19D_TOWER_TO_450[:-2], answer=False)
    # onto the landing until the script takes the player (a scout's walk timed out under it)
    with r.calm():
        for _ in range(600):
            row = r.rows[-1]
            x, y, z = row['pos']
            if c64(r, 0x24) or row['spad'][2:4] != '00' or (897 < x < 914 and 946 < z < 961 and y >= 445):
                break
            r.stick_toward(905.0, 975.0 if z > 978 else 953.0, 1.0)
            r.step(1)
        r.set_pad(0)
    for _ in range(9000):
        row = r.step(1)
        if c64(r, 0x24):
            break
        if row['ui'][2:4] == '03':
            r.idle(60)
            r.press('TRIANGLE', 2)
    else:
        raise TimeoutError('item 0x24 not given: ' + rc.summary(r.rows[-1]))
    for _ in range(3000):
        row = r.step(1)
        if row['ui'][2:4] == '03':
            r.idle(60)
            r.press('TRIANGLE', 2)
            continue
        if len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:]):
            break
    rc.a13_settle(r, 5)



# -- S22: AREA15 sub 0 (Cindy, flag 0x2C), sub 1 (dog tag 9, shells), the bed (GUIDED-10, FULL_RUN_PLAN 18) --
# Code read first: AREA15 sub 0's 0x824E50 (func_overlay_AREA15_00824E10, C) stays at its load while flag
# 0x2C is not 0xFF and flag 0x26 is 0xFF (S21's [53]), then starts script 0x829330 once D_00810702 (the
# arrival entry) is 1: door [50] gives entry 0 (no script; scouted), the slider [13] from entry 0's side
# gives entry 1 and the script (about 7,640 ticks with no input; flag 0x2C = 1, CC3 0x15, D_00810804 = 1;
# the player is left at (969, 918.5) in the infirmary). The use scan (00183EF0 archetype 3): within 10
# in x/z, facing within pi/4 beyond 7, no wall test. Walks: heightmap.py --path over the sub-0 EMCL.

A15C_SW = [(899.0, 927.5), (872.0, 954.5), (852.5, 954.5), (851.0, 953.0), (851.0, 915.5), (827.0, 891.5),
           (827.0, 882.5), (821.0, 876.5), (821.0, 863.0), (830.0, 854.0), (834.5, 854.0), (843.5, 845.0),
           (856.5, 845.5), (858.0, 849.5)]


def a15c_slider(r, east: bool) -> None:
    """The slider [13] (001BB860, room move id 1): from entry 0 / 2's side (916.3, 928.4) facing 2.48
    to entry 1, or from entry 1's side (927.3, 913.7) facing -0.66 to entry 2 (a15b_03 / a15_00)."""
    with r.calm():
        if east:
            lw_walk(r, [(910, 930)], answer=False)
            for _ in range(300):                 # half stick: (916.3, 928.4) is not reachable on the
                if r.stick_toward(918.0, 925.0, 0.4) <= 0.3:   # second visit (stops at 913.9);
                    break                        # the press is taken from (918.05, 925.0) (g10_slider)
                r.step(1)
            r.set_pad(0)
            rc.a13_settle(r, 5)
            yaw, room = 2.48, '01'
        else:
            lw_walk(r, [(935, 911)], answer=False)
            rc.a19d_go_rock(r, 927.3, 913.7, tol=0.5)
            yaw, room = -0.66, '02'
        rc.a13_settle(r, 3)
        rc.a13_face(r, yaw, tol=0.1)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00' or row['area4'][4:6] == room)


def a15c_door50(r):
    """CP21 (the y-450 landing) to door [50] (903, 947) facing -z (a19d_20): AREA15 sub 0 entry 0."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        rc.a19d_go_rock(r, 905, 950)
        rc.a19d_go_rock(r, 903, 947, tol=0.6)
        rc.a13_settle(r, 3)
        rc.a13_face(r, math.pi)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00')
        r.until(lambda row: row['area4'][:2] == '0f', 4000)
        rc.a19c_until_control(r, 30000)


def a15c_cindy(r):
    """The slider [13] to entry 1: 0x824E50's script 0x829330 plays by itself (no input; pages, if
    any, closed with Triangle) until control holds 120 ticks; CC3 0x15 must be held after."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    a15c_slider(r, east=True)
    ctl = 0
    with r.calm():
        for n in range(12000):
            row = r.step(1)
            if row['ui'][2:4] == '03':
                r.idle(60)
                r.press('TRIANGLE', 2)
                ctl = 0
                continue
            ctl = ctl + 1 if rc.in_control(row) else 0
            if n > 300 and ctl > 120:
                break
        else:
            raise TimeoutError('the infirmary script did not end: ' + rc.summary(r.rows[-1]))
    if not r.s.read(0x810CC0, 0x60)[3 + 0x15]:
        raise RuntimeError('CC3 0x15 not given: ' + rc.summary(r.rows[-1]))


def a15c_recA(r):
    """Recovery A g[2] (971.7, 258.4, 930.7) on the infirmary's shelf, from (971.7, 925.3) facing +z."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(969, 922)], answer=False)
    take_item(r, 971.7, 925.3, 0.0, 'recovery A', require=True)


def a15c_vaccine(r):
    """The slider to entry 2, round by the north and west rooms to the south-west room (A15C_SW, a
    heightmap.py path), the vaccine g[4] (863.9, 248.8, 854.5) on the bed beside it, aimed at (858,
    851) facing 1.04: the approach stops at (856.5, 848.5) (a clip), 9.5 away; facing 0.88 there
    (the bearing) was refused, 1.04 taken (scout g10_vac), then back to the slider's west side."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    a15c_slider(r, east=False)
    rc.a19c_until_control(r, 2000, pred=lambda row: row['area4'][4:6] == '02')
    lw_walk(r, A15C_SW, answer=False)
    take_item(r, 858.0, 851.0, 1.04, 'the vaccine', require=True)
    lw_walk(r, A15C_SW[::-1], answer=False)


def a15c_door14(r):
    """Door [14] (902, 935) facing +z (a15_00): AREA19 sub 1 entry 4, the y-450 landing."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        lw_walk(r, [(905, 932)], answer=False)
        rc.a19d_go_rock(r, 902, 935, tol=0.6)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 0.0)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00')
        r.until(lambda row: row['area4'][:2] == '13', 4000)
        rc.a19c_until_control(r, 4000)



# AREA15 sub 1 (entry 0 (906, 290.1, 925.3) from door [51]): the lower floor's south corridor (z 843..868)
# and north corridor (z 951..976) run round the walled room under the mezzanine (x 781..856, z 870..950;
# heightmap.py). Four boxes (001551B0, 14 wide) stand in them: (822.6, 849) and (822.6, 863) close the
# south corridor (S13's walk stopped there), (820.2, 957) and (834.2, 971) the north one; the shells g[7]
# lie in (822.6, 863), the napalm g[5] in (834.2, 971). A box hit by the light melee (state 2) turns into
# its broken model and stays (0x1551B0 state 2 sub 1 keeps it while 3 or 4 of its corner probes find a
# floor), but the walk passes it. Near it the idle player plays clip 75, so rc.settle (clip 0) never
# ends: the takes use a13_take. A hit (-10, action 0x3E) came at (849, 864) from no listed creature
# (0x219870 stands at (854.9, 299.9, 837); S13's scout took one there too). The east way to the tag over the mound (x 862..894,
# z 943..965, y up to 305) has 8-unit edges. Door [9] (0x82: AREA19 sub 1 entry 5) is the node at
# (911, 290, 940.3).
A15D_SOUTH = [(906.5, 917.5), (885.5, 896.5), (885.5, 890.5), (861.5, 866.5), (845.0, 865.0)]
# the west corridor (x 765..777) on its centre line: a return along the BFS line by its east wall
# (x 777.5) thrashed at (774.5, 951) (a scout); 0x219870 nodes stand on its west wall at (762.1, 300,
# 910) and (762.1, 300, 940): a hit (-10) each as the walk passed z 915 and z 948 (a scout)
A15D_WEST = [(800.0, 865.0), (785.0, 865.0), (771.0, 872.0), (771.0, 948.0), (785.0, 955.0), (800.0, 957.0)]


def a15d_box(r, bx: float, bz: float, sx: float, sz: float) -> None:
    import scouts as sc
    res: dict = {}
    sc.break_box(r, res, 'b', bx, bz, sx, sz)
    if not res['b'][-1][0] == 'gone' and not res['b'][-1][2]:
        raise RuntimeError(f'box ({bx}, {bz}) not broken: ' + rc.summary(r.rows[-1]))


def a15d_items(r):
    """Sub 1: south, the box (822.6, 863) broken from the east and its shells; round the west, the
    box (820.2, 957) broken from the west, the box (834.2, 971) from the south and its napalm, the
    magazines g[0] (852.5, 961.2), dog tag 9 g[6] (863.4, 973.3) from the west; back the same way."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, A15D_SOUTH, answer=False)
    a15d_box(r, 822.6, 863.0, 836.0, 864.0)
    a13_take(r, 828.0, 864.5, -1.75, 'shells', require=False)
    lw_walk(r, A15D_WEST, answer=False)
    a15d_box(r, 820.2, 957.0, 806.0, 957.0)
    lw_walk(r, [(822.0, 956.0), (834.0, 958.0)], answer=False)
    a15d_box(r, 834.2, 971.0, 834.2, 959.0)
    a13_take(r, 834.5, 966.0, 0.0, 'napalm', require=False)
    lw_walk(r, [(845.0, 958.0)], answer=False)
    a13_take(r, 848.0, 958.0, 0.95, 'magazines', require=False)
    lw_walk(r, [(852.0, 970.0)], answer=False)
    a13_take(r, 859.8, 973.3, math.pi / 2, 'dog tag 9')
    lw_walk(r, [(845.0, 958.0), (822.0, 956.0)] + A15D_WEST[::-1] + A15D_SOUTH[::-1], answer=False)



def a15d_door9(r):
    """Sub 1's door [9] (001BC350, id 0x82; the node at (911, 290, 940.3)) from (911, 936) facing +z:
    AREA19 sub 1 entry 5 (the tower's y-500 landing)."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        lw_walk(r, [(910, 930)], answer=False)
        rc.a19d_go_rock(r, 911, 936, tol=0.6)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 0.0)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00')
        r.until(lambda row: row['area4'][:2] == '13', 4000)
        rc.a19c_until_control(r, 4000)


def a15e_door50(r):
    """The y-500 landing down one flight (a15_01's points reversed) to door [50] (903, 947) facing -z:
    AREA15 sub 0 entry 0."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(905, 955), (905, 975), (912, 975), (930, 975), (960, 975), (977, 975), (977, 952), (964, 952),
                (940, 952), (918, 952), (907, 952)], answer=False)
    a15c_door50(r)


def a15e_bed(r):
    """The slider [13] to entry 1 (0x824E50's script does not play again: flag 0x2C is set), the bed
    [16] (00159620, (972, 240, 844.5)) from (966, 846) facing +x with the vaccine (C64 0x20): the
    HEALING page's prompt, Yes (LEFT, Cross): health 100, infection 0 (a15b_03)."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    a15c_slider(r, east=True)
    rc.a19c_until_control(r, 2000, pred=lambda row: row['area4'][4:6] == '01')
    # heightmap.py --path from entry 1 (a desk stands at x 942..948, z 901..909)
    lw_walk(r, [(939.0, 910.0), (943.5, 912.5), (948.0, 912.5), (952.0, 908.0), (952.5, 900.5), (967.5, 885.5),
                (966.0, 862.0)], tol=0.8, answer=False)
    # S13's stance (966, 846) is closed now: every walk stops on z 855.5 (a live clip by the bed; Cindy
    # lies there after 0x829330). From (964.25, 855.5) facing the bed the press opens the prompt
    # (after more than 120 ticks; scout g10_bed); (968.4, 855.5) did not.
    with r.calm():
        for _ in range(250):
            if r.stick_toward(962.0, 852.0, 0.5) <= 0.4:
                break
            r.step(1)
        r.set_pad(0)
        rc.a13_settle(r, 5)
        px, _py, pz = r.rows[-1]['pos']
        rc.a13_face(r, math.atan2(972.0 - px, 844.5 - pz), tol=0.08)
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['ui'][2:4] == '03' and row['ui'][10:12] == '04', 1500)
        r.idle(30)
        r.press('LEFT', 2, after=20)
        r.press('CROSS', 2)
        r.until(lambda row: row['hp'] >= 99.9 and row['inf'] == 0.0, 1500)
        r.until(rc.in_control, 1500)
        rc.a13_settle(r, 10)


def a15e_door14(r):
    """Back west to the slider (entry 2) and door [14]: AREA19 sub 1 entry 4, the y-450 landing."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(966.0, 862.0), (967.5, 885.5), (967.5, 893.0), (948.0, 912.5), (935.0, 912.5)], answer=False)
    a15c_slider(r, east=False)
    rc.a19c_until_control(r, 2000, pred=lambda row: row['area4'][4:6] == '02')
    a15c_door14(r)


EXTRA_BEATS = {
    '_a15d_door9': a15d_door9,
    '_a15e_door50': a15e_door50,
    '_a15e_bed': a15e_bed,
    '_a15e_door14': a15e_door14,
    '_a15d_items': a15d_items,
    '_a15c_door50': a15c_door50,
    '_a15c_cindy': a15c_cindy,
    '_a15c_recA': a15c_recA,
    '_a15c_vaccine': a15c_vaccine,
    '_a15c_door14': a15c_door14,
    '_a19f_ladder694': a19f_ladder694,
    '_a19f_tower53': a19f_tower53,
    '_a03f_sub0': a03f_sub0,
    '_a03f_lift': a03f_lift,
    '_a03e_heal': a03e_heal,
    '_a03e_passage': a03e_passage,
    '_a03e_tag13': a03e_tag13,
    '_a03e_door26': a03e_door26,
    '_a03e_tag7': a03e_tag7,
    '_a03e_door25': a03e_door25,
    '_a08_booster': a08_booster,
    '_a08_boxes': a08_boxes,
    '_a08_mound': a08_mound,
    '_a08_switch': a08_switch,
    '_a08_slider': a08_slider,
    '_a08_back': a08_back,
    '_a08_ceiling': a08_ceiling,
    '_a03c_duct': a03c_duct,
    '_a03d_seal': a03d_seal,
    '_a03d_door24': a03d_door24,
    '_a04d_door73': a04d_door73,
    '_a07_vaccine': a07_vaccine,
    '_a07b_back_door11': a07b_back_door11,
    '_a07b_duct_back': a07b_duct_back,
    '_a07_bed': a07_bed,
    '_a08_magazine': a08_magazine,
    '_a08_recharger': a08_recharger,
    '_a03b_item2a': a03b_item2a,
    '_a03b_tag3': a03b_tag3,
    '_a19d_alcove': a19d_alcove,
    '_a15_tag9': a15_tag9,
    '_a19d_owners': a19d_owners,
    '_a19c_ladder959_g14': a19c_ladder959_g14,
    '_a19_tag11': a19_tag11,
    '_a13_flamethrower': a13_flamethrower,
    '_g13_owners': g13_owners,
    '_a13_cure_napalm': a13_cure_napalm,
    '_a13_recharger': a13_recharger,
    '_a13_to_machine_tag12': a13_to_machine_tag12,
    '_b1_console69': b1_console69,
    '_b1_console37': b1_console37,
    '_b1_lift_pillar': b1_lift_pillar,
    '_b1_crate39': b1_crate39,
    '_b1_boxes': b1_boxes,
    '_b1_jump': b1_jump,
    '_b1_door44': b1_door44,
    '_g24_door25': lambda r: g24_door25(r),
    '_g25_lift_down': lambda r: g25_lift_down(r),
    '_g25_door13': lambda r: g25_door13(r),
    '_g25_door24': lambda r: g25_door24(r),
    '_g25_jump_north': lambda r: g25_jump_north(r),
    '_g25_strip': lambda r: g25_strip(r),
    '_g25_machine': lambda r: g25_machine(r),
    '_g25_east': lambda r: g25_east(r),
    '_g25_lift57': lambda r: g25_lift57(r),
    '_g26_doors': lambda r: g26_doors(r),
    '_g26_hatch62': lambda r: g26_hatch62(r),
    '_g27_pickup_g2': lambda r: g27_pickup_g2(r),
    '_g27_reader21': lambda r: g27_reader21(r),
    '_g27_door22': lambda r: g27_door22(r),
    '_g27_creature': lambda r: g27_creature(r),
    '_g27_items': lambda r: g27_items(r),
    '_g28_creature_peek': lambda r: g28_creature_peek(r),
    '_g28_door22_back': lambda r: g28_door22_back(r),
    '_g28_duct_back': lambda r: g28_duct_back(r),
    '_g28_button15': lambda r: g28_button15(r),
    '_g28_lift10': lambda r: g28_lift10(r),
    '_g28_hall': lambda r: g28_hall(r),
    '_g29_door43': lambda r: g29_door43(r),
    '_g29_door8': lambda r: g29_door8(r),
    '_g31_door14': lambda r: g31_door14(r),
    '_g31_ladder': lambda r: g31_ladder(r),
    '_g31_reader9': lambda r: g31_reader9(r),
    '_g31_door10': lambda r: g31_door10(r),
    '_g31_items': lambda r: g31_items(r),
    '_g31_back': lambda r: g31_back(r),
    '_g32_conveyor': lambda r: g32_conveyor(r),
    '_g33_seal': lambda r: g33_seal(r),
    '_g33_door22': lambda r: g33_door22(r),
    '_g34_bridge': lambda r: g34_bridge(r),
    '_g34_tunnel': lambda r: g34_tunnel(r),
}

# S10, AREA13 (NINTH a13_00..03, ELEVENTH a13c_00..06, TWELFTH a13d_00..07, a19b_00): door [8] and
# [3]'s scene, door [14] out, door [17] from the east ([4]'s scene: the cold protection), the
# crowbar g[5], the recharger [60] (0 -> 12), dog tag 12 on the roof, [44]'s battery (12 -> 4),
# the blast, the stair (napalm g[9] on its landing), booster B g[3] (cure: 100 / 0), the boom
# ([7]'s area), the south region, napalm g[1] and the flamethrower g[2], the south roof, door
# [20], the hatch [63] (the crowbar) and its ladder to AREA19 entry 10. The hatch [62] detour
# (a13_04 / 05) is skipped. Booster B is not reachable from the arrival: the lobby is walled in
# and its generator pad's bugs bit twice in a scout that stood at its north wall.
S10 = ('a13_00_door8', 'a13_01_door14', 'a13_02_door17', 'a13_03_item27', '_a13_recharger', '_a13_to_machine_tag12',
       'a13c_02_battery', 'a13c_03_blast', '_a13_cure_napalm', 'a13c_05_boom', 'a13c_06_south', '_a13_flamethrower',
       'a13d_00_stair', 'a13d_01_ladder405', 'a13d_02_block890', 'a13d_03_jump', 'a13d_04_ladder426',
       'a13d_05_ladder432', 'a13d_06_door20', 'a13d_07_hatch63', 'a19b_00_arrival')

# S11, AREA19 sub 0, the filtration plant (TWELFTH a19b_01..02, THIRTEENTH a19c_00..07): the east
# ledge, the ladder at z 974 ([6]'s first stage), the bars, [7]'s Use,
# door [27], recovery A g[14] on the y-210 floor, the ladder at z 859.5 to sub 1 entry 7, door
# [52] ([34]'s scene). Dog tag 11 (_a19_tag11) is left for S21: two scouts on the y-190 platform
# met the bugs there (one jumped off its edge under a bug, one took the tag and then 0 -> 100
# infection while the bugs held it near the ladder).
S11 = ('a19b_01_ledge', 'a19b_02_ladder1023', 'a19c_00_bar840', 'a19c_01_bar841', 'a19c_02_use7',
       'a19c_03_slide', 'a19c_04_walkway', 'a19c_05_door27', '_a19c_ladder959_g14', 'a19c_07_door52')

# S12, AREA19 sub 1 -> sub 0 -> the stair tower -> AREA15 (FOURTEENTH a19d_00..20): creature A shot
# across the fire, the valve [38] and the ceiling hang, creature B, the valve [37] (the lift [36]),
# the cage ladder down, sub 0's west part, the bars 858 / 1195, the ladders, the seal [48] broken
# from inside, door [50] and AREA15 sub 0's [0] scene.
S12 = ('_a19d_owners', 'a19d_00_beastA', 'a19d_01_ceiling', 'a19d_02_lockB', 'a19d_03_beastB', '_a19d_alcove',
       'a19d_05_valve37', 'a19d_06_g3', 'a19d_07_cage', 'a19d_08_west', 'a19d_09_westdeck', 'a19d_10_area82E050', 'a19d_11_bar858',
       'a19d_12_post', 'a19d_13_bar1195', 'a19d_14_roof', 'a19d_15_deckB', 'a19d_16_ladder694', 'a19d_17_seal_far',
       'a19d_18_seal', 'a19d_19_flights', 'a19d_20_door50')

# S13, AREA15 building B (FOURTEENTH a15_00..01, FIFTEENTH a15b_00..04): door [14] out to the
# tower, its flights to door [51] (sub 1, the hall), [4]'s event on
# the mezzanine (C64 0x06), the forced return to sub 0, [1] / [2]'s scripts (C64 0x25), the bed
# [16] with C64 0x20 (health 100, infection 0), door [14] to AREA19 sub 1 entry 4. Dog tag 9
# (_a15_tag9) is left for S22: the walk round the room under the mezzanine stopped between the
# crates [10] / [11] at (834, 860) with a hit (67 -> 57) and an unknown clip (a scout).
S13 = ('a15_00_door14', 'a15_01_door51', 'a15b_00_event', 'a15b_01_return', 'a15b_02_scripts',
       'a15b_03_bed', 'a15b_04_door14')

# S14, AREA19 sub 1 -> sub 0 -> AREA03 (FIFTEENTH a19e_00..07): the tower down, door [49] to the
# hall, the ceiling hang over the truck, the truck [46] opened with C64 0x25 from the EVENT page,
# its g[0] (C64 0x1C, the battery: charge 0x24) and g[7] (C64 0x1F), door [49] to the tower, the
# ladder 694 down, the panel [24] (charge 0x24 -> 4, D_00810854 bit 1), door [25] to AREA03.
# Floor 50 / 60: the truck's Use point stands by a generator pad and a tendril field (0 -> 40
# infection while the EVENT page is worked there; a dry run reached AREA03 at 80 / 50).
S14 = ('a19e_00_hall', 'a19e_01_ceiling', 'a19e_02_truck', 'a19e_03_battery', 'a19e_04_tower', 'a19e_05_down',
       'a19e_06_panel24', 'a19e_07_door25')

# S15, AREA03 tunnel D -> AREA08 (FIFTEENTH a03_00, SIXTEENTH a03b_00..06): the lift down, past the
# leapers round the beam to door [13], the ducts, g[3]'s Use ([22]'s script: C64 0x2A), dog tag 3
# beside it, back, the slider [29], sub 2's lift [7] to AREA08 entry 0. Tag 10 (sub 2 g[0]) is in
# a room walled off from sub 2's entry (EMCL walls z 650 / 660); tags 6, 7, 13 are not scouted.
S15 = ('a03_00_elevator', 'a03b_00_door13', 'a03b_01_duct_west', 'a03b_02_duct_east', '_a03b_item2a',
       '_a03b_tag3', 'a03b_04_back', 'a03b_05_slider', 'a03b_06_lift')


# S16, AREA08, the level-2 lab (SIXTEENTH a08_00..06): booster A at the lift's arrival (65 / 70 ->
# 95 / 40), door [17], the boxes broken ([41], then [38] / [42] / [40] / [43]), the switch [21]
# (calm), the slider [19] (calm, the gap by the bug home), sub 2's live floor crossed on the
# ceilings, sub 3's stair, door [16], the terminal [13] (flag 0x18), the recharger [8] beside it
# (4 -> 36), back through subs 3, 2, 0 to the lift (calm at the buttons): AREA03 sub 2 entry 1.
# Left out: the magazine g[3] (box [37] stands on the bug home 0x825100[9]: six bites there in a
# scout, 40 -> 100) and the hive mound (killed with two shells in a scout, but the stand cost two
# bites and its bugs stay; without it the switch is reached with no bite). The night vision g[2]
# is in a box of the same row. Melee, the pistol lock and the shotgun lock all failed on the bugs
# here (a scout: 66 swings, 30 rounds, 2 shells, no kill), and every swing invited a bite: the
# monitor only rocks and heals in this segment. The boxes' fixed owners of a08_01
# (0x7ACEB0, 0x7AD490) are the chain's own: AREA08's first load puts every sub-0 node where the
# route's did (scouted: the 001551B0 nodes and their positions match the beat's comments).
S16 = ('_a08_booster', 'a08_00_door17', '_a08_boxes', '_a08_switch', '_a08_slider', '_a08_ceiling',
       'a08_05_terminal', '_a08_recharger', '_a08_back')


# S17, AREA03 sub 2 -> sub 1 -> AREA04 sub 1 (SIXTEENTH a03c_00..01, SEVENTEENTH a03d_00..01): the
# slider [6], the corridor's curtains (found live) and door [26], the west duct, the deck's leaper
# killed with two shells, the seal [23] (D_00810844 bit 0), door [24] to AREA04 entry 2 (leapers
# answered by the shotgun at both).
S17 = ('a03c_00_slider', '_a03c_duct', '_a03d_seal', '_a03d_door24')


# S18, AREA04 sub 1 (SEVENTEENTH a04d_00..02): off the west balcony into 0x825040's polygon (flag
# 0x28, C64 0x29, CC3 0x10), the box [40] (found live) and its g[3] (item 0x1E), the slider [73],
# the north room, the socket and the lift's buttons [86] / [87] to AREA07 entry 0.
S18 = ('a04d_00_event', '_a04d_door73', 'a04d_02_lift')


# S19, AREA07, the level-1 lab (SEVENTEENTH a07b_00..07): door [35], the slider [33], the switch [28]
# (D_00810848 bit 1), back to sub 2, the side crawl (g[0], item 0x1E), sub 3: door [11], [17]'s
# script (flags 0x25 and 0x15), g[0] (CC3 0x62), the vaccine g[1] on the way out, back by the
# crawl, the bed [21] behind sub 0's slider [8] (vaccine: 100 / 0), the lift to AREA04 entry 10.
S19 = ('a07b_00_switch', 'a07b_01_sub2', 'a07b_02_duct', 'a07b_03_sub3', 'a07b_04_terminal', '_a07b_back_door11',
       '_a07_vaccine', '_a07b_duct_back', '_a07_bed', 'a07b_07_lift')


# S20, AREA04 sub 1: the north room to the hall (EIGHTEENTH a04e_00), B1 (GUIDED-8): the consoles
# [69] / [37], the lift [36], the pillar, the crate [39], the north balcony, the west balcony's
# boxes, the raised platform [68], the running jump onto door [44]'s deck, door [44]: AREA03 sub 1
# entry 0.
S20 = ('a04e_00_hall', '_b1_console69', '_b1_console37', '_b1_lift_pillar', '_b1_crate39', '_b1_boxes',
       '_b1_jump', '_b1_door44')


# S21 (part 1), AREA03 sub 1 -> sub 0 -> AREA19 entry 0 (GUIDED-9): recovery A at CP20, the passage's
# leaper met from the slope's top (one shell), the duct to dog tag 13 and out by the hatch over door
# [26]'s room, door [26], straight past the corridor's leaper and between the pods to door [25],
# sub 0's corridor and stair (dog tag 6), round the beam, the ramp, the lift's buttons [12] / [10]
# (leapers answered by the shotgun at the buttons), the slider [15]: AREA19 entry 0. Dog tag 7 is
# left for S23 (its room's leaper and the pods made every scout's visit cost 40 or more).
# S21 (part 2), AREA19 entry 0 -> the deck -> the ladder 694 -> the tower -> [53]: C64 0x24 (GUIDED-9).
S21B = ('_a19f_ladder694', '_a19f_tower53')

S21 = ('_a03e_heal', '_a03e_passage', '_a03e_tag13', '_a03e_door26', '_a03e_door25', '_a03f_sub0', '_a03f_lift')


# S22, AREA15 (GUIDED-10, FULL_RUN_PLAN 18): door [50] to sub 0 entry 0, the slider [13] to entry 1 and
# 0x824E50's script 0x829330 (flag 0x2C = 1: B2's bridge; CC3 0x15), recovery A g[2], the slider back,
# the vaccine g[4] in the south-west room, door [14] to the y-450 landing, the flight up and door [51]
# to sub 1, the south corridor's box broken (shells), the west corridor, the north corridor's two boxes
# broken (napalm), the magazines, dog tag 9, back round to door [9] (AREA19 sub 1 entry 5), the flight
# down, door [50] again, the slider, the bed [16] with the vaccine (100 / 0), door [14]: CP22 on the
# y-450 landing.
S22 = ('_a15c_door50', '_a15c_cindy', '_a15c_recA', '_a15c_vaccine', '_a15c_door14', 'a15_01_door51',
       '_a15d_items', '_a15d_door9', '_a15e_door50', '_a15e_bed', '_a15e_door14')



# S23 (part 1), AREA19 sub 1 -> sub 0 -> AREA03 (GUIDED-11, FULL_RUN_PLAN 19): the entry-10 rooms (dog
# tag 11, the entry-10 ladder to AREA13) are closed to the deck: the catwalk's railing (x 1006.2)
# stops a walk and 0015EC50 refuses the running jump on the catwalk, the walkway and the y-195
# platform (its per-area boxes, C); the sub-1 ladder at z 859.5 is closed by [34]'s key-8 cell. So
# the way to AREA13 is the plan's: door [25] to AREA03, AREA03 to door [24], AREA04's upper level by
# two running jumps, the lift [57].

def g24_door25(r):
    """The y-265 deck east to the catwalk and north to door [25] (a19e_06's walk without the panel,
    which S14 powered: D_00810854 bit 1), then a19e_07_door25: AREA03 entry 1."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(920, 967), (950, 967), (990, 967), (1017, 967), (1017, 1000), (1017, 1050), (1017, 1090),
                (1018, 1110), (1022.5, 1118)], answer=False)
    if not int(r.s.read(0x810854, 4)[0]) & 2:
        raise RuntimeError('door [25]\'s lock bit 1 is not set: ' + rc.summary(r.rows[-1]))



def g25_lift_down(r):
    """AREA03 sub 0 entry 1 (the y-80 tunnel) to the lift (a03_00_elevator's line). S21 rode the car up,
    so it stands at the top with its doors open: [11] (0x826340) is not offered (a scout's Cross was
    not taken); into the car, [9] (0x825980; (552.5, 79.5, 416.8)) facing -2.356: the ride down, room
    move to entry 2 (554, -25, 417.5). [11] is pressed only if the doorway stops the walk."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    # the tunnel runs diagonally (EMCL walls along x + z): a03f_lift's centre line reversed
    lw_walk(r, [(590, 352), (567, 375), (553, 394)], answer=False)
    with r.calm():
        try:
            rc.sixteenth_run(r, [(545.3, 407.9), (541.5, 413), (545, 420), (551, 423)], tol=0.8, limit=150)
        except TimeoutError:
            rc.a19d_go_rock(r, 545.3, 407.9, tol=0.6)
            rc.a13_settle(r, 3)
            rc.a13_face(r, 0.785, tol=0.1)
            rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
            rc.a19c_until_control(r, 1500)
            rc.sixteenth_run(r, [(541.5, 413), (545, 420), (551, 423)], tol=0.8, limit=200)
        rc.a19d_go_rock(r, 552.5, 417.5, tol=0.6)
        rc.a13_settle(r, 3)
        rc.a13_face(r, -2.356, tol=0.1)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00', tries=4)
        r.until(lambda row: row['area4'] == '03000203', 1500)
        rc.a19c_until_control(r, 1500)



def g25_door13(r):
    """AREA03 sub 0 from the lift's foot to door [13] (a03f_sub0's line reversed, with lw_walk's
    sidesteps: a03b_00's straight run stood 600 ticks at the beam's west end (264, 454) under a
    leaper and a pod, 75 -> 45); door [13] (001BC350, id 0x85) facing +z: sub 1 entry 1."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    for p in [(545, 420), (541.5, 413)]:
        try:
            lw_walk(r, [p], tol=1.5, limit=150, answer=False)
        except TimeoutError:
            pass
    lw_walk(r, [(530, 420), (510, 442), (480, 462), (440, 462), (425, 462), (372, 462), (345, 456), (300, 456),
                (262, 466), (254, 490), (256, 510), (270, 518), (300, 518), (345, 518), (370, 516), (390, 516),
                (414, 515), (428, 524), (432, 545), (432.5, 588)], answer=False)
    with r.calm():
        rc.a19d_go_rock(r, 432.5, 591.0, tol=0.6, limit=150)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, 0.0, tol=0.1)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00' or row['area4'][:4] == '0301', tries=4)
        r.until(lambda row: row['area4'][:6] == '030101', 900)
        rc.a19c_until_control(r, 1500)



class _Args:
    def __init__(self, arg=None):
        self.arg = arg


def g25_door24(r):
    """Sub 1 entry 1 (432, 25, 625.6) west of the pods: the stair 165 up, the y-45 platform, the stair 164
    to y 55, (378, 664), the passage west (a03e_passage reversed), door [24] (a03d_door24): AREA04 entry
    2 on the deck. (A scout met no creature on it; dog tag 7's room east of the stair is left: its band
    is reached only between the 0x46 box (440.8..454.1, 658.4..665.6) and the pod (456, 640.5)'s zone,
    and the walk there woke the corridor's leaper: four shells, 95 -> 45, a recovery B.)"""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(425, 648), (425, 660), (425, 690), (424, 708), (400, 708), (400, 672), (378, 664), (374, 642),
                (360, 639), (330, 639), (300, 639), (266, 639)], keep=0)
    a03d_door24(r)


def g25_jump_north(r):
    """AREA04 entry 2 (the deck, x 318..351.5, z 334..381): a run north from z 379 (tier 3 after about
    25 ticks) and Cross at z <= 336.5: 0015EC50's running jump over the 60 onto the raised platform [68]
    (S20's jump reversed; scouted: landed (326.4, 55, 274.2))."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    if r.s.read(0x8107BC, 4)[1] != 1:
        raise RuntimeError('the platform [68] is not up (flag 0x65): ' + rc.summary(r.rows[-1]))
    sc.jump_dir(r, {}, 'jump', 335.0, 379.0, math.pi, lambda row: row['pos'][2] <= 336.5, 335.0, 200.0)
    row = r.rows[-1]
    if row['pos'][1] < 50 or row['pos'][2] > 290:
        raise RuntimeError('the jump did not reach the platform: ' + rc.summary(row))


def g25_strip(r):
    """The platform north, the west balcony's two boxes broken again (AREA04 reloads them), the north
    balcony round its boxes (S20's walk reversed), the box (401.7, 157.5) at the strip's east end broken:
    (400, 165) on the strip."""
    import scouts as sc
    res = {}
    rc.use_sixteenth_sampler(r)
    sc.walk_report(r, res, 'w0', sc.G11_TO_STRIP, tol=1.0, limit=250)
    sc.break_box(r, res, 'boxes', 334.0, 232.4, 334.0, 244.0)
    sc.walk_report(r, res, 'w1', [(336, 228), (340, 214)], tol=1.0, limit=250)
    sc.break_box(r, res, 'boxes', 337.6, 201.6, 339.0, 213.0)
    sc.walk_report(r, res, 'w2', [(339, 190.5), (339, 178), (328, 175), (330, 147), (352, 150), (360, 161),
                                  (383, 162), (388, 166)], tol=1.0, limit=250)
    sc.break_box(r, res, 'boxes', 401.7, 157.5, 391.0, 166.0)
    sc.walk_report(r, res, 'w3', [(400, 165)], tol=1.0, limit=250)
    row = r.rows[-1]
    if row['pos'][1] < 54 or math.hypot(row['pos'][0] - 400, row['pos'][2] - 165) > 2.5:
        raise RuntimeError('not on the strip: ' + rc.summary(row))


def g25_machine(r):
    """The strip's east edge (x 405) to the machine in the alcove (x 423.3..456.8, z 109.8..137.8, top
    50.9): a run east, the stick toward (445, 120) from x 390, Cross at x >= 403.5 (scouted: landed
    (451.3, 50.9, 117.7)). The corridor north of the gap is a full-height wall (z 140, x 318.6..410)."""
    import scouts as sc
    res = {}
    sc.g11_gap(r, res, _Args())
    row = r.rows[-1]
    if not (49 < row['pos'][1] < 53 and 424 < row['pos'][0] < 457 and row['pos'][2] < 138):
        raise RuntimeError('not on the machine: ' + rc.summary(row))


def g25_east(r):
    """From the machine top: south between its posts (attribute 0xC, x 430.7..433.7 and 446.1..449.1, z
    134..137) from (440, 112.5), the stick turned toward (500, 158) at z 131, Cross at z >= 135.5: the
    jump passes the wall corner (470, 140) and lands on the pillar top by the east balcony (scouted:
    (489.6, 54.9, 162.0), the railing at z 166.5 held it)."""
    import scouts as sc
    res = {}
    sc.g11_gap2(r, res, _Args())
    row = r.rows[-1]
    if not (row['pos'][1] > 54 and row['pos'][0] > 470):
        raise RuntimeError('not on the east side: ' + rc.summary(row))


def g25_lift57(r):
    """The east balcony south to the lift [57] (001BD560 at (561.2, 54.9, 260); its doors are closed): the
    call button (001BC960 at (560, 69.9, 281.2)) from (555, 281.2) facing +x, into the car, the inner
    button (561.2, 69.9, 242) from (566, 244) facing -x (a04b_04): flag 0x14 is 0xFF (S09), AREA13
    entry 0."""
    rc.use_sixteenth_sampler(r)
    lw_walk(r, [(510, 162), (540, 175), (552, 200), (552, 230), (552, 260), (552, 275), (555, 281)], answer=False)

    def use_at(x, z, yaw, done, what):
        for _ in range(5):
            with r.calm():
                rc.a19d_go_rock(r, x, z, tol=0.6, limit=150)
                r.set_pad(0)
                r.step(3)
                rc.a13_face(r, yaw, tol=0.08)
                r.idle(3)
                r.press('CROSS', 2)
                for _ in range(60):
                    r.step(1)
                    if r.rows[-1]['spad'][2:4] != '00' or done():
                        break
            if r.rows[-1]['spad'][2:4] != '00' or done():
                return
        raise TimeoutError(what + ' not taken: ' + rc.summary(r.rows[-1]))

    use_at(555.0, 281.2, math.pi / 2, lambda: False, 'the call button')
    with r.calm():
        rc.a19c_until_control(r, 1500)
    lw_walk(r, [(556, 262), (566, 252), (566, 244)], answer=False)
    use_at(566.0, 244.0, -math.pi / 2, lambda: r.rows[-1]['area4'][:2] == '0d', 'the inner button')
    with r.calm():
        r.until(lambda row: row['area4'][:2] == '0d', 3000)
        rc.a19c_until_control(r, 3000)



# S23 (part 3), AREA13 (second load from the AREA04 lift) -> AREA19 entry 9. NINTH's a13_00..05 read fixed
# owner addresses of the first load; here [3] / [4]'s scenes are over and later nodes shift, so these
# helpers wait on the area bytes and the scene pad, and find the hatch [62] in the live pool.

def _g26_use(r, x, z, yaw, done, what):
    for _ in range(5):
        with r.calm():
            rc.a04_go(r, [(x, z)], tol=1.5)
            for _ in range(200):
                if r.stick_toward(x, z, 0.5) <= 0.6:
                    break
                r.step(1)
            r.set_pad(0)
            rc.a13_settle(r, 10)
            rc.a13_face(r, yaw)
            r.idle(3)
            r.press('CROSS', 2)
            for _ in range(60):
                row = r.step(1)
                if row['spad'][2:4] != '00' or done(row):
                    return
    raise TimeoutError(what + ' not taken: ' + rc.summary(r.rows[-1]))


def g26_doors(r):
    """The lift car to door [8] from its north side (entry 2; [3]'s scene is over), the button [16] facing
    -z (door [14]: entry 8 outside), outdoors to door [17] from the east (entry 4; [4]'s scene is over:
    flag 0x1A = 0xFF), NINTH a13_00..02's lines."""
    rc.use_a13_sampler(r)
    rc.a13_settle(r, 3)
    for pts, (x, z, yaw), area in ((rc.A13_CAR_TO_DOOR8, (669.7, 1215.0, math.pi), '0d0002'),
                                  ([(675, 1180), (666, 1172)], (665.7, 1170.0, math.pi), '0d0008'),
                                  (rc.A13_OUT_TO_DOOR17, (785.5, 1263.0, -math.pi / 2), '0d0004')):
        how = rc.a04_go(r, pts, limit=400)
        if how != 'ok':
            raise RuntimeError(f'{area}: walk not done ({how}): ' + rc.summary(r.rows[-1]))
        _g26_use(r, x, z, yaw, lambda row, a=area: row['area4'][:6] == a, 'the door to ' + area)
        with r.calm():
            r.until(lambda row, a=area: row['area4'][:6] == a, 1500)
            rc.a13_control(r, 12000, 60)
            rc.a13_settle(r, 10)


def g26_hatch62(r):
    """NINTH a13_04 with the hatch [62] (0x826850 near (720, 1253.7)) found live: over the grating step
    (a ledge climb facing -x), the Use facing +z with the crowbar: counter 0x61 |= 1."""
    rc.use_a13_sampler(r)
    node = find_node(r, 0x826850, 720.0, 1253.7, radius=12.0)
    how = rc.a04_go(r, [(756, 1260), (745, 1260)], limit=120)
    rc.a13_face(r, -math.pi / 2)
    rc.use_press(r, lambda row: row['m1F0'] == 8, tries=4, wait=30)
    r.until(lambda row: row['m1F0'] != 8, 300)
    rc.a13_settle(r, 10)
    if r.rows[-1]['pos'][1] < 168.0:
        raise RuntimeError(f'not on the step ({how}): ' + rc.summary(r.rows[-1]))
    rc.a04_go(r, [(738, 1260)], limit=120)
    rc.a13_settle(r, 20)
    rc.a04_go(r, [(720, 1254)], limit=150, tol=0.8)
    _g26_use(r, 720.0, 1253.7, 0.07, lambda row: r.s.read(node, 16)[5] != 0, 'the hatch [62]')
    with r.calm():
        r.until(lambda row: r.s.read(node, 16)[4] == 2, 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)
    if not r.s.read(0x810838, 4)[1] & 1:
        raise RuntimeError('counter 0x61 bit 0 not set: ' + rc.summary(r.rows[-1]))


S23A = ('a19e_s0_down694', '_g24_door25', 'a19e_07_door25')

# S23 (part 2), AREA03 sub 0 -> sub 1 -> AREA04's upper level -> the lift [57] -> AREA13 entry 0.
S23B = ('_g25_lift_down', '_g25_door13', '_g25_door24', '_g25_jump_north', '_g25_strip', '_g25_machine', '_g25_east',
        '_g25_lift57')

# S23 (part 3), AREA13 -> the hatch [62] -> AREA19 entry 9.
S23C = ('_g26_doors', '_g26_hatch62', 'a13_05_shaft')

# S23 (part 4): the duct and the [32] room (TENTH a19_00 / a19_01), then the reader [21] (GUIDED-12).

def g27_pickup_g2(r):
    """a19_01_pickup_g2 (TENTH) with its check on the pool's rise: on this second visit the shells
    go 7 -> 19, not the first visit's 0 -> 12."""
    before = shells(r)
    try:
        rc.a19_beat_pickup_g2(r)
    except RuntimeError:
        if shells(r) <= before:
            raise
    if shells(r) <= before:
        raise RuntimeError(f'g[2] not taken (shells {before} -> {shells(r)}): ' + rc.summary(r.rows[-1]))


def g27_reader21(r):
    """The ramp (z 1022..1030, x 740..755: 209 -> 220) onto the y-220 platform's west part (x 756..771,
    z 1020..1048; heightmap.py), the reader [21] (00158810 model 0x13 at (770, 235, 1044)) from (765,
    1044) facing +x with C64 0x24 held: 001576E0 (C) returns 1, then [21]'s state 2 ORs bit 0 into
    D_00810854 (00158810, C)."""
    rc.use_a19_sampler(r)
    how = rc.a04_go(r, [(725, 1038), (725, 1025), (752, 1025), (760, 1026), (765, 1044)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the reader platform not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    for _ in range(4):
        _g26_use(r, 765.0, 1044.0, math.pi / 2,
                 lambda row: not rc.in_control(row) or int(row['l854'], 16) & 1, 'the reader [21]')
        with r.calm():
            for _ in range(600):
                row = r.step(1)
                if int(row['l854'], 16) & 1:
                    break
            rc.a13_control(r, 1500, 30)
            rc.a13_settle(r, 10)
        if int(r.rows[-1]['l854'], 16) & 1:
            return
    raise RuntimeError('D_00810854 bit 0 not set: ' + rc.summary(r.rows[-1]))


def g27_door22(r):
    """Door [22] (001BB860 model 0x16 at (771.5, 220, 1035.8), room move e6 / e5; the doorway z
    1030..1038 at x 772) from (767, 1034.5) facing +x; then east along the y-220 corridor."""
    rc.use_a19_sampler(r)
    e0 = r.rows[-1]['area4'][:6]
    rc.a04_go(r, [(765, 1034.5)], tol=1.0, limit=150)
    _g26_use(r, 767.0, 1034.5, math.pi / 2, lambda row: row['spad'][2:4] != '00' or row['area4'][:6] != e0,
             'door [22]')
    with r.calm():
        rc.a13_control(r, 3000, 30)
        rc.a13_settle(r, 10)


def g27_creature(r):
    """The creature (0012E3A0, 180 HP here) on the battery floor (y 210) is woken by a step onto the
    floor (x 846 at z 1003; from the ramp's foot it stayed); back up the ramp (x 832..838) to (835,
    1019) facing -z, then shotgun_near (face it, R1 30 ticks, Square) while it is inside 40 on
    any level within 12: a scout killed it with 9 shells (5 hit: 42 under 20, 35 under 50; 001B41F0
    refuses only a model-1 creature with +0xD == 3, this one has 0x81) for one bite (-28) and two
    spits (+25 infection each). Standing on the floor instead cost 28..39 a bite and two scouts died."""
    rc.use_a19_sampler(r)
    how = rc.a04_go(r, [(830, 1033), (835, 1022), (835, 1003), (846, 1003)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the floor not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a04_go(r, [(835, 1003), (835, 1019)], tol=1.0, limit=300)
    with r.calm():
        rc.a13_face(r, math.pi)
    for _ in range(3000):
        sn = r.monitor.read()
        c = [(math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), hp) for s_, b, hp, p in sn.actors if b == 0x12E3A0]
        if not c or min(c)[1] <= 0:
            return
        if shells(r) <= 2:
            break
        if min(c)[0] < 40.0 and shotgun_near(r, {0x12E3A0}, radius=40.0, keep=2, per=1, dy=12.0):
            continue
        r.set_pad(0)
        r.step(1)
    raise RuntimeError('the creature is not dead: ' + rc.summary(r.rows[-1]))


def g28_creature_peek(r, hx: float = 816.0, pz: float = 1021.0, wait: int = 60):
    """The creature by peeks (GUIDED-12; g27's ramp stand cost +60 infection: two spits at 28..32 units
    from the corridor, and the chain then reached 100 in S24's scouts): wake it from (846, 1003), hide
    in the y-220 corridor at (hx, 1033), where the ramp's walls (x 828..831 and 840) leave it no sight
    line; while it stands inside 45 of the ramp top, step to (835, pz), face it, R1 30 ticks, Square,
    and back. A scout: five shells, five hits (180 -> 0), no spit (infection stays), two bites at 15..22
    units during the peeks and one on the wake walk."""
    rc.use_a19_sampler(r)
    how = rc.a04_go(r, [(830, 1033), (835, 1022), (835, 1003), (846, 1003)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the floor not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a04_go(r, [(835, 1003), (835, 1022), (830, 1033), (hx, 1033)], tol=1.0, limit=300)
    for _ in range(30):
        sn = r.monitor.read()
        c = [(hp, p) for s_, b, hp, p in sn.actors if b == 0x12E3A0]
        if not c or c[0][0] <= 0:
            return
        if shells(r) <= 2:
            break
        if math.hypot(c[0][1][0] - 835, c[0][1][2] - pz) > 45:
            r.idle(wait)
            continue
        rc.a04_go(r, [(830, 1033), (835, pz)], tol=1.0, limit=200)
        sn = r.monitor.read()
        c = [p for s_, b, hp, p in sn.actors if b == 0x12E3A0]
        if c:
            p = c[0]
            with r.calm():
                rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.25, limit=20)
                r.set_pad(rc.PAD['R1'])
                r.step(30)
                r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                r.step(20)
                r.set_pad(0)
            r.monitor.log('shotgun', slot=-1, hp=next((a[2] for a in r.monitor.read().actors if a[1] == 0x12E3A0), None))
        rc.a04_go(r, [(830, 1033), (hx, 1033)], tol=1.0, limit=200)
        r.idle(wait)
    raise RuntimeError('the creature is not dead: ' + rc.summary(r.rows[-1]))


def g27_take(r, x: float, z: float, yaw: float, item: int, what: str) -> None:
    """A pickup on the battery floor: the press calm (a13c_take's), the item page closed calm (the
    world waits), then control back with the monitor on: a scout's flyer hold (action 0x3C) right
    after g[3]'s page ran 600 ticks under a13_take's calm (-30, infection 60 -> 100)."""
    before = c64(r, item)
    with r.calm():
        rc.a13c_take(r, x, z, yaw)
        r.until(lambda row: row['ui'][2:4] == '03' or rc.in_control(row), 900)
        if row_ui(r) == '03':
            r.idle(90)
            r.press('TRIANGLE', 2)
            r.until(lambda row: row['ui'][2:4] != '03', 900)
    n = 0
    for _ in range(1500):
        row = r.step(1)
        n = n + 1 if rc.in_control(row) else 0
        if n >= 20:
            break
    if c64(r, item) <= before:
        raise RuntimeError(f'{what} not taken: ' + rc.summary(r.rows[-1]))


def row_ui(r) -> str:
    return r.rows[-1]['ui'][2:4]


def g27_items(r):
    """Missile launcher B g[3] (C64 0x0D, (850, 210, 1013.4)) from (850, 1007) facing +z, battery 24
    g[4] (C64 0x1D, (877.2, 210, 976), at the 0x51 fence's line) from (877.2, 985) facing -z."""
    rc.use_a19_sampler(r)
    how = rc.a04_go(r, [(835, 1022), (835, 1000), (846, 1000)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the floor not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    g27_take(r, 850.0, 1007.0, 0.0, 0x0D, 'missile launcher B g[3]')
    rc.a04_go(r, [(865, 995), (877.2, 986)], tol=1.0, limit=300)
    g27_take(r, 877.2, 985.0, math.pi, 0x1D, 'battery 24 g[4]')


S23D = ('a19_00_duct', '_g27_pickup_g2', '_g27_reader21', '_g27_door22', '_g27_creature', '_g27_items')
S23E = ('_g27_reader21', '_g27_door22')
S23D2 = ('a19_00_duct', '_g27_pickup_g2', '_g27_reader21', '_g27_door22', '_g28_creature_peek', '_g27_items')


# S24, back to AREA04 (GUIDED-12): the battery floor -> door [22] from the east (room move to entry 5) -> the
# ramp down -> the duct back (TENTH a19_02) -> the ladder up (a13b_00) -> AREA13 entry 6.

def g28_door22_back(r):
    """The floor west, the ramp (x 832..838) up, the y-220 corridor west, door [22] from (776, 1034.5)
    facing -x (room move: entry 5), then down the ramp (z 1022..1030) into the room behind door [32]
    to the duct exit's approach (a19_02's first point)."""
    rc.use_a19_sampler(r)
    how = rc.a04_go(r, [(846, 1000), (835, 1000), (835, 1022), (830, 1033), (785, 1034.5)], tol=1.0, limit=400)
    if how != 'ok':
        raise RuntimeError('door [22] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    e0 = r.rows[-1]['area4'][:6]
    _g26_use(r, 776.0, 1034.5, -math.pi / 2, lambda row: row['spad'][2:4] != '00' or row['area4'][:6] != e0,
             'door [22] from the east')
    with r.calm():
        rc.a13_control(r, 3000, 30)
        rc.a13_settle(r, 10)
    how = rc.a04_go(r, [(765, 1034), (760, 1026), (752, 1025), (725, 1025), (725, 1038), (735, 1060)], tol=1.0,
                    limit=300)
    if how != 'ok':
        raise RuntimeError('the room not reached (' + how + '): ' + rc.summary(r.rows[-1]))


BUG = 0x12A5D0


def g28_bugs(r, radius: float = 16.0, quiet: int = 90, limit: int = 900) -> None:
    """The room's two bugs (0012A5D0, 15 HP) came onto the platform west of door [22]: stand in the
    doorway and shoot each that comes inside `radius` on this level (one shell kills: 42 > 15); the
    monitor's melee there let two bites through (+20 infection, scout) and infection is the run's
    limit here (77 / 70 after the creature)."""
    calm, tries = 0, {}
    for _ in range(limit):
        sn = r.monitor.read()
        near = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, p) for s_, b, hp, p in sn.actors
                      if b == BUG and hp > 0 and abs(p[1] - sn.pos[1]) < 8.0)
        if near and near[0][0] < radius and tries.get(near[0][1], 0) < 3:
            d, slot, p = near[0]
            tries[slot] = tries.get(slot, 0) + 1
            with r.calm():
                if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                    rc.a19d_rock(r, 200)
                rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.25, limit=20)
            r.monitor.shoot(r, slot, BUG, reach=radius / 2.0, limit=6)
            r.step(1)
            calm = 0
            continue
        r.set_pad(0)
        r.step(1)
        calm = calm + 1 if nearest_bug(r) > radius + 10 else 0
        if calm >= quiet:
            return


def g28_duct_back(r):
    """a19_02_duct_back, its approach repeated when a press is not taken (a bug's grab moved a scout
    out of the exit square, z 1064..1072)."""
    for n in range(3):
        try:
            rc.a19_beat_duct_back(r)
            return
        except TimeoutError:
            if n == 2 or r.rows[-1]['m1F0'] in (0x2C, 0x2D):
                raise
            with r.calm():
                rc.a13_settle(r, 10)


S24A = ('_g28_door22_back', '_g28_duct_back', 'a13b_00_ladder_up')


# AREA13 again (TENTH a13b_01..05) with the live owners: in this chain's load the button / lift nodes sit
# 0x2F0 * n away from A13B_OWNERS (door [8] 0x7AA880, lift [10] 0x7AAE60, buttons [12] 0x7AB440, [13]
# 0x7AB730, [15] 0x7ABD10: scout 2026-11-16), so these beats wait on the area bytes and read the lift and
# its buttons found by behaviour and position.

def g28_button15(r):
    """a13b_02's walk outside to door [14], its button [15] facing +z: entry 3."""
    rc.use_a13b_sampler(r)
    how = rc.a04_go(r, rc.A13B_OUT_TO_DOOR14, limit=300)
    if how != 'ok':
        raise RuntimeError('door [14] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    _g26_use(r, 665.7, 1151.5, 0.0, lambda row: row['area4'][:6] == '0d0003', 'the button [15]')
    with r.calm():
        r.until(lambda row: row['area4'][:6] == '0d0003', 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)


def g28_lift10(r):
    """a13b_04 / a13b_05 with the live lift [10] (001BD560 near (644.6, 1258.1)) and its buttons [12]
    (001BC960 at (647.7, 1238.9), outer) and [13] ((644.7, 1276.1), inner): the call facing -x, the
    lift's +0x0B 0 -> 2 -> 3, into the car, the inner button facing +x: AREA04 entry 7."""
    rc.use_a13b_sampler(r)
    lift = find_node(r, 0x1BD560, 644.6, 1258.1, radius=8.0)
    outer = find_node(r, 0x1BC960, 647.7, 1238.9, radius=3.0)
    inner = find_node(r, 0x1BC960, 644.7, 1276.1, radius=3.0)
    how = rc.a04_go(r, [(672, 1224), (680, 1228), (680, 1250), (660, 1250), (653, 1243)], limit=200)
    if how != 'ok':
        raise RuntimeError('button [12] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a13_settle(r, 5)
        rc.a13_face(r, -math.pi / 2)
        rc.a19_press_until(r, lambda row: r.s.read(outer, 16)[5] != 0 or not rc.in_control(row))
        r.until(lambda row: rc.in_control(row), 600)
    # away from the generator pad (662.5, 1233.5) while the car comes: a scout that waited at the button
    # took two bites from its bugs (+20 infection)
    rc.a04_go(r, [(660, 1250), (680, 1252)], limit=200)
    for _ in range(1500):
        if r.s.read(lift, 16)[11] == 3 and rc.in_control(r.rows[-1]):
            break
        r.set_pad(0)
        r.step(1)
    how = rc.a04_go(r, [(656, 1252), (650, 1258), (638, 1260), (638, 1272)], limit=200)
    if how != 'ok':
        raise RuntimeError('the car not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a13_use(r, 639.7, 1276.1, math.pi / 2, lambda row: r.s.read(inner, 16)[5] != 0 or not rc.in_control(row))
        r.until(lambda row: row['area4'][:2] == '04', 6000)
        rc.a19c_until_control(r, 6000)
        rc.a13_settle(r, 10)


S24B = ('a13b_01_door17', '_g28_button15', 'a13b_03_door8', '_g28_lift10')


def g28_hall(r):
    """AREA04 sub 1 entry 7 (the east balcony, y 55) down to the hall floor (y 15) and the slider [41]:
    south along the balcony to z 340, west over its edge at x 533 (the railing there is attribute 0x50,
    which did not collide in AREA04; a 0x3 face x 532 below it), the floor west to a04e_01's last points,
    the slider [41] (440, 374.5) facing +z: AREA02 entry 4."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(552, 250), (545, 300), (545, 340)], tol=2.0, limit=300)
    rc.sixteenth_run(r, [(515, 344)], tol=2.0, limit=300, soft=True)
    r.set_pad(0)
    with r.calm():
        rc.a19c_until_control(r, 600, need=10)
    if r.rows[-1]['pos'][1] > 30:
        raise RuntimeError('not down on the hall floor: ' + rc.summary(r.rows[-1]))
    rc.sixteenth_run(r, [(480, 360), (450, 366), (440, 368)], tol=2.0, limit=300)
    rc.l18_door(r, 440, 374.5, 0.0, '02')


S24C = ('_g28_hall',)


def g29_door43(r):
    """AREA04 sub 1 entry 7 south along the east balcony (x 536..552) to door [43] (001BC350 at (540.5,
    54.9, 410), AREA22 entry 0): the hall floor is closed from here (the balcony's railing x 533.5
    stopped a walk at x 538; the conveyor holds two hive mounds), so S24 goes by AREA22 (S07's
    a22_00..02) to AREA01 entry 6, as S32 will."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(552, 250), (545, 300), (545, 380), (541, 398)], tol=2.0, limit=300)
    rc.l18_door(r, 540.5, 403.5, 0.0, '16')


def g29_door8(r):
    """a22_02_progression_exit with its check for this AREA01 load: door [8] gives AREA01 sub 1 entry 6
    (119, 60, -349.1), not S07's sub 0."""
    rc.use_a22_sampler(r)
    rc.next_long_frames(r)
    rc.a04_use(r, 120.0, 84.0, math.pi, rc.a04_program)
    r.until(lambda row: row['area4'][:2] == '01', 2500)
    rc.next_control_kept(r, 12000, 60)
    rc.settle(r, 30)
    if r.rows[-1]['area4'][:2] != '01' or r.rows[-1]['area4'][4:6] != '06':
        raise RuntimeError('not at AREA01 entry 6: ' + rc.summary(r.rows[-1]))


S24D = ('_g29_door43', 'a22_00_door7', 'a22_01_corridor', '_g29_door8')


# S25 (1), GUIDED-13: AREA01 sub 1's upper floor has no way down (railings on both sides of the
# catwalk, EMCL), so the run goes back through AREA22 to AREA04's upper level, whose pillar ledge
# (x 499.5..530, z 168..195.5, y 55) has no railing on its west and south edges: a 40-unit drop
# to the hall floor (y 15), then the slider [41] -> AREA02 sub 2 -> AREA01 sub 1 entry 3. On the
# way, AREA22's reader [9] takes the Alpha card (C64 0x23, held since S09) and opens door [10]
# (bit 3): booster B g[0] and the shells g[4], g[5] in the room behind it.

def g31_door14(r):
    """AREA01 sub 1 door [14] (the slider at (120, 60, -318.8), a01u_s1's Use point (120, -324)
    facing +z): AREA22 entry 5 (120, 158.5, 104.6)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.l18_door(r, 120.0, -324.0, 0.0, '16')


def g31_ladder(r):
    """AREA22 entry 5 north up the south arm (a22_s1's line, its first point dropped) to the ladder
    (attribute 0x32, the wall z 239 at x 111.5..118.5), up to the landing (y 239)."""
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, [(128, 125), (118, 150), (118, 176), (125, 190), (125, 215), (115, 230)], limit=400)
    if how != 'ok':
        raise RuntimeError('the ladder foot not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.approach(r, 115.0, 234.5)
        rc.face(r, 0.0)
        rc.ladder(r)
        rc.settle(r, 10)
    if abs(r.rows[-1]['pos'][1] - 239.0) > 0.5:
        raise RuntimeError('not on the landing: ' + rc.summary(r.rows[-1]))


def g31_reader9(r):
    """The reader [9] (00158810 model 0x12 at (105.5, 254, 280)) from (105.5, 274.5) facing +z with
    C64 0x23 held: 001576E0 (C) takes it and 001580C0 ORs bit 3 into D_00810857 (SIXTH 2.2)."""
    rc.use_sixteenth_sampler(r)
    rc.a04_go(r, [(106, 262), (105.5, 272)], tol=1.0, limit=200)
    bit = lambda: r.s.read(0x810854, 4)[3] & 8
    for _ in range(4):
        _g26_use(r, 105.5, 274.5, 0.0, lambda row: not rc.in_control(row) or bit(), 'the reader [9]')
        with r.calm():
            for _ in range(600):
                r.step(1)
                if bit():
                    break
            rc.a13_control(r, 1500, 30)
            rc.a13_settle(r, 10)
        if bit():
            return
    raise RuntimeError('D_00810857 bit 3 not set: ' + rc.summary(r.rows[-1]))


def g31_door10(r):
    """Door [10] (001BB860 model 0x16 at (115, 239, 281.5), room move id 3, lock bit 3) from (115,
    276) facing +z (a22_s2's Use point): the room behind it (x 95..135, z 283.5..323)."""
    rc.use_sixteenth_sampler(r)
    e0 = r.rows[-1]['area4'][:6]
    rc.a04_go(r, [(112, 274)], tol=1.0, limit=150)
    _g26_use(r, 115.0, 276.0, 0.0, lambda row: row['area4'][:6] != e0, 'door [10]')
    with r.calm():
        rc.a13_control(r, 3000, 30)
        rc.a13_settle(r, 10)
    if r.rows[-1]['pos'][2] < 283:
        raise RuntimeError('not behind door [10]: ' + rc.summary(r.rows[-1]))


def g31_items(r):
    """The room behind door [10]: booster B g[0] (00219550, C64 0x22, (132.7, 239.1, 286.6)) kept
    for later (its page closed with Triangle), the shells g[5] (100.7, 247.8, 297.7) and g[4] (99.8,
    247.9, 301.4) (0015AFA0, C64 0x11) on the west shelf."""
    rc.use_sixteenth_sampler(r)
    a13_take(r, 128.5, 289.5, math.atan2(132.7 - 128.5, 286.6 - 289.5), 'booster B g[0]')
    if c64(r, 0x22) == 0:
        raise RuntimeError('booster B not held: ' + rc.summary(r.rows[-1]))
    for x, z, what in ((100.7, 297.7, 'shells g[5]'), (99.8, 301.4, 'shells g[4]')):
        before = shells(r)
        a13_take(r, 105.0, z, -math.pi / 2, what, require=False)
        if shells(r) <= before:
            raise RuntimeError(f'{what} not taken (shells {before} -> {shells(r)}): ' + rc.summary(r.rows[-1]))


def g31_back(r):
    """Door [10] from the room (115, 287) facing -z: entry 3 on the landing; the ladder down from its
    top floor (115, 243) facing -z (a13d_ladder_down); a22b_00's corridor east to door [7] from the
    south (entry 2), a22b_01's north arm to door [6] (339.7, 505) facing +z: AREA04 sub 1 entry 1."""
    rc.use_sixteenth_sampler(r)
    e0 = r.rows[-1]['area4'][:6]
    rc.a04_go(r, [(115, 289)], tol=1.0, limit=150)
    _g26_use(r, 115.0, 287.0, math.pi, lambda row: row['area4'][:6] != e0, 'door [10] back')
    with r.calm():
        rc.a13_control(r, 3000, 30)
        rc.a13_settle(r, 10)
    rc.a04_go(r, [(115, 262), (115, 245)], tol=1.0, limit=200)
    with r.calm():
        rc.approach(r, 115.0, 243.0)
        rc.a13d_ladder_down(r, math.pi)
    if r.rows[-1]['pos'][1] > 160:
        raise RuntimeError('not down the ladder: ' + rc.summary(r.rows[-1]))
    how = rc.a04_go(r, [(125, 222)] + rc.A22B_CORRIDOR_EAST, limit=600)
    if how != 'ok':
        raise RuntimeError('the corridor not crossed (' + how + '): ' + rc.summary(r.rows[-1]))
    _g26_use(r, 335.1, 355.5, 0.0, lambda row: row['area4'][:6] == '160002', 'door [7]')
    with r.calm():
        r.until(lambda row: row['area4'][:6] == '160002', 1500)
        rc.a13_control(r, 3000, 30)
        rc.a13_settle(r, 10)
    how = rc.a04_go(r, [(334, 415), (341, 435), (341, 470), (338, 498)], limit=400)
    if how != 'ok':
        raise RuntimeError('door [6] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    _g26_use(r, 339.7, 505.0, 0.0, lambda row: row['area4'][:2] == '04', 'door [6]')
    with r.calm():
        r.until(lambda row: row['area4'][:2] == '04', 2500)
        rc.next_control_kept(r, 12000, 60)
        rc.settle(r, 30)
    if r.rows[-1]['area4'][:6] != '040101':
        raise RuntimeError('not at AREA04 sub 1 entry 1: ' + rc.summary(r.rows[-1]))


def g32_conveyor(r):
    """AREA04 sub 1 entry 1 north along the east balcony, west through the railing's opening (x 500,
    z 250..270: the 0x50 railing x 503.5 stops at z 250 and starts at 270) onto the conveyor's top
    (0x4 floor x 430..500, z 249.5..270.5, y 18.9 at its west end .. 53.9), down it to x 488, then
    south off its edge where neither the floor-level fence (0x50, z 274.6, x 429.9..481.1, top
    40.5) nor the corner box (x 494.8..501.1, top 49.9) stands: a drop of about 33 to the hall
    floor south of the conveyor, away from the gunner (00147390 at (441, 184)) and the leaper
    north of it; then round the generator pad (443.6, 326.8) to the slider [41] (440, 374.5)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    how = rc.a04_go(r, [(545, 360), (545, 300), (530, 262), (505, 261), (499, 261)], tol=1.5, limit=400)
    if how != 'ok':
        raise RuntimeError('the conveyor not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    for _ in range(300):                        # the belt carries the player west: full stick south-west
        row = r.rows[-1]
        if row['pos'][2] > 276 or row['m1F0'] == 0x0B:
            break
        r.stick_toward(489.0, 292.0, 1.0)
        r.step(1)
    with r.calm():
        r.set_pad(0)
        for _ in range(300):
            row = r.step(1)
            if row['pos'][1] < 16 and rc.in_control(row):
                break
        rc.a13_settle(r, 5)
    if r.rows[-1]['pos'][1] > 20 or r.rows[-1]['pos'][2] < 276:
        raise RuntimeError('not down south of the conveyor: ' + rc.summary(r.rows[-1]))
    how = rc.a04_go(r, [(502, 297), (499, 308), (495, 322), (493, 341), (465, 345), (455, 360), (440, 370)], tol=1.5, limit=400)
    if how != 'ok':
        raise RuntimeError('the slider [41] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.l18_door(r, 440, 374.5, 0.0, '02')


def g33_seal(r):
    """a02c_00_seal without its opening heal (sixteenth_heal_30 would take booster B, the only
    healing item held): AREA02 sub 2 entry 4, the channel's north side, the corridor, the seal
    [21] by the light melee (D_00810843 bit 0, D_00810842 bit 1); skipped when bit 0 is set."""
    rc.use_sixteenth_sampler(r, owners=rc.A02C_OWNERS)
    rc.next_long_frames(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(445, 62), (450, 40), (452, 22), (420, 10), (330, -8), (300, -18), (275, -23), (250, -23),
                         (215, -12), (196, -3), (175, 0), (130, 4), (75, -10),
                         (40, -40), (15, -60), (12, -85), (9, -108), (5, -140), (-10, -175), (-28, -179)],
                     tol=2.0, limit=400)
    r.monitor.log('at_seal', f=r.rows[-1]['f'])
    if rc.l18_lock(r.rows[-1], 3) & 1:
        return
    rc.a04_go(r, [(-33.8, -183.2)], tol=1.0, limit=200)
    r.set_pad(0)
    r.step(2)
    r.monitor.log('seal_stand', f=r.rows[-1]['f'], pos=[round(v, 1) for v in r.rows[-1]['pos']])
    px, _py, pz = r.rows[-1]['pos']
    with r.calm():
        rc.a13_face(r, math.atan2(-38.6 - px, -187.2 - pz), tol=0.12)
        r.monitor.log('seal_face', f=r.rows[-1]['f'])
        rc.l18_melee_until(r, lambda row: rc.l18_lock(row, 3) & 1)
        r.monitor.log('seal', f=r.rows[-1]['f'])
        r.step(10)


def g33_door22(r):
    """Door [22] (001BC350 model 0x15, D_00810843 bit 0) right after the seal, calm, before the
    corridor's bugs arrive (a04_use shakes a grab off and presses again): AREA01 sub 1 entry 3."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        for _ in range(8):
            rc.a04_shake(r)
            rc.a04_go(r, [(-30.5, -181.5)], tol=0.8, limit=120)
            r.set_pad(0)
            rc.a13_face(r, math.pi, tol=0.15, limit=30)
            r.press('CROSS', 2)
            for _ in range(40):
                row = r.step(1)
                if rc.a04_program(row) and row['m1F0'] not in rc.A04_GRABS:
                    break
            if rc.a04_program(r.rows[-1]):
                break
        r.until(lambda row: row['area4'][:2] == '01', 3000)
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 5)


def g34_bridge(r):
    """AREA01 sub 1 entry 3 (-25, 0, -210) south along x 0 over the drawbridge (0x8261A0 halves [42]
    (0, 3, -315) and [41] (0, 3, -525); 0x826200 (C) lays them flat at the area's load once flag
    0x2C is set: B2) into the train room, a01r_01's quad (its event is over: flag 7 = 0xFF)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    how = rc.a04_go(r, [(0, -230), (0, -300), (0, -340), (0, -380), (0, -420), (0, -470), (0, -520), (0, -560),
                        (20, -590)], tol=2.0, limit=400)
    row = r.rows[-1]
    if how != 'ok' or row['pos'][1] < -5:
        raise RuntimeError('the bridge not crossed (' + how + '): ' + rc.summary(row))


GUNNER = 0x147390


def g34_gunner(r, radius: float = 32.0):
    """The tunnel's gunner (00147390, 180 HP; it stands in the way at about (-11, -5, -840) and hit
    -10 from 23): the shotgun from where the tunnel mouth's walk stops (face it, R1 30 ticks, Square:
    shotgun_near) until it is dead or the shells are down to 4."""
    for _ in range(12):
        sn = r.monitor.read()
        g = [(math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), hp) for s_, b, hp, p in sn.actors if b == GUNNER and hp > 0]
        if not g or min(g)[0] > 60 or shells(r) <= 4:
            return
        if min(g)[0] > 18.0:
            p = [p for s_, b, hp, p in sn.actors if b == GUNNER and hp > 0][0]
            rc.a04_go(r, [(p[0], p[2])], tol=16.0, limit=120)
            continue
        shotgun_near(r, {GUNNER}, radius=radius, keep=4, per=8, dy=10.0)


def g34_tunnel(r):
    """The train room's crate stack from the north (a01_crate_crossing: the ledge grab facing -z at
    (15.4, -706.4), the pull-up, the drop south), the tunnel to the shaft landing (a01_06's paths),
    door [9] (sub 0's shaft door [12]'s place) facing -z: AREA00 entry 0 (sub 2 since S13)."""
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, [(20, -617), (30, -650), (33, -668), (33, -692), (18, -697)], tol=1.2, limit=400)
    if how != 'ok':
        raise RuntimeError('the crate stack not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.approach(r, 15.4, -706.4)
        rc.face(r, math.pi)
        rc.use_press(r, lambda row: row['m1F0'] == 8)
        r.until(lambda row: row['m1F0'] == 0x10, 120)
        for _ in range(200):
            r.stick_toward(15.4, -740.0)
            row = r.step(1)
            if row['m1F0'] not in (8, 0x10, 0x11) and row['pos'][1] > 20:
                break
        for _ in range(300):
            r.stick_toward(16.5, -745.0)
            row = r.step(1)
            if row['pos'][1] < 1.5 and row['m1F0'] not in (0x0B, 0x0F) and row['pos'][2] < -735:
                break
        r.set_pad(0)
        rc.settle(r, 10)
    if r.rows[-1]['pos'][2] > -730:
        raise RuntimeError('not south of the crate stack: ' + rc.summary(r.rows[-1]))
    # a crate (001551B0 at (23, 0, -772.7)) stands in a01_06's line south of the stack: round it west
    # the tunnel's gunner (00147390, 180 HP) stands at about (-11, -5, -840): a shotgun fight cost 80
    # health for 7 shells (scout g13_o), so the walk runs past it down the tunnel's east side (x 14)
    # a second gunner waits near the landing's ramp at about (-21, -60, -1181) (it hit -18 / +35
    # infection at 15): the walk keeps east (x 15..18) to z -1212, then west along the ramp's foot
    how = rc.a04_go(r, [(8, -764), (-5, -785), (8, -800), (14, -828), (14, -870), (12, -905), (15, -965),
                        (7, -975), (3, -988), (5, -1060), (12, -1150), (18, -1178), (15, -1212), (-30, -1214),
                        (-40.5, -1218), (-40.5, -1255), (-40.5, -1271.5)], tol=1.5, limit=500)
    if how != 'ok':
        raise RuntimeError('the shaft landing not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.approach(r, -40.5, -1271.5)
        rc.face(r, math.pi)
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['area4'][:2] == '00', 3000)
        rc.next_control_kept(r, 12000, 60)
        rc.settle(r, 30)
    if r.rows[-1]['area4'][:2] != '00':
        raise RuntimeError('not in AREA00: ' + rc.summary(r.rows[-1]))
# ---- S26: AREA00 sub 2, B3 and the Section A boss (GUIDED-14 / GUIDED-15, FULL_RUN_PLAN 22, 23) ----

def g35_strip(r):
    """CP30 (AREA00 sub 2 entry 0) east off the arrival corridor (the drop by the pad and the pod), south
    over the east floor (scouts.G14_EAST2), a ledge grab onto the strip's east face (the 0x3 lip 1763, x
    -20, top -44) from (-17.5, -1565) facing -x, then recovery A g[5] (C64 0x1E) from (-39, -1602.5)
    facing -z, spent at once (+30) when health is 70 or less."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    for p in sc.G14_EAST2:
        how = rc.a04_go(r, [p], tol=1.5, limit=400)
        if how != 'ok':
            raise RuntimeError(f'the east floor: {p} {how}: ' + rc.summary(r.rows[-1]))
    with r.calm():
        sc.climb_at(r, -17.5, -1565.0, -math.pi / 2, push=30, presses=3)
    if r.rows[-1]['pos'][1] < -46:
        raise RuntimeError('not on the strip: ' + rc.summary(r.rows[-1]))
    how = rc.a04_go(r, [(-35.0, -1575.0), (-38.0, -1598.0)], tol=1.5, limit=300)
    take_item(r, -39.0, -1602.5, math.pi, 'recovery A g[5]', require=True)
    if r.monitor.read().hp <= 70:
        with r.calm():
            use_healing(r, 0x1E)


def g35_quad(r):
    """From recovery A's spot west into [30]'s quad (x -60..-48, z -1622..-1581; RAM 0x82B740) by the gap
    between the strip's curbs: the trigger script 0x82ABC0 (about 760 ticks) puts the player at (-94,
    -59, -1543), D_00810803 = 3; control."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        for p in [(-43.0, -1598.0), (-54.0, -1600.0)]:
            for _ in range(300):
                if r.s.read(0x810800, 4)[3]:
                    break
                r.stick_toward(p[0], p[1], 1.0)
                r.step(1)
                q = r.rows[-1]['pos']
                if math.hypot(q[0] - p[0], q[2] - p[1]) < 1.5:
                    break
        r.set_pad(0)
        for _ in range(3000):
            if rc.in_control(r.rows[-1]) and r.s.read(0x810800, 4)[3] == 3:
                break
            r.step(1)
    if r.s.read(0x810800, 4)[3] != 3:
        raise RuntimeError('the fight did not start: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g35_strip': lambda r: g35_strip(r), '_g35_quad': lambda r: g35_quad(r)})


def s26a_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '00' and rc.in_control(row) and r.s.read(0x810800, 4)[3] == 3
    return ok, 'AREA00 sub 2: the fight started, control at (-94, -59, -1543)' if ok else \
        'the fight not started: ' + rc.summary(row)


S26A = ('_g35_strip', '_g35_quad')


# The fight (FULL_RUN_PLAN 23): R2 shotgun shells at bone 28's x5 quad from (-117, -1592), 17.8 from the
# creature's centre: inside 25 it only gasses (+16 infection, no health) until infection reaches 100.
# Decisions found by scouts.g15_search (checkpoints) and replayed without them by scouts.g15_plan:
# six x5 shells (210 each under 20), booster B at infection 92.
G36_PLAN = [0, 0, 5, 0, 0, 0]


def g36_fight(r):
    """The Section A boss (0014D260, 1200 HP): scouts.g15_battle with G36_PLAN; then the death event's
    control."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    out = sc.g15_battle(r, plan=G36_PLAN, x=-117.0, z=-1592.0, tol=0.05, ticks=6000)
    if out['boss_hp'] > 0:
        raise RuntimeError(f"the creature lives: {out['boss_hp']} after {out['shots']}")
    with r.calm():
        r.set_pad(0)
        for _ in range(6000):
            row = r.step(1)
            if rc.in_control(row) and row['m1F0'] == 0:
                break
        rc.settle(r, 30)


EXTRA_BEATS.update({'_g36_fight': lambda r: g36_fight(r)})


def s26b_done(seg, r, s):
    row = r.rows[-1]
    import scouts as sc
    ok = row['area'][:2] == '00' and rc.in_control(row) and sc.g14_boss(r) is None
    return ok, 'AREA00 sub 2: the Section A boss dead, control' if ok else \
        'the boss not done: ' + rc.summary(row)


S26B = ('_g36_fight',)


def g37_reader(r):
    """From the boss's death (-63, -60, -1594): west by the arena's north side (the pods (-108.6, -1513)
    and (-125.5, -1541.1) hit -5 each in passing) into the north-west corridor, the reader [19] with C64
    0x24 from (-178.5, -1499.1) facing -x (k00_beat_reader's Use): D_00810841 bit 4."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    how = rc.a04_go(r, [(-95.0, -1530.0), (-110.0, -1508.0), (-132.0, -1507.0), (-150.0, -1505.0), (-174.0, -1499.0)],
                    tol=2.0, limit=400)
    if how != 'ok':
        raise RuntimeError('the corridor not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.l18_use(r, -178.5, -1499.1, -math.pi / 2, lambda row: row["spad"][2:4] != "00")
        r.until(lambda row: rc.l18_lock(row, 1) & 0x10, 1500)
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 5)
    sc.g15_bugs(r, 500)


def g37_item26(r):
    """The slider [20] (-185.7, -60, -1492.2) from (-181.5, -1492.2) facing -x: the room x -228.8..-188.5
    (area4 0002 0B); item 0x26 g[3] on the counter (x -226..-212, z -1481..-1474, top -49) from (-212.7,
    -1485.2) facing +z (the Use reaches it there; from x -213.9 it did not)."""
    with r.calm():
        rc.l18_use(r, -181.5, -1492.2, -math.pi / 2, lambda row: row["spad"][2:4] != "00")
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 5)
    rc.a04_go(r, [(-192.0, -1492.0), (-205.0, -1487.0)], tol=1.5, limit=300)
    take_item(r, -212.7, -1485.2, 0.0, 'item 0x26 g[3]', require=True)
    if not r.s.read(0x810C64, 0x40)[0x26]:
        raise RuntimeError('item 0x26 not held: ' + rc.summary(r.rows[-1]))


def g37_back(r):
    """Back through the slider [20] from (-190.5, -1492.2) facing +x, the corridor, the arena to [30]'s
    quad (x -60..-48), a ledge grab facing +x onto the strip (the 0x3 lip 1761, top -44) from (-53,
    -1600), east over the strip at z -1600 and off its east face (x -20): the east floor (y -60)."""
    import scouts as sc
    with r.calm():
        rc.l18_use(r, -190.5, -1492.2, math.pi / 2, lambda row: row["spad"][2:4] != "00")
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 5)
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, [(-174.0, -1499.0), (-150.0, -1505.0), (-132.0, -1507.0), (-105.0, -1535.0), (-85.0, -1570.0),
                        (-60.0, -1600.0), (-54.0, -1600.0)], tol=1.5, limit=400)
    if how != 'ok':
        raise RuntimeError('the quad not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        sc.climb_at(r, -51.0, -1600.0, math.pi / 2, push=20, presses=3)
    if r.rows[-1]['pos'][1] < -46:
        raise RuntimeError('not on the strip: ' + rc.summary(r.rows[-1]))
    how = rc.a04_go(r, [(-40.0, -1600.0), (-26.0, -1600.0), (-12.0, -1600.0)], tol=1.5, limit=300)
    with r.calm():
        r.set_pad(0)
        for _ in range(200):
            row = r.step(1)
            if row['pos'][1] < -55 and rc.in_control(row):
                break
    if r.rows[-1]['pos'][1] > -55:
        raise RuntimeError('not down on the east floor (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a13_settle(r, 5)


EXTRA_BEATS.update({'_g37_reader': lambda r: g37_reader(r), '_g37_item26': lambda r: g37_item26(r),
                    '_g37_back': lambda r: g37_back(r)})


def s26c_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '00' and rc.in_control(row) and r.s.read(0x810C64, 0x40)[0x26] and row['pos'][1] < -55 \
        and row['pos'][0] > -20
    return ok, 'AREA00 sub 2: item 0x26 held, the east floor by the strip' if ok else \
        'not on the east floor with item 0x26: ' + rc.summary(row)


S26C = ('_g37_reader', '_g37_item26', '_g37_back')


def g38_slab(r):
    """The east floor from the strip's foot (-13, -1600) through the opening in the 0x50 walls at x 21.5
    (z -1644..-1613), north of the pad (14.1, -1632.9), onto [23] (001C4820 at (34.6, -60, -1628.9)):
    k01_beat_slab's end; its bugs (group 0x828060 records 11..15) are not fought (a scout's shells
    missed them for 2,000 ticks): the item is used at once."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.a04_go(r, [(0.0, -1612.0), (15.0, -1616.0), (22.0, -1618.0)], tol=1.5, limit=300)
    rc.sixteenth_run(r, [(24, -1629), (30, -1630), (34, -1630.4)], tol=1.2, limit=200, soft=True)
    r.set_pad(0)
    rc.a13_settle(r, 5)


EXTRA_BEATS.update({'_g38_slab': lambda r: g38_slab(r), '_g38_item26': lambda r: rc.k01_beat_item26(r)})


# S26 (4) (GUIDED-16, FULL_RUN_PLAN 24): at infection 96 one bite latches (100: health capped at 60, the
# drain, boosters no longer cure: 002160B0 / 0021C270, C), so [23]'s bugs are not fought: scouts.g16_fight
# with the checkpoint search tried a go every 20 ticks (scouts.g16_go: the run through the opening at x 21.5,
# the ledge climb onto [23] facing +x, [28]'s Use point, START); the first, 20 ticks in, reached the status
# hub with no hit (the bugs freeze while it is open). G38_GO replays that decision without checkpoints.
G38_GO = 20


def g38_go(r):
    """From g35's end (the strip's foot, (-7.7, -60, -1599.3)): 20 ticks of g16_fight's policy (the stance
    toward the nearest bug; no shell), then g16_go to [28]'s Use point with the status hub open, then the
    EVENT page with item 0x26 (scouts.g16_event26): script 0x82D070, AREA14 entry 0."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    with r.calm():
        rc.a13_settle(r, 3)
        out = sc.g16_fight(r, plan=[], reach=45.0, dmax=8, ticks=900, go_plan=G38_GO)
        if out.get('go', (0, ''))[1] != 'ok':
            raise RuntimeError(f"[28]'s Use point not reached: {out.get('go')}: " + rc.summary(r.rows[-1]))
        sc.g16_event26(r)


EXTRA_BEATS.update({'_g38_go': lambda r: g38_go(r)})
S26D = ('_g38_go',)
# ---- S27: AREA14 (GUIDED-16, FULL_RUN_PLAN 24) ----

# Dog tag 2 (GUIDED-17, FULL_RUN_PLAN 25): 00184BA0 / 00183EF0 archetype 3 (XZ <= 10, dy <= 3.5, facing
# within pi/2 of the bearing, the eye ray from y+16) accept the tag from the walk's end, 7.4 units east
# facing about -1.78: one Cross there starts the take (+0xB = 4, action 0x41). The earlier tries from 3 units
# (take_item's approach) never started it; the press from where the walk stops is what was measured.


def take_here(r, what: str) -> bool:
    """Calm: one Cross at once where the player is (no approach, no settle: standing by the tag the player
    plays clip 20 and rc.settle's clip == 0 never comes), the take's page closed with Triangle, control held
    40 ticks. True when the inventory changed."""
    inv0 = r.s.read(0x810C60, 0x60)
    with r.calm():
        r.press('CROSS', 2)
        for _ in range(1200):
            row = r.step(1)
            if row['ui'][2:4] == '03':
                r.idle(90)
                r.press('TRIANGLE', 2)
            if len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:]):
                break
        r.set_pad(0)
        r.step(10)
    got = r.s.read(0x810C60, 0x60) != inv0
    if not got:
        raise RuntimeError(f'{what} not taken: ' + rc.summary(r.rows[-1]))
    return got


def g39_tag2(r):
    """From the bench (k01_03_item19's end, item 0x19 held): k01_face_climb's line to the face's base, [0]'s
    polygon (0x8238E0: script 0x826C10, CC3 0x16) played out, then dog tag 2 (C64 0x2E, AREA14's 0015AFA0 at
    (349.5, 431.9, 1283.6)) by one Cross where the walk stops (356.8, 1284.6), facing the tag."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, rc.AREA14_BENCH_TO_FACE[:-1], tol=2.0, limit=300)
    with r.calm():
        r.set_pad(0)
        r.step(20)
        rc.a19c_until_control(r, 6000)
        rc.a13_settle(r, 5)
    how = rc.a04_go(r, [(390.0, 1282.0), (372.0, 1284.0), (356.0, 1283.6)], tol=1.5, limit=300)
    if how != 'ok':
        raise RuntimeError('the tag not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    take_here(r, 'dog tag 2')
    if not c64(r, 0x2E):
        raise RuntimeError('dog tag 2 not held: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g39_tag2': lambda r: g39_tag2(r)})


def g40_face(r):
    """From dog tag 2's stand (355.3, 1284.6) to the top of the 0x33 face: rc.k01_face_climb after [0]'s
    script (already played in g38): the base (383.5, 1272.5) against the face 1618, the lower patches, the
    side jump onto the y-602 shelf, the ledge climb, the upper face, the climb-over onto 1482 (y 678.9) and
    the script it starts."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, rc.AREA14_BENCH_TO_FACE[-1:], tol=2.0, limit=300)
    rc.a19d_go_rock(r, 383.5, 1272.5, tol=0.8, limit=120)     # against the face 1618
    rc.a13_settle(r, 3)
    rc.a13_face(r, rc.FACE_YAW, tol=0.08)
    rc.a19_press_until(r, lambda row: row["p5"] == 0xD, tries=4, wait=40)
    rc.face_climb_lower(r)
    rc.face_move(r, "R", until=lambda row: row["pos"][0] >= 453.5)
    rc.face_move(r, "U", until=lambda row: row["pos"][1] >= 587.0)
    rc.face_side_jump(r, "L")
    rc.a19c_until_control(r, 600, need=20)
    if r.rows[-1]["pos"][1] < 600:
        raise RuntimeError("not on the y-602 shelf: " + rc.summary(r.rows[-1]))
    rc.l19_climb(r, 426.8, 1244.2, math.atan2(-0.91, 0.42))
    rc.sixteenth_run(r, [(418, 1248), (400, 1252), (380, 1262)], tol=2.5, limit=300)
    rc.a19d_go_rock(r, 377.0, 1261.0, tol=0.8, limit=60)
    rc.a13_settle(r, 3)
    rc.a13_face(r, rc.FACE_YAW, tol=0.08)
    rc.a19_press_until(r, lambda row: row["p5"] == 0xD, tries=4, wait=40)
    r.until(lambda row: row["p5"] == 0xE, 300)
    rc.face_move(r, "U", until=lambda row: row["pos"][1] >= 647.8)
    rc.face_move(r, "R", until=lambda row: row["pos"][0] >= 418.5)
    rc.face_move(r, "U")
    r.set_pad(0)
    r.step(20)
    rc.l19_until_control(r, 8000)
    if r.rows[-1]["pos"][1] < 675:
        raise RuntimeError("not on the top: " + rc.summary(r.rows[-1]))


# The top's west strip (heightmap.py: floors 677..679 at x 348..360 from z 1260 to 1356; the block 712 at
# x 324..342, z 1314..1344 left to the west); booster A g[2] at (327.6, 679.3, 1358.2), used at once.
G40_TO_BOOSTER = [(395, 1250), (372, 1262), (354, 1272), (352, 1300), (351, 1340)]
G40_TO_G4 = [(349.5, 1359.5), (351, 1340), (352, 1300), (354, 1272), (372, 1262), (395, 1250), (418, 1240), (452, 1212), (468, 1228), (473, 1292)]


def g40_booster(r):
    """The top: booster A g[2] taken and used at once (unlatched: infection -30), then recovery A g[4]
    (479.4, 679.9, 1295.7) taken and kept (k01_beat_face's stand)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, G40_TO_BOOSTER, tol=2.5, limit=400)
    with r.calm():
        rc.a19d_go_rock(r, 349.5, 1359.5, tol=1.0, limit=200)    # east of the booster's floor, then due west
        rc.a19e_take(r, 327.6, 1358.2, (333.5, 1358.8))
        settle_clips(r, 5, (0, 20))
    if not c64(r, 0x21):
        raise RuntimeError('booster A g[2] not held: ' + rc.summary(r.rows[-1]))
    use_healing(r, 0x21, clips=(0, 20))
    rc.sixteenth_run(r, G40_TO_G4, tol=2.5, limit=400)
    with r.calm():
        rc.a19e_take(r, 479.4, 1295.7, (474.5, 1295.7))
        settle_clips(r, 5, (0, 20))
    if not c64(r, 0x1E):
        raise RuntimeError('recovery A g[4] not held: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g40_face': lambda r: g40_face(r), '_g40_booster': lambda r: g40_booster(r)})
S27C = ('_g40_face', '_g40_booster')

# ---- S28: AREA14's plateau -> the plane (GUIDED-17, FULL_RUN_PLAN 25) ----
# The pickups (scouts.g17_items at g39's end): recovery A g[6] in the box 0x7ABD10 (546.1, 946.6), napalm in the boxes
# 0x7AC300 (638.6, 1036.5) and 0x7AC5F0 (687.4, 1001.9); the two 00141D20 beasts walk inside the plane (y 705).
A14_BOX_G6, A14_BOX_N1, A14_BOX_N2 = 0x7ABD10, 0x7AC300, 0x7AC5F0


def box_take(r, box: int, bx: float, bz: float, ix: float, iz: float, stand: tuple) -> None:
    """Face the 001551B0 box at (bx, bz), the light melee until it breaks, then the pickup (ix, iz) from `stand`."""
    with r.calm():
        r.set_pad(0)
        r.step(4)
        rc.a13_face(r, math.atan2(bx - r.rows[-1]['pos'][0], bz - r.rows[-1]['pos'][2]), tol=0.12)
        rc.sixteenth_melee_until(r, box)
        r.step(40)
        rc.a19e_take(r, ix, iz, stand)
        settle_clips(r, 5, (0, 20))


def g41_plateau(r):
    """From g[4] (471.3, 677, 1295.5): rc.AREA14_PLATEAU north to the box over g[6] (k01_beat_plateau), recovery A
    g[6]. The napalm boxes east along z 1030 are left: a beast came out to 10.8 units there (scout g17_t13)."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, rc.AREA14_PLATEAU, tol=2.5, limit=400)
    box_take(r, A14_BOX_G6, 546.1, 946.6, 546.7, 946.4, (541.0, 951.0))


# Into the plane (GUIDED-17, FULL_RUN_PLAN 25): 00190F20's quad D_0024A4B0 is an XZ test (001B1EA0 plane 0) over the
# cargo ramp 1530. Read from the EMCL: the pit round the ramp is fenced by 0x53 walls (1675..1686: they stop the player's
# own collision, 0019AD00 query id = +2 & 0x1F = 0; only rays at id -1 skip them), the panel 1531 is 0x50 (never solid),
# the beasts' fence 1730 is 0x52 (id 2). The plane's hull walls 1574..1577 (0x51, id 0: the player) run only from y 674
# to the cabin floor 1528 (y 705.1); the ground beside them is 689..690, so the floor is a 15-unit ledge from outside.
G41_TO_HULL = [(600, 990), (650, 985), (700, 975), (702, 930), (696, 900), (705, 880), (716, 868)]
G41_HULL_YAW = math.atan2(0.88, 0.47)
G41_CABIN = [(745, 860), (765, 840), (775, 825), (780, 815)]
G41_WAIT = 200    # scouts.g17_s28 from g40_area14_booster (GUIDED-19): 0 two hits, 40 died, 80 / 120 knocked down the ramp, 160 hits, 200 none (GUIDED-17 from the old g40 found 40)


G41_SEARCH = None    # scouts set (step, count) to search the wait with fork checkpoints (the take never does)


def g41_go(r, wait: int, path=None) -> None:
    """`wait` idle ticks, G41_TO_HULL (or `path`) to the plane's west side, a ledge climb onto the cabin floor (y 705)
    facing G41_HULL_YAW, then south-east through the cabin onto the ramp and into the quad (AREA18)."""
    r.set_pad(0)
    r.idle(wait)
    rc.sixteenth_run(r, path or G41_TO_HULL, tol=2.5, limit=400)
    r.monitor.log('hull', pos=[round(v, 1) for v in r.rows[-1]['pos']])
    rc.l19_climb(r, 721.5, 868.0, G41_HULL_YAW)
    r.monitor.log('cabin', pos=[round(v, 1) for v in r.rows[-1]['pos']])
    for pt in G41_CABIN:
        rc.sixteenth_run(r, [pt], tol=2.5, limit=300, soft=True)
        r.monitor.log('ramp', at=pt, pos=[round(v, 1) for v in r.rows[-1]['pos']], area=r.rows[-1]['area4'])
        if r.rows[-1]['area4'][:2] != '0e':
            break
    r.set_pad(0)
    r.until(lambda row: row['area4'][:2] == '12' and rc.in_control(row), 3000)


def g41_plane(r):
    """From g[6]: g41_go after G41_WAIT ticks (found by the checkpoint search below, run only by scouts: a try fails
    on any hit; a beast's 30 at the climb otherwise)."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    if not G41_SEARCH:
        g41_go(r, G41_WAIT)
        return
    import scouts as sc
    step, count = G41_SEARCH
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g41', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    for k in range(count):
        cli.call('checkpoint_restore', name='g41', timeout=60)
        del r.rows[n0:]
        sc.g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        err = None
        try:
            g41_go(r, k * step)
        except Exception as exc:  # noqa: BLE001
            err = str(exc)[:120]
        hits = [e for e in mon.events[n_ev:] if e['kind'] == 'hit']
        mon.log('g41-try', wait=k * step, err=err, hits=len(hits), hp=mon.read().hp)
        if err is None and not hits:
            mon.log('g41-found', wait=k * step)
            return
    raise RuntimeError('g41: no clean wait')


EXTRA_BEATS.update({'_g41_plateau': lambda r: g41_plateau(r), '_g41_plane': lambda r: g41_plane(r)})
S28A = ('_g41_plateau', '_g41_plane')


# ---- S28 (0): AREA14's second booster A before the plane (GUIDED-19, FULL_RUN_PLAN 27) ----
# AREA18's north deck cost every scouted line +34 or more infection (66 -> the latch at 100), so the chain forks back
# to g39 for booster A g[8] (502.2, 515.2, 1210.4). The EMCL (heightmap.py --below 675): east of the plateau a ramp of
# slope polygons (ny 0.66: 001A4030's class 0x1000) runs south from (560, 1046) in two slides (action 0x30) with a flat
# landing at 579..587 (x 550..568, z 1105..1156) between them; the second slide enters by a chute (x 532..548, z 1140..
# 1160) and widens at z 1160; the booster's ledge (y 515, x 504..516, z 1192..1212) meets it at z 1192. The slide keeps
# its x unless steered: scouts.g19_ramp found the line that enters the chute at its top (x <= 547) and steers due west
# at once (toward (380, 1150)) until z 1190: the ledge at (518.2, 1206.6). Past the ledge the ramp ends in the valley
# (y 422 -> 390), k01_beat_item19's crate and block climb up to the bench, and the face again (g40_face).
G43_RAMP_TOP = [(470, 1240), (468, 1150), (492, 1122), (517, 1080), (530, 1048), (560, 1046)]
G43_SLIDE = [(590, 1060, ''), (595, 1100, ''), (568, 1137, ''), (545, 1137, 'x<547'), (380, 1150, 'z>1190'),
             (508, 1200, '')]


def g43_steer(r, pts) -> None:
    """The stick toward each point in turn (calm): within 3 units, or until its condition ('x<X' / 'z>Z') holds."""
    with r.calm():
        for tx, tz, cond in pts:
            for _ in range(400):
                r.stick_toward(tx, tz, 1.0)
                row = r.step(1)
                p = row['pos']
                if cond[:2] == 'x<' and p[0] <= float(cond[2:]) or cond[:2] == 'z>' and p[2] >= float(cond[2:]):
                    break
                if not cond and math.hypot(p[0] - tx, p[2] - tz) < 3.0:
                    break
        r.set_pad(0)
        r.step(30)


def g43_booster(r):
    """From g[4] (471.3, 677, 1295.5): north along the plateau to the ramp's top, the two slides steered onto the
    ledge, booster A g[8] taken from (507.5, 1208) and used at once (unlatched: infection -30)."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, G43_RAMP_TOP, tol=2.5, limit=400)
    g43_steer(r, G43_SLIDE)
    p = r.rows[-1]['pos']
    if not (513 < p[1] < 518 and 503 < p[0] < 520 and 1190 < p[2] < 1213):
        raise RuntimeError('not on the ledge: ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a19e_take(r, 502.2, 1210.4, (507.5, 1208.0))
        settle_clips(r, 5, (0, 20))
    if not c64(r, 0x21):
        raise RuntimeError('booster A g[8] not held: ' + rc.summary(r.rows[-1]))
    use_healing(r, 0x21, clips=(0, 20))


G43_VALLEY = [(525, 1300), (528, 1340), (525, 1368)]
G43_BENCH = [(470, 1378), (455, 1375), (430, 1374), (450, 1380), (458, 1366), (438, 1352), (432, 1328), (410, 1292)]


def g43_valley(r):
    """Off the ledge east onto the ramp, the slide to its foot (y 422), south to the valley (y 390), then
    k01_beat_item19's climbs: the crate 1791 from the east, the block 1453 (the hang climb), the ramp 1002 onto the
    bench, round it to the face's foot (410, 1292)."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    with r.calm():
        for _ in range(600):
            r.stick_toward(530.0, 1230.0, 1.0)
            row = r.step(1)
            if row['pos'][1] < 430 and rc.in_control(row) and row['m1F0'] != 0x30:
                break
        r.set_pad(0)
        r.step(20)
    if r.rows[-1]['pos'][1] > 430:
        raise RuntimeError('the ramp not slid: ' + rc.summary(r.rows[-1]))
    g43_bench(r)


def g43_bench(r):
    """The valley to the face's foot: the crate 1791 from the east, the block 1453, the ramp 1002, round the bench."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.sixteenth_run(r, G43_VALLEY + [(520, 1375.5), (506, 1375.5)], tol=2.0, limit=300)
    rc.l19_climb(r, 504.2, 1375.2, -math.pi / 2)
    rc.l19_climb(r, 490.6, 1375.7, -math.pi / 2)
    rc.sixteenth_run(r, G43_BENCH, tol=2.0, limit=300)


G43_TO_G4 = [(440, 1220), (468, 1222), (472, 1255), (472, 1290)]   # the top floor: z <= 1228 west of x 460 (heightmap --below 683)


def g43_top(r):
    """From the climb-over (409, 680, 1209) back east to g[4]'s stand (472, 1290), where g39 ended (S28 (1) starts
    there)."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, G43_TO_G4, tol=2.5, limit=400)
    rc.a13_settle(r, 3)


EXTRA_BEATS.update({'_g43_booster': lambda r: g43_booster(r), '_g43_valley': lambda r: g43_valley(r),
                    '_g43_bench': lambda r: g43_bench(r),
                    '_g43_top': lambda r: g43_top(r)})
S28Z = ('_g43_booster', '_g43_valley', '_g40_face', '_g43_top')
S28B = ('_g42_slide', '_g42_deck', '_g42_exit')


# ---- S28 (2): AREA18, the plane (GUIDED-18, FULL_RUN_PLAN 26) ----
# The live grid (scouts.g18_grid, heightmap.py on grid.bin): the arrival (294, 175, 199.5) stands on a ramp that the
# player slides down east (action 0x30) into the west hold (floor 100, x 365..398); two decks at 153 run east (north:
# z 165..189, south: z 213..234, x 401..524) over a trench (floor 100, z 190..210); a crate top 128 (x 386..398,
# z 219..231) stands against the south deck's west face (x 401): 28 then 25 up, two ledge climbs (0015DF10: up to 32).
# Item 0x28 g[1] (00219550) lies on the north deck's east end (521.3, 184.4). Gunners (00147390, 180 HP) walk: [6]
# meets the slide at its foot, [5] patrols the north deck (x 470..500); measured -10 a shot from 34 units every ~120
# ticks. Flames (001E3D90) burn on the south deck east of x 468 and on the trench's ramp.


def a18_gunner(r, slot_pos=None, y_band: float = 10.0, keep: int = 4, limit: int = 16) -> None:
    """The shotgun at the nearest live gunner on the player's level (|dy| < y_band): close in to 16 units, face it,
    R1 30 ticks, Square; until it is dead or `keep` shells are left (the 00147390 answer of g34_gunner, any range)."""
    for _ in range(limit):
        sn = r.monitor.read()
        g = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, p) for s_, b, hp, p in sn.actors
                   if b == GUNNER and hp > 0 and abs(p[1] - sn.pos[1]) < y_band)
        if not g or shells(r) <= keep:
            return
        d, slot, p = g[0]
        if d > 17.0:
            with r.calm():
                rc.a04_go(r, [(p[0], p[2])], tol=14.0, limit=90)
            continue
        shotgun_near(r, {GUNNER}, radius=20.0, keep=keep, per=1, dy=y_band)


G42_GAP = 20      # ticks of R1 between Square presses (scouted)


def a18_burst(r, keep: int = 4, gap: int | None = None, limit: int = 900, y_band: float = 10.0) -> int:
    """R1 held the whole time (the lock on the nearest gunner), Square every `gap` ticks while a live gunner on the
    player's level is within 20, closing in (R1 released) when it is farther; until no gunner is left within 60
    or `keep` shells. Returns the shells fired."""
    gap = G42_GAP if gap is None else gap
    fired, n, held = 0, 0, False
    with r.calm():
        while n < limit:
            sn = r.monitor.read()
            g = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, hp, p) for s_, b, hp, p in sn.actors
                       if b == GUNNER and hp > 0 and abs(p[1] - sn.pos[1]) < y_band)
            if not g or g[0][0] > 60 or shells(r) <= keep:
                break
            d, slot, hp, p = g[0]
            if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
                n += 30
                held = False
                continue
            if d > 18.0 and not held:
                r.stick_toward(p[0], p[2], 1.0)
                r.step(1)
                n += 1
                continue
            if not held:
                r.set_pad(0)
                r.step(2)
                rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.25, limit=20)
                r.set_pad(rc.PAD['R1'])
                r.step(30)
                n += 50
                held = True
            r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
            r.step(2)
            r.set_pad(rc.PAD['R1'])
            s0 = shells(r)
            r.step(gap)
            n += gap + 2
            fired += 1
            r.monitor.log('burst', slot=slot, d=round(d, 1), hp0=hp, shells=s0,
                          hp=next((a[2] for a in r.monitor.read().actors if a[0] == slot), None))
        r.set_pad(0)
        r.step(4)
        r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)     # the shotgun's lowering clips (~64 ticks)
    return fired


def a18_bugs(r, radius: float = 30.0, dy: float = 30.0, limit: int = 8) -> int:
    """The pistol lock (the monitor's shoot: R1, Circle every 14 ticks) at each live bug (0012A5D0) within `radius`
    and `dy`, nearest first, facing it first; at most `limit` bursts. Returns the bursts."""
    n = 0
    for _ in range(limit):
        sn = r.monitor.read()
        b = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, beh, p) for s_, beh, hp, p in sn.actors
                   if beh == BUG and hp > 0 and abs(p[1] - sn.pos[1]) < dy)
        b = [t for t in b if t[0] < radius]
        if not b or sn.mag + max(sn.reserve, 0) <= 0:
            break
        d, slot, beh, p = b[0]
        with r.calm():
            r.set_pad(0)
            r.step(2)
            rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.25, limit=20)
        r.monitor.shoot(r, slot, beh, radius / 2.0, limit=6)
        r.monitor.cool.pop(slot, None)
        n += 1
    return n


def a18_hold(r, behs=(0x12A5D0,), fire_d: float = 12.0, quiet: int = 240, limit: int = 1500, keep: int = 4,
             y_band: float = 12.0) -> int:
    """Stand with R1 held (the lock on the nearest target) and Square whenever a live creature of `behs` is within
    `fire_d` on the player's level (G42_GAP ticks between shells); ends when none is within 60 for `quiet` ticks,
    after `limit` ticks or at `keep` shells. Returns the shells fired."""
    fired, calm_n, n = 0, 0, 0
    with r.calm():
        r.set_pad(rc.PAD['R1'])
        r.step(30)
        while n < limit and shells(r) > keep:
            sn = r.monitor.read()
            t = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, hp) for s_, b, hp, p in sn.actors
                       if b in behs and hp > 0 and abs(p[1] - sn.pos[1]) < y_band)
            if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
                r.set_pad(rc.PAD['R1'])
                n += 30
                continue
            if not t or t[0][0] > 60:
                calm_n += 1
                if calm_n >= quiet:
                    break
            else:
                calm_n = 0
            if t and t[0][0] <= fire_d:
                r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                r.step(G42_GAP)
                n += G42_GAP + 2
                fired += 1
                r.monitor.log('hold-shot', slot=t[0][1], d=round(t[0][0], 1), hp0=t[0][2],
                              hp=next((a[2] for a in r.monitor.read().actors if a[0] == t[0][1]), None))
                continue
            r.step(1)
            n += 1
        r.set_pad(0)
        r.step(4)
        r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    return fired


def g42_slide(r):
    """AREA18 entry 0 (294, 175, 199.5): the slide down the ramp east into the west hold, then gunner [6] (it walks
    to the slide's foot) by the shotgun."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        for _ in range(400):
            r.stick_toward(392.0, 203.0, 1.0)
            row = r.step(1)
            if row['pos'][1] < 101 and row['pos'][0] > 375 and rc.in_control(row) and row['m1F0'] != 0x30:
                break
        r.set_pad(0)
        r.step(4)
    r.monitor.log('hold', pos=[round(v, 1) for v in r.rows[-1]['pos']])
    a18_burst(r)


G42_CRATE = (392.0, 214.5)      # the crate 128's north face (z 219), facing +z (a box 103 stands west of it)
G42_DECK = (397.5, 225.0)       # the south deck's west face (x 401) from the crate top, facing +x


def g42_climb(r):
    """The crate (top 128) and the south deck (153) by two ledge climbs facing +x."""
    rc.use_sixteenth_sampler(r)
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    how = rc.a04_go(r, [(392.0, 206.0), G42_CRATE], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the crate not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.l19_climb(r, *G42_CRATE, 0.0)
        rc.a13_settle(r, 3)
        rc.l19_climb(r, *G42_DECK, math.pi / 2)
        rc.a13_settle(r, 3)
    if r.rows[-1]['pos'][1] < 150:
        raise RuntimeError('not on the south deck: ' + rc.summary(r.rows[-1]))



# The trench is bridged at deck height by a crate (x 392..406, z 192.9..206.9, y 152.7..166.7): 2 units from either
# deck's edge (south z 209, north z 190.9), 14 above them: a ledge climb from the south deck, a step down north.
# The north deck (x 398.5..524, z 163.3..190.9, y 153) is one floor; the bulkhead at x 435 and the rail at z 189 are
# attribute 0x50 (never solid).
def g42_cross(r):
    """South deck -> the bridging crate (ledge climb facing -z) -> the north deck."""
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, [(400.0, 214.0), (400.0, 211.0)], tol=1.0, limit=300)
    with r.calm():
        rc.l19_climb(r, 400.0, 210.0, math.pi)
        rc.a13_settle(r, 3)
    if r.rows[-1]['pos'][1] < 165:
        raise RuntimeError('not on the bridging crate (' + how + '): ' + rc.summary(r.rows[-1]))
    # a post (x 398.5..399.5, z 199.5..200.5, up to 173.9) stands on the crate's middle: pass it on the east
    how = rc.a04_go(r, [(403.5, 203.0), (403.5, 195.0), (403.5, 185.0)], tol=1.2, limit=300)
    with r.calm():
        r.set_pad(0)
        r.step(10)
        r.until(lambda row: rc.in_control(row), 300)
    row = r.rows[-1]
    if not (150 < row['pos'][1] < 158 and row['pos'][2] < 191):
        raise RuntimeError('not on the north deck (' + how + '): ' + rc.summary(row))


G42_JUMP = (404.7, 222.7, 452.0, 175.0, 213.5)     # scouts.g18_jumps 0: pressed (411.7, 213.3), landed (457.9, 172.1)


def g42_jump(r):
    """The bugs near the south deck's west end by the pistol, then a running jump north-east over the trench from
    (404.7, 222.7) toward (452, 175), Cross at z <= 213.5: the north deck east of the bulkhead (x 435, a low wall
    the player's own collision stops)."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    sx, sz, tx, tz, pz = G42_JUMP
    rc.a04_go(r, [(sx, sz)], tol=1.0, limit=200)
    # facing -z first (the scouted jump: jump_dir's yaw from (452, 233)), the run steered toward (tx, tz)
    sc.jump_dir(r, {}, 'jump', sx, sz, math.pi, lambda row: row['pos'][2] <= pz, tx, tz)
    row = r.rows[-1]
    if not (150 < row['pos'][1] < 158 and row['pos'][2] < 191 and row['pos'][0] > 437):
        raise RuntimeError('the jump did not reach the north deck: ' + rc.summary(row))


def g42_item(r):
    """The north deck: gunner [5] by the shotgun (a18_burst), then item 0x28 g[1] (00219550, Gary's bomb) at
    (521.3, 184.4) from (516.5, 182) facing +x."""
    rc.use_sixteenth_sampler(r)
    a18_burst(r, keep=2)
    rc.a04_go(r, [(470.0, 178.0), (510.0, 180.0)], tol=1.5, limit=400)
    take_item(r, 516.5, 182.5, math.atan2(521.3 - 516.5, 184.4 - 182.5), 'item 0x28 g[1]', require=True)
    if not c64(r, 0x28):
        raise RuntimeError('item 0x28 not held: ' + rc.summary(r.rows[-1]))



def g42_dash(r):
    """The north deck east past gunner [5] (it walks slowly; the player outruns it) to item 0x28 g[1] (00219550,
    Gary's bomb) at (521.3, 184.4), taken from (516.5, 182.5)."""
    rc.use_sixteenth_sampler(r)
    rc.a04_go(r, [(485.0, 168.0), (510.0, 180.0)], tol=1.5, limit=400)
    # the first Use can play action 0x3A and take nothing (GUIDED-19: a bug at 5 units); a second Use takes it
    for _ in range(2):
        if take_item(r, 516.5, 182.5, math.atan2(521.3 - 516.5, 184.4 - 182.5), 'item 0x28 g[1]') or c64(r, 0x28):
            break
    if not c64(r, 0x28):
        raise RuntimeError('item 0x28 not held: ' + rc.summary(r.rows[-1]))


# The way out (scouts g18_wjumps / g18_AB, FULL_RUN_PLAN 26): crates stand on the ramp as steps up to its top: F (top
# 176.3, x 350.5..364.5, z 193..207, in line with the bridging crate), A (177.2, x 346..360, z 218.5..232.5), B (192.2,
# x 316..346, same z). A running jump west from the bridging crate lands on F, a short jump south lands on A, a ledge
# climb (15) reaches B, and a running jump west along B lands on the ramp's top floor (x <= 287): 00190F20 sends the
# player to AREA14 entry 1 at x <= 285.
G42_TO_BULKHEAD = [(495.0, 168.0), (460.0, 170.0), (441.0, 178.0)]
G42_BACK_BURST = False      # GUIDED-20: gunner [5] is skipped (its burst cost ~9 shells and +30 while the bugs bit)
G42_BACK_PATH = [(495.0, 172.0), (470.0, 172.0), (455.0, 172.0)]


def g42_back(r):
    """Gunner [5] by the shotgun where it follows to the deck's east end, then west along the north deck to (455, 173)
    (the bulkhead at x 435 stops the player and gives no ledge), a running jump south over the trench onto the south
    deck (Cross at z >= 189), the bridging crate from the south (a ledge climb facing -z at (400, 210)), its
    south-east corner (405, 204.5)."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    if G42_BACK_BURST:
        a18_burst(r, keep=2)
    how = rc.a04_go(r, G42_BACK_PATH, tol=1.5, limit=400)
    sc.jump_dir(r, {}, 'jump', 455.0, 172.0, 0.0, lambda row: row['pos'][2] >= 189.0, 452.0, 228.0)
    row = r.rows[-1]
    if not (150 < row['pos'][1] < 158 and row['pos'][2] > 209):
        raise RuntimeError('the south deck not reached (' + how + '): ' + rc.summary(row))
    # the jump lands near z 222; west of x 456 the boxes 001551B0 (x 416..444, z 228) block the walk: north to z 213 first
    rc.a04_go(r, [(row['pos'][0], 213.0), (425.0, 213.0), (400.0, 214.0), (400.0, 211.0)], tol=1.0, limit=300)
    with r.calm():
        rc.l19_climb(r, 400.0, 210.0, math.pi)
        rc.a13_settle(r, 3)
        rc.approach(r, 405.0, 204.5, tol=0.8, magnitude=0.4)
    if r.rows[-1]['pos'][1] < 165:
        raise RuntimeError('not on the bridging crate: ' + rc.summary(r.rows[-1]))


G42_DROP_PATH = [(495.0, 172.0), (470.0, 177.0), (452.0, 186.0)]
G42_TRENCH = [(446.0, 207.0), (425.0, 207.0), (398.0, 206.0)]   # west along the trench's south side (the box g[4] at (433.8, 199.9))


def g42_drop(r):
    """GUIDED-20: from the item west along the north deck to (452, 186), south off its edge into the trench (153 -> 100,
    no damage measured), west through the trench into the hold, then the way in again: the crate and the south deck
    (g42_climb) and the bridging crate from the south (a ledge climb facing -z at (400, 210)), its south-east corner."""
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, G42_DROP_PATH, tol=1.5, limit=400)
    with r.calm():
        for _ in range(200):
            r.stick_toward(452.0, 205.0, 1.0)
            row = r.step(1)
            if row['pos'][1] < 101 and rc.in_control(row):
                break
        r.set_pad(0)
        r.step(4)
    if r.rows[-1]['pos'][1] > 101:
        raise RuntimeError('not in the trench (' + how + '): ' + rc.summary(r.rows[-1]))
    r.monitor.log('trench', pos=[round(v, 1) for v in r.rows[-1]['pos']])
    rc.a04_go(r, G42_TRENCH, tol=1.5, limit=400)
    g42_climb(r)
    rc.a04_go(r, [(400.0, 214.0), (400.0, 211.0)], tol=1.0, limit=300)
    with r.calm():
        rc.l19_climb(r, 400.0, 210.0, math.pi)
        rc.a13_settle(r, 3)
        rc.approach(r, 405.0, 204.5, tol=0.8, magnitude=0.4)
    if r.rows[-1]['pos'][1] < 165:
        raise RuntimeError('not on the bridging crate: ' + rc.summary(r.rows[-1]))


def g42_out(r):
    """West along the north deck, over the bulkhead (x 435, 8.5 high: a ledge climb facing -x), onto the bridging
    crate from the north (a ledge climb facing +z at x 404), its south-east corner (405, 204.5)."""
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, G42_TO_BULKHEAD, tol=1.5, limit=400)
    with r.calm():
        rc.l19_climb(r, 438.5, 178.0, -math.pi / 2)
        rc.a13_settle(r, 3)
    if r.rows[-1]['pos'][0] > 436:
        raise RuntimeError('the bulkhead not crossed (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a04_go(r, [(420.0, 180.0), (404.0, 186.0)], tol=1.2, limit=300)
    with r.calm():
        rc.l19_climb(r, 404.0, 189.0, 0.0)
        rc.a13_settle(r, 3)
        rc.approach(r, 405.0, 204.5, tol=0.8, magnitude=0.4)
    if r.rows[-1]['pos'][1] < 165:
        raise RuntimeError('not on the bridging crate: ' + rc.summary(r.rows[-1]))


def g42_exit(r):
    """The jumps: the bridging crate west onto F (Cross at x <= 397.5), F south onto A (from (357, 199), Cross at
    z >= 205.5), the ledge climb onto B facing -x at (348, 225), a run west along B and Cross at x <= 322: the top
    floor, AREA14 entry 1."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    p = r.rows[-1]['pos']
    sc.jump_dir(r, {}, 'jump', p[0], p[2], -math.pi / 2, lambda row: row['pos'][0] <= 397.5, 350.0, 200.0)
    if r.rows[-1]['pos'][1] < 175:
        raise RuntimeError('F not reached: ' + rc.summary(r.rows[-1]))
    # GUIDED-20: no walk on F, A or B (the bugs follow onto the crates; the walk to (343, 225.5) on B ran off its
    # north edge at z 218.5): each jump starts where the last landed
    p = r.rows[-1]['pos']
    sc.jump_dir(r, {}, 'jump', p[0], p[2], 0.0, lambda row: row['pos'][2] >= 205.5, 354.0, 240.0)
    if r.rows[-1]['pos'][2] < 218:
        raise RuntimeError('A not reached: ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.l19_climb(r, 348.0, 225.0, -math.pi / 2)
        rc.a13_settle(r, 3)
    if r.rows[-1]['pos'][1] < 190:
        raise RuntimeError('B not reached: ' + rc.summary(r.rows[-1]))
    p = r.rows[-1]['pos']
    sc.jump_dir(r, {}, 'jump', p[0], p[2], -math.pi / 2, lambda row: row['pos'][0] <= 322.0, 270.0, p[2])
    # AREA14 entry 1: [4]'s script (0x823E30, item 0x28 held) runs at once and walks the player out of the cabin
    # (control shows for a tick at the arrival before the script takes it: wait for 40 ticks of control)
    r.until(lambda row: row['area4'][:2] == '0e', 3000)
    r.set_pad(0)
    held = 0
    for _ in range(9000):
        held = held + 1 if rc.in_control(r.step(1)) else 0
        if held >= 40:
            break
    else:
        raise RuntimeError('[4] script not finished: ' + rc.summary(r.rows[-1]))



G42_WAIT = 240        # ticks in the hold before the climb (GUIDED-20 from g41: scouts.g20_deck / g20_exit; GUIDED-18's 30 was from the old g40)
G42_INF = 0           # the infection a search accepts
G42_RETURN = 'drop'   # GUIDED-20: 'drop' (into the trench, the way in again) or 'back' (the trench jump south)
G42_SEARCH = None     # scouts set (step, count): fork checkpoints over the wait, the first try with no bite and
                      # no hit through the item wins


def g42_deck_go(r, wait: int) -> None:
    r.set_pad(0)
    r.idle(wait)
    g42_climb(r)
    g42_jump(r)
    g42_dash(r)
    g42_drop(r) if G42_RETURN == 'drop' else g42_back(r)


def g42_deck(r):
    """The decks: `G42_WAIT` ticks in the hold, the crate and the south deck, at once the jump to the north deck
    (bug [9] reaches the deck's west end about 220 ticks after the climb), gunner [5] by the shotgun, item 0x28."""
    rc.use_sixteenth_sampler(r)
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    if not G42_SEARCH:
        g42_deck_go(r, G42_WAIT)
        return
    import scouts as sc
    step, count = G42_SEARCH
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g42', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    best = None
    for k in range(count):
        cli.call('checkpoint_restore', name='g42', timeout=60)
        del r.rows[n0:]
        sc.g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        sn0 = mon.read()
        err = None
        try:
            g42_deck_go(r, k * step)
        except Exception as exc:  # noqa: BLE001
            err = str(exc)[:120]
        sn = mon.read()
        bad = [e for e in mon.events[n_ev:] if e['kind'] in ('hit', 'infected')]
        mon.log('g42-try', wait=k * step, err=err, bad=len(bad), hp=sn.hp, inf=sn.inf, shells=shells(r))
        if err is None and sn.inf <= sn0.inf + G42_INF and sn.hp >= 50:
            mon.log('g42-found', wait=k * step)
            return
    raise RuntimeError('g42: no clean wait')


EXTRA_BEATS.update({'_g42_slide': lambda r: g42_slide(r), '_g42_climb': lambda r: g42_climb(r), '_g42_cross': lambda r: g42_cross(r),
                    '_g42_item': lambda r: g42_item(r), '_g42_jump': lambda r: g42_jump(r),
                    '_g42_dash': lambda r: g42_dash(r), '_g42_out': lambda r: g42_out(r),
                    '_g42_exit': lambda r: g42_exit(r), '_g42_deck': lambda r: g42_deck(r),
                    '_g42_back': lambda r: g42_back(r), '_g42_drop': lambda r: g42_drop(r)})


# ---- S29 (0): back into the plane for ammunition (GUIDED-22, FULL_RUN_PLAN 31) ----
# Roger needs more than g42 carried (FULL_RUN_PLAN 29.2 / 30): AREA18 holds shells 0x11 g[4] (+6, a plain pickup
# 0015AFA0 in the trench at (433.8, 100.6, 199.9)), recovery A g[2] (445.3, 153.5, 227.2) on the south deck and the
# rifle refill 00159970 at (521.5, 153, 170) at the north deck's east end. The refill (C): its Use (00157CE0, any type
# but 0x38) refuses when D_00810CB4 == D_00810C63 x 30 (full), else event 0x8000000C opens the status machine 00211970
# with D_008106B0 = 5: state 10 asks (p[6] = 1, the d-pad Left 0x8000 of the swapped edge mask moves it to 0, Cross
# 0x40 confirms), state 11 counts up (Triangle / Circle / Cross skip) and sets the magazine D_00810C62 = 30 and the
# reserve D_00810CB4 = magazines x 30 (4 x 30 = 120).
G45_TO_HULL = [(702.0, 930.0), (696.0, 900.0), (705.0, 880.0), (716.0, 868.0)]   # from where [4]'s script left g42
G45_WAIT = 200       # GUIDED-22 scouts.g22_search from g42: every wait 0..600 took a beast hit at the hull; 200..300 one 25 (3 of 3)
G45_SHELLS = (423.5, 200.0)          # the trench, west of the box over g[4] (x 426.5..440.5)
G45_REFILL = (513.0, 170.0)          # the north deck's east end, facing +x to 00159970


def g45_plane(r):
    """From g42's end (outside the plane): G45_WAIT ticks, the hull line, the cabin climb, the cargo ramp: AREA18."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    g41_go(r, G45_WAIT, G45_TO_HULL)


def rifle_refill(r, x: float, z: float, yaw: float) -> bool:
    """The 00159970 refill (GUIDED-22, measured): Use from (x, z) facing `yaw` until its program takes the press (a
    Cross can play action 0x3A and take nothing: press again, 50 ticks apart); the status screen asks about 160 ticks
    later (ui state 0x0A): d-pad Left, Cross; the count (0x0B) fills at 0x0C (magazine 30, reserve magazines x 30);
    Cross closes; control for 40 ticks. True when the reserve D_00810CB4 rose."""
    import struct
    res0 = struct.unpack_from('<h', r.s.read(0x810CB4, 4))[0]
    with r.calm():
        rc.approach(r, x, z)
        rc.face(r, yaw)
        for _ in range(8):
            r.press('CROSS', 2)
            try:
                r.until(lambda row: row['spad'][2:4] != '00', 50)
                break
            except TimeoutError:
                r.until(lambda row: rc.in_control(row), 200)
        else:
            raise RuntimeError('the refill took no Use: ' + rc.summary(r.rows[-1]))
        r.until(lambda row: row['ui'][8:10] == '0a', 600)
        r.step(4)
        r.press('LEFT', 2)
        r.step(10)
        r.press('CROSS', 2)
        r.until(lambda row: row['ui'][8:10] == '0c', 300)
        r.step(10)
        r.press('CROSS', 2)
        held = 0
        for _ in range(900):
            held = held + 1 if rc.in_control(r.step(1)) else 0
            if held >= 40:
                break
    res1 = struct.unpack_from('<h', r.s.read(0x810CB4, 4))[0]
    r.monitor.log('refill', reserve0=res0, reserve=res1)
    return res1 > res0


A18_BOX_G4, A18_BOX_G2 = 0x7A96C0, 0x7A9FB0      # 001551B0 slots 22 (433.5, 99.9, 199.8) and 25 (444.2, 153, 228)


def g45_hold(r):
    """AREA18 entry 0: the slide into the west hold (g42_slide: a18_burst only if a gunner stands within 60), east
    into the trench to the box (slot 22) over shells g[4], broken by the light melee from its west, the shells, back
    west to the crate."""
    g42_slide(r)
    rc.use_sixteenth_sampler(r)
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    rc.a04_go(r, [(395.0, 203.0), (412.0, 201.0), G45_SHELLS], tol=1.2, limit=300)
    box_take(r, A18_BOX_G4, 433.5, 199.8, 433.8, 199.9, G45_SHELLS)
    if shells(r) < 20:
        raise RuntimeError('shells g[4] not taken: ' + rc.summary(r.rows[-1]))
    rc.a04_go(r, [(412.0, 202.0), (395.0, 205.0)], tol=1.5, limit=300)


G45_G2 = (444.5, 219.0)        # recovery A g[2] (445.3, 153.5, 227.2) in the box slot 25, from the north
G45_G2_WAY = [(425.0, 213.0), (445.0, 214.0), G45_G2]
G45_G2_BACK = [(445.0, 214.0), (425.0, 213.0), (406.0, 216.0)]


def g45_south(r):
    """The crate and the south deck (g42_climb), recovery A g[2] east along z 213 (the boxes at z 228 block x < 456
    further south), back to the jump start."""
    g42_climb(r)
    rc.use_sixteenth_sampler(r)
    rc.a04_go(r, G45_G2_WAY, tol=1.2, limit=300)
    box_take(r, A18_BOX_G2, 444.2, 228.0, 445.3, 227.2, G45_G2)
    rc.a04_go(r, G45_G2_BACK, tol=1.5, limit=300)


def g45_north_go(r):
    """The jump north (g42_jump), east along the north deck to the refill 00159970 (521.5, 170)."""
    g42_jump(r)
    rc.use_sixteenth_sampler(r)
    rc.a04_go(r, [(485.0, 168.0), G45_REFILL], tol=1.2, limit=400)


def g45_north(r):
    """g45_north_go, the refill used facing +x."""
    g45_north_go(r)
    if not rifle_refill(r, *G45_REFILL, math.pi / 2):
        raise RuntimeError('the refill did not fill: ' + rc.summary(r.rows[-1]))


G45_HOLD_WAIT = 0     # ticks in the hold before the climb (searched by scouts.g22_wait)
G45_TRENCH_BOX = (443.5, 200.5)    # the box over g[4] from its east, facing -x


def g45_deck(r):
    """GUIDED-22 order (the bugs gather on the south deck within ~220 ticks of the climb and block the jump): the
    slide, G45_HOLD_WAIT ticks in the hold, the crate and the south deck, at once the jump north, east to the refill."""
    g42_slide(r)
    rc.use_sixteenth_sampler(r)
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    r.set_pad(0)
    r.idle(G45_HOLD_WAIT)
    g42_climb(r)
    g45_north(r)


def g45_trench(r):
    """From the refill west along the north deck, off its edge into the trench (g42_drop's line), the box over
    shells g[4] broken from its east, the shells, west into the hold, the crate and the south deck (g42_climb),
    the bridging crate from the south, its south-east corner."""
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, G42_DROP_PATH, tol=1.5, limit=400)
    with r.calm():
        for _ in range(200):
            r.stick_toward(452.0, 205.0, 1.0)
            row = r.step(1)
            if row['pos'][1] < 101 and rc.in_control(row):
                break
        r.set_pad(0)
        r.step(4)
    if r.rows[-1]['pos'][1] > 101:
        raise RuntimeError('not in the trench (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a04_go(r, [(448.0, 202.0), G45_TRENCH_BOX], tol=1.2, limit=300)
    box_take(r, A18_BOX_G4, 433.5, 199.8, 433.8, 199.9, G45_TRENCH_BOX)
    if shells(r) < 20:
        raise RuntimeError('shells g[4] not taken: ' + rc.summary(r.rows[-1]))
    rc.a04_go(r, G42_TRENCH, tol=1.5, limit=400)
    g42_climb(r)
    rc.a04_go(r, [(400.0, 214.0), (400.0, 211.0)], tol=1.0, limit=300)
    with r.calm():
        rc.l19_climb(r, 400.0, 210.0, math.pi)
        rc.a13_settle(r, 3)
        rc.approach(r, 405.0, 204.5, tol=0.8, magnitude=0.4)
    if r.rows[-1]['pos'][1] < 165:
        raise RuntimeError('not on the bridging crate: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g45_plane': lambda r: g45_plane(r), '_g45_hold': lambda r: g45_hold(r),
                    '_g45_deck': lambda r: g45_deck(r), '_g45_trench': lambda r: g45_trench(r),
                    '_g45_south': lambda r: g45_south(r), '_g45_north': lambda r: g45_north(r)})
S28D = ('_g45_deck', '_g45_trench', '_g42_exit')


def s28d_done(seg, r, s):
    """AREA14 entry 1 with Gary's bomb, shells >= 20 (g[4] taken) and the rifle reserve >= 120 (the refill)."""
    import struct
    row = r.rows[-1]
    sh, res = shells(r), struct.unpack_from('<h', r.s.read(0x810CB4, 4))[0]
    ok = row['area'][:2] == '0e' and rc.in_control(row) and c64(r, 0x28) != 0 and sh >= 20 and res >= 120
    return ok, (f'AREA14 entry 1: shells {sh}, rifle reserve {res}' if ok else
                f'not done (shells {sh}, reserve {res}): ' + rc.summary(row))


# ---- S29: AREA14 entry 1 -> [6] -> AREA17 (GUIDED-20) ----
# AREA14 entry 1 (757.7, 705.1, 860.5) is the plane's cabin floor; [4] (0x823E30: flag 0x3F, CC3 0x18) plays there
# with item 0x28 held. [6] (0x825FD0 at (229.5, 680, 1202.8)) is usable only while C64 0x28 is held: the Use point
# (222.5, 680.1, 1185.1), r 7, h 20, facing about -1.85; script 0x828120, its op09 0x825C40 requests AREA17 entry 0.
# The way: west off the cabin floor (the hull walls 0x51 end at the floor, y 705; the ground is 689..690), the
# G41_TO_HULL line back, AREA14_PLATEAU south to the top, then west along the top floor (679..680; z <= 1228 west of
# x 460, heightmap.py --below) to the Use point.
G44_CABIN_OUT = [(745.0, 862.0), (728.0, 868.0), (712.0, 868.0)]
G44_TO_TOP = [(705.0, 880.0), (696.0, 900.0), (702.0, 930.0), (700.0, 975.0), (650.0, 985.0), (600.0, 990.0),
              (538.0, 990.0), (526.0, 1040.0), (517.0, 1080.0), (492.0, 1122.0), (468.0, 1150.0), (470.0, 1205.0)]
# west of x 285 a curved wall (681..695, heightmap.py --walls) runs from (281, 1198) south-west to (200, 1165), and [6]'s
# base rings (221..236, 1195..1210): the Use point lies between them, reached north of the wall
# something the EMCL does not hold stops the walk at x 260 below z 1205 (scouts.g20_paths): pass it at z 1210
G44_WEST = [(452.0, 1212.0), (400.0, 1214.0), (330.0, 1214.0), (275.0, 1210.0), (260.0, 1210.0), (245.0, 1210.0),
            (235.0, 1195.0), (224.0, 1187.0)]
G44_USE = (222.5, 1185.1, -1.85)


def g44_arrive(r):
    """AREA14 entry 1: [4]'s script played out (item 0x28 held), control back in the cabin."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    r.until(lambda row: row['area4'][:2] == '0e' and rc.in_control(row), 6000)
    rc.a13_settle(r, 5)


def g44_out(r):
    """West off the cabin floor onto the ground, then the line back to the top (G44_TO_TOP)."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    path = G44_TO_TOP
    if r.rows[-1]['pos'][1] > 700:
        rc.sixteenth_run(r, G44_CABIN_OUT, tol=2.5, limit=300)
    else:          # [4]'s script walks the player out of the cabin (GUIDED-20: to (709.5, 687.2, 946.6))
        path = G44_TO_TOP[3:]
    r.monitor.log('ground', pos=[round(v, 1) for v in r.rows[-1]['pos']])
    rc.sixteenth_run(r, path, tol=2.5, limit=400)


def g44_ride(r):
    """West along the top to [6]'s Use point, one Cross facing G44_USE's yaw: script 0x828120, AREA17 entry 0."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.sixteenth_run(r, G44_WEST, tol=2.5, limit=400)
    x, z, yaw = G44_USE
    with r.calm():
        for _ in range(4):
            rc.a04_go(r, [(x, z)], tol=1.0, limit=200)
            r.set_pad(0)
            r.step(4)
            rc.a13_face(r, yaw, tol=0.12)
            r.press('CROSS', 2)
            try:
                r.until(lambda row: row['spad'][2:4] != '00' or row['area4'][:2] != '0e', 90)
                break
            except TimeoutError:
                continue
        r.until(lambda row: row['area4'][:2] == '11' and rc.in_control(row), 8000)
        rc.a13_settle(r, 5)


EXTRA_BEATS.update({'_g44_arrive': lambda r: g44_arrive(r), '_g44_out': lambda r: g44_out(r),
                    '_g44_ride': lambda r: g44_ride(r)})
S29 = ('_g44_arrive', '_g44_out', '_g44_ride')
G47_CABIN_WAIT = 150   # GUIDED-23 scouts.g23_s29search from the cabin (re-entry line): wait 0 two hits (death at 35), 150 none


def g47_cabin(r):
    """The cabin floor after the AREA18 re-entry line ([4] does not play again): G47_CABIN_WAIT idle ticks while the
    beasts move off the hull corner (they reach it at once otherwise)."""
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    r.set_pad(0)
    r.idle(G47_CABIN_WAIT)


EXTRA_BEATS['_g47_cabin'] = lambda r: g47_cabin(r)
S29B = ('_g44_arrive', '_g47_cabin', '_g44_out', '_g44_ride')


# ---- S30: AREA17, Roger (GUIDED-22, FULL_RUN_PLAN 29 / 30 / 31) ----
# The roof (FULL_RUN_PLAN 30, the live grid): Roger's disc (y 220, r ~94 round (340, 270)) inside a moat 40 below (death),
# a ring walkway (r ~150..190) with raised arcs north (z 410..460) and south (z 80..150). The one way found onto the
# disc: north along the ring, two ledge climbs onto the north arc, east along it, down the narrow ramp (372, 400) ->
# (362, 360). START during the intro skips it (control 62 ticks later at (156.5, 220, 300)).
A17_RING = [(160.0, 330.0), (175.0, 360.0), (195.0, 385.0), (205.0, 392.0)]
A17_CLIMB1 = (207.5, 392.0, math.pi / 2)
A17_CLIMB2 = (219.5, 396.5, 0.785)
A17_ARC = [(240.0, 410.0), (260.0, 440.0), (300.0, 440.0), (360.0, 434.0), (380.0, 430.0)]
A17_RAMP = [(372.0, 400.0), (366.5, 376.5)]


def a17_walk(r, pts, limit: int = 400) -> None:
    """Walk each point in turn (full stick, within 2); a missile's knockback is waited out, then the walk goes on."""
    for x, z in pts:
        for _ in range(limit):
            row = r.rows[-1]
            if math.hypot(row['pos'][0] - x, row['pos'][2] - z) < 2.0:
                break
            if row['spad'][2:4] != '00' or row['ui'][2:4] != '00' or row['m1F0'] in (0x3E, 0x41):   # knockback, scene
                r.set_pad(0)       # (a walk's own actions 1 / 5 are not waited out: GUIDED-23, in_control stuttered it)
                r.step(1)
                continue
            r.stick_toward(x, z, 1.0)
            r.step(1)
        else:
            raise RuntimeError(f'({x}, {z}) not reached: ' + rc.summary(r.rows[-1]))
    r.set_pad(0)
    r.step(2)


def g46_skip(r):
    """AREA17 entry 0: the load (area4 11000011), START during [30]'s intro (the skip, FULL_RUN_PLAN 30), control
    at (156.5, 220, 300) with Roger's actor live and the fight on (D_00810805 >= 3)."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    r.set_pad(0)
    r.until(lambda row: row['area4'] == '11000011' and row['m1F0'] == 0x41, 4000)   # the intro (action 0x41) runs
    r.idle(60)            # GUIDED-23: START before 0x41 (120 ticks after the load) was not taken: the full intro played
    r.press('START', 2)
    r.until(lambda row: rc.in_control(row) and sc.g21_roger(r) and r.s.read(0x810804, 4)[1] >= 3, 6000)
    rc.a13_settle(r, 3)


def g46_ring(r):
    """North along the ring, the two ledge climbs onto the north arc, east along it, down the ramp to its foot's
    waiting point (366.5, 376.5) (108 from the centre: far, out of the beams)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        a17_walk(r, A17_RING)
        rc.l19_climb(r, *A17_CLIMB1)
        rc.a13_settle(r, 3)
        if r.rows[-1]['pos'][1] < 230:
            raise RuntimeError('the block not climbed: ' + rc.summary(r.rows[-1]))
        rc.l19_climb(r, *A17_CLIMB2)
        rc.a13_settle(r, 3)
        if r.rows[-1]['pos'][1] < 250:
            raise RuntimeError('the north arc not climbed: ' + rc.summary(r.rows[-1]))
        a17_walk(r, A17_ARC)
        a17_walk(r, A17_RAMP)


A17_CLIPS = (0, 10, 20, 75)
G46_HEAL_BELOW = 50.0   # the ring costs two missile hits (35 -> 15, GUIDED-23): one recovery A on the ramp before the fight


def g46_heal(r):
    """Recovery A from the status screen on the ramp's waiting point (section 30: it worked there twice)."""
    rc.use_sixteenth_sampler(r)
    if r.monitor.read().hp > G46_HEAL_BELOW or not r.s.read(0x810C80, 8)[2]:
        return
    use_healing(r, 0x1E, clips=A17_CLIPS)     # on the roof the idle clip is 10 (GUIDED-23: a13_settle never ended)
    settle_clips(r, 3, A17_CLIPS)


EXTRA_BEATS.update({'_g46_skip': lambda r: g46_skip(r), '_g46_ring': lambda r: g46_ring(r),
                    '_g46_heal': lambda r: g46_heal(r)})


S27A = ('k01_03_item19',)
S27B = ('_g39_tag2',)    # one Cross where the walk stops (FULL_RUN_PLAN 25)
S23F = ('_g27_creature', '_g27_items')
S25A = ('_g31_door14', '_g31_ladder', '_g31_reader9', '_g31_door10', '_g31_items', '_g31_back')
S25B = ('_g32_conveyor', '_g33_seal', '_g33_door22', '_g34_bridge', '_g34_tunnel')


def s22_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '13' and rc.in_control(row) and c64(r, 0x35) != 0 and \
        r.s.read(0x810CC0, 0x60)[3 + 0x15] != 0
    return ok, 'AREA19 sub 1 entry 4, dog tag 9, CC3 0x15' if ok else 'not done: ' + rc.summary(row)


def s28z_done(seg, r, s):
    row = r.rows[-1]
    sn = r.monitor.read()
    ok = row['area'][:2] == '0e' and rc.in_control(row) and row['pos'][1] > 670 and sn.inf <= 40
    return ok, 'AREA14 top, booster A g[8] used' if ok else 'not done: ' + rc.summary(row)


def s28b_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '0e' and rc.in_control(row) and c64(r, 0x28) != 0
    return ok, "AREA14 entry 1 with Gary's bomb (C64 0x28)" if ok else 'not done: ' + rc.summary(row)


def done_item(item: int, what: str):
    def done(seg, r, s):
        row = r.rows[-1]
        ok = c64(r, item) != 0 and rc.in_control(row)
        return ok, what if ok else f'not {what}: {rc.summary(row)}'
    return done


# ---- S30 (2): Roger (GUIDED-24, FULL_RUN_PLAN 33) ----
# scouts.g48_fight: OUT on the ramp until his first rest after a ranged attack, then every shell from the disc:
# after each knockdown run to the far side of the centre (78 out), turn to him, R2, pre-aim hull record 1, fire as
# he charges in (within 55, ctl+0x52 = 0). The decisions were searched by fork checkpoints (scout g24_f13) and
# replay straight (scout g24_p1: the same ticks): one missile dodge, six shells (five x5 175 and the last 125).
G48_PLAN = ['m1', '1/12', '1/8', '1/16', '1/12', '1/16', '1/12']
G48_KNIFE = (340.0, 276.0, math.pi)        # the stand point north of the knife (340, 269), facing it
G48_TAG14 = (400.0, 284.0, math.pi / 2)    # west of dog tag 14 (407, 284), facing it


def g48_fight(r):
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    o = sc.g48_fight(r, plan=G48_PLAN, tol=0.12)
    if o['end']['hp'] > 0:
        raise RuntimeError(f"Roger lives: {o['end']['hp']} HP, shots {o['shots']}")


def g48_knife(r):
    """His death script (the player held in action 0x41), then Roger's knife (C64 0x2C) and dog tag 14 (0x3A)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        r.set_pad(0)
        r.until(lambda row: row['m1F0'] == 0x41, 1500)
        r.until(lambda row: len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:]), 3000)
    take_item(r, *G48_KNIFE, "Roger's knife", require=True)
    take_item(r, *G48_TAG14, 'dog tag 14', require=True)


EXTRA_BEATS.update({'_g48_fight': lambda r: g48_fight(r), '_g48_knife': lambda r: g48_knife(r)})


def s30b_done(seg, r, s):
    """Roger dead (his actor's HP 0), the knife and dog tag 14 held, in control on the roof."""
    row = r.rows[-1]
    ok = row['area4'] == '11000011' and rc.in_control(row) and c64(r, 0x2C) != 0 and c64(r, 0x3A) != 0
    return ok, ("Roger dead; the knife and dog tag 14 held" if ok else
                f'not done (knife {c64(r, 0x2C)}, tag 14 {c64(r, 0x3A)}): ' + rc.summary(row))


# ---- S30 (3): the east ring, tag 15, recovery A g[5], the Major [34], the harness, the cable (GUIDED-25) ----
# The live grid (scouts.g18_grid at g47's end): the disc reaches the east ring only by the outer ring walkway. Up the
# ramp's middle line (G48_LINE) to the north arc (y 258..260), east along it south of the 272 block (x 402..414,
# z 436..460), off its east edge at z ~443 (a 40 drop) onto the ring (y 219.9, 10..15 wide along x), round it
# south-east on its middle line onto the east ring (y 220, x 496..536, z 240..346). The cable: a floor of attribute
# 0x20 (504.5..520.5, y 229.5, z 196.8..210.5) under a cable polygon of attribute 0x3C (y 254.2); 0015D4C0 case 0x20
# starts state 0x16 (0016BC40) on the action press with the harness (C64 0x18) held; its end sets D_00810835, which
# [38] turns into AREA11 entry 3 (the point of no return).
A17_DISC_TO_RAMP = [(390.0, 300.0), (370.0, 335.0), (361.0, 357.0)]
A17_RAMP_UP = [(364.5, 368.5), (366.5, 376.5), (369.0, 387.0), (372.0, 398.0), (375.0, 407.5), (377.5, 416.0),
               (380.0, 430.0)]
A17_ARC_EAST = [(388.0, 426.5), (400.0, 426.0), (410.0, 429.0), (418.0, 433.0), (426.0, 439.0), (434.0, 443.0)]   # south of crate slot 24 (395.7, 433.1)
A17_DROP = (446.0, 444.0)
A17_RING_EAST = [(456.0, 436.0), (467.0, 428.0), (477.0, 420.0), (484.5, 412.0), (492.0, 404.0), (499.0, 396.0),
                 (505.5, 388.0), (510.5, 380.0), (515.0, 372.0), (519.5, 364.0), (524.0, 356.0), (525.0, 346.0),
                 (518.0, 336.0)]


def a17_line(r, pts, tol: float = 2.0, limit: int = 400, scene_stop: bool = False) -> None:
    """Walk each point in turn on a narrow floor: full stick, half within 8 (a full stick overshoots and turns,
    GUIDED-24); a knockback or a scene is waited out. Raises when a point is not reached or the player falls
    below the roof (y < 200)."""
    for x, z in pts:
        walked = held = 0
        while True:
            row = r.rows[-1]
            p = row['pos']
            if p[1] < 200.0:
                raise RuntimeError(f'fell off at ({x}, {z}): ' + rc.summary(row))
            dd = math.hypot(p[0] - x, p[2] - z)
            if dd < tol:
                break
            if walked >= limit or held >= 8000:
                raise RuntimeError(f'({x}, {z}) not reached: ' + rc.summary(row))
            if scene_stop and row['m1F0'] == 0x41 and row['spad'][2:4] != '00':
                r.set_pad(0)     # a scene took the player: the caller handles it
                return
            if row['spad'][2:4] != '00' or row['ui'][2:4] != '00' or row['m1F0'] in (0x3E, 0x41):
                r.set_pad(0)     # a knockback or a scene (the ticks do not count toward the walk's limit)
                r.step(1)
                held += 1
                continue
            r.stick_toward(x, z, 1.0 if dd > 8 else 0.5)
            r.step(1)
            walked += 1
    r.set_pad(0)
    r.step(2)


# The post-fight line (GUIDED-25, scouted): the disc's east panel is [33]'s area (410..436 x 235..305): entering it
# (with flag 0x2D) sets D_00810786, [34]'s scene 0x8275E0 (about 1,950 ticks) brings the bridge [37] (flag 0x2E) from
# the disc's east edge to the east platform along z 270 (y 219.4). [34]'s area (496..532 x 239..310) starts script
# 0x827A40 (its dialogue needs Cross; Gary's bomb C64 0x28 taken, D_00810807 = 1). Talking to [36] (the console at
# (542.9, 245.6, 277.5)) sets D_00810807 = 2: [34]'s script 0x828050 gives C64 0x2B (the disk) and CC3 0x19 and
# drops the harness C64 0x18 (group 0x826560) at (511.5, 220.3, 316.5).
A17_TO_PANEL = [(420.0, 270.0)]
A17_BRIDGE = [(440.0, 270.0), (460.0, 270.0), (480.0, 270.0), (500.0, 270.0)]
# [36]'s use test (00183EF0, kind 4, params 0x828E30 = 10 / 20 / pi/2): within 10 of it, |dy| <= 20, the player facing
# -x. It stands on a desk inside a booth (x 537..575, z 255.8..304, y 240, ceiling 269) whose only opening is the
# east side (x 575, z 267.4..304); recovery A g[5] lies inside it too. The booth floor joins the slope (x 536..557,
# z 238..252: 222 -> 240) by the y-240 strip east of it (x 557..606).
A17_TO_BOOTH = [(520.0, 262.0), (530.0, 244.0), (545.0, 244.0), (560.0, 246.0), (585.0, 248.0), (586.0, 285.0),
                (572.0, 285.0)]
A17_RECA = (572.2, 265.0, math.pi)                 # north of recovery A g[5] (572.2, 240.4, 258), facing -z
A17_CONSOLE = (551.2, 279.0, -math.pi / 2)         # (550.5 was not reached: blocked) east of [36] (542.9, 245.6, 277.5), facing -x
A17_FROM_BOOTH = [(572.0, 285.0), (586.0, 285.0), (585.0, 248.0), (560.0, 246.0), (545.0, 244.0), (530.0, 244.0),
                  (515.0, 280.0)]
A17_HARNESS = (511.5, 310.0, 0.0)                  # south of the harness (511.5, 220.3, 316.5), facing +z
A17_TO_TAG15 = [(515.0, 260.0), (520.0, 240.0), (515.0, 228.0), (508.0, 218.0)]
A17_TAG15 = (501.5, 215.6, -math.pi / 2)           # east of dog tag 15 (495, 228.2, 215.6), facing -x
A17_CABLE = (510.0, 204.5)                         # on the 0x20 pad, under the 0x3C cable (x 501..517, z 202.4..206.6)


def a17_scene(r, limit: int = 12000, every: int = 40) -> int:
    """Wait until control has held 40 ticks; while a scene holds the player (action 0x41 with the selector set) a
    Cross every `every` ticks advances its dialogue (GUIDED-25: [34]'s script waits on it). Returns the ticks."""
    f0 = r.rows[-1]['f']
    n = 0
    r.set_pad(0)
    while not (len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:])):
        if r.rows[-1]['f'] - f0 > limit:
            raise RuntimeError('the scene did not end: ' + rc.summary(r.rows[-1]))
        row = r.rows[-1]
        n += 1
        lg = getattr(r, 'scene_log', None)
        if lg is not None and (not lg or lg[-1][1:] != (row['ui'], row['spad'], row['m1F0'])):
            lg.append((row['f'], row['ui'], row['spad'], row['m1F0']))
        if row['ui'][2:4] == '03':      # an item page (the disk given): closed with Triangle, as take_item; then
            r.idle(90)                  # wait for it to close (a second Triangle opened the status screen)
            r.press('TRIANGLE', 2)
            r.until(lambda x: x['ui'][2:4] != '03', 240)
        elif n % every == 0 and row['m1F0'] == 0x41 and row['spad'][2:4] != '00':
            r.press('CROSS', 2)
        else:
            r.set_pad(0)
            r.step(1)
    return r.rows[-1]['f'] - f0


def a17_scene_to(r, area: str, limit: int = 12000, every: int = 40) -> None:
    """A scene that changes the area: its dialogue advanced as a17_scene (a Cross every `every` ticks while a line
    waits), until area `area` and control."""
    f0 = r.rows[-1]['f']
    r.set_pad(0)
    while r.rows[-1]['area'][:2] != area:
        if r.rows[-1]['f'] - f0 > limit:
            raise RuntimeError(f'area {area} not reached: ' + rc.summary(r.rows[-1]))
        row = r.rows[-1]
        if (row['f'] - f0) % every == every - 1 and row['m1F0'] == 0x41 and row['spad'][2:4] != '00':
            r.press('CROSS', 2)
        else:
            r.set_pad(0)
            r.step(1)
    a17_scene(r, every=every)


def g49_major(r):
    """Into [33]'s area: [34]'s first scene (the bridge); across the bridge into [34]'s area: his scene (the bomb)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        a17_line(r, A17_TO_PANEL, scene_stop=True)
        a17_scene(r)
        if r.s.read(0x810784, 4)[2] != 0xFF:
            raise RuntimeError("[34]'s first scene did not run: " + rc.summary(r.rows[-1]))
        a17_line(r, A17_BRIDGE, scene_stop=True)
        a17_scene(r)
    if c64(r, 0x28):
        raise RuntimeError("Gary's bomb not taken: " + rc.summary(r.rows[-1]))


def g49_booth(r):
    """Into the booth: recovery A g[5], then the console [36] (D_00810807 = 2): [34]'s scene gives the disk and drops
    the harness."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        a17_line(r, A17_TO_BOOTH)
    take_item(r, *A17_RECA, 'recovery A g[5]', require=True)
    with r.calm():
        rc.a04_use(r, *A17_CONSOLE, lambda row: not rc.in_control(row))
        a17_scene(r)
    if r.s.read(0x810804, 4)[3] != 0xFF or not c64(r, 0x2B):
        raise RuntimeError(f'the harness scene did not run (807 {r.s.read(0x810804, 4)[3]:#x}): ' + rc.summary(r.rows[-1]))


def g49_items(r):
    """Out of the booth, the harness (C64 0x18), dog tag 15 (C64 0x3B)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        a17_line(r, A17_FROM_BOOTH)
    take_item(r, *A17_HARNESS, 'the harness', require=True)
    with r.calm():
        a17_line(r, A17_TO_TAG15)
    take_item(r, *A17_TAG15, 'dog tag 15', require=True)


def g49_cable(r):
    """The point of no return: Roger's knife (0x2C) and dog tags 14 / 15 (0x3A / 0x3B) and the harness (0x18) must be
    held. Then onto the 0x20 pad under the cable, the action press (0015D4C0 case 0x20: state 0x16, 0016BC40), the
    ride; its end sets D_00810835 and [38] requests AREA11 entry 3."""
    rc.use_sixteenth_sampler(r)
    miss = [hex(k) for k in (0x2C, 0x3A, 0x3B, 0x18) if not c64(r, k)]
    if miss:
        raise RuntimeError(f'not held before the cable: {miss}')
    with r.calm():
        a17_line(r, [A17_CABLE], tol=1.0)
        r.set_pad(0)
        r.step(10)
        for _ in range(4):
            r.press('CROSS', 2)
            r.step(20)
            if r.s.read(0x810834, 4)[1] or r.rows[-1]['m1F0'] in (0x29, 0x41) or r.rows[-1]['area'][:2] != '11':
                break       # in AREA17 0016BC40 sets D_00810835 at once (state 0x63); [38]'s script follows
        else:
            raise RuntimeError('the cable ride did not start: ' + rc.summary(r.rows[-1]))
        a17_scene_to(r, '0b')


EXTRA_BEATS.update({'_a11_fan_exit': lambda r: a11_fan_exit(r)})
EXTRA_BEATS.update({'_g49_major': lambda r: g49_major(r), '_g49_booth': lambda r: g49_booth(r),
                    '_g49_items': lambda r: g49_items(r), '_g49_cable': lambda r: g49_cable(r)})
S30C = ('_g49_major', '_g49_booth', '_g49_items', '_g49_cable')



# GUIDED-27 (S31 on): helpers that accept the hurt idle clip 20 (at 55 health standing plays clip 20, so rc.settle /
# rc.face / rc.climb, which wait for clip 0, time out).
def face_c(r, yaw: float, tol: float = 0.12, limit: int = 40) -> None:
    """rc.face, settling with clips 0 or 20."""
    for _ in range(limit):
        row = r.rows[-1]
        diff = (yaw - row['yaw'] + math.pi) % (2 * math.pi) - math.pi
        if abs(diff) <= tol:
            break
        px, _py, pz = row['pos']
        r.stick_toward(px + 100 * math.sin(yaw), pz + 100 * math.cos(yaw), 0.6)
        r.step(1)
    r.set_pad(0)
    settle_clips(r, 10, (0, 20))


def climb_c(r, yaw: float, push: int = 0) -> None:
    """A Cross ledge climb facing `yaw` (the player's ledge fallback: action 8), after `push` ticks of half stick
    into the face; raises when none starts."""
    px, _py, pz = r.rows[-1]['pos']
    for _ in range(push):
        r.stick_toward(px + 100 * math.sin(yaw), pz + 100 * math.cos(yaw), 0.5)
        r.step(1)
    face_c(r, yaw)
    r.press('CROSS', 2)
    for _ in range(30):
        if r.rows[-1]['m1F0'] == 8:
            break
        r.step(1)
    else:
        raise RuntimeError(f'no climb facing {yaw:.2f}: ' + rc.summary(r.rows[-1]))
    r.until(rc.in_control, 300)
    r.set_pad(0)
    settle_clips(r, 10, (0, 20))


def run_jump(r, tx: float, tz: float, axis: str, below: bool, v: float) -> None:
    """A running jump toward (tx, tz): full stick until pos[axis] passes v (below or above), Cross (action 0x0C),
    held until the landing has ended."""
    ax = 0 if axis == 'x' else 2
    for _ in range(300):
        p = r.rows[-1]['pos'][ax]
        if (p < v) if below else (p > v):
            break
        r.stick_toward(tx, tz)
        r.step(1)
    else:
        raise RuntimeError(f'the jump edge {axis} {v} not reached: ' + rc.summary(r.rows[-1]))
    r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
    r.step(2)
    r.set_pad(0, r.pad_state[1], r.pad_state[2])
    r.until(lambda row: row['m1F0'] == 0x0C, 10, 0, r.pad_state[1], r.pad_state[2])
    if r.rows[-1]['m1F0'] != 0x0C:
        raise RuntimeError('no running jump: ' + rc.summary(r.rows[-1]))
    r.until(lambda row: row['m1F0'] not in (0x0C, 0x0F), 240, 0, r.pad_state[1], r.pad_state[2])
    r.set_pad(0)
    r.step(10)
    if not rc.in_control(r.rows[-1]):
        a17_scene(r)        # a scene started by the landing (GUIDED-27: AREA11's west tower top)
    settle_clips(r, 10, (0, 20))


def walk_c(r, pts, tol: float = 1.5, limit: int = 600, floor: float = -1e9) -> None:
    """Walk each point (full stick, half within 6); raises when blocked 45 ticks, not reached or below `floor`."""
    for x, z in pts:
        hist = []
        for _ in range(limit):
            p = r.rows[-1]['pos']
            if p[1] < floor:
                raise RuntimeError(f'fell below {floor} toward ({x}, {z}): ' + rc.summary(r.rows[-1]))
            dd = math.hypot(p[0] - x, p[2] - z)
            if dd <= tol:
                break
            r.stick_toward(x, z, 1.0 if dd > 6 else 0.5)
            row = r.step(1)
            hist.append((row['pos'][0], row['pos'][2]))
            if len(hist) > 45 and math.dist(hist[-1], hist[-45]) < 0.3:
                raise RuntimeError(f'blocked toward ({x}, {z}): ' + rc.summary(r.rows[-1]))
        else:
            raise RuntimeError(f'({x}, {z}) not reached: ' + rc.summary(r.rows[-1]))
    r.set_pad(0)
    r.step(2)


def a11_fan(r) -> int:
    """The pool slot of AREA11's exit fan: behaviour 0x827630 with unit byte +0x2E == 1 (route_capture's beat 15
    called it record [2]; the pool differs on the return visit, so it is found live)."""
    import struct
    for slot in range(64):
        a = 0x7A5640 + slot * 0x2F0
        b = r.s.read(a, 0x30)
        if struct.unpack_from('<I', b, 0x10)[0] == 0x827630 and b[0x2E] == 1:
            return a
    raise RuntimeError('the exit fan is not in the pool')


def a11_fan_exit(r) -> None:
    """The west tower top's exit (route_capture beat 15, read from 0x827630): fan [2] tests the player inside
    y 280..320, x 318..340, z < 156; with Roger's departure done (D_00810758[0] = 0xFF) it requests
    001B0C60(1, 1, 4) itself: AREA01 sub 1, entry 4. Under the fan (z < 166.5) its fast spin blows the player
    back, so the walk starts at the slow window (+5 phase 1, the +0x28 wait >= 55)."""
    import struct
    with r.calm():
        _a11_fan_exit(r, struct)


def _a11_fan_exit(r, struct) -> None:
    fan = a11_fan(r)
    walk_c(r, [(331.0, 177.0), (329.5, 172.0)], tol=0.8)
    for _ in range(400):
        b = r.s.read(fan, 0x30)
        if b[5] == 1 and struct.unpack_from('<h', b, 0x28)[0] >= 55:
            break
        r.set_pad(0)
        r.step(1)
    else:
        raise RuntimeError('the fan never slowed: ' + rc.summary(r.rows[-1]))
    for _ in range(300):
        row = r.rows[-1]
        if row['area'][:2] != '0b' or row['spad'][2:4] != '00':
            break               # the area request's scene (action 0x41) holds the player
        if row['m1F0'] == 0x3E:
            raise RuntimeError('blown back by the fan: ' + rc.summary(row))
        r.stick_toward(329.5, 140.0)
        r.step(1)
    r.set_pad(0)
    r.until(lambda row: row['area'][:2] == '01', 3000)
    a17_scene(r)



def door_c(r, x: float, z: float, yaw: float, area: str, limit: int = 4000) -> None:
    """A door's Use (rc.a04_use: approach (x, z), face yaw, Cross, a grab's press retried), then the area load until
    area byte `area` (hex) and control held 40 ticks (a scene's dialogue advanced as a17_scene)."""
    with r.calm():
        a0 = r.rows[-1]['area4']
        rc.a04_use(r, x, z, yaw, lambda row: not rc.in_control(row))
        f0 = r.rows[-1]['f']
        r.set_pad(0)
        while r.rows[-1]['area'][:2] != area or r.rows[-1]['area4'] == a0:     # a room move changes the entry
            if r.rows[-1]['f'] - f0 > limit:
                raise RuntimeError(f'the door did not lead to area {area}: ' + rc.summary(r.rows[-1]))
            r.step(1)
        a17_scene(r)

# S31 (1) AREA11 again (GUIDED-27, scouted from g48's end; FULL_RUN_PLAN 35). Entry 3 (460, 269.65, 424) stands on the
# east 270 plateau's north part; the pipe (a 10-high box, attributes 0x4 / 0x46, from (448, 344) to (488, 376)) cuts
# it off from the south part, and a Cross ledge climb facing -z from (477, 380) gets onto it. Then route_capture's
# first-level line: the east pipe end climbed from the north (z 292, facing -z), the crevice jump (beat 12), the east
# tower's climb from the north block (beat 13's approach: goto (445, 178) from the landing; a straight approach stops
# at x 445 and Cross does nothing), the tower jump (beat 14; Roger is gone, a scene of about 1,000 ticks plays on
# the landing), the exit fan (beat 15; Roger's departure done, so the fan's box requests AREA01 sub 1 entry 4).
A11_PLATEAU = [(480.0, 424.0), (483.0, 400.0), (470.0, 385.0), (477.0, 386.0), (477.0, 380.0)]
A11_SOUTH = [(476.0, 356.0), (470.0, 320.0), (470.0, 292.0)]
A11_PIPE_END = [(475.0, 284.0), (484.0, 285.0), (485.0, 275.0), (477.0, 262.0)]


def g50_plateau(r):
    """From entry 3: the plateau's north part, the climb onto the pipe facing -z, down its south side, the east pipe
    end's climb, onto the plateau's south part, the crevice jump (Cross at z <= 249.5) onto the north block."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        walk_c(r, A11_PLATEAU)
        climb_c(r, math.pi)
        walk_c(r, A11_SOUTH)
        climb_c(r, math.pi, push=20)
        walk_c(r, A11_PIPE_END)
        face_c(r, math.pi)
        run_jump(r, 477.0, 150.0, 'z', True, 249.5)
    if r.rows[-1]['pos'][2] > 210 or r.rows[-1]['pos'][1] < 265:
        raise RuntimeError('the crevice jump fell short: ' + rc.summary(r.rows[-1]))


def g50_tower(r):
    """The east tower's climb (facing -x at about (444.5, 179.6), reached by route_capture's goto from the landing),
    the run west and the jump onto the west tower top (Cross at x <= 411.5); the landing's scene waited out."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        r.goto(445.0, 178.0, tol=0.7, magnitude=0.6, stuck_ok=True)
        r.set_pad(0)
        r.step(2)
        climb_c(r, -math.pi / 2)
        if r.rows[-1]['pos'][1] < 285:
            raise RuntimeError('not on the east tower top: ' + rc.summary(r.rows[-1]))
        walk_c(r, [(436.0, 190.0)])
        face_c(r, -math.pi / 2)
        run_jump(r, 300.0, 190.0, 'x', True, 411.5)
    if r.rows[-1]['pos'][0] > 360 or r.rows[-1]['pos'][1] < 285:
        raise RuntimeError('the tower jump fell short: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g50_plateau': lambda r: g50_plateau(r), '_g50_tower': lambda r: g50_tower(r)})
S31A = ('_g50_plateau', '_g50_tower', '_a11_fan_exit')


# S31 (2) AREA01 sub 1 -> AREA02 sub 1 (GUIDED-27, scouted). From entry 4 north along x 0 over the flat drawbridge
# (g34_bridge reversed) into entry 3's room; its east door (001BC350 at (50, 0, -220.5), Use facing +x) leads to
# AREA02 sub 1, the supply room (arrival (78, 0, -225)). There: the vaccine C64 0x20 g[1] (88.4, 9.7, -269.9), the
# bed [0] 00159620 (75, 0, -188.2; route_capture a02_s0_mts_bed: from (75, -195) facing +z, the HEALING page's
# prompt, Yes): health 100, infection 0. AREA01 sub 1 now holds four gunners 0x147390 (250) and two flyers
# 0x1383C0; none came near this line in the scouts.
A01_NORTH = [(0.0, -520.0), (0.0, -470.0), (0.0, -420.0), (0.0, -380.0), (0.0, -340.0), (0.0, -300.0),
             (10.0, -250.0), (20.0, -225.0)]
A02_VACCINE = (93.8, -270.1, -math.pi / 2)  # east of the vaccine g[1] (88.4, 9.7, -269.9), facing -x (the box stops x 93.66)


def g51_bridge(r):
    """Entry 4 north over the drawbridge to entry 3's room, its east door: AREA02 sub 1 (the supply room)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        walk_c(r, A01_NORTH)
    door_c(r, 44.0, -220.5, math.pi / 2, '02')
    if r.rows[-1]['area4'][2:4] != '01':
        raise RuntimeError('not the supply room: ' + rc.summary(r.rows[-1]))


def g51_bed(r):
    """Door [9] (001BC350 at (109, 0, -252.2), Use facing -z: a room move to sub 1 entry 3 (104, 0, -272.1), the
    south store behind the wall), the vaccine g[1], door [9] back (from the store side its kind-5 test centre is
    (104, -252.2), radius 10, facing +z), then the bed [0] with it: health 100, infection 0.
    The vaccine (C, GUIDED-29): record 0015AFA0, +8 = 3, so 00183EF0's archetype 3: XZ within 10 of (88.4, -269.9),
    the player 9.7 below it passes (|dy| <= 17 + 3.5), within 7 the bearing is not tested; the eye ray from y+16
    must not meet a 0x2800 face. One Cross from (93.8, -270.1) facing -x takes it (action 0x41); GUIDED-27's refusal
    was the tool's (rc.face / rc.settle wait for clip 0, at 55 health the player stands in clip 20)."""
    rc.use_sixteenth_sampler(r)
    door_c(r, 109.0, -246.0, math.pi, '02')
    with r.calm():
        walk_c(r, [A02_VACCINE[:2]], tol=0.6)
        face_c(r, A02_VACCINE[2], tol=0.06)
    take_here(r, 'the vaccine g[1]')
    if not c64(r, 0x20):
        raise RuntimeError('the vaccine C64 0x20 not held: ' + rc.summary(r.rows[-1]))
    with r.calm():
        settle_clips(r, 10, (0, 20))
        walk_c(r, [(104.0, -262.0), (105.0, -259.0)], tol=0.6)
        face_c(r, 0.0, tol=0.06)
        a0 = r.rows[-1]['area4']
        rc.use_press(r, lambda row: not rc.in_control(row))
        f0 = r.rows[-1]['f']
        r.set_pad(0)
        while r.rows[-1]['area4'] == a0:
            if r.rows[-1]['f'] - f0 > 4000:
                raise RuntimeError('door [9] back did not move the room: ' + rc.summary(r.rows[-1]))
            r.step(1)
        a17_scene(r)
        settle_clips(r, 10, (0, 20))
        walk_c(r, [(78.0, -205.0), (75.5, -200.0)], tol=0.6)
        for _ in range(60):         # half stick north to the bed's foot (it stops the walk at about z -198.9)
            if r.stick_toward(75.0, -195.0, 0.5) <= 0.6:
                break
            r.step(1)
        r.set_pad(0)
        r.step(2)
        face_c(r, 0.0, tol=0.06)
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['ui'][2:4] == '03' and row['ui'][10:12] == '04', 1500)
        r.idle(30)
        r.press('LEFT', 2, after=20)
        r.press('CROSS', 2)
        r.until(lambda row: row['hp'] >= 99.9 and row['inf'] == 0.0, 1500)
        r.until(rc.in_control, 1500)
        settle_clips(r, 10, (0, 20))


EXTRA_BEATS.update({'_g51_bridge': lambda r: g51_bridge(r), '_g51_bed': lambda r: g51_bed(r)})


# S31 (4) AREA02 again (GUIDED-29): the supply room's duct (a02_00_duct: the 0x37 square east of the bed, the crawl
# north and west; mid-crawl the load switches to the south tunnel), north through the junction (the car ran in g05:
# D_008107E1 = 0xFF), along the rails to the stopped car, over it (a02_03_over_wreck), the east platform, door [25]
# (unlocked in g05 by the panel [24]): AREA04 entry 0. Health 100 after the bed, so route_capture's clip-0 settles hold.
A02_TUNNEL_NORTH = [(33.0, -120.0), (30.0, -75.0), (38.0, -40.0), (60.0, -10.0), (100.0, 5.0)]
A02_TO_DOOR25 = [(330.0, 45.0), (380.0, 55.0), (425.0, 58.0), (425.0, 88.0), (440.2, 96.0)]


def g52_duct(r):
    """a02_00_duct from the bed: the duct square (93, -175.5) facing +z, the crawl; arrival in AREA02 entry 5."""
    rc.use_a02_sampler(r)
    with r.calm():
        rc.walk_path(r, [(100, -215), (103, -190), (100, -178)], tol=1.0)
        rc.approach(r, 93.0, -175.5)
        rc.face(r, 0.0, tol=0.05)
        rc.use_press(r, lambda row: row['m1F0'] in (0x2C, 0x2D) or row['p5'] in (0x18, 0x19, 0x1A))
        r.until(lambda row: row['m1F0'] == 0x2D, 400)
        r.idle(90)
        rc.a01_crawl(r)
        rc.a01_turn_crawl(r, -math.pi / 2)
        for _ in range(6):
            rc.a01_crawl(r)
            if r.rows[-1]['m1F0'] != 0x2D:
                break
        rc.next_control_kept(r, 3000, 60)
        rc.settle(r, 10)
    a4 = r.rows[-1]['area4']
    if a4[:2] != '02' or a4[4:6] != '05':
        raise RuntimeError('not at AREA02 entry 5: ' + rc.summary(r.rows[-1]))


def g52_wreck(r):
    """North through the south tunnel and the junction, east along the rails, over the stopped car onto the east
    platform (route_capture a02_03_over_wreck)."""
    rc.use_a02_sampler(r)
    rc.walk_path(r, A02_TUNNEL_NORTH, tol=1.5, limit=400)
    r.set_pad(0)
    rc.a02_beat_over_wreck(r)


def g52_door25(r):
    """The east platform to door [25] (001BB860, Use facing +z from (440.2, 103.5)), bugs cleared before each press
    (a02_panel's rounds): AREA04 entry 0."""
    rc.use_a02_sampler(r)
    rc.walk_path(r, A02_TO_DOOR25, tol=1.0, limit=300)
    r.set_pad(0)
    for attempt in range(6):
        clear_bugs(r)
        with r.calm():
            rc.approach(r, 440.2, 103.5, tol=0.5, magnitude=0.4)
            try:
                rc.face(r, 0.0, tol=0.05)
            except TimeoutError:
                if r.rows[-1]['m1F0'] not in rc.A04_GRABS:
                    raise
                rc.a04_shake(r)
                r.until(rc.in_control, 1200)
                continue
            r.press('CROSS', 2)
            try:
                r.until(lambda row: row['spad'][2:4] != '00' or row['m1F0'] == 0x41, 40)
                break
            except TimeoutError:
                r.until(rc.in_control, 1200)
    else:
        raise RuntimeError('door [25] not opened: ' + rc.summary(r.rows[-1]))
    r.set_pad(0)
    r.until(lambda row: row['area4'][:2] == '04', 2500)
    a17_scene(r)
    settle_clips(r, 30, (0, 20))


EXTRA_BEATS.update({'_g52_duct': lambda r: g52_duct(r), '_g52_wreck': lambda r: g52_wreck(r),
                    '_g52_door25': lambda r: g52_door25(r)})


# S31 (5) AREA04 sub 1 from entry 0 (GUIDED-29): B1's state holds from g20 (the lift [36] up: D_00810834 = 1; the
# platform [68] up: flag 0x65), so the consoles are skipped: west round the tower on the hall floor (a04_00's
# A04_HALL_WEST) to the lift's east side, the lift, the pillar, then S20's _b1_crate39 / _b1_boxes / _b1_jump /
# _b1_door44 unchanged: AREA03 sub 1 entry 0.
A04_ENTRY0_TO_LIFT = [(420.0, 345.0), (395.0, 330.0), (388.0, 290.0), (390.0, 250.0), (390.0, 220.0), (380.0, 200.0),
                      (377.5, 190.0)]


def g53_hall(r):
    """Entry 0 to the lift [36] (b1_walk: the monitor rocks and heals), the lift and the pillar (b1_lift_pillar's
    climbs)."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    res = {}
    if r.s.read(0x810834, 4)[0] != 1 or r.s.read(0x8107BC, 4)[1] != 1:
        raise RuntimeError('B1 not as g20 left it (the lift [36] / flag 0x65): ' + rc.summary(r.rows[-1]))
    b1_walk(r, A04_ENTRY0_TO_LIFT[:-1], tol=1.2)
    b1_walk(r, A04_ENTRY0_TO_LIFT[-1:], tol=1.2)
    if not sc.climb_until(r, res, 'clift', [((377.5, 190), (377.5, 182, math.pi))], 24):
        raise RuntimeError('the lift [36] not climbed: ' + rc.summary(r.rows[-1]))
    heal_a(r, 45.0, (0, 10, 20))
    if not sc.climb_until(r, res, 'cpillar', [((383.5, 177), (390, 177, math.pi / 2))], 50, push=15):
        raise RuntimeError('the pillar not climbed: ' + rc.summary(r.rows[-1]))
    heal_a(r, 45.0, (0, 10, 20))


EXTRA_BEATS.update({'_g53_hall': lambda r: g53_hall(r)})


def g54_duct(r):
    """S31 (5) (GUIDED-29): the duct from its mouth (a03e_tag13's entry: the square x 491.6..497.5, z 732..739, facing
    +x), east to x 556.9, then south to the hatch over door [26]'s room and its drop (tag 13 was taken in g21, so
    the z-840 branch is skipped)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        for _ in range(80):
            if r.rows[-1]['pos'][0] >= 491.8:
                break
            r.stick_toward(496, 735.5, 0.7)
            r.step(1)
        rc.a13_settle(r, 5)
        rc.a13_face(r, math.pi / 2)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x2C, 0x2D))
        r.until(lambda row: row['m1F0'] == 0x2D, 300)
        r.idle(90)
        crawl_to(r, 0, 556.9, 1)
        r.step(10)
        rc.a01_turn_crawl(r, math.pi)
        crawl_exit(r)
        rc.sixteenth_hatch_drop(r)


EXTRA_BEATS.update({'_g54_duct': lambda r: g54_duct(r)})
EXTRA_BEATS.update({'_g55_leapers': lambda r: g55_leapers(r)})


def curtain_cut(r, x: float) -> None:
    """The corridor's curtain (001C1030, z about 647.5) nearest `x`, found live, cut by one light melee
    (rc.sixteenth_cut) facing along the corridor toward it."""
    near = sorted((math.hypot(p[0] - x, p[2] - 647.5), n) for n, p in live_nodes(r, 0x1C1030))
    if not near or near[0][0] > 15:
        raise RuntimeError(f'no curtain near x {x}: ' + rc.summary(r.rows[-1]))
    node = near[0][1]
    px = r.rows[-1]['pos'][0]
    with r.calm():
        r.set_pad(0)
        r.step(8)
        rc.a13_face(r, math.pi / 2 if x > px else -math.pi / 2, tol=0.1)
        rc.sixteenth_cut(r, node)


def g56_slider29(r):
    """S32 (2) (GUIDED-31): from the band's south-east corner (497, 652) east along the corridor (z 647.5), the two
    curtains (001C1030, found live) cut by melee, the east room, the slider [29] (001BB860, id 0x84) facing +x from
    (749, 672): AREA03 sub 2 entry 0 (a03b_05_slider's way from x 600)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(530, 648), (600, 648), (628, 648)])
    r.set_pad(0)
    r.step(6)
    try:
        rc.sixteenth_run(r, [(631, 647.5)], tol=0.8, limit=60)
    except TimeoutError:
        pass                                    # the curtain stops the walk at x 632
    curtain_cut(r, 639.6)
    rc.sixteenth_run(r, [(666, 647.5)], tol=1.0, limit=120)
    curtain_cut(r, 677.0)
    rc.sixteenth_run(r, [(690, 648), (730, 672), (749, 672)], tol=1.2, limit=200)
    with r.calm():
        r.set_pad(0)
        r.step(8)
        rc.a13_settle(r, 3)
        rc.a13_face(r, math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row["spad"][2:4] != "00", tries=4)
        r.until(lambda row: row["area4"][:4] == "0302", 900)
        rc.a19c_until_control(r, 1500)


A03_SUB2_SOUTH = [(776, 680), (778, 693), (790, 692), (800, 670), (800, 640), (770, 634.5)]


def g56_tag10(r):
    """Dog tag 10 (AREA03 sub 2 g[0], (763.3, 25.1, 629.9)): the room's south part is closed from entry 0 by the
    block x 757.5..790.5, z 651.5..662.5 (EMCL attribute 3) and the bar x 780.5..783.5, z 661..687, so the walk goes
    round the bar's north end and the block's east end; the tag is taken facing -z from (764, 634.5) (the 0x51 wall
    at z 627.2 stands just south of it). Back the same way to the slider [5] (001BB860, id 0x88) from (764.5, 672)
    facing -x: AREA03 sub 1 entry 6, the east room (a03c_00_slider's press)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, A03_SUB2_SOUTH, tol=1.2, limit=300)
    take_item(r, 764.0, 634.5, math.pi, 'dog tag 10')
    if c64(r, 0x36) == 0:
        raise RuntimeError('dog tag 10 not taken: ' + rc.summary(r.rows[-1]))
    rc.sixteenth_run(r, A03_SUB2_SOUTH[-2::-1] + [(770, 673)], tol=1.2, limit=300, soft=True)
    with r.calm():
        r.set_pad(0)
        r.step(4)
        rc.a19d_go_rock(r, 764.5, 672, tol=0.5)
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, -math.pi / 2, tol=0.08)
        rc.a19_press_until(r, lambda row: row["spad"][2:4] != "00", tries=4)
        r.until(lambda row: row["area4"][:4] == "0301", 900)
        rc.a19c_until_control(r, 1500)


EXTRA_BEATS.update({'_g56_slider29': lambda r: g56_slider29(r), '_g56_tag10': lambda r: g56_tag10(r)})


def g57_west(r):
    """S32 (3) (GUIDED-31): sub 1 entry 6 (the east room, after the slider [5]) west along the corridor: the two
    curtains (back after the reload) cut from the east (a03c_01_duct's way), on west past door [26]'s side (the
    corridor's and the block's leapers stay dead: only the deck's and the east room's came back) to the band's
    south-east corner (497, 652)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(710, 655), (690, 648), (686, 647.5)], tol=1.0, limit=200)
    curtain_cut(r, 677.0)
    rc.sixteenth_run(r, [(660, 647.5), (648, 647.5)], tol=1.0, limit=200)
    try:
        rc.sixteenth_run(r, [(645, 647.5)], tol=0.8, limit=60)
    except TimeoutError:
        pass
    curtain_cut(r, 639.6)
    rc.sixteenth_run(r, [(600, 648), (560, 648), (530, 650), (497, 652)], tol=1.2, limit=300)


EXTRA_BEATS.update({'_g57_west': lambda r: g57_west(r),
                    '_g57_door25': lambda r: a03e_door25(r, ((474, 640), (462, 626), (445, 612), (436, 606)))})
EXTRA_BEATS.update({'_g58_sub0': lambda r: a03f_sub0(r, tag6=False)})   # tag 6 held since g21


def g58_lift(r):
    """S32 (4) (GUIDED-31): the lift [10] boarded without a stop (sub 0's leapers 6, 7 and 8 follow the walk about 30
    behind: a03f_lift's lw_walk into the car zig-zagged 280 ticks at the doorway and a leaper's grab and bite (-25)
    came first). From the sub-0 walk's end (541, 414): [12] only when the doors are shut (D_00275CA0 set), then
    calm straight to [10]'s use point (552.5, 417.5) (a19d_go_rock rocks a grab off), facing -2.356, Cross until the
    ride starts; the top as a03f_lift (the tunnel's centre line, the slider [15]: AREA19 entry 0)."""
    rc.use_sixteenth_sampler(r)
    for _ in range(8):
        if r.rows[-1]['spad'][2:4] != '00' or r.rows[-1]['area4'][:6] == '030003':
            break
        with r.calm():
            if r.s.read(0x275CA0, 4)[0] != 0:
                rc.a19d_go_rock(r, 533.5, 420.1, tol=0.6, limit=200)
                r.set_pad(0)
                r.step(3)
                rc.a13_face(r, 0.785, tol=0.1)
                r.press('CROSS', 2)
                r.step(30)
                continue
            # the car's south-west wall runs along x + z = 962 with the doorway between its posts at about
            # (542, 420.5) and (545, 417): through its middle heading north-east, then to the use point
            for x, z in ((539.5, 415.5), (543.5, 419.0), (548.0, 422.5), (552.5, 417.5)):
                rc.a19d_go_rock(r, x, z, tol=0.8 if (x, z) != (552.5, 417.5) else 0.6, limit=120)
            r.set_pad(0)
            r.step(2)
            rc.a13_face(r, -2.356, tol=0.1)
            r.press('CROSS', 2)
            for _ in range(40):
                r.step(1)
                if r.rows[-1]['spad'][2:4] != '00':
                    break
    else:
        raise TimeoutError('the button [10] not taken: ' + rc.summary(r.rows[-1]))
    with r.calm():
        r.until(lambda row: row['area4'][:6] == '030003', 1500)
        rc.a19c_until_control(r, 1500)
    a03f_top(r, (0, 10, 20))


EXTRA_BEATS.update({'_g58_lift': lambda r: g58_lift(r)})
S31B = ('_g51_bridge',)
# S31 (3) (GUIDED-29): the vaccine and the bed, the duct, the tunnel, over the car, door [25]: AREA04 entry 0. S31 (4):
# entry 0 to the lift [36], B1's upper level as S20, door [44]: AREA03 sub 1 entry 0.
S31C = ('_g51_bed', '_g52_duct', '_g52_wreck', '_g52_door25')
S31D = ('_g53_hall', '_b1_crate39', '_b1_boxes', '_b1_jump', '_b1_door44')
# S32 (GUIDED-31): AREA03 sub 1 -> dog tag 7 -> sub 2 (dog tag 10) -> sub 1 -> sub 0 -> the lift -> AREA19 entry 0.
S32A = ('_a03e_passage', '_g54_duct', '_a03e_door26', '_g55_leapers', '_a03e_tag7', '_g56_slider29')
S32B = ('_g56_tag10', '_g57_west', '_g57_door25')
S32C = ('_g58_sub0', '_g58_lift')


# -- S33 (GUIDED-33, FULL_RUN_PLAN 38): AREA19 entry 0 -> the tower -> AREA15 (Cindy takes the disk) --
# S21's a19f_ladder694 / a19f_tower53 as written ([53]'s item 0x24 is held, so the tower beat stops at the
# landing's edge); door [50]; the slider [13] to entry 1: 0x824990's script 0x824B40 (flag 0x30 = 0xFF) takes
# C64 0x2B (the disk), D_00810847 bit 2, CC3 0x1C. Then back west by the slider and door [14].

def g59_door14(r):
    """From the infirmary (entry 1 side, after Cindy's scene, about (958.5, 901)) west round the desk (x 942..948,
    z 901..909; a15e_bed's path reversed) to the slider [13] (to entry 2) and door [14]: AREA19 sub 1 entry 4."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(952.5, 900.5), (952.0, 908.0), (948.0, 912.5), (943.5, 912.5), (935.0, 912.5)], tol=0.8,
            answer=False)
    a15c_slider(r, east=False)
    rc.a19c_until_control(r, 2000, pred=lambda row: row['area4'][4:6] == '02')
    a15c_door14(r)


EXTRA_BEATS.update({'_g59_door14': lambda r: g59_door14(r)})


def g59_cindy(r):
    """a15c_cindy (the slider [13] to entry 1; the script plays with no input), then the disk must be gone:
    C64 0x2B = 0, CC3 0x1C held, D_00810847 bit 2 set (0x824B40, C)."""
    a15c_cindy(r)
    cc3 = r.s.read(0x810CC0, 0x60)[3 + 0x1C]
    bit = r.s.read(0x810844, 4)[3] & 4
    if c64(r, 0x2B) or not cc3 or not bit:
        raise RuntimeError(f'the disk scene did not finish: C64 0x2B {c64(r, 0x2B)}, CC3 0x1C {cc3}, bit {bit}')


EXTRA_BEATS.update({'_g59_cindy': lambda r: g59_cindy(r),
                    '_g59_tower': lambda r: a19f_tower53(r)})   # the Beta card is held: up to the landing only
S33A = ('_a19f_ladder694', '_g59_tower', '_a15c_door50', '_g59_cindy', '_g59_door14')
# S33 (2): S23's line again (g24, g25): the tower down, the ladder 694, the deck, the catwalk, door [25]; AREA03 sub 0
# entry 1, the lift down (the car stood at the top since g55), sub 0 to door [13] (the five leapers wake and
# follow at about 35; one pod strike), sub 1 to door [24]: AREA04 sub 1 entry 2.
S33B = ('a19e_s0_down694', '_g24_door25', 'a19e_07_door25', '_g25_lift_down', '_g25_door13', '_g25_door24')


def g60_balcony(r):
    """From the pillar top by the east balcony (g25_east's landing, about (489.6, 54.9, 162)) east and south
    along the balcony (g25_lift57's walk) past the lift [57], then g29_door43: door [43], AREA22 entry 0."""
    rc.use_sixteenth_sampler(r)
    lw_walk(r, [(510, 162), (540, 175), (552, 200), (552, 240)], answer=False)
    g29_door43(r)


EXTRA_BEATS.update({'_g60_balcony': lambda r: g60_balcony(r)})
# S33 (3): AREA04's upper level west -> east by g25's two running jumps (the bugs on the west balcony and the
# north strip bite: +12 infection each), the east balcony to door [43]; AREA22 (S07's a22_00 / a22_01); door [8]:
# AREA01 sub 1 entry 6 (S24D's line).
S33C = ('_g25_jump_north', '_g25_strip', '_g25_machine', '_g25_east', '_g60_balcony', 'a22_00_door7',
        'a22_01_corridor', '_g29_door8')



# -- S34 (GUIDED-35, FULL_RUN_PLAN 39): AREA01 sub 1 entry 6 -> AREA06 -> the beam's collapse -> AREA16 --------------

def g61_door15(r):
    """S07's a01u_02 for AREA01 sub 1 (door [15], 001BC350 model 0x03, id 6|0x80: AREA06 entry 0): from the gap jump's
    landing (about (130, -440)) south along the catwalk first (a01u_01's line; the catwalk event 0x82B590 played at
    g07), then west along its arm to the door (a straight line to (0, -670) hits the catwalk's east wall)."""
    rc.use_a01u_sampler(r)
    rc.next_long_frames(r)
    how = rc.a04_go(r, rc.A01U_CATWALK + rc.A01U_TO_DOOR19, until=lambda row: row['spad'][2:4] != '00')
    if how == 'until':                      # an event of this load (none expected): wait for control
        rc.next_control_kept(r, 6000, 60)
        how = rc.a04_go(r, rc.A01U_TO_DOOR19)
    if how != 'ok':
        raise RuntimeError('door [15] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a04_use(r, -103.5, -674.5, -math.pi / 2, rc.a04_program)
    r.until(lambda row: row['area4'][:2] == '06', 2500)
    rc.next_control_kept(r, 12000, 60)
    rc.settle(r, 30)
    if r.rows[-1]['area4'][:2] != '06':
        raise RuntimeError('not in AREA06: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g61_door15': lambda r: g61_door15(r)})
# S34 (1): S07's gap jump as written, then door [15]: AREA06 entry 0, which this load gives as sub 1 (no beam over the
# pit; FULL_RUN_PLAN 39 has the pit read and what was tried).
S34A = ('a01u_00_gap_jump', '_g61_door15')


# -- S34 (2) (GUIDED-36, FULL_RUN_PLAN 40): AREA06 sub 1 entry 0 -> the fallen beam -> the pit -> the slider [1] -> AREA16 --
# The east floor's rim is a 0x50 railing (movement admits 0x50) except the NE pad; the fallen beam (cell uid 0x24, record
# [30] 001C48C0, 44 polygon primitives, top y 25.7..39) lies across the pit's north end and its east end meets the east
# slope (class 0x10, a slide) at about x -214, y 25.7: a slide off the NE pad's west edge at z about -596 lands on the
# beam's top. The arc spawner 0x823580 ([28]) fires 90 frames of every 330 from (-255, 20, -635) (+5 = 1: active).
G62_ARCS: list = []


def arc_phase(r):
    """(+5, +0x1F0) of AREA06's arc spawner 0x823580: (0, n) calm with n frames left, (1, n) active."""
    import struct
    for node, _ in live_nodes(r, 0x823580):
        return r.s.read(node + 4, 4)[1], struct.unpack('<i', r.s.read(node + 0x1F0, 4))[0]
    return None


def arc_wait_calm(r, at_least: int, limit: int = 700) -> None:
    """Idle until the arcs are calm with at least `at_least` frames of the calm left (a fresh calm phase)."""
    for _ in range(limit):
        ph = arc_phase(r)
        G62_ARCS.append((r.rows[-1]['f'], ph))
        if ph is None or (ph[0] == 0 and ph[1] >= at_least):
            return
        r.step(1)
    raise RuntimeError('arcs: no calm phase in time')


def g62_beam(r):
    """AREA06 sub 1 entry 0 -> the NE pad (keeping moving past the tendril pad at (-168.2, -632)), a wait on the pad
    for a fresh calm phase of the arcs, then the stick toward (-260, -610) off the pad's west edge: the slide down the
    east slope lands on the fallen beam's top at about (-217, 26.6, -598.4); on along the beam to (-245, 25.7, -609.5)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    how = rc.a04_go(r, [(-165, -662), (-174, -640), (-176, -605), (-185, -596), (-196, -596)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the NE pad not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    arc_wait_calm(r, G62_CALM)
    for tgt, n in (((-260.0, -610.0), 90), ((-250.0, -612.0), 60)):
        for _ in range(n):
            r.stick_toward(*tgt)
            r.step(1)
    r.set_pad(0)
    rc.a13_settle(r, 3)
    p = r.rows[-1]['pos']
    if p[1] < 24.0 or p[0] > -235.0:
        raise RuntimeError('not on the fallen beam: ' + rc.summary(r.rows[-1]))


G62_CALM = 0


def g62_slider(r):
    """From the fallen beam's top at about (-245, 25.7, -609.5): south-west along its top (the branch at y 26.1, x -242..
    -257, z -622..-634), off its south tip onto the pit floor, south along the pit's west side (x -255: 24 from the pit
    gunner at (-230.8, 17, -678.9)), east round the box x -268..-250, z -720..-700 (top y 23) to the slider [1] (001BB860 model 0x3E at (-240, 20, -800.5), id 2|0x80, gate
    D_00810847 bit 2: set by the disk scene), Use facing -z: AREA16 entry 0."""
    rc.use_sixteenth_sampler(r)
    how = rc.a04_go(r, [(-246, -620), (-247, -632), (-250, -646), (-255, -690), (-246, -700), (-246, -722), (-250, -745),
                        (-243, -780)], tol=1.5,
                    limit=300)
    if how != 'ok':
        raise RuntimeError('the slider [1] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.l18_door(r, -240.0, -791.0, math.pi, '10')


EXTRA_BEATS.update({'_g62_beam': lambda r: g62_beam(r), '_g62_slider': lambda r: g62_slider(r)})
# S34 (2): AREA06 sub 1 entry 0 -> the NE pad, the slide onto the fallen beam, the pit, the slider [1]: AREA16 entry 0.
S34B = ('_g62_beam', '_g62_slider')


# -- S35 (GUIDED-39, FULL_RUN_PLAN 41): AREA16 sub 0, the water barrier. Counter 0x33 (D_0081080B): the pipe 0x8261A0
# ([11], (307.1, 185.7, 427.5)) sets bit 1 when hit while the player's melee link (*D_008102C8) is live; the cooling
# unit 0x8263D0 ([13], (318, 188.9, 504.2)) toggles bit 0 at frame 139 of its Use script; the water 0x825800 ([10])
# pushes the player back in x 297..311, z 400..466 below y 205 (knockback script 0x82A1C0 under z 455), and once
# (counter & 7) >= 3 freezes (state 0xC8, bit 2), then waits for a hit (+0x36): counter = flag 0x33 = 0xFF, open.
def a16_c33(r) -> int:
    return r.s.read(0x810808, 4)[3]


def g63_water(r):
    """AREA16 sub 0 entry 0: into the current to its closest point (z about 437), the light melee on the pipe (bit
    1; the current knocks the player back to z 472), Use the cooling unit facing +x (bit 0: frozen), then the
    light melee on the ice from its face (z about 476.7): counter 0x33 = 0xFF, the corridor south is open."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        if rc.a04_go(r, [(305, 470)], tol=1.0, limit=300) != 'ok':
            raise RuntimeError('the water not reached: ' + rc.summary(r.rows[-1]))
        for _ in range(46):
            r.stick_toward(305.0, 400.0)
            r.step(1)
        r.press('CIRCLE', 2)
        r.step(45)
        if not a16_c33(r) & 2:
            raise RuntimeError('the pipe not cut: ' + rc.summary(r.rows[-1]))
        rc.next_control_kept(r, 600, 20)
        rc.a04_use(r, 313.0, 504.2, math.pi / 2, rc.a04_program)
        rc.next_control_kept(r, 1500, 60)
        if a16_c33(r) & 7 != 7:
            raise RuntimeError(f'the water not frozen ({a16_c33(r):#x}): ' + rc.summary(r.rows[-1]))
        rc.a04_go(r, [(308, 476)], tol=1.0, limit=200)
        rc.a13_face(r, math.pi, tol=0.08)
        for _ in range(3):
            r.press('CIRCLE', 2)
            r.step(45)
            if a16_c33(r) == 0xFF:
                break
        else:
            raise RuntimeError('the ice not broken: ' + rc.summary(r.rows[-1]))
        rc.next_control_kept(r, 600, 30)


EXTRA_BEATS.update({'_g63_water': lambda r: g63_water(r)})


def curtain_cut_xz(r, x: float, z: float, yaw: float) -> None:
    """The curtain (001C1030) nearest (x, z), found live, cut by one light melee facing `yaw` (calm)."""
    near = sorted((math.hypot(p[0] - x, p[2] - z), n) for n, p in live_nodes(r, 0x1C1030))
    if not near or near[0][0] > 15:
        raise RuntimeError(f'no curtain near ({x}, {z}): ' + rc.summary(r.rows[-1]))
    with r.calm():
        r.set_pad(0)
        r.step(8)
        rc.a13_face(r, yaw, tol=0.1)
        rc.sixteenth_cut(r, near[0][1])


def g63_corridor(r):
    """From the broken ice (308, 476.6): south down the y-175 corridor and up the ramp (x 306, z 368..340) to the
    y-200 corridor (x 315..450, z 310..340), the curtains (001C1030, cut by one light melee each) at x 350 and x
    390, past the pod (417, 200.8, 326: zone 17, the corridor is 30 wide, two strikes of -5 measured; shots do not
    hurt it) to the corner, the third curtain (445, 290) facing -z, south along the N-S corridor (x 430..460) to
    (445, 240), short of the panel [2] (a bug drops onto the player there; FULL_RUN_PLAN 41)."""
    rc.use_sixteenth_sampler(r)
    walk = dict(allow={'rock', 'melee'})
    with r.guarded(**walk):
        how = rc.a04_go(r, [(310, 440), (306, 400), (306, 372), (306, 345), (310, 325), (330, 322), (341, 322)],
                        tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the first curtain not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    curtain_cut_xz(r, 350.0, 325.0, math.pi / 2)
    with r.guarded(**walk):
        how = rc.a04_go(r, [(381, 322)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the second curtain not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    curtain_cut_xz(r, 390.0, 325.0, math.pi / 2)
    with r.guarded(**walk):
        how = rc.a04_go(r, [(420, 322), (445, 320), (445, 299)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the corner not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    curtain_cut_xz(r, 445.0, 290.0, math.pi)
    with r.guarded(**walk):
        how = rc.a04_go(r, [(445, 240)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('(445, 240) not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a13_settle(r, 5)


EXTRA_BEATS.update({'_g63_corridor': lambda r: g63_corridor(r)})
# S35 (1): AREA16 sub 0 entry 0 -> the water barrier -> the corridors and three curtains -> (445, 240).
S35A = ('_g63_water', '_g63_corridor')

# -- S35 (2) (GUIDED-40, FULL_RUN_PLAN 42): AREA16 sub 0, the panel [2] (00158EC0 model 0x23: the whole charge of 48
# half-units), the slider [3] (room move to the launcher room), recovery B; back north and west along the y-200 corridor
# to the slider [1]: sub 1 entry 0. Generator pads (0015A2C0, FINDINGS "GENERATOR"): the worm emitter at (452.4, 237.2)
# (box x 442.4..462.4, z 222.2..252.2) holds g61's end, so the walk leaves it at once; the tendril pair at the breather
# (437.4, 222.6) lashes (+12 infection, action 0x3E) a player who lingers about 20.4 away, so the panel is Used from
# x about 455 (20.7 away) with one press, not by approach()'s slow creep (scouts g64_a..g64_f).
def g64_panel(r):
    """g61's end (446, 229.7) -> out of the worm pad's box to (455, 211.5) by the panel [2] (454.5, 215, 205), facing
    it (yaw -2.84), one Use press: the battery prompt's Yes; the charge 48 -> 0 opens the slider [3]."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        rc.a04_go(r, [(452, 216), (456.5, 211.5)], tol=1.0, limit=300)     # stops on x 455 (the wall)
    p = r.rows[-1]['pos']
    if math.hypot(p[0] - 455.0, p[2] - 211.5) > 1.5:
        raise RuntimeError('the panel [2] not reached: ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a13_face(r, -2.84, tol=0.08)
        r.press('CROSS', 2)
        r.until(lambda row: row['m1F0'] == 0x41, 60)
        rc.next_prompt_yes(r)
        r.until(rc.in_control, 3000)
        rc.a13_settle(r, 10)
    if r.rows[-1]['charge'] != 0:
        raise RuntimeError(f"the panel [2] not powered (charge {r.rows[-1]['charge']}): " + rc.summary(r.rows[-1]))


def g64_room(r):
    """The slider [3] (445, 200, 203.5) from (445, 209.5) facing -z: the launcher room (missile launcher C lies on the
    machine 0x8273F0 at (445, 205, 167): its round skirt stops the player 13.1..13.4 from the centre on every side, out
    of the item's reach; left), recovery B (460.9, 200.4, 184.6) from (458, 187), then the slider back from (445,
    197.5) facing +z with the monitor on (a wall bug waits at the slider's outside)."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        rc.a04_go(r, [(445, 213)], tol=1.0, limit=200)
    with r.calm():
        rc.l18_door(r, 445.0, 209.5, math.pi, '1000')
    if r.rows[-1]['pos'][2] > 200:
        raise RuntimeError('not in the launcher room: ' + rc.summary(r.rows[-1]))
    take_item(r, 458.0, 187.0, 2.27, 'recovery B', require=True)
    with r.guarded(allow={'rock', 'melee'}):
        rc.l18_door(r, 445.0, 197.5, 0.0, '1000')
    if r.rows[-1]['pos'][2] < 205:
        raise RuntimeError('not back out of the launcher room: ' + rc.summary(r.rows[-1]))


def g64_west(r):
    """North along the N-S corridor (x 440: between the two pads' boxes) and west along the y-200 corridor (z 331,
    past the pod: one strike of -5 measured) and on west of x 315 at z 333 (north of the breather (285.5, 317.1),
    box z 307..327) to (266, 328); the wall bug by the slider [1] (about (259, 209.9, 334.5)) shot at (it drops on the
    player's back and is shaken off), the bugs cleared, the slider [1] (253.5, 200, 325) from (259.5, 325) facing -x:
    AREA16 sub 1 entry 0 (228.4, 200, 325.5)."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(440, 222), (441, 260), (445, 290), (445, 320), (420, 331), (380, 331), (340, 331),
                            (316, 332), (300, 333), (270, 333), (266, 328)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the slider [1] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        sn = r.monitor.read()
        bugs = [a for a in sn.actors if a[1] == 0x12A5D0 and math.hypot(a[3][0] - 259.0, a[3][2] - 334.0) < 15]
        if bugs:
            r.monitor.shoot(r, bugs[0][0], bugs[0][1], 40.0, limit=300)
    clear_bugs(r, 14.0)
    with r.calm():
        rc.l18_door(r, 259.5, 325.0, -math.pi / 2, '1001')


EXTRA_BEATS.update({'_g64_panel': lambda r: g64_panel(r), '_g64_room': lambda r: g64_room(r),
                    '_g64_west': lambda r: g64_west(r)})
# S35 (2): AREA16 sub 0 (446, 229.7) -> the panel [2], the launcher room (recovery B), the corridors west, the slider
# [1]: sub 1 entry 0.
S35B = ('_g64_panel', '_g64_room', '_g64_west')

# -- S35 (3) (GUIDED-42, FULL_RUN_PLAN 44): AREA16 sub 1 entry 0 -> the slider [1], the west stairs down to the bed
# room's level (y 123.5), the hinged door [3] (001BC350), the recharger [6] (charge 0 -> 48, the prompt's Yes), back
# out through door [3]. The way measured by GUIDED-41 (FULL_RUN_PLAN 43) and scouted straight (scouts g65_a..).
def g65_bedroom(r):
    """Sub 1 entry 0 (228.4, 200, 325.5) west along the entry corridor to (121, 281); the slider [1] from (120, 276)
    facing -z (room move to the south room (120, 256.5)); west down the stairs (x 98 -> 60 at z 233, the landing (35,
    232)), south along x 35, east along z 157 to (122, 156); door [3] from (125.5, 155.5) facing +x: the bed room."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(200, 326), (130, 325), (121, 295), (121, 281)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the slider [1] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.guarded(allow={'rock', 'melee'}):
        rc.l18_door(r, 120.0, 276.0, math.pi, '1001')
        how = rc.a04_go(r, [(110, 250), (98, 233), (60, 233), (35, 232), (35, 180), (35, 157), (100, 157),
                            (122, 156)], tol=1.0, limit=300)
    if how != 'ok' or r.rows[-1]['pos'][1] > 130:
        raise RuntimeError('door [3] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.guarded(allow={'rock', 'melee'}):
        rc.l18_door(r, 125.5, 155.5, math.pi / 2, '1001')
    if r.rows[-1]['pos'][0] < 138:
        raise RuntimeError('not in the bed room: ' + rc.summary(r.rows[-1]))


def g65_recharge(r):
    """The recharger [6] (155, 130.5, 216) from (155, 209.5) facing +z: one Use, the prompt's Yes, its program (about
    13 s): charge 0 -> 48. Back out through door [3] from (138.1, 155.5) facing -x."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        rc.a04_go(r, [(145, 162), (153, 195)], tol=1.0, limit=300)
    with r.calm():
        rc.a04_use(r, 155.0, 209.5, 0.0,
                   lambda row: not rc.in_control(row) or row['spad'][2:4] != '00' or row['m1F0'] == 0x41)
        rc.next_prompt_yes(r)
        r.until(rc.in_control, 3000)
        rc.a13_settle(r, 10)
    if r.rows[-1]['charge'] != 48:
        raise RuntimeError(f"the recharger [6] gave no charge ({r.rows[-1]['charge']}): " + rc.summary(r.rows[-1]))
    with r.guarded(allow={'rock', 'melee'}):
        rc.a04_go(r, [(153, 190), (145, 160)], tol=1.0, limit=300)
        rc.l18_door(r, 138.1, 155.5, -math.pi / 2, '1001')
    if r.rows[-1]['pos'][0] > 132:
        raise RuntimeError('not back out of the bed room: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g65_bedroom': lambda r: g65_bedroom(r), '_g65_recharge': lambda r: g65_recharge(r)})
S35C = ('_g65_bedroom', '_g65_recharge')

# -- S35 (4) (GUIDED-42, FULL_RUN_PLAN 44): AREA16 sub 1 from door [3] (116.8, 123.5, 160.5) -> the stairs up, the
# middle room's scene (0x824540: the player above y 195 inside the six-point area 0x829600 starts script 0x829340;
# at its end counter 0x31 = 1, needed by the booth), the east room, the west room, the slider [2], the escalators
# down, the south strip east, x 405 north, the booth [11] (0x824690: script 0x829970). The booth's script waits at
# record 24 (op 0x0A sub 3: the player's anim-done bit +0x200 & 0x1000) while Falken's dialogue (MUSIC.DAT cue 56,
# started by record 16) plays. It is not a stall (GUIDED-44, FULL_RUN_PLAN 46): record 22 (op 0x0A sub 1, clip 5,
# rec +0xC = 0.5) has func_001B9A00 write the player's +0x1F4 = 0.5; func_0015BA50 (state 4, +5 = 0) advances the
# clip with anim_advance_time(p, +0x1F4) (+0x1F8 is zeroed by func_00182D70 and not used here); clip 5's end field
# is -2 (hold), so anim_advance_time sets 0x1000 once +0x3C reaches 1: +0x3C = 4618 at record 24, falling 0.5 a tick,
# so the wait ends 9,236 ticks later and control comes back with counter and flag 0x31 = 0xFF (scout g68_check:
# 10,557 ticks from action 0x41, no hit). The guided run lets it play (user 2026-11-17); START (record 17's
# script-pause gate, spad 0x70003B91) would skip it.
A16_BOOTH_WAIT = 0x829970 + 24 * 0x40      # script 0x829970's player-anim wait record (the dialogue)


def a16_c31(r) -> tuple:
    """No ticks: (counter 0x31 (D_00810809), flag 0x31 (D_00810789)); the reads are word-aligned."""
    return r.s.read(0x810808, 4)[1], r.s.read(0x810788, 4)[1]


def g66_middle(r):
    """Door [3] (116.8, 123.5, 160.5) -> back up the west stairs to the south room (120, 256), then (137, 228) and
    south into the middle room: the scene at (137.3, 216.4) walks the player to (170, 200, 202) (about 630 ticks);
    counter 0x31 0 -> 1."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(100, 157), (35, 157), (35, 180), (35, 232), (60, 233), (98, 233), (110, 250),
                            (120, 256), (132, 240), (137, 228)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the middle room not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        how = rc.a04_go(r, [(137, 200)], tol=1.0, limit=200, until=lambda row: row['m1F0'] == 0x41)
        if how != 'until':
            raise RuntimeError('the middle room scene did not start: ' + rc.summary(r.rows[-1]))
        r.until(rc.in_control, 3000)
        rc.a13_settle(r, 10)
    if a16_c31(r)[0] != 1:
        raise RuntimeError('counter 0x31 not 1 after the middle room scene: ' + rc.summary(r.rows[-1]))


def g66_slider2(r):
    """The east room (170, 202) south-west through the gap at z 166..177 into the west room, the slider [2] from
    (130, 130) facing +x: the switch area (148.5, 200, 130)."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(162, 195), (158, 180), (156, 174), (146, 171), (135, 168), (128, 145), (128, 133)],
                        tol=1.0, limit=300)
        if how != 'ok':
            raise RuntimeError('the slider [2] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
        rc.l18_door(r, 130.0, 130.0, math.pi / 2, '1001')
    if r.rows[-1]['pos'][0] < 140:
        raise RuntimeError('not through the slider [2]: ' + rc.summary(r.rows[-1]))


def g66_down(r):
    """Escalator 1 (belt +z) down to B (195, 150, 246), escalator 2 (belt -z) down to D (222, 100, 120), the south
    strip east to (380, 70), north round the vaccine platform's walls to (405, 135), x 405 north to (398, 236) east
    of the booth (the booth's 0x50 floor starts at x 392)."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(170, 114), (190, 113), (191, 128), (192, 200), (195, 246), (212, 246), (215, 236),
                            (218, 200), (222, 120), (222, 90), (225, 68), (300, 68), (380, 70), (380, 125),
                            (405, 135), (405, 235), (398, 236)], tol=1.0, limit=300)
    if how != 'ok' or r.rows[-1]['pos'][1] > 102:
        raise RuntimeError('the booth not reached (' + how + '): ' + rc.summary(r.rows[-1]))


def g66_booth(r):
    """Onto the booth [11] from the east toward (360, 250): script 0x829970 (the ride up, the "Origin", Falken's
    dialogue, about 154 s), played out with no press: record 24's anim wait ends by itself (clip 5 holds, +0x3C falls
    0.5 a tick from 4618), control comes back in the booth (360.4, 98.3, 242.1) with counter and flag 0x31 = 0xFF.
    Out at once by its north-east side (375, 252), (390, 250) to (404, 250) (the straight line east is blocked;
    idling in the booth drew two lashes, +24)."""
    rc.use_sixteenth_sampler(r)
    node = live_nodes(r, 0x824690)[0][0]
    with r.calm():
        how = rc.a04_go(r, [(360, 250)], tol=1.0, limit=200, until=lambda row: row['m1F0'] == 0x41)
        if how != 'until':
            raise RuntimeError('the booth event did not start: ' + rc.summary(r.rows[-1]))
        r.until(lambda row: r.s.u32(node + 0x1F8) == A16_BOOTH_WAIT, 6000)
        r.set_pad(0)
        r.until(lambda row: rc.in_control(row) and a16_c31(r) == (0xFF, 0xFF), 11000)
        rc.a13_settle(r, 30)
    if a16_c31(r) != (0xFF, 0xFF):
        raise RuntimeError('counter / flag 0x31 not 0xFF after the booth: ' + rc.summary(r.rows[-1]))
    for _ in range(3):
        with r.guarded(allow={'rock', 'melee'}):
            how = rc.a04_go(r, [(375, 252), (390, 250), (404, 250)], tol=1.0, limit=300)
        if how == 'ok':
            break
        with r.calm():
            rc.a13_settle(r, 30)
    if how != 'ok':
        raise RuntimeError('not out of the booth (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a13_settle(r, 10)


EXTRA_BEATS.update({'_g66_middle': lambda r: g66_middle(r), '_g66_slider2': lambda r: g66_slider2(r),
                    '_g66_down': lambda r: g66_down(r), '_g66_booth': lambda r: g66_booth(r)})
S35D = ('_g66_middle', '_g66_slider2', '_g66_down', '_g66_booth')

# -- S35 (5) (GUIDED-43, FULL_RUN_PLAN 45): the vaccine g[7] (435.6, 150, 95.3) on the y-150 platform. The 0x3B ladder
# at x 376..382 (no top dismount: 0015D4C0 sets +D = 1) and the 0x3D hang strip beside its top (x 384.5..406.1, y 179)
# are a pair: up the ladder, sidestep right (001662D0 sub-state 1 with +24C 2: +6 0x32..0x34), a fresh Cross reaches
# the strip (001809B0: +6 0x46..0x48, then +5 = 9, the hang), shimmy right to the strip's end (+6 0x29 / 0x2A), let go of
# the stick (+6 0x31, then 0x01 after about 80 ticks), stick down + Cross drops (+1F0 0x13, 0xD) onto the platform
# (9.5 down: no damage). Measured in scouts g67_a..d.
A16_PLAYER = 0x8102B0                      # the player record (+5 state, +6 sub-state, +D)


def a16_st(r) -> tuple:
    """No ticks: the player record's (+5, +6)."""
    b = r.s.read(A16_PLAYER + 4, 4)
    return b[1], b[2]


def g67_ladder(r):
    """g64's end (413.4, 254.3) south along x 405, west round the
    platform's walls, down x 380 to the ladder foot (379, 66); the ladder (Cross facing -z) to its top (feet 163.0,
    +5 0x0C +6 0x01); the sidestep right (+6 0x34); Cross with the stick right: the hang strip; shimmy right to its
    end (x 401.7); release, drop: the platform at (401.7, 150, 68.5)."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(405, 240), (405, 135), (380, 125), (380, 75)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the ladder foot not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a13d_go(r, 379.0, 66.0, tol=0.4, limit=150)
        rc.a13_settle(r, 3)
        rc.a13_face(r, math.pi)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x15, 0x16, 0x17), tries=4)
        r.until(lambda row: row['pos'][1] >= 162.95 and a16_st(r) == (0x0C, 0x01), 900, 0, 0x7F, 0x00)
        r.until(lambda row: a16_st(r)[1] == 0x34, 120, 0, 0xFF, 0x7F)
        r.set_pad(rc.PAD['CROSS'], 0xFF, 0x7F)
        r.step(4)
        r.until(lambda row: row['m1F0'] == 0x10, 120, 0, 0xFF, 0x7F)
        r.until(lambda row: a16_st(r) == (0x09, 0x2A), 400, 0, 0xFF, 0x7F)
        r.until(lambda row: a16_st(r) == (0x09, 0x01), 300)
        r.until(lambda row: row['m1F0'] == 0x13, 30, rc.PAD['CROSS'], 0x7F, 0xFF)
        r.until(rc.in_control, 300)
        rc.a13_settle(r, 5)
    p = r.rows[-1]['pos']
    if not (149.0 < p[1] < 151.0 and p[0] > 400.0):
        raise RuntimeError('not on the vaccine platform: ' + rc.summary(r.rows[-1]))


def g67_vaccine(r):
    """The vaccine g[7] from (434, 89) facing +z; off the platform onto D."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(420, 70), (434, 88)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the vaccine not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    take_item(r, 434.0, 89.0, 0.0, 'the vaccine', require=True)


def g67_exit(r):
    """Off the platform onto D by the diagonal block (x 410..420, z 80..90, top 146.8, 0x51 slopes): walking west
    over it slides the player down onto D at about (386..397, 100, 94..102) (+1F0 0x0B then 0x0F; 50 down, no damage
    measured); then (380, 100).
    GUIDED-44: after the booth's dialogue played out, a leaper (0013D2D0) appears on the column top (382.7, 104.9,
    176.5) about 120 ticks into the take (scout g68_ec), wakes as the player walks down x 405, comes down to D and
    roams x 338..397, z 116..158 (g68_eg); it meets the slide at the landing. On the column top neither the shotgun
    nor the rifle (R1 + Circle) took anything off it (g68_ef / g68_ra); on D a shotgun hit takes 42 and stuns it.
    Waiting on the platform did not lose it (g68_eh: it came to the landing and spat from 18.8, out of reach), nor did
    a stand at (405, 130) (the worm pad's lash) or (380, 95) (spit and grab: 5 left). Measured best (g68_eb): the
    shotgun stance at once after the landing; the grab (-25) and one spit (+20 infection) land before it dies (three
    hits). The bed (S35 (6)) restores 100 / 0 next."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        rc.a04_go(r, [(415, 84), (395, 102)], tol=1.0, limit=300)
    with r.calm():
        r.until(lambda row: row['pos'][1] < 101 and row['m1F0'] in (0, 1, 2), 300)
    sn = r.monitor.read()
    near = [s_ for s_, b, hp, q in sn.actors if b == LEAPER and hp > 0 and q[1] < 105
            and math.hypot(q[0] - sn.pos[0], q[2] - sn.pos[2]) < 40]
    if near:
        leaper_fight(r, live_leaper(r, sn.pos[0], sn.pos[2], 40.0, 105.0), 19.0, 900)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(380, 100)], tol=1.0, limit=300)
    if how != 'ok' or r.rows[-1]['pos'][1] > 101:
        raise RuntimeError('not down on D (' + how + '): ' + rc.summary(r.rows[-1]))
    if r.rows[-1]['hp'] < 20.0:
        raise RuntimeError('too hurt after the landing fight: ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.a13_settle(r, 10)


EXTRA_BEATS.update({'_g67_ladder': lambda r: g67_ladder(r), '_g67_vaccine': lambda r: g67_vaccine(r),
                    '_g67_exit': lambda r: g67_exit(r)})
S35E = ('_g67_ladder', '_g67_vaccine', '_g67_exit')

# -- S35 (6) (GUIDED-45, FULL_RUN_PLAN 47): the bed. With counter 0x31 = 0xFF two large creatures (0012E3A0, 150 HP)
# stand dropped from the columns: one on D's south strip by (257, 82) (awake, it walks at the player), one in the
# switch area by (160, 107) (it stays about 25..30 away and did not attack in the scouts). Both are passed calm (no
# monitor: the guarded walk's evade stepped back into the strip creature's bite, scout g69_a: 25 -> 0). Escalator 2
# is walked up against its belt (no switch: 0x827030 moves the player only 1/6 a tick), escalator 1 likewise (it
# carries the player toward its top here). Measured in scouts g69_c..g69_h.
def g69_strip(r):
    """g65's end (372.4, 100, 93.0) south and west along the strip (the creature blocks the line at x 285 and is
    walked round by z 74), north at x 222, escalator 2 up to B (212, 150, 246), escalator 1 up to its top (191,
    194.7, 140)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        for pts in ([(372, 72), (330, 68), (300, 68)], [(270, 68)], [(240, 68)], [(225, 75), (222, 95)],
                    [(222, 120), (218, 170), (218, 200), (215, 236), (212, 246)],
                    [(195, 246), (192, 200), (191, 160), (191, 140)]):
            rc.a04_go(r, pts, tol=1.0, limit=300)
    p = r.rows[-1]['pos']
    if p[1] < 190 or p[2] > 145:
        raise RuntimeError('not at escalator 1\'s top: ' + rc.summary(r.rows[-1]))


def g69_slider2(r):
    """Escalator 1's top into the switch area south of the creature, west to the slider [2] (136.5, 200, 130), Use
    from (143.5, 130) facing -x: the west room (124.5, 200, 130)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        how = rc.a04_go(r, [(191, 125), (186, 110), (165, 106), (150, 110), (144, 126)], tol=1.0, limit=300)
        if how != 'ok':
            raise RuntimeError('the slider [2] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
        rc.l18_door(r, 143.5, 130.0, -math.pi / 2, '1001')
    if r.rows[-1]['pos'][0] > 132:
        raise RuntimeError('not through the slider [2]: ' + rc.summary(r.rows[-1]))


def g69_bedroom(r):
    """The west room north through the gap (140, 172) into the middle room, (137, 228), the south room (120, 256),
    the stairs down (g65_bedroom's line), door [3] from (125.5, 155.5) facing +x: the bed room."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(128, 145), (135, 168), (140, 172), (137, 185), (137, 228), (132, 240), (120, 256),
                            (110, 250), (98, 233), (60, 233), (35, 232), (35, 180), (35, 157), (100, 157),
                            (122, 156)], tol=1.0, limit=300)
        if how != 'ok' or r.rows[-1]['pos'][1] > 130:
            raise RuntimeError('door [3] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
        rc.l18_door(r, 125.5, 155.5, math.pi / 2, '1001')
    if r.rows[-1]['pos'][0] < 138:
        raise RuntimeError('not in the bed room: ' + rc.summary(r.rows[-1]))


A16_BED = (161.0, 162.0, math.pi)          # north of the bed [7] (161, 123.5, 147), facing -z (scouted g69_h)


def g69_bed(r):
    """The bed [7] (00159620 at (161, 123.5, 147)) with the MTS vaccine: from its north side, half stick south
    until the bed stops the walk, face -z, Use, the HEALING prompt (LEFT, Cross as g51_bed): 100 / 0."""
    rc.use_sixteenth_sampler(r)
    x, z, yaw = A16_BED
    with r.calm():
        walk_c(r, [(x, z)], tol=1.0)
        for _ in range(60):
            if r.stick_toward(x + 12.0 * math.sin(yaw), z + 12.0 * math.cos(yaw), 0.5) <= 0.6:
                break
            r.step(1)
        r.set_pad(0)
        r.step(2)
        rc.a13_face(r, yaw)                 # face_c settles on clips 0 / 20; at 25 health the player stands in clip 10
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['ui'][2:4] == '03' and row['ui'][10:12] == '04', 1500)
        r.idle(30)
        r.press('LEFT', 2, after=20)
        r.press('CROSS', 2)
        r.until(lambda row: row['hp'] >= 99.9 and row['inf'] == 0.0, 1500)
        r.until(rc.in_control, 1500)
        settle_clips(r, 10, (0, 20))
    if r.rows[-1]['hp'] < 99.9 or r.rows[-1]['inf'] != 0.0:
        raise RuntimeError('the bed did not heal: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g69_strip': lambda r: g69_strip(r), '_g69_slider2': lambda r: g69_slider2(r),
                    '_g69_bedroom': lambda r: g69_bedroom(r), '_g69_bed': lambda r: g69_bed(r)})
S35F = ('_g69_strip', '_g69_slider2', '_g69_bedroom', '_g69_bed')

# -- S35 (7) (GUIDED-45, FULL_RUN_PLAN 47): out of AREA16. The bed room -> door [3], the stairs up, the slider [1], the
# entry corridor east at z 320 (a leaper (0013D2D0) sits on the column top (205, 204.9, 349.1) since counter 0x31 =
# 0xFF: at z 326 it came down, grabbed and blocked (scout g70_a); the shotgun stance wasted shells on it while it was
# still on the column top (|dy| 4.9 passes leaper_fight's 5)), the slider [0] (253.5, 200, 325): sub 0 entry 1.
def g70_up(r):
    """The bed room (165, 158) -> door [3] out from (138.1, 155.5) facing -x, the stairs up to the south room, the
    slider [1] from (120, 262) facing +z, the entry corridor east along z 320 (south of the column leaper), the slider
    [0] from (247.5, 325) facing +x: AREA16 sub 0 entry 1 (278.6, 200, 325)."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        rc.a04_go(r, [(150, 160), (145, 160)], tol=1.0, limit=300)
        rc.l18_door(r, 138.1, 155.5, -math.pi / 2, '1001')
        how = rc.a04_go(r, [(100, 157), (35, 157), (35, 180), (35, 232), (60, 233), (98, 233), (110, 250), (120, 256),
                            (120, 261)], tol=1.0, limit=300)
        if how != 'ok':
            raise RuntimeError('the slider [1] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
        rc.l18_door(r, 120.0, 262.0, 0.0, '1001')
        how = rc.a04_go(r, [(121, 281), (121, 295), (130, 320), (170, 320), (215, 320), (240, 325)], tol=1.0,
                        limit=300)
        if how != 'ok':
            raise RuntimeError('the slider [0] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
        rc.l18_door(r, 247.5, 325.0, math.pi / 2, '1000')
    if r.rows[-1]['area4'][:4] != '1000':
        raise RuntimeError('not in AREA16 sub 0: ' + rc.summary(r.rows[-1]))


def g70_launcher(r):
    """Sub 0 entry 1 (278.6, 325) out of the breather's box north to z 333, east along the y-200 corridor (its three
    curtains are back after the load: cut again as g63_corridor), the N-S corridor south at x 440 between the pads'
    boxes, the slider [3] (open since the panel) from (445, 209.5) facing -z: launcher C on the machine [9] tried once
    from its north side (445, 181) facing -z; the slider back from (445, 197.5) facing +z."""
    rc.use_sixteenth_sampler(r)
    walk = dict(allow={'rock', 'melee'})
    with r.guarded(**walk):
        how = rc.a04_go(r, [(285, 333), (310, 330), (330, 322), (341, 322)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the first curtain not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    curtain_cut_xz(r, 350.0, 325.0, math.pi / 2)
    with r.guarded(**walk):
        how = rc.a04_go(r, [(381, 322)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the second curtain not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    curtain_cut_xz(r, 390.0, 325.0, math.pi / 2)
    with r.guarded(**walk):
        how = rc.a04_go(r, [(420, 322), (445, 320), (445, 299)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the corner not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    curtain_cut_xz(r, 445.0, 290.0, math.pi)
    with r.guarded(**walk):
        how = rc.a04_go(r, [(441, 260), (440, 222), (445, 213)], tol=1.0, limit=300)
    if how != 'ok':
        raise RuntimeError('the slider [3] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    with r.calm():
        rc.l18_door(r, 445.0, 209.5, math.pi, '1000')
    if r.rows[-1]['pos'][2] > 200:
        raise RuntimeError('not in the launcher room: ' + rc.summary(r.rows[-1]))
    try:
        take_item(r, 445.0, 181.0, math.pi, 'missile launcher C')
    except Exception as exc:  # noqa: BLE001
        r.monitor.log('launcher_c', result=str(exc)[:120])
    with r.guarded(**walk):
        rc.l18_door(r, 445.0, 197.5, 0.0, '1000')
    if r.rows[-1]['pos'][2] < 205:
        raise RuntimeError('not back out of the launcher room: ' + rc.summary(r.rows[-1]))


def g70_out(r):
    """Out of the worm pad's box at once, north at x 440, west along the y-200 corridor (z 331, the pod), the ramp
    down (x 306), the y-175 corridor north past the broken ice (counter 0x33 = 0xFF) to sub 0's [7] (305, 175, 541):
    Use facing +z: AREA06 entry 3 (the pit)."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(440, 240), (441, 260), (445, 290), (445, 320), (420, 331), (380, 331), (340, 331),
                            (316, 333), (306, 345), (306, 372), (306, 400), (310, 440), (305, 476),
                            (305, 515), (305, 533)], tol=1.0, limit=300)
        if how != 'ok':
            raise RuntimeError("sub 0's [7] not reached (" + how + '): ' + rc.summary(r.rows[-1]))
        rc.l18_door(r, 305.0, 535.0, 0.0, '06')
    if r.rows[-1]['area4'][:2] != '06':
        raise RuntimeError('not in AREA06: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g70_up': lambda r: g70_up(r), '_g70_launcher': lambda r: g70_launcher(r),
                    '_g70_out': lambda r: g70_out(r)})
S35G = ('_g70_up', '_g70_launcher', '_g70_out')


# -- S36 (1) (GUIDED-46, FULL_RUN_PLAN 48): AREA06 sub 1 entry 3 (the pit) -> AREA01 entry 7 ---------------------------
# The live grid (scouts.g18_grid at g67's end): the west ramp (x -300..-257, z -769..-751) is surface 0x35 (a drive
# surface, class 0x40) with 0x50 railings on both sides and is walked up against its drive in about 100 ticks; the room
# (x -350.5..-299.5, z -680.5..-619.5) has an attribute-0x32 ladder on its south wall (x -345..-338, z -681.4, y 60..85)
# to its roof (y 85, railed at y 85..93); the catwalk (attribute 0x03, y 100.4, x -300.5..-210.9, z -645.5..-625.2)
# starts just east of the roof's railing and is reached by a ledge climb facing +x; from its east end a running jump
# clears the east railing (x -179.4, top y 70) onto the east floor (y 60). The MTS vaccine (0015AFA0 type 0x20) lies on
# the catwalk at (-238.5, 100.8, -630.3); a striker 0x1C06E0 stands on it at (-278.5, 100.4, -635.3).
G71_TO_LADDER = [(-240, -770), (-256, -760), (-275, -760), (-300, -760), (-312, -760), (-315, -740), (-320, -705),
                 (-332, -692), (-341.8, -688)]
G71_ROOF = [(-341.8, -668), (-330, -660), (-310, -660), (-305, -650), (-305, -635)]
G71_RUN_Z = -628.0      # the jump's line: north, 29 from the gunner 0x147390 standing at (-169.8, 60, -657.6)


def g71_ramp(r):
    """The pit (-240, -788.5) west up the 0x35 ramp at z -760 to the west floor, then north-west past the generator pad
    (-333.75, -713) to the foot of the room's ladder (-341.8, -688)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, G71_TO_LADDER, tol=1.0, limit=300)
    if how != 'ok' or r.rows[-1]['pos'][1] < 59.0:
        raise RuntimeError('the ladder foot not reached (' + how + '): ' + rc.summary(r.rows[-1]))


def g71_roof(r):
    """The ladder (0x32) up facing +z from (-341.8, -685): the stick up to the top (action 0x18), released, then north
    onto the roof, round the pipe column (x -323..-315) by z -660 to (-305, -635); a ledge climb facing +x over the
    roof's railing onto the catwalk's west end (-298.5, 100.4, -631.7)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        rc.a13d_go(r, -341.8, -685.0, tol=0.4, limit=150)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 0.0)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x15, 0x16, 0x17), tries=4)
        r.set_pad(0, 0x7F, 0x00)
        r.until(lambda row: row['m1F0'] == 0x18 or (row['m1F0'] in (0, 1) and row['pos'][1] > 80), 400, 0, 0x7F, 0x00)
        r.set_pad(0)
        r.step(5)
        for _ in range(12):             # off the ladder's top (action 0x18): a half stick north, as a00_push
            if r.rows[-1]['pos'][1] > 84.0 and r.rows[-1]['m1F0'] in (0, 1):
                break
            for _ in range(10):
                r.stick_toward(-341.8, -660.0, 0.5)
                r.step(1)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        how = rc.a04_go(r, G71_ROOF, tol=1.0, limit=300)
        if how != 'ok' or r.rows[-1]['pos'][1] < 84.0:
            raise RuntimeError('the roof not crossed (' + how + '): ' + rc.summary(r.rows[-1]))
        climb_c(r, math.pi / 2, push=30)
    if r.rows[-1]['pos'][1] < 100.0:
        raise RuntimeError('not on the catwalk: ' + rc.summary(r.rows[-1]))


def g71_catwalk(r):
    """East along the catwalk past the striker, the MTS vaccine from its west side facing +x, then a running jump east
    along z -640 from the catwalk's east end (x -210.9) over the railing onto the east floor."""
    rc.use_sixteenth_sampler(r)
    try:
        take_item(r, -242.5, -630.3, math.pi / 2, 'MTS vaccine')
    except Exception as exc:  # noqa: BLE001
        r.monitor.log('a06_vaccine', result=str(exc)[:120])
    with r.calm():
        rc.a04_go(r, [(-236, G71_RUN_Z)], tol=1.0, limit=200)    # ends against the catwalk's south wall: fine
        for _ in range(120):
            if r.rows[-1]['pos'][0] > -214.0:
                break
            r.stick_toward(-120.0, G71_RUN_Z - 4.0)
            r.step(1)
        else:
            raise RuntimeError('the jump edge not reached: ' + rc.summary(r.rows[-1]))
        r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
        r.step(2)
        r.set_pad(0, r.pad_state[1], r.pad_state[2])
        r.until(lambda row: row['m1F0'] == 0x0C, 10, 0, r.pad_state[1], r.pad_state[2])
        if r.rows[-1]['m1F0'] != 0x0C:
            raise RuntimeError('no running jump: ' + rc.summary(r.rows[-1]))
        r.until(lambda row: row['m1F0'] not in (0x0C, 0x0D, 0x0F), 240, 0, r.pad_state[1], r.pad_state[2])
    p = r.rows[-1]['pos']
    if p[0] < -179.0 or abs(p[1] - 60.0) > 1.0:
        raise RuntimeError('not on the east floor: ' + rc.summary(r.rows[-1]))
    # the landing's stun (action 0x0F, about 45 ticks) is waited out with the stick released (held, it slides the
    # player on east); a landing at z -641.7 is 16 from the gunner and draws its hold (action 0x3C: -20 and +40
    # infection, scouts s36_d..s36_i); at z -628 it is 29 away
    r.set_pad(0)
    r.until(lambda row: row['m1F0'] not in (0x0D, 0x0F), 120)


def g71_door4(r):
    """The east floor east between the block (z -620) and the cable bundle (x -158..-149, z -675..-639), south at x
    -140 (30 from the gunner) to door [4] (001BC350 at (-109.8, 60,
    -674.5)): Use from (-115, -674.5) facing +x: AREA01 entry 7."""
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'melee'}):
        how = rc.a04_go(r, [(-150, -628), (-140, -640), (-138, -668), (-122, -676)], tol=1.0, limit=300)
        if how != 'ok':
            raise RuntimeError('door [4] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
        rc.l18_door(r, -115.0, -674.5, math.pi / 2, '01')
    r.until(lambda row: row['area4'][:2] == '01' and rc.in_control(row), 6000)
    rc.settle(r, 30)
    if r.rows[-1]['area4'][:2] != '01':
        raise RuntimeError('not in AREA01: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g71_ramp': lambda r: g71_ramp(r), '_g71_roof': lambda r: g71_roof(r),
                    '_g71_catwalk': lambda r: g71_catwalk(r), '_g71_door4': lambda r: g71_door4(r)})
S36A = ('_g71_ramp', '_g71_roof', '_g71_catwalk', '_g71_door4')


# -- S36 (2) (GUIDED-46, FULL_RUN_PLAN 48): AREA01 sub 1 entry 7 -> AREA22 -> AREA04 sub 1 entry 1 ----------------------
# S09's beats a01v_00..02 and a22b_00 play unchanged on these loads (scout s36_probe2 from g68's end); door [6] gives
# AREA04 sub 1 entry 1 (545.5, 54.9, 384.9) now, so the beat's sub-0 check is the only change.

def g72_door6(r):
    """a22b_01_door6 (north along AREA22's north arm, door [6] from (339.7, 505) facing +z) ending in AREA04 sub 1
    entry 1 (S09 checked sub 0)."""
    rc.use_a22b_sampler(r)
    rc.next_long_frames(r)
    how = rc.a04_go(r, [(334, 415), (341, 435), (341, 470), (338, 498)], limit=400)
    if how != 'ok':
        raise RuntimeError('door [6] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    rc.a06_use(r, 339.7, 505.0, 0.0, rc.a04_program)
    r.until(lambda row: row['area4'][:2] == '04', 2500)
    rc.next_control_kept(r, 12000, 60)
    rc.settle(r, 30)
    if r.rows[-1]['area4'][:4] != '0401':
        raise RuntimeError('not at AREA04 sub 1: ' + rc.summary(r.rows[-1]))


EXTRA_BEATS.update({'_g72_door6': lambda r: g72_door6(r)})
S36B = ('a01v_00_catwalk_east', 'a01v_01_gap_jump', 'a01v_02_door18', 'a22b_00_to_door7', '_g72_door6')


# -- S37 (GUIDED-47, FULL_RUN_PLAN 49): the tag-11 loop ------------------------------------------------------------------

def g73_lift57(r):
    """AREA04 sub 1 entry 1 (545.5, 54.9, 384.9) north along the east balcony (g29_door43's line reversed) to the lift
    [57]: the call button from (555, 281.2) facing +x, into the car, the inner button from (566, 244) facing -x (g25_lift57's
    uses): AREA13 entry 0."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(545, 380), (545, 300), (552, 285), (555, 281)], answer=False)

    def use_at(x, z, yaw, done, what):
        for _ in range(5):
            with r.calm():
                rc.a19d_go_rock(r, x, z, tol=0.6, limit=150)
                r.set_pad(0)
                r.step(3)
                rc.a13_face(r, yaw, tol=0.08)
                r.idle(3)
                r.press('CROSS', 2)
                for _ in range(60):
                    r.step(1)
                    if r.rows[-1]['spad'][2:4] != '00' or done():
                        break
            if r.rows[-1]['spad'][2:4] != '00' or done():
                return
        raise TimeoutError(what + ' not taken: ' + rc.summary(r.rows[-1]))

    use_at(555.0, 281.2, math.pi / 2, lambda: False, 'the call button')
    with r.calm():
        rc.a19c_until_control(r, 1500)
    lw_walk(r, [(556, 262), (566, 252), (566, 244)], answer=False)
    use_at(566.0, 244.0, -math.pi / 2, lambda: r.rows[-1]['area4'][:2] == '0d', 'the inner button')
    with r.calm():
        r.until(lambda row: row['area4'][:2] == '0d', 3000)
        rc.a19c_until_control(r, 3000)
    if r.rows[-1]['area4'][:2] != '0d':
        raise RuntimeError('not in AREA13: ' + rc.summary(r.rows[-1]))


def g73_out(r):
    """AREA13 entry 0 (the lift [10]'s car): g26_doors' first two doors, door [8] from its north side (entry 2) and the
    button [16] facing -z (door [14]: entry 8, outdoors south of the building). The owners [44] / the hatch [63] are found
    live first (g13_owners)."""
    g13_owners(r)
    rc.use_a13_sampler(r)
    rc.a13_settle(r, 3)
    for pts, (x, z, yaw), area in ((rc.A13_CAR_TO_DOOR8, (669.7, 1215.0, math.pi), '0d0002'),
                                  ([(675, 1180), (666, 1172)], (665.7, 1170.0, math.pi), '0d0008')):
        how = rc.a04_go(r, pts, limit=400)
        if how != 'ok':
            raise RuntimeError(f'{area}: walk not done ({how}): ' + rc.summary(r.rows[-1]))
        _g26_use(r, x, z, yaw, lambda row, a=area: row['area4'][:6] == a, 'the door to ' + area)
        with r.calm():
            r.until(lambda row, a=area: row['area4'][:6] == a, 1500)
            rc.a13_control(r, 12000, 60)
            rc.a13_settle(r, 10)


def g73_boom(r):
    """Outdoors from entry 8 to the roof ladder at the building's south-east corner (a13c_roof_ladder, Cross facing +z at
    (723.7, 1199)), the roof east and the walkway down to [44]'s platform (a13c_01's line), its south end, down the fallen
    boom (a13c_05's line; [7]'s scene is over: flag 0x42 = 0xFF) and the slope south (a13c_06's line) into the region
    south of the pipe fence."""
    rc.use_a13c_sampler(r)
    rc.next_long_frames(r)
    with r.guarded(allow={'rock', 'melee'}):
        # a04_go can stop short of the ladder (a straight scout pressed at (719.9, 1193.5): not taken), so the last
        # point is an eased walk; then a13c_roof_ladder's climb
        rc.a04_go(r, [(740, 1150), (770, 1180), (770, 1190), (740, 1180), (728, 1195)], limit=300)
        rc.a13d_go(r, 723.7, 1199.0, tol=0.6, limit=200)
        # the ladder grabbed with Cross while the stick still pushes into its face: after a settle the idle player
        # plays the cold clip 20 outdoors and three straight scouts' presses at z 1197.6..1197.9 were not taken
        for k in range(120):
            if r.rows[-1]['m1F0'] in (0x15, 0x17):
                break
            r.stick_toward(723.7, 1215.0, 0.5)
            if k % 10 == 9:
                r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
            r.step(1)
        else:
            raise TimeoutError('the roof ladder not taken: ' + rc.summary(r.rows[-1]))
        r.set_pad(0, 0x7F, 0x00)
        r.until(lambda row: row['pos'][1] > 214 and row['m1F0'] in (0, 1), 1500, 0, 0x7F, 0x00)
        r.set_pad(0)
        rc.a13_settle(r, 10)
        rc.a13c_walk(r, rc.A13C_ROOF_TO_MACHINE, 'the walkway')
        rc.a04_go(r, [(802.4, 1157), (806, 1150), (812, 1135)], limit=150, tol=1.0)
        rc.a13c_walk(r, rc.A13C_BOOM, 'the boom', tol=1.2)
        rc.a13c_walk(r, rc.A13C_TO_SOUTH, "the boom's south-west end and the slope")
    r.set_pad(0)
    rc.a13_settle(r, 10)
    row = r.rows[-1]
    if row['pos'][2] > 910 or row['pos'][1] > 160:
        raise RuntimeError('not in the south region: ' + rc.summary(row))


def g73_hatch63(r):
    """From door [20]'s entry 5 to the open hatch [63] (counter 0x61 bit 1, opened in g10; the hatch at (1081, 160,
    845)): a13d_07's Use point (1071.5, 844.9) facing +x (yaw 1.536), Cross until the ladder (action 0x16); 00193EB0 then
    requests AREA19 sub 0 entry 10 (a19b_00): the load, and control (the player taken down the ladder or left on it)."""
    rc.use_a13d_sampler(r)
    rc.next_long_frames(r)
    with r.calm():
        rc.a04_go(r, [(1068, 860), (1071.5, 850)], limit=200, tol=1.2)
        rc.a13_use(r, 1071.5, 844.9, 1.536, lambda row: row['m1F0'] in (0x15, 0x16, 0x17))
        r.until(lambda row: row['area4'][:2] == '13', 1500)
        r.until(lambda row: row['area4'][:6] == '13000a', 1500)
    rc.use_a19b_sampler(r)
    g73_ladder_foot(r)


def g73_ladder_foot(r):
    """Entry 10 starts on the ladder (1077.2, 250.1, 845). [7]'s arrival scripts ran on the first visit only (counter 0x1E
    is set), so the player is left on the ladder (action 0x17, scout s37_b1): the stick down until control at the foot
    (y 185)."""
    with r.calm():
        # the area bytes change before the player is placed (the old AREA13 position, y 160, still reads for a few
        # ticks): wait until the player stands on this ladder (y > 200; the load pose is action 0x44), straight scout
        r.until(lambda row: row['area4'][:6] == '13000a' and row['pos'][1] > 200
                and row['m1F0'] in (0x15, 0x16, 0x17), 3000)
        if r.rows[-1]['pos'][1] >= 190:
            r.set_pad(0, 0x7F, 0xFF)
            r.until(lambda row: row['m1F0'] in (0, 1) and row['pos'][1] < 190, 1500, 0, 0x7F, 0xFF)
            r.set_pad(0)
        rc.a13_settle(r, 10)


BUGS = (0x12A5D0, 0x128C10)


def rifle_bugs(r, radius: float, limit: int, n: int, dy: float = 25.0, button: str = 'CIRCLE',
               period: int = 6, wait: int = 0) -> list:
    """GUIDED-47: the rifle at the bugs (AREA19's are variant B, 30 HP; a rifle round is 5 and the light melee 3,
    FULL_RUN_PLAN 29.2): up to `n` times, the nearest live bug within `radius` (and `dy` in height) is faced, R1 held
    15 ticks (the lock), then R1 + Circle held (full auto, a round per 6 ticks) until it dies or `limit` ticks; a grab
    is rocked off. Calm (the monitor only logs). Returns (slot, hp before, hp after, ticks, distance) per bug."""
    import struct
    from threats import POOL, STRIDE
    out = []
    with r.calm():
        for _ in range(n):
            for _w in range(wait + 1):
                sn = r.monitor.read()
                near = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, p, hp) for s_, b, hp, p in sn.actors
                              if b in BUGS and hp > 0 and abs(p[1] - sn.pos[1]) < dy)
                if near and near[0][0] <= radius:
                    break
                if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                    rc.a19d_rock(r, 100)
                r.set_pad(0)
                r.step(1)
            if not near or near[0][0] > radius:
                break
            d, slot, p, hp0 = near[0]
            if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
            try:
                rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.3, limit=20)
            except Exception:  # noqa: BLE001
                pass
            r.set_pad(rc.PAD['R1'])
            r.step(15)
            t = 0
            for t in range(limit):
                b = r.s.read(POOL + slot * STRIDE, 0x40)
                if not b[0] or struct.unpack_from('<h', b, 0x34)[0] <= 0:
                    break
                if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                    rc.a19d_rock(r, 100)
                if t % period == 0:
                    r.set_pad(rc.PAD['R1'] | rc.PAD[button])
                elif t % period == 2:
                    r.set_pad(rc.PAD['R1'])
                r.step(1)
            b = r.s.read(POOL + slot * STRIDE, 0x40)
            sn2 = r.monitor.read()
            out.append((slot, hp0, struct.unpack_from('<h', b, 0x34)[0] if b[0] else 0, t, round(d, 1),
                        sn.mag, sn2.mag, sn2.reserve))
            r.set_pad(0)
            r.step(8)
    return out


def g73_tag11(r):
    """Dog tag 11 (AREA19 s0 g[10], (1071.1, 190.2, 990.8)) from a19b_01's landing on the y-190 platform, calm: the
    platform's bugs (variant B, 30 HP) answered with the light melee (3 a hit) bit 7 times (17 -> 100, scout s37_b3) and
    the rifle's rounds pass over them (26 rounds, no damage, s37_b6); left alone, two bugs stayed on the south wall for
    570 ticks with no bite (s37_b5). So a19_tag11's line (round the ladder post) with no stop, the take facing -x."""
    rc.use_a19b_sampler(r)
    with r.calm():
        for x, z in [(1083, 968), (1083, 986)]:
            rc.a13d_go(r, x, z, tol=1.2, limit=200)
        # a walk at half stick toward the tag with Cross every 8 ticks from x 1077.5 (a full-stick press is a running
        # jump off the west edge, s37_b7; a settle, a turn and a press took 40 ticks and a press was not taken, while
        # the bug idle at (1080.5, 971.6) closed from 19.7 to 5 and bit, s37_b10)
        pressed = False
        for k in range(200):
            row = r.rows[-1]
            if pressed and (not rc.in_control(row) or row['ui'][2:4] == '03'):
                break
            if row['m1F0'] in rc.A04_GRABS:
                rc.a04_shake(r)
                continue
            r.stick_toward(1073.5, 990.8, 0.5)
            if row['pos'][0] < 1077.5 and k % 8 == 0:
                r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
                pressed = True
            r.step(1)
        r.set_pad(0)
        # the page closed and on at the first tick of control: a stand of 40 ticks there let the bug that had
        # followed to 11 during the take close in and bite (s37_b11)
        for _ in range(3000):
            row = r.rows[-1]
            if row['ui'][2:4] == '03':
                r.idle(90)
                r.press('TRIANGLE', 2)
                r.until(lambda x: x['ui'][2:4] != '03', 900)
                continue
            if rc.in_control(row):
                break
            r.step(1)
    if not c64(r, 0x37):
        raise RuntimeError('dog tag 11 not taken: ' + rc.summary(r.rows[-1]))


def g73_back(r):
    """From the tag back to entry 10's ladder, calm: away from the bug that follows the take (north-west), east along the
    platform's north edge, south along its east edge, a drop onto the step (y 170, z 950..958, flat at x >= 1084), the
    ledge's flat strip south along x 1098 (the x-1088..1092 cells slope down to the y-150 floor: a line through them slid
    the player off, s37_b12), the y-170 strip (z 856..876) west, a ledge climb facing -z onto the entry-10 platform
    (y 185, z <= 852), the ladder's foot (1086.5, 185, 845) and up it facing -x: 00196970's circle gives AREA13 entry 7."""
    rc.use_a19b_sampler(r)
    with r.calm():
        for x, z in [(1066, 997), (1080, 1001), (1094, 1000), (1095, 985), (1094, 964), (1094, 954)]:
            rc.a13d_go(r, x, z, tol=1.2, limit=200)
        r.until(lambda row: rc.in_control(row) and row['pos'][1] < 172, 200)
        rc.a13d_walk(r, [(1098, 953), (1098, 946), (1098, 930), (1098, 900), (1098, 880), (1094, 872), (1088, 864), (1086.5, 857)],
                     'the ledge back')
        rc.a13_settle(r, 3)
        climb_c(r, math.pi, push=10)
        rc.a13d_go(r, 1086.5, 846.0, tol=0.6, limit=100)
        # a13d_ladder_up's wait (control above the foot + 20) never ends here: the ladder's top is AREA13's hatch, and
        # the stick held up walked the player into the hatch room's wall at entry 7 (scout s48_tag); release it as the
        # area bytes change
        rc.a13_settle(r, 5)
        rc.a13_face(r, -math.pi / 2)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x15, 0x16, 0x17))
        r.set_pad(0, 0x7F, 0x00)
        r.until(lambda row: row['area4'][:2] == '0d', 1500, 0, 0x7F, 0x00)
        r.set_pad(0)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)


EXTRA_BEATS.update({'_g73_lift57': lambda r: g73_lift57(r), '_g73_out': lambda r: g73_out(r),
                    '_g73_hatch63': lambda r: g73_hatch63(r), '_g73_foot': lambda r: g73_ladder_foot(r),
                    '_g73_tag11': lambda r: g73_tag11(r), '_g73_back': lambda r: g73_back(r),
                    '_g73_boom': lambda r: g73_boom(r)})
# S37 (1): AREA04 sub 1 entry 1 north along the east balcony, the lift [57] to AREA13 entry 0, door [8], the button [16]
# (outdoors), the roof ladder, the walkway, the fallen boom and the slope south, TWELFTH's south roof (a13d_00..06): the
# stair, the ladders, the running jump, door [20]: entry 5 (the hatch [63]'s room).
S37A = ('_g73_lift57', '_g73_out', '_g73_boom', 'a13d_00_stair', 'a13d_01_ladder405', 'a13d_02_block890', 'a13d_03_jump',
        'a13d_04_ladder426', 'a13d_05_ladder432', 'a13d_06_door20')
# S37 (2): the hatch [63] (open since g10) to AREA19 sub 0 entry 10, down its ladder, a19b_01's east ledge and ledge
# climb onto the y-190 platform, dog tag 11 (calm), the way back along the ledge and up entry 10's ladder: AREA13 entry 7.
S37B = ('_g73_hatch63', 'a19b_01_ledge', '_g73_tag11', '_g73_back')


# -- GUIDED-60 (FULL_RUN_PLAN 61): AREA19 sub 0's harness cable to the six-shot grenade launcher ------------------------
# EMCL (heightmap.py, AREA19 sub 0): the y-265 deck's catwalk (x 1006..1030) carries a ladder (attribute 0x32, face x
# 1006.4, z 921.6..929.5, y 265 -> 290) onto the y-290 roof (x 950.6..1004.6, z 911..939.6, railings 0x50 with a gap at the
# ladder); the pad (attribute 0x20, x 959.5..970.5, z 919.6..933.6, y 292) lies under the cable (attribute 0x3C along x 965:
# y 317.8 over z 916..931, sloping to y 300.8 at z 810.6, level to z 790.6). 0015D4C0 case 0x20 (C) as in AREA17 / AREA21.

def g83_roof(r):
    """AREA19 entry 0 (1022, 265, 1103) south along the catwalk (x 1017) to the roof ladder (face x 1006.4, z 921.6..929.5),
    up it facing -x onto the y-290 roof, west to the cable's pad (965, 926.5)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(1017, 1090), (1017, 1050), (1017, 1000), (1017, 967), (1017, 940), (1015, 926)], answer=False)
    rc.a13d_go(r, 1009.0, 925.5, tol=0.5, limit=150)
    with r.calm():
        rc.a13d_ladder_up(r, -math.pi / 2)
    if r.rows[-1]['pos'][1] < 289:
        raise RuntimeError('not on the y-290 roof: ' + rc.summary(r.rows[-1]))
    rc.a13d_go(r, 985.0, 926.5, tol=1.0, limit=200)
    rc.a13d_go(r, 965.0, 926.5, tol=0.6, limit=200)


def g83_zip(r):
    """The harness (C64 0x18) on AREA19's cable: Cross on the pad facing -z (action 0x29, then 0x2A), the stick held down
    (ly 0xFF) rides it south (g79_zip's controls), action 0x2B at its end; Cross drops the player."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, math.pi, tol=0.08)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x29, 0x2A), tries=4)
        r.until(lambda row: row['m1F0'] == 0x2A, 300)
        # the ride (scout s60_z1): about 130 ticks of hooking, then z 926.6 -> 795.6 at 1 a tick; at the end the player
        # stays hanging (action 0x2A, clip 0x181), not 0x2B as in AREA21; the stick is released there (held on, a
        # first scout ended in the pit at y 130)
        r.set_pad(0, 0x7F, 0xFF)
        r.until(lambda row: row['pos'][2] < 796.0 or row['m1F0'] == 0x2B, 900, 0, 0x7F, 0xFF)
        r.set_pad(0)
        r.step(10)
        rc.a19_press_until(r, lambda row: row['m1F0'] not in (0x2A, 0x2B), tries=4)
        r.until(lambda row: rc.in_control(row) and row['pos'][1] < 270, 600)
        rc.a13_settle(r, 5)
    if abs(r.rows[-1]['pos'][1] - 265.0) > 1.5 or r.rows[-1]['pos'][2] > 820:
        raise RuntimeError('not in the box at the cable\'s end: ' + rc.summary(r.rows[-1]))


def g83_door_s(r):
    """The cable's end hangs over a closed box (x 950..980, z 790..820, y 265; walls to y 305): its south wall holds a
    hinged door (001BC350) at (960.5, 265, 788.3), Use facing -z: a room move into the launcher's room."""
    rc.use_sixteenth_sampler(r)
    rc.a13d_go(r, 960.5, 795.0, tol=0.6, limit=150)
    e0 = r.rows[-1]['area4'][4:6]
    _g26_use(r, 960.5, 795.0, math.pi, lambda row: row['area4'][4:6] != e0, "the box's south door")
    with r.calm():
        r.until(lambda row: row['area4'][4:6] != e0, 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)


def g83_items(r):
    """Entry 4 (965.5, 265, 776.3), the launcher's room (x 925..980, z 720..787): the six-shot grenade launcher C64 0x03
    g[1] (949, 265.2, 760.8) from the floor, recovery A g[5] (971, 274.9, 731.9) and napalm g[6] (975, 275.6, 732.6) on
    the boxes, each taken from the floor north of it facing -z (scout s60_items: all three, 1,150 ticks)."""
    rc.use_sixteenth_sampler(r)
    for x, z, yaw, what, item in ((953.0, 765.0, -2.38, 'the grenade launcher', 0x03),
                                  (971.0, 739.0, math.pi, 'recovery A', None),
                                  (975.0, 739.5, math.pi, 'napalm', None)):
        if not take_item(r, x, z, yaw, what):
            raise RuntimeError(what + ' not taken: ' + rc.summary(r.rows[-1]))
        if item is not None and not c64(r, item):
            raise RuntimeError(what + ' not held: ' + rc.summary(r.rows[-1]))


def g83_out(r):
    """Door [31] from the room side (Use facing +z: entry 3 in the box), then north out of the box: its north wall (z 820)
    is open from y 265 to 305 over x 950..980 (the cable's way in), and the drop (55, 001C580's -50 band: 5 at most)
    lands on the y-210 floor west of its railing (x 969.3)."""
    rc.use_sixteenth_sampler(r)
    rc.a13d_go(r, 960.5, 781.0, tol=0.6, limit=200)
    e0 = r.rows[-1]['area4'][4:6]
    _g26_use(r, 960.5, 781.0, 0.0, lambda row: row['area4'][4:6] != e0, "door [31] from the launcher's room")
    with r.calm():
        r.until(lambda row: row['area4'][4:6] != e0, 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 5)
        rc.a13d_go(r, 958.0, 812.0, tol=1.0, limit=200)
        for _ in range(300):
            row = r.rows[-1]
            if row['pos'][1] < 215 and rc.in_control(row):
                break
            r.stick_toward(958.0, 840.0, 1.0)
            r.step(1)
        r.set_pad(0)
        r.until(lambda row: rc.in_control(row) and row['pos'][1] < 215, 600)
        rc.a13_settle(r, 10)
    if abs(r.rows[-1]['pos'][1] - 210.0) > 1.5:
        raise RuntimeError('not on the y-210 floor: ' + rc.summary(r.rows[-1]))


def g83_door27(r):
    """The y-210 floor west and north round its railing (z 879), the stair (attribute 0x35, z 881..894) down east to
    y 159, a19c_06's line reversed to door [27]'s west side, its Use facing +x (overlay 0x823580, lock D_00810854 bit 2
    since g11): the room move to entry 1, the y-170 floor east of the door (the entry-10 rooms)."""
    rc.use_sixteenth_sampler(r)
    rc.a13d_walk(r, [(940, 835), (915, 850), (915, 870), (915, 885), (925, 887.5), (940, 887.5), (960, 887.5),
                     (975, 887), (978, 868), (980, 850), (985, 838), (1005, 833), (1022, 836)], "to door [27]'s west side")
    e0 = r.rows[-1]['area4'][4:6]
    _g26_use(r, 1026.0, 837.3, math.pi / 2, lambda row: row['area4'][4:6] != e0, "door [27] from the west")
    with r.calm():
        r.until(lambda row: row['area4'][4:6] != e0, 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 5)


def g83_to_ledge(r):
    """Door [27]'s east side (entry 1) east over the y-170 floor to a19b_01's first point (1090, 862)."""
    rc.use_sixteenth_sampler(r)
    rc.a13d_walk(r, [(1055, 836), (1065, 845), (1072, 857), (1088, 861)], 'east of door [27]')


EXTRA_BEATS.update({'_g83_roof': lambda r: g83_roof(r), '_g83_zip': lambda r: g83_zip(r),
                    '_g83_door_s': lambda r: g83_door_s(r), '_g83_items': lambda r: g83_items(r),
                    '_g83_out': lambda r: g83_out(r), '_g83_door27': lambda r: g83_door27(r),
                    '_g83_to_ledge': lambda r: g83_to_ledge(r)})
# S37 (2) with the launcher (GUIDED-60, FULL_RUN_PLAN 61): from AREA19 entry 0 (the y-265 deck; NOT reachable from the
# entry-10 rooms or from g70's end), the roof ladder, the cable, door [31], the launcher / recovery A / napalm, door [31]
# back and the drop to the y-210 floor, door [27] east into the entry-10 rooms, then g71's ledge, tag and way back up
# entry 10's ladder: AREA13 entry 7 (s37c's start).
S37B2 = ('_g83_roof', '_g83_zip', '_g83_door_s', '_g83_items', '_g83_out', '_g83_door27', '_g83_to_ledge',
         'a19b_01_ledge', '_g73_tag11', '_g73_back')


# -- S37 (0) (GUIDED-61, FULL_RUN_PLAN 62): AREA04 sub 1 entry 1 -> AREA03 -> AREA19 entry 0 (the launcher's approach) ---
# AREA04's upper level east -> west: g25's two running jumps reversed (the pillar top -> the alcove machine -> the north
# strip; 0015EC50 tests the gap's floor, not the landing, so a jump up 4 onto the strip enters), the north and west
# balconies as S20 (b1_crate39's walk, b1_boxes, b1_jump, b1_door44): AREA03 sub 1 entry 0.

def turn_jump(r, sx: float, sz: float, yaw: float, fx: float, fz: float, turn, tx: float, tz: float, press) -> dict:
    """A running jump with a turn (g11_gap / g11_gap2 in any direction): from (sx, sz) face `yaw`, run toward (fx, fz)
    until pos[turn[0]] passes turn[1], then toward (tx, tz); Cross once pos[press[0]] passes press[1] (passes = moves
    beyond it from the start's side); the stick toward (tx, tz) through the flight and a hang's pull-up."""
    ax = {'x': 0, 'z': 2}
    with r.calm():
        rc.sixteenth_run(r, [(sx, sz)], tol=0.6, limit=300, soft=True)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        rc.a13_face(r, yaw, tol=0.05)
        p0 = r.rows[-1]['pos']

        def passed(lim):
            i, v = ax[lim[0]], lim[1]
            return (r.rows[-1]['pos'][i] - v) * (1 if v > p0[i] else -1) >= 0
        for _ in range(300):
            if passed(press):
                break
            if passed(turn):
                r.stick_toward(tx, tz, 1.0)
            else:
                r.stick_toward(fx, fz, 1.0)
            r.step(1)
        else:
            raise RuntimeError('the take-off not reached: ' + rc.summary(r.rows[-1]))
        pressed = [round(v, 2) for v in r.rows[-1]['pos']] + [r.s.read(rc.PLAYER + 0x25C, 4)[0],
                                                             round(r.rows[-1].get('yaw', 0.0), 2)]
        r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
        r.step(2)
        r.set_pad(0, r.pad_state[1], r.pad_state[2])
        n = 0
        trace = []
        for _ in range(400):
            row = r.rows[-1]
            m = row['m1F0']
            n += 1
            if n % 3 == 1 and n < 90:
                trace.append(([round(v, 1) for v in row['pos']], hex(m)))
            if m == 0x0F or (n > 20 and rc.in_control(row) and m not in (0x0C, 8, 0x10, 0x11)):
                r.set_pad(0)
            else:
                r.stick_toward(tx, tz, 1.0)
            if n > 30 and rc.in_control(row) and m == 0 and row['clip'] in (0, 10, 20):
                break
            r.step(1)
        r.set_pad(0)
        r.idle(10)
    return dict(pressed=pressed, at=[round(v, 2) for v in r.rows[-1]['pos']], trace=trace)


def g84_pillar(r):
    """AREA04 sub 1 entry 1 (545.5, 54.9, 384.9) north along the east balcony (g60_balcony's walk reversed) to the pillar
    top's east end (522, 156)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(545, 380), (545, 300), (552, 250), (552, 200), (540, 175), (522, 156)], answer=False)


G84_MACHINE = (520.0, 158.0, -math.pi / 2, 400.0, 158.0, ('x', 486.0), 445.0, 122.0, ('x', 476.0))


def g84_machine(r):
    """The pillar top west (along z 156) and the turn toward the alcove machine (x 423.3..456.8, z 109.8..137.8, top
    50.9; its open side z 140 between the walls at x 410 / 466): g25_east's jump reversed."""
    rc.use_sixteenth_sampler(r)
    out = turn_jump(r, *G84_MACHINE)
    r.monitor.log('g84-machine', pressed=out['pressed'], at=out['at'])
    row = r.rows[-1]
    if not (49 < row['pos'][1] < 53 and 422 < row['pos'][0] < 458 and row['pos'][2] < 139):
        raise RuntimeError('not on the machine: ' + rc.summary(row))


G84_STRIP = (440.0, 113.0, 0.0, 440.0, 200.0, ('z', 130.0), 400.0, 160.0, ('z', 135.0))


def g84_strip(r):
    """The machine top south between its posts (x 433.7..446.1), the turn at z 130 toward (400, 160), Cross at z 135:
    g25_machine's jump reversed. The strip's east end (x 384..407, z 140..168, y 55) is closed by the live box (401.7,
    54.9, 157.5; it stopped jumps at x 413 at y 60, and the strip's east face at x 409.3 below y 55), so the jump goes
    past the box's north side onto the lift [36]'s pillar top (x 392..405, z 168..182, y 53.9) or the strip's corner
    beside it (scout s61_js: three of three in this family landed there; from x 427 two of four, the rest fell into
    the pit)."""
    rc.use_sixteenth_sampler(r)
    # the machine's bug (0x12A5D0 about (447, 53, 136)) bit (+12 infection) while a calm walk stood here: a guarded
    # walk to the start and a stand with the monitor's heavy stab first
    lw_walk(r, [(438.6, 117.6)], tol=1.5, limit=200, answer=False)
    calm = 0
    with r.guarded(allow={'rock', 'stab'}):
        for _ in range(240):
            r.set_pad(0)
            r.step(1)
            calm = calm + 1 if nearest_bug(r) > 14.0 else 0
            if calm >= 30:
                break
    out = turn_jump(r, *G84_STRIP)
    r.monitor.log('g84-strip', pressed=out['pressed'], at=out['at'])
    row = r.rows[-1]
    if not (row['pos'][1] > 53 and 390 < row['pos'][0] < 408 and 166 < row['pos'][2] < 183):
        raise RuntimeError('not on the pillar top: ' + rc.summary(row))


def g84_sub1(r):
    """AREA03 sub 1 entry 0 (257, 55, 636.5; door [44]'s arrival) east through the passage (a03e_passage's walk), the
    stair 164 down, the y-45 platform, the stair 165 down (g25_door24's line reversed) past entry 1 to door [25]
    (a03e_door25 from (425, 648), west of the pods' zones): AREA03 sub 0 entry 0."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    lw_walk(r, [(266, 639), (300, 639), (330, 639), (360, 639), (374, 642), (378, 664), (400, 672), (400, 708),
                (424, 708), (425, 690), (425, 660), (425, 648)], keep=0)
    a03e_door25(r, pts=((425, 648), (430, 625), (436, 606)))


def g84_face(r, yaw: float, tol: float = 0.1, limit: int = 300) -> None:
    """Face `yaw` and stand in control; every grab of A19D_GRABS rocked off (rc.a13_face shakes only 0x3B / 0x3E: a
    leaper's hold 0x3C at the lift's use point was waited out, five bites to death, scout s61_a19)."""
    for _ in range(limit):
        row = r.rows[-1]
        if row['m1F0'] in rc.A19D_GRABS:
            rc.a19d_rock(r, 200)
            continue
        diff = (yaw - row['yaw'] + math.pi) % (2 * math.pi) - math.pi
        if abs(diff) <= tol and rc.in_control(row) and row['m1F0'] == 0:
            break
        if abs(diff) > tol:
            px, _py, pz = row['pos']
            r.stick_toward(px + 100 * math.sin(yaw), pz + 100 * math.cos(yaw), 0.6)
        else:
            r.set_pad(0)
        r.step(1)
    r.set_pad(0)


def g84_lift(r):
    """g58_lift with every grab rocked off (g84_face) and up to 12 tries: the doorway walk, [10] facing -2.356, Cross
    until the ride starts; then a03f_top (the tunnel, the slider [15]): AREA19 entry 0."""
    rc.use_sixteenth_sampler(r)
    for _ in range(12):
        row = r.rows[-1]
        if row['spad'][2:4] != '00' or row['area4'][:6] == '030003':
            break
        if row['m1F0'] in rc.A19D_GRABS:
            rc.a19d_rock(r, 200)
            continue
        with r.calm():
            if r.s.read(0x275CA0, 4)[0] != 0:
                rc.a19d_go_rock(r, 533.5, 420.1, tol=0.6, limit=200)
                g84_face(r, 0.785)
                r.press('CROSS', 2)
                r.step(30)
                continue
            for x, z in ((539.5, 415.5), (543.5, 419.0), (548.0, 422.5), (552.5, 417.5)):
                rc.a19d_go_rock(r, x, z, tol=0.8 if (x, z) != (552.5, 417.5) else 0.6, limit=120)
            g84_face(r, -2.356)
            r.press('CROSS', 2)
            for _ in range(40):
                r.step(1)
                if r.rows[-1]['spad'][2:4] != '00':
                    break
    else:
        raise TimeoutError('the button [10] not taken: ' + rc.summary(r.rows[-1]))
    with r.calm():
        r.until(lambda row: row['area4'][:6] == '030003', 1500)
        rc.a19c_until_control(r, 1500)
    a03f_top(r, (0, 10, 20))


EXTRA_BEATS.update({'_g84_pillar': lambda r: g84_pillar(r), '_g84_machine': lambda r: g84_machine(r),
                    '_g84_strip': lambda r: g84_strip(r), '_g84_sub1': lambda r: g84_sub1(r),
                    '_g84_lift': lambda r: g84_lift(r)})
# S37 (0): g69's end (AREA04 sub 1 entry 1) -> the pillar top -> the machine -> the lift [36]'s pillar top -> S20's crate
# [39], boxes, jump and door [44] -> AREA03 sub 1 -> door [25] -> sub 0 (S32C's walk and lift) -> AREA19 entry 0.
S37X = ('_g84_pillar', '_g84_machine', '_g84_strip', '_b1_crate39', '_b1_boxes', '_b1_jump', '_b1_door44', '_g84_sub1',
        '_g58_sub0', '_g84_lift')


# -- S37 (3) (GUIDED-49, FULL_RUN_PLAN 51): AREA13 entry 7 back to the lift [10] -----------------------------------------
# TWELFTH's south roof reversed (a13d_06 .. a13d_00), then ELEVENTH's slope, the fallen boom and the walkway up to the
# roof (a13c_06 / a13c_05 / A13C_ROOF_TO_MACHINE reversed), the roof ladder down (a13b_s0's ladder), the button [15],
# door [8], the lift [10]. Floors from heightmap.py on AREA13 sub 0's EMCL (ladder top floors: attribute 0x32).

def g74_door20(r):
    """From entry 7 (the hatch [63]'s room) north to door [20] (001BC350, room move id 4) from inside facing +z: entry
    10 (1064, 160, 889) outdoors, door [20]'s north side."""
    rc.use_a13d_sampler(r)
    rc.a13_settle(r, 3)
    rc.a04_go(r, [(1066, 860), (1064, 874)], limit=200, tol=1.2)
    _g26_use(r, 1064.0, 881.0, 0.0, lambda row: row['area4'][:6] == '0d000a', 'door [20] from inside')
    with r.calm():
        r.until(lambda row: row['area4'][:6] == '0d000a', 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)


def g74_roof_up(r):
    """a13d_06's walk reversed to the ladder at z 836.4 (foot floor x 1016.2..1027.6, z 836.4..845.4, y 176.5): up it
    facing -z to the roof corridor (y 240); west to the second block's east-face ladder (x 991.4, z 806.3..813.7) and up
    it facing -x onto the block's top (y 281)."""
    rc.use_a13d_sampler(r)
    rc.a13d_walk(r, [(1050, 893), (1035, 885), (1025, 870), (1022, 852)], 'to the ladder at z 836.4')
    rc.a13d_go(r, 1022.0, 840.5, tol=0.8, limit=150)
    with r.calm():
        rc.a13d_ladder_up(r, math.pi)
    if r.rows[-1]['pos'][1] < 239:
        raise RuntimeError('not on the roof corridor: ' + rc.summary(r.rows[-1]))
    rc.a13d_walk(r, [(1012, 824), (1000, 812)], 'the corridor west')
    rc.a13d_go(r, 994.0, 810.0, tol=0.8, limit=150)
    with r.calm():
        rc.a13d_ladder_up(r, -math.pi / 2)
    if r.rows[-1]['pos'][1] < 279:
        raise RuntimeError('not on the second block: ' + rc.summary(r.rows[-1]))


def g74_jump_west(r):
    """a13d_03 mirrored: on the second block's top (x 960..990, y 281) to (984, 820), facing -x, the run west and Cross
    once x < 968 (the block ends at x 960; a13d_03 pressed at 914.1 and landed at 974.1): 0015EC50's running jump over
    the y-240 gap onto the first block's top (x 892..920, y 280)."""
    rc.use_a13d_sampler(r)
    with r.calm():
        rc.a13d_walk(r, [(984, 815), (984, 820)], "the second block's top", tol=1.0)
        rc.a13_settle(r, 5)
        rc.a13_face(r, -math.pi / 2)
        run_jump(r, 880.0, 820.0, 'x', True, 968.0)
    row = r.rows[-1]
    if row['pos'][0] > 921 or row['pos'][1] < 279:
        raise RuntimeError('the jump did not land on the first block: ' + rc.summary(row))


def g74_roof_down(r):
    """The first block's west-face ladder (x 888.5, top floor at (893, 831)) down facing -x to the corridor (y 240), the
    corridor west to the ladder at x 798.5 (top floor x 800..803, z 815.6..823) and down it facing -x to the stair's
    top (y 203.5)."""
    rc.use_a13d_sampler(r)
    rc.a13d_walk(r, [(900, 828), (894, 831)], "the first block's top", tol=1.0)
    rc.a13d_go(r, 893.0, 831.0, tol=0.6, limit=100)
    with r.calm():
        rc.a13d_ladder_down(r, -math.pi / 2)
    if r.rows[-1]['pos'][1] > 241:
        raise RuntimeError('not down in the corridor: ' + rc.summary(r.rows[-1]))
    rc.a13d_walk(r, [(870, 830), (850, 822), (825, 820), (806, 819.3)], 'the corridor west')
    rc.a13d_go(r, 802.0, 819.3, tol=0.6, limit=100)
    with r.calm():
        rc.a13d_ladder_down(r, -math.pi / 2)
    if r.rows[-1]['pos'][1] > 205:
        raise RuntimeError("not at the stair's top: " + rc.summary(r.rows[-1]))


def g74_stair_down(r):
    """a13d_00 reversed: the upper flight west, the landing, the lower flight east, south under the upper flight and west
    through the region south of the pipe fence to (660, 870)."""
    rc.use_a13d_sampler(r)
    rc.a13d_walk(r, list(reversed(rc.A13D_STAIR_UP[:-1])), 'down the stair')
    rc.a13d_walk(r, list(reversed(rc.A13D_TO_STAIR)), 'west through the south region')
    if r.rows[-1]['pos'][1] > 162:
        raise RuntimeError('not down in the south region: ' + rc.summary(r.rows[-1]))


def g74_boom_up(r):
    """a13c_06 / a13c_05 reversed: the slope north up to the fallen boom's south-west end, up the boom north-east to
    [44]'s platform, the walkway up to the roof (A13C_ROOF_TO_MACHINE reversed) and west to the roof ladder's top floor
    (723.7, 215, 1213)."""
    rc.use_a13c_sampler(r)
    # tol 2.5 (GUIDED-63, FULL_RUN_PLAN 63): from g71's end a beast (0x141D20, 300 HP) follows up the slope and stands
    # against (660, 972) at about 12; at tol 1.5 the walk held 1.9 short there and the beast's body pushed the player
    # west up the slope (scout s62_boomt)
    rc.a13c_walk(r, list(reversed(rc.A13C_TO_SOUTH[:-1])), 'the slope up to the boom', tol=2.5)
    rc.a13c_walk(r, list(reversed(rc.A13C_BOOM[:-1])), 'up the boom', tol=1.2)
    # the boom's top ends at (815.3, 211.4, 1137.6) on the platform's south slope: a walk to (812, 1135) was blocked
    # there (scout s49_a2), so on north-west to the walkway's foot
    rc.a13c_walk(r, [(810, 1145), (806, 1150), (802.4, 1157)], "[44]'s platform")
    rc.a13c_walk(r, list(reversed(rc.A13C_ROOF_TO_MACHINE[:-1])), 'the walkway up to the roof')
    if r.rows[-1]['pos'][1] < 214:
        raise RuntimeError('not on the roof: ' + rc.summary(r.rows[-1]))


def g74_ladder_down(r):
    """The roof ladder (wall attribute 0x32 at z 1208.6, x 720..727.4; top floor (723.7, 1212..1218)) down facing -z to
    the ground (723.7, 160, 1199)."""
    rc.use_a13c_sampler(r)
    rc.a13d_walk(r, [(735, 1220), (724, 1216)], "the roof ladder's top", tol=1.0)
    rc.a13d_go(r, 723.7, 1213.0, tol=0.6, limit=100)
    with r.calm():
        rc.a13d_ladder_down(r, math.pi)
    if r.rows[-1]['pos'][1] > 162:
        raise RuntimeError('not on the ground: ' + rc.summary(r.rows[-1]))


def g74_button15(r):
    """g28_button15 from the roof ladder's foot: west round the building's south side to door [14], its button [15]
    facing +z at (665.7, 1151.5): entry 3."""
    rc.use_a13b_sampler(r)
    # g73_boom's line from entry 8 reversed: straight lines west from the ladder's foot were blocked at (719.5, 1169.9)
    # and (728.2, 1156.1) (scouts s49_a3 / a4)
    how = rc.a04_go(r, [(728, 1195), (740, 1180), (770, 1190), (770, 1180), (740, 1152), (700, 1152), (670, 1150)],
                    limit=300)
    if how != 'ok':
        raise RuntimeError('door [14] not reached (' + how + '): ' + rc.summary(r.rows[-1]))
    _g26_use(r, 665.7, 1151.5, 0.0, lambda row: row['area4'][:6] == '0d0003', 'the button [15]')
    with r.calm():
        r.until(lambda row: row['area4'][:6] == '0d0003', 1500)
        rc.a13_control(r, 3000, 40)
        rc.a13_settle(r, 10)


EXTRA_BEATS.update({'_g74_door20': lambda r: g74_door20(r), '_g74_roof_up': lambda r: g74_roof_up(r),
                    '_g74_jump_west': lambda r: g74_jump_west(r), '_g74_roof_down': lambda r: g74_roof_down(r),
                    '_g74_stair_down': lambda r: g74_stair_down(r), '_g74_boom_up': lambda r: g74_boom_up(r),
                    '_g74_ladder_down': lambda r: g74_ladder_down(r), '_g74_button15': lambda r: g74_button15(r)})
def g75_door48(r):
    """AREA04 sub 1 entry 7 (the lift [57]'s landing on the east balcony, y 55) to door [48] (001BC350 model 0x15 at
    (560.5, 14.9, 153), id 4|0x80, lock D_00810845 bit 4) in the room under the balcony's south end (walls x 502.5 /
    560, z 140 / 193, y 15..55; EMCL walls, scratch). The radio dialogue out of the car plays; g25_lift57's balcony line
    reversed to the room's roof (x 500..560, z 140..166) and the pillar ledge (x 502.5..530, z 168..195.5: railings 0x50
    at z 166.5 for x 472..501.5 and at x 529.8..533.5 for z 170..217.5 leave it open from the roof), off its west face
    (x 499.5, no railing) to the hall floor (y 15) beside door [46] (001BC350 model 0x15 at (501.5, 14.9, 162), room
    move, bit 3 set); [46] east into the room, [48] (sub 0's door [42] Use point (555.5, 150.9) facing +x): AREA20
    entry 0. The hall's leaper rests at (495.7, 14.9, 218.9)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(552, 250)], tol=1.5, limit=300)
    # out of the car a radio dialogue starts (the way to the dock through the security room; scout s49_b2): its lines
    # wait for Cross, read for 120 ticks each (never skipped with START)
    r.set_pad(0)
    try:
        r.until(lambda row: not rc.in_control(row), 30)
    except TimeoutError:
        pass
    if not rc.in_control(r.rows[-1]):
        a17_scene(r, every=120)
    # east of the y-69 box (x 534..546, z 181..193) and round the railing x 529.8..533.5 (walks west stopped at
    # (538.3, 198.7), (537.8, 200.4) and (537.8, 175.1), scouts s49_b1)
    rc.sixteenth_run(r, [(552, 230), (552, 200), (545, 168), (530, 164), (515, 172)], tol=1.5, limit=300)
    # off the west face at full stick: at 0.6 the player caught the edge and hung (action 0x11 at y 34.4, s49_b1)
    with r.calm():
        for _ in range(200):
            row = r.rows[-1]
            if row['pos'][1] < 20 and rc.in_control(row):
                break
            if row['pos'][1] < 50:
                r.set_pad(0)
            else:
                r.stick_toward(480.0, 171.0, 1.0)
            r.step(1)
        r.set_pad(0)
        rc.a13_settle(r, 5)
    if r.rows[-1]['pos'][1] > 20:
        raise RuntimeError('not down on the hall floor: ' + rc.summary(r.rows[-1]))
    # the Use point 6 units off the door: the wall's face (x 499.5) stops the player at x 495.0, and a point inside
    # that kept _g26_use's approach pushing 200 ticks a try under the gunner and the leaper (s49_b1: -45, +60)
    _g26_use(r, 494.0, 162.0, math.pi / 2, lambda row: row['area4'][4:6] in ('03', '04'), 'door [46]')
    with r.calm():
        r.until(lambda row: row['area4'][4:6] in ('03', '04'), 1500)
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 5)
    if r.rows[-1]['pos'][0] < 502.5:
        raise RuntimeError('not in the room under the balcony: ' + rc.summary(r.rows[-1]))
    # round the room's column (walls x 522.4..535.7, z 140..173, attribute 3): through its gap at z 173..186
    rc.sixteenth_run(r, [(519, 178), (535, 180), (550, 165), (554, 152)], tol=1.5, limit=300)
    rc.l18_door(r, 555.0, 150.9, math.pi / 2, '14')
    # AREA20's arrival: the player is walked from door [2] to (94, 190, 104) and held about 2,000 ticks (scout s49_b1:
    # it ends by itself); any line that waits for Cross is advanced as the radio's
    a17_scene(r, every=120)


EXTRA_BEATS.update({'_g75_door48': lambda r: g75_door48(r)})


G76_DECK_WAIT = 650   # ticks on the arrival deck before the ladders (GUIDED-51 s51_pre: 200 / 350 / 500 bitten)
G76_BOX_WAIT = 300    # ticks at the broken box before the tag walk (GUIDED-51 s51_w2: 0 died, 150 -15, 450.. shot)


def g76_ladders(r):
    """AREA20 entry 0 (94, 190, 104) down to the y-90 floor by two ladders (live grid, scouts.g18_grid; attribute
    0x32): the arrival deck's railing (x 109.5) is open at z 78..92, where the pillar x 110.6..112.5 carries a ladder
    on its east face (x 112.5, z 81.5..88.5, y 143..190): down facing +x from (107, 85) onto the y-143 level; east and
    north round its railing (z 98.5..99 for x 110..141) to the block x 138.5..140.4, z 111.5..118.5, whose west-face
    ladder (x 138.4, y 90..143) goes down facing -x from (143, 115) to the y-90 floor."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.a13_settle(r, 3)   # as the search scout ran it (GUIDED-51 s51_pre: its own settle, then the beat's)
    # the flyer (001383C0, 80 HP) circles over the second ladder at y 125..170: started straight away, it bit -22 on
    # that ladder, and waited for at its top it bit there (GUIDED-51 s51_pre); the wait on the deck (y 190, above its
    # circle) puts the climb down in a gap of its loop
    with r.calm():
        r.idle(G76_DECK_WAIT)
    rc.a13d_walk(r, [(100, 90), (104, 85)], "to the deck's ladder")
    rc.a13d_go(r, 107.0, 85.0, tol=0.6, limit=150)
    with r.calm():
        rc.a13d_ladder_down(r, math.pi / 2)
    if not 135 < r.rows[-1]['pos'][1] < 150:
        raise RuntimeError('not on the y-143 level: ' + rc.summary(r.rows[-1]))
    rc.a13d_walk(r, [(120, 86), (148, 92), (150, 108), (146, 115)], 'the y-143 level east and north')
    rc.a13d_go(r, 143.0, 115.0, tol=0.6, limit=150)
    with r.calm():
        rc.a13d_ladder_down(r, -math.pi / 2)
    if r.rows[-1]['pos'][1] > 100:
        raise RuntimeError('not on the y-90 floor: ' + rc.summary(r.rows[-1]))


FLYER = 0x1383C0


def flyer_clear(r, x: float, z: float, d: float = 45.0, hold: int = 10, limit: int = 900) -> int:
    """Stand (guarded: rock, shoot) until no live flyer is within `d` of (x, z) and none is closing in, `hold` ticks
    running; returns the ticks waited."""
    def nearest():
        sn = r.monitor.read()
        ds = [math.hypot(p[0] - x, p[2] - z) for _s, b, h, p in sn.actors if b == FLYER and h > 0]
        return min(ds) if ds else 999.0
    ok, last, n = 0, nearest(), 0
    with r.guarded(allow={'rock', 'shoot'}):
        while n < limit:
            r.set_pad(0)
            r.step(1)
            n += 1
            cur = nearest()
            ok = ok + 1 if cur > d and cur >= last - 0.01 else 0
            last = cur
            if ok >= hold:
                break
    r.monitor.log('flyer-clear', waited=n, d=round(last, 1))
    return n


def shoot_node(r, beh: int, x: float, z: float, rounds: int = 9, gap: int = 14) -> int:
    """Calm: face the live `beh` node nearest (x, z), R1 held (the lock), Circle every `gap` ticks until its +0x34 is
    0 or `rounds` rounds; returns the rounds fired. A pod (001BECC0, 60 HP) is lockable (FULL_RUN_PLAN 18)."""
    sn = r.monitor.read()
    near = sorted((math.hypot(p[0] - x, p[2] - z), s_, p) for s_, b, hp, p in sn.actors if b == beh and hp > 0)
    if not near or near[0][0] > 15:
        raise RuntimeError(f'no live {beh:#x} near ({x}, {z}): ' + rc.summary(r.rows[-1]))
    _d, slot, p = near[0]
    shots = 0
    with r.calm():
        q = r.rows[-1]['pos']
        face_c(r, math.atan2(p[0] - q[0], p[2] - q[2]), tol=0.1, limit=30)
        r.set_pad(rc.PAD['R1'])
        r.step(20)
        while shots < rounds:
            a = next((a for a in r.monitor.read().actors if a[0] == slot), None)
            if a is None or a[2] <= 0:
                break
            r.set_pad(rc.PAD['R1'] | rc.PAD['CIRCLE'])
            r.step(2)
            r.set_pad(rc.PAD['R1'])
            r.step(gap - 2)
            shots += 1
        r.set_pad(0)
        r.step(10)
    a = next((a for a in r.monitor.read().actors if a[0] == slot), None)
    r.monitor.log('shoot-node', beh=hex(beh), slot=slot, shots=shots, hp=a[2] if a else 0)
    return shots


def g76_pod(r):
    """The pod (115, 104) by the ladder's foot (its strikes reach about 16.5: -5 each 112 ticks, scouts s50_a2 / a3)
    shot from (133, 119), 23 units off, with the rifle's lock."""
    rc.use_sixteenth_sampler(r)
    rc.a13d_go(r, 133.0, 119.0, tol=1.0, limit=150)
    shoot_node(r, 0x1BECC0, 115.0, 104.0)


def g76_missiles(r):
    """Missiles g[0] (00219550 type 0x16 at (165.2, 90.5, 125.6)) on the y-90 walkway under the y-143 level's north
    part, east of the ladder's foot (railing x 168.5): taken from (159, 125.6) facing +x (scout s50_a5)."""
    rc.use_sixteenth_sampler(r)
    rc.a13d_walk(r, [(134, 122), (150, 123), (160, 125.6)], 'east under the y-143 level')
    take_item(r, 160.5, 125.6, math.pi / 2, 'missiles g[0]', require=True)


def g76_boxes(r):
    """From the missiles west to the main floor: round the railing's corner (118.5, 149.7), north of the pods (105,
    129.3) and (115, 104), then past the pod (75, 155) (its strikes reach about 16.5) to (68, 176), west of the box
    0x1551B0 (79.4, 172.7) and the crate stack 0x156620 (x 90..106, z 159..176); the box (71, 187) broken there."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    rc.a13d_walk(r, [(126, 132), (116, 143), (106, 151), (95, 152)], 'to the main floor', slack=5.0)
    # straight past the pod (75, 155) at full tilt (closest about 11): its strikes come about every 97..112 ticks,
    # and the eased walk (80, 160) -> (69, 166) took two (-5, -5; GUIDED-51 s51_pre)
    rc.sixteenth_run(r, [(68, 175)], tol=1.5, limit=200)
    res: dict = {}
    sc.break_box(r, res, 'b', 71.0, 187.0, 68.0, 176.0)
    r.monitor.log('box', res=str(res['b'][-1])[:80])


G76_TAG_USE = (31.7, 231.2, -math.pi / 2)   # about 4 east of the tag, facing -x (from (33, 237) facing -2.31 refused)


def g76_tag8_walk(r, log=None) -> None:
    """From the broken box north along the west wall (x 60) to the alcove x 20..60, z 220..280 (walls z 220 / z 280 and
    the rock faces; open on the east), past the crate stack 0x156620 at its south side (x 42..60, z 220..237): west
    along z 246, then south to the tag's Use point."""
    rc.use_sixteenth_sampler(r)
    rc.a13d_walk(r, [(64, 186), (64, 200), (66, 212), (63, 232), (62, 247)], 'north to the alcove', slack=5.0)
    rc.a13d_walk(r, [(45, 247), (35, 242)], 'into the alcove', slack=5.0)


def g76_tag8_take(r) -> None:
    """Dog tag 8 g[6] (0015AFA0 at (27.7, 90.8, 231.2), C64 0x34) from G76_TAG_USE."""
    take_item(r, *G76_TAG_USE, 'dog tag 8 g[6]', require=True)
    if not c64(r, 0x34):
        raise RuntimeError('dog tag 8 (C64 0x34) not held: ' + rc.summary(r.rows[-1]))


def g76_tag8(r):
    """At the broken box, G76_BOX_WAIT calm ticks against the gunner (00147390; it stands on the crates by the box,
    then patrols north and shoots about -15 every ~110 ticks at up to ~50 units); then the tag walk
    (g76_tag8_walk) and its Use (g76_tag8_take), C64 0x34 checked."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        r.idle(G76_BOX_WAIT)
    g76_tag8_walk(r)
    g76_tag8_take(r)


def g76_burst(r):
    """The gunner (00147390, 250 HP here) that comes south to the box: a18_burst with every shell."""
    rc.use_sixteenth_sampler(r)
    n = a18_burst(r, keep=0)
    sn = r.monitor.read()
    r.monitor.log('burst', shells=n, gunners=[(s_, hp, [round(v) for v in p]) for s_, b, hp, p in sn.actors if b == GUNNER])


EXTRA_BEATS.update({'_g76_tag8': lambda r: g76_tag8(r), '_g76_burst': lambda r: g76_burst(r)})
EXTRA_BEATS.update({'_g76_ladders': lambda r: g76_ladders(r), '_g76_pod': lambda r: g76_pod(r),
                    '_g76_missiles': lambda r: g76_missiles(r), '_g76_boxes': lambda r: g76_boxes(r)})
G77_RECB_USE = (55.5, 273.5, 0.28)   # recovery B g[4] (00219550 at (56.7, 90.1, 277.7)), the alcove's NE corner
G77_QUAD = 0x81080C                  # counter 0x34: 2 once the player stands in [32]'s quad (0x8273B0)


G77_RECB_GUARDED = True
G77_RECB_USE2 = (54.7, 270.4, 0.27)   # where the approach to G77_RECB_USE stops (s63_c); the Use is taken from here


def g77_take_guarded(r):
    """GUIDED-63 (FULL_RUN_PLAN 63): recovery B g[4] as take_item, but from G77_RECB_USE2 (where the approach to
    G77_RECB_USE stops: it stood there 200 ticks, scout s63_c) and away at once: the item page closed guarded (rock,
    stab), then only 5 ticks in control (take_item holds 40 calm). From the new g74's end a bug (0x12A5D0) east of the
    corner spits (0x1E2E80, +12 infection, no damage) at a player standing there, and one came to 5 off and grabbed
    during take_item's calm hold (-18, infection +40). g77_exit then leaves south-west first, out of the spit's line
    (along z 271 from the east)."""
    inv0 = r.s.read(0x810C60, 0x60)
    with r.calm():
        rc.a04_use(r, *G77_RECB_USE2, lambda row: not rc.in_control(row))
    with r.guarded(allow={'rock', 'stab'}):
        for _ in range(1200):
            row = r.step(1)
            if row['ui'][2:4] == '03':
                r.idle(90)
                r.press('TRIANGLE', 2)
            if len(r.rows) > 5 and all(rc.in_control(x) for x in r.rows[-5:]):
                break
    if r.s.read(0x810C60, 0x60) == inv0:
        raise RuntimeError('recovery B g[4] not taken: ' + rc.summary(r.rows[-1]))


def g77_exit(r):
    """S38 (3): out of the alcove at once (g74's end; the gunner 00147390 stands on the crates (83, 104, 176), 75 off,
    and comes back to the alcove mouth later): north-east past the crate stack, recovery B g[4] from G77_RECB_USE,
    then east along z 262..268 over the y-90 floor to its east edge (x 119, z 268), where a gangway (y 92, between
    player-only walls at z 236 and z 304; the y-90 floor's walls x 118.5 stop at z 230..315) leads east to the
    hovercraft (scouts s52_a1 / a2: no hit)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(35, 242), (45, 255), (54, 268)], tol=1.5, limit=400)
    if G77_RECB_GUARDED:
        g77_take_guarded(r)
        rc.sixteenth_run(r, [(47, 258), (70, 262), (110, 265), (119, 268)], tol=1.5, limit=400)
    else:
        take_item(r, *G77_RECB_USE, 'recovery B g[4]', require=True)
        rc.sixteenth_run(r, [(70, 262), (110, 265), (119, 268)], tol=1.5, limit=400)


def g77_check(r):
    """Before [32] (the point of no return): Roger's knife (C64 0x2C) and all 15 dog tags (C64 0x2D..0x3B)."""
    inv = r.s.read(0x810C64, 0x60)
    missing = [hex(t) for t in range(0x2D, 0x3C) if not inv[t]]
    if not inv[0x2C] or missing:
        raise RuntimeError(f'not ready for [32]: knife {inv[0x2C]}, tags missing {missing}')
    r.monitor.log('ready', knife=inv[0x2C], tags=15)


def g77_area21(r):
    """[32] (0x8239B0, AREA20 sub 0): its quad x 148..180, z 226..305 (data 0x8273B0, an XZ point-in-polygon test,
    no height) is entered on the gangway at (148, 92, 267); counter 0x34 = 2, script 0x8270B0, then AREA21 entry 3
    and AREA21's arrival script 0x82B240 (flag 0x34); their lines are advanced every 120 ticks. Ends in control."""
    rc.use_sixteenth_sampler(r)
    for x, z in ((130.0, 268.0), (150.0, 268.0)):
        for _ in range(400):
            row = r.rows[-1]
            if math.hypot(row['pos'][0] - x, row['pos'][2] - z) <= 1.5 or r.s.read(G77_QUAD, 4)[0] == 2:
                break
            r.stick_toward(x, z, 1.0)
            r.step(1)
        else:
            raise TimeoutError(f'not reached ({x}, {z}): ' + rc.summary(r.rows[-1]))
    r.set_pad(0)
    r.until(lambda row: r.s.read(G77_QUAD, 4)[0] == 2, 300)
    with r.calm():
        a17_scene_to(r, '15', every=120)


EXTRA_BEATS.update({'_g77_exit': lambda r: g77_exit(r), '_g77_check': lambda r: g77_check(r),
                    '_g77_area21': lambda r: g77_area21(r)})
# S38 (3): g74's end (the alcove): recovery B g[4], east over the y-90 floor, the knife and tags checked, the
# gangway into [32]'s quad: script 0x8270B0, AREA21 entry 3 and its arrival script 0x82B240.
S38C = ('_g77_exit', '_g77_check', '_g77_area21')

# -- S39 (1) AREA21 the prep (GUIDED-53, FULL_RUN_PLAN 55). The door-visit check [43] 0x826310 (C): entry 1 (through
# [27] going east) ORs bit 1 into counter 0x35 (D_0081080D), entry 5 (through [33] going west) bit 2; once it is 3 the
# next arrival at entry 2 or 6 plays script 0x82B5E0 and starts the fight (every door locked). So the order is: the
# east room (entry 1), out by [27] (entry 2, counter 1: nothing), the west room (entry 5, counter 3), end there.
G78_C35 = 0x81080C          # word: counters 0x34 (byte 0), 0x35 (byte 1), 0x36, 0x37
G78_F35 = 0x81078C          # word: flags 0x34 (byte 0), 0x35 (byte 1), 0x36, 0x37


def g78_c35(r) -> tuple:
    """No ticks: (counter 0x35, flag 0x35)."""
    return r.s.read(G78_C35, 4)[1], r.s.read(G78_F35, 4)[1]


def g78_vaccine(r):
    """Entry 3 (35.7, 48, 210.3): the arrival room's y-48 floor; the stairs' south rail (z 192, x 32..62) is passed at
    x 28; the MTS vaccine g[6] (33.6, 48.4, 186.2) from its north side."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, [(28, 202), (28, 189)], tol=1.5, limit=400)
    take_item(r, 33.6, 189.5, math.pi, 'the MTS vaccine g[6]', require=True)


def g78_door30(r):
    """Back north round the rail, down the stairs to door [30] (59, 35.2, 198), Use facing +x: entry 4 (71, 35, 203)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(28, 197), (44, 200)], tol=1.5, limit=400)
    rc.l18_door(r, 55.0, 198.0, math.pi / 2, '150004')


def g78_recb(r):
    """The deck east to the ladder at x 138.5 (wall attribute 0x32, z 190..197; foot floor x 128.5..138.5): up facing
    +x to the east block's y-75 roof; recovery B g[8] (170.4, 75.5, 190.7) from its west side; back down the ladder
    facing -x."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(100, 196), (130, 193.5)], tol=1.5, limit=400)
    rc.a13d_go(r, 134.5, 193.5, tol=0.6, limit=150)
    with r.calm():
        rc.a13d_ladder_up(r, math.pi / 2)
    if r.rows[-1]['pos'][1] < 74:
        raise RuntimeError('not on the y-75 roof: ' + rc.summary(r.rows[-1]))


def g78_recb_take(r):
    """Recovery B g[8] stands inside the footprint of the box 0x1551B0 (172.4, 75, 187.8; its hull stops the walk at
    x 161 and z 199): the box broken with the light melee from (159, 190), then g[8] from its west side."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(155, 191)], tol=1.5, limit=400)
    res: dict = {}
    sc.break_box(r, res, 'b', 172.4, 187.8, 159.0, 190.0)
    r.monitor.log('box', res=str(res['b'][-1])[:80])
    take_item(r, 167.0, 190.7, math.pi / 2, 'recovery B g[8]', require=True)
    rc.sixteenth_run(r, [(150, 193.5), (144, 193.5)], tol=1.5, limit=400)
    rc.a13d_go(r, 141.5, 193.5, tol=0.6, limit=150)
    with r.calm():
        rc.a13d_ladder_down(r, -math.pi / 2)
    if r.rows[-1]['pos'][1] > 36:
        raise RuntimeError('not down on the deck: ' + rc.summary(r.rows[-1]))


def g78_east_in(r):
    """Door [27] (141, 35.2, 214) from the deck, Use facing +x: entry 1 (bit 1 of counter 0x35)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(132, 205), (134, 214)], tol=1.5, limit=400)
    rc.l18_door(r, 137.0, 214.0, math.pi / 2, '150001')
    c, f = g78_c35(r)
    r.monitor.log('c35', counter=c, flag=f)
    if c != 1:
        raise RuntimeError(f'counter 0x35 is {c} after entry 1')


G78_BED = (161.9, 200.0, math.pi)     # north of the bed [40] (00159620 at (161.9, 35.2, 189.3)), facing -z


def g78_bed(r):
    """The bed [40] with one MTS vaccine (g69_bed's way): from its north side, half stick south until the bed stops
    the walk, face -z, Use, the HEALING prompt (LEFT, Cross): 100 / 0, one vaccine spent, one kept."""
    rc.use_sixteenth_sampler(r)
    x, z, yaw = G78_BED
    with r.calm():
        walk_c(r, [(x, z)], tol=1.0)
        for _ in range(90):
            if r.stick_toward(x + 14.0 * math.sin(yaw), z + 14.0 * math.cos(yaw), 0.5) <= 0.6:
                break
            r.step(1)
        r.set_pad(0)
        r.step(2)
        rc.a13_face(r, yaw)
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['ui'][2:4] == '03' and row['ui'][10:12] == '04', 1500)
        r.idle(30)
        r.press('LEFT', 2, after=20)
        r.press('CROSS', 2)
        r.until(lambda row: row['hp'] >= 99.9 and row['inf'] == 0.0, 1500)
        r.until(rc.in_control, 1500)
        settle_clips(r, 10, (0, 20))
    if r.rows[-1]['hp'] < 99.9 or r.rows[-1]['inf'] != 0.0:
        raise RuntimeError('the bed did not heal: ' + rc.summary(r.rows[-1]))


def g78_east_out(r):
    """Door [27] from the east room, Use facing -x: entry 2 (129, 209). Counter 0x35 is 1, so [43] starts nothing
    (checked: counter 1, flag 0x35 0, in control)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(150, 212), (147, 214)], tol=1.5, limit=400)
    rc.l18_door(r, 145.0, 214.0, -math.pi / 2, '150002')
    with r.calm():
        r.idle(30)
    c, f = g78_c35(r)
    r.monitor.log('c35', counter=c, flag=f)
    if c != 1 or f != 0 or not rc.in_control(r.rows[-1]):
        raise RuntimeError(f'counter 0x35 {c}, flag {f} at entry 2: ' + rc.summary(r.rows[-1]))


def g78_west_in(r):
    """The deck south-west to door [33] (49, 35.2, 101), Use facing -x: entry 5 (34, 106), bit 2: counter 0x35 = 3."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(100, 160), (62, 110), (56, 101)], tol=1.5, limit=400)
    rc.l18_door(r, 53.0, 101.0, -math.pi / 2, '150005')
    c, f = g78_c35(r)
    r.monitor.log('c35', counter=c, flag=f)
    if c != 3 or f != 0:
        raise RuntimeError(f'counter 0x35 {c}, flag {f} after entry 5')


def g78_reca(r):
    """The west room: recovery A g[4] (35.3, 35.1, 125.6) from its south side; then stand in control (the fight
    starts at the next arrival at entry 2 or 6)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(36, 115)], tol=1.5, limit=400)
    take_item(r, 35.3, 122.0, 0.0, 'recovery A g[4]', require=True)


def s39a_done(seg, r, s):
    """AREA21 sub 0 entry 5 (the west room), in control, counter 0x35 == 3, flag 0x35 0 (the fight not started)."""
    row = r.rows[-1]
    c, f = g78_c35(r)
    ok = row['area4'][:6] == '150005' and rc.in_control(row) and c == 3 and f == 0
    return ok, 'the west room, counter 0x35 = 3' if ok else f'counter {c} flag {f}: {rc.summary(row)}'


EXTRA_BEATS.update({'_g78_bed': lambda r: g78_bed(r), '_g78_east_out': lambda r: g78_east_out(r),
                    '_g78_west_in': lambda r: g78_west_in(r), '_g78_reca': lambda r: g78_reca(r)})
G86_BOX = (52.1, 72.9)                 # the box 0x1551B0 over grenades g[3] (slot 11 at g75's timeline)
G86_GREN = (47.8, 74.4)                # grenades g[3] (00219550, type 0x14, +12)


def g86_grenades(r):
    """GUIDED-64: from entry 2 (129, 209) south-west over the deck; the box 0x1551B0 (52.1, 35, 72.9) stops the walk
    about 11.5 from its centre (as g[8]'s box), so it is broken with the light melee from its north side
    (54.5, 85); then grenades g[3] (47.8, 35.1, 74.4) from the floor, facing -z from its north side."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(100, 160), (62, 110), (56, 95)], tol=1.5, limit=400)
    res: dict = {}
    sc.break_box(r, res, 'b', *G86_BOX, 54.5, 85.0)
    r.monitor.log('box', res=str(res['b'][-1])[:80])
    take_item(r, G86_GREN[0], G86_GREN[1] + 3.5, math.pi, 'grenades g[3]', require=True)


def g86_west_in(r):
    """GUIDED-64: g78_west_in from the grenades (north along x 56 to door [33]); entry 5, counter 0x35 = 3."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(56, 90), (56, 101)], tol=1.5, limit=400)
    rc.l18_door(r, 53.0, 101.0, -math.pi / 2, '150005')
    c, f = g78_c35(r)
    r.monitor.log('c35', counter=c, flag=f)
    if c != 3 or f != 0:
        raise RuntimeError(f'counter 0x35 {c}, flag {f} after entry 5')


EXTRA_BEATS.update({'_g86_grenades': lambda r: g86_grenades(r), '_g86_west_in': lambda r: g86_west_in(r)})
# -- S39 (2) AREA21 the fight (GUIDED-53 scouts; FULL_RUN_PLAN 54.4 / 55): the trigger and the line to the Gatling.
G79_GUN_USE = (40.0, 213.0, math.pi)     # the Gatling [62]'s mount point (8 along its local +z at yaw 0), facing -z


def g79_trigger(r):
    """From the west room out by door [33] (Use facing +x): entry 6 (61, 106). Counter 0x35 is 3, so [43] plays
    script 0x82B5E0 (Dennis's line; Cross every 120 ticks while a line waits); at its end phase 1 spawns and every
    door locks (flag 0x35 = 0xFF)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(38, 104), (42, 101)], tol=1.5, limit=400)
    with r.calm():
        rc.l18_use(r, 45.0, 101.0, math.pi / 2, lambda row: row['spad'][2:4] != '00')
        r.until(lambda row: row['area4'].startswith('150006'), 3000)
        r.monitor.log('trigger', c35=list(g78_c35(r)))
        a17_scene(r, every=120)
    c, f = g78_c35(r)
    r.monitor.log('fight', counter=c, flag=f)


def g79_tower(r):
    """Entry 6 south to the ladder at x 51.5 (wall attribute 0x32, z 123..130; foot floor x 51.5..61.5): up facing -x
    to the y-85 roof; west and north along it to the stairs (attribute 0x35, x 31..49, z 87 -> 54, y 85 -> 118) up
    onto the west tower's top (y 118), to the zip line's pad (x 49.6..60.3, z 29.1..42.9, y 119.5) at (55, 36)."""
    rc.use_sixteenth_sampler(r)
    rc.sixteenth_run(r, [(60, 118), (57, 126.5)], tol=1.5, limit=400)
    rc.a13d_go(r, 55.5, 126.5, tol=0.6, limit=150)
    with r.calm():
        rc.a13d_ladder_up(r, -math.pi / 2)
    if r.rows[-1]['pos'][1] < 84:
        raise RuntimeError('not on the y-85 roof: ' + rc.summary(r.rows[-1]))
    rc.sixteenth_run(r, [(42, 120), (40, 95), (40, 80), (40, 60), (45, 48), (55, 38)], tol=1.5, limit=400)
    rc.a13d_go(r, 55.0, 36.0, tol=0.6, limit=150)


def g79_zip(r):
    """The harness (C64 0x18) on the cable (attribute 0x3C, along x 55): Cross on the pad (action 0x29, then 0x2A
    hanging), the stick held down (ly 0xFF) starts the ride (z 36 -> 214.6, about 130 ticks, action 0x2B at the end),
    Cross drops the player onto the Gatling walkway (55, 75, 214.6)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, 0.0, tol=0.08)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x29, 0x2A), tries=4)
        r.until(lambda row: row['m1F0'] == 0x2A, 300)
        r.set_pad(0, 0x7F, 0xFF)
        r.until(lambda row: row['m1F0'] == 0x2B, 600, 0, 0x7F, 0xFF)
        r.set_pad(0)
        r.step(10)
        rc.a19_press_until(r, lambda row: row['m1F0'] != 0x2B, tries=4)
        r.until(lambda row: rc.in_control(row) and row['pos'][1] < 80, 600)
        rc.a13_settle(r, 5)
    if abs(r.rows[-1]['pos'][1] - 75.0) > 1.5:
        raise RuntimeError('not on the walkway: ' + rc.summary(r.rows[-1]))


def g79_mount(r):
    """The Gatling [62]: a04_use from G79_GUN_USE until the player's action is 0x38 (the seat)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        rc.a04_use(r, *G79_GUN_USE, lambda row: row['m1F0'] == 0x38)
        r.idle(30)


G86_PRE_WAIT = 60         # GUIDED-64: ticks held in the west room before _g79_trigger (60: clean to the seat straight; the search s64_ps also gave 150 and 180, but 150 straight was hit on the pad)
G86_ZIP_WAIT = 0          # GUIDED-64: ticks held on the zip pad before the grab (a checkpoint search, scouts.g86_search)


def g86_wait(r):
    """GUIDED-64: hold still (calm) G86_ZIP_WAIT ticks on the zip line's pad before _g79_zip: from the new g76's end a
    spray of four blobs (0x14C220) from a leap in the west reached the pad 79 ticks into _g79_zip's grab (-15, +20,
    the throw ended the grab)."""
    with r.calm():
        r.set_pad(0)
        for _ in range(G86_ZIP_WAIT):
            r.step(1)


def g86_prewait(r):
    """GUIDED-64: hold still (calm) G86_PRE_WAIT ticks in the west room before _g79_trigger, so phase 1 spawns
    later; the waits on the zip pad (G86_ZIP_WAIT 0..360) were all reached by a spray (scout s64_zs)."""
    with r.calm():
        r.set_pad(0)
        for _ in range(G86_PRE_WAIT):
            r.step(1)


EXTRA_BEATS.update({'_g79_trigger': lambda r: g79_trigger(r), '_g79_tower': lambda r: g79_tower(r),
                    '_g79_zip': lambda r: g79_zip(r), '_g79_mount': lambda r: g79_mount(r),
                    '_g86_wait': lambda r: g86_wait(r), '_g86_prewait': lambda r: g86_prewait(r)})
# -- S39 (2) phase 1 (GUIDED-54, FULL_RUN_PLAN 56): the hit tally 001513B0 knocks phase 1 under once 25 or more land
# within its 25-frame window; the spray of blobs comes only at the top of a leap (0014EEF0, half the time). So the loop
# (scouts.g80_track) paces the body hits in chains under 25, knocks the creature under shortly before each top (no
# spray), and keeps firing through the knock-back (state 2 takes every hit and cannot be knocked again).
G80_C36 = 0x81080E                       # counter 0x36: 1 = phase 1's end leap, 0x10 = phase 2 spawned, 0x11 = scene end
G80_LOOP = dict(every=500, maxheat=850.0, blob_r=330.0, aim_dy=0.0, gap=30.0, burst=2, hold=8, tol=0.02, stop_hp=0,
                kill_lead=40.0, acc_lead=1.0, aim_body=1, ff=0.0, live_mount=True, heal_at=30.0, heal_items=(0x1E, 0x1F))


def g80_phase1(r):
    """From the Gatling seat: 61 ticks for the gun to come ready, then scouts.g80_track until phase 1's hit points
    reach 0 (s54_p: 9,439 ticks, 100 hits, two blob contacts)."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    with r.calm():
        r.set_pad(0)
        r.step(61)
    out = sc.g80_track(r, 16000, **G80_LOOP)
    st = out['stats']
    r.monitor.log('phase1', hp=st.get('hp'), hits=len(st['p1_hits']), player_hits=st['player_hits'],
                  thrown=st['thrown'], remounts=st['remounts'], fired=st['fired'])
    if st.get('end') != 'hp 0':
        raise RuntimeError(f"phase 1 not down: {st.get('end')} {st.get('hp')} {rc.summary(r.rows[-1])}")


def g80_phase_end(r):
    """Phase 1 at 0 hit points: its knock-back, the end leap (00150600, counter 0x36 = 1), [45]'s scene 0x82BEC0
    (phase 2 spawned at 0x10, the scene's end 0x11), the player left on the Gatling (or in control) 40 ticks."""
    rc.use_sixteenth_sampler(r)
    held, n = 0, 0
    with r.calm():
        while True:
            row = r.rows[-1]
            if n > 8000:
                raise RuntimeError(f'the phase change did not end: c36 {r.s.read(G80_C36 - 2, 4)[2]:#x} '
                                   + rc.summary(row))
            c36 = r.s.read(G80_C36 - 2, 4)[2]
            ok = c36 == 0x11 and row['spad'][2:4] == '00' and row['m1F0'] in (0, 0x38)
            held = held + 1 if ok else 0
            if held >= 40:
                break
            n += 1
            if n % 120 == 0 and row['m1F0'] == 0x41 and row['spad'][2:4] != '00':
                r.press('CROSS', 2)
            else:
                r.set_pad(0)
                r.step(1)
    r.monitor.log('phase2', c36=r.s.read(G80_C36 - 2, 4)[2], action=r.rows[-1]['m1F0'])


def s39b_done(seg, r, s):
    """Phase 2 spawned and its scene over (counter 0x36 = 0x11), the player on the Gatling or in control."""
    row = r.rows[-1]
    c36 = r.s.read(G80_C36 - 2, 4)[2]
    ok = c36 == 0x11 and row['m1F0'] in (0, 0x38)
    return ok, 'phase 2, counter 0x36 = 0x11' if ok else f'counter 0x36 {c36:#x}: {rc.summary(row)}'


S39B = ('_g86_prewait', '_g79_trigger', '_g79_tower', '_g79_zip', '_g79_mount', '_g80_phase1', '_g80_phase_end')
# -- S39 (3) phase 2 (GUIDED-57, FULL_RUN_PLAN 58): from g77's end the walk back (_g79_tower / _g79_zip / _g79_mount,
# no deck wait: GUIDED-56's line), then scouts.g81_track from the seat: every burst windup (state 1, move 5) is cancelled
# by an x5 round (state 2, no pieces, no blobs) aimed at the x5 hull record facing the true barrel; body fire otherwise
# (850 / 550 heat, no fire while the hit pause ctl+0x50 runs); after a throw the remount walks to the live mount point
# (gun+0xD0, scouts.g82_mount); recovery A then B from the status page while seated (30 or below, 20 from tick 1500).
G82_LOOP = dict(mode='cancel', every=500, maxheat=850.0, tol=0.02, x5_from=0, heal_at=30.0, heal_items=(0x1E, 0x1F),
                heal_late=(1500, 20.0))


def g82_fight(r):
    """Phase 2 from the Gatling seat until its hit points reach 0 (counter 0x36 = 2)."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    out = sc.g81_track(r, 16000, **G82_LOOP)
    st = out['stats']
    r.monitor.log('phase2', hp=st.get('hp_end'), thrown=st['thrown'], remounts=st['remounts'], fired=st['fired'],
                  downs=len([x for x in st['states'] if x[1] == (2, 0, 0)]), heals=st.get('heals'),
                  player_hits=st['player_hits'][:40])
    if not ((st.get('end') or '').startswith('c36') or st.get('end') == 'hp 0'):
        raise RuntimeError(f"phase 2 not down: {st.get('end')} {st.get('hp_end')} {rc.summary(r.rows[-1])}")


def g82_scene(r):
    """Phase 2 at 0: its end and the scene 0x82C5C0 (Cross every 120 ticks on a line that waits for it), the player
    left on the deck at about (100, 35, 224), in control 40 ticks."""
    rc.use_sixteenth_sampler(r)
    seen, held, n = False, 0, 0
    with r.calm():
        while True:
            row = r.rows[-1]
            if n > 9000:
                raise RuntimeError('scene 0x82C5C0 did not end: ' + rc.summary(row))
            seen = seen or row['spad'][2:4] != '00'
            held = held + 1 if (seen and rc.in_control(row)) else 0
            if held >= 40:
                break
            n += 1
            if n % 120 == 0 and row['m1F0'] == 0x41 and row['spad'][2:4] != '00':
                r.press('CROSS', 2)
            else:
                r.set_pad(0)
                r.step(1)
    r.monitor.log('phase2_end', c36=r.s.read(G80_C36 - 2, 4)[2], pos=[round(v, 1) for v in r.rows[-1]['pos']])


def s39c_done(seg, r, s):
    """Phase 2 down and its scene over: the player in control on the deck (y 35)."""
    row = r.rows[-1]
    c36 = r.s.read(G80_C36 - 2, 4)[2]
    ok = rc.in_control(row) and abs(row['pos'][1] - 35.0) < 2.0 and c36 >= 2
    return ok, f'phase 2 down, counter 0x36 {c36:#x}' if ok else f'counter 0x36 {c36:#x}: {rc.summary(row)}'


S39C = ('_g79_tower', '_g79_zip', '_g79_mount', '_g82_fight', '_g82_scene')
EXTRA_BEATS.update({'_g82_fight': lambda r: g82_fight(r), '_g82_scene': lambda r: g82_scene(r)})

# -- S39 (4) phase 3 (GUIDED-68, FULL_RUN_PLAN 68): from g78's end (the deck) fit the six-shot grenade launcher
# (lower unit 3), walk west round the double to the west stop (88.2, 163.8) by (86, 168), fire the 18 grenades from a
# fresh R1 stance only when the double is not hurt and its guard ctl+0x40 runs out before the hit lands (scouts.g89_combo),
# stab volley bugs within 5, walk back after the beam's throws, heal from the status page (B first), then the knife
# (g84_knife, the 14.8 ring) until counter 0x37 = 1; then idle until [53] starts the ending script 0x82CBD0.
G89_LOOP = dict(n=6000, blob_r=5.0)
G89_C37 = 0x81080F            # counter 0x37: 1 at the double's hit points 0 (00137C80)
G89_ENDING = 0x81078F         # D_0081078F: 1 once [53] starts the ending script 0x82CBD0


def g89_fit(r):
    """Fit the six-shot grenade launcher (lower unit 3) from the status page."""
    rc.use_sixteenth_sampler(r)
    unit = fit_lower_unit(r, 3)
    r.monitor.log('fit', unit=unit, fitted=r.s.read(FITTED & ~3, 4)[FITTED & 3])
    if unit != 3:
        raise RuntimeError(f'the launcher not fitted: {unit}')


def g89_fight(r):
    """Phase 3 (the double, 2000) until counter 0x37 = 1: grenades from the west stop, then the knife."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    st = sc.g89_combo(r, **G89_LOOP)
    kn = st.get('knife') or {}
    r.monitor.log('phase3', end=st.get('end'), hp=st.get('hp_end'), c37=st.get('c37'), gren=st.get('gren'),
                  shots=[(x['k'], x.get('spent'), x.get('dmg')) for x in st['shots']], heals=st['heals'],
                  stabs=kn.get('stabs'), throws=st['throws'])
    if st.get('end') != 'c37' or st.get('c37') != 1:
        raise RuntimeError(f"phase 3 not down: {st.get('end')} {st.get('hp_end')} {rc.summary(r.rows[-1])}")


def g89_ending(r):
    """Idle (no START, no input) until the ending script 0x82CBD0 has started (D_0081078F = 1)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        for _ in range(600):
            if r.s.read(G89_ENDING & ~3, 4)[G89_ENDING & 3] == 1:
                break
            r.set_pad(0)
            r.step(1)
        else:
            raise RuntimeError('the ending script did not start: ' + rc.summary(r.rows[-1]))
    r.monitor.log('ending_start', c37=r.s.read(G89_C37 & ~3, 4)[G89_C37 & 3])


def s39d_done(seg, r, s):
    """The double down (counter 0x37 = 1) and the ending script 0x82CBD0 started (D_0081078F = 1)."""
    c37 = r.s.read(G89_C37 & ~3, 4)[G89_C37 & 3]
    end = r.s.read(G89_ENDING & ~3, 4)[G89_ENDING & 3]
    ok = c37 == 1 and end == 1
    return ok, (f'the double down, counter 0x37 {c37:#x}, the ending started' if ok else
                f'counter 0x37 {c37:#x}, D_0081078F {end:#x}: {rc.summary(r.rows[-1])}')


S39D = ('_g89_fit', '_g89_fight', '_g89_ending')
EXTRA_BEATS.update({'_g89_fit': lambda r: g89_fit(r), '_g89_fight': lambda r: g89_fight(r),
                    '_g89_ending': lambda r: g89_ending(r)})

# -- S40 the ending (GUIDED-69, FULL_RUN_PLAN 69): from g79's end (the ending script 0x82CBD0 just started) the script
# in full (Cross every 120 ticks while a line holds the player; NEVER START), the end task 001AD740 with no input (the
# credits, the NG+ reset, the two pictures), the clear save on the card screen (port 1, slot EX_DATA.00, Yes; the
# record D_00810040 gates every press, scouts.g90_save), and the end task's teardown. The run ends there.
G90_BLOCK = 0x810700        # the progress block (the slot's bytes): +0xA the clear counter, +0xF the saved byte


def _g90_st(r) -> dict:
    st = getattr(r, 'g90', None)
    if st is None:
        st = r.g90 = {}
    return st


def g90_script(r):
    """The ending script 0x82CBD0 in full, its lines advanced every 120 ticks, until the end task starts."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    sc.g90_script(r, _g90_st(r))


def g90_credits(r):
    """The credits, the NG+ reset and the two pictures with no input, until the card screen."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    sc.g90_credits(r, _g90_st(r))


def g90_save(r):
    """The clear save: the slot-1 card re-seated on the card screen (FULL_RUN_PLAN 71: the chain's machine history
    otherwise answers 'same card, unformatted'), then port 1, slot EX_DATA.00 (empty), Yes, the write and its done
    message."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    st = _g90_st(r)
    sc.g90_reseat(r, st, idle=120)
    sc.g90_save(r, st)


def g90_after(r):
    """The end task's teardown (the dispatcher leaves mode 3); the run ends here."""
    import scouts as sc
    rc.use_sixteenth_sampler(r)
    sc.g90_after(r, _g90_st(r), 0)


def s40a_done(seg, r, s):
    """The card screen done and the end task torn down; the live block is the cleared one (+0xA >= 1, +0xF = 1,
    area 0B 00 00). The card itself is read after the take (ps2_card.listing / read_file)."""
    import scouts as sc
    t = sc.g90_task(r)
    b = r.s.read(G90_BLOCK, 0x10)
    ok = t[0] != 3 and b[0xA] >= 1 and b[0xF] == 1 and bytes(b[:3]) == bytes((0x0B, 0, 0))
    return ok, (f'the clear save written (clear counter {b[0xA]}), the end task over {t}' if ok else
                f'task {t}, block +0xA {b[0xA]} +0xF {b[0xF]} area {bytes(b[:3]).hex()}')


S40A = ('_g90_script', '_g90_credits', '_g90_save', '_g90_after')
EXTRA_BEATS.update({'_g90_script': lambda r: g90_script(r), '_g90_credits': lambda r: g90_credits(r),
                    '_g90_save': lambda r: g90_save(r), '_g90_after': lambda r: g90_after(r)})

EXTRA_BEATS.update({'_g80_phase1': lambda r: g80_phase1(r), '_g80_phase_end': lambda r: g80_phase_end(r)})
# S39 (1): g75's end (AREA21 entry 3): the vaccine g[6], door [30], recovery B g[8] on the east roof (the box broken),
# door [27] into the east room (entry 1), the bed [40], out by [27] (entry 2), door [33] into the west room (entry 5),
# recovery A g[4]. The refills [36] / [39] are skipped: the rifle is full (magazine 30, reserve 120 = 4 x 30), and
# 00157CE0 refuses a full rifle.
# GUIDED-64 (FULL_RUN_PLAN 64): the boxed grenades g[3] between the east room and the west room (_g86_*).
S39A = ('_g78_vaccine', '_g78_door30', '_g78_recb', '_g78_recb_take', '_g78_east_in', '_g78_bed', '_g78_east_out',
        '_g86_grenades', '_g86_west_in', '_g78_reca')
EXTRA_BEATS.update({'_g78_vaccine': lambda r: g78_vaccine(r), '_g78_door30': lambda r: g78_door30(r),
                    '_g78_recb': lambda r: g78_recb(r), '_g78_recb_take': lambda r: g78_recb_take(r),
                    '_g78_east_in': lambda r: g78_east_in(r)})
# S38 (1): AREA04 sub 1 entry 7 (the lift [57]'s landing): the radio dialogue, the balcony, the pillar ledge, the drop
# west, door [46] into the room under the balcony, door [48]: AREA20 entry 0, the secret dock.
S38A = ('_g75_door48',)
# S38 (2): AREA20 entry 0: the deck wait (the flyer), the two ladders down, past the pod (75, 155), the box (71, 187),
# the wait (the gunner), north along x 64 into the alcove, dog tag 8 (C64 0x34). Missiles g[0] skipped (no launcher A).
S38B = ('_g76_ladders', '_g76_boxes', '_g76_tag8')
S37C = ('_g74_door20','_g74_roof_up', '_g74_jump_west', '_g74_roof_down', '_g74_stair_down', '_g74_boom_up',
        '_g74_ladder_down', '_g74_button15', 'a13b_03_door8', '_g28_lift10')

def sub_done(area4: str, what: str):
    """Success when the area bytes start with `area4` (area and sub, e.g. '0302') and the player is in control."""
    def done(seg, r, s):
        row = r.rows[-1]
        ok = row['area4'][:len(area4)] == area4 and rc.in_control(row)
        return ok, what if ok else f'not at {what}: {rc.summary(row)}'
    return done

def tag_done(item: int, what: str):
    """Success when the inventory byte C64 + `item` is set and the player is in control."""
    def done(seg, r, s):
        row = r.rows[-1]
        ok = bool(c64(r, item)) and rc.in_control(row)
        return ok, what if ok else f'not {what}: {rc.summary(row)}'
    return done


def area_done(area_hex: str, what: str):
    def done(seg, r, s):
        row = r.rows[-1]
        ok = row['area'][:2] == area_hex and rc.in_control(row)
        return ok, what if ok else f'not at {what}: {rc.summary(row)}'
    return done


# The timeline's objectives (timeline.py; FULL_RUN_PLAN 8.8): beat name -> one plain line, the
# caption a viewer reads while the beat plays. Every new beat gets a line here (a missing one
# falls back to a readable form of its name). Plain words: no addresses, no code.
OBJECTIVES = {
    '_title': 'Start a New Game', '_opening': 'Watch the opening', '_first_control': 'Take control',
    '_lead_in': 'Wait for control', '_settle': 'Steady the footing',
    # S02 AREA11
    '01_battery': 'Take the battery', '02_elevator_refusal': 'Try the elevator: no power',
    '03_panel_power': 'Power the panel with the battery', '04_elevator_ride': 'Ride the elevator down',
    '05_boxes': 'Get past the boxes', 'br_00_ledge_ammo': 'Grab the ammunition on the ledge',
    '06_hill_slide': 'Slide down the hill', 'br_01_map_item': 'Pick up the map',
    '07_truck_preview': 'Look over the truck', '08_truck_crossing': 'Cross by the truck',
    '10_cage_roof_roger': 'Climb onto the cage roof: Roger', '11_crevice_prompt': 'Walk to the crevice',
    'br_11_plateau_ladder_up': 'Climb the plateau ladder', 'br_12_tower_ammo': 'Grab the ammunition by the tower',
    'br_13_plateau_ladder_down': 'Climb back down the ladder',
    '_plateau_to_crevice': 'Cross the plateau to the crevice',
    '12_crevice_jump': 'Jump the crevice', '13_east_tower': 'Head for the east tower',
    '14_roger_encounter': 'Meet Roger', '15_level_exit': 'Leave the rear of the compound',
    # S03 AREA01
    'a01_s0_npc_first_talk': 'Talk to the survivor', 'a01_s2_control_room_items': 'Take the control room items',
    'a01_s5_duct': 'Search the duct', '_a01_out': 'Leave the control room',
    'a01_00_train_room': 'Cross the train room',
    'a01_01_tunnel': 'Into the tunnel', 'a01_s1_sentry_doc': 'Pick up the document by the sentry',
    'a01_02_shaft_landing': 'Down to the shaft landing', 'a01_03_shaft_locked': 'The shaft is locked',
    'a01_04_return_north': 'Head back north', 'a01_05_npc_bridge_talk': 'Talk to the survivor at the bridge',
    'a01_06_return_south': 'Head back south', 'a01_07_level_exit': 'Leave Section B',
    # S04 AREA00
    'a00_00_descend': 'Climb down into Section A', 'a00_01_door51_locked': 'Door 51 is locked',
    'a00_02_south_route': 'Take the south route', 'a00_03_padlock': 'Break the padlock',
    '_a00_cage_door': 'Get to the cage door', 'a00_04_cage_terminal': 'Use the cage terminal',
    'a00_05_ferry_deck': 'Onto the ferry deck', 'a00_06_cab_roof': 'Climb onto the cab roof',
    'a00_07_duct_to_ne_room': 'Crawl the duct to the north-east room', 'a00_08_switch': 'Throw the switch',
    'a00_09_ne_room_out': 'Leave the north-east room', 'a00_10_progression_exit': 'Leave Section A',
    # S05 AREA01 -> AREA02
    'a01r_00_to_train_room': 'Back to the train room', 'a01r_01_event': 'The survivor\'s event',
    'a01r_s0_pickup': 'Take the pickup', 'a01r_02_bridge': 'Cross the bridge', 'a01r_03_door16': 'Through door 16',
    'a02_s0_mts_bed': 'Use the MTS bed', 'a02_00_duct': 'Crawl through the duct', 'a02_01_switch': 'Throw the switch',
    'a02_02_ladder_escape': 'Escape up the ladder', 'a02_03_over_wreck': 'Climb over the wreck',
    '_a02_tag5': 'Find dog tag 5', '_a02_panel': 'Clear the bugs and use the panel',
    'a02_05_progression_exit': 'Leave Section C',
    # S06 AREA04
    'a04_00_door45_event': 'Door 45', 'a04_01_door40': 'Through door 40', 'a04_s2_pickup': 'Take the pickup',
    'a04_02_console': 'Use the console', 'a04_03_back_to_hall': 'Back to the hall',
    'a04_04_conveyor': 'Ride the conveyor',
    'a04_05_progression_exit': 'Leave the storage',
    # S07 AREA22 -> AREA01 -> AREA06
    'a22_00_door7': 'Through door 7', 'a22_01_corridor': 'Down the corridor',
    'a22_02_progression_exit': 'Leave the corridor',
    'a01u_00_gap_jump': 'Jump the gap', 'a01u_01_catwalk_event': 'Cross the catwalk',
    'a01u_02_progression_exit': 'On to the control tower',
    # S08 AREA06
    'a06_00_beam': 'Cross the beam', 'a06_01_crate_door2': 'The crate, then door 2',
    '_a06_crate_south_door2': 'The crate, the south corridor (dog tag 4), door 2',
    'a06_02_keypad': 'Open the keypad door', '_a06_booster': 'Take booster A',
    'a06_03_room_out': 'Leave the keypad room',
    '_a06b_jump': 'Clear the bugs and make the jump', 'a06b_01_door1': 'Through door 1',
    # S09 storage boss
    'a01v_00_catwalk_east': 'East along the catwalk', 'a01v_01_gap_jump': 'Jump the gap',
    'a01v_02_door18': 'Through door 18',
    'a22b_00_to_door7': 'To door 7', 'a22b_01_door6': 'Through door 6', '_a04b_door45': 'Open door 45',
    'a04b_01_npc': 'Talk to the survivor', '_a04b_shotgun': 'Take and fit the shotgun unit',
    '_a04b_room_items': 'Take the zoom scope and shells', 'a04b_02_door45_out': 'Back out through door 45',
    '_a04b_reader': 'Use the card reader', '_a04b_fight': 'Fight the storage boss',
    '_a04b_drop': 'Take dog tag 1, ride the lift',
    # S10 AREA13
    'a13_00_door8': 'Through door 8', 'a13_01_door14': 'Through door 14', 'a13_02_door17': 'Through door 17',
    'a13_03_item27': 'Take the crowbar', '_a13_recharger': 'Recharge at the recharger',
    '_a13_to_machine_tag12': 'Over the roof to the machine: dog tag 12', 'a13c_02_battery': 'Fit the battery',
    'a13c_03_blast': 'Set off the blast', '_a13_cure_napalm': 'Cure the infection, take the napalm',
    'a13c_05_boom': 'The explosion', 'a13c_06_south': 'Head south', '_a13_flamethrower': 'Take the flamethrower unit',
    'a13d_00_stair': 'Up the stairs', 'a13d_01_ladder405': 'Climb the ladder', 'a13d_02_block890': 'Over the block',
    'a13d_03_jump': 'Make the jump', 'a13d_04_ladder426': 'Climb the next ladder',
    'a13d_05_ladder432': 'Climb the third ladder',
    'a13d_06_door20': 'Through door 20', 'a13d_07_hatch63': 'Down the hatch',
    'a19b_00_arrival': 'Arrive at the filtration plant',
    # S11 AREA19
    'a19b_01_ledge': 'Along the ledge', 'a19b_02_ladder1023': 'Climb the ladder',
    'a19c_00_bar840': 'Hand over hand along the bar',
    'a19c_01_bar841': 'Along the next bar', 'a19c_02_use7': 'Use the valve', 'a19c_03_slide': 'Slide down',
    'a19c_04_walkway': 'Along the walkway', 'a19c_05_door27': 'Through door 27',
    '_a19c_ladder959_g14': 'Take recovery A, climb the ladder', 'a19c_07_door52': 'Through door 52',
    # S12 AREA19 -> AREA15
    '_a19d_owners': 'Look around', 'a19d_00_beastA': 'Get past the first beast',
    'a19d_01_ceiling': 'Along the ceiling',
    'a19d_02_lockB': 'Open the second lock', 'a19d_03_beastB': 'Get past the second beast',
    '_a19d_alcove': 'Into the alcove',
    'a19d_05_valve37': 'Turn the valve', 'a19d_06_g3': 'Take the pickup', 'a19d_07_cage': 'Through the cage',
    'a19d_08_west': 'Head west', 'a19d_09_westdeck': 'Onto the west deck', 'a19d_10_area82E050': 'Cross the area',
    'a19d_11_bar858': 'Along the bar', 'a19d_12_post': 'Past the post', 'a19d_13_bar1195': 'Along the long bar',
    'a19d_14_roof': 'Over the roof', 'a19d_15_deckB': 'Onto the lower deck', 'a19d_16_ladder694': 'Climb the ladder',
    'a19d_17_seal_far': 'To the seal', 'a19d_18_seal': 'Open the seal', 'a19d_19_flights': 'Up the stair tower',
    'a19d_20_door50': 'Through door 50 into B Wing',
    # S13 AREA15
    'a15_00_door14': 'Through door 14', 'a15_01_door51': 'Through door 51', 'a15b_00_event': 'The B Wing event',
    'a15b_01_return': 'Head back', 'a15b_02_scripts': 'The scenes play', 'a15b_03_bed': 'Use the bed',
    'a15b_04_door14': 'Back through door 14',
    # S14 AREA19 -> AREA03
    'a19e_00_hall': 'Through the hall', 'a19e_01_ceiling': 'Along the ceiling', 'a19e_02_truck': 'Open the truck',
    'a19e_03_battery': 'Take the battery', 'a19e_04_tower': 'Up the tower', 'a19e_05_down': 'Back down',
    'a19e_06_panel24': 'Use the panel', 'a19e_07_door25': 'Through door 25 to Section D',
    # S15 AREA03
    'a03_00_elevator': 'Ride the elevator', 'a03b_00_door13': 'Through door 13',
    'a03b_01_duct_west': 'West through the duct',
    'a03b_02_duct_east': 'East through the duct', '_a03b_item2a': 'Take the metal plate',
    '_a03b_tag3': 'Find dog tag 3',
    'a03b_04_back': 'Head back', 'a03b_05_slider': 'Through the sliding door', 'a03b_06_lift': 'Ride the lift',
    # S16 AREA08
    '_a08_booster': 'Use booster A', 'a08_00_door17': 'Through door 17', '_a08_boxes': 'Break the boxes',
    '_a08_switch': 'Throw the switch', '_a08_slider': 'Through the sliding door', '_a08_ceiling': 'Along the ceiling',
    'a08_05_terminal': 'Use the terminal', '_a08_recharger': 'Recharge', '_a08_back': 'Head back to the lift',
    # S17 AREA03 -> AREA04
    'a03c_00_slider': 'Through the sliding door', '_a03c_duct': 'Through the duct',
    '_a03d_seal': 'Fight past the leapers to the seal',
    '_a03d_door24': 'Through door 24 to the storage',
    # S18 AREA04
    'a04d_00_event': 'The storage event', '_a04d_door73': 'Through door 73',
    'a04d_02_lift': 'Ride the lift to the LV1 lab',
    # S19 AREA07
    'a07b_00_switch': 'Throw the switch', 'a07b_01_sub2': 'Into the security corridor',
    'a07b_02_duct': 'Through the duct',
    'a07b_03_sub3': 'Into the restricted area', 'a07b_04_terminal': 'Use the terminal',
    '_a07b_back_door11': 'Back through door 11',
    '_a07_vaccine': 'Take the MTS vaccine', '_a07b_duct_back': 'Back through the duct', '_a07_bed': 'Use the bed',
    'a07b_07_lift': 'Ride the lift back',
    # S20 B1
    'a04e_00_hall': 'Into the hall', '_b1_console69': 'Use the first console',
    '_b1_console37': 'Use the second console',
    '_b1_lift_pillar': 'Ride the lift pillar', '_b1_crate39': 'Push the crate', '_b1_boxes': 'Over the boxes',
    '_b1_jump': 'Make the jump', '_b1_door44': 'Through door 44',
    # S21 AREA03 -> AREA19
    '_a03e_heal': 'Heal up', '_a03e_passage': 'Through the passage', '_a03e_tag13': 'Crawl the duct for dog tag 13',
    '_a03e_door26': 'Through door 26', '_a03e_door25': 'Past the leapers to door 25',
    '_a03f_sub0': 'Across Section D',
    '_a03f_lift': 'Ride the lift up', '_a19f_ladder694': 'To the stair tower ladder',
    '_a19f_tower53': 'Up the stair tower: take the Beta card',
    # S22 AREA15
    '_a15c_door50': 'Through door 50 into B Wing', '_a15c_cindy': 'Meet Cindy in the infirmary',
    '_a15c_recA': 'Take recovery A from the shelf', '_a15c_vaccine': 'Take the MTS vaccine',
    '_a15c_door14': 'Back through door 14',
    '_a15d_items': 'Break the boxes on the roof: dog tag 9', '_a15d_door9': 'Through door 9',
    '_a15e_door50': 'Back down to door 50', '_a15e_bed': 'Use the infirmary bed',
    '_a15e_door14': 'Back through door 14',
    # S23
    'a19e_s0_down694': 'Down the ladder', '_g24_door25': 'Across the deck to door 25',
    '_g25_lift_down': 'Ride the lift down',
    '_g25_door13': 'Through door 13', '_g25_door24': 'Through door 24 into the storage',
    '_g25_jump_north': 'Jump north',
    '_g25_strip': 'Along the strip', '_g25_machine': 'Past the machine', '_g25_east': 'East on the upper level',
    '_g25_lift57': 'Ride the lift up to the Front of Compound', '_g26_doors': 'Through doors 8, 14 and 17',
    '_g26_hatch62': 'Down the tool shed hatch', 'a13_05_shaft': 'Down the shaft', 'a19_00_duct': 'Through the duct',
    '_g27_pickup_g2': 'Take the pickup', '_g27_reader21': 'Use the Beta card at the reader',
    '_g27_door22': 'Through door 22',
    '_g28_creature_peek': 'Shoot the creature from cover', '_g27_items': 'Take missile launcher B and battery 24',
    # S24
    '_g28_door22_back': 'Back through door 22', '_g28_duct_back': 'Back through the duct',
    'a13b_00_ladder_up': 'Climb the ladder',
    'a13b_01_door17': 'Through door 17', '_g28_button15': 'Press the button', 'a13b_03_door8': 'Through door 8',
    '_g28_lift10': 'Ride the lift down to the storage', '_g29_door43': 'Through door 43',
    '_g29_door8': 'Through door 8 to Section B',
    # S25
    '_g31_door14': 'Through door 14', '_g31_ladder': 'Climb the ladder', '_g31_reader9': 'Use the card reader',
    '_g31_door10': 'Through door 10', '_g31_items': 'Take booster B and the shells',
    '_g31_back': 'Through door 6 to the storage',
    '_g32_conveyor': 'Ride the conveyor', '_g33_seal': 'Open the seal', '_g33_door22': 'Through door 22',
    '_g34_bridge': 'Lower the drawbridge and cross', '_g34_tunnel': 'Through the tunnel to Section A',
    # S26
    '_g35_strip': 'Across to the strip', '_g35_quad': 'Into the arena: the boss wakes',
    '_g36_fight': 'Fight the Section A boss',
    '_g37_reader': 'Use the Beta card at the reader', '_g37_item26': 'Take the train key',
    '_g37_back': 'Back over the strip',
    '_g38_go': 'Use the train key: ride the train',
    # S27 / S28 AREA14
    'k01_03_item19': 'Climb to the bench: take the climbing spikes',
    '_g39_tag2': 'Take dog tag 2 at the foot of the ice wall',
    '_g40_face': 'Climb the ice wall', '_g40_booster': 'Use booster A, take recovery A',
    '_g41_plateau': 'Take recovery A from the box', '_g41_plane': 'Climb into the plane',
    '_g43_booster': 'Slide down the ramp onto the ledge and use the second booster',
    '_g43_valley': 'Slide to the valley and climb back to the bench',
    '_g43_top': 'Walk back across the top toward the plateau',
    # S28 (2) AREA18
    '_g42_slide': 'Slide into the cargo hold: shoot the Gunner', '_g42_climb': 'Climb the crate onto the deck',
    '_g42_cross': 'Cross the hold on the crate', '_g42_jump': 'Jump to the opposite ledge',
    '_g42_dash': "Run past the Gunner: take Gary's bomb", '_g42_out': 'Back over the bulkhead onto the crate',
    '_g42_exit': 'Jump the crates up the ramp and out of the plane',
    '_g42_drop': 'Drop into the trench, back through the hold and up the crates',
    '_g44_arrive': "Back at the power plant with Gary's bomb", '_g44_out': 'Out of the plane and back across the plateau',
    '_g44_ride': 'West along the top to the ride down to the reactor',
    '_g45_plane': 'Wait for the beasts to move, then climb back into the plane',
    '_g47_cabin': 'Wait in the cabin until the beasts move off',
    '_g46_skip': 'Skip the reactor-roof intro', '_g46_ring': 'Round the ring and up the north arc, down the ramp toward Roger',
    '_g46_heal': 'Heal on the ramp before the fight',
    '_g48_fight': 'Fight Roger: a shotgun blast into his core each time he charges',
    '_g48_knife': "Take Roger's knife and dog tag 14",
    '_g49_major': 'Step onto the east panel: the Major lowers a bridge; cross it and hand him Gary\'s bomb',
    '_g49_booth': 'Recovery A in the control booth, then the console for the Major',
    '_g49_items': 'Take the pulley harness and dog tag 15',
    '_g49_cable': 'Check the knife and all roof tags, then ride the cable down off the roof',
    '_g50_plateau': 'Back at the rear entrance: climb over the pipe and jump the crevice again',
    '_g50_tower': 'Climb the east tower and jump across to the west tower',
    '_a11_fan_exit': 'Slip under the exit fan while it slows: back into tunnel B',
    '_g51_bridge': 'North over the lowered drawbridge, then the east door into the supply room',
    '_g51_bed': 'Fetch a vaccine from the store behind the supply room, then rest on the bed',
    '_g52_duct': 'Crawl through the supply room duct back into the tunnels',
    '_g52_wreck': 'North through the tunnel, then climb over the wrecked rail car',
    '_g52_door25': 'Along the platform to the door into storage',
    '_g53_hall': 'Across the storage hall floor, up the lift and onto the pillar',
    '_g55_leapers': 'Shoot the two leapers by the corridor before going near the band',
    '_a03e_tag7': 'Break the box in the lane and take dog tag 7',
    '_g56_slider29': 'East along the corridor, cut the two curtains, through the sliding door',
    '_g56_tag10': 'Round the bar and the block for dog tag 10, then back through the sliding door',
    '_g57_west': 'West along the corridor, cutting the curtains again',
    '_g57_door25': 'Past the pods to door 25',
    '_g58_sub0': 'Across Section D to the lift',
    '_g58_lift': 'Board the lift without stopping and ride it up',
    '_g59_tower': 'Up the stair tower to the landing',
    '_g59_cindy': 'Through the slider: Cindy takes the program disk',
    '_g59_door14': 'Back round the desk and out by door 14',
    '_g60_balcony': 'Along the east balcony to door 43',
    '_g61_door15': 'Along the catwalk to the control tower door',
    '_g62_beam': 'Off the pad at the pit, slide down onto the fallen beam',
    '_g62_slider': 'Along the beam, down into the pit and south to the sliding door to Maximum Security',
    '_g63_water': 'Cut the pipe, freeze the water with the cooling unit and break the ice',
    '_g63_corridor': 'Up to the upper corridor, cutting three curtains, past the pod',
    '_g64_panel': 'Power the door panel with the battery, out of reach of the tendrils',
    '_g64_room': 'Through the sliding door: a recovery item beside the launcher machine',
    '_g64_west': 'Back along the upper corridor past the pod and west to the next block',
    '_g65_bedroom': 'West through the sliding door and down the stairs to the bed room door',
    '_g65_recharge': 'Recharge the battery at the bed room charger, then back out of the door',
    '_g66_middle': 'Back up the stairs and into the middle room, where a scene plays',
    '_g66_slider2': 'Round through the rooms to the next sliding door',
    '_g66_down': 'Ride the two escalators down and walk round to the observation booth',
    '_g66_booth': 'Ride the observation booth up to the giant tank, then step out',
    '_g67_ladder': 'Up the ladder, along the hand rail at its top and drop onto the vaccine platform',
    '_g67_vaccine': 'Take the vaccine on the platform',
    '_g67_exit': 'Slide down off the platform and shoot the leaper waiting below',
    '_g69_strip': 'Slip past the big creature on the south walkway and walk up both escalators',
    '_g69_slider2': 'Edge round the second big creature to the sliding door west',
    '_g69_bedroom': 'Back through the rooms and down the stairs to the bed room',
    '_g69_bed': 'Rest on the bed with the vaccine: health full, infection gone',
    '_g70_up': 'Climb back to the entry corridor, keep clear of the column leaper, and slide back to the first wing',
    '_g70_launcher': 'Cut back through the curtains to the launcher room: the machine has let go of missile launcher C',
    '_g70_out': 'Head back past the pod and the broken ice to the exit for the AREA06 pit',
    '_g71_ramp': 'Climb out of the pit up the west ramp', '_g71_roof': 'Up the ladder, over the roof onto the catwalk',
    '_g71_catwalk': 'Take the vaccine, jump from the catwalk to the east floor',
    '_g71_door4': 'Through the door back to Section B',
    '_g72_door6': 'North through the corridor to door 6 and the storage',
    # S37 the tag-11 loop
    '_g73_lift57': 'North along the east balcony and up the lift to the Front of Compound',
    '_g73_out': 'Through door 8 and out by door 14',
    '_g73_boom': 'Over the roof and down the fallen boom to the south yard',
    '_g73_hatch63': 'Down the open hatch to the filtration plant',
    '_g73_tag11': 'Take dog tag 11 without stopping near the bugs',
    '_g73_back': 'Back along the ledge and up the ladder to the compound',
    # S37 (3) back to the lift
    '_g74_door20': 'Out through door 20 to the yard north of the hatch room',
    '_g74_roof_up': 'Up the two ladders onto the roof blocks',
    '_g74_jump_west': 'Running jump west across the gap between the roof blocks',
    '_g74_roof_down': 'Down the ladders to the top of the stair',
    '_g74_stair_down': 'Down the stair and west through the south yard',
    '_g74_boom_up': 'Up the slope, the fallen boom and the walkway to the roof',
    '_g74_ladder_down': 'Down the roof ladder',
    '_g74_button15': 'Round the building to door 14',
    # S38 (1) to the secret dock
    '_g76_ladders': 'Wait on the deck for the flyer to circle away, then climb down two ladders to the dock floor',
    '_g76_boxes': 'Run past the pod and break the box that blocks the way north',
    '_g76_tag8': 'Wait for the gunner to move off, then sneak into the alcove for the last dog tag',
    '_g77_exit': 'Leave the alcove at once, grab the recovery kit and cross the dock floor to the gangway',
    '_g77_check': "Check the knife and all 15 dog tags before the point of no return",
    '_g77_area21': 'Walk the gangway to the hovercraft and ride out to the final battle',
    '_g78_vaccine': 'Take the vaccine in the arrival room', '_g78_door30': 'Go down the stairs and out onto the deck',
    '_g78_recb': 'Climb the ladder onto the east roof', '_g78_recb_take': 'Break the box and take the recovery kit',
    '_g78_east_in': 'Enter the east room', '_g78_bed': 'Rest in the bed with a vaccine: full health, no infection',
    '_g78_east_out': 'Back out onto the deck', '_g78_west_in': 'Enter the west room',
    '_g78_reca': 'Take the recovery kit and get ready for the fight',
    '_g86_grenades': 'Break the box on the deck and take the grenades',
    '_g86_west_in': 'Enter the west room',
    '_g86_prewait': 'Wait a moment in the west room',
    '_g79_trigger': 'Step out onto the deck: the final battle begins', '_g79_tower': 'Climb to the top of the west tower',
    '_g79_zip': 'Ride the zip line down to the gun walkway', '_g79_mount': 'Take the Gatling gun',
    '_g83_roof': 'Climb onto the roof to the zip line', '_g83_zip': 'Ride the zip line south',
    '_g83_door_s': 'Through the door at the end of the line', '_g83_items': 'Take the grenade launcher, recovery A and napalm',
    '_g83_out': 'Back out and drop to the floor below', '_g83_door27': 'Down the stair to the valve room door',
    '_g83_to_ledge': 'Across to the east ledge',
    '_g84_pillar': 'North along the east balcony to the pillar top',
    '_g84_machine': 'Running jump west onto the machine in the alcove',
    '_g84_strip': 'Running jump onto the lift pillar by the north strip',
    '_g84_sub1': 'Through the passage and down the stairs to the door for the lower section',
    '_g84_lift': 'Board the lift, shaking off any grab, and ride it up to the slider',
    '_g80_phase1': 'Shoot the creature as it rises, knocking it under before each leap tops out (no blob spray)',
    '_g80_phase_end': 'The creature falls: watch it change into its second form',
    '_g82_fight': 'From the Gatling, cancel every burst with a shoulder shot and wear the second form down',
    '_g82_scene': 'The second form falls: watch the scene',
    '_g89_fit': 'Fit the six-shot grenade launcher on the status page',
    '_g89_fight': 'Circle west of the double, grenade it each time its guard drops, then finish it with the knife',
    '_g89_ending': 'The double falls: wait for the ending to begin',
    '_g90_script': 'The ending: let the story play in full, reading every line',
    '_g90_credits': 'The credits and the ending pictures: watch them to the end',
    '_g90_save': 'Save the cleared game to the memory card for New Game+',
    '_g90_after': 'The save is done: the run ends here',
    '_g75_door48': 'Hear the radio, drop to the storage floor, and go through the security room to the dock door',
    '_g45_deck': 'Slide into the hold, jump to the north deck and refill the rifle',
    '_g45_trench': 'Drop into the trench, break the box for shotgun shells, back up to the crate',
    '_g42_deck': "Onto the deck, over the trench to Gary's bomb, then down the trench and back up the crates", '_g42_item': "Shoot the second Gunner, take Gary's bomb",
}


SEGMENTS = {
    'probe': Segment('probe', 'probe', 'fork_states.title_inputs + a synthetic pad', probe_run, probe_done),
    's01_title_newgame': Segment('s01_title_newgame', 'S01 title, New Game, first control',
                                 'fork_states.title_inputs; route_capture dmg_beat_new_game flow', s01_run, s01_done),
    's02_area11': Segment('s02_area11', 'S02 AREA11, the rear entrance',
                          'route_capture BEATS 01..08, 10..15 (FIRST_LEVEL_ROUTE.md) + BR_BEATS pickups (CAPTURES_C10.md); '
                          'plateau walk: 11_crevice_prompt\'s points',
                          beats(S02_PICKUPS, S02_MAIN, lead_in=60), s02_done,
                          floor=(80.0, 0.0)),
    's03_area01': Segment('s03_area01', 'S03 AREA01 sub 0, tunnel B',
                          'route_capture A01_BEATS (SECOND_LEVEL_ROUTE.md a01_00..07, side a01_s0, s1, s2, s5); '
                          'threats.py monitor (FULL_RUN_PLAN 3.1, 3.2)',
                          beats(S03, S03_MAIN, guard={'rock', 'melee', 'heal'}), s03_done, floor=(70.0, 30.0)),
    's04_area00': Segment('s04_area00', 'S04 AREA00 subs 0 / 1, tunnel A',
                          'route_capture A00_BEATS (THIRD_LEVEL_ROUTE.md a00_00..10); threats.py monitor',
                          beats(S04, guard={'rock', 'melee', 'heal'}), s04_done, floor=(70.0, 30.0)),
    's05_area01_area02': Segment('s05_area01_area02', 'S05 AREA01 -> AREA02, tunnel C',
                                 'route_capture A01R_BEATS + A02_BEATS (FOURTH_LEVEL_ROUTE.md a01r_00..03, '
                                 's0, a02_00..05); threats.py monitor',
                                 beats(S05, S05_MAIN, guard={'rock', 'melee', 'heal'}), s05_done,
                                 floor=(70.0, 60.0)),
    's06_area04': Segment('s06_area04', 'S06 AREA04 sub 0, storage (first visit)',
                          'route_capture A04_BEATS (FIFTH_LEVEL_ROUTE.md a04_00..05, s2); threats.py monitor',
                          beats(S06, S06_MAIN, guard={'rock', 'melee', 'heal'}), area_done('16', 'the AREA22 arrival'),
                          floor=(60.0, 70.0)),
    's07_area22_area06': Segment('s07_area22_area06', 'S07 AREA22 -> AREA01 upper floor -> AREA06',
                                 'route_capture A22_BEATS + A01U_BEATS (SIXTH a22_00..02, SEVENTH a01u_00..02); '
                                 'threats.py monitor',
                                 beats(S07, guard={'rock', 'melee', 'heal'}), area_done('06', 'the AREA06 arrival'),
                                 floor=(60.0, 70.0)),
    's08_area06': Segment('s08_area06', 'S08 AREA06, the command centre',
                          'route_capture A06_BEATS + A06B_BEATS (SEVENTH a06_00..03, EIGHTH a06b_00..01); '
                          'pickups: area_overview deferred group 0x826000 + EMCL height map; threats.py monitor',
                          beats(S08, S08_MAIN, guard={'rock', 'melee', 'heal'}), area_done('01', 'AREA01 entry 7'),
                          floor=(60.0, 70.0)),
    's09_storage_boss': Segment('s09_storage_boss', 'S09 AREA01 -> AREA22 -> AREA04 storage boss -> AREA13',
                                'route_capture A01V/A22B/A04B_BEATS (EIGHTH a01v_00..02, a22b_00..01, a04b_00..03); '
                                'the port\'s capture_boss_fight.py shotgun beats (fork recording 2026-10-30); '
                                'pickups: area_overview group 0x826930 + EMCL; threats.py monitor',
                                beats(S09, guard={'rock', 'melee', 'heal'}), area_done('0d', 'the AREA13 arrival'),
                                floor=(30.0, 100.0)),
    's10_area13': Segment('s10_area13', 'S10 AREA13, the main compound -> AREA19 entry 10',
                          'route_capture A13/A13C/A13D/A19B_BEATS (NINTH a13_00..03, ELEVENTH a13c_00..06, '
                          'TWELFTH a13d_00..07, a19b_00); pickups: area_overview group 0x829D00 + EMCL; '
                          'scouted hidden (FULL_RUN_PLAN 13); threats.py monitor',
                          beats(S10, guard={'rock', 'melee', 'heal'}), area_done('13', 'AREA19 entry 10'),
                          floor=(70.0, 20.0)),
    's11_area19': Segment('s11_area19', 'S11 AREA19 sub 0, the filtration plant -> sub 1 door [52]',
                          'route_capture A19B/A19C_BEATS (TWELFTH a19b_01..02, THIRTEENTH a19c_00..07); dog tag 11: '
                          'area_overview group of AREA19 sub 0 + EMCL; threats.py monitor',
                          beats(S11, guard={'rock', 'melee', 'heal'}), area_done('13', 'AREA19 sub 1 door [52]'),
                          floor=(60.0, 40.0)),
    's12_area19_area15': Segment('s12_area19_area15', 'S12 AREA19 sub 1 -> sub 0 -> the stair tower -> AREA15',
                                 'route_capture A19D_BEATS (FOURTEENTH a19d_00..20); threats.py monitor',
                                 beats(S12, guard={'rock', 'melee', 'heal'}), area_done('0f', 'the AREA15 arrival'),
                                 floor=(45.0, 50.0)),
    's13_area15': Segment('s13_area15', 'S13 AREA15, building B -> AREA19 sub 1 entry 4',
                          'route_capture A15_BEATS + A15B_BEATS (FOURTEENTH a15_00..01, FIFTEENTH a15b_00..04); '
                          'threats.py monitor',
                          beats(S13, guard={'rock', 'melee', 'heal'}), area_done('13', 'AREA19 sub 1 entry 4'),
                          floor=(80.0, 10.0)),
    's14_area19_area03': Segment('s14_area19_area03', 'S14 AREA19 sub 1 -> sub 0 -> AREA03 entry 1',
                                 'route_capture A19E_BEATS (FIFTEENTH a19e_00..07); threats.py monitor',
                                 beats(S14, guard={'rock', 'melee', 'heal'}), area_done('03', 'the AREA03 arrival'),
                                 floor=(50.0, 60.0)),
    's15_area03': Segment('s15_area03', 'S15 AREA03, tunnel D -> AREA08 entry 0',
                          'route_capture A03_BEATS + A03B_BEATS (FIFTEENTH a03_00, SIXTEENTH a03b_00..06); '
                          'dog tag 3: area_overview AREA03 sub 1 + EMCL; threats.py monitor',
                          beats(S15, guard={'rock', 'melee', 'heal'}), area_done('08', 'the AREA08 arrival'),
                          floor=(50.0, 70.0)),
    's16_area08': Segment('s16_area08', 'S16 AREA08, the level-2 lab -> AREA03 sub 2 entry 1',
                          'route_capture A08_BEATS (SIXTEENTH a08_00..06); booster A: 002160B0 kind 3 (BM); '
                          'the recharger [8]: area_overview AREA08 sub 3; threats.py monitor',
                          beats(S16, guard={'rock', 'heal'}), area_done('03', 'the AREA03 sub 2 arrival'),
                          floor=(50.0, 80.0)),
    's17_area03_area04': Segment('s17_area03_area04', 'S17 AREA03 sub 2 -> sub 1 -> AREA04 sub 1 entry 2',
                                 'route_capture A03C_BEATS + A03D_BEATS (SIXTEENTH a03c_00..01, SEVENTEENTH '
                                 'a03d_00..01); threats.py monitor',
                                 beats(S17, guard={'rock', 'heal', 'shoot'}), area_done('04', 'the AREA04 arrival'),
                                 floor=(40.0, 95.0)),
    's18_area04': Segment('s18_area04', 'S18 AREA04 sub 1, storage (third visit) -> AREA07 entry 0',
                          'route_capture A04D_BEATS (SEVENTEENTH a04d_00..02); threats.py monitor',
                          beats(S18, guard={'rock', 'heal', 'shoot'}), area_done('07', 'the AREA07 arrival'),
                          floor=(40.0, 95.0)),
    's19_area07': Segment('s19_area07', 'S19 AREA07, the level-1 lab -> AREA04 sub 1 entry 10',
                          'route_capture A07B_BEATS (SEVENTEENTH a07b_00..07); the vaccine and the bed: '
                          'area_overview AREA07 subs 0 / 3 + EMCL; threats.py monitor',
                          beats(S19, guard={'rock', 'heal', 'shoot'}), area_done('04', 'AREA04 sub 1 entry 10'),
                          floor=(70.0, 30.0)),
    's20_area04_b1': Segment('s20_area04_b1', 'S20 AREA04 sub 1, the hall to door [44] (B1) -> AREA03 sub 1 entry 0',
                             'route_capture A04E_BEATS (EIGHTEENTH a04e_00); B1 scouted hidden (FULL_RUN_PLAN 15, '
                             '16): 0x825510 / 0x825880 / 0x825B00 (C), 0015EC50 (C), the sub-1 EMCL, the live pool; '
                             'threats.py monitor',
                             beats(S20, guard={'rock', 'heal'}), area_done('03', 'AREA03 sub 1 entry 0'),
                             floor=(40.0, 95.0)),
    's21_area03': Segment('s21_area03', 'S21 AREA03 sub 1 -> sub 0 -> AREA19 entry 0 (dog tags 13, 6)',
                          'scouted hidden (FULL_RUN_PLAN 17): AREA03 door table (WORLD_GRAPH), 0x825DF0 / 0x8265D0 '
                          '(C), 0015AE20 (C), 001BECC0 / 001BE5F0 (C), the sub-0 / sub-1 EMCL, the live pool; '
                          'route_capture a03b_00 / a03b_01 / a03c_01 / a03_00 reversed; threats.py monitor',
                          beats(S21, guard={'rock', 'heal'}), area_done('13', 'AREA19 entry 0'),
                          floor=(35.0, 90.0)),
    's21b_area19': Segment('s21b_area19', 'S21 AREA19 entry 0 -> the tower\'s y-450 landing: [53], C64 0x24',
                           'route_capture a19e_06 (reversed), a19d_16, a19d_17 / a19d_19 points; AREA19 0x827550 '
                           '(C) and its polygon 0x82F820; threats.py monitor',
                           beats(S21B, guard={'rock', 'heal', 'shoot'}), done_item(0x24, 'C64 0x24 held'),
                           floor=(35.0, 90.0)),
    's22_area15': Segment('s22_area15', 'S22 AREA15 subs 0 / 1: Cindy (flag 0x2C), dog tag 9, the bed',
                          'scouted hidden (FULL_RUN_PLAN 18): func_overlay_AREA15_00824E10 (C), 001551B0 (C), the '
                          'use scan (FINDINGS item system 3), the sub-0 / sub-1 EMCL (heightmap.py --path), the '
                          'live pool; route_capture a19d_20, a15_00, a15_01, a15b_03; threats.py monitor',
                          beats(S22, guard={'rock', 'heal', 'shoot'}), s22_done, floor=(70.0, 30.0)),
    's23a_area19': Segment('s23a_area19', 'S23 (1) AREA19 the tower -> the deck -> door [25] -> AREA03 entry 1',
                           'route_capture a19e_s0_down694, a19e_06 (walk), a19e_07_door25; scouted hidden (FULL_RUN_PLAN '
                           '19): the catwalk railing, 0015EC50 (C) per-area refusals; threats.py monitor',
                           beats(S23A, guard={'rock', 'heal', 'shoot'}), area_done('03', 'the AREA03 arrival'),
                           floor=(70.0, 30.0)),
    's23b_area03_area04': Segment('s23b_area03_area04', 'S23 (2) AREA03 -> door [24] -> AREA04 upper level -> lift [57] -> AREA13',
                                  'scouted hidden (FULL_RUN_PLAN 19): AREA03 door table (WORLD_GRAPH), a03_00 / a03b_00 / '
                                  'a03f / a03e lines, 0015EC50 (C), the AREA03 / AREA04 sub-1 EMCL, the live pool; '
                                  'threats.py monitor',
                                  beats(S23B, guard={'rock', 'heal'}), area_done('0d', 'the AREA13 arrival'),
                                  floor=(50.0, 60.0)),
    's23c_area13': Segment('s23c_area13', 'S23 (3) AREA13 doors [8] / [14] / [17] -> the hatch [62] -> AREA19 entry 9',
                           'route_capture A13_BEATS lines (NINTH a13_00..05) with live owners; scouted hidden '
                           '(FULL_RUN_PLAN 19); threats.py monitor',
                           beats(S23C, guard={'rock', 'heal'}), area_done('13', 'AREA19 entry 9'),
                           floor=(60.0, 40.0)),
    's23d_area19': Segment('s23d_area19', 'S23 (4) AREA19 entry 9 -> the duct -> reader [21] -> door [22] -> '
                           'the creature -> missile launcher B, battery 24',
                           'route_capture a19_00 / a19_01 (TENTH); scouted hidden (FULL_RUN_PLAN 20): 00158810 / '
                           '001576E0 (C), 001B41F0 (C), the sub-0 EMCL (heightmap.py), the live pool; threats.py '
                           'monitor',
                           beats(S23D, guard={'rock', 'heal', 'shoot'}), done_item(0x1D, 'battery 24 held'),
                           floor=(50.0, 70.0)),
    's23d2_area19': Segment('s23d2_area19', 'S23 (4) AREA19 entry 9 -> the duct -> reader [21] -> door [22] -> '
                            'the creature by peeks -> missile launcher B, battery 24',
                            'route_capture a19_00 / a19_01 (TENTH); scouted hidden (FULL_RUN_PLAN 20): 00158810 / '
                            '001576E0 (C), 001B41F0 (C), the sub-0 EMCL (heightmap.py), the live pool; threats.py '
                            'monitor',
                            beats(S23D2, guard={'rock', 'heal', 'shoot'}), done_item(0x1D, 'battery 24 held'),
                            floor=(40.0, 30.0)),
    's24a_area19_area13': Segment('s24a_area19_area13', 'S24 (1) AREA19 the battery floor -> door [22] -> the duct -> '
                                  'the ladder -> AREA13 doors [17] / [14] / [8] -> the lift [10] -> AREA04 entry 7',
                                  'route_capture a19_02, a13b_00..05 (TENTH) with live owners; scouted hidden '
                                  '(FULL_RUN_PLAN 20); threats.py monitor',
                                  beats(S24A + S24B, guard={'rock', 'heal', 'shoot'}),
                                  area_done('04', 'AREA04 sub 1 entry 7'), floor=(60.0, 60.0)),
    's24b_area04_area22': Segment('s24b_area04_area22', 'S24 (2) AREA04 the east balcony -> door [43] -> AREA22 -> '
                                  'door [8] -> AREA01 sub 1 entry 6',
                                  'route_capture a22_00 / a22_01 (SIXTH), a22_02 with its sub check; the sub-1 EMCL '
                                  '(heightmap.py), the live pool; scouted hidden (FULL_RUN_PLAN 20); threats.py monitor',
                                  beats(S24D, guard={'rock', 'heal', 'shoot'}),
                                  area_done('01', 'AREA01 sub 1 entry 6'), floor=(60.0, 60.0)),
    's25a_area01_area22': Segment('s25a_area01_area22', 'S25 (1) AREA01 sub 1 entry 6 -> door [14] -> AREA22: the reader '
                                  '[9], door [10], booster B and shells -> door [6] -> AREA04 sub 1 entry 1',
                                  'route_capture a01u_s1 (door [18]\'s Use point), a22_s1 / a22_s2 (SIXTH), a22b_00 / '
                                  'a22b_01 (EIGHTH) lines; 001576E0 / 001580C0 (C) and SIXTH 2.2 for the reader; the '
                                  'AREA01 EMCL (heightmap.py: the catwalk railings); scouted hidden (FULL_RUN_PLAN 21); '
                                  'threats.py monitor',
                                  beats(S25A, guard={'rock', 'heal', 'melee'}), area_done('04', 'AREA04 sub 1 entry 1'),
                                  floor=(70.0, 60.0)),
    's25b_area04_area00': Segment('s25b_area04_area00', 'S25 (2) AREA04 the conveyor -> slider [41] -> AREA02 sub 2, '
                                  'the seal -> AREA01 sub 1, the drawbridge (B2), the tunnel -> AREA00 sub 2 entry 0',
                                  'route_capture a04e_01, a02c_00 / a02c_01 (EIGHTEENTH), a01w_s0, a01_06 / a01r_00 '
                                  '(SECOND, FOURTH) lines; 0x826200 (C) for the bridge; the AREA04 sub-1 / AREA02 / '
                                  'AREA01 EMCL (heightmap.py), the live pool; scouted hidden (FULL_RUN_PLAN 21); '
                                  'threats.py monitor',
                                  beats(S25B, guard={'rock', 'heal'}), area_done('00', 'AREA00 sub 2 entry 0'),
                                  floor=(50.0, 70.0)),
    's26a_area00_boss': Segment('s26a_area00_boss', 'S26 (1) AREA00 sub 2 entry 0 -> the east floor -> the strip (B3), '
                                'recovery A -> [30]\'s quad: the Section A boss fight starts',
                                'scouts.py g14_onstrip (G14_EAST2, the ledge grab at z -1565), g15_quad; 0x82B740 / '
                                '0x82ABC0 read from RAM; scouted hidden (FULL_RUN_PLAN 22, 23); threats.py monitor',
                                beats(S26A, guard={'rock', 'heal'}), s26a_done, floor=(50.0, 70.0)),
    's26b_area00_boss': Segment('s26b_area00_boss', 'S26 (2) AREA00 sub 2: the Section A boss killed (R2 shotgun '
                                'shells at its x5 quad from inside its gas range), booster B at infection 92',
                                'the creature 0014D260 / 0014E670 / 0014E9C0 (C, port em_area00s2_creature*.c); '
                                'scouts.py g15_search (checkpoint search) and g15_plan (replay); FULL_RUN_PLAN 22, 23',
                                beats(S26B, guard={'rock'}), s26b_done, floor=(50.0, 100.0)),
    's26c_area00_item26': Segment('s26c_area00_item26', 'S26 (3) AREA00 sub 2: the reader [19] (C64 0x24), the slider '
                                  '[20], item 0x26 on the counter, back over the strip to the east floor',
                                  'route_capture k00_beat_reader (the reader\'s Use); the room\'s EMCL (heightmap.py: the '
                                  'counter); scouts.py g15_post / g15_counter (FULL_RUN_PLAN 23); threats.py monitor',
                                  beats(S26C, guard={'rock', 'melee', 'heal'}), s26c_done, floor=(50.0, 100.0)),
    's26d_area00_area14': Segment('s26d_area00_area14', 'S26 (4) AREA00 sub 2: onto [23], item 0x26 at the train panel '
                                  '[28] (the EVENT page): the train ride, AREA14 entry 0',
                                  'route_capture k01_beat_slab / k01_beat_item26 (0x826790, 00184D20: C / BM); scouted '
                                  'hidden (FULL_RUN_PLAN 23, 24: scouts.g16_fight / g16_go search); threats.py monitor',
                                  beats(S26D, guard={'rock', 'melee', 'heal'}), area_done('0e', 'AREA14 entry 0'),
                                  floor=(50.0, 100.0)),
    's27a_area14_spikes': Segment('s27a_area14_spikes', 'S27 (1) AREA14 entry 0: the crate 1791, the block 1453, the ramp, '
                                  'the climbing spikes g[1] (C64 0x19) on the bench',
                                  'route_capture k01_beat_item19 (our constructed-start beat, port EIGHTEENTH 7d); '
                                  'scouted hidden (FULL_RUN_PLAN 24)',
                                  beats(S27A, guard={'rock', 'melee', 'shoot'}), done_item(0x19, 'the climbing spikes'),
                                  floor=(50.0, 100.0)),
    's27b_area14_tag2': Segment('s27b_area14_tag2', 'S27 (2) AREA14: the script of [0], dog tag 2 at the base of the face',
                                'route_capture k01_face_climb (port EIGHTEENTH 7d); dog tag 2 at (349.5, 431.9, 1283.6) '
                                '(FULL_RUN_PLAN 4); not solved (FULL_RUN_PLAN 24)',
                                beats(S27B, guard={'rock', 'melee', 'shoot'}), done_item(0x2E, 'dog tag 2'),
                                floor=(50.0, 100.0)),
    's27c_area14_face': Segment('s27c_area14_face', 'S27 (3) AREA14: the 0x33 face climbed to the top, booster A g[2] '
                                'used at once, recovery A g[4] taken',
                                'route_capture k01_face_climb / k01_beat_face (port EIGHTEENTH 7d); heightmap.py (the '
                                "top's west strip); scouted hidden (FULL_RUN_PLAN 25)",
                                beats(S27C, guard={'rock', 'melee', 'shoot'}), done_item(0x1E, 'recovery A g[4]'),
                                floor=(50.0, 100.0)),
    's28z_area14_booster': Segment('s28z_area14_booster', "S28 (0) AREA14: the ramp's two slides steered onto the ledge, "
                                   'booster A g[8] used at once (infection -30), the valley, the crate and block climbs, the '
                                   'face again, back across the top to g[4]',
                                   'the EMCL (heightmap.py --below: the ramp\'s slope polygons, 001A4030 class 0x1000); '
                                   'scouts.g19_ramp (fork checkpoints: the steering), route_capture k01_beat_item19 (the '
                                   'climbs), k01_face_climb; FULL_RUN_PLAN 27',
                                   beats(S28Z, guard={'rock', 'melee', 'shoot'}), s28z_done, floor=(50.0, 100.0)),
    's28a_area14_area18': Segment('s28a_area14_area18', 'S28 (1) AREA14: recovery A g[6] in the box, round to the plane\'s '
                                  'west side, a ledge climb onto the cabin floor, down the cargo ramp into 00190F20\'s quad: '
                                  'AREA18 entry 0',
                                  'route_capture k01_beat_plateau (the box); the EMCL read (FULL_RUN_PLAN 25: the 0x53 '
                                  'fences, the hull walls 0x51 up to the floor 705); scouts.g17_s28 (the wait, fork '
                                  'checkpoints); 00190F20 / 001B1EA0 (C)',
                                  beats(S28A, guard={'rock'}), area_done('12', 'AREA18 entry 0'),
                                  floor=(50.0, 100.0)),
    's28b_area18_area14': Segment('s28b_area18_area14', "S28 (2) AREA18: the slide into the hold, gunner [6] by the "
                                  "shotgun, the crate and the south deck, the jump north, item 0x28 (Gary's bomb), gunner "
                                  "[5] passed, down into the trench and back through the hold, the crate, the south deck and the bridging crate, "
                                  "the crates up the ramp: AREA14 entry 1 ([4]'s script)",
                                  'the live grid (scouts.g18_grid: heightmap.py on grid.bin); 0015DF10 (ledge climb up to '
                                  '32), 0015EC50 (running jump); 00190F20 (C: x <= 285); scouts.g18_jumps / g18_wjumps / '
                                  'g18_AB (fork checkpoints), g18_search (the hold wait); FULL_RUN_PLAN 26',
                                  beats(S28B, guard={'rock'}), s28b_done, floor=(50.0, 100.0)),
    's29_area14_area17': Segment('s29_area14_area17', "S29 AREA14: [4]'s script at entry 1, out of the cabin, back across "
                                 "the plateau to the top, west to [6]'s Use point: AREA17 entry 0",
                                 'AREA14 0x825FD0 / script 0x828120 / 0x825C40 (FULL_RUN_PLAN 2 S29); heightmap.py on '
                                 'area14.emcl (the top floor west); G41_TO_HULL / AREA14_PLATEAU reversed',
                                 beats(S29, guard={'rock', 'melee', 'shoot'}), area_done('11', 'AREA17 entry 0'),
                                 floor=(50.0, 100.0)),
    's29b_area14_area17': Segment('s29b_area14_area17', "S29 (2) AREA14 entry 1 after the re-entry line: G47_CABIN_WAIT "
                                  "in the cabin, out past the hull corner, back across the plateau to the top, west to "
                                  "[6]'s Use point: AREA17 entry 0",
                                  'scouts.g23_s29search (the cabin wait); the S29 line (FULL_RUN_PLAN 28); FULL_RUN_PLAN 32',
                                  beats(S29B, guard={'rock', 'melee'}), area_done('11', 'AREA17 entry 0'),
                                  floor=(30.0, 100.0)),
    's30a_area17_ramp': Segment('s30a_area17_ramp', "S30 (1) AREA17 entry 0: [30]'s intro skipped (START once action "
                                "0x41 runs), north along the ring, two ledge climbs onto the north arc, east, down the "
                                "ramp to its waiting point, recovery A there",
                                'scouts.g21_arrive / g21_lab (FULL_RUN_PLAN 30: the skip, the way onto the disc); '
                                'scouts.g22_beats (GUIDED-23: the skip timing, the walk, the heal); FULL_RUN_PLAN 32',
                                beats(('_g46_skip', '_g46_ring', '_g46_heal'), guard={'rock'}),
                                area_done('11', 'AREA17, the ramp'), floor=(30.0, 100.0)),
    's30b_area17_roger': Segment('s30b_area17_roger', "S30 (2) AREA17 from the ramp: Roger killed (one missile dodge, "
                                 "six shells from the disc, G48_PLAN), his death script, the knife C64 0x2C, dog tag 14",
                                 'scouts.g48_fight (searched g24_f13, straight g24_p1); 00133E30 / 001368D0 (C: the '
                                 'fight, the hit intake); scouts.g48_after (the knife, tag 14); FULL_RUN_PLAN 33',
                                 beats(('_g48_fight', '_g48_knife'), guard={'rock'}), s30b_done, floor=(5.0, 100.0)),
    's30c_area17_cable': Segment('s30c_area17_cable', "S30 (3) AREA17 after Roger: [33]'s panel (the bridge scene), "
                                 "across to the east platform, [34]'s scene (Gary's bomb given), recovery A g[5] and the "
                                 "console [36] in the booth (the disk, the harness dropped), the harness, dog tag 15, the "
                                 "checks (knife, tags 14 / 15), the cable: AREA11 entry 3",
                                 'the live grid (scouts.g18_grid at g47); overlay AREA17 [33] 0x8245A0 / [34] 0x824700 / '
                                 '[36] 0x825EA0 / [38] 0x825470 (C); 0015D4C0 case 0x20, 0016BC40 (C: the cable); '
                                 '00183EF0 (C: the use test); scouts.g49_major / g49_usetest / g22_beats; FULL_RUN_PLAN 34',
                                 beats(S30C, guard={'rock'}), area_done('0b', 'AREA11 entry 3'), floor=(5.0, 100.0)),
    's31a_area11_area01': Segment('s31a_area11_area01', 'S31 (1) AREA11 again: the plateau, the climb onto the pipe, '
                                  'the east pipe end, the crevice jump, the east tower, the tower jump, the exit fan: '
                                  'AREA01 sub 1 entry 4',
                                  'the live grid (scouts.g18_grid at g48); route_capture beats 11..15 (FIRST_LEVEL_ROUTE.md '
                                  '11..15: the pipe end, the crevice, the tower climb approach, the tower jump, the fan '
                                  'window); overlay AREA11 0x827630 (C: the fan pair); scouts.g50_walk / g50_fan; '
                                  'FULL_RUN_PLAN 35',
                                  beats(S31A, guard={'rock'}), area_done('01', 'AREA01 sub 1 entry 4'),
                                  floor=(50.0, 60.0)),
    's31b_area01_area02': Segment('s31b_area01_area02', 'S31 (2) AREA01 sub 1: north from entry 4 over the flat '
                                  "drawbridge to entry 3's room, its east door: AREA02 sub 1, the supply room",
                                  'the live grid (scouts.g18_grid at the scouted AREA01 arrival); segments.g34_bridge '
                                  'reversed; scouts.g50_walk; FULL_RUN_PLAN 35',
                                  beats(S31B, guard={'rock'}), area_done('02', 'AREA02 sub 1 (the supply room)'),
                                  floor=(50.0, 60.0)),
    's31c_area02_area04': Segment('s31c_area02_area04', 'S31 (3) AREA02: door [9] to the store, the vaccine g[1], door '
                                  '[9] back, the bed [0] (100 / 0), the duct to the south tunnel, north and along the '
                                  'rails, over the stopped car, the east platform, door [25]: AREA04 entry 0',
                                  '00183EF0 / 00184BA0 / 0015AE20 (C: the use test; the vaccine is archetype 3, |dy| <= '
                                  '17 + 3.5 from below); route_capture a02_00_duct / a02_03_over_wreck / '
                                  'a02_05_progression_exit / a02_s0_mts_bed; scouts.g52_vacc / g50_walk / g17_run; '
                                  'FULL_RUN_PLAN 36',
                                  beats(S31C, guard={'rock', 'melee', 'heal'}), area_done('04', 'AREA04 entry 0'),
                                  floor=(60.0, 20.0)),
    's32a_area03_tag7': Segment('s32a_area03_tag7', 'S32 (1) AREA03 sub 1 from entry 0: the passage, the duct to door '
                                '[26]\'s room, the corridor\'s and the block\'s leapers shot, the box broken, dog tag 7, the '
                                'curtains, the slider [29]: AREA03 sub 2 entry 0',
                                "S21's beats (FULL_RUN_PLAN 17), GUIDED-29's duct and box (36); 001418F0 / 00141A30 / 00140760 "
                                '(C: wake, stun, the leap after a stun); a03b_05_slider; scouts.t7_hunt; FULL_RUN_PLAN 37',
                                beats(S32A, guard={'rock', 'heal'}), sub_done('0302', 'AREA03 sub 2 entry 0'),
                                floor=(50.0, 40.0)),
    's32b_area03_tag10': Segment('s32b_area03_tag10', 'S32 (2) AREA03 sub 2: round the bar and the block, dog tag 10, '
                                 'the slider [5]; sub 1 west, the curtains, door [25]: AREA03 sub 0 entry 0',
                                 'the port EMCL of AREA03 sub 2 (the block and the bar); a03c_00_slider; a03c_01_duct; S21\'s '
                                 'door [25]; FULL_RUN_PLAN 37',
                                 beats(S32B, guard={'rock', 'heal'}), sub_done('0300', 'AREA03 sub 0 entry 0'),
                                 floor=(50.0, 40.0)),
    's32c_area03_area19': Segment('s32c_area03_area19', 'S32 (3) AREA03 sub 0 from entry 0 across Section D to the lift '
                                  '(the leapers follow), the car boarded by its doorway, the ride, the tunnel, the slider '
                                  '[15]: AREA19 entry 0',
                                  "S21's a03f_sub0 / a03f_lift (FULL_RUN_PLAN 17); the port EMCL of AREA03 sub 0 (the car's "
                                  'walls); scouts.t7_hunt (W: leaper log); FULL_RUN_PLAN 37',
                                  beats(S32C, guard={'rock', 'heal'}), area_done('13', 'AREA19 entry 0'),
                                  floor=(40.0, 40.0)),
    's33a_area15_cindy': Segment('s33a_area15_cindy', 'S33 (1) AREA19 entry 0: the deck, the ladder 694, the tower to the '
                                 'y-450 landing, door [50]; AREA15 sub 0, the slider [13]: Cindy takes the program disk; '
                                 'back by the slider and door [14]: AREA19 sub 1 entry 4',
                                 "S21's a19f_ladder694 / a19f_tower53 and S22's a15c_door50 / a15c_cindy / a15c_door14 "
                                 '(FULL_RUN_PLAN 17, 18); WORLD_GRAPH (AREA15 0x824990 / 0x824B40: C64 0x2B taken, '
                                 'D_00810847 bit 2, CC3 0x1C); scouts.g33_run; FULL_RUN_PLAN 38',
                                 beats(S33A, guard={'rock', 'heal'}), sub_done('1301', 'AREA19 sub 1 entry 4'),
                                 floor=(50.0, 30.0)),
    's33b_area19_area04': Segment('s33b_area19_area04', 'S33 (2) AREA19 sub 1 entry 4: the tower down, the ladder 694, '
                                  'the deck, the catwalk, door [25]; AREA03 sub 0 entry 1, the lift down, sub 0 to door '
                                  '[13], sub 1 to door [24]: AREA04 sub 1 entry 2',
                                  "S23's g24 / g25 beats as written (FULL_RUN_PLAN 19); scouts.g17_run; FULL_RUN_PLAN 38",
                                  beats(S33B, guard={'rock', 'heal'}), sub_done('0401', 'AREA04 sub 1 entry 2'),
                                  floor=(40.0, 30.0)),
    's33c_area04_area01': Segment('s33c_area04_area01', 'S33 (3) AREA04 sub 1 from entry 2: the upper level west -> east '
                                  'by two running jumps, the east balcony, door [43]; AREA22; door [8]: AREA01 sub 1 '
                                  'entry 6',
                                  "S23's g25 jumps (FULL_RUN_PLAN 19), S24's door [43] / AREA22 / door [8] (20); "
                                  'scouts.g17_run; FULL_RUN_PLAN 38',
                                  beats(S33C, guard={'rock', 'heal'}), sub_done('0101', 'AREA01 sub 1 entry 6'),
                                  floor=(40.0, 60.0)),
    's34a_area01_area06': Segment('s34a_area01_area06', 'S34 (1) AREA01 sub 1 entry 6: the gap jump, the catwalk south '
                                  'and west, door [15]: AREA06 sub 1 entry 0',
                                  "S07's a01u_00 / a01u_02 line (SEVENTH_LEVEL_ROUTE, route_capture A01U_*) re-steered for "
                                  'sub 1 (the catwalk first); WORLD_GRAPH (AREA01 sub 1 [15]); scouts.g61_run; FULL_RUN_PLAN 39',
                                  beats(S34A, guard={'rock', 'heal'}), sub_done('0601', 'AREA06 sub 1 entry 0'),
                                  floor=(40.0, 60.0)),
    's34b_area06_area16': Segment('s34b_area06_area16', 'S34 (2) AREA06 sub 1 entry 0: the NE pad, the slide down the east '
                                  'slope onto the fallen beam, along it and down into the pit, south round the box to the '
                                  'slider [1]: AREA16 entry 0',
                                  'AREA06 sub 1 placements (tools/placements.py 0x8283D0), the live grid and cell hulls '
                                  '(scouts.g62_s34a / g62_hulls / g62_hullbytes), 0x823580 (the arcs); scouts.g62_beats; '
                                  'FULL_RUN_PLAN 40',
                                  beats(S34B, guard={'rock', 'heal'}), sub_done('1000', 'AREA16 sub 0 entry 0'),
                                  floor=(30.0, 60.0)),
    's35a_area16_water': Segment('s35a_area16_water', 'S35 (1) AREA16 sub 0 entry 0: the pipe cut in the current, the '
                                 'cooling unit, the ice broken; the corridor south, the ramp, the upper corridor with '
                                 'three curtains and the pod; south to (445, 240) short of the panel [2]',
                                 'AREA16 overlay C (0x825800 / 0x8261A0 / 0x8263D0: counter 0x33, docs/AREA16_OVERLAY.md), '
                                 'the sub-0 placements (tools/placements.py 0x82ADB0), the live grid (scouts.g18_grid) '
                                 'and cell hulls (scouts.g62_hulls); scouts.g63_water / g61_run; FULL_RUN_PLAN 41',
                                 beats(S35A, guard={'rock', 'heal'}), sub_done('1000', 'AREA16 sub 0 (445, 240)'),
                                 floor=(30.0, 60.0)),
    's35b_area16_sub1': Segment('s35b_area16_sub1', 'S35 (2) AREA16 sub 0 from (446, 229.7): the panel [2] (the whole '
                                'charge), the slider [3], recovery B in the launcher room; back, north and west along '
                                'the y-200 corridor, the slider [1]: AREA16 sub 1 entry 0',
                                'the sub-0 placements (tools/placements.py 0x82ADB0), generator pads (FINDINGS GENERATOR; '
                                'scouts g64_steps pads), 00158EC0 cost by model, 0x8273F0 (C); scouts.g64_steps; '
                                'FULL_RUN_PLAN 42',
                                beats(S35B, guard={'rock', 'heal'}), sub_done('1001', 'AREA16 sub 1 entry 0'),
                                floor=(30.0, 70.0)),
    's35c_area16_recharge': Segment('s35c_area16_recharge', 'S35 (3) AREA16 sub 1 entry 0: west, the slider [1], the '
                                    'west stairs down, door [3] into the bed room, the recharger [6] (charge 0 -> 48), '
                                    'back out through door [3]',
                                    'the sub-1 placements and the live grid (FULL_RUN_PLAN 43, GUIDED-41); scouts.g64_steps '
                                    '(g65_a); FULL_RUN_PLAN 44',
                                    beats(S35C, guard={'rock', 'heal'}), sub_done('1001', 'AREA16 sub 1 by door [3]'),
                                    floor=(30.0, 70.0)),
    's35d_area16_booth': Segment('s35d_area16_booth', 'S35 (4) AREA16 sub 1 from door [3]: the stairs up, the middle '
                                 "room's scene (counter 0x31 = 1), the slider [2], the escalators down, the south strip, "
                                 'x 405 north, the booth [11] (Falken\'s dialogue played out): counter and flag 0x31 '
                                 '= 0xFF, out east to (404, 250)',
                                 'AREA16 overlay C 0x824540 / 0x824690 (docs/AREA16_OVERLAY.md), script ops (FINDINGS '
                                 '"DOOR SCRIPTS DECODED"), the live grid (scouts.g18_grid + heightmap.py); scouts.g64_steps '
                                 '(g66_a..g66_k); FULL_RUN_PLAN 44',
                                 beats(S35D, guard={'rock', 'heal'}), sub_done('1001', 'AREA16 sub 1 east of the booth'),
                                 floor=(30.0, 70.0)),
    's35e_area16_vaccine': Segment('s35e_area16_vaccine', 'S35 (5) AREA16 sub 1 from east of the booth: x 405 south, '
                                   'the ladder (0x3B) up, the sidestep, the hang strip (0x3D) east, the drop onto the '
                                   'y-150 platform, the vaccine g[7], the slide down the diagonal block to D, the column leaper shot at the '
                                   'landing, (380, 100)',
                                   'the ladder / hang states 0015D4C0, 00180460, 001662D0, 001809B0, 001647D0, '
                                   '0017E7C0, 0017C580 (C, lane VACCINE-READ); the live grid; scouts.g64_steps '
                                   '(g67_a..f); FULL_RUN_PLAN 45',
                                   beats(S35E, guard={'rock', 'heal'}), sub_done('1001', 'AREA16 sub 1 D (380, 100)'),
                                   floor=(20.0, 70.0)),   # GUIDED-44: the landing fight ends at 25 / 64; the bed (S35 (6)) restores 100 / 0 next
    's35f_area16_bed': Segment('s35f_area16_bed', 'S35 (6) AREA16 sub 1 D from (372, 93): the south strip west past the '
                               'large creature, escalators 2 and 1 up against their belts, the switch area past the '
                               'second creature, the slider [2] from the east, the middle and south rooms, the stairs '
                               'down, door [3], the bed [7] with the vaccine: 100 / 0',
                               '00183EF0 archetype 5 (the bed: within 14 of its centre, |dy| <= 4), 00157B30 (C); the '
                               'live grid (scouts.g18_grid + heightmap.py); scouts.g69_steps (g69_a..i); FULL_RUN_PLAN 47',
                               beats(S35F, guard={'rock', 'heal'}), sub_done('1001', 'AREA16 sub 1 the bed room'),
                               floor=(20.0, 70.0)),   # starts at 25 / 64; ends 100 / 0
    's35g_area16_out': Segment('s35g_area16_out', 'S35 (7) AREA16 sub 1 bed room: door [3], the stairs up, the slider '
                               '[1], the entry corridor at z 320 past the column leaper, the slider [0] to sub 0, the '
                               'curtains cut again, the slider [3]: missile launcher C, back west past the pod, the '
                               "ramp, the broken ice, sub 0's [7]: AREA06 entry 3 (the pit)",
                               '0x8273F0 (C: a column built after counter 0x31 = 0xFF has no child); the sub-0 beats '
                               'g63_corridor / g64_west reversed; scouts.g69_steps (g70_a..c); FULL_RUN_PLAN 47',
                               beats(S35G, guard={'rock', 'heal'}), area_done('06', 'AREA06 entry 3 (the pit)'),
                               floor=(50.0, 50.0)),
    's36a_area06_area01': Segment('s36a_area06_area01', 'S36 (1) AREA06 sub 1 entry 3 (the pit): the west ramp (surface '
                                  '0x35) up to the west floor, the room\'s ladder to its roof, a ledge climb onto the '
                                  'y-100 catwalk, the MTS vaccine, a running jump east over the railing, door [4]: '
                                  'AREA01 entry 7',
                                  'the live grid (scouts.g18_grid + heightmap.py at g67\'s end); placements.py AREA06 sub 1; '
                                  'scouts.g71_steps (s36_a..); FULL_RUN_PLAN 48',
                                  beats(S36A, guard={'rock', 'heal'}), area_done('01', 'AREA01 entry 7'),
                                  floor=(50.0, 50.0)),
    's36b_area01_area04': Segment('s36b_area01_area04', 'S36 (2) AREA01 sub 1 entry 7: S09\'s catwalk east, the gap '
                                  'jump, door [18], AREA22 to door [7] and door [6]: AREA04 sub 1 entry 1',
                                  "S09's beats (a01v_00..02, a22b_00..01; SEVENTH / EIGHTH_LEVEL_ROUTE.md); scout "
                                  's36_probe2 from g68; FULL_RUN_PLAN 48',
                                  beats(S36B, guard={'rock', 'heal'}), sub_done('0401', 'AREA04 sub 1 entry 1'),
                                  floor=(50.0, 50.0)),
    's37a_area04_area13': Segment('s37a_area04_area13', 'S37 (1) AREA04 sub 1 entry 1: the east balcony north, the lift '
                                  '[57], AREA13: doors [8] and [14] out, the roof ladder, the walkway, down the fallen '
                                  'boom and the slope, the south roof (stair, ladders, the running jump), door [20]: '
                                  'entry 5',
                                  "g25_lift57's buttons; NINTH a13_00..01, ELEVENTH a13c_01 / 05 / 06 and TWELFTH "
                                  "a13d_00..06's lines (route_capture); scouts s37_a1..a4; FULL_RUN_PLAN 49",
                                  beats(S37A, guard={'rock', 'melee', 'heal'}), sub_done('0d0005', 'AREA13 entry 5'),
                                  floor=(50.0, 50.0)),
    's37b_area19_tag11': Segment('s37b_area19_tag11', 'S37 (2) AREA13 entry 5: the hatch [63] to AREA19 sub 0 entry 10, '
                                 'down its ladder, the east ledge and the ledge climb onto the y-190 platform, dog tag '
                                 '11, back along the ledge and up entry 10\'s ladder: AREA13 entry 7',
                                 "TWELFTH a13d_07 / a19b_00..01 (route_capture), a19_tag11's line; the live pool and "
                                 'heightmap.py (AREA19 sub 0); scouts s37_b1..b13, s48_*; FULL_RUN_PLAN 49, 50 (the '
                                 "monitor's heavy stab for the bugs: 'stab')",
                                 beats(S37B, guard={'rock', 'stab', 'heal'}), area_done('0d', 'AREA13 entry 7'),
                                 floor=(50.0, 50.0)),
    's37b2_area19_tag11_gl': Segment('s37b2_area19_tag11_gl', 'S37 (2) with the six-shot grenade launcher: AREA19 entry 0 '
                                     '(the deck), the roof ladder, the harness cable, door [31]: the launcher, recovery A, '
                                     'napalm; back out, the drop to the y-210 floor, door [27] to the entry-10 rooms, the '
                                     'east ledge, dog tag 11, back up entry 10\'s ladder: AREA13 entry 7',
                                     'heightmap.py and the attribute polygons of the AREA19 sub 0 EMCL (the ladder 0x32 at '
                                     'x 1006.4, the pad 0x20, the cable 0x3C, the box\'s open north wall); 0015D4C0 case '
                                     '0x20, 0017C580 (C); the door table (placements 27, 31); the live pool; scouts '
                                     's60_*; FULL_RUN_PLAN 61',
                                     beats(S37B2, guard={'rock', 'stab', 'heal'}), area_done('0d', 'AREA13 entry 7'),
                                     floor=(50.0, 50.0)),
    's37x_area04_area19': Segment('s37x_area04_area19', 'S37 (0) AREA04 sub 1 entry 1: the east balcony north to the '
                                  'pillar top, the running jumps west onto the alcove machine and the lift [36]\'s pillar '
                                  'top, S20\'s crate [39], boxes, jump and door [44]; AREA03 sub 1 to door [25]; sub 0 '
                                  'and the lift; the slider [15]: AREA19 entry 0',
                                  "g25_east / g25_machine reversed (0015EC50 tests the gap's floor), S20's b1_crate39.."
                                  "b1_door44, g25_door24 reversed, a03e_door25, S32C's a03f_sub0 / g58_lift; the live "
                                  'grid and pool (AREA04 sub 1); scouts s61_*; FULL_RUN_PLAN 62',
                                  beats(S37X, guard={'rock', 'stab', 'heal'}), area_done('13', 'AREA19 entry 0'),
                                  floor=(50.0, 50.0)),
    's37c_area13_area04': Segment('s37c_area13_area04', 'S37 (3) AREA13 entry 7: door [20] out, the south roof '
                                  'reversed (the ladders up, the running jump west, the ladders down, the stair), the '
                                  'slope, the fallen boom and the walkway up, the roof ladder down, the button [15], door '
                                  '[8], the lift [10]: AREA04 sub 1 entry 7',
                                  "TWELFTH a13d_00..06 and ELEVENTH a13c_05 / 06 reversed (route_capture), a13b_03 / "
                                  "g28_lift10; heightmap.py (AREA13 sub 0); scouts s49_a1..a4; FULL_RUN_PLAN 51",
                                  beats(S37C, guard={'rock', 'stab', 'melee', 'shoot', 'heal'}),
                                  sub_done('040107', 'AREA04 sub 1 entry 7'), floor=(50.0, 50.0)),
    's38a_area04_area20': Segment('s38a_area04_area20', 'S38 (1) AREA04 sub 1 entry 7: the radio dialogue, the east '
                                  'balcony south to the room\'s roof and the pillar ledge, the drop west to the hall '
                                  'floor, door [46] into the room under the balcony, door [48]: AREA20 entry 0',
                                  "WORLD_GRAPH AREA04 [46] / [48]; FIFTH a04_s3 (sub 0's door [42] Use point); "
                                  "g25_lift57's balcony line; the EMCL's walls (levels/04/sub1, scratch); scouts "
                                  's49_b0..b2; FULL_RUN_PLAN 51',
                                  beats(S38A, guard={'rock', 'stab', 'melee', 'shoot', 'heal'}),
                                  area_done('14', 'AREA20 entry 0'), floor=(50.0, 50.0)),
    's38b_area20_tag8': Segment('s38b_area20_tag8', 'S38 (2) AREA20 entry 0: a wait on the deck (the flyer), the '
                                'deck ladder and the y-143 level\'s ladder down to the y-90 floor, past the pod (75, '
                                '155), the box (71, 187) broken, a wait (the gunner), north along x 64 into the alcove, '
                                'dog tag 8 g[6] (C64 0x34)',
                                'the live grid (scouts.g18_grid at g73\'s end, FULL_RUN_PLAN 52); scouts.g76_search '
                                '(s51_pre: the deck wait; s51_w2: the box wait, fork checkpoints); FULL_RUN_PLAN 53',
                                beats(S38B, guard={'rock', 'stab', 'melee', 'shoot'}),
                                tag_done(0x34, 'dog tag 8 held in AREA20'), floor=(40.0, 50.0)),
    's38c_area20_area21': Segment('s38c_area20_area21', 'S38 (3) AREA20 from the alcove (g74\'s end): recovery B g[4], '
                                  'east over the y-90 floor, the knife and 15 tags checked, the gangway into [32]\'s '
                                  'quad: script 0x8270B0, AREA21 entry 3 and its arrival script 0x82B240',
                                  "[32] 0x8239B0 / 0x823BE0 and its quad 0x8273B0 (C, read live); the live grid "
                                  "(scouts.g18_grid at g74's end); scouts s52_a1 / a2 (g77_search); FULL_RUN_PLAN 54",
                                  beats(S38C, guard={'rock', 'stab', 'melee', 'shoot', 'heal'}),
                                  sub_done('150003', 'AREA21 entry 3'), floor=(30.0, 50.0)),
    's39a_area21_prep': Segment('s39a_area21_prep', 'S39 (1) AREA21 from entry 3 (g75\'s end): the vaccine g[6], door '
                                '[30], recovery B g[8] on the east roof (box broken), door [27] into the east room '
                                '(entry 1: counter 0x35 bit 1), the bed [40], out by [27] (entry 2: no trigger), door '
                                '[33] into the west room (entry 5: counter 0x35 = 3), recovery A g[4]; the fight not '
                                'started',
                                "[43] 0x826310's door-visit check (C, endgame plan section 1); the live grid "
                                "(scouts.g18_grid at g75's end); scouts s53_a1..a7 (g17_run / g78_steps); "
                                'FULL_RUN_PLAN 55',
                                beats(S39A, guard={'rock', 'stab', 'melee', 'shoot', 'heal'}), s39a_done,
                                floor=(50.0, 50.0)),
    's39b_area21_phase1': Segment('s39b_area21_phase1', 'S39 (2) AREA21 the fight, phase 1: out by door [33] (entry 6: '
                                  "script 0x82B5E0, Dennis's line; phase 1 spawns, every door locks), the west tower, "
                                  'the zip line, the Gatling [62]; phase 1 (0014EC00, 1000) shot down from the seat; '
                                  "its end leap and [45]'s scene 0x82BEC0 (phase 2 spawned)",
                                  '0014EC00 / 001513B0 / 0014EEF0 / 00150260 (port em_area21_creature_b*.c, decomp C), '
                                  '0014C220 / 0014CDD0 (the blobs); scouts s53_trig / s53_mount (GUIDED-53), s54_a..p '
                                  '(g80_track); FULL_RUN_PLAN 55 / 56',
                                  beats(S39B, guard={'rock', 'stab', 'melee', 'shoot', 'heal'}), s39b_done,
                                  floor=(30.0, 70.0)),
    's39c_area21_phase2': Segment('s39c_area21_phase2', "S39 (3) AREA21 the fight, phase 2: from g77's end (the deck) "
                                  'the walk back (west tower, zip line, Gatling [62]); phase 2 (00151590, 2000) worn '
                                  'down from the seat, every burst windup cancelled by an x5 round; its end and the '
                                  'scene 0x82C5C0 (the player on the deck)',
                                  '00151590 / 00151940 / 00152930 / 00153770 (port em_area21_creature_c*.c), 001AAA90 '
                                  '(the mount test), 001A6440 (round hits); FULL_RUN_PLAN 70.5; scouts '
                                  's57_fix1 / s57_fix2 / s57_cancel / s57_full (g82_steps, g81_track); FULL_RUN_PLAN 58',
                                  beats(S39C, guard={'rock', 'stab', 'melee', 'shoot', 'heal'}), s39c_done,
                                  floor=(10.0, 100.0)),
    's39d_area21_phase3': Segment('s39d_area21_phase3', "S39 (4) AREA21 the fight, phase 3: from g78's end (the deck) "
                                  'the six-shot grenade launcher fitted; the double (00137830, 2000): 18 grenades from '
                                  'the west stop timed off its guard, then the knife on the 14.8 ring; counter 0x37 = 1 '
                                  'and the ending script 0x82CBD0 starting',
                                  '00137830 / 001381D0 (the guard) / 001B41F0 (x5) / 0018AF50 (the grenade) / 001A91C0 '
                                  '(the blast) / 0017A970 (the sub-weapon); scouts s68_a..b (g89_steps, g89_combo); '
                                  'FULL_RUN_PLAN 66..68',
                                  beats(S39D, guard={'rock', 'stab', 'melee', 'shoot', 'heal'}), s39d_done,
                                  floor=(10.0, 100.0)),
    's40a_area21_ending': Segment('s40a_area21_ending', "S40 the ending: from g79's end (script 0x82CBD0 started) the "
                                  'script in full (Cross every 120 ticks on a held line, never START), the end task '
                                  '001AD740 with no input (the credits, the NG+ reset, the two pictures), the clear '
                                  'save on the card screen (port 1, EX_DATA.00, Yes) and the end task\'s teardown',
                                  '001AD740 (the end task) / 00225AC0 / 00225D20 / 00226070 (the card screen, decomp '
                                  'C); port SAVE_GAME.md section 6 (00227300); FULL_RUN_PLAN 69.2 / 70; '
                                  'scouts s69_a..b (g90_ending); FULL_RUN_PLAN 69',
                                  beats(S40A), s40a_done, floor=(0.0, 100.0)),
    's31d_area04_area03': Segment('s31d_area04_area03', 'S31 (4) AREA04 sub 1 from entry 0: the hall floor west round '
                                  'the tower to the lift [36] (raised since g20), the pillar, the crate [39], the north '
                                  'and west balconies, the jump onto the deck, door [44]: AREA03 sub 1 entry 0',
                                  "S20's B1 line (FULL_RUN_PLAN 16); the live grid (scouts.g18_grid at AREA04 entry 0); "
                                  'scouts.g52_a04 / g53_watch / g17_run; FULL_RUN_PLAN 36',
                                  beats(S31D, guard={'rock', 'heal'}), area_done('03', 'AREA03 sub 1 entry 0'),
                                  floor=(40.0, 40.0)),
    's28c_area14_area18': Segment('s28c_area14_area18', "S28 (3) AREA14 outside the plane (the fork-back from g42): "
                                  'G45_WAIT idle, the hull line, the cabin climb, the cargo ramp: AREA18 entry 0',
                                  'scouts.g22_search (13 waits from g42: 200..300 one beast hit of 25); 00190F20 (C); '
                                  'FULL_RUN_PLAN 31',
                                  beats(('_g45_plane',), guard={'rock'}), area_done('12', 'AREA18 entry 0'),
                                  floor=(30.0, 100.0)),
    's28d_area18_area14': Segment('s28d_area18_area14', 'S28 (4) AREA18 again: the slide, the crate, the jump north, the '
                                  'rifle refill 00159970 (80 -> 120), the trench box over shells g[4] (+6), the hold, the '
                                  "bridging crate, the crates up the ramp: AREA14 entry 1 (the cabin floor)",
                                  '00157CE0 / 00211970 (C: the refill); scouts.g22_beats / g22_menu (the order and the '
                                  'menu, measured); FULL_RUN_PLAN 31',
                                  beats(S28D, guard={'rock'}), s28d_done, floor=(30.0, 100.0)),
}

# The chain's order (take name, segment); `resume` plays the first not yet kept.
PLAN = [('g01_title_newgame', 's01_title_newgame'), ('g02_area11', 's02_area11'), ('g03_area01', 's03_area01'),
        ('g04_area00', 's04_area00'), ('g05_area02', 's05_area01_area02'),
        ('g06_area04', 's06_area04'), ('g07_area22_area06', 's07_area22_area06'), ('g08_area06', 's08_area06'),
        ('g09_storage_boss', 's09_storage_boss'), ('g10_area13', 's10_area13'),
        ('g11_area19', 's11_area19'), ('g12_area19_area15', 's12_area19_area15'),
        ('g13_area15', 's13_area15'),
        ('g14_area19_area03', 's14_area19_area03'),
        ('g15_area03', 's15_area03'), ('g16_area08', 's16_area08'),
        ('g17_area03_area04', 's17_area03_area04'), ('g18_area04', 's18_area04'),
        ('g19_area07', 's19_area07'), ('g20_area04_b1', 's20_area04_b1'), ('g21_area03', 's21_area03'),
        ('g22_area19_tower', 's21b_area19'), ('g23_area15', 's22_area15'),
        ('g24_area19_door25', 's23a_area19'), ('g25_area03_area04', 's23b_area03_area04'),
        ('g26_area13_hatch62', 's23c_area13'), ('g28_area19_battery24', 's23d2_area19'),
        ('g29_area19_area04', 's24a_area19_area13'), ('g30_area04_area01', 's24b_area04_area22'),
        ('g31_area01_area22', 's25a_area01_area22'), ('g32_area04_area00', 's25b_area04_area00'),
        ('g33_area00_boss', 's26a_area00_boss'), ('g34_area00_boss', 's26b_area00_boss'),
        ('g35_area00_item26', 's26c_area00_item26'), ('g36_area00_area14', 's26d_area00_area14'),
        ('g37_area14_spikes', 's27a_area14_spikes'), ('g38_area14_tag2', 's27b_area14_tag2'),
        ('g39_area14_face', 's27c_area14_face'), ('g40_area14_booster', 's28z_area14_booster'),
        ('g41_area14_area18', 's28a_area14_area18'), ('g42_area18_area14', 's28b_area18_area14'),
        ('g43_area14_area18', 's28c_area14_area18'), ('g44_area18_area14', 's28d_area18_area14'),
        ('g45_area14_area17', 's29b_area14_area17'), ('g46_area17_ramp', 's30a_area17_ramp'),
        ('g47_area17_roger', 's30b_area17_roger'), ('g48_area17_cable', 's30c_area17_cable'),
        ('g49_area11_area01', 's31a_area11_area01'), ('g50_area01_area02', 's31b_area01_area02'),
        ('g51_area02_area04', 's31c_area02_area04'), ('g52_area04_area03', 's31d_area04_area03'),
        ('g53_area03_tag7', 's32a_area03_tag7'), ('g54_area03_tag10', 's32b_area03_tag10'),
        ('g55_area03_area19', 's32c_area03_area19'), ('g56_area15_cindy', 's33a_area15_cindy'),
        ('g57_area19_area04', 's33b_area19_area04'), ('g58_area04_area01', 's33c_area04_area01'),
        ('g59_area01_area06', 's34a_area01_area06'), ('g60_area06_area16', 's34b_area06_area16'),
        ('g61_area16_water', 's35a_area16_water'), ('g62_area16_sub1', 's35b_area16_sub1'),
        ('g63_area16_recharge', 's35c_area16_recharge'),
        ('g64_area16_booth', 's35d_area16_booth'),
        ('g65_area16_vaccine', 's35e_area16_vaccine'),
        ('g66_area16_bed', 's35f_area16_bed'),
        ('g67_area16_out', 's35g_area16_out'),
        ('g68_area06_area01', 's36a_area06_area01'),
        ('g69_area01_area04', 's36b_area01_area04'),
        ('g70_area04_area19', 's37x_area04_area19'),        # GUIDED-61: the fork at g69 (FULL_RUN_PLAN 62)
        ('g71_area19_tag11_gl', 's37b2_area19_tag11_gl'),
        ('g72_area13_area04', 's37c_area13_area04'),
        ('g73_area04_area20', 's38a_area04_area20'),
        ('g74_area20_tag8', 's38b_area20_tag8'),
        ('g75_area20_area21', 's38c_area20_area21'),
        ('g76_area21_prep', 's39a_area21_prep'),
        ('g77_area21_phase1', 's39b_area21_phase1'),
        ('g78_area21_phase2', 's39c_area21_phase2'),
        ('g79_area21_phase3', 's39d_area21_phase3'),
        ('g80_area21_ending', 's40a_area21_ending')]
