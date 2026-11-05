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
    title_to_new_game(r, info)
    info['target'] = 'the New Game movie and the AREA11 opening (the movie plays inside one tick)'
    r.until(rc.cutscene, 4000)
    r.until(rc.in_control, 8000)
    info['target'] = 'first control'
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

def beats(*variants, lead_in=0):
    """route_capture beat functions by name, in order (closed loop). With several
    variants, try n plays variant min(n, last) (seg.varied records which).
    lead_in: neutral ticks first (after the opening the player cannot move until
    about 72 ticks past first control, measured: a walk started earlier reads as
    stuck)."""
    table = {n: fn for n, _src, fn in rc.BEATS + rc.BR_BEATS}

    def run(seg, r, info):
        names = variants[min(seg.attempt, len(variants) - 1)]
        seg.varied = f'variant {min(seg.attempt, len(variants) - 1)}: ' + ','.join(names)
        if lead_in:
            info['target'] = f'{lead_in} idle ticks'
            r.idle(lead_in)
        for n in names:
            info['target'] = n
            seg.at = n
            # as route_capture.run_beat: each beat starts with one fresh row (its
            # sampler switch re-reads rows[0]); main-line beats on the default sampler
            sampler = rc.Sampler(r.s)
            r.sampler, r.now = sampler, (lambda sm=sampler: rc.decode(sm.raw()))
            r.rows = [dict(r.now(), f=r.frame_index)]
            table[n](r)
    return run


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
               'br_12_tower_ammo', 'br_13_plateau_ladder_down', '11_crevice_prompt', '12_crevice_jump', '13_east_tower',
               '14_roger_encounter', '15_level_exit')


def s02_done(seg, r, s):
    row = r.rows[-1]
    ok = row['area'][:2] == '01' and rc.in_control(row)
    return ok, 'AREA01 arrival' if ok else f'not at the AREA01 arrival: {rc.summary(row)}'


SEGMENTS = {
    'probe': Segment('probe', 'probe', 'fork_states.title_inputs + a synthetic pad', probe_run, probe_done),
    's01_title_newgame': Segment('s01_title_newgame', 'S01 title, New Game, first control',
                                 'fork_states.title_inputs; route_capture dmg_beat_new_game flow', s01_run, s01_done),
    's02_area11': Segment('s02_area11', 'S02 AREA11, the rear entrance',
                          'route_capture BEATS 01..08, 10..15 (FIRST_LEVEL_ROUTE.md) + BR_BEATS pickups (CAPTURES_C10.md)',
                          beats(S02_PICKUPS, S02_MAIN, lead_in=60), s02_done,
                          floor=(80.0, 0.0)),
}

# The chain's order (take name, segment); `resume` plays the first not yet kept.
PLAN = [('g01_title_newgame', 's01_title_newgame'), ('g02_area11', 's02_area11')]
