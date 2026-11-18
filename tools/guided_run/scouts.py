"""scouts.py - hidden scouting scripts of the guided run (FULL_RUN_PLAN 9 step 3).

Run by `record_guided_run.py scout NAME --state S --script FN`: FN(r, res, args)
gets a threats.GuidedRoute on a hidden session started from one of our own
states, and fills `res` with what it found. Scratch only: the output folder is
deleted once its findings are written into FULL_RUN_PLAN.md. Sources: our route
beats (route_capture), our code reads, and what these scouts measure ("new").
"""
from __future__ import annotations

import json
import math

import route_capture as rc
from threats import POLICY


def actors(r) -> list:
    sn = r.monitor.read()
    return [dict(slot=s, what=POLICY[b][0], beh=hex(b), hp=h, pos=[round(v, 1) for v in p],
                 d=round(math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])), 1)) for s, b, h, p in sn.actors]


def where(r) -> dict:
    row = r.rows[-1]
    return dict(f=row['f'], pos=[round(v, 2) for v in row['pos']], m=row['m1F0'], hp=row.get('hp'),
                area=row.get('area4', row.get('area')))


def survey(r, res, args) -> None:
    """The actors and the player where the state stands, then N idle ticks (monitor on)."""
    rc.use_sixteenth_sampler(r)
    res['actors0'] = actors(r)
    res['at0'] = where(r)
    with r.guarded():
        r.idle(int(args.arg or 300))
    res['actors1'] = actors(r)
    res['at1'] = where(r)


def b1_console(r, res, args) -> None:
    """B1 (FULL_RUN_PLAN 2 S20, 10): from a04e_00's end (the hall, entry 8), with the
    monitor acting: heal, the south walk to the console [37], Use, wait for the lift [36]."""
    rc.use_sixteenth_sampler(r, owners=rc.A04E_HOIST)
    rc.a13_settle(r, 3)
    res['actors0'] = actors(r)
    res['at0'] = where(r)
    with r.guarded(heal_below=80):
        r.idle(int(args.arg or 60))
        res['after_heal'] = where(r)
        path = B1_PATHS[getattr(r, 'b1_path', 'north')]
        rc.sixteenth_run(r, path, tol=1.5, limit=400)
    res['at_console'] = where(r)
    with r.calm():
        rc.l18_use(r, 362.5, 151.8, math.pi / 2, lambda row: row['spad'][2:4] != '00')
    with r.guarded():
        r.idle(420)
    res['lift'] = r.rows[-1]['lift36']['pos']
    res['at_end'] = where(r)
    res['actors1'] = actors(r)


def try_climb(r, yaw: float, push: int = 40) -> dict:
    """Push along body yaw `yaw` for `push` ticks, face it, Cross (twice at most): a
    ledge grab (action 8 / 0x10) is followed to its end. Reports the height change."""
    y0 = r.rows[-1]['pos'][1]
    px, _py, pz = r.rows[-1]['pos']
    tx, tz = px + 60 * math.sin(yaw), pz + 60 * math.cos(yaw)
    for _ in range(push):
        r.stick_toward(tx, tz, 0.5)
        r.step(1)
    r.set_pad(0)
    r.step(4)
    grabbed = False
    for _ in range(2):
        r.press('CROSS', 2)
        for _ in range(30):
            r.step(1)
            if r.rows[-1]['m1F0'] in (8, 0x10, 0x11):
                grabbed = True
                break
        if grabbed:
            break
    if grabbed:
        for _ in range(300):
            if r.rows[-1]['m1F0'] == 0x10:      # hanging: the stick toward the wall pulls up
                r.stick_toward(tx, tz, 1.0)
            r.step(1)
            if r.rows[-1]['m1F0'] not in (8, 0x10, 0x11):
                break
        r.set_pad(0)
        r.idle(20)
    return dict(yaw=round(yaw, 2), grabbed=grabbed, y0=y0, at=where(r))


def b1_lift(r, res, args) -> None:
    """B1: the console [37], then at once onto the raised lift [36] from its west face,
    then a climb to each side from its top (calm: the monitor watches only)."""
    b1_console_only(r, res)
    with r.calm():
        rc.sixteenth_run(r, [(366, 167.7)], tol=1.0, limit=200, soft=True)
        res['lift_climb'] = try_climb(r, math.pi / 2)
        res['tries'] = []
        if res['lift_climb']['at']['pos'][1] > 20:
            for yaw in [float(a) for a in (args.arg or '0,1.5708,3.1416,-1.5708').split(',')]:
                t = try_climb(r, yaw)
                res['tries'].append(t)
                if t['at']['pos'][1] > 30:
                    break
    res['at_end'] = where(r)


B1_PATHS = {
    # GUIDED-1's south walk (passes 70 units from the leaper's rest at (495.7, 218.9))
    'south': [(436, 150), (430, 192), (400, 192), (375, 190), (360, 178), (357, 160)],
    # new (EMCL height map): east of block 2 (x 406..412), north of the pillar (z 186),
    # west along z 186 / 180 and south to the console, 100+ units from the leaper
    'north': [(409, 150), (409, 186), (386, 186), (366, 182), (361, 165), (360, 155)],
}


def b1_console_only(r, res) -> None:
    rc.use_sixteenth_sampler(r, owners=rc.A04E_HOIST)
    rc.a13_settle(r, 3)
    r.idle(4)
    if 'noheal' not in getattr(r, 'scout_arg', ''):
        r.monitor.heal(r, r.monitor.last)
    with r.calm():
        path = B1_PATHS[getattr(r, 'b1_path', 'north')]
        rc.sixteenth_run(r, path, tol=1.5, limit=400)
        rc.l18_use(r, 362.5, 151.8, math.pi / 2, lambda row: row['spad'][2:4] != '00')
        r.until(lambda row: row['lift36']['pos'][1] > 24.5 and rc.in_control(row), 900)
    res['console_done'] = where(r)


def b1_lift_north(r, res, args) -> None:
    """B1: the console [37], round to the lift [36]'s north side, climb it facing -z,
    then a climb to each side from its top."""
    b1_console_only(r, res)
    with r.calm():
        rc.sixteenth_run(r, [(357, 160), (360, 178), (375, 190), (376, 180)], tol=1.5, limit=300, soft=True)
        res['north_of_lift'] = where(r)
        res['lift_climb'] = try_climb(r, math.pi)
        res['tries'] = []
        if res['lift_climb']['at']['pos'][1] > 20:
            for yaw in [float(a) for a in (args.arg or '3.1416,1.5708,-1.5708,0').split(',')]:
                t = try_climb(r, yaw)
                res['tries'].append(t)
                if t['at']['pos'][1] > 30:
                    break
    res['at_end'] = where(r)


def b1_pillar(r, res, args) -> None:
    """B1: the console [37]; the lift [36]'s platform (y 26.4) from its north side; the
    pillar (x 391..403, z 172..182, top 54) from the platform's east edge facing +x;
    then onto the 56 / 55 surfaces (the north strip and balcony; EMCL height map)."""
    r.scout_arg = args.arg
    b1_console_only(r, res)
    with r.calm():
        rc.sixteenth_run(r, [(361, 165), (366, 182), (377.5, 188)], tol=1.0, limit=400)
        res['lift_climb'] = try_climb(r, math.pi)
        res['on_lift'] = where(r)
        rc.sixteenth_run(r, [(384, 177)], tol=0.8, limit=200, soft=True)
        res['pillar_climb'] = try_climb(r, math.pi / 2, push=15)
    res['after'] = where(r)
    if r.rows[-1]['pos'][1] > 50:
        with r.calm():
            rc.sixteenth_run(r, [(397, 176), (397, 160), (380, 155), (360, 155)], tol=1.5, limit=300, soft=True)
        res['on_top'] = where(r)


def peek(r, res, args) -> None:
    """Read words / floats at ADDR:LEN[,ADDR:LEN...] (overlay data: quads, tables) and
    list the actors; no input."""
    import struct
    rc.use_sixteenth_sampler(r)
    res['at0'] = where(r)
    res['flags'] = r.rows[-1]['fl']
    for spec in args.arg.split(','):
        a, n = (int(x, 16) for x in spec.split(':'))
        b = r.s.read(a, n)
        res[f'{a:#x}'] = dict(f=[round(v, 2) for v in struct.unpack(f'<{n // 4}f', b)], hex=b.hex())
    res['actors0'] = actors(r)


def b3_arena(r, res, args) -> None:
    """B3: AREA00 sub 2 from entry 0: k01_01's line down the east floor (AREA00_EAST) to z
    -1580, then west over the y -44 strip (x -48..-24) into [30]'s quad (x -60..-48, z -1622..
    -1581, data 0x82B740): does counter 0x2B (D_00810803) start, and is the west floor (the
    reader's, x -182..-130) reachable from there."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        rc.sixteenth_run(r, rc.AREA00_EAST[:10], tol=2.0, limit=300)
        res['east_floor'] = where(r)
        rc.sixteenth_run(r, [(-18, -1585)], tol=1.0, limit=300, soft=True)
        res['strip_east_face'] = where(r)
        res['strip_climb'] = try_climb(r, -math.pi / 2, push=20)
        rc.sixteenth_run(r, [(-44, -1600), (-54, -1600)], tol=1.5, limit=300, soft=True)
    res['in_quad'] = where(r)
    res['ct2B'] = [(row['f'], row['d2'][0x2B * 2:0x2B * 2 + 2]) for row in r.rows[-1:]]
    trace = []
    with r.calm():
        for _ in range(900):
            r.step(1)
            c = r.rows[-1]['d2'][0x2B * 2:0x2B * 2 + 2]
            if not trace or trace[-1][1] != c:
                trace.append((r.rows[-1]['f'], c, rc.in_control(r.rows[-1])))
            if c == '03' and rc.in_control(r.rows[-1]):
                break
    res['ct2B_trace'] = trace
    res['after_script'] = where(r)
    res['actors1'] = [a for a in actors(r) if a['d'] < 120]


def a02_tag5(r, res, args) -> None:
    """S05: dog tag 5 (AREA02 sub 0 g[17], (316, 15.9, 96.4), FULL_RUN_PLAN 4) from a02_03's
    end on the east platform (y 15): walk north toward it with the monitor acting, then
    calm: approach 3 units south of it, face +z, Use; report the page and C64 0x2D..0x3B."""
    rc.use_a02_sampler(r)
    res['at0'] = where(r)
    res['actors0'] = [a for a in actors(r) if a['d'] < 150]
    tags0 = r.s.read(0x810C90, 16)[1:].hex()
    pts = [tuple(float(v) for v in p.split(':')) for p in (args.arg or '316:60,316:90').split(',')]
    with r.guarded(allow={'rock', 'melee'}):
        rc.walk_path(r, pts, tol=1.2, limit=400)
    r.set_pad(0)
    res['walked'] = where(r)
    with r.calm():
        rc.approach(r, 316.0, 93.4)
        rc.face(r, 0.0)
        res['before_use'] = where(r)
        try:
            rc.use_press(r, lambda row: not rc.in_control(row))
            r.until(lambda row: row['ui'][2:4] == '03', 900)
            r.idle(90)
            r.press('TRIANGLE', 2)
            r.until(rc.in_control, 900)
        except Exception as exc:  # noqa: BLE001
            res['use_error'] = str(exc)[:300]
    res['tags'] = (tags0, r.s.read(0x810C90, 16)[1:].hex())
    res['at_end'] = where(r)


def a02_vaccine(r, res, args) -> None:
    """S05: the supply room's shelf pickups (AREA02 sub 1 group 0x825B50: the MTS vaccine at
    (88.4, 9.7, -269.9), FINDINGS "ITEM PICKUP" section 2) from the door [16] arrival: walk
    east of the shelf (EMCL: a block x 82..90, z -275..-255, top 17), face -x, Use."""
    rc.use_a02_sampler(r)
    res['at0'] = where(r)
    c84 = r.s.read(0x810C84, 4)[0]
    x, z = (float(v) for v in (args.arg or '93,-270').split(','))
    with r.calm():
        rc.walk_path(r, [(95, -240), (95, -262), (x, z)], tol=1.0, limit=400)
        rc.approach(r, x, z)
        rc.face(r, -math.pi / 2)
        res['before_use'] = where(r)
        try:
            rc.use_press(r, lambda row: not rc.in_control(row))
            r.until(lambda row: row['ui'][2:4] == '03', 900)
            r.idle(90)
            r.press('TRIANGLE', 2)
            r.until(rc.in_control, 900)
        except Exception as exc:  # noqa: BLE001
            res['use_error'] = str(exc)[:300]
    res['vaccine'] = (c84, r.s.read(0x810C84, 4)[0])
    res['at_end'] = where(r)


def take_item(r, x: float, z: float, yaw: float) -> dict:
    """Approach (x, z), face `yaw`, Use; when an item page opens, close it (Triangle).
    Reports the inventory bytes that changed (C64 offsets)."""
    inv0 = r.s.read(0x810C60, 0x60)
    out = dict(use=[x, z, round(yaw, 2)])
    try:
        rc.approach(r, x, z)
        rc.face(r, yaw)
        rc.use_press(r, lambda row: not rc.in_control(row))
        r.until(lambda row: row['ui'][2:4] == '03' or rc.in_control(row), 900)
        if not rc.in_control(r.rows[-1]):
            r.idle(90)
            r.press('TRIANGLE', 2)
            r.until(rc.in_control, 900)
        rc.settle(r, 10)
    except Exception as exc:  # noqa: BLE001
        out['error'] = str(exc)[:200]
    inv1 = r.s.read(0x810C60, 0x60)
    out['changed'] = {hex(i - 4): (a, b) for i, (a, b) in enumerate(zip(inv0, inv1)) if a != b}
    out['at'] = where(r)
    return out


def course(r, res, args) -> None:
    """A scripted course of walks and Uses (--arg): steps separated by '|', each
    'w x:z;x:z...' (a walk, monitor acting), 'i N' (idle, monitor acting), 'u x:z:yaw' (calm: take_item) or 't x:z:yaw' (segments.a13_take). The sampler
    is route_capture's area sampler named first ('a02', 'a04', 'a22', ... ; default sixteenth)."""
    steps = args.arg.split('|')
    smp = steps[0] if steps and not steps[0][:1] in 'wu' else 'sixteenth'
    if smp != 'sixteenth':
        steps = steps[1:]
    getattr(rc, f'use_{smp}_sampler')(r)
    res['at0'] = where(r)
    res['steps'] = []
    for st in steps:
        kind, _, rest = st.partition(' ')
        if kind == 'w':
            pts = [tuple(float(v) for v in p.split(':')) for p in rest.split(';')]
            with r.guarded(allow={'rock', 'melee'}):
                rc.walk_path(r, pts, tol=1.2, limit=400)
            r.set_pad(0)
            res['steps'].append(dict(walk=rest, at=where(r)))
        elif kind == 'i':                     # idle N ticks, the monitor acting
            with r.guarded(allow={'rock', 'melee'}):
                r.idle(int(rest))
            res['steps'].append(dict(idle=rest, at=where(r)))
        elif kind == 't':                     # an AREA13-style take (cold clips): segments.a13_take
            import segments
            x, z, yaw = (float(v) for v in rest.split(':'))
            inv0 = r.s.read(0x810C60, 0x60)
            out = dict(take=[x, z, yaw])
            try:
                segments.a13_take(r, x, z, yaw, 'scout', require=False)
            except Exception as exc:  # noqa: BLE001
                out['error'] = str(exc)[:200]
            inv1 = r.s.read(0x810C60, 0x60)
            out['changed'] = {hex(i - 4): (a, b) for i, (a, b) in enumerate(zip(inv0, inv1)) if a != b}
            out['at'] = where(r)
            res['steps'].append(out)
        elif kind == 'u':
            x, z, yaw = (float(v) for v in rest.split(':'))
            with r.calm():
                res['steps'].append(take_item(r, x, z, yaw))
    res['actors_end'] = [a for a in actors(r) if a['d'] < 80]


def nodes(r, res, args) -> None:
    """The live pool nodes of the behaviours in --arg ('0x1551B0,0x12A5D0'), with positions, the
    player and the actors; then optional segment beats after '|' ('...|_a08_booster')."""
    import segments
    rc.use_sixteenth_sampler(r)
    want, _, after = (args.arg or '').partition('|')
    res['at0'] = where(r)
    res['nodes'] = {b: [(hex(n), [round(v, 1) for v in p]) for n, p in segments.live_nodes(r, int(b, 16))]
                    for b in want.split(',') if b}
    res['actors0'] = actors(r)
    if after:
        class _Seg:
            attempt = 0
        segments.beats(tuple(after.split(',')), guard={'rock', 'melee', 'heal'})(_Seg, r, {'target': ''})
        res['at_end'] = where(r)
        res['hp_inf'] = (r.monitor.read().hp, r.monitor.read().inf)
        res['c64_heal'] = r.s.read(0x810C80, 8)[2:7].hex()


def beats(r, res, args) -> None:
    """Named beats of segments.beats' table (route beats and the segments' own '_' beats), in
    order, with the monitor as in a take (--arg 'name,name,...'); reports where each ended.
    'guard=rock+heal+shoot|name,...' sets the monitor's actions: a scout replays a segment's
    start exactly only with the segment's own guard."""
    import segments
    arg, guard = args.arg, {'rock', 'melee', 'heal'}
    if arg.startswith('guard='):                 # 'guard=rock+heal+shoot|a,b': the segment's own guard
        head, _, arg = arg.partition('|')
        guard = set(head[6:].split('+'))
    run = segments.beats(tuple(arg.split(',')), guard=guard)

    class _Seg:
        attempt = 0
    res['at0'] = where(r)
    info = {'target': ''}
    try:
        run(_Seg, r, info)
    finally:
        res['last_beat'] = getattr(_Seg, 'at', None)
        res['at_end'] = where(r)
        res['inf'] = r.monitor.last.inf if r.monitor.last else None
        sn = r.monitor.read()
        res['rounds'] = (sn.mag, sn.reserve)
        res['actors_end'] = [a for a in actors(r) if a['d'] < 60]


def jump_debug(r, res, args) -> None:
    """S08's running jump over the beam's quad (segments.a06b_jump) with the rows of the jump:
    position, action, D_00810768 (s768) and the beam's state."""
    import segments
    try:
        segments.a06b_jump(r)
    except Exception as exc:  # noqa: BLE001
        res['jump_error'] = str(exc)[:300]
    rows = [row for row in r.rows if row.get('m1F0') in (0x0B, 0x0C, 0x0F) or row['pos'][0] > -300]
    res['jump_rows'] = [dict(f=row['f'], pos=[round(v, 1) for v in row['pos']], m=row['m1F0'], s768=row.get('s768'),
                             beam=str(row.get('beam_r11', ''))[:80]) for row in rows[:80:2]]


def ui_watch(r, res, args) -> None:
    """Named segment beats (--arg 'a,b|c,d'): the first group runs, then 600 idle ticks with the
    status bytes (0x810130..37) and D_008106B0.. logged on change, then the second group."""
    import segments
    first, _, second = args.arg.partition('|')

    class _Seg:
        attempt = 0
    segments.beats(tuple(first.split(',')), guard={'rock', 'melee'})(_Seg, r, {'target': ''})
    log, last = [], None
    for _ in range(int(getattr(r, 'watch_ticks', 600))):
        r.step(1)
        cur = (r.rows[-1]['ui'], r.rows[-1]['req'][:8], rc.in_control(r.rows[-1]))
        if cur != last:
            log.append((r.rows[-1]['f'],) + cur)
            last = cur
    res['ui_log'] = log[:60]
    if second:
        try:
            segments.beats(tuple(second.split(',')), guard={'rock', 'melee'})(_Seg, r, {'target': ''})
            res['second'] = 'ok'
        except Exception as exc:  # noqa: BLE001
            res['second'] = str(exc)[:300]
    res['at_end'] = where(r)


def bed_try(r, res, args) -> None:
    """A bed's Use from each of --arg 'x:z:yaw;...' in turn (approach, face, Cross): the first that
    opens the use-item prompt gets Yes; reports which and the vitals after."""
    rc.use_sixteenth_sampler(r)
    res['tries'] = []
    for spot in args.arg.split(';'):
        x, z, yaw = (float(v) for v in spot.split(':'))
        with r.calm():
            rc.sixteenth_run(r, [(x, z)], tol=1.0, limit=200, soft=True)
            r.set_pad(0)
            rc.a13_settle(r, 3)
            rc.a13_face(r, yaw, tol=0.08)
            r.idle(3)
            r.press('CROSS', 2)
            ok = False
            for _ in range(150):
                r.step(1)
                row = r.rows[-1]
                if row['ui'][2:4] == '03' and row['ui'][10:12] == '04':
                    ok = True
                    break
        res['tries'].append(dict(spot=spot, at=where(r), prompt=ok))
        if ok:
            with r.calm():
                r.idle(30)
                r.press('LEFT', 2, after=20)
                r.press('CROSS', 2)
                for _ in range(1500):
                    r.step(1)
                    if r.rows[-1]['hp'] >= 99.9:
                        break
                r.until(rc.in_control, 1500)
            res['after'] = dict(hp=r.rows[-1]['hp'], inf=r.rows[-1]['inf'])
            break
        r.idle(30)


def track(r, res, key: str, beh=(0x147390, 0x13D2D0), every: int = 30):
    """Log the actors of `beh` (default: gunners, leapers) every `every` ticks into res[key]
    while the caller steps: returns a step hook to call once a tick."""
    log = res.setdefault(key, [])
    n = [0]

    def hook():
        n[0] += 1
        if n[0] % every == 0:
            sn = r.monitor.read()
            log.append(dict(f=r.rows[-1]['f'], me=[round(v, 1) for v in sn.pos], hp=sn.hp,
                            a=[(s_, hex(b)[2:5], h, [round(p[0]), round(p[1]), round(p[2])])
                               for s_, b, h, p in sn.actors if b in beh]))
    return hook


def b1_up(r, res, args) -> None:
    """B1 (GUIDED-7): the console [37] by the north walk, round to the lift [36]'s north side
    (377.5, 189), climb it facing -z, then from its east edge (384, 177) the pillar facing +x
    (stick held on the hang), then the strip / balcony; gunners and leapers tracked."""
    r.scout_arg = 'noheal'
    hook = track(r, res, 'tracks')
    orig = r.step

    def step(n=1):
        out = None
        for _ in range(n):
            out = orig(1)
            hook()
        return out
    r.step = step
    try:
        b1_console_only(r, res)
        with r.calm():
            rc.sixteenth_run(r, [(358, 165), (358, 180), (366, 191), (377.5, 190)], tol=1.2, limit=400, soft=True)
            res['north_of_lift'] = where(r)
            res['lift_climb'] = try_climb(r, math.pi, push=20)
            res['on_lift'] = where(r)
            rc.sixteenth_run(r, [(383.5, 177)], tol=0.8, limit=200, soft=True)
            res['pillar_climb'] = try_climb(r, math.pi / 2, push=15)
        res['after'] = where(r)
        if r.rows[-1]['pos'][1] > 50:
            with r.calm():
                rc.sixteenth_run(r, [(397, 176), (397, 160), (380, 155), (360, 155)], tol=1.5, limit=300, soft=True)
            res['on_top'] = where(r)
    finally:
        r.step = orig


def walk_report(r, res, key, pts, tol=1.2, limit=300):
    """Full-stick walk (calm) through `pts` with a tick budget of `limit` per point (a grab is
    rocked, counted in the budget), one report per point: where the walk stood."""
    out = res.setdefault(key, [])
    for x, z in pts:
        n = 0                       # ticks counted here (a take's beat starts its rows at f 0)
        with r.calm():
            while n < limit:
                row = r.rows[-1]
                if row['m1F0'] in rc.A19D_GRABS:
                    rc.a19d_rock(r, 60)
                    n += 30
                    continue
                if row['hp'] <= 0:
                    break
                if math.hypot(row['pos'][0] - x, row['pos'][2] - z) <= tol:
                    break
                r.stick_toward(x, z, 1.0)
                r.step(1)
                n += 1
            r.set_pad(0)
        out.append(dict(to=[x, z], at=where(r)))
        if r.rows[-1]['hp'] <= 0:
            raise RuntimeError('dead')

def stepping(r, res, key='tracks'):
    """Wrap r.step with track(): returns the original step (restore it after)."""
    hook = track(r, res, key)
    orig = r.step

    def step(n=1):
        out = None
        for _ in range(n):
            out = orig(1)
            hook()
        return out
    r.step = step
    return orig


B1_WEST = [(438, 140), (420, 145), (414, 168), (409.5, 183), (400, 187), (382, 190), (365, 205), (345, 215),
           (340, 240), (345, 270), (350, 300), (364, 330), (365, 338)]


def leaper_wait(r, res, limit: int = 900, radius: float = 18.0) -> int:
    """Stand and shoot the hall's leaper (0013D2D0) with the shotgun when it comes within
    `radius` on the same level (segments.shotgun_near, 3 shells for it); returns its hp."""
    import segments
    leapers = {0x13D2D0}
    for _ in range(limit):
        sn = r.monitor.read()
        live = [(s_, h, p) for s_, b, h, p in sn.actors if b in leapers and h > 0]
        if not live:
            return 0
        if segments.shotgun_near(r, leapers, radius, keep=0, per=3):
            res.setdefault('shots', []).append(dict(f=r.rows[-1]['f'], hp=[h for _s, h, _p in
                                                    [(s_, h, p) for s_, b, h, p in r.monitor.read().actors
                                                     if b in leapers]], me=where(r)))
            continue
        with r.calm():
            if r.rows[-1]['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 100)
            r.step(1)
    sn = r.monitor.read()
    return max([h for s_, b, h, p in sn.actors if b in leapers] or [0])


def b1_leaper(r, res, args) -> None:
    """B1 (GUIDED-7): from the hall's entry 8, a few steps in, then wait for the leaper and shoot
    it; then the west line to the box stack's north face (356, 328)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        stand = [float(v) for v in (args.arg or '420,150').split(',')]
        walk_report(r, res, 'walk0', [(438, 140), tuple(stand)])
        with r.calm():
            rc.a13_face(r, math.atan2(495.7 - stand[0], 218.9 - stand[1]), tol=0.2)
        res['leaper_hp'] = leaper_wait(r, res)
        res['after_leaper'] = where(r)
        walk_report(r, res, 'walk', [(414, 168), (409.5, 183), (400, 187), (382, 190), (365, 205), (345, 215),
                                     (340, 240), (345, 270), (350, 300), (356, 328)], tol=1.5)
    finally:
        r.step = orig


def climb_at(r, x: float, z: float, yaw: float, push: int = 40, presses: int = 3) -> dict:
    """Push toward (x, z) for `push` ticks (walks until blocked), face `yaw`, Cross until a
    ledge grab (8 / 0x10 / 0x11), the stick toward the face on a hang; reports the rise."""
    y0 = r.rows[-1]['pos'][1]
    if push:
        rc.a00_push(r, x, z, push, 0.5)
    else:                                   # no push: stand where the run ended
        r.set_pad(0)
        rc.a13_settle(r, 3)
    rc.a13_face(r, yaw, tol=0.08)
    at_face = where(r)
    tx, tz = at_face['pos'][0] + 60 * math.sin(yaw), at_face['pos'][2] + 60 * math.cos(yaw)
    grabbed = False
    for _ in range(presses):
        r.idle(3)
        r.press('CROSS', 2)
        for _ in range(40):
            r.step(1)
            if r.rows[-1]['m1F0'] in (8, 0x10, 0x11):
                grabbed = True
                break
        if grabbed:
            break
    if grabbed:
        for _ in range(300):
            if r.rows[-1]['m1F0'] == 0x10:
                r.stick_toward(tx, tz, 1.0)
            r.step(1)
            if r.rows[-1]['m1F0'] not in (8, 0x10, 0x11):
                break
        r.set_pad(0)
        r.idle(15)
    return dict(to=[x, z, round(yaw, 2)], face=at_face['pos'], grabbed=grabbed, y0=round(y0, 1), at=where(r))


def climb_until(r, res, key, specs, ymin: float, rounds: int = 3, push: int = 40) -> bool:
    """climb_at over `specs` [(run_to, (x, z, yaw)), ...] (run_to: a point to walk to first, or
    None) until the player stands above `ymin`; `rounds` passes over the list."""
    out = res.setdefault(key, [])
    for _ in range(rounds):
        for run_to, (x, z, yaw) in specs:
            with r.calm():
                if run_to:
                    rc.sixteenth_run(r, [run_to], tol=0.5 if not push else 0.8, limit=150, soft=True)
                c = climb_at(r, x, z, yaw, push=push)
            out.append(c)
            if r.rows[-1]['pos'][1] > ymin and r.rows[-1]['m1F0'] not in (8, 9, 0x10, 0x11):
                return True        # (the pillar's pull-up ends in action 5, not 0)
    return False


def b1_fascia(r, res, args) -> None:
    """B1 (GUIDED-7): onto the 29 box by the corner climb, then without a push (the box's west
    part runs under the ledge: a push walks off it) from standing points on the 29 top facing -x
    at the ledge's fascia (x 351, y 44..55; top 56: dy 27, a hang; 0015DF10: attribute 0x46,
    the 43 box's top, is never a ledge)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        walk_report(r, res, 'walk', B1_WEST[:-2] + [(366, 334)], tol=1.5)
        ok = climb_until(r, res, 'c29', [((365, 335.5), (362, 335.5, -math.pi / 2))], 27)
        res['on29'] = ok
        if ok:
            pts = [tuple(float(v) for v in p.split(':')) for p in (args.arg or '355:338;354:336.5;356:339.5').split(';')]
            ok = climb_until(r, res, 'c56', [((x, z), (x - 6, z, -math.pi / 2)) for x, z in pts], 50,
                             rounds=2, push=0)
            res['on56'] = ok
        if ok:
            walk_report(r, res, 'top', [(349, 350), (349, 372)], tol=0.8)
    finally:
        r.step = orig
    res['end'] = where(r)


def run_climb(r, start, target, press_at: float, axis: int = 0, sign: float = -1.0) -> dict:
    """A running Use at a ledge (0015DF10 mode 0 probes 6 x 0.75 x tier ahead: a far face at a
    run gives the running vault): run from `start` toward `target` at full stick, Cross once the
    position's `axis` (0 x, 2 z) passes `press_at` in direction `sign`; follow a grab, a hang or
    a vault (8, 9, 0x10, 0x11) with the stick on."""
    with r.calm():
        rc.sixteenth_run(r, [start], tol=0.6, limit=150, soft=True)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        y0 = r.rows[-1]['pos'][1]
        pressed, acts = None, []
        for _ in range(80):
            p = r.rows[-1]['pos'][axis]
            r.stick_toward(target[0], target[1], 1.0)
            if pressed is None and (p - press_at) * sign >= 0:
                pressed = where(r)              # Cross with the stick held (dmg_running_jump)
                r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
                r.step(2)
                r.set_pad(0, r.pad_state[1], r.pad_state[2])
            r.step(1)
            m = r.rows[-1]['m1F0']
            if not acts or acts[-1] != m:
                acts.append(m)
            if m in (8, 9, 0x10, 0x11):
                break
        for _ in range(300):
            m = r.rows[-1]['m1F0']
            if m not in (8, 9, 0x10, 0x11):
                break
            r.stick_toward(target[0], target[1], 1.0)
            r.step(1)
            if not acts or acts[-1] != r.rows[-1]['m1F0']:
                acts.append(r.rows[-1]['m1F0'])
        r.set_pad(0)
        r.idle(15)
    return dict(start=list(start), pressed=pressed, acts=[hex(a) for a in acts], y0=round(y0, 1), at=where(r))


def b1_runclimb(r, res, args) -> None:
    """B1 (GUIDED-7): onto the 29 box by the corner climb, then running Uses west at the ledge's
    fascia (x 351, top 56): --arg 'start_x:start_z:press_x;...'."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        walk_report(r, res, 'walk', B1_WEST[:-2] + [(366, 334)], tol=1.5)
        ok = climb_until(r, res, 'c29', [((365, 335.5), (362, 335.5, -math.pi / 2))], 27)
        res['on29'] = ok
        res['runs'] = []
        if ok:
            for spec in (args.arg or '359:338:356;359:337:354.5').split(';'):
                sx, sz, px = (float(v) for v in spec.split(':'))
                t = run_climb(r, (sx, sz), (330.0, sz), px)
                res['runs'].append(t)
                y = r.rows[-1]['pos'][1]
                if y > 50 or y < 20:
                    break
        if r.rows[-1]['pos'][1] > 50:
            walk_report(r, res, 'top', [(349, 350), (349, 372)], tol=0.8)
    finally:
        r.step = orig
    res['end'] = where(r)


def pistol_at(r, res, key, beh: int, rounds: int = 40, every: int = 14) -> None:
    """From where the player stands: face the nearest live `beh`, R1 held (the lock), Circle
    every `every` ticks; logs (round, target hp, magazine) until it dies or `rounds` are fired."""
    out = res.setdefault(key, [])
    with r.calm():
        for i in range(rounds):
            sn = r.monitor.read()
            tg = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, h, p) for s_, b, h, p in sn.actors
                        if b == beh and h > 0)
            if not tg:
                break
            d, slot, hp, p = tg[0]
            if i == 0:
                rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.2, limit=30)
                r.set_pad(rc.PAD['R1'])
                r.step(30)
            r.set_pad(rc.PAD['R1'] | rc.PAD['CIRCLE'])
            r.step(2)
            r.set_pad(rc.PAD['R1'])
            r.step(every)
            sn = r.monitor.read()
            out.append((i, slot, round(d, 1), hp, next((h for s_, b, h, q in sn.actors if s_ == slot), None),
                        sn.mag, sn.reserve, sn.hp))
        r.set_pad(0)
        r.step(4)


def b1_snipe(r, res, args) -> None:
    """B1 (GUIDED-7) from the pillar top (g7_up's end): the pistol (R1 lock, Circle) at the
    leaper, then at the gunners, from above (no hits were taken up there in b1_up)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['at0'] = where(r)
    res['actors0'] = [a for a in actors(r) if a['what'] in ('leaper', 'gunner')]
    pistol_at(r, res, 'leaper', 0x13D2D0, rounds=int(args.arg or 30))
    pistol_at(r, res, 'gunner', 0x147390, rounds=int(args.arg or 30))
    res['end'] = where(r)
    res['actors1'] = [a for a in actors(r) if a['what'] in ('leaper', 'gunner')]


def b1_platform(r, res, args) -> None:
    """B1 (GUIDED-7): the console [69] (0x825510 cls 0x88 at (320, 29.9, 342.5); Use from (326.5,
    342.5) facing -x, a04e_s0) raises the platform [68] (0x825510 subtype 0x11, (317, 14.9 ->
    55, 260)); report the platform node, flag 0x65 (D_008107BD), then the lift / pillar route up
    (console [37], lift [36], pillar) and a walk south along the west balcony (x 335)."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        nodes = segments.live_nodes(r, 0x825510)
        res['nodes0'] = [(hex(n), [round(v, 1) for v in p], r.s.read(n, 4)[3:4].hex()) for n, p in nodes]
        walk_report(r, res, 'walk', B1_WEST[:-3] + [(338, 300), (330, 330)], tol=1.5)
        with r.calm():
            rc.l18_use(r, 326.5, 342.5, -math.pi / 2, lambda row: row['spad'][2:4] != '00')
            res['used'] = where(r)
            for _ in range(900):
                r.step(1)
                if r.s.read(0x8107BC, 4)[1] == 1 and rc.in_control(r.rows[-1]):
                    break
        res['flag65'] = r.s.read(0x8107BC, 4)[1:2].hex()
        res['ct65'] = r.s.read(0x81083C, 4)[1:2].hex()
        res['nodes1'] = [(hex(n), [round(v, 1) for v in p], r.s.read(n, 4)[3:4].hex())
                         for n, p in segments.live_nodes(r, 0x825510)]
        res['after_use'] = where(r)
        walk_report(r, res, 'probe', [(335, 300), (335, 285), (335, 270), (325, 270), (325, 300)], tol=1.5,
                    limit=150)
    finally:
        r.step = orig
    res['end'] = where(r)


def b1_balcony(r, res, args) -> None:
    """B1 (GUIDED-7) from the pillar top (g7_up's end): round the forklift crate [39] (0x825D60 at
    (397.2, 24.4, 167.7): the walk north at x 397 stopped at z 169) by its east side onto the
    strip, west along the north balcony, south along the west balcony (--arg: the points)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['at0'] = where(r)
    pts = [tuple(float(v) for v in p.split(':')) for p in (args.arg or
           '403:171;404:160;392:155;370:155;342:155;342:200;338:240;335:270;335:290').split(';')]
    orig = stepping(r, res)
    try:
        walk_report(r, res, 'walk', pts, tol=1.2, limit=250)
    finally:
        r.step = orig
    res['end'] = where(r)


def b1_block69(r, res, args) -> None:
    """B1 (GUIDED-7) on the west balcony (g7_balcony3's end, (342, 190)): the passage between the
    69 block (x 321..336, z 180..193, top 68.9, attribute 3) and the railing (x 346.5) stopped the
    walk at x 342; climb the block from (330, 176) facing +z, cross it, drop south, walk on south."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['at0'] = where(r)
    orig = stepping(r, res)
    try:
        walk_report(r, res, 'walk0', [(338, 176), (330, 175)], tol=1.0)
        climb_until(r, res, 'c69', [((330, 175), (330, 182, 0.0)), ((327, 175), (327, 182, 0.0))], 65)
        walk_report(r, res, 'walk', [(330, 189), (330, 200), (335, 230), (335, 260), (335, 272), (335, 285)],
                    tol=1.2, limit=250)
    finally:
        r.step = orig
    res['end'] = where(r)


def heal_if(r, res, below: float = 60.0) -> None:
    """segments.use_healing with recovery B (else A) when health is under `below`."""
    import segments
    hp = r.rows[-1]['hp']
    if hp >= below:
        return
    counts = r.s.read(0x810C80, 8)[2:7]
    item = 0x1F if counts[1] else (0x1E if counts[0] else None)
    if item is None:
        return
    try:
        res.setdefault('heals', []).append(segments.use_healing(r, item))
    except Exception as exc:  # noqa: BLE001
        res.setdefault('heals', []).append(str(exc)[:200])


def b1_full(r, res, args) -> None:
    """B1 (GUIDED-7) end to end from the hall's entry 8: the console [69] (the platform [68] up),
    the console [37] (the lift [36] up), the lift, the pillar, the north balcony west, the 69 block,
    the west balcony south over the raised platform to its south edge (z 276), then a running
    Use south toward the south ledge (z 334, door [44])."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        walk_report(r, res, 'w1', B1_WEST[:-3] + [(338, 300), (330, 330)], tol=1.5)
        with r.calm():
            rc.l18_use(r, 326.5, 342.5, -math.pi / 2, lambda row: row['spad'][2:4] != '00')
            for _ in range(900):
                r.step(1)
                if r.s.read(0x8107BC, 4)[1] == 1 and rc.in_control(r.rows[-1]):
                    break
        res['platform'] = (r.s.read(0x8107BC, 4)[1], where(r))
        heal_if(r, res)
        # the raised platform leaves its pit (x 316..351, z 245..275, floor 9.9) open: a fall in is a
        # trap (g7_full try 1 died there); the way north passes east of it
        walk_report(r, res, 'w2', [(345, 330), (362, 300), (362, 240), (365, 205), (360, 178),
                                   (357, 160)], tol=1.5)
        with r.calm():
            rc.l18_use(r, 362.5, 151.8, math.pi / 2, lambda row: row['spad'][2:4] != '00')
            r.until(lambda row: rc.in_control(row), 900)
            r.idle(150)
        heal_if(r, res)
        walk_report(r, res, 'w3', [(358, 165), (358, 180), (366, 191), (377.5, 190)], tol=1.2)
        climb_until(r, res, 'clift', [((377.5, 190), (377.5, 182, math.pi))], 24)
        climb_until(r, res, 'cpillar', [((383.5, 177), (390, 177, math.pi / 2))], 50, push=15)
        walk_report(r, res, 'w4', [(392, 169), (380, 157), (345, 144), (330, 146), (330, 175)], tol=1.2)
        climb_until(r, res, 'c69', [((330, 175), (330, 182, 0.0))], 65)
        walk_report(r, res, 'w5', [(330, 199), (332, 222), (335, 245), (335, 265), (335, 273)], tol=1.2)
        res['jump'] = run_climb(r, (335, 262), (335, 340), 273.0, axis=2, sign=1.0)
        res['after_jump'] = where(r)
    finally:
        r.step = orig
    res['end'] = where(r)


# GUIDED-8 (2026-11-16). 0015EC50's 4.01 test reads the floor column 4.5 past the edge face
# (the gap's floor), not the landing: a same-level running jump over a lower gap enters (AREA13's
# a13d jump 280 -> 280 over 40). Tier 3 launches with a 6.3 lunge, then 1.8 at 38 degrees, 38
# frames back to the take-off height (port PLAYER_RUNNING_JUMP.md); AREA11's tower jump covered
# 61.8 from the Cross (x 411.5) to the landing (x 349.7). The raised platform [68]'s south edge
# (z 275) to door [44]'s deck (fascia z 335, y 49.9..54.9, no railing on the north side) is 60.
def jump_south(r, res, key: str, sx: float, sz: float, press_z: float, run_z: float = 225.0,
               tz: float = 400.0) -> dict:
    """From (sx, run_z) on the west balcony run south (+z) and press Cross once z >= press_z;
    hold the stick through the jump (0x0C), pull up on a hang (0x10), release at the landing
    (0x0F). Logs every tick from the press: f, pos, m1F0."""
    log = []
    with r.calm():
        rc.sixteenth_run(r, [(sx, run_z)], tol=0.6, limit=200, soft=True)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 0.0, tol=0.05)
        start = where(r)
        pressed = None
        for _ in range(200):
            row = r.rows[-1]
            if row['pos'][2] >= press_z:
                break
            r.stick_toward(sx, tz, 1.0)
            r.step(1)
        pressed = where(r)
        r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
        r.step(2)
        r.set_pad(0, r.pad_state[1], r.pad_state[2])
        for _ in range(400):
            row = r.rows[-1]
            m = row['m1F0']
            log.append((row['f'], [round(v, 2) for v in row['pos']], hex(m)))
            if m == 0x0F or (len(log) > 20 and rc.in_control(row) and m not in (0x0C, 8, 0x10, 0x11)):
                r.set_pad(0)
            else:
                r.stick_toward(sx, tz, 1.0)
            if len(log) > 30 and rc.in_control(row) and m == 0 and row['clip'] == 0:
                break
            r.step(1)
        r.set_pad(0)
        r.idle(10)
    out = dict(start=start, pressed=pressed, log=log[::3] + [log[-1]] if log else [], at=where(r))
    res[key] = out
    return out


def b1_upper(r, res, args) -> None:
    """b1_full's line (GUIDED-7) up to the raised platform: the console [69], east of the pit, the
    console [37], the lift [36], the pillar, the north balcony, the 69 block, south to (335, 230);
    heal; then (unless --arg 'stop') jump_south with --arg 'press_z' (default 274); --arg 'pillar'
    stops on the pillar top after healing to 85."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        walk_report(r, res, 'w1', B1_WEST[:-3] + [(338, 300), (330, 330)], tol=1.5)
        with r.calm():
            rc.l18_use(r, 326.5, 342.5, -math.pi / 2, lambda row: row['spad'][2:4] != '00')
            for _ in range(900):
                r.step(1)
                if r.s.read(0x8107BC, 4)[1] == 1 and rc.in_control(r.rows[-1]):
                    break
        res['platform'] = (r.s.read(0x8107BC, 4)[1], where(r))
        heal_if(r, res)
        walk_report(r, res, 'w2', [(345, 330), (362, 300), (362, 240), (365, 205), (360, 178),
                                   (357, 160)], tol=1.5)
        with r.calm():
            rc.l18_use(r, 362.5, 151.8, math.pi / 2, lambda row: row['spad'][2:4] != '00')
            r.until(lambda row: rc.in_control(row), 900)
            r.idle(150)
        heal_if(r, res)
        walk_report(r, res, 'w3', [(358, 165), (358, 180), (366, 191), (377.5, 190)], tol=1.2)
        res['lift'] = climb_until(r, res, 'clift', [((377.5, 190), (377.5, 182, math.pi))], 24)
        res['pillar'] = climb_until(r, res, 'cpillar', [((383.5, 177), (390, 177, math.pi / 2))], 50, push=15)
        heal_if(r, res, 85.0)
        heal_if(r, res, 85.0)
        if (args.arg or '') == 'pillar':
            return
        walk_report(r, res, 'w4', [(392, 169), (380, 157), (345, 144), (330, 146), (330, 175)], tol=1.2)
        res['b69'] = climb_until(r, res, 'c69', [((330, 175), (330, 182, 0.0))], 65)
        walk_report(r, res, 'w5', [(330, 199), (332, 215), (335, 228)], tol=1.2)
        heal_if(r, res, 80.0)
        res['plat_nodes'] = [(hex(n), [round(v, 1) for v in p]) for n, p in segments.live_nodes(r, 0x825510)]
        res['upper'] = where(r)
        if (args.arg or '') not in ('stop', 'pillar') and r.rows[-1]['pos'][1] > 50:
            jump_south(r, res, 'jump', 335.0, 228.0, float(args.arg or 274.0))
    finally:
        r.step = orig
    res['end'] = where(r)


def b1_jump(r, res, args) -> None:
    """From a state on the west balcony above z 220 (b1_upper 'stop'): jump_south;
    --arg 'x:press_z' (default 335:274)."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    x, pz = (float(v) for v in (args.arg or '335:274').split(':'))
    orig = stepping(r, res)
    try:
        res['at0'] = where(r)
        jump_south(r, res, 'jump', x, r.rows[-1]['pos'][2], pz)
    finally:
        r.step = orig
    res['end'] = where(r)


def b1_paths(r, res, args) -> None:
    """From the pillar top (b1_upper 'pillar'): walk --arg 'x:z;x:z;...' (calm, reported per
    point; stops at the first point not reached), then the actors near."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['at0'] = where(r)
    pts = [tuple(float(v) for v in p.split(':')) for p in args.arg.split(';')]
    orig = stepping(r, res)
    try:
        for x, z in pts:
            walk_report(r, res, 'walk', [(x, z)], tol=1.0, limit=200)
            row = r.rows[-1]
            if math.hypot(row['pos'][0] - x, row['pos'][2] - z) > 1.0 or row['pos'][1] < 50:
                break
    finally:
        r.step = orig
    res['end'] = where(r)


def b1_crate(r, res, args) -> None:
    """From the pillar top: the forklift crate [39] (0x825D60 at (397.2, 24.4, 167.7)) stops every
    walk north at z 168..169 (x 391..402; the 0x78 floors are no collision: kind >= 0x5A); its
    nodes, then a climb facing -z from --arg 'x:z' (default 396:170), then walk on north/west."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['crate'] = [(hex(n), [round(v, 1) for v in p], r.s.read(n, 8).hex()) for n, p in segments.live_nodes(r, 0x825D60)]
    head, _, tail = (args.arg or '396:170').partition('|')
    x, z = (float(v) for v in head.split(':'))
    pts = [tuple(float(v) for v in p.split(':')) for p in tail.split(';')] if tail else \
        [(x, 160), (385, 155), (370, 154)]
    orig = stepping(r, res)
    try:
        res['up'] = climb_until(r, res, 'c39', [((x, z + 1.5), (x, z - 4, math.pi))], 56, rounds=2, push=10)
        res['on'] = where(r)
        if r.rows[-1]['pos'][1] > 50:
            walk_report(r, res, 'walk', pts, tol=1.0, limit=200)
        if tail and r.rows[-1]['pos'][1] > 50:
            res['b69'] = climb_until(r, res, 'c69', [((330, 175), (330, 182, 0.0))], 65)
            if r.rows[-1]['pos'][1] > 50:
                walk_report(r, res, 'w5', [(330, 199), (332, 215), (335, 228)], tol=1.2)
    finally:
        r.step = orig
    res['end'] = where(r)


def pool_box(r, res, args) -> None:
    """Every live pool node (+0 != 0) whose position lies in --arg 'x0,z0,x1,z1': node,
    behaviour, the bytes +0..+7 and the position (a lead for what stops a walk)."""
    import struct
    from threats import POOL, STRIDE
    x0, z0, x1, z1 = (float(v) for v in args.arg.split(','))
    out = []
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        head = r.s.read(node, 8)
        if head[0] == 0:
            continue
        p = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        if x0 <= p[0] <= x1 and z0 <= p[2] <= z1:
            out.append((hex(node), hex(r.s.u32(node + 0x10)), head.hex(), [round(v, 1) for v in p]))
    res['pool'] = out
    res['at'] = where(r)


# The west balcony's boxes (001551B0, about 14 wide, tops 68.9; pool_box from g8_crate2's end):
# (337.6, 201.6) closes the passage between the static 69 crates (x 321..336, z 180..193) and the
# railing (x 346.5); (334.0, 232.4) stood where GUIDED-7's walk south stopped (z 219.6).
B1_BOXES = ((337.6, 201.6, 339.0, 191.0), (334.0, 232.4, 334.0, 222.5))


def break_box(r, res, key, bx, bz, sx, sz) -> None:
    """Walk to (sx, sz), face the box at (bx, bz), light melee until it breaks (calm)."""
    import segments
    try:
        node = segments.find_node(r, 0x1551B0, bx, bz, radius=4.0)
    except Exception:  # noqa: BLE001  (already broken)
        res.setdefault(key, []).append(('gone', bx, bz))
        return
    with r.calm():
        rc.sixteenth_run(r, [(sx, sz)], tol=0.8, limit=200, soft=True)
        r.set_pad(0)
        r.step(4)
        rc.a13_face(r, math.atan2(bx - r.rows[-1]['pos'][0], bz - r.rows[-1]['pos'][2]), tol=0.12)
        try:
            rc.sixteenth_melee_until(r, node, tries=8)
            ok = True
        except TimeoutError:
            ok = False
        r.step(20)
    res.setdefault(key, []).append((bx, bz, ok, where(r)))


def b1_west(r, res, args) -> None:
    """From the west balcony north of the boxes (g8_crate2's end, (339.4, 54.9, 190.1)): heal, break
    the two boxes, walk south onto the raised platform (335, 240); --arg 'jump:press_z' also jumps."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        res['at0'] = where(r)
        heal_if(r, res, 80.0)
        for bx, bz, sx, sz in B1_BOXES:
            break_box(r, res, 'boxes', bx, bz, sx, sz)
        walk_report(r, res, 'w', [(340, 212), (336, 228), (335, 240)], tol=1.2, limit=250)
        heal_if(r, res, 80.0)
        res['on_platform'] = where(r)
        if (args.arg or '').startswith('jump'):
            jump_south(r, res, 'jump', 335.0, 240.0, float(args.arg.split(':')[1]))
    finally:
        r.step = orig
    res['end'] = where(r)


def dbg_beats(r, res, args) -> None:
    """beats with a trace of every 20th step (pos, m1F0, pad) into res['trace2'] (debugging)."""
    log = res.setdefault('trace2', [])
    orig = r.step
    n = [0]

    def step(k=1):
        out = orig(k)
        n[0] += 1
        if n[0] % 20 == 0:
            row = r.rows[-1]
            log.append((row['f'], [round(v, 1) for v in row['pos']], row['m1F0'], row['m1F1'], list(r.pad_state),
                        row['spad'], row['ui']))
        return out
    r.step = step
    try:
        beats(r, res, args)
    finally:
        r.step = orig


def b1_fight(r, res, args) -> None:
    """From the hall's entry 8: stand at --arg 'x,z,limit' (default 438,140,900) under the monitor
    (rock, melee, heal: the bugs by the entry), the leaper answered by segments.b1_answer (the
    shotgun when it is the nearest creature inside 15); leaper and player tracked."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    x, z, limit = (float(v) for v in (args.arg or '438,140,900').split(','))
    orig = stepping(r, res, key='tracks')
    try:
        walk_report(r, res, 'walk', [(x, z)], tol=1.0)
        with r.guarded(allow={'rock', 'melee', 'heal'}):
            n = 0
            while n < limit:
                sn = r.monitor.read()
                if not [1 for _s, b, h, _p in sn.actors if b == 0x13D2D0 and h > 0]:
                    res['leaper_dead'] = where(r)
                    break
                if segments.b1_answer(r):
                    res.setdefault('shots', []).append((where(r), [h for _s, b, h, _p in r.monitor.read().actors
                                                                    if b == 0x13D2D0]))
                    n += 60
                    continue
                r.set_pad(0)
                r.step(1)
                n += 1
    finally:
        r.step = orig
    res['end'] = where(r)
    res['shells'] = segments.shells(r)


def b1_diamond(r, res, args) -> None:
    """B1 short way up (GUIDED-8): after the console [69] (segments.b1_console69), the diamond crate
    (attribute 3, top 28.9, x 345..364.8, z 186.8..206.6, west corner under the west balcony's
    fascia x 350, y 49.9..54.9; the railing above is attribute 0x50, which never collides) from
    its south-east face, then from its top facing -x the balcony (dy 26, as the pillar's 27.5)."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    orig = stepping(r, res)
    try:
        with r.guarded(allow={'rock', 'heal'}):
            if '69' in (args.arg or '69'):
                segments.b1_console69(r)
                res['console'] = where(r)
            segments.b1_walk(r, [(345, 330), (362, 300), (366, 240), (368, 212)])
        res['at_crate'] = where(r)
        res['crate'] = climb_until(r, res, 'c29', [((367, 209), (360, 202, -2.36)), ((367, 186), (360, 191, -0.79))], 27)
        res['on_crate'] = where(r)
        if r.rows[-1]['pos'][1] > 27:
            res['balcony'] = climb_until(r, res, 'c55', [((352.5, 196.8), (348, 196.8, -math.pi / 2)),
                                                          ((353, 200), (348, 200, -math.pi / 2))], 50, push=8)
        res['up'] = where(r)
    finally:
        r.step = orig
    res['end'] = where(r)


def g9_duct_probe(r, res, args) -> None:
    """GUIDED-9: the crawl stopped at (557, 731.3) heading -z (toward the hatch over door [26]'s
    room): stick variants, positions logged."""
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])

    def run(name, lx, ly, n):
        for _ in range(n):
            r.set_pad(0, lx, ly)
            r.step(1)
        r.set_pad(0)
        r.step(10)
        row = r.rows[-1]
        log.append(dict(t=name, pos=[round(v, 2) for v in row['pos']], yaw=round(row['yaw'], 3), m=row['m1F0'],
                        clip=row['clip']))
    run('up', 0x7F, 0x00, 60)
    run('up-left', 0x40, 0x00, 60)
    run('up-right', 0xC0, 0x00, 60)
    run('down', 0x7F, 0xFF, 60)
    run('up2', 0x7F, 0x00, 80)
    r.press('CROSS', 2)
    r.step(20)
    run('after-cross', 0x7F, 0x00, 60)


def g9_junction_probe(r, res, args) -> None:
    """GUIDED-9: in the duct at (557, 739) facing -z: one-tick stick pushes, z after each; inside
    735.5 +- 1.5 the turn west and a crawl."""
    import segments
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    hold = int(args.arg or 1)
    for k in range(30):
        z = r.rows[-1]['pos'][2]
        if 734.0 <= z <= 737.0:
            break
        for _ in range(hold):
            r.set_pad(0, 0x7F, 0x00 if z > 735.5 else 0xFF)
            r.step(1)
        r.set_pad(0)
        r.step(25)
        log.append(dict(k=k, z=round(r.rows[-1]['pos'][2], 2), m=r.rows[-1]['m1F0']))
    rc.a01_turn_crawl(r, -math.pi / 2)
    log.append(dict(t='turned', pos=[round(v, 2) for v in r.rows[-1]['pos']], yaw=round(r.rows[-1]['yaw'], 3)))
    for _ in range(60):
        r.set_pad(0, 0x7F, 0x00)
        r.step(1)
    r.set_pad(0)
    r.step(10)
    log.append(dict(t='west', pos=[round(v, 2) for v in r.rows[-1]['pos']], yaw=round(r.rows[-1]['yaw'], 3),
                    m=r.rows[-1]['m1F0']))


def flags(r) -> dict:
    """The flag bytes D_00810758[id] that are set (aligned read), and CC3 0x15."""
    raw = r.s.read(0x810758, 0x60)
    cc3 = r.s.read(0x810CC0, 0x60)
    return dict(set={hex(i): raw[i] for i in range(0x60) if raw[i]}, cc3_15=cc3[3 + 0x15])


def g10_door50(r, res, args) -> None:
    """GUIDED-10: CP21's door [50] (a19d_20) into AREA15 sub 0: the arrival, 0x824E50's gate
    (flag 0x26 = 0xFF, 0x2C clear, D_00810702 == 1), the flags and the actors; then idle."""
    import segments
    res['flags0'] = flags(r)

    rc.use_sixteenth_sampler(r)
    with r.calm():
        rc.a19d_go_rock(r, 905, 950)
        rc.a19d_go_rock(r, 903, 947, tol=0.6)

    class _Seg:
        attempt = 0
    segments.beats(('a19d_20_door50',), guard={'rock', 'heal', 'shoot'})(_Seg, r, {'target': ''})
    res['arrive'] = where(r)
    res['e702'] = r.s.read(0x810700, 4)[2]
    res['flags1'] = flags(r)
    res['actors1'] = actors(r)
    with r.guarded():
        r.idle(int(args.arg or 200))
    res['flags2'] = flags(r)
    res['at2'] = where(r)
    res['actors2'] = actors(r)


def g10_sub0(r, res, args) -> None:
    """GUIDED-10: AREA15 sub 0 from entry 0: the slider [13] to entry 1 (D_00810702 = 1: 0x824E50's
    script 0x829330 if flag 0x26 is set and 0x2C clear), the scripts' pages closed; recovery A g[2]
    (971.7, 258.4, 930.7) from the infirmary; the vaccine g[4] (863.9, 248.8, 854.5) tries."""
    import segments
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        rc.a15b_walk(r, [(910, 930)])
        rc.a19d_go_rock(r, 916.3, 928.4, tol=0.5)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 2.48, tol=0.1)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00' or row['area4'][4:6] == '01')
    res['slider'] = where(r)
    res['e702'] = r.s.read(0x810700, 4)[2]
    seen = []
    for n in range(4000):
        row = r.step(1)
        if row['ui'][2:4] == '03':
            seen.append(('page', row['f'], row['ui']))
            r.idle(60)
            r.press('TRIANGLE', 2)
            continue
        if n > 200 and len(r.rows) > 60 and all(rc.in_control(x) for x in r.rows[-60:]):
            break
    res['pages'] = seen[:10]
    res['after_script'] = where(r)
    res['flags'] = flags(r)
    res['actors'] = actors(r)
    try:
        with r.guarded(allow={'rock', 'melee'}):
            rc.a15b_walk(r, [(945, 915), (965, 920), (971.7, 925)], tol=1.0)
        res['recA'] = segments.take_item(r, 971.7, 925.0, 0.0, 'recovery A')
    except Exception as exc:  # noqa: BLE001
        res['recA_err'] = str(exc)[:300]
    res['at_recA'] = where(r)
    res['vac'] = []
    for sx, sz, yaw in [(872.0, 856.0, -math.pi / 2), (884.0, 852.0, -math.pi / 2), (864.0, 848.0, 0.0)]:
        try:
            with r.guarded(allow={'rock', 'melee'}):
                rc.a15b_walk(r, [(950, 880), (930, 856), (900, 853)], tol=1.5)
            walk_report(r, res, 'vac_walk', [(sx, sz)], tol=1.0, limit=250)
            got = segments.take_item(r, sx, sz, yaw, 'vaccine')
            res['vac'].append(dict(at=where(r), got=got))
            if got:
                break
        except Exception as exc:  # noqa: BLE001
            res['vac'].append(dict(err=str(exc)[:300], at=where(r)))
    res['c64_20'] = segments.c64(r, 0x20)
    res['hp_inf'] = (r.monitor.read().hp, r.monitor.read().inf)


def g10_cindy(r, res, args) -> None:
    """GUIDED-10: the slider [13] to entry 1, then idle (no presses) logging every change of the
    player's action, ui, spad and D_00810804 until control holds 120 ticks (0x829330's length)."""
    rc.use_a15b_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        rc.a15b_walk(r, [(910, 930)])
        rc.a19d_go_rock(r, 916.3, 928.4, tol=0.5)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 2.48, tol=0.1)
        rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00' or row['area4'][4:6] == '01')
    log, last, n_ctl = [], None, 0
    press = args.arg == 'press'
    for n in range(int(9000)):
        row = r.step(1)
        key = (row['m1F0'], row['ui'], row['spad'], r.s.read(0x810804, 4)[0])
        if key != last:
            log.append((n, round(row['pos'][0], 1), round(row['pos'][2], 1)) + key)
            last = key
        if press and row['ui'][2:4] not in ('00',):
            r.idle(40)
            r.press('CROSS', 2)
        n_ctl = n_ctl + 1 if rc.in_control(row) else 0
        if n > 300 and n_ctl > 120:
            break
    res['log'] = log[:80]
    res['flags'] = flags(r)
    res['end'] = where(r)


def g10_vac(r, res, args) -> None:
    """GUIDED-10: the vaccine g[4] (node from --arg, e.g. 0x7a6200) from several stances: its node's
    bytes +0..+0x10 and floats +0x80..+0xD0, then Use tries (calm) facing the item."""
    import struct
    rc.use_a15b_sampler(r)
    node = int(args.arg, 16)
    raw = r.s.read(node, 0x100)
    res['head'] = raw[:0x10].hex()
    res['floats'] = {hex(o): round(struct.unpack('<f', raw[o:o + 4])[0], 3) for o in range(0x80, 0xE0, 4)}
    ix, iz = 863.9, 854.5
    res['tries'] = []
    for sx, sz in [(858.0, 851.0), (860.0, 850.5), (855.0, 852.5), (857.0, 849.0)]:
        with r.calm():
            out = take_item(r, sx, sz, math.atan2(ix - sx, iz - sz))
        res['tries'].append(out)
        if out.get('changed'):
            break


def g10_box(r, res, args) -> None:
    """GUIDED-10: the box at --arg 'node,yaw' (001551B0): its state byte (+4) and the player per light
    melee (Circle), then a take facing the yaw; the inventory change."""
    rc.use_a15b_sampler(r)
    node_s, yaw_s = args.arg.split(',')
    node, yaw = int(node_s, 16), float(yaw_s)
    log = res.setdefault('log', [])
    with r.calm():
        rc.a13_face(r, yaw, tol=0.1)
        for k in range(6):
            r.press('CIRCLE', 2)
            for _ in range(45):
                r.step(1)
            log.append((k, r.s.read(node, 8).hex(), where(r)['pos'], r.rows[-1]['clip']))
        res['take'] = take_item(r, r.rows[-1]['pos'][0] - 1.0, r.rows[-1]['pos'][2], -math.pi / 2)


def g10_boxwait(r, res, args) -> None:
    """GUIDED-10: idle beside a hit box (--arg node) logging its bytes +0..+8 every 100 ticks, then a
    walk west along z 864 (where it stops) and a take of the shells g[7]."""
    rc.use_a15b_sampler(r)
    node = int(args.arg, 16)
    log = res.setdefault('log', [])
    with r.calm():
        r.set_pad(0)
        for k in range(12):
            r.step(100)
            log.append((k, r.s.read(node, 8).hex()))
    walk_report(r, res, 'west', [(815.0, 864.0)], tol=1.0, limit=200)
    with r.calm():
        res['take'] = take_item(r, 826.0, 864.0, -2.4)


def g10_facings(r, res, args) -> None:
    """GUIDED-10: takes of a pickup from one stance at 8 facings (--arg 'x,z,node'): the node's bytes
    +0..+0x10 and +0xC4 first; stops at the first that changes the inventory."""
    import struct
    rc.use_a15b_sampler(r)
    x, z, node = args.arg.split(',')
    x, z, node = float(x), float(z), int(node, 16)
    raw = r.s.read(node, 0xD0)
    res['head'] = raw[:0x10].hex()
    res['yaw'] = round(struct.unpack('<f', raw[0xC4:0xC8])[0], 3)
    res['tries'] = []
    for k in range(8):
        with r.calm():
            out = take_item(r, x, z, -math.pi + k * math.pi / 4)
        res['tries'].append((out['use'], out.get('changed'), out.get('error', '')[:40]))
        if out.get('changed'):
            break


def g10_aura(r, res, args) -> None:
    """GUIDED-10: stances round a pickup (--arg 'ix,iz'): at each, face the item and read the use
    scan's mark (spad byte 1, 3 = an item qualifies) without pressing; then a take where it is 3."""
    rc.use_a15b_sampler(r)
    ix, iz = (float(v) for v in args.arg.split(','))
    out = res.setdefault('stances', [])
    for d in (3.0, 5.0, 6.5, 8.5):
        for k in range(8):
            a = k * math.pi / 4
            sx, sz = ix + d * math.sin(a), iz + d * math.cos(a)
            with r.calm():
                rc.approach(r, sx, sz, tol=0.8, limit=150)
                px, _py, pz = r.rows[-1]['pos']
                rc.face(r, math.atan2(ix - px, iz - pz))
                r.step(6)
            row = r.rows[-1]
            out.append((round(d, 1), k, [round(px, 1), round(pz, 1)], row['spad'][2:4], row['clip']))
            if row['spad'][2:4] == '03':
                with r.calm():
                    res['take'] = take_item(r, px, pz, math.atan2(ix - px, iz - pz))
                return


def g10_near(r, res, args) -> None:
    """GUIDED-10: every live pool node (behaviour, position, +4 state) within --arg 'x,z,radius'."""
    import struct
    from threats import POOL, STRIDE
    x, z, rad = (float(v) for v in args.arg.split(','))
    out = res.setdefault('near', [])
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        beh = r.s.u32(node + 0x10)
        if not beh:
            continue
        p = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        if math.hypot(p[0] - x, p[2] - z) <= rad:
            out.append((hex(node), hex(beh), [round(v, 1) for v in p], r.s.read(node, 8).hex()))


def g10_mound(r, res, args) -> None:
    """GUIDED-10: AREA15 sub 1's north corridor east to the pocket north of the mound (x 862..892, z
    943..965, y up to 305), ledge-climb tries onto it, its top to (876, 944), a drop south over the
    wall row z 939..941 at x 876, and the walk to the entry (906, 925)."""
    rc.use_a15b_sampler(r)
    walk_report(r, res, 'w0', [(834, 958), (852, 966), (870, 967), (884, 964)], tol=1.2, limit=400)
    res['climbs'] = []
    for x, z, yaw in [(884, 958, math.pi), (878, 960, math.pi), (870, 962, math.pi), (888, 958, math.pi)]:
        with r.calm():
            c = climb_at(r, x, z, yaw)
        res['climbs'].append(c)
        if r.rows[-1]['pos'][1] > 298:
            break
    if r.rows[-1]['pos'][1] > 298:
        walk_report(r, res, 'w1', [(878, 950), (876, 944)], tol=1.0, limit=300)
        walk_report(r, res, 'w2', [(876, 934), (890, 934), (906, 926)], tol=1.2, limit=300)


def g10_slider(r, res, args) -> None:
    """GUIDED-10: the slider [13] from entry 0's side: half-stick approach to (916.3, 928.4), face 2.48,
    Cross; each try's stance and whether the room move came."""
    rc.use_a15b_sampler(r)
    res['tries'] = []
    for k, (x, z) in enumerate([(916.3, 928.4), (915.5, 927.0), (917.0, 926.0)]):
        with r.calm():
            rc.approach(r, x, z, tol=0.3, magnitude=0.4, limit=300) if False else None
            for _ in range(300):
                if r.stick_toward(x, z, 0.4) <= 0.3:
                    break
                r.step(1)
            r.set_pad(0)
            rc.a13_settle(r, 5)
            rc.a13_face(r, 2.48, tol=0.08)
            st = where(r)
            ok = False
            try:
                rc.a19_press_until(r, lambda row: row['spad'][2:4] != '00' or row['area4'][4:6] == '01')
                ok = True
            except Exception as exc:  # noqa: BLE001
                st['err'] = str(exc)[:80]
        res['tries'].append((st, ok))
        if ok:
            break


def g10_bed(r, res, args) -> None:
    """GUIDED-10: the bed [16] (972, 240, 844.5) from stances round it: approach, face the bed, Cross;
    the first stance whose press opens the HEALING prompt (ui state 4) is answered Yes."""
    rc.use_a15b_sampler(r)
    res['tries'] = []
    for x, z in [(968.4, 855.0), (962.0, 852.0), (961.0, 845.0), (976.0, 856.0), (962.0, 838.0)]:
        with r.calm():
            for _ in range(250):
                if r.stick_toward(x, z, 0.5) <= 0.4:
                    break
                r.step(1)
            r.set_pad(0)
            rc.a13_settle(r, 5)
            px, _py, pz = r.rows[-1]['pos']
            rc.a13_face(r, math.atan2(972.0 - px, 844.5 - pz), tol=0.08)
            st = where(r)
            r.press('CROSS', 2)
            got = False
            for _ in range(120):
                r.step(1)
                if r.rows[-1]['ui'][2:4] == '03' and r.rows[-1]['ui'][10:12] == '04':
                    got = True
                    break
            res['tries'].append((st['pos'], got, r.rows[-1]['ui']))
            if got:
                r.idle(30)
                r.press('LEFT', 2, after=20)
                r.press('CROSS', 2)
                r.until(lambda row: row['hp'] >= 99.9 and row['inf'] == 0.0, 1500)
                r.until(rc.in_control, 1500)
                res['healed'] = where(r)
                return
            r.until(rc.in_control, 600)


# -- GUIDED-11 (S23): the tower -> sub 0's deck -> the catwalk -> off its west railing onto the walkway --

def g11_catwalk(r, res, args) -> None:
    """GUIDED-11: CP22 (the y-450 landing): the flights down, the ladder 694 down (a19e_05), the deck
    east to the catwalk (x 1006..1030, a19e_06's walk), north to z `arg` (default 1035), then west
    over the attribute-0x50 railing at x 1006.2 (EMCL: never collides) onto the walkway (y 220)."""
    import segments

    class _Seg:
        attempt = 0
    segments.beats(('a19e_s0_down694',), guard={'rock', 'heal'})(_Seg, r, {'target': ''})
    res['deck'] = where(r)
    res['actors_deck'] = actors(r)
    z = float(args.arg or 1035)
    rc.use_sixteenth_sampler(r)
    segments.lw_walk(r, [(920, 967), (950, 967), (990, 967), (1017, 967), (1017, z)], answer=False)
    res['catwalk'] = where(r)
    seen = []
    with r.calm():
        for n in range(240):
            r.stick_toward(990.0, z, 0.6)
            row = r.step(1)
            if n % 10 == 0:
                seen.append((row['f'], [round(v, 1) for v in row['pos']], row['m1F0'], row['p5']))
            if row['pos'][1] < 222 and rc.in_control(row) and row['pos'][0] < 1004:
                break
        r.set_pad(0)
        rc.a13_settle(r, 20)
    res['off'] = seen
    res['walkway'] = where(r)
    res['hp'] = r.rows[-1]['hp']
    res['actors_walkway'] = actors(r)


def g11_off(r, res, args) -> None:
    """GUIDED-11: from s1's stop on the catwalk (1010.6, 265, 1038.6): back east 8, then a full-stick
    run west (arg 'run') or the run with Cross at x <= 1009 (arg 'jump') over the railing x 1006.2."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        for _ in range(60):
            if r.stick_toward(1019.0, 1036.0, 0.6) <= 0.8:
                break
            r.step(1)
        r.set_pad(0)
        rc.a13_settle(r, 10)
        rc.a13_face(r, -math.pi / 2)
        seen = []
        pressed = False
        for n in range(200):
            r.stick_toward(980.0, 1036.0, 1.0)
            if args.arg == 'jump' and not pressed and r.rows[-1]['pos'][0] <= 1009.5:
                r.set_pad(rc.PAD['CROSS'], *r.pad_state[1:])
                pressed = True
            row = r.step(1)
            if n % 5 == 0:
                seen.append((row['f'], [round(v, 1) for v in row['pos']], row['m1F0'], row['p5']))
            if row['pos'][1] < 222 and rc.in_control(row) and n > 30:
                break
        r.set_pad(0)
        rc.a13_settle(r, 20)
    res['seen'] = seen
    res['end'] = where(r)


def jump_dir(r, res, key: str, sx: float, sz: float, yaw: float, press, tx: float, tz: float) -> dict:
    """jump_south in any direction: from (sx, sz) face `yaw`, run toward (tx, tz), press Cross when
    press(row) holds; the stick held through the jump and a hang's pull-up, released at landing."""
    log = []
    with r.calm():
        rc.sixteenth_run(r, [(sx, sz)], tol=0.6, limit=200, soft=True)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        rc.a13_face(r, yaw, tol=0.05)
        start = where(r)
        run = []
        for _ in range(200):
            if press(r.rows[-1]):
                break
            r.stick_toward(tx, tz, 1.0)
            row = r.step(1)
            run.append((row['f'], [round(v, 2) for v in row['pos']], hex(row['m1F0']), row.get('p5'),
                        r.s.read(rc.PLAYER + 0x25C, 4).hex()))     # +0x25C byte 0: the gait tier (3 = run)
        res[key + '_run'] = run[::4] + run[-3:]
        pressed = where(r)
        r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
        r.step(2)
        r.set_pad(0, r.pad_state[1], r.pad_state[2])
        for _ in range(400):
            row = r.rows[-1]
            m = row['m1F0']
            log.append((row['f'], [round(v, 2) for v in row['pos']], hex(m)))
            if m == 0x0F or (len(log) > 20 and rc.in_control(row) and m not in (0x0C, 8, 0x10, 0x11)):
                r.set_pad(0)
            else:
                r.stick_toward(tx, tz, 1.0)
            if len(log) > 30 and rc.in_control(row) and m == 0 and row['clip'] == 0:
                break
            r.step(1)
        r.set_pad(0)
        r.idle(10)
    out = dict(start=start, pressed=pressed, log=log[::3] + [log[-1]] if log else [], at=where(r))
    res[key] = out
    return out


def g11_door24_north(r, res, args) -> None:
    """GUIDED-11: from g20's end (AREA03 sub 1 entry 0): door [24] (a03d_door24) to AREA04 entry 2 on
    the deck, then a running jump north (press at z <= arg, default 337) toward the raised platform
    [68] (top 55, south edge z 275; S20 jumped the 60 the other way)."""
    import segments
    segments.a03d_door24(r)
    res['deck'] = where(r)
    res['actors'] = [a for a in actors(r) if a['hp'] and a['d'] < 120]
    rc.use_sixteenth_sampler(r)
    a = (args.arg or '337,365').split(',')
    pz, sz = float(a[0]), float(a[1])
    jump_dir(r, res, 'jump', 335.0, sz, math.pi, lambda row: row['pos'][2] <= pz, 335.0, 200.0)
    res['hp'] = r.rows[-1]['hp']


G11_TO_STRIP = [(335, 262), (335, 246)]


def g11_to_strip(r, res, args) -> None:
    """GUIDED-11: from g20's end: door [24] (AREA04 entry 2, the deck), the running jump north onto the
    raised platform [68] (s5: press at z 336.5 after a run from z 379), the west balcony north (its
    boxes broken again if they stand), the north balcony round its boxes, the box (401.7, 157.5) at
    the strip's east end broken: stop on the strip at (400, 165) (saved for the gap's jumps)."""
    import segments
    segments.a03d_door24(r)
    rc.use_sixteenth_sampler(r)
    jump_dir(r, res, 'jump', 335.0, 379.0, math.pi, lambda row: row['pos'][2] <= 336.5, 335.0, 200.0)
    res['landed'] = where(r)
    if r.rows[-1]['pos'][2] > 290 or r.rows[-1]['pos'][1] < 50:
        raise RuntimeError('not on the platform')
    walk_report(r, res, 'w0', G11_TO_STRIP, tol=1.0, limit=250)
    break_box(r, res, 'boxes', 334.0, 232.4, 334.0, 244.0)
    walk_report(r, res, 'w1', [(336, 228), (340, 214)], tol=1.0, limit=250)
    break_box(r, res, 'boxes', 337.6, 201.6, 339.0, 213.0)
    walk_report(r, res, 'w2', [(339, 190.5), (339, 178), (328, 175), (330, 147), (352, 150), (360, 161),
                               (383, 162), (388, 166)], tol=1.0, limit=250)
    break_box(r, res, 'boxes', 401.7, 157.5, 391.0, 166.0)
    walk_report(r, res, 'w3', [(400, 165)], tol=1.0, limit=250)
    res['end'] = where(r)
    res['actors'] = [a for a in actors(r) if a['hp'] and a['d'] < 120]
    res['hp'] = r.rows[-1]['hp']


def g11_gap(r, res, args) -> None:
    """GUIDED-11: from s6's strip stop: back west to (sx, 163), a run east to x `turn`, then the stick
    toward (tx, tz) and Cross once x >= px; logs the jump. arg 'sx,turn,px,tx,tz'
    (default 355,390,403.5,445,120: the machine top in the alcove x 424..456, z 110..137, y 51)."""
    sx, turn, px, tx, tz = [float(v) for v in (args.arg or '355,390,403.5,445,120').split(',')]
    rc.use_sixteenth_sampler(r)
    log = []
    with r.calm():
        rc.sixteenth_run(r, [(sx, 163.0)], tol=0.8, limit=300, soft=True)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        rc.a13_face(r, math.pi / 2, tol=0.05)
        res['start'] = where(r)
        for _ in range(300):
            row = r.rows[-1]
            if row['pos'][0] >= px:
                break
            if row['pos'][0] < turn:
                r.stick_toward(row['pos'][0] + 50, 163.0, 1.0)
            else:
                r.stick_toward(tx, tz, 1.0)
            r.step(1)
            log.append((row['f'], [round(v, 2) for v in row['pos']], hex(row['m1F0']), r.s.read(rc.PLAYER + 0x25C, 4).hex()[:2]))
        res['run'] = log[::5] + log[-4:]
        res['pressed'] = where(r)
        r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
        r.step(2)
        r.set_pad(0, r.pad_state[1], r.pad_state[2])
        log = []
        for _ in range(400):
            row = r.rows[-1]
            m = row['m1F0']
            log.append((row['f'], [round(v, 2) for v in row['pos']], hex(m)))
            if m == 0x0F or (len(log) > 20 and rc.in_control(row) and m not in (0x0C, 8, 0x10, 0x11)):
                r.set_pad(0)
            else:
                r.stick_toward(tx, tz, 1.0)
            if len(log) > 30 and rc.in_control(row) and m == 0 and row['clip'] == 0:
                break
            r.step(1)
        r.set_pad(0)
        r.idle(10)
    res['jump'] = log[::3] + log[-1:]
    res['end'] = where(r)


def g11_gap2(r, res, args) -> None:
    """GUIDED-11: from s7's landing on the alcove machine (451.3, 50.9, 117.7): to (x0, 113), face +z,
    run south between the top's posts (x 430.7..433.7 and 446.1..449.1, z 134..137), at z >= zturn
    steer toward (tx, tz), Cross at z >= zpress; the jump past the wall corner (470, 140) onto the
    pillar top / east balcony (x >= 470, z 140..166.5). arg 'x0,zturn,tx,tz,zpress'."""
    x0, zturn, tx, tz, zp = [float(v) for v in (args.arg or '440,131,500,158,135.5').split(',')]
    rc.use_sixteenth_sampler(r)
    log = []
    with r.calm():
        for _ in range(200):
            if r.stick_toward(x0, 112.5, 0.5) <= 0.5:
                break
            r.step(1)
        r.set_pad(0)
        rc.a13_settle(r, 3)
        rc.a13_face(r, 0.0, tol=0.04)
        res['start'] = where(r)
        for _ in range(300):
            row = r.rows[-1]
            if row['pos'][2] >= zp:
                break
            if row['pos'][2] < zturn:
                r.stick_toward(x0, 200.0, 1.0)
            else:
                r.stick_toward(tx, tz, 1.0)
            r.step(1)
            log.append((row['f'], [round(v, 2) for v in row['pos']], hex(row['m1F0']),
                        r.s.read(rc.PLAYER + 0x25C, 4).hex()[:2], round(row.get('yaw', 0), 2)))
        res['run'] = log[::3] + log[-4:]
        res['pressed'] = where(r)
        r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
        r.step(2)
        r.set_pad(0, r.pad_state[1], r.pad_state[2])
        log = []
        for _ in range(400):
            row = r.rows[-1]
            m = row['m1F0']
            log.append((row['f'], [round(v, 2) for v in row['pos']], hex(m)))
            if m == 0x0F or (len(log) > 20 and rc.in_control(row) and m not in (0x0C, 8, 0x10, 0x11)):
                r.set_pad(0)
            else:
                r.stick_toward(tx, tz, 1.0)
            if len(log) > 30 and rc.in_control(row) and m == 0 and row['clip'] == 0:
                break
            r.step(1)
        r.set_pad(0)
        r.idle(10)
    res['jump'] = log[::3] + log[-1:]
    res['end'] = where(r)


def g11_a03(r, res, args) -> None:
    """GUIDED-11: from g24's end (AREA03 sub 0 entry 1, the y-80 tunnel): a03_00_elevator (the lift
    down), a03b_00_door13 (sub 0 past the leapers, door [13]: sub 1 entry 1) under the monitor;
    the actors near sub 1's entry 1 (saved for the tag-7 / door-[24] scouts)."""
    import segments

    class _Seg:
        attempt = 0
    guard = set((args.arg or 'rock,heal').split(','))
    segments.beats(('_g25_lift_down', '_g25_door13'), guard=guard)(_Seg, r, {'target': ''})
    res['arrive'] = where(r)
    res['actors'] = [a for a in actors(r) if a['hp'] and a['d'] < 150]
    res['hp_inf'] = (r.monitor.read().hp, r.monitor.read().inf)
    res['shells'] = segments.shells(r)


def g11_sub1(r, res, args) -> None:
    """GUIDED-11: from s9 (AREA03 sub 1 entry 1, (432, 25, 625.6)): dog tag 7 (452.2, 25.2, 718.2) by the
    band (a03e_tag7's return line reversed), then the stair 165 up, the y-45 platform, the stair 164,
    (378, 664), the passage west (a03e_passage reversed) and door [24] (a03d_door24): AREA04 entry 2.
    arg 'tag' stops after the tag."""
    import segments
    rc.use_sixteenth_sampler(r)
    if args.arg == 'door24':
        with r.guarded(allow={'rock', 'heal'}):
            segments.lw_walk(r, [(425, 648), (425, 660), (425, 690), (424, 708), (400, 708), (400, 672), (378, 664),
                                 (374, 642), (360, 639), (330, 639), (300, 639), (266, 639)], keep=0)
            res['passage'] = where(r)
        segments.a03d_door24(r)
        res['end'] = where(r)
        return
    with r.guarded(allow={'rock', 'heal'}):
        segments.lw_walk(r, [(425, 648), (440, 656), (470, 664), (488, 676), (490, 692), (488, 706), (470, 709),
                             (456, 710)], keep=0)
        res['tag_walk'] = where(r)
        res['tag'] = segments.take_item(r, 452.2, 713.5, 0.0, 'dog tag 7')
        res['c64_33'] = segments.c64(r, 0x33)
        res['actors_tag'] = [a for a in actors(r) if a['hp'] and a['d'] < 80]
        if args.arg == 'tag':
            return
        segments.lw_walk(r, [(470, 709), (488, 706), (490, 692), (488, 676), (470, 664), (440, 656), (425, 650),
                             (425, 690), (424, 708), (400, 708), (400, 672), (378, 664), (374, 642), (360, 639),
                             (330, 639), (300, 639), (266, 639)], keep=0)
        res['passage'] = where(r)
    segments.a03d_door24(r)
    res['end'] = where(r)


def g11_lift57(r, res, args) -> None:
    """GUIDED-11: from s8 (the east side at (489.6, 54.9, 162)): the lift [57]'s nodes (001BD560) and
    buttons (001BC960) in the live pool; walk the east balcony south to (566, 244) (a04b_04's line),
    then Use facing -x as a04b_04 (the inner button) and wait for the AREA13 request."""
    import segments
    res['lifts'] = [(hex(n), [round(v, 1) for v in p]) for n, p in segments.live_nodes(r, 0x1BD560)]
    res['buttons'] = [(hex(n), [round(v, 1) for v in p]) for n, p in segments.live_nodes(r, 0x1BC960)]
    rc.use_sixteenth_sampler(r)
    with r.guarded(allow={'rock', 'heal'}):
        segments.lw_walk(r, [(510, 162), (540, 175), (552, 200), (552, 230), (552, 260), (552, 272), (561, 262),
                             (566, 250), (566, 244)], answer=False)
    res['at'] = where(r)
    with r.calm():
        rc.a13_face(r, -math.pi / 2, tol=0.08)
        r.press('CROSS', 2)
        seen = []
        for _ in range(3000):
            row = r.step(1)
            if row['spad'][2:4] != '00' or row['area4'][:2] != '04':
                seen.append((row['f'], row['area4'], row['spad'][:8]))
            if row['area4'][:2] == '0d' and rc.in_control(row):
                break
        res['seen'] = seen[:5] + seen[-3:]
    res['end'] = where(r)


def g11_seg(r, res, args) -> None:
    """GUIDED-11: run a segment's beats (arg 'seg_tuple_name[:first_beat]') under its guard, as a take
    would; with --save the end state stays for the next scout even after an error."""
    import segments
    name, _, first = (args.arg or 'S23B').partition(':')
    names = getattr(segments, name)
    if first:
        names = names[names.index(first):]

    class _Seg:
        attempt = 0
    try:
        guard = {'g12_seg': {'rock', 'heal', 'shoot'}, 'g12_segm': {'rock', 'heal', 'shoot', 'melee'}}.get(
            getattr(args, 'script', ''), {'rock', 'heal'})
        segments.beats(tuple(names), guard=guard)(_Seg, r, {'target': ''})
    finally:
        res['at_beat'] = getattr(_Seg, 'at', None)
        res['end'] = where(r)


def g11_lift57b(r, res, args) -> None:
    """GUIDED-11: from s12's stop at the lift's doorway (555.6, 54.9, 263): the 001BD560 / 001BC960 /
    001BB860 nodes nearby; Use facing +x at (555.5, 261) (and at the node's x/z), then wait for AREA13."""
    import segments
    for beh in (0x1BD560, 0x1BC960, 0x1BB860, 0x1BC350):
        res[hex(beh)] = [(hex(n), [round(v, 1) for v in p]) for n, p in segments.live_nodes(r, beh)
                         if math.hypot(p[0] - 560, p[2] - 260) < 60]
    rc.use_sixteenth_sampler(r)
    res['tries'] = []
    spots = [(555.5, 261.0, math.pi / 2), (555.5, 255.0, math.pi / 2), (555.5, 267.0, math.pi / 2)]
    if args.arg == 'button':
        spots = [(555.0, 281.2, math.pi / 2), (557.5, 275.5, 0.6), (556.5, 278.0, 1.2)]
    for x, z, yaw in spots:
        with r.calm():
            rc.a19d_go_rock(r, x, z, tol=0.6, limit=150)
            r.set_pad(0)
            r.step(3)
            rc.a13_face(r, yaw, tol=0.08)
            r.idle(3)
            r.press('CROSS', 2)
            got = False
            for _ in range(90):
                row = r.step(1)
                if row['spad'][2:4] != '00' or row['area4'][:2] == '0d' or row['ui'][2:4] != '00':
                    got = True
                    break
            res['tries'].append((where(r), got, r.rows[-1]['spad'][:8], r.rows[-1]['ui'][:12]))
            if got:
                for _ in range(3000):
                    row = r.step(1)
                    if row['ui'][2:4] == '03':
                        r.idle(30)
                        r.press('CROSS', 2)
                    if row['area4'][:2] == '0d' and rc.in_control(row):
                        break
                break
    res['end'] = where(r)


def g11_call(r, res, args) -> None:
    """GUIDED-11: s13 pressed the call button; now into the car and the inner button (a04b_04's Use)."""
    import segments
    rc.use_sixteenth_sampler(r)
    with r.calm():
        rc.a19c_until_control(r, 1500)
    segments.lw_walk(r, [(556, 262), (566, 252), (566, 244)], answer=False)
    res['in_car'] = where(r)
    with r.calm():
        rc.a13_face(r, -math.pi / 2, tol=0.08)
        r.press('CROSS', 2)
        for _ in range(4000):
            row = r.step(1)
            if row['area4'][:2] == '0d' and rc.in_control(row) and all(rc.in_control(x) for x in r.rows[-60:]):
                break
    res['end'] = where(r)


def g12_nodes(r, res, args) -> None:
    """GUIDED-12: every live pool node within R of (x, z) (arg 'x,z,R'): behaviour, position, header."""
    import struct
    from threats import POOL, STRIDE
    x, z, rad = (float(v) for v in (args.arg or '800,1020,150').split(','))
    out = []
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        beh = r.s.u32(node + 0x10)
        if not beh:
            continue
        p = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        if math.hypot(p[0] - x, p[2] - z) <= rad:
            out.append((hex(node), hex(beh), [round(v, 1) for v in p], r.s.read(node, 16).hex()))
    res['nodes'] = sorted(out, key=lambda t: t[1])
    res['actors'] = actors(r)


def g12_items(r, res, args) -> None:
    """GUIDED-12: from door [22]'s east side (entry 6): the y-220 corridor east, the ramp south
    (x 832..838) to the y-210 floor, missile launcher B g[3] (850, 1013.4), then battery 24 g[4]
    (877.2, 976) behind the 0x51 fence's line; the creature 0012E3A0 near (917, 993) logged."""
    import segments
    rc.use_a19_sampler(r)
    hook = track(r, res, 'creature', beh=(0x12E3A0,), every=20)
    step0 = r.step

    def step(n=1):
        row = None
        for _ in range(n):
            row = step0(1)
            hook()
        return row
    r.step = step
    mode = args.arg or 'both'
    with r.guarded(allow={'rock', 'heal', 'shoot'}):
        res['walk1'] = rc.a04_go(r, [(830, 1033), (835, 1022), (835, 1000), (846, 1000)], tol=1.0, limit=300)
        res['at1'] = where(r)
        if mode in ('both', 'g3'):
            res['g3'] = segments.a13_take(r, 850.0, 1007.0, 0.0, 'g[3]', require=False)
            res['inv_g3'] = [segments.c64(r, i) for i in (0x0D, 0x1D)]
        if mode in ('both', 'g4'):
            res['walk2'] = rc.a04_go(r, [(865, 995), (877.2, 986)], tol=1.0, limit=300)
            res['g4'] = segments.a13_take(r, 877.2, 985.0, math.pi, 'g[4]', require=False)
            res['inv_g4'] = [segments.c64(r, i) for i in (0x0D, 0x1D)]
        if mode in ('both', 'crate'):
            sh = segments.shells(r)
            inv0 = r.s.read(0x810C60, 0x60)
            res['walk3'] = rc.a04_go(r, [(868, 1000), (868, 1006)], tol=1.0, limit=300)
            res['crate'] = segments.a13_take(r, 868.0, 1006.0, 0.0, 'crate', require=False)
            inv1 = r.s.read(0x810C60, 0x60)
            res['crate_inv'] = {hex(i - 4): (a, b) for i, (a, b) in enumerate(zip(inv0, inv1)) if a != b}
            res['crate_shells'] = (sh, segments.shells(r))
        res['end0'] = where(r)
        r.idle(int(args.arg2) if hasattr(args, 'arg2') else 120)
    res['actors'] = [a for a in actors(r) if a['d'] < 120]


def g12_fight(r, res, args) -> None:
    """GUIDED-12: from door [22]'s east side: the ramp's foot, then R1 held toward the creature
    (0012E3A0) and Square every `every` ticks while it is inside `rng` (arg 'x,z,rng,every')."""
    import segments
    rc.use_a19_sampler(r)
    sx, sz, rng, every = (float(v) for v in (args.arg or '838,1000,45,50').split(','))
    hook = track(r, res, 'creature', beh=(0x12E3A0,), every=20)
    with r.guarded(allow={'rock', 'heal'}):
        res['walk1'] = rc.a04_go(r, [(830, 1033), (835, 1022), (835, sz), (sx, sz)], tol=1.0, limit=300)
    res['at1'] = where(r)
    res['shots'] = []
    last = -999
    with r.guarded(allow={'rock', 'heal'}):
        for t in range(2400):
            sn = r.monitor.read()
            c = [(math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, hp, p) for s_, b, hp, p in sn.actors
                 if b == 0x12E3A0]
            if not c or c[0][2] <= 0:
                res['dead_at'] = r.rows[-1]['f']
                break
            d, slot, hp, p = min(c)
            if d < rng:
                if t - last >= every and segments.shells(r) > 2:
                    r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                    r.step(2)
                    last = t
                    res['shots'].append((r.rows[-1]['f'], round(d, 1), hp))
                else:
                    r.set_pad(rc.PAD['R1'])
                    r.step(1)
            else:
                yaw = math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2])
                diff = (yaw - r.rows[-1]['yaw'] + math.pi) % (2 * math.pi) - math.pi
                if abs(diff) > 0.2:
                    r.stick_toward(sn.pos[0] + 100 * math.sin(yaw), sn.pos[2] + 100 * math.cos(yaw), 0.3)
                else:
                    r.set_pad(rc.PAD['R1'])
                r.step(1)
            hook()
    r.set_pad(0)
    r.step(5)
    res['end0'] = where(r)
    res['shells'] = segments.shells(r)
    res['actors'] = [a for a in actors(r) if a['d'] < 120]


def g12_fight2(r, res, args) -> None:
    """GUIDED-12: the ramp's foot facing +x; when the creature (0012E3A0) comes inside `rad`, the
    shotgun by shotgun_near (face, R1 30 ticks, Square, R1 30); its +0x34 logged after each shell."""
    import segments
    rc.use_a19_sampler(r)
    rad = float(args.arg or 25)
    hook = track(r, res, 'creature', beh=(0x12E3A0,), every=20)
    with r.guarded(allow={'rock', 'heal'}):
        res['walk1'] = rc.a04_go(r, [(830, 1033), (835, 1022), (835, 1002), (840, 1002)], tol=1.0, limit=300)
    with r.calm():
        rc.a13_face(r, math.pi / 2)
    res['at1'] = where(r)
    res['log'] = []
    with r.guarded(allow={'rock', 'heal'}):
        for t in range(1500):
            sn = r.monitor.read()
            c = [(math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, hp, p) for s_, b, hp, p in sn.actors
                 if b == 0x12E3A0]
            if not c or min(c)[2] <= 0:
                res['dead_at'] = r.rows[-1]['f']
                break
            if segments.shells(r) <= 4:
                break
            if min(c)[0] < rad:
                n = segments.shotgun_near(r, {0x12E3A0}, radius=rad, keep=4, per=1, dy=6.0)
                c2 = [a for a in r.monitor.read().actors if a[1] == 0x12E3A0]
                res['log'].append((r.rows[-1]['f'], n, round(min(c)[0], 1), c2[0][2] if c2 else None,
                                   r.rows[-1]['hp'], segments.shells(r)))
            else:
                r.set_pad(0)
                r.step(1)
            hook()
    res['end0'] = where(r)
    res['actors'] = [a for a in actors(r) if a['d'] < 60]


def g12_fight3(r, res, args) -> None:
    """GUIDED-12: wake the creature at the ramp's foot (835, `low`), back up the ramp to (835, `high`)
    facing -z, then shotgun_near (radius `rad`, dy 12) while it is in reach (arg 'low,high,rad')."""
    import segments
    rc.use_a19_sampler(r)
    low, high, rad, wx = (float(v) for v in (args.arg or '1003,1018,40,835').split(','))
    hook = track(r, res, 'creature', beh=(0x12E3A0,), every=20)
    with r.guarded(allow={'rock', 'heal', 'shoot'}):
        res['walk1'] = rc.a04_go(r, [(830, 1033), (835, 1022), (835, low), (wx, low)], tol=1.0, limit=300)
        res['walk1b'] = rc.a04_go(r, [(835, low)], tol=1.0, limit=300)
        res['walk2'] = rc.a04_go(r, [(835, high)], tol=1.0, limit=300)
    with r.calm():
        rc.a13_face(r, math.pi)
    res['at1'] = where(r)
    res['log'] = []
    with r.guarded(allow={'rock', 'heal', 'shoot'}):
        for t in range(2400):
            sn = r.monitor.read()
            c = [(math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, hp, p) for s_, b, hp, p in sn.actors
                 if b == 0x12E3A0]
            if not c or min(c)[2] <= 0:
                res['dead_at'] = r.rows[-1]['f']
                break
            if segments.shells(r) <= 4:
                break
            if min(c)[0] < rad:
                n = segments.shotgun_near(r, {0x12E3A0}, radius=rad, keep=4, per=1, dy=12.0)
                c2 = [a for a in r.monitor.read().actors if a[1] == 0x12E3A0]
                res['log'].append((r.rows[-1]['f'], n, round(min(c)[0], 1), c2[0][2] if c2 else None,
                                   [round(v) for v in c2[0][3]] if c2 else None, r.rows[-1]['hp'],
                                   segments.shells(r), [round(v, 1) for v in r.rows[-1]['pos']]))
                if not n:
                    r.step(1)
            else:
                r.set_pad(0)
                r.step(1)
            hook()
    res['end0'] = where(r)
    res['actors'] = [a for a in actors(r) if a['d'] < 60]


def g12_seg(r, res, args) -> None:
    """GUIDED-12: g11_seg under the guard {'rock', 'heal', 'shoot'}."""
    g11_seg(r, res, args)


def g12_segm(r, res, args) -> None:
    """GUIDED-12: g11_seg under the guard {'rock', 'heal', 'shoot', 'melee'}."""
    g11_seg(r, res, args)


def g12_peek(r, res, args) -> None:
    """GUIDED-12: wake the creature at (846, 1003), hide in the corridor at (hx, 1033) (no sight line
    past the ramp's walls), then peek to the ramp top (835, pz), one shell, back (arg 'hx,pz,wait')."""
    import segments
    rc.use_a19_sampler(r)
    hx, pz, wait = (float(v) for v in (args.arg or '816,1021,60').split(','))
    hook = track(r, res, 'creature', beh=(0x12E3A0,), every=20)
    res['log'] = []
    with r.guarded(allow={'rock', 'heal', 'shoot'}):
        rc.a04_go(r, [(830, 1033), (835, 1022), (835, 1003), (846, 1003)], tol=1.0, limit=300)
        rc.a04_go(r, [(835, 1003), (835, 1022), (830, 1033), (hx, 1033)], tol=1.0, limit=300)
        for k in range(14):
            sn = r.monitor.read()
            c = [(hp, p) for s_, b, hp, p in sn.actors if b == 0x12E3A0]
            if not c or c[0][0] <= 0 or segments.shells(r) <= 2:
                break
            hp0, p = c[0]
            if math.hypot(p[0] - 835, p[2] - pz) > 45:
                r.idle(int(wait))
                continue
            rc.a04_go(r, [(830, 1033), (835, pz)], tol=1.0, limit=200)
            sn = r.monitor.read()
            p = [p for s_, b, hp, p in sn.actors if b == 0x12E3A0][0]
            with r.calm():
                rc.a13_face(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.25, limit=20)
                r.set_pad(rc.PAD['R1'])
                r.step(30)
                r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                r.step(20)
                r.set_pad(0)
            c2 = [hp for s_, b, hp, p in r.monitor.read().actors if b == 0x12E3A0]
            rc.a04_go(r, [(830, 1033), (hx, 1033)], tol=1.0, limit=200)
            res['log'].append((r.rows[-1]['f'], hp0, c2[0] if c2 else None, [round(v) for v in p],
                               r.rows[-1]['hp'], r.monitor.read().inf))
            r.idle(int(wait))
    res['end0'] = where(r)
    res['inf'] = r.monitor.read().inf


def g13_nodes_at(r, x: float, z: float, rad: float) -> list:
    """Every live pool node within rad of (x, z): node, behaviour, position, header (GUIDED-13)."""
    import struct
    from threats import POOL, STRIDE
    out = []
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        beh = r.s.u32(node + 0x10)
        if not beh:
            continue
        p = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        if math.hypot(p[0] - x, p[2] - z) <= rad:
            out.append((hex(node), hex(beh), [round(v, 1) for v in p], r.s.read(node, 16).hex()))
    return sorted(out, key=lambda t: t[1])


def g13_a22(r, res, args) -> None:
    """GUIDED-13: from g30's end (AREA01 sub 1 entry 6): door [14] (the slider at (120, 60, -318.8),
    a01u_s1's Use point) to AREA22 entry 5; the live pool round the south arm and the landing."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.l18_door(r, 120.0, -324.0, 0.0, '16')
    res['arrive'] = where(r)
    res['nodes'] = g13_nodes_at(r, 200.0, 250.0, 320.0)
    res['actors'] = actors(r)
    res['l857'] = r.s.read(0x810857, 1).hex()


def g13_room(r, res, args) -> None:
    """GUIDED-13: segment beats (arg 'a,b'), then the live nodes within 60 of (115, 300)."""
    import segments
    class _Seg:
        attempt = 0
    try:
        if args.arg:
            segments.beats(tuple(args.arg.split(',')), guard={'rock', 'heal', 'melee'})(_Seg, r, {'target': ''})
    finally:
        res['end'] = where(r)
        res['nodes'] = g13_nodes_at(r, 115.0, 300.0, 60.0)
        res['inf'] = r.monitor.read().inf


def g13_beats(r, res, args) -> None:
    """GUIDED-13: segment beats (arg 'a,b') under guard {'rock','heal','melee'}; then the actors
    within 150 and the player's state."""
    import segments
    class _Seg:
        attempt = 0
    try:
        arg, guard = args.arg, {'rock', 'heal', 'melee'}
        if arg.startswith('guard='):
            head, _, arg = arg.partition('|')
            guard = set(head[6:].split('+'))
        segments.beats(tuple(arg.split(',')), guard=guard)(_Seg, r, {'target': ''})
    finally:
        res['at_beat'] = getattr(_Seg, 'at', None)
        res['end'] = where(r)
        res['near'] = [a for a in actors(r) if a['d'] < 150]
        sn = r.monitor.read()
        res['hp_inf'] = (sn.hp, sn.inf)


def g13_ledge_wait(r, res, args) -> None:
    """GUIDED-13: from AREA04 sub 1 entry 1 to the ledge (x 502.5..530, z 168..195.5, y 55) at
    (x, z) (arg 'x,z,ticks'); stand there calm and log the gunners / leapers / bugs every 30 ticks."""
    x, z, n = (float(v) for v in (args.arg or '515,188,900').split(','))
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    rc.a04_go(r, [(545, 360), (545, 300), (552, 250), (552, 230), (552, 200), (540, 172), (520, 160),
                  (512, 166), (x, z)], tol=1.0, limit=400)
    res['at'] = where(r)
    hook = track(r, res, 'log', beh=(0x147390, 0x13D2D0, 0x12A5D0, 0x1C06E0), every=30)
    with r.calm():
        for _ in range(int(n)):
            r.step(1)
            hook()
    res['end'] = where(r)
    res['inf'] = r.monitor.read().inf


def g13_near(r, res, args) -> None:
    """GUIDED-13: the live pool nodes within R of (x, z) (arg 'x,z,R') and the actors."""
    x, z, rad = (float(v) for v in (args.arg or '480,300,80').split(','))
    rc.use_sixteenth_sampler(r)
    res['at'] = where(r)
    res['nodes'] = g13_nodes_at(r, x, z, rad)
    res['actors'] = [a for a in actors(r) if math.hypot(a['pos'][0] - x, a['pos'][2] - z) <= rad]


def g13_walk(r, res, args) -> None:
    """GUIDED-13: a walk through points (arg 'x,z;x,z;...') with the monitor on (rock, heal), each
    point's arrival or the blocking spot reported; then the actors within 120."""
    pts = [tuple(float(v) for v in p.split(',')) for p in args.arg.split(';')]
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['legs'] = []
    with r.guarded(allow={'rock', 'heal'}):
        for p in pts:
            how = rc.a04_go(r, [p], tol=1.5, limit=400)
            res['legs'].append((p, how, where(r)['pos']))
            if how != 'ok':
                break
    res['end'] = where(r)
    res['near'] = [a for a in actors(r) if a['d'] < 120]
    res['inf'] = r.monitor.read().inf


def g13_strip(r, res, args) -> None:
    """GUIDED-13 (B3 lead): from CP30 east off the arrival corridor, south over the east floor to the
    step x -25..-20, z -1675..-1645 (y -44) at the strip's south-east corner, a ledge grab from (-22.5,
    -1679) facing +z (scouts.climb_at), then north onto the strip (y -44)."""
    g13_walk(r, res, args)
    if res['legs'][-1][1] != 'ok':
        return
    res['climb'] = climb_at(r, -22.5, -1679.0, 0.0, push=30, presses=3)
    res['after'] = where(r)
    with r.guarded(allow={'rock', 'heal'}):
        res['north'] = rc.a04_go(r, [(-22.5, -1650), (-35, -1630)], tol=1.5, limit=300)
    res['end2'] = where(r)
    res['near2'] = [a for a in actors(r) if a['d'] < 60]


# ---- GUIDED-14: S26 (AREA00 sub 2, B3, the Section A boss) ----

G14_EAST = [(-40.0, -1311.0), (-26.0, -1311.0), (-5.0, -1335.0), (3.0, -1360.0), (6.0, -1420.0), (2.0, -1500.0),
            (-8.0, -1540.0), (-14.0, -1565.0)]


def g14_inv(r) -> dict:
    """The C64 item bytes that are not zero (item: count) and the counts from +0x40 on."""
    b = r.s.read(0x810C64, 0x60)
    return {hex(i): b[i] for i in range(0x60) if b[i]}


def g14_strip(r, res, args) -> None:
    """GUIDED-14 (B3): from CP30 the east floor south to (-14, -1565), a ledge grab onto the strip's east
    face (the 0x3 lip 1763, x -20, top -44; the 0x50 face under it never collides) from (-17.5, z)
    facing -x (arg 'z', default -1565); then the strip's pickups: recovery A g[5] (-39.9, -1606.3) and
    g[7] (-46.7, -1620.8)."""
    import segments
    z = float(args.arg or -1565)
    res['inv0'] = g14_inv(r)
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['legs'] = []
    with r.guarded(allow={'rock', 'heal'}):
        for p in G14_EAST + [(-14.0, z)]:
            how = rc.a04_go(r, [p], tol=1.5, limit=400)
            res['legs'].append((p, how, where(r)['pos']))
            if how != 'ok':
                break
    res['near'] = [a for a in actors(r) if a['d'] < 80]
    res['climb'] = climb_at(r, -17.5, z, -math.pi / 2, push=30, presses=3)
    res['after'] = where(r)
    if res['after']['pos'][1] < -46:
        return
    with r.guarded(allow={'rock', 'heal'}):
        res['to_g5'] = rc.a04_go(r, [(-35.0, z - 10), (-37.0, -1600.0)], tol=1.5, limit=300)
    res['g5'] = segments.take_item(r, -39.0, -1602.5, math.pi, 'recovery A g[5]')
    res['inv1'] = g14_inv(r)
    res['at_g5'] = where(r)
    with r.guarded(allow={'rock', 'heal'}):
        res['to_g7'] = rc.a04_go(r, [(-44.0, -1606.0), (-46.5, -1614.0)], tol=1.5, limit=300)
    res['g7'] = segments.take_item(r, -46.6, -1616.5, math.pi, 'g[7]')
    res['inv2'] = g14_inv(r)
    res['end'] = where(r)
    res['near2'] = [a for a in actors(r) if a['d'] < 100]
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)


BOSS_A = 0x14D260


def g14_boss(r) -> int | None:
    """The live pool node running 0014D260 (AREA00 sub 2's creature), or None."""
    from threats import POOL, STRIDE
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        if r.s.u32(node + 0x10) == BOSS_A and r.s.read(node, 4)[0]:
            return node
    return None


def g14_bstate(r, node) -> dict:
    """The creature's state / move / step, count +0x34, +0x3C, ctl+0x34 (distance), ctl+0x52, ctl+0x50,
    D_00810803, the player's position, health and infection."""
    import struct
    b = r.s.read(node, 0x40)
    c = r.s.read(node + 0x1F0, 0x60)
    sn = r.monitor.read()
    return dict(st=b[4], mv=b[5], sp=b[6], hp=struct.unpack_from('<h', b, 0x34)[0],
                f3c=round(struct.unpack_from('<f', b, 0x3C)[0], 1), dist=round(struct.unpack_from('<f', c, 0x34)[0], 1),
                c52=struct.unpack_from('<h', c, 0x52)[0], c50=struct.unpack_from('<h', c, 0x50)[0],
                f803=r.s.read(0x810800, 4)[3], pos=[round(v, 1) for v in sn.pos], php=sn.hp, inf=sn.inf,
                mag=sn.mag, res=sn.reserve, f=r.rows[-1]['f'], m=r.rows[-1]['m1F0'])


def g14_fight(r, res, args) -> None:
    """GUIDED-14: from g14_a's end (the intro script of [30] running): control, the creature's state;
    a walk to (arg 'x,z', default -70,-1530); then three shotgun shells (R1 + Square) and one rifle
    burst (R1 + Circle 60 ticks), the creature's count before / after each; a log every 10 ticks."""
    import segments
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    res['node'] = hex(node) if node else None
    log = res.setdefault('log', [])
    for _ in range(4000):
        r.step(1)
        if len(log) < 400 and r.rows[-1]['f'] % 20 == 0:
            log.append(g14_bstate(r, node))
        if rc.in_control(r.rows[-1]):
            break
    res['control'] = g14_bstate(r, node)
    x, z = (float(v) for v in (args.arg or '-70,-1530').split(','))
    with r.calm():
        for _ in range(400):
            r.stick_toward(x, z, 1.0)
            r.step(1)
            if r.rows[-1]['f'] % 10 == 0:
                log.append(g14_bstate(r, node))
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 2:
                break
        r.set_pad(0)
        r.step(4)
    res['at'] = g14_bstate(r, node)
    shots = res.setdefault('shots', [])
    import struct
    for kind in ('SQUARE', 'SQUARE', 'SQUARE', 'CIRCLE'):
        bx, _by, bz = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        p = r.rows[-1]['pos']
        with r.calm():
            rc.a13_face(r, math.atan2(bx - p[0], bz - p[2]), tol=0.15, limit=30)
            before = g14_bstate(r, node)
            r.set_pad(rc.PAD['R1'])
            r.step(30)
            n = 2 if kind == 'SQUARE' else 60
            r.set_pad(rc.PAD['R1'] | rc.PAD[kind])
            for _ in range(n):
                r.step(1)
                if r.rows[-1]['f'] % 10 == 0:
                    log.append(g14_bstate(r, node))
            r.set_pad(rc.PAD['R1'])
            for _ in range(30):
                r.step(1)
                if r.rows[-1]['f'] % 10 == 0:
                    log.append(g14_bstate(r, node))
            r.set_pad(0)
            r.step(4)
        shots.append((kind, before, g14_bstate(r, node), segments.shells(r)))
    res['end'] = g14_bstate(r, node)


def g14_bones(r, node) -> list:
    """(index, x, y, z) of the creature's bone records +0x110 + 4k (k < 40) that are pool / heap
    pointers, their +0xC0 row (the matrix +0x90's translation)."""
    import struct
    ptrs = struct.unpack('<40I', r.s.read(node + 0x110, 160))
    out = []
    for k, p in enumerate(ptrs):
        if 0x100000 <= p < 0x2000000 and p % 4 == 0:
            x, y, z = struct.unpack('<3f', r.s.read(p + 0xC0, 12))
            if all(abs(v) < 1e5 for v in (x, y, z)):
                out.append((k, round(x, 1), round(y, 1), round(z, 1)))
    return out


def g14_reach(r, res, args) -> None:
    """GUIDED-14: from g14_b's end: a walk to (arg 'x,z', default -62,-1680), then 1500 calm ticks;
    every 5 ticks the creature's move / step and its bone rows' farthest horizontal distance from
    its centre (per bone the maximum over the run), the player's hits."""
    import struct
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    x, z = (float(v) for v in (args.arg or '-62,-1680').split(','))
    with r.calm():
        for _ in range(500):
            r.stick_toward(x, z, 1.0)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 2:
                break
        r.set_pad(0)
    cx, _cy, cz = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
    res['centre'] = (round(cx, 1), round(cz, 1))
    res['at'] = g14_bstate(r, node)
    far, bymove, log = {}, {}, []
    with r.calm():
        for t in range(int(1500 / 5)):
            r.step(5)
            st = g14_bstate(r, node)
            bones = g14_bones(r, node)
            d = [(round(math.hypot(bx - cx, bz - cz), 1), k, (bx, by, bz)) for k, bx, by, bz in bones]
            for dd, k, pos in d:
                if dd > far.get(k, (0,))[0]:
                    far[k] = (dd, pos, st['mv'], st['sp'])
            key = f"{st['mv']}/{st['sp']}"
            m = max(d)[0] if d else 0
            bymove[key] = max(bymove.get(key, 0), m)
            if t % 6 == 0:
                log.append((st['f'], key, st['php'], st['dist'], m, r.s.read(node + 0x248, 4)[0]))
    res['far'] = {k: v for k, v in sorted(far.items())}
    res['bymove'] = bymove
    res['log'] = log
    res['end'] = g14_bstate(r, node)


def g14_shoot(r, res, args) -> None:
    """GUIDED-14: from a fight state: a calm walk to (x, z) (arg 'x,z,ticks,button', default
    -62,-1495,1500,CIRCLE), then R1 held; while the creature's tilt flag ctl+0x58 is set, the button
    pressed every 8 ticks; the creature's count, the player's health and rounds every 10 ticks."""
    import struct
    a = (args.arg or '-62,-1495,1500,CIRCLE').split(',')
    x, z, n, btn = float(a[0]), float(a[1]), int(a[2]), a[3]
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    with r.calm():
        for _ in range(500):
            r.stick_toward(x, z, 1.0)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 2:
                break
        r.set_pad(0)
        r.step(3)
        res['at'] = g14_bstate(r, node)
        bx, _by, bz = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        p = r.rows[-1]['pos']
        rc.a13_face(r, math.atan2(bx - p[0], bz - p[2]), tol=0.1, limit=40)
        log, fired = [], 0
        for t in range(n):
            open_ = r.s.read(node + 0x248, 4)[0]
            b = rc.PAD['R1']
            if open_ and t >= 30 and t % 8 < 2:
                b |= rc.PAD[btn]
                if t % 8 == 0:
                    fired += 1
            r.set_pad(b)
            r.step(1)
            if t % 10 == 0:
                st = g14_bstate(r, node)
                log.append((st['f'], f"{st['st']}/{st['mv']}/{st['sp']}", st['hp'], open_, st['php'], st['mag'],
                            st['res'], st['m'], st['pos'][0], st['pos'][2]))
                if st['php'] <= 0:
                    break
        r.set_pad(0)
    res['fired'] = fired
    res['log'] = log
    res['end'] = g14_bstate(r, node)


def g14_lock(r, res, args) -> None:
    """GUIDED-14: where the state stands, R1 held for N ticks (arg, default 240): the locks
    D_008106E0..E8 every 10 ticks with the behaviour of each locked node, the creature's tilt flag."""
    import struct
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    res['node'] = hex(node)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    log = []
    with r.calm():
        for t in range(int(args.arg or 240)):
            r.set_pad(rc.PAD['R1'])
            r.step(1)
            if t % 10 == 0:
                locks = struct.unpack('<3I', r.s.read(0x8106E0, 12))
                log.append((r.rows[-1]['f'], [hex(l) for l in locks],
                            [hex(r.s.u32(l + 0x10)) if 0x100000 < l < 0x2000000 else '-' for l in locks],
                            r.s.read(node + 0x248, 4)[0], r.s.read(node, 4).hex(), r.rows[-1]['m1F0']))
        r.set_pad(0)
    res['log'] = log
    res['end'] = g14_bstate(r, node)


def g14_marks(r) -> list:
    """The impact markers (0x18ABA0 nodes) in the pool: (node, +0xD, position)."""
    import struct
    from threats import POOL, STRIDE
    out = []
    for node in range(POOL, POOL + STRIDE * 256, STRIDE):
        if r.s.u32(node + 0x10) == 0x18ABA0 and r.s.read(node, 4)[0]:
            p = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
            out.append((hex(node), r.s.read(node + 0xC, 4)[1], [round(v, 1) for v in p]))
    return out


def g14_stripfight(r, res, args) -> None:
    """GUIDED-14: from g14_a's end (the intro script running): control; the arena floor to (-53, z),
    a ledge grab facing +x onto the strip (the 0x3 lip 1761, top -44), to (-47, z) facing the creature;
    then N ticks (arg 'z,ticks,button', default -1600,1200,CIRCLE): while the creature's tilt flag is
    set the button every 10 ticks; its count, the player and the impact markers logged."""
    import struct
    a = (args.arg or '-1600,1200,CIRCLE').split(',')
    z, n, btn = float(a[0]), int(a[1]), a[2]
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    res['control'] = g14_bstate(r, node)
    with r.calm():
        for _ in range(400):
            r.stick_toward(-54.0, z, 1.0)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] + 54.0, p[2] - z) < 2:
                break
        r.set_pad(0)
        res['walk'] = g14_bstate(r, node)
        res['climb'] = climb_at(r, -51.0, z, math.pi / 2, push=20, presses=3)
        res['after'] = g14_bstate(r, node)
        for _ in range(100):
            r.stick_toward(-46.0, z, 0.6)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] + 46.0, p[2] - z) < 1.5:
                break
        r.set_pad(0)
        r.step(3)
        bx, _by, bz = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        p = r.rows[-1]['pos']
        rc.a13_face(r, math.atan2(bx - p[0], bz - p[2]), tol=0.08, limit=40)
        res['ready'] = g14_bstate(r, node)
        log, marks = [], []
        for t in range(n):
            open_ = r.s.read(node + 0x248, 4)[0]
            b = rc.PAD['R1']
            if open_ and t >= 30 and t % 10 < 2:
                b |= rc.PAD[btn]
            r.set_pad(b)
            r.step(1)
            if t % 10 == 3 and open_ and t >= 30:
                marks.append((t, g14_marks(r)[-3:]))
            if t % 15 == 0:
                st = g14_bstate(r, node)
                log.append((st['f'], f"{st['st']}/{st['mv']}/{st['sp']}", st['hp'], open_, st['php'], st['mag'],
                            st['res'], st['m'], st['pos']))
                if st['php'] <= 0:
                    break
        r.set_pad(0)
    res['log'] = log
    res['marks'] = marks[:40]
    res['end'] = g14_bstate(r, node)


G14_EAST2 = [(-40.0, -1311.0), (-26.0, -1311.0), (-28.0, -1336.0), (-5.0, -1346.0), (3.0, -1365.0), (6.0, -1420.0),
             (2.0, -1500.0), (-8.0, -1540.0), (-14.0, -1565.0)]


def g14_onstrip(r, res, args) -> None:
    """GUIDED-14: CP30 -> the east floor (G14_EAST2: west of the arrival's pod) -> the ledge grab onto the
    strip at z -1565 -> recovery A g[5] -> (-46, -1567) facing -x; the quad 0x82B740 read (save the state)."""
    import struct
    import segments
    res['quad'] = [round(v, 1) for v in struct.unpack('<16f', r.s.read(0x82B740, 64))]
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['legs'] = []
    with r.guarded(allow={'rock', 'heal'}):
        for p in G14_EAST2:
            how = rc.a04_go(r, [p], tol=1.5, limit=400)
            res['legs'].append((p, how, where(r)['pos']))
            if how != 'ok':
                return
    res['climb'] = climb_at(r, -17.5, -1565.0, -math.pi / 2, push=30, presses=3)
    if r.rows[-1]['pos'][1] < -46:
        return
    with r.guarded(allow={'rock', 'heal'}):
        res['to_g5'] = rc.a04_go(r, [(-35.0, -1575.0), (-38.0, -1598.0)], tol=1.5, limit=300)
    res['g5'] = segments.take_item(r, -39.0, -1602.5, math.pi, 'recovery A g[5]')
    with r.guarded(allow={'rock', 'heal'}):
        res['to_w'] = rc.a04_go(r, [(-40.0, -1580.0), (-46.0, -1567.0)], tol=1.0, limit=300)
    with r.calm():
        rc.a13_face(r, -math.pi / 2, tol=0.05)
    res['end'] = where(r)
    res['f803'] = r.s.read(0x810800, 4)[3]
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)


def g14_jumpwest(r, res, args) -> None:
    """GUIDED-14: from g14_g's end (on the strip at (-44, -1566)): a running jump west over the 0x3
    curb x -49.1 (y -43..-39) from (-25, z) pressed at x <= px (arg 'z,px', default -1567,-41); then
    where the player lands, D_00810803 (the fight must not start: the quad is x -60..-48, z -1622..-1581)."""
    a = (args.arg or '-1567,-41').split(',')
    z, px = float(a[0]), float(a[1])
    rc.use_sixteenth_sampler(r)
    out = jump_dir(r, res, 'jw', -30.0, z, -math.pi / 2, lambda row: row['pos'][0] <= px, -120.0, z)
    res['f803'] = r.s.read(0x810800, 4)[3]
    node = g14_boss(r)
    res['boss'] = g14_bstate(r, node) if node else None
    res['near'] = [a for a in actors(r) if a['d'] < 60]


def g14_mix(r, res, args) -> None:
    """GUIDED-14: from g14_a's end: control, a calm walk to (x, z) (arg 'x,z', default -100,-1550), face
    the creature, R1; four shotgun shells while its tilt flag is set (one per open phase, 40 ticks
    apart), then 12 rifle rounds while it is clear; the count before / after each, per shot."""
    import struct
    x, z = (float(v) for v in (args.arg or '-100,-1550').split(','))
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    shots = []
    with r.calm():
        for _ in range(200):
            r.stick_toward(x, z, 1.0)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 2:
                break
        r.set_pad(0)
        r.step(2)
        bx, _by, bz = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
        p = r.rows[-1]['pos']
        rc.a13_face(r, math.atan2(bx - p[0], bz - p[2]), tol=0.1, limit=30)
        res['at'] = g14_bstate(r, node)
        r.set_pad(rc.PAD['R1'])
        r.step(25)
        plan = ['SQUARE'] * 4 + ['CIRCLE'] * 12
        k, t = 0, 0
        while k < len(plan) and t < 1500:
            t += 1
            open_ = r.s.read(node + 0x248, 4)[0]
            want_open = plan[k] == 'SQUARE'
            if bool(open_) == want_open:
                hp0 = struct.unpack('<h', r.s.read(node + 0x34, 4)[:2])[0]
                r.set_pad(rc.PAD['R1'] | rc.PAD[plan[k]])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                r.step(38 if want_open else 8)
                hp1 = struct.unpack('<h', r.s.read(node + 0x34, 4)[:2])[0]
                st = g14_bstate(r, node)
                shots.append((plan[k], open_, hp0, hp1, hp0 - hp1, st['php'], st['dist'], st['m']))
                k += 1
                if st['php'] <= 0:
                    break
            else:
                r.set_pad(rc.PAD['R1'])
                r.step(1)
        r.set_pad(0)
    res['shots'] = shots
    res['end'] = g14_bstate(r, node)


def g14_hullrecs(r, node) -> list:
    """The creature's hull chain (+0x58; 001A6440's record layout): per record the three mask bytes,
    the bone, the vertex count, the world centroid and the world plane normal (bone matrix +0x90)."""
    import struct
    h = r.s.u32(node + 0x58)
    n = r.s.u32(h)
    out, rec = [], h + 4
    mats = {}
    for _ in range(min(n, 200)):
        head = r.s.read(rec, 8)
        stride, vc = struct.unpack_from('<Hh', head, 4)
        bone = head[3]
        if bone not in mats:
            bp = r.s.u32(node + 0x110 + 4 * bone)
            mats[bone] = struct.unpack('<16f', r.s.read(bp + 0x90, 64))
        m = mats[bone]
        def tf(v, w):
            return [v[0] * m[0] + v[1] * m[4] + v[2] * m[8] + w * m[12],
                    v[0] * m[1] + v[1] * m[5] + v[2] * m[9] + w * m[13],
                    v[0] * m[2] + v[1] * m[6] + v[2] * m[10] + w * m[14]]
        if vc > 0:
            body = r.s.read(rec + 8, 16 + 12 * vc)
            nrm = tf(struct.unpack_from('<3f', body, 0), 0.0)
            vs = [tf(struct.unpack_from('<3f', body, 16 + 12 * k), 1.0) for k in range(vc)]
            c = [round(sum(v[i] for v in vs) / vc, 1) for i in range(3)]
            out.append((head[:3].hex(), bone, vc, c, [round(v, 2) for v in nrm]))
        else:
            out.append((head[:3].hex(), bone, vc, None, None))
        if not stride:
            break
        rec += stride
    return out


def g14_hull(r, res, args) -> None:
    """GUIDED-14: from g14_a's end: control, then the hull chain read once while the tilt flag is
    set and once while it is clear; the records whose second mask byte has 0x80 (the x5 class) in full,
    the rest as counts per mask."""
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    res['hdr'] = r.s.read(node + 0x5C, 4).hex()
    for want in (1, 0):
        for _ in range(400):
            if bool(r.s.read(node + 0x248, 4)[0]) == bool(want):
                break
            r.step(1)
        recs = g14_hullrecs(r, node)
        res[f'n{want}'] = len(recs)
        res[f'weak{want}'] = [x for x in recs if int(x[0][2:4], 16) & 0x80]
        cnt = {}
        for x in recs:
            cnt[(x[0], x[1])] = cnt.get((x[0], x[1]), 0) + 1
        res[f'masks{want}'] = {f'{k[0]}/b{k[1]}': v for k, v in sorted(cnt.items())}
        res[f'hdr{want}'] = r.s.read(node + 0x5C, 4).hex()


def g14_core(r, res, args) -> None:
    """GUIDED-14: from g14_a's end: control, a calm walk to (x, z) (arg 'x,z,n', default -115,-1640,16)
    beyond the lock radius, face the hull's x5 records (bone 28, about (-128, -53.3, -1578)), R1; n
    rifle rounds while the tilt flag is set; per round the count change, the lock D_008106E0 and the
    gun's muzzle (+0xA0) and direction (+0xC0)."""
    import struct
    a = (args.arg or '-115,-1640,16').split(',')
    x, z, n = float(a[0]), float(a[1]), int(a[2])
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    shots = []
    with r.calm():
        for _ in range(250):
            r.stick_toward(x, z, 1.0)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 2:
                break
        r.set_pad(0)
        r.step(2)
        p = r.rows[-1]['pos']
        rc.a13_face(r, math.atan2(-128.0 - p[0], -1578.0 - p[2]), tol=0.05, limit=30)
        res['at'] = g14_bstate(r, node)
        r.set_pad(rc.PAD['R1'])
        r.step(25)
        gun = r.s.u32(rc.PLAYER + 0x20)
        res['gun'] = hex(gun)
        t = 0
        while len(shots) < n and t < 1500:
            t += 1
            if r.s.read(node + 0x248, 4)[0]:
                hp0 = struct.unpack('<h', r.s.read(node + 0x34, 4)[:2])[0]
                lock = r.s.u32(0x8106E0)
                mz = [round(v, 2) for v in struct.unpack('<3f', r.s.read(gun + 0xA0, 12))]
                dr = [round(v, 3) for v in struct.unpack('<3f', r.s.read(gun + 0xC0, 12))]
                r.set_pad(rc.PAD['R1'] | rc.PAD['CIRCLE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                r.step(8)
                hp1 = struct.unpack('<h', r.s.read(node + 0x34, 4)[:2])[0]
                st = g14_bstate(r, node)
                shots.append((hp0 - hp1, hex(lock), mz, dr, st['dist'], st['php'], st['m'], f"{st['mv']}/{st['sp']}"))
                if st['php'] <= 0:
                    break
            else:
                r.set_pad(rc.PAD['R1'])
                r.step(1)
        r.set_pad(0)
    res['shots'] = shots
    res['end'] = g14_bstate(r, node)


def g14_corewatch(r, res, args) -> None:
    """GUIDED-14: from g14_a's end: control, N calm ticks (arg, default 900) where the script left the
    player; every 5 ticks the x5 records' centroid (bone 28) and the creature's move / step / tilt flag."""
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    log = []
    with r.calm():
        for t in range(int(args.arg or 900) // 5):
            r.step(5)
            recs = [x for x in g14_hullrecs(r, node) if x[0] == '008000']
            st = g14_bstate(r, node)
            log.append((st['f'], f"{st['mv']}/{st['sp']}", r.s.read(node + 0x248, 4)[0],
                        [x[3] for x in recs], st['php']))
            if st['php'] <= 0:
                break
    res['log'] = log


def g14_r2(r, res, args) -> None:
    """GUIDED-14: from g14_a's end: control where the script left the player, face the x5 records
    (bone 28), R2 (first person); the left stick (arg 'ly,target_dy,n', default 255,-0.16,8) pitches
    until the gun's direction y reaches target_dy; then n rifle rounds while the tilt flag is set; per
    round the count change, the lock, the gun's direction."""
    import struct
    a = (args.arg or '255,-0.16,8').split(',')
    ly, tdy, n = int(a[0]), float(a[1]), int(a[2])
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    for _ in range(3000):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    gun = r.s.u32(rc.PLAYER + 0x20)
    def gdir():
        return [round(v, 3) for v in struct.unpack('<3f', r.s.read(gun + 0xC0, 12))]
    shots, pitch = [], []
    with r.calm():
        p = r.rows[-1]['pos']
        rc.a13_face(r, math.atan2(-128.5 - p[0], -1579.0 - p[2]), tol=0.05, limit=30)
        r.set_pad(rc.PAD['R2'])
        r.step(25)
        res['r2'] = (gdir(), r.rows[-1]['m1F0'])
        for t in range(90):
            d = gdir()
            pitch.append((t, d, r.rows[-1]['m1F0']))
            if (ly > 127 and d[1] <= tdy) or (ly < 127 and d[1] >= tdy):
                break
            r.set_pad(rc.PAD['R2'], 0x7F, ly)
            r.step(1)
        r.set_pad(rc.PAD['R2'])
        r.step(3)
        res['pitched'] = gdir()
        t = 0
        while len(shots) < n and t < 1200:
            t += 1
            if r.s.read(node + 0x248, 4)[0]:
                hp0 = struct.unpack('<h', r.s.read(node + 0x34, 4)[:2])[0]
                d0 = gdir()
                r.set_pad(rc.PAD['R2'] | rc.PAD['CIRCLE'])
                r.step(2)
                r.set_pad(rc.PAD['R2'])
                r.step(8)
                hp1 = struct.unpack('<h', r.s.read(node + 0x34, 4)[:2])[0]
                st = g14_bstate(r, node)
                shots.append((hp0 - hp1, hex(r.s.u32(0x8106E0)), d0, st['php'], st['m'], st['mag']))
                if st['php'] <= 0:
                    break
            else:
                r.set_pad(rc.PAD['R2'])
                r.step(1)
        r.set_pad(0)
    res['pitch'] = pitch[::5] + pitch[-2:]
    res['shots'] = shots
    res['end'] = g14_bstate(r, node)


# ---- GUIDED-15: S26 (the Section A boss) ----

def g15_wait_control(r, node, limit=3000) -> int:
    n = 0
    for n in range(limit):
        if rc.in_control(r.rows[-1]):
            break
        r.step(1)
    return n


def g15_quad(r, res, args) -> None:
    """GUIDED-15: from g15_strip's end (the strip at (-44, -1566)): south along x -44 to z -1600, west into
    [30]'s quad (x -60..-48, z -1622..-1581); the trigger script; control (save the state)."""
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    res['start'] = g14_bstate(r, node)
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
        res['trig'] = g14_bstate(r, node)
        res['waited'] = g15_wait_control(r, node)
    res['control'] = g14_bstate(r, node)
    res['near'] = [a for a in actors(r) if a['d'] < 120]


def g15_weak(r, node):
    """The centroid of the creature's x5 hull records (bone 28, mask '008000') and their normals."""
    recs = [x for x in g14_hullrecs(r, node) if x[0] == '008000' and x[3]]
    if not recs:
        return None, []
    c = [sum(x[3][i] for x in recs) / len(recs) for i in range(3)]
    return c, [x[4] for x in recs]


def g15_gun(r):
    import struct
    gun = r.s.u32(rc.PLAYER + 0x20)
    return (struct.unpack('<3f', r.s.read(gun + 0xA0, 12)), struct.unpack('<3f', r.s.read(gun + 0xC0, 12)))


G15_PICK = {'mode': 'c'}


def g15_target(r, node):
    """The aim point: the x5 records' joint centroid (mode 'c') or the centroid of the one record whose
    normal faces the player most (mode 'f')."""
    recs = [x for x in g14_hullrecs(r, node) if x[0] == '008000' and x[3]]
    if G15_PICK['mode'] == 'c' or not recs:
        return [sum(x[3][i] for x in recs) / len(recs) for i in range(3)]
    p = r.rows[-1]['pos']
    def score(x):
        v = [p[0] - x[3][0], p[2] - x[3][2]]
        n = math.hypot(*v) or 1.0
        return (x[4][0] * v[0] + x[4][2] * v[1]) / n
    return list(max(recs, key=score)[3])


def g15_aim_err(r, node, tgt=None):
    """(yaw error, pitch error) from the gun's direction to the x5 records (or tgt)."""
    if tgt is None:
        tgt = g15_target(r, node)
    m, d = g15_gun(r)
    v = [tgt[i] - m[i] for i in range(3)]
    n = math.sqrt(sum(a * a for a in v)) or 1.0
    v = [a / n for a in v]
    ye = math.atan2(v[0], v[2]) - math.atan2(d[0], d[2])
    ye = (ye + math.pi) % (2 * math.pi) - math.pi
    return ye, v[1] - d[1], n


def g15_aim_step(r, node, buttons, ysign, gain=(600.0, 900.0), tgt=None):
    ye, pe, dist = g15_aim_err(r, node, tgt)
    lx = int(max(0, min(255, 0x80 + ysign * gain[0] * ye)))
    ly = int(max(0, min(255, 0x80 + gain[1] * pe)))
    if abs(lx - 0x80) < 6:
        lx = 0x7F
    if abs(ly - 0x80) < 6:
        ly = 0x7F
    r.set_pad(buttons, lx, ly)
    r.step(1)
    return ye, pe, dist


def g15_r2(r, res, args) -> None:
    """GUIDED-15: from g15_fight0 (control at (-94, -1543)): a calm walk to (x, z), R2, a closed-loop aim
    (left stick: lx yaws, ly 0xFF pitches up) at the x5 records' centroid (bone 28); while the tilt flag is
    set and ctl+0x52 is 0, the button (SQUARE shotgun / CIRCLE rifle); per shot the count change.
    arg 'x,z,button,n' (default -94,-1543,SQUARE,6)."""
    import struct
    a = (args.arg or '-94,-1543,SQUARE,6').split(',')
    x, z, btn, n = float(a[0]), float(a[1]), a[2], int(a[3])
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    g15_wait_control(r, node)
    c, nrm = g15_weak(r, node)
    res['weak'] = ([round(v, 1) for v in c], nrm)
    R2 = rc.PAD['R2']
    shots, log = [], []
    with r.calm():
        for _ in range(400):
            r.stick_toward(x, z, 1.0)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 1.5:
                break
        r.set_pad(0)
        r.step(2)
        p = r.rows[-1]['pos']
        rc.a13_face(r, math.atan2(c[0] - p[0], c[2] - p[1 + 1]), tol=0.05, limit=40)
        res['at'] = g14_bstate(r, node)
        r.set_pad(R2)
        r.step(25)
        e0 = g15_aim_err(r, node)
        r.set_pad(R2, 0xC0, 0x7F)
        r.step(6)
        e1 = g15_aim_err(r, node)
        ysign = -1 if (e1[0] - e0[0]) > 0 else 1
        res['yaw_probe'] = (round(e0[0], 3), round(e1[0], 3), ysign)
        t = 0
        last = -999
        while len(shots) < n and t < 3000:
            t += 1
            ye, pe, dist = g15_aim_step(r, node, R2, ysign)
            open_ = r.s.read(node + 0x248, 4)[0]
            c52 = struct.unpack_from('<h', r.s.read(node + 0x240, 4), 2)[0]
            if t % 20 == 0:
                st = g14_bstate(r, node)
                log.append((st['f'], f"{st['mv']}/{st['sp']}", open_, c52, round(ye, 3), round(pe, 3), st['hp'],
                            st['php'], st['m']))
                if st['php'] <= 0:
                    break
            if open_ and c52 == 0 and abs(ye) < 0.02 and abs(pe) < 0.02 and t - last > 40:
                hp0 = struct.unpack_from('<h', r.s.read(node + 0x34, 4), 0)[0]
                r.set_pad(R2 | rc.PAD[btn])
                r.step(2)
                for _ in range(10):
                    g15_aim_step(r, node, R2, ysign)
                hp1 = struct.unpack_from('<h', r.s.read(node + 0x34, 4), 0)[0]
                c52b = struct.unpack_from('<h', r.s.read(node + 0x240, 4), 2)[0]
                st = g14_bstate(r, node)
                shots.append((t, hp0 - hp1, c52b, round(ye, 3), round(pe, 3), round(dist, 1), st['php'],
                               st['m'], r.player_pools() if hasattr(r, 'player_pools') else None))
                last = t
        r.set_pad(0)
    res['shots'] = shots
    res['log'] = log
    res['end'] = g14_bstate(r, node)


def g15_pools(r) -> tuple:
    import struct
    return struct.unpack('<5H', r.s.read(0x810CA8, 12)[:10])


def g15_stick(r, res, args) -> None:
    """GUIDED-15: from g15_fight0: R2, then per deflection the gun's yaw / pitch change over 6 ticks of lx
    (then ly) at 0x80 +/- d (the R2 stick's dead zone and rates)."""
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    g15_wait_control(r, node)
    R2 = rc.PAD['R2']
    out = []
    def ang():
        _m, d = g15_gun(r)
        return math.atan2(d[0], d[2]), d[1]
    with r.calm():
        r.set_pad(R2)
        r.step(25)
        for axis in ('lx', 'ly'):
            for d in (0x10, 0x20, 0x28, 0x30, 0x40, 0x60, 0x7F, -0x30, -0x7F):
                a0 = ang()
                v = max(0, min(255, 0x80 + d))
                r.set_pad(R2, v if axis == 'lx' else 0x7F, v if axis == 'ly' else 0x7F)
                r.step(6)
                a1 = ang()
                r.set_pad(R2)
                r.step(3)
                a2 = ang()
                out.append((axis, d, round((a1[0] - a0[0]) / 6, 4), round((a1[1] - a0[1]) / 6, 4),
                            round(a2[0] - a1[0], 4), round(a2[1] - a1[1], 4)))
        r.set_pad(0)
    res['rates'] = out


def g15_band(e: float, sign: int) -> int:
    """A stick value for an aim error (the R2 dead zone is 0x30; the pad reaches the game 2 ticks late)."""
    a = abs(e)
    d = 0x7F if a > 0.12 else 0x60 if a > 0.045 else 0x44 if a > 0.008 else 0
    if not d:
        return 0x7F
    return max(0, min(255, 0x80 + (d if (e * sign) > 0 else -d)))


def g15_aim(r, node, buttons, tgt=None):
    """One tick of the R2 aim at the x5 records (lx > 0x80 turns the yaw down, ly > 0x80 pitches up)."""
    ye, pe, dist = g15_aim_err(r, node, tgt)
    r.set_pad(buttons, g15_band(ye, -1), g15_band(pe, 1))
    r.step(1)
    return ye, pe, dist


def g15_fight(r, res, args) -> None:
    """GUIDED-15: from g15_fight0: hold a stand point (x, z) (walk back after knockback), R2 with the banded
    aim at the x5 records; fire the button while the tilt flag is set, ctl+0x52 is 0 and the aim is within
    tol; per shot the count change. arg 'x,z,button,n,tol,ticks' (default -100,-1607,SQUARE,8,0.012,4000)."""
    import struct
    a = (args.arg or '-100,-1607,SQUARE,8,0.012,4000').split(',')
    x, z, btn, n, tol, ticks = float(a[0]), float(a[1]), a[2], int(a[3]), float(a[4]), int(a[5])
    G15_PICK['mode'] = a[6] if len(a) > 6 else 'c'
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    g15_wait_control(r, node)
    res['recs'] = [x for x in g14_hullrecs(r, node) if x[0] == '008000']
    res['pick'] = (G15_PICK['mode'], [round(v, 1) for v in g15_target(r, node)])
    R2 = rc.PAD['R2']
    shots, log, walks = [], [], 0
    def hp():
        return struct.unpack_from('<h', r.s.read(node + 0x34, 4), 0)[0]
    def c52():
        return struct.unpack_from('<h', r.s.read(node + 0x240, 4), 2)[0]
    t, last, inr2 = 0, -999, 0
    with r.calm():
        while len(shots) < n and t < ticks:
            p = r.rows[-1]['pos']
            if r.monitor.read().hp <= 0:
                break
            if math.hypot(p[0] - x, p[2] - z) > 6.0 and r.rows[-1]['m1F0'] in (0, 1, 2, 3, 4, 5, 6, 7, 0x32):
                walks += 1
                for _ in range(200):
                    q = r.rows[-1]['pos']
                    r.stick_toward(x, z, 1.0 if math.hypot(q[0] - x, q[2] - z) > 5 else 0.5)
                    r.step(1)
                    t += 1
                    q = r.rows[-1]['pos']
                    if math.hypot(q[0] - x, q[2] - z) < 1.5:
                        break
                r.set_pad(0)
                r.step(2)
                c, _ = g15_weak(r, node)
                q = r.rows[-1]['pos']
                rc.a13_face(r, math.atan2(c[0] - q[0], c[2] - q[2]), tol=0.05, limit=40)
                inr2 = 0
            if r.rows[-1]['m1F0'] != 0x32:
                inr2 = 0
            if inr2 < 25:
                r.set_pad(R2)
                r.step(1)
                t += 1
                inr2 += 1
                continue
            ye, pe, dist = g15_aim(r, node, R2)
            t += 1
            open_, k = r.s.read(node + 0x248, 4)[0], c52()
            if t % 25 == 0:
                st = g14_bstate(r, node)
                log.append((st['f'], f"{st['mv']}/{st['sp']}", open_, k, round(ye, 3), round(pe, 3), st['hp'],
                            st['php'], st['m'], st['pos'][0], st['pos'][2]))
                if st['php'] <= 0:
                    break
            if open_ and k == 0 and abs(ye) < tol and abs(pe) < tol and t - last > 30:
                h0, p0 = hp(), g15_pools(r)[0]
                tl = []
                def snap():
                    b = r.s.read(node + 0x34, 4)
                    c = r.s.read(node + 0x248, 8)
                    tl.append((c[0], c52(), struct.unpack_from('<h', b, 0)[0], struct.unpack_from('<h', b, 2)[0],
                               hex(c[5]), g15_pools(r)[0]))
                r.set_pad(R2 | rc.PAD[btn])
                r.step(1)
                snap()
                r.step(1)
                snap()
                for _ in range(10):
                    g15_aim(r, node, R2)
                    snap()
                res.setdefault('tl', []).append(tl)
                t += 12
                st = g14_bstate(r, node)
                shots.append((st['f'], h0 - hp(), c52(), round(ye, 3), round(pe, 3), round(dist, 1), p0 - g15_pools(r)[0],
                              st['mag'], st['php']))
                last = t
        r.set_pad(0)
    res['walks'] = walks
    res['shots'] = shots
    res['log'] = log
    res['end'] = g14_bstate(r, node)
    res['pools'] = g15_pools(r)


def g15_stand(r, res, args) -> None:
    """GUIDED-15: from g15_fight0: a walk to (x, z), then stand there N ticks (arg 'x,z,ticks', default
    -80,-1640,2000); every hit with the creature's move / step, its distance; the moves' timeline."""
    a = (args.arg or '-80,-1640,2000').split(',')
    x, z, n = float(a[0]), float(a[1]), int(a[2])
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    g15_wait_control(r, node)
    hits, moves = [], []
    with r.calm():
        for _ in range(300):
            r.stick_toward(x, z, 1.0)
            r.step(1)
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 1.5:
                break
        r.set_pad(0)
        res['at'] = g14_bstate(r, node)
        hp0, mv0 = r.monitor.read().hp, None
        for t in range(n):
            r.step(1)
            b = r.s.read(node + 4, 4)
            hp1 = r.monitor.read().hp
            if (b[1], b[2]) != mv0:
                mv0 = (b[1], b[2])
                moves.append((r.rows[-1]['f'], b[1], b[2]))
            if hp1 < hp0:
                st = g14_bstate(r, node)
                hits.append((st['f'], hp0 - hp1, f"{st['mv']}/{st['sp']}", st['dist'], st['pos'], st['m']))
            hp0 = hp1
            if hp1 <= 0:
                break
    res['hits'] = hits
    res['moves'] = moves
    res['end'] = g14_bstate(r, node)


def g15_refresh(r) -> None:
    """After a checkpoint restore: one fresh row (the controller reads rows[-1])."""
    r.rows.append(dict(r.now(), f=r.frame_index))


def g15_battle(r, plan=None, search: bool = False, x: float = -103.0, z: float = -1606.0, tol: float = 0.012,
               dmax: int = 12, ticks: int = 7000, gap: int = 50, heal_at: float = 35.0, out: dict | None = None,
               rifle: int = 0, inf_at: float = 88.0, stand=None, heal=None):
    """The Section A boss by R2 shotgun shells at bone 28's x5 quad (FULL_RUN_PLAN 22, 23). Stand at (x, z)
    (walk back after a knockback), R2, the banded aim (g15_aim) at the quad; an opportunity is a tick
    where the tilt flag is set, ctl+0x52 is 0, the aim is within tol and `gap` ticks passed since the
    last shell. At opportunity k the decision plan[k] is a delay d (fire after d more aimed ticks) or
    'S' (no shell; 15 ticks of cooldown). search=True finds each decision by checkpoints: the first d
    in 0..dmax whose shell lands a x5 hit (the count drops by 100 or more), else 'S'. Booster B at
    `heal_at`. Returns the decisions and the shots."""
    import struct
    out = {} if out is None else out
    node = g14_boss(r)
    g15_wait_control(r, node)
    R2, SQ = rc.PAD['R2'], rc.PAD['SQUARE']
    cli = r.s._client
    decisions, shots, log = [], [], []
    out.update(decisions=decisions, shots=shots, log=log, heals=[], melee=[])
    mon = r.monitor
    def msave():
        return (mon.tick, mon.last, dict(mon.near), dict(mon.cool))
    def mload(v):
        mon.tick, mon.last, mon.near, mon.cool = v[0], v[1], dict(v[2]), dict(v[3])
    def hp():
        return struct.unpack_from('<h', r.s.read(node + 0x34, 4), 0)[0]
    def c52():
        return struct.unpack_from('<h', r.s.read(node + 0x240, 4), 2)[0]
    st = dict(t=0, last=-999, inr2=0)
    tl = out.setdefault('tl', [])
    def aim():
        ye, pe, _d = g15_aim(r, node, R2)
        st['t'] += 1
        if st['t'] % 10 == 0 and out.get('want_tl'):
            b4 = r.s.read(node + 4, 4)
            tl.append((st['t'], f"{b4[1]}/{b4[2]}", r.s.read(node + 0x248, 4)[0], c52(), round(ye, 3), round(pe, 3)))
    def fire():
        r.set_pad(R2 | SQ)
        r.step(1)
        r.step(1)
        st['t'] += 2
        for _ in range(8):
            aim()
    def decide():
        cli.call('checkpoint_save', name='g15opp', timeout=60)
        ms = msave()
        t0, h0 = st['t'], hp()
        det = []
        out.setdefault('det', []).append((t0, det))
        found = 'S'
        for d in range(dmax + 1):
            cli.call('checkpoint_restore', name='g15opp', timeout=60)
            g15_refresh(r)
            mload(ms)
            st['t'] = t0
            for _ in range(d):
                aim()
            e0 = g15_aim_err(r, node)
            fire()
            det.append((d, h0 - hp(), struct.unpack_from('<h', r.s.read(node + 0x34, 4), 2)[0],
                        round(e0[0], 3), round(e0[1], 3), r.s.read(node + 0x248, 4)[0], c52()))
            if h0 - hp() >= 100:
                found = d
                break
        cli.call('checkpoint_restore', name='g15opp', timeout=60)
        g15_refresh(r)
        mload(ms)
        st['t'] = t0
        return found
    def to_free(limit=120):
        for _ in range(limit):
            if mon.free(mon.read()):
                return True
            r.set_pad(0)
            r.step(1)
            st['t'] += 1
        return False
    k = 0
    with r.calm():
        while st['t'] < ticks:
            sn = r.monitor.read()
            if sn.hp <= 0 or hp() <= 0:
                break
            m = r.rows[-1]['m1F0']
            bugs = [t_ for t_ in mon.threats(sn) if t_[2] in (0x12A5D0, 0x128C10) and t_[0] < 7.0]
            if bugs and m in (0, 0x32):
                if to_free():
                    f0 = r.rows[-1]['f']
                    mon.melee(r, bugs[0][1], bugs[0][2], bugs[0][4])
                    g15_refresh(r)
                    st['t'] += r.rows[-1]['f'] - f0 + 1
                    out['melee'].append((st['t'], bugs[0][1]))
                st['inr2'] = 0
                continue
            if stand is not None:
                x, z = stand(sn)
            want_heal = heal(sn) if heal is not None else (sn.hp <= heal_at or sn.inf >= inf_at)
            if want_heal and m in (0, 0x32) and r.s.read(0x810C80, 8)[6]:
                if to_free():
                    f0 = r.rows[-1]['f']
                    try:
                        hv = use_heal_b(r)
                    except Exception as exc:  # noqa: BLE001
                        hv = 'failed: ' + str(exc)[:120]
                    st['t'] += r.rows[-1]['f'] - f0
                    out['heals'].append((st['t'], hv))
                st['inr2'] = 0
                continue
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) > 6.0 and m in (0, 1, 2, 3, 4, 5, 6, 7, 0x32):
                for _ in range(200):
                    q = r.rows[-1]['pos']
                    r.stick_toward(x, z, 1.0 if math.hypot(q[0] - x, q[2] - z) > 5 else 0.5)
                    r.step(1)
                    st['t'] += 1
                    q = r.rows[-1]['pos']
                    if math.hypot(q[0] - x, q[2] - z) < 1.5:
                        break
                r.set_pad(0)
                r.step(2)
                st['t'] += 2
                c = g15_target(r, node)
                q = r.rows[-1]['pos']
                f0 = r.rows[-1]['f']
                rc.a13_face(r, math.atan2(c[0] - q[0], c[2] - q[2]), tol=0.05, limit=40)
                st['t'] += r.rows[-1]['f'] - f0
                st['inr2'] = 0
            if r.rows[-1]['m1F0'] != 0x32:
                st['inr2'] = 0
            if st['inr2'] < 25:
                r.set_pad(R2)
                r.step(1)
                st['t'] += 1
                st['inr2'] += 1
                continue
            ye, pe, _dist = g15_aim_err(r, node)
            open_, k52 = r.s.read(node + 0x248, 4)[0], c52()
            if open_ and k52 == 0 and abs(ye) < tol and abs(pe) < tol and st['t'] - st['last'] > gap:
                if search:
                    d = decide()
                else:
                    d = plan[k] if plan is not None and k < len(plan) else 0
                decisions.append(d)
                k += 1
                if d == 'S':
                    st['last'] = st['t'] - gap + 15
                    aim()
                    continue
                for _ in range(d):
                    aim()
                h0, s0 = hp(), g15_pools(r)[0]
                fire()
                shots.append((st['t'], h0 - hp(), s0 - g15_pools(r)[0], r.monitor.read().hp))
                st['last'] = st['t']
                continue
            if rifle and not open_ and k52 == 0 and abs(ye) < 0.03 and abs(pe) < 0.03 and \
                    st['t'] - st.get('rl', -999) >= rifle:
                st['rl'] = st['t']
                h0 = hp()
                r.set_pad(R2 | rc.PAD['CIRCLE'])
                r.step(1)
                st['t'] += 1
                out.setdefault('rifle', []).append((st['t'], r.monitor.read().mag, h0))
                continue
            aim()
            if st['t'] % 50 == 0:
                b = g14_bstate(r, node)
                log.append((st['t'], f"{b['mv']}/{b['sp']}", b['hp'], b['php'], b['m'], b['pos'][0], b['pos'][2]))
        r.set_pad(0)
    out.update(t=st['t'], boss_hp=hp(), end=g14_bstate(r, node))
    return out


def use_heal_b(r):
    import segments
    with r.calm():
        return segments.use_healing(r, 0x22)


def g15_search(r, res, args) -> None:
    """GUIDED-15: from g33's end (the fight's control): g15_battle with the checkpoint search; arg
    'x,z,dmax,ticks[,tol[,tl]]' (default -103,-1606,12,7000)."""
    a = (args.arg or '-103,-1606,12,7000').split(',')
    res['want_tl'] = len(a) > 5 and a[5] == 'tl'
    rc.use_sixteenth_sampler(r)
    g15_battle(r, search=True, x=float(a[0]), z=float(a[1]), dmax=int(a[2]), ticks=int(a[3]),
               tol=float(a[4]) if len(a) > 4 else 0.012, out=res, rifle=int(a[6]) if len(a) > 6 else 0)
    res['pools'] = g15_pools(r)


def g15_plan(r, res, args) -> None:
    """GUIDED-15: g15_battle replaying a decision list (arg 'x,z[,tol[,ticks]]|d0,d1,...', 'S' = no shell)."""
    pos, plan = (args.arg or '-103,-1606|').split('|')
    a = pos.split(',')
    plan = [p if p == 'S' else int(p) for p in plan.split(',') if p]
    rc.use_sixteenth_sampler(r)
    g15_battle(r, plan=plan, x=float(a[0]), z=float(a[1]), tol=float(a[2]) if len(a) > 2 else 0.012,
               ticks=int(a[3]) if len(a) > 3 else 7000, out=res)
    res['pools'] = g15_pools(r)


def g15_heal(r, res, args) -> None:
    """GUIDED-15: from g33's end: control, booster B through the status screen (does the menu open in the
    fight?)."""
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    g15_wait_control(r, node)
    res['at'] = where(r)
    try:
        res['heal'] = use_heal_b(r)
    except Exception as exc:  # noqa: BLE001
        res['heal_err'] = str(exc)[:300]
    res['end'] = where(r)
    res['rows'] = [(row['f'], row['m1F0'], row['ui'], row['spad']) for row in r.rows[-40::4]]


def g15_hold(r, res, args) -> None:
    """GUIDED-15: from g33's end: hold (x, z) for N ticks (walk back when 2.5 off; arg 'x,z,ticks', default
    -117,-1592,2000); the hits with move / step / ctl+0x34 / byte 0x8104E4; infection; the moves."""
    a = (args.arg or '-117,-1592,2000').split(',')
    x, z, n = float(a[0]), float(a[1]), int(a[2])
    rc.use_sixteenth_sampler(r)
    node = g14_boss(r)
    g15_wait_control(r, node)
    hits, moves, infs = [], [], []
    with r.calm():
        sn0 = r.monitor.read()
        hp0, inf0, mv0 = sn0.hp, sn0.inf, None
        for t in range(n):
            p = r.rows[-1]['pos']
            off = math.hypot(p[0] - x, p[2] - z)
            if off > 2.5 and r.rows[-1]['m1F0'] in (0, 1, 2, 3, 4, 5, 6, 7):
                r.stick_toward(x, z, 1.0 if off > 5 else 0.5)
            else:
                r.set_pad(0)
            r.step(1)
            b = r.s.read(node + 4, 4)
            sn = r.monitor.read()
            if (b[1], b[2]) != mv0:
                mv0 = (b[1], b[2])
                st = g14_bstate(r, node)
                moves.append((r.rows[-1]['f'], b[1], b[2], st['dist'], r.s.read(0x8104E4, 4)[0]))
            if sn.hp < hp0:
                st = g14_bstate(r, node)
                hits.append((st['f'], round(hp0 - sn.hp, 1), f"{st['mv']}/{st['sp']}", st['dist'], st['pos'], st['m']))
            if sn.inf > inf0 + 0.5:
                infs.append((r.rows[-1]['f'], round(sn.inf, 1), b[1]))
            hp0, inf0 = sn.hp, sn.inf
            if sn.hp <= 0:
                break
    res['hits'] = hits
    res['moves'] = moves
    res['infs'] = infs[:30]
    res['end'] = g14_bstate(r, node)


def g15_post(r, res, args) -> None:
    """GUIDED-15: from g34's end (the boss dead): the arena's north-west corner, the corridor, the reader
    [19] from (-178.5, -1499.1) facing -x (k00_beat_reader's Use), then the slider [20] and item 0x26 g[3]
    (-214.3, -48.9, -1477.9); the actors near each step."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['start'] = where(r)
    res['near0'] = [a for a in actors(r) if a['d'] < 90]
    with r.guarded(allow={'rock', 'melee'}):
        res['to_reader'] = rc.a04_go(r, [(-95.0, -1530.0), (-110.0, -1508.0), (-132.0, -1507.0), (-150.0, -1505.0), (-174.0, -1499.0)],
                                     tol=2.0, limit=400)
    res['at_reader'] = where(r)
    if res['to_reader'] != 'ok':
        return
    with r.calm():
        rc.l18_use(r, -178.5, -1499.1, -math.pi / 2, lambda row: row["spad"][2:4] != "00")
        r.until(lambda row: rc.l18_lock(row, 1) & 0x10, 1500)
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 5)
    res['lock'] = r.s.read(0x810840, 4).hex()
    res['after_reader'] = where(r)
    res['bugs'] = g15_bugs(r, 500)
    with r.calm():
        rc.l18_use(r, -181.5, -1492.2, -math.pi / 2, lambda row: row["spad"][2:4] != "00")
        rc.a19c_until_control(r, 3000)
        rc.a13_settle(r, 5)
    res['after_slider'] = where(r)
    with r.guarded(allow={'rock', 'melee'}):
        res['to_room'] = rc.a04_go(r, [(-192.0, -1492.0), (-205.0, -1485.0), (-212.0, -1481.0)], tol=1.5, limit=400)
    res['in_room'] = where(r)
    res['near1'] = [a for a in actors(r) if a['d'] < 60]
    res['g3'] = segments.take_item(r, -213.5, -1480.5, math.pi, 'item 0x26 g[3]')
    res['inv'] = g14_inv(r)
    res['end'] = where(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)


def g15_bugs(r, limit: int = 500, near: float = 60.0) -> list:
    """While a live bug (0012A5D0) is within `near`: the monitor's melee (guarded) and, inside 22, the
    shotgun (segments.shotgun_near, keep 6); up to `limit` ticks. Returns what was done."""
    import segments
    done = []
    for _ in range(limit):
        sn = r.monitor.read()
        bugs = sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_) for s_, b, hp, p in sn.actors
                      if b == 0x12A5D0 and hp > 0 and abs(p[1] - sn.pos[1]) < 8)
        if not bugs or bugs[0][0] > near:
            break
        if bugs[0][0] < 22:
            done.append(('shells', r.rows[-1]['f'], segments.shotgun_near(r, {0x12A5D0}, radius=22.0, keep=6, per=2)))
            continue
        with r.guarded(allow={'rock', 'melee'}):
            r.set_pad(0)
            r.step(1)
    return done


def g15_item(r, res, args) -> None:
    """GUIDED-15: take_item at (x, z) facing yaw (arg 'x,z,yaw'); the inventory before / after."""
    import segments
    x, z, yaw = (float(v) for v in args.arg.split(','))
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['inv0'] = g14_inv(r)
    try:
        res['ok'] = segments.take_item(r, x, z, yaw, 'item')
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:200]
    res['inv1'] = g14_inv(r)
    res['end'] = where(r)


def g15_counter(r, res, args) -> None:
    """GUIDED-15: in the room behind the slider [20]: a ledge climb onto the counter (x -226..-212, z
    -1481..-1474, top -49) from (-216, -1484) facing +z, then item 0x26 g[3] (-214.3, -48.9, -1477.9)."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    with r.calm():
        res['climb'] = climb_at(r, -216.0, -1484.0, 0.0, push=20, presses=3)
    res['top'] = where(r)
    try:
        res['ok'] = segments.take_item(r, -216.5, -1478.0, math.pi / 2, 'item 0x26 g[3]')
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:200]
    res['has26'] = r.s.read(0x810C64, 0x40)[0x26]
    res['end'] = where(r)


# ---- GUIDED-16: S26 (4), [23]'s bugs and the train panel [28] (FULL_RUN_PLAN 24) ----

def g16_pool(r, radius: float = 250.0) -> list:
    """Every live pool record (any behaviour) within `radius` of the player: the behaviour, hp, position,
    the state bytes +0 / +4 / +5 / +0xD, +0x28 (the bug's hold timer) and sub+0xE0 (0012A5D0: respawn in
    place when set)."""
    import struct
    sn = r.monitor.read()
    out = []
    for i in range(0x100):
        b = r.s.read(0x7A5640 + i * 0x2F0, 0x2F0)
        if not b[0]:
            continue
        beh = struct.unpack_from('<I', b, 0x10)[0]
        x, y, z = struct.unpack_from('<3f', b, 0xB0)
        d = math.hypot(x - sn.pos[0], z - sn.pos[2])
        if d > radius:
            continue
        out.append(dict(slot=i, beh=hex(beh), hp=struct.unpack_from('<h', b, 0x34)[0], pos=[round(x, 1), round(y, 1), round(z, 1)],
                        d=round(d, 1), st=[b[0], b[4], b[5], b[0xD]], t28=struct.unpack_from('<h', b, 0x28)[0],
                        e0=b[0x1F0 + 0xE0], b9a=b[0x9A]))
    return sorted(out, key=lambda a: a['d'])


def g16_survey(r, res, args) -> None:
    """GUIDED-16: from g35's end: the pool near the player, then N idle ticks (monitor calm) and again."""
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['at0'] = where(r)
    res['pool0'] = g16_pool(r)
    res['spad31f4'] = r.s.read(0x700031F4, 4).hex()
    with r.calm():
        r.set_pad(0)
        r.idle(int(args.arg or 300))
    res['at1'] = where(r)
    res['pool1'] = g16_pool(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)
    res['cap'] = r.s.read(0x810704, 4).hex()


def g16_bugs_live(r) -> list:
    """(distance, slot, hp, pos, address) of the live bugs (0012A5D0), nearest first."""
    sn = r.monitor.read()
    return sorted((math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]), s_, hp, p, 0x7A5640 + s_ * 0x2F0)
                  for s_, b, hp, p in sn.actors if b == 0x12A5D0 and hp > 0)


def g16_r1(r, res, args) -> None:
    """GUIDED-16: R1 held from the start (the stance and the lock); each tick the lock D_008106E0; when it
    holds a bug within `reach` (arg 'reach,ticks[,weapon]', weapon 'sq' the shotgun or 'ci' the rifle) and
    the stance is 30 ticks old, fire (2 ticks) and hold 30; log the shot and the bug's hp after."""
    import struct
    a = (args.arg or '16,900,sq').split(',')
    reach, ticks, weapon = float(a[0]), int(a[1]), a[2] if len(a) > 2 else 'sq'
    fire = rc.PAD['SQUARE'] if weapon == 'sq' else rc.PAD['CIRCLE']
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['at0'] = where(r)
    log, shots = [], []
    held, t = 0, 0
    with r.calm():
        while t < ticks:
            row = r.rows[-1]
            if row['m1F0'] in rc.A19D_GRABS:
                rc.a19d_rock(r, 200)
                held = 0
                t += 1
                log.append((r.rows[-1]['f'], 'rock'))
                continue
            r.set_pad(rc.PAD['R1'])
            r.step(1)
            t += 1
            held = held + 1 if r.rows[-1]['m1F0'] in (0, 0x32, 0x31, 0x33) else 0
            lock = struct.unpack('<I', r.s.read(0x8106E0, 4))[0]
            bugs = g16_bugs_live(r)
            byaddr = {b[4]: b for b in bugs}
            if t % 10 == 0:
                sn = r.monitor.read()
                log.append((r.rows[-1]['f'], r.rows[-1]['m1F0'], hex(lock), round(sn.hp), round(sn.inf),
                            [(b[1], round(b[0], 1), round(b[3][1], 1)) for b in bugs[:3]]))
            if held >= 30 and lock in byaddr and byaddr[lock][0] < reach:
                b = byaddr[lock]
                r.set_pad(rc.PAD['R1'] | fire)
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                r.step(6)
                after = {x[1]: x[2] for x in g16_bugs_live(r)}
                shots.append((r.rows[-1]['f'], b[1], round(b[0], 1), round(b[3][1] - r.rows[-1]['pos'][1], 1),
                              b[2], after.get(b[1], 0)))
                r.step(24 if weapon == 'sq' else 6)
                t += 32
        r.set_pad(0)
    res['shots'] = shots
    res['log'] = log
    res['end'] = where(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)
    res['pools'] = g15_pools(r)


G16_HIT = (0x3E, 0x3B, 0x3C, 0x3D)


def g16_go(r, inf0: float) -> str:
    """GUIDED-16 phase B: from the east floor by the strip's foot to [28]'s Use point on [23] (k01_beat_slab's
    line through the opening at x 21.5, the ledge climb facing +x from (26, -1630), k01_beat_item26's Use point
    (33.9, -1630.4) facing 1.92) and START: 'ok' when the status hub is open with no hit taken, else why."""
    mon = r.monitor

    def hit(row):
        return row['m1F0'] in G16_HIT or mon.read().inf > inf0 + 0.01

    with r.calm():
        how = rc.a04_go(r, [(0.0, -1612.0), (12.0, -1624.0), (20.0, -1629.0), (25.5, -1630.0)], tol=1.2, limit=200,
                        until=hit)
        if how != 'ok':
            return 'walk ' + how
        if r.rows[-1]['pos'][1] < -57:
            rc.a13_face(r, math.pi / 2, tol=0.08)
            if hit(r.rows[-1]):
                return 'hit at the face'
            for _ in range(4):
                r.press('CROSS', 2)
                for _ in range(30):
                    r.step(1)
                    if r.rows[-1]['m1F0'] in (8, 0x10) or hit(r.rows[-1]):
                        break
                if r.rows[-1]['m1F0'] in (8, 0x10) or hit(r.rows[-1]):
                    break
            if hit(r.rows[-1]):
                return 'hit at the climb'
            for _ in range(300):
                r.step(1)
                if r.rows[-1]['m1F0'] not in (8, 0x10, 0x11) or hit(r.rows[-1]):
                    break
            if hit(r.rows[-1]):
                return 'hit in the climb'
            if r.rows[-1]['pos'][1] < -57:
                return 'no climb: ' + rc.summary(r.rows[-1])
        how = rc.a04_go(r, [(33.9, -1630.4)], tol=1.0, limit=120, until=hit)
        if how != 'ok':
            return 'top ' + how
        for _ in range(30):
            row = r.rows[-1]
            diff = (1.92 - row['yaw'] + math.pi) % (2 * math.pi) - math.pi
            if abs(diff) <= 0.08 or hit(row):
                break
            px, _py, pz = row['pos']
            r.stick_toward(px + 100 * math.sin(1.92), pz + 100 * math.cos(1.92), 0.6)
            r.step(1)
        r.set_pad(0)
        r.step(2)
        if hit(r.rows[-1]):
            return 'hit at the Use point'
        for _ in range(4):
            r.press('START', 2)
            for _ in range(40):
                r.step(1)
                if r.rows[-1]['t130'][2:6] == '0101' or hit(r.rows[-1]):
                    break
            if r.rows[-1]['t130'][2:6] == '0101' or hit(r.rows[-1]):
                break
        if hit(r.rows[-1]):
            return 'hit at START'
        if r.rows[-1]['t130'][2:6] != '0101':
            return 'no status hub'
    return 'ok'


def g16_fight(r, plan=None, search: bool = False, reach: float = 22.0, near: float = 60.0, ticks: int = 1500,
              dmax: int = 8, hold: int = 30, skip: int = 6, out: dict | None = None, quiet: int = 120,
              backtrack: int = 3, go_every: int = 0, go_plan=None):
    """GUIDED-16: [23]'s bugs (0012A5D0, 15 HP) by R1 shotgun shells (FULL_RUN_PLAN 24). Each tick: the
    nearest live bug within `near` is the target; when the player does not face it (error > 0.35) R1 is
    released and the stick turns toward it; else R1 is held (the stance and the lock D_008106E0). An
    opportunity is a tick where the stance is `hold` ticks old and the lock is a live bug within `reach`:
    decision plan[k] is a delay d (Square after d more ticks) or 'S' (wait `skip` ticks). search=True finds
    each decision with fork checkpoints: the first d in 0, 1, .., dmax whose shell kills the bug with no
    hit taken in the 12 ticks after, else 'S'; a hit taken later backtracks up to `backtrack` decisions
    (the decision is banned and the next candidate tried). Ends when no bug is within `near` for `quiet`
    ticks or after `ticks`. Returns the decisions, the shots and the hits."""
    import struct
    out = {} if out is None else out
    R1, SQ = rc.PAD['R1'], rc.PAD['SQUARE']
    cli = r.s._client
    mon = r.monitor
    decisions, shots, hits = [], [], []
    out.update(decisions=decisions, shots=shots, hits=hits, backtracks=0)
    st = dict(t=0, held=0, calm=0, inf=mon.read().inf)
    cps = []          # (k, name, saved st, monitor state, rows len, tried set)

    def msave():
        return (mon.tick, mon.last, dict(mon.near), dict(mon.cool))

    def mload(v):
        mon.tick, mon.last, mon.near, mon.cool = v[0], v[1], dict(v[2]), dict(v[3])

    def lock():
        return struct.unpack('<I', r.s.read(0x8106E0, 4))[0]

    def hit_now():
        sn = mon.read()
        return sn.inf > st['inf'] + 0.01 or r.rows[-1]['m1F0'] in G16_HIT

    def tick(pad):
        r.set_pad(pad)
        r.step(1)
        st['t'] += 1
        st['held'] = st['held'] + 1 if (pad & R1) and r.rows[-1]['m1F0'] in (0x31, 0x32, 0x33) else 0

    def shell(d, slot):
        for _ in range(d):
            tick(R1)
        tick(R1 | SQ)
        tick(R1 | SQ)
        for _ in range(6):
            tick(R1)
        a = next((b for b in g16_bugs_live(r) if b[1] == slot), None)
        return a is None

    def try_d(d, slot):
        ok = shell(d, slot)
        for _ in range(12):
            if hit_now():
                return False
            tick(R1)
        return ok and not hit_now()

    k = 0
    with r.calm():
        while st['t'] < ticks:
            if hit_now():
                hits.append((st['t'], r.rows[-1]['f'], round(mon.read().inf), r.rows[-1]['m1F0']))
                if search and cps and out['backtracks'] < 40:
                    # back to the last decision whose candidates are not exhausted
                    while cps:
                        ck, name, sst, ms, nrows, tried = cps[-1]
                        if len(tried) < dmax + 2:
                            break
                        cps.pop()
                    if cps and len(cps) and (k - cps[-1][0]) <= backtrack:
                        ck, name, sst, ms, nrows, tried = cps[-1]
                        cli.call('checkpoint_restore', name=name, timeout=60)
                        del r.rows[nrows:]
                        g15_refresh(r)
                        mload(ms)
                        st.update(sst)
                        del decisions[ck:]
                        del shots[len([s for s in shots if s[0] < sst['t']]):]
                        k = ck
                        out['backtracks'] += 1
                        cps[-1] = (ck, name, sst, ms, nrows, tried)
                        st['retry'] = tried
                        continue
                st['inf'] = mon.read().inf
                if r.rows[-1]['m1F0'] in G16_HIT:
                    rc.a19d_rock(r, 200) if r.rows[-1]['m1F0'] in rc.A19D_GRABS else tick(0)
                    st['held'] = 0
                    continue
            if go_plan is not None and st['t'] >= go_plan:
                out['go'] = (st['t'], g16_go(r, st['inf']))
                break
            if search and go_every and st['t'] and st['t'] % go_every == 0 and st['t'] != st.get('go_tried'):
                st['go_tried'] = st['t']
                cli.call('checkpoint_save', name='g16go', timeout=60)
                gs, gm, gn = dict(st), msave(), len(r.rows)
                how = g16_go(r, st['inf'])
                out.setdefault('go_tries', []).append((st['t'], how))
                if how == 'ok':
                    out['go'] = (st['t'], how)
                    break
                cli.call('checkpoint_restore', name='g16go', timeout=60)
                del r.rows[gn:]
                g15_refresh(r)
                mload(gm)
                st.clear()
                st.update(gs)
            bugs = [b for b in g16_bugs_live(r) if b[0] < near]
            if not bugs:
                st['calm'] += 1
                tick(0)
                if st['calm'] >= quiet:
                    break
                continue
            st['calm'] = 0
            d0, slot, bhp, bp, addr = bugs[0]
            row = r.rows[-1]
            want = math.atan2(bp[0] - row['pos'][0], bp[2] - row['pos'][2])
            err = abs((want - row['yaw'] + math.pi) % (2 * math.pi) - math.pi)
            lk = lock()
            locked = next((b for b in bugs if b[4] == lk), None)
            if locked is None and err > 0.35 and row['m1F0'] in (0, 1, 2, 0x31, 0x32, 0x33):
                px, _py, pz = row['pos']
                r.stick_toward(px + 100 * math.sin(want), pz + 100 * math.cos(want), 0.6)
                r.step(1)
                st['t'] += 1
                st['held'] = 0
                continue
            if locked is not None and locked[0] < reach and st['held'] >= hold:
                lslot = locked[1]
                if search:
                    name = f'g16d{k % 8}'
                    tried = st.pop('retry', None)
                    fresh = tried is None
                    if fresh:
                        tried = set()
                        cli.call('checkpoint_save', name=name, timeout=60)
                        sst = dict(st)
                        cps.append((k, name, sst, msave(), len(r.rows), tried))
                        cps[:] = cps[-8:]
                    else:
                        ck, name, sst, ms, nrows, _t = cps[-1]
                    found = 'S'
                    for d in range(dmax + 1):
                        if d in tried:
                            continue
                        ok = try_d(d, lslot)
                        ck, name, sst, ms, nrows, _t = cps[-1]
                        cli.call('checkpoint_restore', name=name, timeout=60)
                        del r.rows[nrows:]
                        g15_refresh(r)
                        mload(ms)
                        st.update(sst)
                        if ok:
                            found = d
                            break
                        tried.add(d)
                    if found == 'S':
                        tried.add('S')
                    else:
                        tried.add(found)
                    d = found
                else:
                    d = plan[k] if plan is not None and k < len(plan) else 0
                decisions.append(d)
                k += 1
                if d == 'S':
                    for _ in range(skip):
                        tick(R1)
                    continue
                f0 = r.rows[-1]['f']
                killed = shell(d, lslot)
                shots.append((st['t'], f0, lslot, round(locked[0], 1), d, killed))
                for _ in range(20):
                    tick(R1)
                continue
            tick(R1)
        r.set_pad(0)
    sn = mon.read()
    out.update(t=st['t'], hp=sn.hp, inf=sn.inf, left=[(b[1], round(b[0], 1)) for b in g16_bugs_live(r)])
    return out


def g16_search(r, res, args) -> None:
    """GUIDED-16: from g35's end: g16_fight with the checkpoint search (arg 'ticks,reach,dmax')."""
    a = (args.arg or '1500,22,8').split(',')
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['at0'] = where(r)
    g16_fight(r, search=True, ticks=int(a[0]), reach=float(a[1]), dmax=int(a[2]), out=res,
              go_every=int(a[3]) if len(a) > 3 else 0)
    res['end'] = where(r)
    res['status'] = r.rows[-1]['t130'][:12]
    res['pools'] = g15_pools(r)


G16_IN, G16_OUT = (-117.0, -1592.0), (-103.0, -1606.0)


def g16_boss_rules(post_hp: float = 101.0, pre_hp: float = 45.0):
    """GUIDED-16: the Section A boss with the infection budget (FULL_RUN_PLAN 24). Inside 25 of the
    creature it only gasses (+16 infection a cycle), outside it lashes (15..25 health): stand inside
    (G16_IN, 17.8 from its centre: x5 shells 210) while infection is 83 or less (one more gas stays under
    the latch at 100), else outside (G16_OUT, about 37: 175); booster B (100 / 0) when health is
    `pre_hp` or less with infection 84 or more, or at 30. After the booster (none held) stand outside
    while health is above `post_hp` (trades health for infection)."""
    state = {}

    def booster_held(sn):
        return state.get('b', True)

    def stand(sn):
        if sn.inf > 83.0:
            return G16_OUT
        if not state.get('b', True) and sn.hp > post_hp:
            return G16_OUT
        return G16_IN

    def heal(sn):
        return (sn.inf >= 84.0 and sn.hp <= pre_hp) or sn.hp <= 30.0

    return state, stand, heal


def g16_boss(r, res, args) -> None:
    """GUIDED-16: from g33's end (the fight's control): g15_battle with g16_boss_rules and the checkpoint
    search (arg 'post_hp,pre_hp,dmax,ticks'), or a plan (arg '...|d0,d1,..')."""
    a, _, plan = (args.arg or '101,45,12,8000').partition('|')
    a = a.split(',')
    plan = [p if p == 'S' else int(p) for p in plan.split(',') if p] if plan else None
    rc.use_sixteenth_sampler(r)
    state, stand, heal = g16_boss_rules(float(a[0]), float(a[1]))
    real = heal

    def heal2(sn):
        state['b'] = bool(r.s.read(0x810C80, 8)[6])
        return real(sn)
    g15_battle(r, plan=plan, search=plan is None, dmax=int(a[2]), ticks=int(a[3]), tol=0.05, out=res,
               stand=stand, heal=heal2)
    res['pools'] = g15_pools(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)


def g16_event26(r, res=None, args=None) -> None:
    """GUIDED-16: with the status hub open on [23] at [28]'s Use point: ITEM, EVENT, item 0x26 (the list's
    second entry), Cross, Left, Cross (k01_beat_item26's page sequence): script 0x82D070, AREA14 entry 0."""
    rc.a15b_status_pick(r, 0x00, 0x7F)            # hub hover 4: ITEM
    rc.a15b_status_pick(r, 0x00, 0x00)            # ITEM hover 4: EVENT
    for _ in range(6):
        if r.rows[-1]["t130"][0x17 * 2:0x17 * 2 + 2] == "01":
            break
        r.press("DOWN", 2)
        r.step(20)
    r.press("CROSS", 2)
    r.until(lambda row: row["ui"][10:12] == "04", 200)
    r.step(30)
    r.press("LEFT", 2)
    r.step(20)
    r.press("CROSS", 2)
    r.until(lambda row: row["area4"][:2] == "0e", 6000)
    rc.a19c_until_control(r, 6000)
    rc.a13_settle(r, 10)


def g16_menu(r, res, args) -> None:
    """GUIDED-16 scout: from g16_s3's end (the hub open at [28]'s Use point): g16_event26; the actors near
    on the way."""
    rc.use_sixteenth_sampler(r)
    res['t130'] = r.rows[-1]['t130'][:60]
    try:
        g16_event26(r)
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:300]
    res['end'] = where(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)
    res['inv26'] = r.s.read(0x810C64, 0x40)[0x26]


def g16_area(r, res, args) -> None:
    """GUIDED-16: every live pool record (radius 3000) where the state stands, with the player."""
    rc.use_sixteenth_sampler(r)
    res['at0'] = where(r)
    res['pool'] = g16_pool(r, 3000.0)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)


def g16_run(r, res, args) -> None:
    """GUIDED-16: named segment beats (arg 'a,b,..[|guard1,guard2]') with the monitor; the hits taken."""
    import segments
    names, _, guard = (args.arg or '').partition('|')

    class _Seg:
        attempt = 0
    res['at0'] = where(r)
    try:
        segments.beats(tuple(names.split(',')), guard=set(guard.split(',')) if guard else {'rock'})(_Seg, r, {'target': ''})
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:400]
    res['end'] = where(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)
    res['hits'] = [e for e in r.monitor.events if e['kind'] in ('hit', 'infected')][:20]
    res['near'] = [e for e in r.monitor.events if e['kind'] == 'near'][:20]


# ---- GUIDED-17: S27 (2), dog tag 2 (FULL_RUN_PLAN 25) ----

def g17_tagrec(r) -> dict:
    """The dog tag 2 record (0015AFA0 near (349.5, 431.9, 1283.6)) and 00183EF0's archetype 3/4 terms
    against the player as it stands: +2, +3, +8, +0xB, +0xD, the tuning record at +0x30, the XZ distance,
    dy, the facing term (sub 1: the item's front; else the bearing, auto-pass within 7)."""
    import struct
    sn = r.monitor.read()
    for i in range(0x100):
        a = 0x7A5640 + i * 0x2F0
        b = r.s.read(a, 0x2F0)
        if not b[0] or struct.unpack_from('<I', b, 0x10)[0] not in (0x15AFA0, 0x15B030, 0x219550):
            continue
        x, y, z = struct.unpack_from('<3f', b, 0xB0)
        if math.hypot(x - 349.5, z - 1283.6) > 3.0:
            continue
        tp = struct.unpack_from('<I', b, 0x30)[0]
        tune = list(struct.unpack('<6f', r.s.read(tp, 24))) if 0x100000 <= tp < 0x2000000 else None
        rot = struct.unpack_from('<3f', b, 0xC0)
        px, py, pz = sn.pos
        bx, bz = x - px, z - pz
        bd = math.hypot(bx, bz)
        pyaw = r.rows[-1].get('yaw')
        return dict(slot=i, addr=hex(a), b2=b[2], b3=b[3], b4=b[4], b5=b[5], b8=b[8], bB=b[0xB], bD=b[0xD],
                    beh=hex(struct.unpack_from('<I', b, 0x10)[0]), pos=[x, y, z], rot=[round(v, 3) for v in rot],
                    tune=tune, player=[round(v, 2) for v in sn.pos], yaw=pyaw, bd=round(bd, 2), dy=round(py - y, 2),
                    bearing=round(math.atan2(bx, bz), 3), t2e=b[0x2E], t3=b[3], b9a=b[0x9A])
    return {}


def g17_tag2(r, res, args) -> None:
    """GUIDED-17: from g37's end: g39's walk to the tag ([0]'s script on the way), then the record and the
    predicate terms at each of the four Use stands; arg 'probe' only walks and dumps."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['rec0'] = g17_tagrec(r)
    rc.sixteenth_run(r, rc.AREA14_BENCH_TO_FACE[:-1], tol=2.0, limit=300)
    with r.calm():
        r.set_pad(0)
        r.step(20)
        rc.a19c_until_control(r, 6000)
        rc.a13_settle(r, 5)
    res['after0'] = where(r)
    how = rc.a04_go(r, [(390.0, 1282.0), (372.0, 1284.0), (356.0, 1283.6)], tol=1.5, limit=300)
    res['go'] = how
    res['rec1'] = g17_tagrec(r)
    res['row'] = {k: r.rows[-1].get(k) for k in ('pos', 'yaw', 'm1F0', 'p5', 'spad')}


def g17_gates(r, tag: int = 0x7A7690) -> dict:
    """00184BA0's gates where the player stands: 0x70003B8D, D_0028A9A0, D_008106EF, the active list
    (D_00275B5C / D_00275B64) and whether `tag` is in it, the tag's +0 / +2 / +0xB."""
    import struct
    lst = struct.unpack('<I', r.s.read(0x275B5C, 4))[0]
    cnt = struct.unpack('<h', r.s.read(0x275B64, 4)[:2])[0]
    ptrs = list(struct.unpack(f'<{max(cnt, 0)}I', r.s.read(lst, 4 * max(cnt, 0)))) if 0 < cnt < 512 else []
    b = r.s.read(tag, 0x10)
    sp = r.s.read(0x70003B8C, 4)
    return dict(spad3B8D=sp[1], a9a0=struct.unpack('<h', r.s.read(0x28A9A0, 4)[:2])[0],
                e106ef=r.s.read(0x8106EC, 4)[3], lst=hex(lst), cnt=cnt, tag_in=tag in ptrs, tag0=b[0], tag2=b[2],
                tagB=b[0xB], m1F0=r.rows[-1]['m1F0'])


def g17_press(r, res, args) -> None:
    """GUIDED-17: g17_tag2's walk, then at the stand (arg 'x,z,yaw'): the gates, a Cross press and 60
    ticks of the gates / the player's action."""
    g17_tag2(r, res, args)
    if args.arg:
        x, z, yaw = (float(v) for v in args.arg.split(','))
        with r.calm():
            try:
                rc.approach(r, x, z)
                rc.face(r, yaw)
            except TimeoutError as exc:
                res['approach_err'] = str(exc)[:200]
            rc.settle(r, 10)
    res['stand'] = g17_tagrec(r)
    res['gates0'] = g17_gates(r)
    r.press('CROSS', 2)
    log = []
    for i in range(60):
        r.step(1)
        if i % 4 == 0:
            log.append(g17_gates(r))
    res['press'] = log


def g17_run(r, res, args) -> None:
    """GUIDED-17: g16_run with the traceback kept (arg 'a,b,..[|guard1,guard2]')."""
    import traceback
    import segments
    names, _, guard = (args.arg or '').partition('|')

    class _Seg:
        attempt = 0
    res['at0'] = where(r)
    try:
        segments.beats(tuple(names.split(',')), guard=set(guard.split(',')) if guard else {'rock'})(_Seg, r, {'target': ''})
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:400]
        res['tb'] = traceback.format_exc()[-2500:]
    res['end'] = where(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)
    res['tags'] = r.s.read(0x810C64, 0x60)[0x2E]
    res['events'] = r.monitor.events[-30:]


def g17_items(r, res, args) -> None:
    """GUIDED-17: every pickup record (0015AFA0 / 0015B030 / 00219550) of the area with its type (+0x2E),
    take family (+3), position, state; the live pool's other records within 3000 (creatures)."""
    import struct
    rc.use_sixteenth_sampler(r)
    res['at0'] = where(r)
    items, other = [], []
    for i in range(0x100):
        b = r.s.read(0x7A5640 + i * 0x2F0, 0x2F0)
        if not b[0]:
            continue
        beh = struct.unpack_from('<I', b, 0x10)[0]
        x, y, z = struct.unpack_from('<3f', b, 0xB0)
        rec = dict(slot=i, beh=hex(beh), pos=[round(x, 1), round(y, 1), round(z, 1)], st=[b[0], b[2], b[4], b[5], b[8], b[0xB]])
        if beh in (0x15AFA0, 0x15B030, 0x219550):
            rec.update(type=hex(b[0x2E]), fam=b[3], b9a=b[0x9A])
            items.append(rec)
        else:
            rec['hp'] = struct.unpack_from('<h', b, 0x34)[0]
            other.append(rec)
    res['items'] = items
    res['other'] = other


def g17_search(r, res, args) -> None:
    """GUIDED-17: from g[6] (g17_t14's end): segments.g41_plane after a wait of 0, step, 2 step, ... (arg
    'step,count'), each from a fork checkpoint; a try fails on any health loss or an error. The first clean wait wins."""
    import segments
    parts = (args.arg or '60,10').split(',')
    step, count = int(parts[0]), int(parts[1])
    args.state_need = parts[2] if len(parts) > 2 else 'clean'
    cli = r.s._client
    mon = r.monitor
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    cli.call('checkpoint_save', name='g17s', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), list(mon.events))
    n0 = len(r.rows)
    tries = res.setdefault('tries', [])
    for k in range(count):
        wait = k * step
        cli.call('checkpoint_restore', name='g17s', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool, mon.events = ms[0], ms[1], dict(ms[2]), dict(ms[3]), list(ms[4])
        hp0 = mon.read().hp
        err = None
        class _Seg:
            attempt = 0
        segments.G41_WAIT = wait
        try:
            segments.beats(('_g41_plane',), guard={'rock'})(_Seg, r, {'target': ''})
        except Exception as exc:  # noqa: BLE001
            err = str(exc)[:160]
        sn = mon.read()
        hits = [e for e in mon.events[len(ms[4]):] if e['kind'] == 'hit']
        tries.append(dict(wait=wait, err=err, hp=sn.hp, inf=sn.inf, hits=len(hits), end=where(r),
                          ridge=[e for e in mon.events[len(ms[4]):] if e['kind'] == 'ridge'][-3:]))
        tries[-1]['events'] = [e for e in mon.events[len(ms[4]):] if e['kind'] in ('hull', 'cabin', 'ramp', 'hit')][:12]
        if err is None and (not hits and sn.hp >= hp0 or args.state_need == 'area' and sn.hp > 40):
            res['found'] = wait
            break


def g17_s28(r, res, args) -> None:
    """GUIDED-17: S28's beats from g39's end exactly as the take plays them (guard rock), with segments.G41_SEARCH =
    (step, count) from arg 'step,count': the checkpoint search for the plane's wait."""
    import segments
    step, count = (int(v) for v in (args.arg or '40,10').split(','))
    segments.G41_SEARCH = (step, count)
    args.arg = '_g41_plateau,_g41_plane|rock'
    g17_run(r, res, args)
    res['search'] = [e for e in r.monitor.events if e['kind'] in ('g41-try', 'g41-found')]


# ---- GUIDED-18 (FULL_RUN_PLAN 26): AREA18 ----

def g18_grid(r, res, args) -> None:
    """GUIDED-18: the live area's grid collision section (world-section directory [0] at 0x28A598) copied to
    the scout folder as grid.bin (scratch; export_collision.py reads it: the header is at offset 0), plus
    every pickup and creature of the pool (g17_items)."""
    import struct
    base = struct.unpack('<I', r.s.read(0x28A598, 4))[0]
    hb = r.s.read(base, 0x28)
    h = struct.unpack_from('<9I', hb)
    n = struct.unpack_from('<h', hb, 0x24)[0]
    end = (max(h[0] + 12 * h[1], h[8] + 64 * n, h[4] + 2 * h[5], h[6] + 24 * n) + 64 + 3) & ~3
    blob = b''.join(r.s.read(base + o, min(0x8000, end - o)) for o in range(0, end, 0x8000))
    from pathlib import Path
    out = Path(__file__).resolve().parents[2] / 'build/guided_scout' / args.name
    res['grid'] = dict(base=hex(base), size=len(blob), nodes=n)
    (out / 'grid.bin').write_bytes(blob)
    g17_items(r, res, args)


def g18_probe(r, res, args) -> None:
    """GUIDED-18: AREA18 from the arrival: a walk through arg 'x,z;x,z;...' (calm), every 10 ticks the player,
    the gunners and the bugs (position, +0x34, +4/+5 state) logged; the vitals at the end."""
    import struct
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    pts = [tuple(float(v) for v in p.split(',')) for p in (args.arg or '330,225').split(';')]
    log = res.setdefault('log', [])

    def snap():
        out = []
        for i in (5, 6, 7, 8, 9, 10, 11):
            b = r.s.read(0x7A5640 + i * 0x2F0, 0xC0)
            x, y, z = struct.unpack_from('<3f', b, 0xB0)
            out.append((i, b[0], b[4], b[5], struct.unpack_from('<h', b, 0x34)[0], round(x, 1), round(y, 1), round(z, 1)))
        return out
    for x, z in pts:
        with r.calm():
            for k in range(400):
                rc.sixteenth_run(r, [(x, z)], tol=1.5, limit=10, soft=True)
                if k % 1 == 0:
                    sn = r.monitor.read()
                    log.append(dict(f=r.rows[-1]['f'], pos=[round(v, 1) for v in r.rows[-1]['pos']], hp=sn.hp, inf=sn.inf,
                                    a=snap()))
                if math.hypot(r.rows[-1]['pos'][0] - x, r.rows[-1]['pos'][2] - z) < 2.0:
                    break
    sn = r.monitor.read()
    res['vitals'] = dict(hp=sn.hp, inf=sn.inf, mag=sn.mag, reserve=sn.reserve, heal=(sn.heal_a, sn.heal_b))
    res['end'] = where(r)


def g18_gap(r, res, args) -> None:
    """GUIDED-18: _g42_slide with segments.G42_GAP = arg."""
    import segments
    segments.G42_GAP = int(args.arg or 20)
    args.arg = '_g42_slide|rock'
    g17_run(r, res, args)
    res['bursts'] = [e for e in r.monitor.events if e['kind'] in ('burst', 'hit')]


def g18_watch(r, res, args) -> None:
    """GUIDED-18: N idle ticks (arg 'N[,x,z]': then a stick toward (x, z)), m1F0 / clip / spad logged on change."""
    rc.use_sixteenth_sampler(r)
    parts = (args.arg or '300').split(',')
    n = int(parts[0])
    log = res.setdefault('log', [])
    last = None
    with r.calm():
        for k in range(n):
            if len(parts) == 3:
                r.stick_toward(float(parts[1]), float(parts[2]), 1.0)
            row = r.step(1)
            key = (row['m1F0'], row['clip'], row['spad'], row['ui'])
            if key != last:
                log.append((k, [round(v, 1) for v in row['pos']], hex(row['m1F0']), row['clip'], row['spad'], row['ui']))
                last = key
        r.set_pad(0)
    res['end'] = where(r)


G18_JUMPS = [
    # (sx, sz, tx, tz, press when z <=)
    (452.0, 233.0, 452.0, 175.0, 213.5),
    (406.0, 233.0, 455.0, 180.0, 213.5),
    (420.0, 218.0, 460.0, 178.0, 213.5),
    (452.0, 233.0, 452.0, 175.0, 211.5),
]


def g18_jumps(r, res, args) -> None:
    """GUIDED-18: from the south deck, each G18_JUMPS candidate from one fork checkpoint (jump_dir), the landing
    logged (arg: indices 'a,b,..' or all)."""
    rc.use_sixteenth_sampler(r)
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g18j', timeout=60)
    n0 = len(r.rows)
    idx = [int(v) for v in args.arg.split(',')] if args.arg else range(len(G18_JUMPS))
    out = res.setdefault('jumps', [])
    first = True
    for i in idx:
        cli.call('checkpoint_restore', name='g18j', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        first = False
        sx, sz, tx, tz, pz = G18_JUMPS[i]
        err = None
        try:
            rc.a04_go(r, [(sx, sz)], tol=1.0, limit=300)
            o = jump_dir(r, {}, 'j', sx, sz, math.atan2(tx - sx, tz - sz), lambda row: row['pos'][2] <= pz, tx, tz)
        except Exception as exc:  # noqa: BLE001
            err = str(exc)[:200]
            o = {}
        out.append(dict(i=i, err=err, start=o.get('start'), pressed=o.get('pressed'), at=where(r),
                        hp=mon.read().hp))


def g18_slider(r, res, args) -> None:
    """GUIDED-18: from the hold, into the trench and Use the slider [18] (456.3, 100, 189) facing -z... +z (arg yaw):
    where the room move puts the player, the area bytes, then the pool's pickups / creatures."""
    rc.use_sixteenth_sampler(r)
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    res['go'] = rc.a04_go(r, [(392.0, 207.0), (420.0, 206.0), (456.3, 197.0)], tol=1.2, limit=300)
    res['at_go'] = where(r)
    yaw = float(args.arg or 0.0)
    try:
        with r.calm():
            rc.l18_use(r, 456.3, 195.0, yaw, lambda row: row['spad'][2:4] != '00')
            rc.a19c_until_control(r, 3000)
            rc.a13_settle(r, 5)
    except Exception as exc:  # noqa: BLE001
        res['use_err'] = str(exc)[:200]
    res['after'] = where(r)
    args.arg = None
    g17_items(r, res, args)


def g18_vitals(r, res, args) -> None:
    """GUIDED-18: the monitor's vitals (pistol magazine / reserve, healing counts) and the live creatures."""
    sn = r.monitor.read()
    res['vitals'] = dict(hp=sn.hp, inf=sn.inf, mag=sn.mag, reserve=sn.reserve, heal=(sn.heal_a, sn.heal_b), pos=sn.pos)
    res['actors'] = [a for a in sn.actors]


def g18_hold(r, res, args) -> None:
    """GUIDED-18: segments.a18_hold for the bugs where the state stands (arg 'fire_d,quiet,limit')."""
    import segments
    vals = [float(v) for v in (args.arg or '12,240,1500').split(',')]
    fd, q, lim = vals[:3]
    yb = vals[3] if len(vals) > 3 else 12.0
    rc.use_sixteenth_sampler(r)
    res['at0'] = where(r)
    res['fired'] = segments.a18_hold(r, fire_d=fd, quiet=int(q), limit=int(lim), y_band=yb)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)
    res['bugs'] = [a for a in sn.actors if a[1] == segments.BUG]
    res['ev'] = [e for e in r.monitor.events if e['kind'] in ('hold-shot', 'hit', 'infected')]
    res['end'] = where(r)


def g18_crate(r, res, args) -> None:
    """GUIDED-18: from the south deck onto the bridging crate (the first half of segments.g42_cross)."""
    rc.use_sixteenth_sampler(r)
    rc.a04_go(r, [(400.0, 214.0), (400.0, 211.0)], tol=1.0, limit=300)
    with r.calm():
        rc.l19_climb(r, 400.0, 210.0, math.pi)
        rc.a13_settle(r, 3)
    res['end'] = where(r)


G18_WJ = [
    # (sx, sz, yaw, tx, tz, press when x <=)
    (405.0, 196.0, -math.pi / 2, 350.0, 200.0, 393.5),
    (405.0, 196.0, -math.pi / 2, 350.0, 200.0, 395.0),
    (405.0, 205.0, -math.pi / 2, 350.0, 200.0, 393.5),
    (405.0, 204.0, -math.pi / 2, 350.0, 200.0, 393.0),
    (405.0, 204.0, -math.pi / 2, 350.0, 200.0, 394.5),
    (403.5, 204.5, -math.pi / 2, 350.0, 200.0, 393.5),
    (403.5, 204.5, -math.pi / 2, 350.0, 200.0, 395.5),
    (403.5, 204.5, -math.pi / 2, 350.0, 200.0, 397.5),
    # F (176.3, x 350.5..364.5, z 193..207) -> A (177.2, x 346..360, z 218.5..232.5): north to south (+z)
    (357.0, 197.5, 0.0, 354.0, 240.0, 205.5),
    (357.0, 197.5, 0.0, 354.0, 240.0, 204.0),
    (357.0, 197.5, 0.0, 354.0, 240.0, 202.5),
    # A -> B is a ledge climb; B (192.2, x 316..346, z 218.5..232.5) -> the top floor (x <= 287): west
    (343.0, 225.5, -math.pi / 2, 270.0, 225.0, 322.0),
    (343.0, 225.5, -math.pi / 2, 270.0, 225.0, 319.0),
    # the north deck east part -> over the bulkhead (x 435, 8.5 high) -> the north deck west part (13..15)
    (472.0, 176.0, -math.pi / 2, 395.0, 178.0, 450.0),
    (472.0, 176.0, -math.pi / 2, 395.0, 178.0, 446.0),
    (472.0, 176.0, -math.pi / 2, 395.0, 178.0, 442.0),
]


def g18_wjumps(r, res, args) -> None:
    """GUIDED-18: from the bridging crate, each G18_WJ west jump from one fork checkpoint (jump_dir: a hang's
    pull-up included); where it ends."""
    rc.use_sixteenth_sampler(r)
    cli = r.s._client
    cli.call('checkpoint_save', name='g18w', timeout=60)
    n0 = len(r.rows)
    idx = [int(v) for v in args.arg.split(',')] if args.arg else range(len(G18_WJ))
    out = res.setdefault('jumps', [])
    for k, i in enumerate(idx):
        cli.call('checkpoint_restore', name='g18w', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        sx, sz, yaw, tx, tz, px = G18_WJ[i]
        err = None
        try:
            with r.calm():
                rc.approach(r, sx, sz, tol=0.8, magnitude=0.4)
            sx, sz = r.rows[-1]['pos'][0], r.rows[-1]['pos'][2]
            if abs(yaw) < 1.0:
                o = jump_dir(r, {}, 'j', sx, sz, yaw, lambda row: row['pos'][2] >= px, tx, tz)
            else:
                o = jump_dir(r, {}, 'j', sx, sz, yaw, lambda row: row['pos'][0] <= px, tx, tz)
        except Exception as exc:  # noqa: BLE001
            err = str(exc)[:200]
            o = {}
        out.append(dict(i=i, err=err, start=o.get('start'), pressed=o.get('pressed'), at=where(r),
                        hp=r.monitor.read().hp, log=(o.get('log') or [])[-6:]))


def g18_AB(r, res, args) -> None:
    """GUIDED-18: on A (177.2): the ledge climb onto B (192.2) facing -x from (348, 225), then G18_WJ jumps (arg)."""
    rc.use_sixteenth_sampler(r)
    with r.calm():
        rc.a04_go(r, [(350.0, 225.0)], tol=1.0, limit=200)
        rc.l19_climb(r, 348.0, 225.0, -math.pi / 2)
        rc.a13_settle(r, 3)
    res['onB'] = where(r)
    g18_wjumps(r, res, args)


def g18_search(r, res, args) -> None:
    """GUIDED-18: _g42_deck with segments.G42_SEARCH = (step, count) from arg 'step,count'."""
    import segments
    vals = [int(v) for v in (args.arg or '30,10').split(',')]
    step, count = vals[:2]
    segments.G42_INF = vals[2] if len(vals) > 2 else 0
    segments.G42_SEARCH = (step, count)
    args.arg = '_g42_deck|rock'
    g17_run(r, res, args)
    res['search'] = [e for e in r.monitor.events if e['kind'] in ('g42-try', 'g42-found')]


def g18_upto(r, res, args) -> None:
    """GUIDED-18: from the hold (after gunner [6]): segments' wait (arg), climb, jump north, dash to the item."""
    import segments
    rc.use_sixteenth_sampler(r)
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    r.set_pad(0)
    r.idle(int(args.arg or 30))
    try:
        segments.g42_climb(r)
        segments.g42_jump(r)
        segments.g42_dash(r)
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:300]
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)
    res['end'] = where(r)
    res['actors'] = [a for a in sn.actors if a[2] > 0 and a[1] in (segments.BUG, segments.GUNNER)]


def _g19_vit(r, tag: str) -> dict:
    sn = r.monitor.read()
    return dict(at=tag, hp=sn.hp, inf=sn.inf, pos=[round(v, 1) for v in sn.pos])


def _g19_step(r, st: str) -> None:
    import segments
    if st.startswith('wj'):
        sx, sz, yaw, tx, tz, px = G18_WJ[int(st[2:])]
        rc.a04_go(r, [(sx, sz)], tol=1.2, limit=300)
        p = r.rows[-1]['pos']
        jump_dir(r, {}, 'j', p[0], p[2], yaw, lambda row: row['pos'][0] <= px, tx, tz)
        if r.rows[-1]['pos'][0] > 436:
            raise RuntimeError('bulkhead not crossed: ' + rc.summary(r.rows[-1]))
    elif st == 'burst':
        segments.a18_burst(r, keep=2)
    elif st.startswith('idle'):
        r.set_pad(0)
        r.idle(int(st[4:]))
    elif st == 'crate':                       # the bridging crate from the north (g42_out's second half)
        rc.a04_go(r, [(420.0, 180.0), (404.0, 186.0)], tol=1.2, limit=300)
        with r.calm():
            rc.l19_climb(r, 404.0, 189.0, 0.0)
            rc.a13_settle(r, 3)
            rc.approach(r, 405.0, 204.5, tol=0.8, magnitude=0.4)
        if r.rows[-1]['pos'][1] < 165:
            raise RuntimeError('not on the bridging crate: ' + rc.summary(r.rows[-1]))
    elif st == 'exit':
        segments.g42_exit(r)
    elif st.startswith('bhold'):              # shotgun bugs within N (default 6) on the player's level
        segments.a18_hold(r, behs=(segments.BUG,), fire_d=float(st[5:] or 6), quiet=60, limit=500, keep=2)
    elif st.startswith('mhold'):              # idle N ticks with the monitor's bug melee (and rocking) allowed
        with r.guarded(allow={'rock', 'melee'}):
            r.set_pad(0)
            r.idle(int(st[5:] or 600))
    elif st == 'back':
        segments.g42_back(r)
    elif st == 'take':
        if not segments.c64(r, 0x28):
            segments.take_item(r, 516.5, 182.5, math.atan2(521.3 - 516.5, 184.4 - 182.5), 'item 0x28 g[1]')
        if not segments.c64(r, 0x28):
            raise RuntimeError('item 0x28 not held: ' + rc.summary(r.rows[-1]))
    else:
        getattr(segments, st)(r)


def g19_lead(r, res, args) -> None:
    """GUIDED-19: from g40's end: the slide (gunner [6]), the hold wait (segments.G42_WAIT), the climb, the jump north,
    the dash to item 0x28; one fork checkpoint there; then each plan (arg: plans ';', steps '+': wjNN (G18_WJ), burst,
    idleN, crate, exit, or a segments function), with the vitals after every step."""
    import segments
    rc.use_sixteenth_sampler(r)
    stages = res.setdefault('prefix', [])
    segments.g42_slide(r)
    stages.append(_g19_vit(r, 'slide'))
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    r.set_pad(0)
    r.idle(segments.G42_WAIT)
    for f in (segments.g42_climb, segments.g42_jump, segments.g42_dash):
        try:
            f(r)
        except Exception as exc:  # noqa: BLE001
            res['prefix_err'] = f'{f.__name__}: {str(exc)[:200]}'
        stages.append(_g19_vit(r, f.__name__))
        if 'prefix_err' in res:
            break
    sn = r.monitor.read()
    res['actors'] = [a for a in sn.actors if a[2] > 0 and a[1] in (segments.BUG, segments.GUNNER)]
    if 'prefix_err' in res and not res['prefix_err'].startswith('g42_dash'):
        return
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g19', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    out = res.setdefault('plans', [])
    for k, plan in enumerate((args.arg or 'wj14+crate+exit').split(';')):
        cli.call('checkpoint_restore', name='g19', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        rec = dict(plan=plan, steps=[])
        for st in plan.split('+'):
            try:
                _g19_step(r, st)
            except Exception as exc:  # noqa: BLE001
                rec['err'] = f'{st}: {str(exc)[:200]}'
                rec['steps'].append(_g19_vit(r, st))
                break
            rec['steps'].append(_g19_vit(r, st))
        rec['bad'] = [dict(k=e['kind'], t=e.get('tick')) for e in mon.events[n_ev:] if e['kind'] in ('hit', 'infected')]
        out.append(rec)


G19_RAMP_TOP = [(470, 1240), (468, 1150), (492, 1122), (517, 1080), (530, 1048), (560, 1046)]


def g19_ramp(r, res, args) -> None:
    """GUIDED-19: from g39's end (the top): north along the plateau to the ramp's top (560, 1046); one fork checkpoint;
    then each variant (arg: variants ';', points 'x:z' ','): the stick toward each point in turn (3 units or 400 ticks),
    the trace every 8 ticks; on the ledge (y 515, x 504..516, z 1192..1212) booster A g[8] (502.2, 515.2, 1210.4) is
    taken from (507.5, 1208) and used."""
    import segments
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    rc.sixteenth_run(r, G19_RAMP_TOP, tol=2.5, limit=400)
    res['top'] = _g19_vit(r, 'top')
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g19r', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    out = res.setdefault('variants', [])
    for k, var in enumerate((args.arg or '590:1060,595:1100,570:1135,545:1160,512:1185,509:1200').split(';')):
        cli.call('checkpoint_restore', name='g19r', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        rec = dict(var=var, trace=[])
        try:
            with r.calm():
                for pt in var.split(','):
                    pt, _, zmin = pt.partition('>')
                    pt, _, xmax = pt.partition('<')
                    tx, tz = (float(v) for v in pt.split(':'))
                    for i in range(400):
                        r.stick_toward(tx, tz, 1.0)
                        row = r.step(1)
                        if i % 8 == 0:
                            rec['trace'].append([round(v, 1) for v in row['pos']] + [row['m1F0']])
                        if zmin and row['pos'][2] >= float(zmin) or xmax and row['pos'][0] <= float(xmax):
                            break
                        if not zmin and not xmax and math.hypot(row['pos'][0] - tx, row['pos'][2] - tz) < 3.0:
                            break
                r.set_pad(0)
                r.step(30)
            rec['end'] = _g19_vit(r, 'end')
            p = r.rows[-1]['pos']
            if 513 < p[1] < 518 and 503 < p[0] < 517 and 1190 < p[2] < 1213:
                with r.calm():
                    rc.a19e_take(r, 502.2, 1210.4, (507.5, 1208.0))
                    segments.settle_clips(r, 5, (0, 20))
                rec['held'] = segments.c64(r, 0x21)
                if rec['held']:
                    segments.use_healing(r, 0x21, clips=(0, 20))
                rec['after'] = _g19_vit(r, 'booster')
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:200]
            rec['end'] = _g19_vit(r, 'err')
        rec['trace'] = rec['trace'][::3]
        out.append(rec)


def g20_deck(r, res, args) -> None:
    """GUIDED-20: from g41's end (AREA18 entry 0, 100 / 36): the slide (gunner [6]); one fork checkpoint in the hold;
    then for each wait (arg: waits ','; default 0..220 by 20): the wait, the climb, the jump north, the dash and the
    take (a second Use if the first takes nothing), the way back (segments.g42_back: no gunner burst, north to z 213
    after the trench jump), the exit; the vitals after every step and the hits / bites."""
    import segments
    rc.use_sixteenth_sampler(r)
    segments.g42_slide(r)
    res['slide'] = _g19_vit(r, 'slide')
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g20', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    out = res.setdefault('waits', [])
    waits = [int(v) for v in (args.arg or ','.join(str(v) for v in range(0, 221, 20))).split(',')]
    for k, wait in enumerate(waits):
        cli.call('checkpoint_restore', name='g20', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        rec = dict(wait=wait, steps=[])
        r.set_pad(0)
        r.idle(wait)
        for f in (segments.g42_climb, segments.g42_jump, segments.g42_dash,
                  segments.g42_drop if segments.G42_RETURN == 'drop' else segments.g42_back, segments.g42_exit):
            try:
                f(r)
            except Exception as exc:  # noqa: BLE001
                rec['err'] = f'{f.__name__}: {str(exc)[:200]}'
            rec['steps'].append(_g19_vit(r, f.__name__))
            if 'err' in rec:
                break
        rec['bad'] = [dict(k=e['kind'], t=e.get('tick')) for e in mon.events[n_ev:] if e['kind'] in ('hit', 'infected')]
        rec['area'] = r.rows[-1].get('area4')
        out.append(rec)


def g20_exit(r, res, args) -> None:
    """GUIDED-20: g20_deck's line with one wait (arg 'WAIT;plan;plan...'), a fork checkpoint on the bridging crate
    after segments.g42_drop, then each plan ('exit' = segments.g42_exit, 'idleN', 'settle'), with a trace of
    (tick, pos, action) every 3 ticks from the checkpoint and the hits / bites."""
    import segments
    rc.use_sixteenth_sampler(r)
    wait, *plans = (args.arg or '240;exit').split(';')
    segments.g42_slide(r)
    r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
    r.set_pad(0)
    r.idle(int(wait))
    pre = res.setdefault('prefix', [])
    for f in (segments.g42_climb, segments.g42_jump, segments.g42_dash, segments.g42_drop):
        f(r)
        pre.append(_g19_vit(r, f.__name__))
    res['actors'] = [a for a in r.monitor.read().actors if a[2] > 0 and a[1] in (segments.BUG, segments.GUNNER)]
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g20x', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    out = res.setdefault('plans', [])
    for k, plan in enumerate(plans):
        cli.call('checkpoint_restore', name='g20x', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        rec = dict(plan=plan)
        try:
            for st in plan.split('+'):
                if st == 'exit':
                    segments.g42_exit(r)
                elif st.startswith('idle'):
                    r.set_pad(0)
                    r.idle(int(st[4:]))
                else:
                    _g19_step(r, st)
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:200]
        rec['end'] = _g19_vit(r, 'end')
        rec['trace'] = [(i, [round(v, 1) for v in row['pos']], hex(row['m1F0'])) for i, row in
                        enumerate(r.rows[n0:]) if i % 3 == 0][:400]
        rec['bad'] = [dict(k=e['kind'], t=e.get('tick')) for e in mon.events[n_ev:] if e['kind'] in ('hit', 'infected')]
        out.append(rec)


def g20_paths(r, res, args) -> None:
    """GUIDED-20: run segment beats (arg 'beat,beat|...'), then the walk 'x:z,...' (before the first ';'), a fork
    checkpoint, then each variant (';'): points 'x:z' walked in turn (a04_go, tol 1.5, 300 ticks each; 'U' = one
    Cross where the player stands, 'Fyaw' = face yaw), with where each point ended and the live actors within 60."""
    import segments
    rc.use_sixteenth_sampler(r, owners=getattr(rc, 'A14_OWNERS', None))
    beats, _, rest = (args.arg or '').partition('|')
    for b in [b for b in beats.split(',') if b]:
        segments.EXTRA_BEATS[b](r)
        res.setdefault('beats', []).append(_g19_vit(r, b))
    walk, *variants = rest.split(';')
    for pt in [p for p in walk.split(',') if p]:
        x, z = (float(v) for v in pt.split(':'))
        how = rc.a04_go(r, [(x, z)], tol=1.5, limit=300)
        res.setdefault('walk', []).append(dict(to=pt, how=how, at=_g19_vit(r, pt)))
    sn = r.monitor.read()
    res['actors'] = [dict(slot=s, beh=hex(b), hp=h, pos=[round(v, 1) for v in p],
                          d=round(math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])), 1))
                     for s, b, h, p in sn.actors if math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])) < 60]
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g20p', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    out = res.setdefault('variants', [])
    for k, var in enumerate(variants):
        cli.call('checkpoint_restore', name='g20p', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        rec = dict(var=var, steps=[])
        try:
            for pt in var.split(','):
                if pt == 'U':
                    r.press('CROSS', 2)
                    r.step(60)
                elif pt.startswith('F'):
                    with r.calm():
                        r.set_pad(0)
                        r.step(3)
                        rc.a13_face(r, float(pt[1:]), tol=0.1)
                else:
                    x, z = (float(v) for v in pt.split(':'))
                    how = rc.a04_go(r, [(x, z)], tol=1.5, limit=300)
                    rec['steps'].append(dict(to=pt, how=how))
                rec['steps'].append(where(r))
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:200]
        out.append(rec)


def g20_a17(r, res, args) -> None:
    """GUIDED-20: from g43's end (the ride up from AREA14, AREA17 requested): idle arg ticks (default 3000) with the
    position, area4, spad, action and ui every 50 ticks, then g18_grid (the live grid, every pickup / creature)."""
    rc.use_sixteenth_sampler(r)
    r.set_pad(0)
    log = res.setdefault('log', [])
    for i in range(int(args.arg or 3000)):
        row = r.step(1)
        if i % 50 == 0:
            log.append((i, [round(v, 1) for v in row['pos']], row['area4'], row['spad'], hex(row['m1F0']), row['ui']))
    res['arrival'] = where(r)
    g18_grid(r, res, args)


# ---- GUIDED-21: S30 Roger (FULL_RUN_PLAN 29) -------------------------------------------------------------
ROGER = 0x133E30
A17_CENTRE = (340.0, 270.0)


def g21_roger(r):
    """Roger's actor (D_008106C0 when it runs 00133E30, else the live pool's 00133E30 node), or None."""
    from threats import POOL, STRIDE
    node = r.s.u32(0x8106C0)
    if node and r.s.u32(node + 0x10) == ROGER and r.s.read(node, 4)[0]:
        return node
    for n in range(POOL, POOL + STRIDE * 256, STRIDE):
        if r.s.u32(n + 0x10) == ROGER and r.s.read(n, 4)[0]:
            return n
    return None


def g21_rs(r, node) -> dict:
    """Roger's states +4/+5/+6, HP +0x34, the mailbox +0x36, ctl +0x34 / 0x50 / 0x52 / 0x54 / 0x56 / 0x58 /
    0x5B / 0x5C, his position, D_00810805, and the player (position, health, distance to the centre)."""
    import struct
    b = r.s.read(node, 0x40)
    c = r.s.read(node + 0x1F0, 0x60)
    x, y, z = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
    sn = r.monitor.read()
    p = sn.pos
    return dict(f=r.rows[-1]['f'], st=b[4], mv=b[5], sp=b[6], hp=struct.unpack_from('<h', b, 0x34)[0],
                mb=hex(struct.unpack_from('<H', b, 0x36)[0]), d=round(struct.unpack_from('<f', c, 0x34)[0], 1),
                c50=struct.unpack_from('<h', c, 0x50)[0], c52=struct.unpack_from('<h', c, 0x52)[0],
                c54=struct.unpack_from('<h', c, 0x54)[0], c56=struct.unpack_from('<h', c, 0x56)[0],
                c58=struct.unpack_from('<h', c, 0x58)[0], parts=hex(c[0x5B]), far=c[0x5C],
                rpos=[round(x, 1), round(y, 1), round(z, 1)], f805=r.s.read(0x810804, 4)[1],
                ppos=[round(v, 1) for v in p], php=round(sn.hp, 1), pc=round(math.hypot(p[0] - 340, p[2] - 270), 1),
                m=r.rows[-1]['m1F0'], mag=sn.mag, res=sn.reserve)


def g21_wait_roger(r, limit: int = 3000) -> int:
    for i in range(limit):
        if g21_roger(r):
            return i
        r.set_pad(0)
        r.step(1)
    raise TimeoutError('Roger never spawned')


def g21_arrive(r, res, args) -> None:
    """GUIDED-21: from g43's end: the intro skip tested (START at arg ticks from the start, 'n1,n2,...'; 'full' lets
    the intro play), each from a fork checkpoint at the start; the run continues from the last variant. At
    control: the pools, the rifle's magazine / reserve, Roger's state and hull records, the live grid and the
    pickups."""
    import struct
    rc.use_sixteenth_sampler(r)
    cli = r.s._client
    with r.calm():
        cli.call('checkpoint_save', name='g21a', timeout=60)
        variants = [v for v in (args.arg or '2928').split(',') if v]
        out = res.setdefault('variants', [])
        for v in variants:
            cli.call('checkpoint_restore', name='g21a', timeout=60)
            g15_refresh(r)
            f0 = r.rows[-1]['f']
            log = []
            if v != 'full':
                r.idle(int(v))
                r.press('START', 2)
                for _ in range(60):
                    r.step(1)
                    log.append((r.rows[-1]['f'] - f0, r.rows[-1]['area4'], r.rows[-1]['spad'], r.rows[-1]['ui'],
                                r.s.read(0x810804, 4)[1], bool(g21_roger(r))))
            try:
                r.until(lambda row: rc.in_control(row) and g21_roger(r) and r.s.read(0x810804, 4)[1] >= 3, 6000)
                ok = True
            except TimeoutError:
                ok = False
            node = g21_roger(r)
            out.append(dict(v=v, ok=ok, ticks=r.rows[-1]['f'] - f0, at=g21_rs(r, node) if node else None,
                            log=log[::6]))
        r.idle(5)
    node = g21_roger(r)
    res['control'] = g21_rs(r, node)
    res['pools'] = g15_pools(r)
    res['c60'] = r.s.read(0x810C60, 4).hex()
    res['cb4'] = struct.unpack('<h', r.s.read(0x810CB4, 4)[:2])[0]
    res['hull'] = [h for h in g14_hullrecs(r, node)]
    res['bones'] = g14_bones(r, node)
    g18_grid(r, res, args)


def g21_missiles(r) -> list:
    """Roger's live missiles (001370C0 / 001373B0 records): (slot, position)."""
    import struct
    from threats import POOL, STRIDE
    out = []
    for i in range(0x100):
        n = POOL + i * STRIDE
        if r.s.read(n, 4)[0] and r.s.u32(n + 0x10) in (0x1370C0, 0x1373B0):
            out.append((i, [round(v, 1) for v in struct.unpack('<3f', r.s.read(n + 0xB0, 12))]))
    return out


class G21Log:
    """Transitions of Roger's state and HP, the player's health, the missiles, every tick of a scout."""

    def __init__(self, r, node, out: list):
        self.r, self.node, self.out = r, node, out
        self.last = None
        self.nm = 0

    def tick(self, tag: str = '') -> dict:
        st = g21_rs(self.r, self.node)
        key = (st['st'], st['mv'], st['hp'], st['php'], st['c52'] > 0)
        nm = len(g21_missiles(self.r)) if st['f'] % 4 == 0 else self.nm
        if key != self.last or nm != self.nm:
            self.out.append((st['f'], tag, f"{st['st']}/{st['mv']}/{st['sp']}", st['hp'], st['mb'], st['c52'], st['c54'],
                             st['parts'], st['far'], st['rpos'][0], st['rpos'][2], st['php'], st['ppos'][0], st['ppos'][2],
                             st['pc'], st['m'], nm, st['mag'], st['res']))
            self.last, self.nm = key, nm
        return st


def g21_lab(r, res, args) -> None:
    """GUIDED-21: Roger lab from a control state: arg is ';'-separated steps: 'idle:N', 'walk:x,z',
    'rifle:N[,gap]' (R1 held, N bursts of 4 rounds (Circle held 20 ticks) with `gap` ticks off, default 12),
    'shot:N' (R1, Square, then wait for ctl+0x52 = 0 again), 'r2shot:N' (R2 aimed at the x5 records),
    'face' (toward Roger); every Roger / health / missile transition is logged."""
    rc.use_sixteenth_sampler(r)
    node = g21_roger(r)
    log = res.setdefault('log', [])
    L = G21Log(r, node, log)
    R1, CI, SQ, R2 = rc.PAD['R1'], rc.PAD['CIRCLE'], rc.PAD['SQUARE'], rc.PAD['R2']

    def run(n, pad=0, tag=''):
        for _ in range(n):
            r.set_pad(pad)
            r.step(1)
            L.tick(tag)
    with r.calm():
        for stp in (args.arg or 'idle:600').split(';'):
            kind, _, val = stp.partition(':')
            if kind == 'idle':
                run(int(val), 0, 'idle')
            elif kind == 'face':
                st = g21_rs(r, node)
                rc.a13_face(r, math.atan2(st['rpos'][0] - st['ppos'][0], st['rpos'][2] - st['ppos'][2]), tol=0.1)
            elif kind == 'walk':
                x, z = (float(v) for v in val.split(','))
                for _ in range(600):
                    p = r.rows[-1]['pos']
                    if math.hypot(p[0] - x, p[2] - z) < 2.0:
                        break
                    r.stick_toward(x, z, 1.0)
                    r.step(1)
                    L.tick('walk')
                run(3, 0, 'walk')
                res.setdefault('walks', []).append(((x, z), [round(v, 1) for v in r.rows[-1]['pos']], r.rows[-1]['f']))
            elif kind == 'climb':
                for _ in range(3):
                    y0 = r.rows[-1]['pos'][1]
                    c = try_climb(r, float(val))
                    res.setdefault('climbs', []).append(c)
                    if r.rows[-1]['pos'][1] > y0 + 5:
                        break
                L.tick('climb')
            elif kind == 'l19':
                x, z, yaw = (float(v) for v in val.split(','))
                try:
                    rc.l19_climb(r, x, z, yaw)
                except TimeoutError as exc:
                    res.setdefault('fails', []).append(str(exc)[:200])
                L.tick('l19')
                res.setdefault('walks', []).append(('l19', [round(v, 1) for v in r.rows[-1]['pos']], r.rows[-1]['f']))
            elif kind == 'hold':
                n, btn = val.split(',')
                run(int(n), rc.PAD[btn] if btn != '0' else 0, 'hold')
            elif kind == 'stalk':
                x, z, n, btn = val.split(',')
                for _ in range(int(n)):
                    r.stick_toward(float(x), float(z), 1.0)
                    b, lx, ly = r.pad_state
                    r.set_pad(rc.PAD[btn], lx, ly)
                    r.step(1)
                    L.tick('stalk')
                res.setdefault('walks', []).append(('stalk', [round(v, 1) for v in r.rows[-1]['pos']], r.rows[-1]['f']))
            elif kind == 'fire_at':
                dist, btn = val.split(',')
                for _ in range(900):
                    st = g21_rs(r, node)
                    if st['d'] <= float(dist) and st['c52'] == 0 and st['st'] == 1:
                        break
                    run(1, rc.PAD[btn], 'wait')
                h0 = g21_rs(r, node)['hp']
                d0 = g21_rs(r, node)['d']
                run(2, rc.PAD[btn] | SQ, 'fire')
                run(10, rc.PAD[btn], 'fire')
                res.setdefault('shots', []).append((r.rows[-1]['f'], h0 - g21_rs(r, node)['hp'], d0, g15_pools(r)[0]))
            elif kind == 'rifle':
                n, gap = (val.split(',') + ['12'])[:2]
                run(20, R1, 'lock')
                for _ in range(int(n)):
                    h0 = g21_rs(r, node)['hp']
                    run(20, R1 | CI, 'rifle')
                    run(int(gap), R1, 'rifle')
                    res.setdefault('bursts', []).append((r.rows[-1]['f'], h0 - g21_rs(r, node)['hp']))
                run(4, 0)
            elif kind == 'shot':
                for _ in range(int(val)):
                    for _ in range(600):
                        if g21_rs(r, node)['c52'] == 0 and g21_rs(r, node)['st'] == 1:
                            break
                        run(1, R1, 'wait')
                    run(25, R1, 'lock')
                    h0 = g21_rs(r, node)['hp']
                    run(2, R1 | SQ, 'shot')
                    run(20, R1, 'shot')
                    res.setdefault('shots', []).append((r.rows[-1]['f'], h0 - g21_rs(r, node)['hp'], g21_rs(r, node)['d']))
                run(4, 0)
            elif kind == 'r2shot':
                for _ in range(int(val)):
                    run(25, R2, 'r2')
                    for _ in range(300):
                        ye, pe, _d = g15_aim(r, node, R2)
                        L.tick('aim')
                        if abs(ye) < 0.015 and abs(pe) < 0.015 and g21_rs(r, node)['c52'] == 0:
                            break
                    h0 = g21_rs(r, node)['hp']
                    run(2, R2 | SQ, 'r2shot')
                    run(20, R2, 'r2shot')
                    res.setdefault('shots', []).append((r.rows[-1]['f'], h0 - g21_rs(r, node)['hp'], g21_rs(r, node)['d']))
                run(4, 0)
    res['end'] = g21_rs(r, node)


def g21_battle(r, plan=None, search: bool = False, x: float = 340.0, z: float = 312.0, tol: float = 0.02,
               dmax: int = 12, ticks: int = 6000, gap: int = 30, heal_at: float = 60.0, out: dict | None = None,
               x5: int = 100):
    """Roger by R2 shotgun shells at his x5 records (FULL_RUN_PLAN 29, 30): stand at (x, z) on the disc (near),
    R2, the banded aim (g15_aim on the '008000' records); an opportunity is a tick with Roger fighting (+4 = 1),
    ctl+0x52 = 0, the aim within tol and `gap` ticks since the last shell. plan[k] is a delay d (fire after d more
    aimed ticks) or 'S' (none; 15 ticks). search=True finds each decision by fork checkpoints: the first d in
    0..dmax whose shell takes `x5` or more without the player losing health, else the first that lands at all,
    else 'S'. Recovery A at `heal_at` while Roger is down (+4 = 2). Ends at Roger's death."""
    import struct
    out = {} if out is None else out
    node = g21_roger(r)
    R2, SQ = rc.PAD['R2'], rc.PAD['SQUARE']
    cli = r.s._client
    decisions, shots, log = [], [], []
    out.update(decisions=decisions, shots=shots, log=log, heals=[], det=[])
    mon = r.monitor
    L = G21Log(r, node, log)

    def msave():
        return (mon.tick, mon.last, dict(mon.near), dict(mon.cool))

    def mload(v):
        mon.tick, mon.last, mon.near, mon.cool = v[0], v[1], dict(v[2]), dict(v[3])

    def rhp():
        return struct.unpack_from('<h', r.s.read(node + 0x34, 4), 0)[0]
    st = dict(t=0, last=-999, inr2=0)

    def aim():
        g15_aim(r, node, R2)
        st['t'] += 1
        L.tick('aim')

    def fire():
        r.set_pad(R2 | SQ)
        r.step(2)
        st['t'] += 2
        for _ in range(8):
            aim()

    def decide():
        cli.call('checkpoint_save', name='g21opp', timeout=60)
        ms, lg = msave(), len(log)
        t0, h0, p0 = st['t'], rhp(), mon.read().hp
        det, landed = [], None
        out['det'].append((t0, det))
        found = 'S'
        for d in range(dmax + 1):
            cli.call('checkpoint_restore', name='g21opp', timeout=60)
            g15_refresh(r)
            mload(ms)
            st['t'] = t0
            for _ in range(d):
                aim()
            fire()
            dh, dp = h0 - rhp(), p0 - mon.read().hp
            det.append((d, dh, dp))
            if dh >= x5 and dp <= 0:
                found = d
                break
            if landed is None and dh > 0 and dp <= 0:
                landed = d
        if found == 'S' and landed is not None:
            found = landed
        cli.call('checkpoint_restore', name='g21opp', timeout=60)
        g15_refresh(r)
        mload(ms)
        del log[lg:]
        L.last = None
        st['t'] = t0
        return found
    k = 0
    with r.calm():
        while st['t'] < ticks:
            rs = g21_rs(r, node)
            if rs['php'] <= 0 or rs['hp'] <= 0:
                break
            m = rs['m']
            if rs['st'] == 2 and rs['php'] <= heal_at and r.s.read(0x810C80, 8)[2] and m in (0, 0x32):
                try:
                    import segments
                    hv = segments.use_healing(r, 0x1E, clips=segments.A17_CLIPS)
                except Exception as exc:  # noqa: BLE001
                    hv = 'failed: ' + str(exc)[:120]
                out['heals'].append((st['t'], hv))
                g15_refresh(r)
                st['inr2'] = 0
                continue
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) > 8.0 and m in (0, 1, 2, 3, 4, 5, 6, 7, 0x32):
                for _ in range(200):
                    q = r.rows[-1]['pos']
                    r.stick_toward(x, z, 1.0 if math.hypot(q[0] - x, q[2] - z) > 5 else 0.5)
                    r.step(1)
                    st['t'] += 1
                    L.tick('back')
                    q = r.rows[-1]['pos']
                    if math.hypot(q[0] - x, q[2] - z) < 2.0:
                        break
                st['inr2'] = 0
            if r.rows[-1]['m1F0'] != 0x32:
                st['inr2'] = 0
            if st['inr2'] < 25:
                r.set_pad(R2)
                r.step(1)
                L.tick('r2')
                st['t'] += 1
                st['inr2'] += 1
                continue
            ye, pe, _dist = g15_aim_err(r, node)
            if rs['st'] == 1 and rs['c52'] == 0 and abs(ye) < tol and abs(pe) < tol and st['t'] - st['last'] > gap:
                if search:
                    d = decide()
                else:
                    d = plan[k] if plan is not None and k < len(plan) else 0
                decisions.append(d)
                k += 1
                if d == 'S':
                    st['last'] = st['t'] - gap + 15
                    aim()
                    continue
                for _ in range(d):
                    aim()
                h0 = rhp()
                fire()
                shots.append((st['t'], h0 - rhp(), g21_rs(r, node)['d'], mon.read().hp, g15_pools(r)[0]))
                st['last'] = st['t']
                continue
            aim()
        r.set_pad(0)
    out.update(t=st['t'], end=g21_rs(r, node))
    return out


def g21_fight(r, res, args) -> None:
    """GUIDED-21: g21_battle from a state on the disc; arg 'search' or a plan 'd,d,S,...'; ',x=..,z=..' not used."""
    rc.use_sixteenth_sampler(r)
    a = args.arg or 'search'
    if a == 'search':
        g21_battle(r, search=True, out=res)
    else:
        g21_battle(r, plan=[v if v == 'S' else int(v) for v in a.split(',')], out=res)


def g21_faces(r, node) -> dict:
    """The x5 records ('008000') against the player: per record the bone, the centroid's height above Roger's feet and
    the normal's horizontal dot with the direction to the player (> 0: facing the player); Roger's yaw (+0xC4)."""
    import struct
    p = r.rows[-1]['pos']
    rp = struct.unpack('<3f', r.s.read(node + 0xB0, 12))
    out = []
    for m, bone, _vc, c, n in g14_hullrecs(r, node):
        if m == '008000' and c:
            v = (p[0] - c[0], p[2] - c[2])
            k = math.hypot(*v) or 1.0
            out.append((bone, round(c[1] - rp[1], 1), round((n[0] * v[0] + n[2] * v[1]) / k, 2)))
    gm, gd = g15_gun(r)
    return dict(recs=out, yaw=round(struct.unpack('<f', r.s.read(node + 0xC4, 4))[0], 2),
                to_p=round(math.atan2(p[0] - rp[0], p[2] - rp[2]), 2), muzzle_y=round(gm[1] - rp[1], 1),
                gun=[round(v, 2) for v in gd])


G21_W = [(366.5, 376.5), (372.0, 398.0)]     # the ramp (far: 108 / 128 from the centre): the waiting points
G21_S = 38.0                                 # the stand distance from Roger (toward the player)


def g21_cycle(r, plan=None, search: bool = False, ticks: int = 9000, fire_d: float = 55.0, tol: float = 0.03,
              dmax: int = 10, x5: int = 100, heal_at: float = 45.0, out: dict | None = None, W=None, S=None,
              close: float = 0.0, pre=None, waits=None):
    """Roger by cycles (FULL_RUN_PLAN 30): OUT on the ramp (far; a step between G21_W's two points whenever a new
    missile flies); IN when he starts a ranged attack (+5 2/3/4): walk to G21_S, R2, aim at the x5 record facing
    the player (g15_target 'f'); FIRE when he comes within fire_d with ctl+0x52 = 0 (the decision: a delay d of
    aimed ticks, or 'S' none; search=True tries d in 0..dmax by fork checkpoints for a x5 hit with no health
    lost, else the first landed shell); then FLEE to the ramp. Recovery A on the ramp under heal_at."""
    import struct
    import segments
    out = {} if out is None else out
    W = W or G21_W
    S = S or G21_S
    node = g21_roger(r)
    R2, SQ = rc.PAD['R2'], rc.PAD['SQUARE']
    cli = r.s._client
    G15_PICK['mode'] = 'f'
    decisions, shots, log, phases = [], [], [], []
    out.update(decisions=decisions, shots=shots, log=log, heals=[], det=[], phases=phases)
    mon = r.monitor
    L = G21Log(r, node, log)
    st = dict(t=0, w=0, nm=0, k=0)

    def tick(pad=0, lx=0x7F, ly=0x7F, tag=''):
        r.set_pad(pad, lx, ly)
        r.step(1)
        st['t'] += 1
        return L.tick(tag)

    def walk(x, z, limit=120, tag='walk'):
        for _ in range(limit):
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 2.0:
                break
            r.stick_toward(x, z, 1.0)
            b, lx, ly = r.pad_state
            tick(0, lx, ly, tag)
        tick(0, tag=tag)

    def rhp():
        return struct.unpack_from('<h', r.s.read(node + 0x34, 4), 0)[0]

    def msave():
        return (mon.tick, mon.last, dict(mon.near), dict(mon.cool))

    def mload(v):
        mon.tick, mon.last, mon.near, mon.cool = v[0], v[1], dict(v[2]), dict(v[3])

    def tgt(i=None):
        recs = [x for x in g14_hullrecs(r, node) if x[0] == '008000' and x[3]]
        if i is None or i >= len(recs):
            return g15_target(r, node)
        return list(recs[i][3])

    def aim(i=None):
        g15_aim(r, node, R2, tgt(i))
        st['t'] += 1
        L.tick('aim')

    def fire(i=None):
        r.set_pad(R2 | SQ)
        r.step(2)
        st['t'] += 2
        for _ in range(8):
            aim(i)

    def settle(i, limit=8):
        for _ in range(limit):
            ye, pe, _d = g15_aim_err(r, node, tgt(i))
            if abs(ye) < 0.02 and abs(pe) < 0.02:
                return True
            aim(i)
        return False

    def decide2():
        """Each x5 record facing the player (best first) as the aim: settle on it, fire; the first x5 wins, else
        the first landed record, else 'S'."""
        cli.call('checkpoint_save', name='g21c', timeout=60)
        ms, lg, t0 = msave(), len(log), st['t']
        h0, p0 = rhp(), mon.read().hp
        faces = g21_faces(r, node)
        order = sorted([j for j in range(len(faces['recs'])) if faces['recs'][j][2] > 0],
                       key=lambda j: (-faces['recs'][j][1], -faces['recs'][j][2]))
        det, landed, found = [], None, 'S'
        out['det'].append((t0, det, faces))
        cands = [(i, 0) for i in ([None] + order)[:7]]
        if waits:      # GUIDED-23: each record also after `e` more aimed ticks (the x5 depends on his pose)
            first = [pre] + [j for j in order if j != pre][:3]
            cands = [(i, e) for i in first for e in waits]
        for i, e in cands:
            cli.call('checkpoint_restore', name='g21c', timeout=60)
            g15_refresh(r)
            mload(ms)
            st['t'] = t0
            ok = settle(i) if i is not None else True
            for _ in range(e):
                aim(i)
            fire(i)
            dh, dp = h0 - rhp(), p0 - mon.read().hp
            det.append((i, e, ok, dh, dp))
            if dh >= x5 and dp <= 0:
                found = f'{i}/{e}' if waits else i
                break
            if landed is None and dh > 0 and dp <= 0:
                landed = f'{i}/{e}' if waits else i
        if found == 'S' and landed is not None:
            found = landed
        cli.call('checkpoint_restore', name='g21c', timeout=60)
        g15_refresh(r)
        mload(ms)
        del log[lg:]
        L.last = None
        st['t'] = t0
        return found

    def decide():
        cli.call('checkpoint_save', name='g21c', timeout=60)
        ms, lg, t0 = msave(), len(log), st['t']
        h0, p0 = rhp(), mon.read().hp
        det, landed, found = [], None, 'S'
        out['det'].append((t0, det, g21_faces(r, node)))
        for d in range(dmax + 1):
            cli.call('checkpoint_restore', name='g21c', timeout=60)
            g15_refresh(r)
            mload(ms)
            st['t'] = t0
            for _ in range(d):
                aim()
            fire()
            dh, dp = h0 - rhp(), p0 - mon.read().hp
            det.append((d, dh, dp))
            if dh >= x5 and dp <= 0:
                found = d
                break
            if landed is None and dh > 0 and dp <= 0:
                landed = d
        if found == 'S' and landed is not None:
            found = landed
        cli.call('checkpoint_restore', name='g21c', timeout=60)
        g15_refresh(r)
        mload(ms)
        del log[lg:]
        L.last = None
        st['t'] = t0
        return found

    def free():
        return r.rows[-1]['m1F0'] in (0, 1, 2, 3, 4, 5, 6, 7)

    with r.calm():
        walk(*W[0], limit=200, tag='out')
        while st['t'] < ticks:
            rs = g21_rs(r, node)
            if rs['php'] <= 0 or rs['hp'] <= 0:
                break
            # OUT: on the ramp, dodge each new missile by a step to the other waiting point
            nm = len(g21_missiles(r))
            if not free():
                tick(0, tag='hit')
                st['nm'] = nm
                continue
            if rs['php'] <= heal_at and r.s.read(0x810C80, 8)[2]:
                try:
                    hv = segments.use_healing(r, 0x1E, clips=segments.A17_CLIPS)
                except Exception as exc:  # noqa: BLE001
                    hv = 'failed: ' + str(exc)[:120]
                out['heals'].append((st['t'], hv))
                g15_refresh(r)
                continue
            if nm > st['nm']:
                st['w'] ^= 1
                walk(*W[st['w']], tag='dodge')
                st['nm'] = len(g21_missiles(r))
                continue
            st['nm'] = nm
            prev, st['mv'] = st.get('mv'), rs['mv']
            if not (rs['st'] == 1 and rs['mv'] == 0 and prev in (2, 3, 4) and rs['c52'] == 0):
                tick(0, tag='out')
                continue
            # IN: Roger rests after a ranged attack; to `S` from him toward the player
            phases.append(('in', st['t'], prev, rs['hp']))
            px, pz = rs['ppos'][0], rs['ppos'][2]
            gx, gz = rs['rpos'][0], rs['rpos'][2]
            n = math.hypot(px - gx, pz - gz) or 1.0
            walk(gx + (px - gx) * S / n, gz + (pz - gz) * S / n, tag='in')
            for _ in range(25):
                tick(R2, tag='r2')
            fired = False
            near = False
            for _ in range(1500):
                rs = g21_rs(r, node)
                if rs['php'] <= 0 or r.rows[-1]['m1F0'] != 0x32:
                    break
                if close and rs['st'] == 2 and not near:
                    # down: walk in to `close` from him, R2 again (the next shell from inside the spread)
                    near = True
                    px, pz = rs['ppos'][0], rs['ppos'][2]
                    gx, gz = rs['rpos'][0], rs['rpos'][2]
                    n = math.hypot(px - gx, pz - gz) or 1.0
                    walk(gx + (px - gx) * close / n, gz + (pz - gz) * close / n, tag='close')
                    for _ in range(25):
                        tick(R2, tag='r2')
                    phases.append(('close', st['t'], g21_rs(r, node)))
                    continue
                ye, pe, _d = g15_aim_err(r, node, tgt(pre))      # GUIDED-23: `pre` pre-aims one record from the R2
                if rs['st'] == 1 and rs['c52'] == 0 and rs['d'] <= (close + 8 if near else fire_d) and \
                        abs(ye) < tol and abs(pe) < tol:
                    d = decide2() if search else (plan[st['k']] if plan is not None and st['k'] < len(plan) else 0)
                    decisions.append(d)
                    st['k'] += 1
                    if d == 'S':
                        aim()
                        continue
                    if isinstance(d, str):          # 'i/e': record i after e more aimed ticks (GUIDED-23)
                        a_, e_ = d.split('/')
                        d = None if a_ == 'None' else int(a_)
                        if d is not None:
                            settle(d)
                        for _ in range(int(e_)):
                            aim(d)
                    elif d is not None:
                        settle(d)
                    h0 = rhp()
                    fire(d)
                    shots.append((st['t'], h0 - rhp(), rs['d'], mon.read().hp, g15_pools(r)[0]))
                    fired = True
                    if close and not near:
                        continue
                    break
                if rs['st'] == 2 and not close:
                    break
                aim(pre)
            phases.append(('flee', st['t'], fired, g21_rs(r, node)['hp'], mon.read().hp))
            for _ in range(200):
                if free():
                    break
                tick(0, tag='hit')
            st['w'] = 0
            walk(*W[0], limit=200, tag='flee')
            st['nm'] = len(g21_missiles(r))
        r.set_pad(0)
    out.update(t=st['t'], end=g21_rs(r, node))
    return out


def g21_cyc(r, res, args) -> None:
    """GUIDED-21: g21_cycle from a state on the ramp; arg 'search[:ticks]' or a plan 'd,d,S,...'."""
    rc.use_sixteenth_sampler(r)
    a = args.arg or 'search'
    if a.startswith('search'):
        bits = a.split(':')
        g21_cycle(r, search=True, out=res, ticks=int(bits[1]) if len(bits) > 1 else 9000,
                  S=float(bits[2]) if len(bits) > 2 else None, fire_d=float(bits[3]) if len(bits) > 3 else 55.0,
                  tol=float(bits[4]) if len(bits) > 4 else 0.03,
                  pre=int(bits[5]) if len(bits) > 5 and bits[5] != '' else None,
                  waits=[int(v) for v in bits[6].split('.')] if len(bits) > 6 else None)
    elif a.startswith('P:'):     # GUIDED-23: 'P:S:pre:d,d,...' (the plan with the search's stand distance and pre-aim)
        _p, s_, pre_, ds = a.split(':', 3)
        g21_cycle(r, plan=[v if v == 'S' or '/' in v else int(v) for v in ds.split(',')], out=res, S=float(s_),
                  pre=int(pre_) if pre_ else None)
    else:
        g21_cycle(r, plan=[v if v == 'S' or '/' in v else int(v) for v in a.split(',')], out=res)


# ---- GUIDED-22: back into the plane for ammunition (FULL_RUN_PLAN 31) ----------------------------------------
G22_TO_HULL = [(702.0, 930.0), (696.0, 900.0), (705.0, 880.0), (716.0, 868.0)]


def g22_replane(r, res, args) -> None:
    """GUIDED-22: from g42's end (AREA14 outside the plane after [4]'s script): idle arg ticks (default 0), the hull
    line from (702, 930), the cabin climb, the ramp into AREA18; then every pickup record and live creature there."""
    import segments
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    res['at0'] = _g19_vit(r, 'start')
    try:
        segments.g41_go(r, int(args.arg or 0), G22_TO_HULL)
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:200]
    res['arrive'] = _g19_vit(r, 'arrive')
    res['area'] = r.rows[-1]['area4']
    res['bad'] = [dict(k=e['kind'], t=e.get('tick'), hp=e.get('hp')) for e in r.monitor.events if e['kind'] in ('hit', 'infected')]
    if r.rows[-1]['area4'][:2] == '12':
        g17_items(r, res, args)
        res['other'] = [o for o in res['other'] if o.get('hp', 0) > 0 and o['beh'] in (hex(segments.BUG), hex(segments.GUNNER))]


def g22_search(r, res, args) -> None:
    """GUIDED-22: from g42's end, a fork checkpoint, then for each wait (arg 'w,w,...'; default 0..600 by 50):
    the wait and g41_go along G22_TO_HULL into AREA18; the hits, the vitals and the beasts' places at the start."""
    import segments
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    rc.a13_settle(r, 3)
    sn = r.monitor.read()
    res['beasts'] = [(s, hex(b), h, [round(v) for v in p]) for s, b, h, p in sn.actors
                     if h > 0 and math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])) < 200]
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g22', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    waits = [int(v) for v in (args.arg or ','.join(str(v) for v in range(0, 601, 50))).split(',')]
    out = res.setdefault('waits', [])
    for wait in waits:
        cli.call('checkpoint_restore', name='g22', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        rec = dict(wait=wait)
        try:
            segments.g41_go(r, wait, G22_TO_HULL)
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:120]
        rec['end'] = _g19_vit(r, 'end')
        rec['area'] = r.rows[-1]['area4']
        rec['ticks'] = len(r.rows) - n0
        rec['bad'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at')) for e in mon.events[n_ev:] if e['kind'] in ('hit', 'infected')]
        out.append(rec)
        if not rec['bad'] and 'err' not in rec and rec['area'][:2] == '12':
            break


def g22_beats(r, res, args) -> None:
    """GUIDED-22: run segment beats in turn (arg 'beat,beat,...'; EXTRA_BEATS names or segments functions), the
    vitals, shells, rifle reserve and live creatures within 60 after each; stops at the first error."""
    import struct
    import segments
    rc.use_sixteenth_sampler(r)
    out = res.setdefault('beats', [])
    for b in [b for b in (args.arg or '').split(',') if b]:
        n_ev = len(r.monitor.events)
        rec = dict(beat=b, t0=len(r.rows))
        try:
            (segments.EXTRA_BEATS.get(b) or getattr(segments, b))(r)
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:200]
        rec['vit'] = _g19_vit(r, b)
        rec['ticks'] = len(r.rows) - rec['t0']
        rec['shells'] = segments.shells(r)
        rec['reserve'] = struct.unpack_from('<h', r.s.read(0x810CB4, 4))[0]
        rec['area'] = r.rows[-1]['area4']
        rec['bad'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at'), e.get('near')) for e in r.monitor.events[n_ev:]
                      if e['kind'] in ('hit', 'infected')]
        sn = r.monitor.read()
        rec['near'] = [(s, hex(bh), h, [round(v) for v in p]) for s, bh, h, p in sn.actors
                       if h > 0 and math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])) < 60]
        out.append(rec)
        if 'err' in rec:
            break


def g22_menu(r, res, args) -> None:
    """GUIDED-22: the refill's menu: (optional beats 'b,b|') a04_use at the refill, then a pad plan (arg after '|':
    'K:N' = press key K (or 0 for none) and step N ticks, ',' separated), logging every tick's ui, spad, action,
    the reserve, the magazine, hp and the 0x810E74 edge mask."""
    import struct
    import segments
    rc.use_sixteenth_sampler(r)
    beats, _, plan = (args.arg or '').partition('|')
    for b in [b for b in beats.split(',') if b]:
        (segments.EXTRA_BEATS.get(b) or getattr(segments, b))(r)
    res['before'] = _g19_vit(r, 'before')
    log = res.setdefault('log', [])

    def rec(tag):
        row = r.rows[-1]
        cb = struct.unpack_from('<h', r.s.read(0x810CB4, 4))[0]
        mag = r.s.read(0x810C60, 4)[2]
        e74 = struct.unpack_from('<H', r.s.read(0x810E74, 4))[0]
        log.append((len(r.rows), tag, row['ui'], row['spad'][:8], row['m1F0'], cb, mag, hex(e74), row.get('hp')))
    with r.calm():
        x, z = segments.G45_REFILL
        rc.a04_use(r, x, z, math.pi / 2, lambda row: not rc.in_control(row))
        rec('use')
        for st in [s for s in plan.split(',') if s]:
            k, n = st.split(':')
            if k != '0':
                r.press(k, 2)
                rec('press ' + k)
            for _ in range(int(n)):
                r.step(1)
                rec('')
    res['after'] = _g19_vit(r, 'after')


def g22_g2jump(r, res, args) -> None:
    """GUIDED-22: from AREA18's arrival: the slide, the hold wait (arg 'wait;sx:sz'; default 0;452:222), the climb,
    recovery A g[2] (box slot 25), then the jump north from (sx, sz) facing -z, Cross at z <= 213.5, steered to
    (sx, 175); the vitals and the bugs after each step."""
    import segments
    rc.use_sixteenth_sampler(r)
    wait, _, pt = (args.arg or '0;452:222').partition(';')
    sx, sz = (float(v) for v in pt.split(':'))
    steps = res.setdefault('steps', [])

    def note(tag):
        sn = r.monitor.read()
        steps.append(dict(vit=_g19_vit(r, tag), t=len(r.rows), bugs=[[round(v) for v in p] for s, b, h, p in sn.actors
                                                                     if h > 0 and b == segments.BUG]))
    try:
        segments.g42_slide(r)
        r.until(lambda row: row['m1F0'] not in (0x31, 0x33), 300)
        r.set_pad(0)
        r.idle(int(wait))
        segments.g42_climb(r)
        note('climb')
        rc.a04_go(r, segments.G45_G2_WAY, tol=1.2, limit=300)
        segments.box_take(r, segments.A18_BOX_G2, 444.2, 228.0, 445.3, 227.2, segments.G45_G2)
        note('g2')
        rc.a04_go(r, [(sx, sz)], tol=1.0, limit=200)
        jump_dir(r, {}, 'jump', sx, sz, math.pi, lambda row: row['pos'][2] <= 213.5, sx, 175.0)
        note('jump')
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:200]
        note('err')
    res['bad'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at')) for e in r.monitor.events if e['kind'] in ('hit', 'infected')]


def g23_s29search(r, res, args) -> None:
    """GUIDED-23: from the AREA14 cabin floor (entry 1 after the AREA18 re-entry line), a fork checkpoint, then for
    each wait (arg 'w,w,...'; default 0..800 by 100): idle the wait in the cabin, then _g44_out and _g44_ride; the
    hits, the vitals, the beasts' places after the wait. Stops at the first hit-free try that reaches AREA17."""
    import segments
    rc.use_sixteenth_sampler(r, owners=rc.A14_OWNERS)
    segments.g44_arrive(r)
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g23', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    waits = [int(v) for v in (args.arg or ','.join(str(v) for v in range(0, 801, 100))).split(',')]
    out = res.setdefault('waits', [])
    for wait in waits:
        cli.call('checkpoint_restore', name='g23', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        rec = dict(wait=wait)
        r.set_pad(0)
        r.idle(wait)
        sn = mon.read()
        rec['beasts'] = [[round(v) for v in p] for s, b, h, p in sn.actors
                         if h > 0 and math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])) < 250]
        try:
            segments.g44_out(r)
            if r.rows[-1].get('hp', 1) <= 0:
                raise RuntimeError('dead')
            segments.g44_ride(r)
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:120]
        rec['end'] = _g19_vit(r, 'end')
        rec['area'] = r.rows[-1]['area4']
        rec['ticks'] = len(r.rows) - n0
        rec['bad'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at')) for e in mon.events[n_ev:] if e['kind'] in ('hit', 'infected')]
        out.append(rec)
        if not rec['bad'] and 'err' not in rec and rec['area'][:2] == '11':
            break


# ---- GUIDED-24: Roger, the searched cycle (FULL_RUN_PLAN 33) ---------------------------------------------------
# OUT on the ramp (far: 101..128 from the centre); every missile launch is a decision: which ramp point to stand
# on, searched by fork checkpoints (no health lost and still on the ramp over the next G48_H ticks). The ramp runs
# along the line from the centre, so a missile from Roger pushes the player along it; the deaths (GUIDED-23) came
# from fixed steps. IN when he rests after a ranged attack: to the disc's edge, R2, pre-aim, the searched shell.
G48_LINE = [(361.0, 357.0), (364.5, 368.5), (366.5, 376.5), (369.0, 387.0), (372.0, 398.0), (375.0, 407.5),
            (377.5, 416.0)]     # the ramp's middle line from the disc's edge (index 0, near) up; 1.. far (101..151)
G48_DISC = [(348.0, 355.0), (378.0, 348.0), (335.0, 352.0), (390.0, 340.0)]   # beside the ramp's line (near)
G48_H = 200


def g48_fight(r, plan=None, search: bool = False, ticks: int = 16000, stand: float = 0.0, fire_d: float = 55.0,
              tol: float = 0.05, pre: int = 1, waits=(0, 4, 8, 12), x5: int = 100, heal_at: float = 40.0,
              out: dict | None = None, dodge: int = 1, disc: int = 1, anti: float = 78.0, r2_lead: int = 40,
              kite: float = 85.0, face: int = 30, hold_d: float = 42.0):
    """Roger by cycles (FULL_RUN_PLAN 33). OUT on the ramp: each new missile is a decision 'mK' (stand on G48_W[K]);
    IN when he rests after a ranged attack with ctl+0x52 = 0: to G48_EDGE (and on to `stand` from him when > 0),
    R2 25 ticks, pre-aim hull record `pre`; FIRE when he is within fire_d with ctl+0x52 = 0 and the aim error under
    tol: the decision 'i/e' (record i after e more aimed ticks). Decisions are searched by fork checkpoints
    (search=True) or taken from `plan` in order (one list, both kinds). Recovery A when health <= heal_at, free and
    no missile flies. Ends when Roger's HP is 0, the player dies, or after `ticks`."""
    import struct
    import segments
    out = {} if out is None else out
    node = g21_roger(r)
    R2, SQ = rc.PAD['R2'], rc.PAD['SQUARE']
    cli = r.s._client
    G15_PICK['mode'] = 'f'
    decisions, shots, phases, hits, heals, det = [], [], [], [], [], []
    out.update(decisions=decisions, shots=shots, phases=phases, hits=hits, heals=heals, det=det)
    mon = r.monitor
    st = dict(t=0, k=0, w=0, nm=0, php=mon.read().hp, mv=None)

    def note():
        hp = mon.read().hp
        if hp < st['php'] - 0.5:
            rs = g21_rs(r, node)
            hits.append((st['t'], round(st['php'] - hp), rs['ppos'], rs['m'], f"{rs['st']}/{rs['mv']}"))
        st['php'] = hp

    def tick(pad=0, lx=0x7F, ly=0x7F):
        r.set_pad(pad, lx, ly)
        r.step(1)
        st['t'] += 1
        note()

    def toward(x, z):
        r.stick_toward(x, z, 1.0)
        _b, lx, ly = r.pad_state
        tick(0, lx, ly)

    def go(x, z):
        """One tick toward (x, z) (stand when within 2; half stick within 8: a full stick overshoots and turns)."""
        p = r.rows[-1]['pos']
        dd = math.hypot(p[0] - x, p[2] - z)
        if dd >= 2.0:
            r.stick_toward(x, z, 1.0 if dd > 8 else 0.5)
            _b, lx, ly = r.pad_state
            tick(0, lx, ly)
        else:
            tick(0)

    def line_go(j):
        """One tick along G48_LINE toward index j (through the points between: the ramp is 8..12 wide)."""
        p = r.rows[-1]['pos']
        n = min(range(len(G48_LINE)), key=lambda k: math.dist((p[0], p[2]), G48_LINE[k]))
        if n != j and math.dist((p[0], p[2]), G48_LINE[n]) < 3.0:
            n += 1 if j > n else -1
        elif n != j and abs(j - n) > 1:
            n += 1 if j > n else -1
        go(*G48_LINE[n])

    def line_walk(j, limit=300):
        for _ in range(limit):
            p = r.rows[-1]['pos']
            if math.dist((p[0], p[2]), G48_LINE[j]) < 2.0 or mon.read().hp <= 0:
                return
            line_go(j)

    def on_ramp():
        p = r.rows[-1]['pos']
        return p[1] > 222.0 or min(math.dist((p[0], p[2]), G48_LINE[k]) for k in range(1, len(G48_LINE))) < 5.0

    def pos_go(c):
        """One tick toward candidate c: 0..6 a G48_LINE point, 10+k the disc point G48_DISC[k] (by the ramp's foot,
        G48_LINE[0], between the two)."""
        if c < 10:
            p = r.rows[-1]['pos']
            if c > 0 and not on_ramp() and math.dist((p[0], p[2]), G48_LINE[0]) >= 3.0:
                go(*G48_LINE[0])
            else:
                line_go(c)
        elif on_ramp():
            line_go(0)
        else:
            go(*G48_DISC[c - 10])

    def walk(x, z, limit=160):
        for _ in range(limit):
            p = r.rows[-1]['pos']
            if math.hypot(p[0] - x, p[2] - z) < 2.0 or mon.read().hp <= 0:
                return
            toward(x, z)

    def rhp():
        return struct.unpack_from('<h', r.s.read(node + 0x34, 4), 0)[0]

    def msave():
        return (mon.tick, mon.last, dict(mon.near), dict(mon.cool), dict(st), len(hits))

    def mload(v):
        mon.tick, mon.last, mon.near, mon.cool = v[0], v[1], dict(v[2]), dict(v[3])
        st.update(v[4])
        del hits[v[5]:]

    def restore(ms):
        cli.call('checkpoint_restore', name='g48c', timeout=60)
        g15_refresh(r)
        mload(ms)

    def tgt(i=None):
        recs = [x for x in g14_hullrecs(r, node) if x[0] == '008000' and x[3]]
        if i is None or i >= len(recs):
            return g15_target(r, node)
        return list(recs[i][3])

    def aim(i=None):
        g15_aim(r, node, R2, tgt(i))
        st['t'] += 1
        note()

    def settle(i, limit=8):
        for _ in range(limit):
            ye, pe, _d = g15_aim_err(r, node, tgt(i))
            if abs(ye) < 0.02 and abs(pe) < 0.02:
                return
            aim(i)

    def shoot(i, e):
        settle(i)
        for _ in range(e):
            aim(i)
        r.set_pad(R2 | SQ)
        r.step(2)
        st['t'] += 2
        note()
        for _ in range(8):
            aim(i)

    def take(kind):
        """The next decision of `kind` ('m' a dodge, 's' a shell) from the plan."""
        if plan is None or st['k'] >= len(plan):
            raise RuntimeError(f'plan exhausted at decision {st["k"]} ({kind}) t {st["t"]}')
        d = plan[st['k']]
        if (d[0] == 'm') != (kind == 'm'):
            raise RuntimeError(f'plan decision {st["k"]} is {d}, the fight asks for {kind} at t {st["t"]}')
        return d

    def decide_shell():
        cli.call('checkpoint_save', name='g48c', timeout=60)
        ms = msave()
        h0, p0, d0 = rhp(), mon.read().hp, g21_rs(r, node)['d']
        faces = g21_faces(r, node)
        order = sorted([j for j in range(len(faces['recs'])) if faces['recs'][j][2] > 0],
                       key=lambda j: (-faces['recs'][j][1], -faces['recs'][j][2]))
        first = [pre] + [j for j in order if j != pre][:3]
        found, landed, tried = 'S', None, []
        for i in first:
            for e in waits:
                restore(ms)
                shoot(i, e)
                dh, dp = h0 - rhp(), p0 - mon.read().hp
                tried.append((i, e, dh, round(dp)))
                if dh >= x5 and dp <= 0:
                    found = f'{i}/{e}'
                    break
                if landed is None and dh > 0 and dp <= 0:
                    landed = f'{i}/{e}'
            if found != 'S':
                break
        if found == 'S' and landed is not None and d0 <= hold_d:
            found = landed           # no x5 now: aim on and search again next tick while he is beyond hold_d
        restore(ms)
        det.append(('s', ms[4]['t'], found, tried[-4:]))
        return found

    def decide_dodge():
        cli.call('checkpoint_save', name='g48c', timeout=60)
        ms = msave()
        p0 = mon.read().hp
        live = {k for k, _p in g21_missiles(r)}
        cands = [st['w']] + [j for j in (10, 11, 12, 13, 1, 4, 6) if j != st['w']]
        best, tried = None, []
        for j in cands:
            restore(ms)
            miny, after, seen = 999.0, 0, set(live)
            for _ in range(G48_H):
                pos_go(j)
                miny = min(miny, r.rows[-1]['pos'][1])
                if mon.read().hp < p0 - 0.5 or miny < 215:
                    break
                now = {k for k, _p in g21_missiles(r)}
                if not seen:
                    seen = set(now)
                    continue
                if not seen & now:
                    after += 1
                    if after > 15:
                        break
            dp = round(p0 - mon.read().hp)
            tried.append((j, dp, round(miny)))
            key = (miny < 215, dp)
            if best is None or key < best[0]:
                best = (key, j)
            if dp <= 0 and miny >= 215:
                break
        restore(ms)
        det.append(('m', ms[4]['t'], best[1], tried))
        return f'm{best[1]}'

    def engage():
        """R2 25 ticks, pre-aim record `pre`; the shell when he is within fire_d with ctl+0x52 = 0 and the aim
        settled. Returns the shot (t, damage, d, health) or None (hit, he went down by other means, or no gate).
        Facing away (after a reposition), `face` ticks of stick toward him first: R2 alone turns about 0.02 a tick."""
        for _ in range(face):
            rs = g21_rs(r, node)
            px, pz, qx, qz = rs['ppos'][0], rs['ppos'][2], rs['rpos'][0], rs['rpos'][2]
            err = (math.atan2(qx - px, qz - pz) - r.rows[-1]['yaw'] + math.pi) % (2 * math.pi) - math.pi
            if abs(err) <= 0.25:
                break
            r.stick_toward(qx, qz, 0.5)
            _b, lx, ly = r.pad_state
            tick(0, lx, ly)
        for _ in range(25):
            tick(R2)
        for _ in range(1500):
            rs = g21_rs(r, node)
            if rs['php'] <= 0 or r.rows[-1]['m1F0'] != 0x32 or rs['st'] == 2 or rs['hp'] <= 0:
                break
            ye, pe, _d = g15_aim_err(r, node, tgt(pre))
            if rs['f'] % 24 == 0:
                phases[-1].append((st['t'], rs['mv'], rs['d'], rs['c52'], round(ye, 2), round(pe, 2)))
            if rs['st'] == 1 and rs['c52'] == 0 and rs['d'] <= fire_d and abs(ye) < tol and abs(pe) < 2 * tol:
                d = decision('s')
                if d == 'S':
                    aim(pre)
                    continue
                a_, e_ = d.split('/')
                h0 = rhp()
                shoot(int(a_), int(e_))
                shot = (st['t'], h0 - rhp(), rs['d'], round(mon.read().hp))
                shots.append(shot)
                phases[-1].append(('shot',) + shot)
                return shot
            aim(pre)
        phases[-1].append(('noshot', st['t'], round(mon.read().hp)))
        return None

    def reposition():
        """After a knockdown shell, on the disc: run to the point `anti` from the centre on the far side from him
        (round him at 40 when he stands in the way), then stand until he is up with ctl+0x52 <= r2_lead."""
        for _ in range(60):
            if free():
                break
            tick(0)
        rs = g21_rs(r, node)
        qx, qz = rs['rpos'][0], rs['rpos'][2]
        px, pz = rs['ppos'][0], rs['ppos'][2]
        ux, uz = 340.0 - qx, 270.0 - qz
        n = math.hypot(ux, uz)
        if n < 15:
            ux, uz, n = px - 340.0, pz - 270.0, math.hypot(px - 340.0, pz - 270.0) or 1.0
        ux, uz = ux / n, uz / n
        tx, tz = 340.0 + anti * ux, 270.0 + anti * uz
        vx, vz = tx - px, tz - pz
        L2 = vx * vx + vz * vz or 1.0
        k = max(0.0, min(1.0, ((qx - px) * vx + (qz - pz) * vz) / L2))
        if math.hypot(px + k * vx - qx, pz + k * vz - qz) < 40:
            sx, sz = -uz, ux
            if (px - qx) * sx + (pz - qz) * sz < 0:
                sx, sz = -sx, -sz
            walk(340.0 + anti * sx, 270.0 + anti * sz, limit=150)
        walk(tx, tz, limit=150)
        phases[-1].append(('repo', st['t'], [round(tx), round(tz)], g21_rs(r, node)['d']))
        seen = False
        for _ in range(600):
            rs = g21_rs(r, node)
            seen = seen or rs['st'] == 2 or rs['c52'] > 0
            if rs['hp'] <= 0 or rs['php'] <= 0 or (seen and rs['st'] == 1 and rs['c52'] <= r2_lead):
                break
            if rs['d'] < kite and free():
                # keep away round the circle `anti` (he chases at 0.8, the player runs about 1.5)
                px, pz, qx, qz = rs['ppos'][0], rs['ppos'][2], rs['rpos'][0], rs['rpos'][2]
                ap, aq = math.atan2(px - 340.0, pz - 270.0), math.atan2(qx - 340.0, qz - 270.0)
                sgn = 1.0 if math.sin(ap - aq) >= 0 else -1.0
                a2 = ap + sgn * 0.6
                go(340.0 + anti * math.sin(a2), 270.0 + anti * math.cos(a2))
                continue
            tick(0)

    def free():

        return r.rows[-1]['m1F0'] in (0, 1, 2, 3, 4, 5, 6, 7)

    def decision(kind):
        d = (decide_dodge() if kind == 'm' else decide_shell()) if search else take(kind)
        decisions.append(d)
        st['k'] += 1
        return d

    with r.calm():
        st['w'] = 1
        line_walk(1)
        while st['t'] < ticks:
            rs = g21_rs(r, node)
            if rs['php'] <= 0 or rs['hp'] <= 0 or rs['ppos'][1] < 200:
                break
            nm = len(g21_missiles(r))
            if not free():
                tick(0)
                st['nm'] = nm
                continue
            if rs['php'] <= heal_at and nm == 0 and r.s.read(0x810C80, 8)[2]:
                try:
                    hv = segments.use_healing(r, 0x1E, clips=segments.A17_CLIPS)
                except Exception as exc:  # noqa: BLE001
                    hv = 'failed: ' + str(exc)[:120]
                heals.append((st['t'], hv))
                g15_refresh(r)
                st['php'] = mon.read().hp
                continue
            prev, st['mv'] = st['mv'], rs['mv']
            if dodge and (nm > st['nm'] or (dodge > 1 and rs['mv'] in (3, 4) and prev not in (3, 4) and on_ramp())):
                st['w'] = int(decision('m')[1:])     # a launch, or a missile attack starting while on the ramp
            st['nm'] = nm
            if rs['st'] == 1 and rs['mv'] == 0 and prev in (2, 3, 4) and rs['c52'] == 0:
                phases.append(['in', st['t'], prev, rs['hp'], round(rs['php']), st['w']])
                if on_ramp():
                    line_walk(0)
                rs = g21_rs(r, node)
                phases[-1].append(('edge', st['t'], f"{rs['st']}/{rs['mv']}", rs['d']))
                if stand > 0:
                    px, pz, qx, qz = rs['ppos'][0], rs['ppos'][2], rs['rpos'][0], rs['rpos'][2]
                    n = math.hypot(px - qx, pz - qz) or 1.0
                    if n > stand:
                        walk(qx + (px - qx) * stand / n, qz + (pz - qz) * stand / n, limit=120)
                fired = engage()
                while fired and disc and rhp() > 0 and mon.read().hp > 0:
                    reposition()
                    fired = engage()
                for _ in range(200):
                    if free():
                        break
                    tick(0)
                if rhp() > 0 and mon.read().hp > 0:
                    st['w'] = 1
                    walk(*G48_LINE[0])
                    line_walk(1)
                st['nm'] = len(g21_missiles(r))
                phases[-1].append(('out', st['t']))
                continue
            pos_go(st['w'])
        r.set_pad(0)
    out.update(t=st['t'], end=g21_rs(r, node))
    return out


def g48_scout(r, res, args) -> None:
    """GUIDED-24: g48_fight from g46's end; arg 'search[:key=val,...]' or 'P:d,d,...[:key=val,...]' (a plan).
    The log goes to fight.json in the scout folder; res keeps the summary."""
    import json
    from pathlib import Path
    rc.use_sixteenth_sampler(r)
    a = args.arg or 'search'
    kw = {}
    head, _s, rest = a.partition(':')
    if head == 'P':
        plan, _s, rest = rest.partition(':')
        kw['plan'] = plan.split(',') if plan else []
    else:
        kw['search'] = True
    for kv in [v for v in rest.split(',') if '=' in v]:
        k, v = kv.split('=')
        kw[k] = tuple(int(x) for x in v.split('.')) if k == 'waits' else \
            (int(v) if k in ('pre', 'ticks', 'x5', 'dodge', 'disc', 'r2_lead', 'face') else float(v))
    o: dict = {}
    try:
        g48_fight(r, out=o, **kw)
    finally:
        out = Path(__file__).resolve().parents[2] / 'build/guided_scout' / args.name
        (out / 'fight.json').write_text(json.dumps(o, indent=0, default=str) + '\n')
        res['summary'] = dict(t=o.get('t'), decisions=o.get('decisions'), shots=o.get('shots'),
                              heals=o.get('heals'), nhits=len(o.get('hits', [])),
                              hits=o.get('hits', [])[-8:], end=o.get('end'))


def g48_after(r, res, args) -> None:
    """GUIDED-24: from a state just after Roger's death (g48_fight's end): wait for control (40 ticks held), the
    pickups and the pool, then take arg 'x,z,yaw;...' in turn (segments.take_item; the stand point and the
    facing), the vitals and the live grid (grid.bin) at the end."""
    import segments
    rc.use_sixteenth_sampler(r)
    f0 = r.rows[-1]['f']
    with r.calm():
        r.set_pad(0)
        r.until(lambda row: len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:]), 3000)
    res['control'] = dict(ticks=r.rows[-1]['f'] - f0, at=where(r), f805=r.s.read(0x810804, 4)[1])
    g17_items(r, res, args)
    res['items'] = [i for i in res['items'] if i['st'][0]]
    res['other'] = [o for o in res['other'] if o['hp'] > 0][:12]
    got = res.setdefault('took', [])
    for spec in [v for v in (args.arg or '').split(';') if v]:
        x, z, yaw = (float(v) for v in spec.split(','))
        try:
            ok = segments.take_item(r, x, z, yaw, spec)
        except Exception as exc:  # noqa: BLE001
            ok = 'err ' + str(exc)[:160]
        got.append((spec, ok, where(r), r.s.read(0x810C60, 0x60).hex()))
    res['vit'] = _g19_vit(r, 'end')
    g18_grid(r, res, args)


# ---- GUIDED-25: S30 (3), the east ring, the Major, the harness, the cable (FULL_RUN_PLAN 34) -------------------
def g49_flags(r) -> dict:
    """The AREA17 post-fight bytes: D_00810784..88 ([33] / [34]), D_00810805..07, D_00810835 (the cable's end), the
    items C64 0x18 (harness), 0x28 (bomb), 0x2B (disk), 0x2C (knife), 0x3A / 0x3B (tags 14 / 15), heal counts."""
    c = r.s.read(0x810C60, 0x60)
    return dict(f784=r.s.read(0x810784, 4).hex(), f805=r.s.read(0x810804, 4).hex(), f835=r.s.read(0x810834, 4)[1],
                items={hex(k): c[k + 4] for k in (0x18, 0x28, 0x2B, 0x2C, 0x3A, 0x3B)},
                heal=list(r.s.read(0x810C80, 8)[2:7]))


def g49_east(r, res, args) -> None:
    """GUIDED-25: from g47's end: the disc to the ramp, up its middle line, east along the north arc, the drop onto
    the ring, the ring south-east to the east ring (segments.a17_line). Logs the flags at each stage; arg 'areas'
    also copies [33]'s and [34]'s trigger areas (scratch)."""
    import segments as sg
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])

    def mark(what):
        sn = r.monitor.read()
        log.append(dict(what=what, at=where(r), hp=sn.hp, inf=sn.inf, **g49_flags(r)))
    mark('start')
    if 'areas' in (args.arg or ''):
        import struct
        res['area_827530'] = [round(v, 1) for v in struct.unpack('<20f', r.s.read(0x827530, 80))]
        res['area_8283A0'] = [round(v, 1) for v in struct.unpack('<16f', r.s.read(0x8283A0, 64))]
    with r.calm():
        stages = [kv.split('=')[1] for kv in (args.arg or '').split(':') if kv.startswith('stages=')]
        for name, pts in (('disc', sg.A17_DISC_TO_RAMP), ('ramp', sg.A17_RAMP_UP), ('arc', sg.A17_ARC_EAST),
                          ('drop', [sg.A17_DROP]), ('ring', sg.A17_RING_EAST)):
            if stages and name not in stages[0].split(','):
                continue
            sg.a17_line(r, pts)
            mark(name)


def g49_wait_free(r, limit: int = 6000) -> int:
    """Wait (pad 0) until control has held 40 ticks; returns the ticks waited."""
    f0 = r.rows[-1]['f']
    r.set_pad(0)
    r.until(lambda row: len(r.rows) > 40 and all(rc.in_control(x) for x in r.rows[-40:]), limit)
    return r.rows[-1]['f'] - f0


def g49_major(r, res, args) -> None:
    """GUIDED-25: from g47's end: into [33]'s area (the disc's east panel, 410..436 x 235..305), the scene, then
    arg 'x,z;x,z;...' walked in turn (segments.a17_line), a scene waited out after each; the flags at each stage."""
    import segments as sg
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])

    def mark(what, **kw):
        sn = r.monitor.read()
        log.append(dict(what=what, at=where(r), hp=sn.hp, **g49_flags(r), **kw))
    mark('start')
    pts = [tuple(float(v) for v in p.split(',')) for p in (args.arg or '420,270').split(';') if p]
    with r.calm():
        for x, z in pts:
            try:
                sg.a17_line(r, [(x, z)], limit=600)
            except RuntimeError as exc:
                mark(f'walk {x},{z} failed', err=str(exc)[:200])
                raise
            r.step(30)
            w = g49_wait_free(r)
            mark(f'at {x},{z}', waited=w)


def g49_press(r, res, args) -> None:
    """GUIDED-25: a held scene: every N ticks (arg 'BUTTON:N:count') press the button; log spad / action / ui and
    the [34] bytes after each press."""
    rc.use_sixteenth_sampler(r)
    b, n, k = (args.arg or 'CROSS:40:30').split(':')
    log = res.setdefault('log', [])
    with r.calm():
        for i in range(int(k)):
            r.set_pad(0)
            r.step(int(n))
            row = r.rows[-1]
            log.append((row['f'], row['spad'], row['m1F0'], row['ui'], r.s.read(0x810804, 4).hex(), r.s.read(0x810784, 4).hex()))
            if rc.in_control(row) and i > 0:
                break
            r.press(b, 2)
    res['end'] = where(r)
    res['flags'] = g49_flags(r)


def g49_peek(r, res, args) -> None:
    """GUIDED-25: read arg 'addr:len;...' (hex) as floats and bytes (scratch only)."""
    import struct
    for spec in (args.arg or '').split(';'):
        a, n = (int(v, 16) for v in spec.split(':'))
        b = r.s.read(a, n)
        res[spec] = dict(hex=b.hex(), f=[round(v, 2) for v in struct.unpack(f'<{n // 4}f', b)])


def g49_usetest(r, res, args) -> None:
    """GUIDED-25: for each arg 'x,z,yaw;...': approach, face, Cross; log [36]'s +0/+4/+0xB, D_00810807, the player's
    +0xA0..+0xC8 and the inhibit bytes 10 ticks after (stops at the first that takes)."""
    import struct
    rc.use_sixteenth_sampler(r)
    slot = 0x7A5640 + 38 * 0x2F0
    out = res.setdefault('tries', [])
    for spec in (args.arg or '').split(';'):
        x, z, yaw = (float(v) for v in spec.split(','))
        with r.calm():
            rc.approach(r, x, z)
            rc.face(r, yaw)
            pl = r.s.read(0x8102B0, 0x100)
            r.press('CROSS', 2)
            r.step(10)
        b = r.s.read(slot, 0x10)
        row = r.rows[-1]
        out.append(dict(spec=spec, at=where(r), p_a0=[round(v, 2) for v in struct.unpack_from('<4f', pl, 0xA0)],
                        p_b0=[round(v, 2) for v in struct.unpack_from('<4f', pl, 0xB0)],
                        p_c4=round(struct.unpack_from('<f', pl, 0xC4)[0], 3), rec=b.hex(),
                        f807=r.s.read(0x810804, 4).hex(), i6ec=r.s.read(0x8106EC, 4).hex(), spad=row['spad'], m=row['m1F0']))
        if not rc.in_control(row) or b[0xB]:
            break
        rc.settle(r, 20)


def g49_dbg(r, res, args) -> None:
    """GUIDED-25: g22_beats with segments.a17_scene's change log (ui, selector, action) kept in res['scene']."""
    r.scene_log = res.setdefault('scene', [])
    g22_beats(r, res, args)


def g50_walk(r, res, args) -> None:
    """GUIDED-27: a token plan (arg ';'-separated), logged after each token: 'x,z' walk (segments.walk_c),
    'c:yaw' a Cross climb (segments.climb_c), 'j:tx,tz:x<v' a running jump (segments.run_jump; '>' too),
    'w:N' wait N ticks, 'f:yaw' face, 'x:N' Cross then N ticks, 'g' wait for control (a scene),
    'i:x,z,yaw' take an item there (segments.take_item), 'b:name' a segments beat (EXTRA_BEATS)."""
    import segments as sg
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])

    def mark(tok, **kw):
        sn = r.monitor.read()
        log.append(dict(tok=tok, at=where(r), hp=sn.hp, inf=sn.inf, area=r.rows[-1]['area4'], **kw))
    mark('start')
    with r.calm():
        for tok in [t for t in (args.arg or '').split(';') if t]:
            try:
                if tok.startswith('c:'):
                    a = tok[2:].split(':')
                    sg.climb_c(r, float(a[0]), int(a[1]) if len(a) > 1 else 0)
                elif tok.startswith('f:'):
                    sg.face_c(r, float(tok[2:]))
                elif tok.startswith('D:'):          # D:x,z,yaw,area: a door's Use and the load (segments.door_c)
                    a = tok[2:].split(',')
                    sg.door_c(r, float(a[0]), float(a[1]), float(a[2]), a[3])
                elif tok.startswith('G:'):          # G:x,z,tol,mag: route_capture's goto (stuck_ok)
                    a = [float(v) for v in tok[2:].split(',')]
                    r.goto(a[0], a[1], tol=a[2], magnitude=a[3], stuck_ok=True)
                    r.set_pad(0)
                    r.step(2)
                elif tok.startswith('h:'):          # h:x,z,N[,mag]: stick toward (x, z) N ticks, then Cross with it held
                    a = [float(v) for v in tok[2:].split(',')]
                    mag = a[3] if len(a) > 3 else 1.0
                    for _ in range(int(a[2])):
                        r.stick_toward(a[0], a[1], mag)
                        r.step(1)
                    r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
                    r.step(2)
                    r.set_pad(0, r.pad_state[1], r.pad_state[2])
                    for _ in range(30):
                        if r.rows[-1]['m1F0'] in (8, 0x0C):
                            break
                        r.step(1)
                    r.until(lambda row: rc.in_control(row) and row['m1F0'] not in (8, 0x0C, 0x0F), 400)
                    r.set_pad(0)
                    r.step(10)
                elif tok.startswith('w:'):
                    r.set_pad(0)
                    r.step(int(tok[2:]))
                elif tok.startswith('x:'):
                    r.press('CROSS', 2)
                    r.step(int(tok[2:]))
                elif tok == 'g':
                    g49_wait_free(r, 12000)
                elif tok.startswith('i:'):
                    x, z, yaw = (float(v) for v in tok[2:].split(','))
                    sg.take_item(r, x, z, yaw, tok, require=False)
                elif tok.startswith('b:'):
                    sg.EXTRA_BEATS[tok[2:]](r)
                elif tok.startswith('j:'):
                    _, tgt, cond = tok.split(':')
                    tx, tz = (float(v) for v in tgt.split(','))
                    sg.run_jump(r, tx, tz, cond[0], cond[1] == '<', float(cond[2:]))
                else:
                    x, z = (float(v) for v in tok.split(','))
                    sg.walk_c(r, [(x, z)])
            except Exception as exc:  # noqa: BLE001
                mark(tok, err=str(exc)[:200])
                raise
            mark(tok)


def g50_fan(r, res, args) -> None:
    """GUIDED-27: AREA11's fan pair (behaviour 0x827630) logged every tick (+5, +0x28, +0x2E) with the player while
    walking from (329.5, 172) toward (329.5, 140) after arg ticks of waiting (default: segments.a11_fan_exit's
    window)."""
    import struct
    import segments as sg
    rc.use_sixteenth_sampler(r)
    fans = [0x7A5640 + s * 0x2F0 for s in range(64)
            if struct.unpack_from('<I', r.s.read(0x7A5640 + s * 0x2F0 + 0x10, 4))[0] == 0x827630]
    log = res.setdefault('log', [])

    def snap(tag):
        row = r.rows[-1]
        fb = [r.s.read(a, 0x30) for a in fans]
        log.append((tag, row['f'], [round(v, 1) for v in row['pos']], row['m1F0'], row['area'][:6],
                    [(b[5], struct.unpack_from('<h', b, 0x28)[0], b[0x2E], b[4]) for b in fb]))
    with r.calm():
        sg.walk_c(r, [(331.0, 177.0), (329.5, 172.0)], tol=0.8)
        for _ in range(int(args.arg or 0)):
            r.step(1)
            snap('w')
        for _ in range(240):
            r.stick_toward(329.5, 140.0)
            r.step(1)
            snap('go')


def g52_recs(r, near=(88.4, -269.9), radius: float = 40.0) -> list:
    """GUIDED-29: the active-list records (D_00275B5C / D_00275B64, 00184BA0's candidates) within `radius` of
    `near`: +0 / +2 / +3 / +8 / +0xB, the behaviour +0x10, the tuning +0x30 (6 floats), +0xB0 position, +0xC0
    orientation."""
    import struct
    lst = struct.unpack('<I', r.s.read(0x275B5C, 4))[0]
    cnt = struct.unpack('<h', r.s.read(0x275B64, 4)[:2])[0]
    ptrs = list(struct.unpack(f'<{cnt}I', r.s.read(lst, 4 * cnt))) if 0 < cnt < 512 else []
    out = []
    for a in ptrs:
        b = r.s.read(a, 0xD0)
        x, y, z = struct.unpack_from('<3f', b, 0xB0)
        if math.hypot(x - near[0], z - near[1]) > radius:
            continue
        tp = struct.unpack_from('<I', b, 0x30)[0]
        tun = [round(v, 3) for v in struct.unpack('<6f', r.s.read(tp, 24))] if 0x100000 <= tp < 0x2000000 else None
        out.append(dict(a=hex(a), b0=b[0], b2=hex(b[2]), b3=hex(b[3]), b8=b[8], bB=b[0xB], b5=b[5], bD=b[0xD],
                        beh=hex(struct.unpack_from('<I', b, 0x10)[0]), tun=tun,
                        pos=[round(v, 2) for v in (x, y, z)],
                        rot=[round(v, 3) for v in struct.unpack_from('<3f', b, 0xC0)]))
    return out


def g52_vacc(r, res, args) -> None:
    """GUIDED-29: from g50's end: door [9] into the store, the records near the vaccine and 00184BA0's gates; then for
    each arg 'x,z,yaw;...': approach, face (clip 20 accepted), one Cross, 40 ticks of the record's +0xB / the action."""
    import segments as sg
    rc.use_sixteenth_sampler(r)
    sg.door_c(r, 109.0, -246.0, math.pi, '02')
    res['at_store'] = where(r)
    res['recs'] = g52_recs(r)
    res['gates'] = g17_gates(r, 0)
    out = res.setdefault('tries', [])
    for spec in [s for s in (args.arg or '').split(';') if s]:
        x, z, yaw = (float(v) for v in spec.split(','))
        with r.calm():
            try:
                sg.walk_c(r, [(x, z)], tol=0.6)
                sg.face_c(r, yaw, tol=0.06)
            except Exception as exc:  # noqa: BLE001
                out.append(dict(spec=spec, err=str(exc)[:200]))
                continue
            at = where(r)
            yw = r.rows[-1]['yaw']
            r.press('CROSS', 2)
            ms = []
            for _ in range(40):
                row = r.step(1)
                ms.append(row['m1F0'])
            recs = g52_recs(r, radius=6.0)
        out.append(dict(spec=spec, at=at, yaw=round(yw, 3), m=sorted(set(ms)), recs=[(q['a'], q['bB'], q['b5']) for q in recs],
                        inv=r.s.read(0x810C60, 0x60)[0x24]))
        if any(q['bB'] for q in recs):
            break
        sg.settle_clips(r, 10, (0, 20))


def g52_a04(r, res, args) -> None:
    """GUIDED-29: AREA04 sub 1 at entry 0: the B1 state (D_00810834 byte 0: the lift [36]; flag 0x65 at 0x8107BD:
    the platform [68]) and the actors, then g50_walk's token plan (arg)."""
    rc.use_sixteenth_sampler(r)
    res['b1'] = dict(lift36=r.s.read(0x810834, 4)[0], flag65=r.s.read(0x8107BC, 4)[1],
                     c83c=r.s.read(0x81083C, 4)[1])
    res['actors0'] = sorted(actors(r), key=lambda a: a['d'])[:20]
    g50_walk(r, res, args)
    res['actors1'] = sorted(actors(r), key=lambda a: a['d'])[:20]


def g53_watch(r, res, args) -> None:
    """GUIDED-29: b1_walk along arg's 'x,z;...' points, then stand 400 ticks; every 5 ticks the creatures within 70
    (slot, kind, position, hp) and the player's health / action are logged (who hits at the lift's foot)."""
    import segments as sg
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    pts = [tuple(float(v) for v in p.split(',')) for p in (args.arg or '').split(';') if p]

    def snap():
        sn = r.monitor.read()
        log.append(dict(f=r.rows[-1]['f'], at=[round(v, 1) for v in sn.pos], hp=sn.hp, inf=sn.inf, m=r.rows[-1]['m1F0'],
                        cr=[(s_, POLICY[b][0], [round(v) for v in p], hp) for s_, b, hp, p in sn.actors
                            if POLICY[b][0] in ('gunner', 'leaper', 'striker', 'bug', 'pod', 'hive mate')
                            and math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])) < 70]))
    with r.calm():
        for x, z in pts:
            for _ in range(400):
                p = r.rows[-1]['pos']
                if math.hypot(p[0] - x, p[2] - z) < 1.5:
                    break
                r.stick_toward(x, z, 1.0)
                r.step(1)
                if r.rows[-1]['f'] % 5 == 0:
                    snap()
        r.set_pad(0)
        for i in range(400):
            r.step(1)
            if i % 5 == 0:
                snap()


def g53_pickups(r, res, args) -> None:
    """GUIDED-29: every active-list record (00184BA0's candidates) of behaviour 0015AFA0 / 00219550 (pickups) where
    the state stands: position, +2 / +3 / +0xD."""
    rc.use_sixteenth_sampler(r)
    res['at'] = where(r)
    res['pickups'] = [dict(a=q['a'], beh=q['beh'], b2=q['b2'], b3=q['b3'], bD=q['bD'], pos=q['pos'])
                      for q in g52_recs(r, near=(0.0, 0.0), radius=1e6) if q['beh'] in ('0x15afa0', '0x219550')]


def g54_near(r, res, args) -> None:
    """GUIDED-29: active-list records and live pool records within 25 of arg 'x,z'."""
    x, z = (float(v) for v in (args.arg or '490,680').split(','))
    res['recs'] = g52_recs(r, near=(x, z), radius=25.0)
    sn = r.monitor.read()
    res['pool'] = [a for a in g16_pool(r, 400.0) if math.hypot(a['pos'][0] - x, a['pos'][2] - z) < 25.0]
    res['at'] = where(r)


def t7_leapers(r, slots) -> list:
    """GUIDED-31: (slot, kind e[4], state e[5], wake timer st+0x70, hp, pos) of the given pool slots."""
    import struct
    out = []
    for s_ in slots:
        b = r.s.read(0x7A5640 + s_ * 0x2F0, 0x270)
        x, y, z = struct.unpack_from('<3f', b, 0xB0)
        out.append((s_, b[4], b[5], struct.unpack_from('<h', b, 0x1F0 + 0x70)[0], struct.unpack_from('<h', b, 0x34)[0],
                    (round(x, 1), round(y, 1), round(z, 1))))
    return out


def t7_hunt(r, res, args) -> None:
    """GUIDED-31: dog tag 7's leapers from door [26]'s arrival. arg: ';'-separated tokens:
    'H:slot,stop,fire_at,wait' walk at the leaper until within `stop`, then the R1 stance and Square whenever it is
    within `fire_at` on the level (every 32 ticks at most) until it dies or `wait` ticks pass;
    'A:x,z,yaw,fire_at,wait,slot' ambush (stand, stance, fire at `slot` inside fire_at); 'x,z' a walk (walk_c);
    'b:beat' a segments beat; 'w:N' wait. Logs leaper states every 5 ticks."""
    import segments as sg
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    ls = res.setdefault('ls', [])
    watch = [9, 12]

    def mark(tok, **kw):
        sn = r.monitor.read()
        log.append(dict(tok=tok, at=where(r), hp=sn.hp, inf=sn.inf, shells=sg.shells(r), lp=t7_leapers(r, watch), **kw))

    def fight(slot, fire_at, wait, stance_first=True):
        last = -999
        r.set_pad(rc.PAD['R1'])
        for t in range(wait):
            sn = r.monitor.read()
            lp = t7_leapers(r, [slot])[0]
            if t % 5 == 0:
                ls.append((r.rows[-1]['f'], round(sn.hp), round(sn.inf), [round(v, 1) for v in sn.pos], t7_leapers(r, watch)))
            if lp[4] <= 0 or sg.shells(r) <= 0:
                break
            if sn.action in rc.A19D_GRABS:
                rc.a19d_rock(r, 100)
                r.set_pad(rc.PAD['R1'])
                continue
            d = math.hypot(lp[5][0] - sn.pos[0], lp[5][2] - sn.pos[2])
            if d < fire_at and abs(lp[5][1] - sn.pos[1]) < 5 and t - last > 32 and (t > 30 or not stance_first):
                r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                last = t
                log.append(dict(tok='fire', t=t, d=round(d, 1), hp0=lp[4], f=r.rows[-1]['f']))
                continue
            r.step(1)
        r.set_pad(0)
        r.step(4)
        r.until(lambda row: row['m1F0'] == 0, 120)
        log.append(dict(tok='fight-end', lp=t7_leapers(r, [slot])))

    mark('start')
    with r.calm():
        for tok in [t for t in (args.arg or '').split(';') if t]:
            try:
                if tok.startswith('W:'):            # W:slot,slot,...: watch these slots, logged every 10 ticks
                    watch[:] = [int(v) for v in tok[2:].split(',')]
                    orig = r.step

                    def hooked(n=1, *a, **kw):
                        row = orig(n, *a, **kw)
                        f = r.rows[-1]['f']
                        if f // 10 != getattr(r, '_t7f', -1):
                            r._t7f = f // 10
                            sn = r.monitor.read()
                            ls.append((f, round(sn.hp), round(sn.inf), [round(v, 1) for v in sn.pos], sn.action,
                                       [(q[0], q[1], q[2], q[4], q[5]) for q in t7_leapers(r, watch)],
                                       r.s.read(0x275CA0, 4)[0], r.rows[-1]['spad'][2:4]))
                        return row
                    r.step = hooked
                    continue
                if tok.startswith('H:'):
                    a = tok[2:].split(',')
                    slot, stop, fire_at, wait = int(a[0]), float(a[1]), float(a[2]), int(a[3])
                    for _ in range(400):
                        lp = t7_leapers(r, [slot])[0]
                        p = r.rows[-1]['pos']
                        d = math.hypot(lp[5][0] - p[0], lp[5][2] - p[2])
                        if d <= stop or lp[4] <= 0:
                            break
                        r.stick_toward(lp[5][0], lp[5][2], 1.0)
                        r.step(1)
                    r.set_pad(0)
                    r.step(1)
                    lp = t7_leapers(r, [slot])[0]
                    p = r.rows[-1]['pos']
                    sg.face_c(r, math.atan2(lp[5][0] - p[0], lp[5][2] - p[2]), tol=0.15, limit=20)
                    mark('approached')
                    fight(slot, fire_at, wait)
                elif tok.startswith('A:'):
                    a = tok[2:].split(',')
                    x, z, yaw, fire_at, wait, slot = float(a[0]), float(a[1]), float(a[2]), float(a[3]), int(a[4]), int(a[5])
                    sg.walk_c(r, [(x, z)], tol=1.0)
                    sg.face_c(r, yaw, tol=0.15)
                    fight(slot, fire_at, wait)
                elif tok.startswith('w:'):
                    r.set_pad(0)
                    for k in range(int(tok[2:])):
                        r.step(1)
                        if k % 5 == 0:
                            sn = r.monitor.read()
                            ls.append((r.rows[-1]['f'], round(sn.hp), round(sn.inf), [round(v, 1) for v in sn.pos],
                                       t7_leapers(r, watch)))
                elif tok.startswith('b:'):
                    sg.EXTRA_BEATS[tok[2:]](r)
                else:
                    x, z = (float(v) for v in tok.split(','))
                    sg.walk_c(r, [(x, z)])
            except Exception as exc:  # noqa: BLE001
                mark(tok, err=str(exc)[:200])
                raise
            mark(tok)


def det_check(r, res, args) -> None:
    """GUIDED-33 determinism check (FULL_RUN_PLAN 38): arg 'MODE[,N1,N2]'. P1 = N1 ticks of the stick held
    forward, P2 = N2 ticks: stick +x half, then neutral. MODE 'straight' runs
    P1 then P2; 'p1' runs P1 only (with --save or --save-exact); 'p2' runs P2 only (from that state);
    'vsync' runs P1, set_pad(0) and to_vsync (what --save does before state_save), then P2.
    Logs per tick: the main-loop counter, the stop's ee_cycle and the player position."""
    a = (args.arg or 'straight').split(',')
    mode = a[0]
    n1 = int(a[1]) if len(a) > 1 else 60
    n2 = int(a[2]) if len(a) > 2 else 90
    s = r.s
    log = res.setdefault('log', [])

    def tick(phase):
        row = r.step(1)
        log.append((phase, row['counter'], s._ee_cycle, [round(v, 3) for v in row['pos']]))

    def p1():
        for k in range(n1):
            r.set_pad(0, 0x7F, 0x00)
            tick('p1')

    def p2():
        for k in range(n2):
            if k < n2 // 2:
                r.set_pad(0, 0xC0, 0x7F)
            else:
                r.set_pad(0)
            tick('p2')

    res['pad_state0'] = list(r.pad_state)
    if mode in ('straight', 'p1', 'vsync'):
        p1()
    if mode == 'vsync':
        r.set_pad(0)
        s.to_vsync()
        res['ee_after_vsync'] = s._client.call('state').get('ee_cycle')
    if mode in ('straight', 'p2', 'vsync'):
        p2()
    res['last_pad'] = list(r.pad_state)


def g33_run(r, res, args) -> None:
    """GUIDED-33: g17_run (beats 'a,b,..[|guards]'), then the live pickups and creatures within 400 (g17_items)."""
    g17_run(r, res, args)
    if 'err' in res:
        return
    sub = dict(res)
    g17_items(r, sub, args)
    p = res['end']['pos']
    res['items'] = sub['items']
    res['near'] = [o for o in sub['other'] if o['hp'] > 1 and math.dist((o['pos'][0], o['pos'][2]), (p[0], p[2])) < 400]


def g61_run(r, res, args) -> None:
    """GUIDED-35: g33_run (beats 'a,b,..[|guards]', then the live pickups and creatures within 400), plus the doors
    and sliders (001BC350 / 001BB860) within 400 of the end and the area bytes."""
    import segments
    g33_run(r, res, args)
    p = r.rows[-1]['pos']
    res['doors'] = [(hex(n), hex(b), [round(v, 1) for v in q]) for b in (0x1BC350, 0x1BB860)
                    for n, q in segments.live_nodes(r, b) if math.dist((q[0], q[2]), (p[0], p[2])) < 400]
    res['area4'] = r.rows[-1].get('area4')


def g61_moves(r, res, args) -> None:
    """GUIDED-35: idle N ticks (arg 'N;x,z;x,z...'), then for each point hold the stick toward it 40 ticks (calm);
    log the position and the action every 5 ticks."""
    a = (args.arg or '30').split(';')
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    with r.calm():
        for k in range(int(a[0])):
            r.step(1)
            if k % 10 == 0:
                log.append(('idle', where(r)))
        for p in a[1:]:
            x, z = (float(v) for v in p.split(','))
            for k in range(40):
                r.stick_toward(x, z)
                r.step(1)
                if k % 5 == 0:
                    log.append(((x, z), where(r)))
            r.set_pad(0)
    res['end'] = where(r)


def g61_climb(r, res, args) -> None:
    """GUIDED-35: arg 'x0,z0;x,z,yaw[;x,z...]': walk to (x0, z0), climb_at(x, z, yaw), then walk on through the rest."""
    a = args.arg.split(';')
    x0, z0 = (float(v) for v in a[0].split(','))
    x, z, yaw = (float(v) for v in a[1].split(','))
    rc.use_sixteenth_sampler(r)
    res['nodes'] = g13_nodes_at(r, x, z, 25.0)
    with r.calm():
        res['go'] = rc.a04_go(r, [(x0, z0)], tol=1.0, limit=300)
        res['at'] = where(r)
        res['climb'] = climb_at(r, x, z, yaw, push=30, presses=3)
        res['after'] = where(r)
    with r.guarded(allow={'rock', 'heal'}):
        res['legs'] = []
        for p in a[2:]:
            q = tuple(float(v) for v in p.split(','))
            how = rc.a04_go(r, [q], tol=1.5, limit=300)
            res['legs'].append((q, how, where(r)['pos']))
            if how != 'ok':
                break
    res['end'] = where(r)


def g61_jump(r, res, args) -> None:
    """GUIDED-35: arg 'x,z0,z_edge[;x,z...]': walk to (x, z0), face -z, running jump (a01u_running_jump) pressing Cross
    at z <= z_edge, log every 3 ticks; then walk on through the rest (guarded)."""
    a = args.arg.split(';')
    x, z0, ze = (float(v) for v in a[0].split(','))
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    with r.calm():
        res['go'] = rc.a04_go(r, [(x, z0)], tol=0.8, limit=300)
        rc.a13_face(r, math.pi, tol=0.08)
        n0 = len(r.rows)
        try:
            rc.a01u_running_jump(r, x, ze, z0 - 120)
        except Exception as exc:  # noqa: BLE001
            res['jump_err'] = str(exc)[:200]
        for row in r.rows[n0::3]:
            log.append(([round(v, 1) for v in row['pos']], row['m1F0']))
        rc.a13_settle(r, 5)
        res['after'] = where(r)
    with r.guarded(allow={'rock', 'heal'}):
        res['legs'] = []
        for p in a[1:]:
            q = tuple(float(v) for v in p.split(','))
            how = rc.a04_go(r, [q], tol=1.5, limit=300)
            res['legs'].append((q, how, where(r)['pos']))
            if how != 'ok':
                break
    res['end'] = where(r)


def g62_s34a(r, res, args) -> None:
    """GUIDED-36: s34a's beats straight (g61_run, arg as g17_run), then the live grid copied as grid.bin (g18_grid)
    for AREA06 sub 1's collision read; memory reads only after the beats (no ticks), so a --save end is s34a's end."""
    g61_run(r, res, args)
    if 'err' in res:
        return
    g18_grid(r, res, args)


def g62_ramp(r, res, args) -> None:
    """GUIDED-36: AREA06 sub 1's east ramp (grid 790: a 45-degree attribute-8 slope x -194.2..-179.3, z -770..-750,
    top y 67.3 behind the 0x50 railing at x -179.4). arg 'x,z;x,z;...|yaw|mode': walk the points (a04_go, calm), face
    yaw, then mode 'push' (the stick toward yaw 60 ticks), 'climb' (climb_at) or 'jump' (Cross while pushing);
    log every 3 ticks for 200 ticks after."""
    pts, yaw, mode = args.arg.split('|')
    yaw = float(yaw)
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    with r.calm():
        res['go'] = rc.a04_go(r, [tuple(float(v) for v in p.split(',')) for p in pts.split(';')], tol=1.0, limit=300)
        res['at'] = where(r)
        p = r.rows[-1]['pos']
        tx, tz = p[0] + 80 * math.sin(yaw), p[2] + 80 * math.cos(yaw)
        if mode == 'climb':
            res['climb'] = climb_at(r, tx, tz, yaw, push=30, presses=3)
        n0 = len(r.rows)
        for k in range(200):
            if mode in ('push', 'jump') and k < 60:
                r.stick_toward(tx, tz)
                if mode == 'jump' and k in (10, 11):
                    r.press('CROSS', 2)
            elif k == 60:
                r.set_pad(0)
            r.step(1)
        for row in r.rows[n0::3]:
            log.append(([round(v, 1) for v in row['pos']], row['m1F0']))
        r.set_pad(0)
    res['end'] = where(r)


def g62_hulls(r, res, args) -> None:
    """GUIDED-36: no ticks: the cell directory (*0x28A5A8; count, then one word per uid: the hull offset in the low
    29 bits) and each hull's first 0x1C bytes (six floats, then the primitive count at +0x18) for every uid, plus
    the live pool nodes within 80 of the pit's north end (-240, -600)."""
    import struct
    d = r.s.u32(0x28A5A8)
    n = r.s.u32(d)
    res['dir'] = [hex(d), n]
    hulls = {}
    for uid in range(n):
        w = r.s.u32(d + 4 + 4 * uid)
        if not w:
            continue
        h = d + (w & 0x1FFFFFFF)
        b = r.s.read(h, 0x1C)
        hulls[uid] = dict(word=hex(w), f=[round(v, 1) for v in struct.unpack_from('<6f', b)],
                          prims=struct.unpack_from('<h', b, 0x18)[0])
    res['hulls'] = hulls
    res['nodes'] = g13_nodes_at(r, -240.0, -600.0, 80.0)


def g62_hullbytes(r, res, args) -> None:
    """GUIDED-36: no ticks: the raw hull bytes of the cell-directory uids in arg 'u,u,..' saved as hull_<uid>.bin in
    the scout folder (scratch; decoded offline, never committed)."""
    from pathlib import Path
    d = r.s.u32(0x28A5A8)
    n = r.s.u32(d)
    words = [r.s.u32(d + 4 + 4 * u) & 0x1FFFFFFF for u in range(n)]
    out = Path(__file__).resolve().parents[2] / 'build/guided_scout' / args.name
    for u in (int(v) for v in args.arg.split(',')):
        nxt = min([w for w in words if w > words[u]] or [words[u] + 0x2000])
        (out / f'hull_{u}.bin').write_bytes(r.s.read(d + words[u], nxt - words[u]))
    res['saved'] = args.arg


def g62_slide(r, res, args) -> None:
    """GUIDED-36: arg 'x,z;x,z..|tx,tz|N[|tx2,tz2|N2]': walk the points (a04_go, calm), then hold the stick toward
    (tx, tz) N ticks (off the NE pad, the slide), then toward (tx2, tz2) N2 ticks; log every 3 ticks (position,
    action, health)."""
    a = args.arg.split('|')
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    with r.calm():
        res['go'] = rc.a04_go(r, [tuple(float(v) for v in p.split(',')) for p in a[0].split(';')], tol=1.0,
                              limit=300)
        res['at'] = where(r)
        n0 = len(r.rows)
        for k in range(1, len(a), 2):
            tx, tz = (float(v) for v in a[k].split(','))
            for _ in range(int(a[k + 1])):
                r.stick_toward(tx, tz)
                r.step(1)
            r.set_pad(0)
        r.idle(20)
        for row in r.rows[n0::3]:
            log.append(([round(v, 1) for v in row['pos']], row['m1F0'], round(row.get('hp', -1))))
    res['end'] = where(r)


def g62_beats(r, res, args) -> None:
    """GUIDED-36: g61_run (beats 'a,b,..[|guards]'), then segments.G62_ARCS (the arc phases the beats waited on) and
    the arc phase every 3 ticks of a 120-tick idle tail when the arg ends with '|tail'."""
    import segments
    tail = args.arg.endswith('|tail')
    if tail:
        args.arg = args.arg[:-5]
    segments.G62_ARCS.clear()
    g61_run(r, res, args)
    res['arcs'] = segments.G62_ARCS[::5] + segments.G62_ARCS[-3:]
    if tail:
        res['tail'] = []
        for k in range(120):
            r.step(1)
            if k % 3 == 0:
                res['tail'].append((r.rows[-1]['f'], segments.arc_phase(r)))


# -- GUIDED-39 (FULL_RUN_PLAN 41): AREA16 sub 0, the water barrier (0x825800 [10], the pipe 0x8261A0 [11], the
# cooling unit 0x8263D0 [13]; counter 0x33 = D_0081080B: bit 0 the unit, bit 1 the pipe, bit 2 frozen, 0xFF open).
A16_WATER = (0x825800, 0x8261A0, 0x8263D0)


def a16_state(r) -> dict:
    """No ticks: counter 0x33, flag 0x33 and the three barrier nodes' (state, sub, +0x36, pos)."""
    import struct
    import segments
    out = dict(c33=hex(r.s.read(0x810808, 4)[3]), f33=hex(r.s.read(0x810788, 4)[3]))
    for beh in A16_WATER:
        for node, q in segments.live_nodes(r, beh):
            b = r.s.read(node, 8)
            out[hex(beh)] = (hex(node), b[4], b[5], struct.unpack('<h', r.s.read(node + 0x34, 4)[2:4])[0],
                             [round(v, 1) for v in q])
    return out


def g63_water(r, res, args) -> None:
    """GUIDED-39: arg of ';'-separated steps, each logged (position, action, hp, counter 0x33 every 3 ticks):
    'go:x,z[,x,z..]' walk (a04_go, calm), 'push:x,z,N' the stick toward (x, z) N ticks, 'face:yaw',
    'melee:N' Circle N times (45 ticks each), 'use:x,z,yaw' a04_use, 'idle:N', 'fire:N' (R1 held N ticks)."""
    rc.use_sixteenth_sampler(r)
    res['s0'] = a16_state(r)
    log = res.setdefault('log', [])
    with r.calm():
        for st in (args.arg or '').split(';'):
            if not st:
                continue
            op, _, v = st.partition(':')
            n0 = len(r.rows)
            nums = [float(x) for x in v.split(',')] if v else []
            try:
                if op == 'go':
                    res.setdefault('go', []).append(rc.a04_go(r, list(zip(nums[::2], nums[1::2])), tol=1.0,
                                                              limit=300))
                elif op == 'push':
                    for _ in range(int(nums[2])):
                        r.stick_toward(nums[0], nums[1])
                        r.step(1)
                    r.set_pad(0)
                elif op == 'face':
                    rc.a13_face(r, nums[0], tol=0.08)
                elif op == 'melee':
                    for _ in range(int(nums[0])):
                        r.press('CIRCLE', 2)
                        r.step(45)
                elif op == 'use':
                    rc.a04_use(r, nums[0], nums[1], nums[2], rc.a04_program)
                elif op == 'idle':
                    r.idle(int(nums[0]))
                elif op == 'take':
                    import segments
                    res.setdefault('took', []).append((st, segments.take_item(r, nums[0], nums[1], nums[2], st)))
                elif op == 'kill':          # kill:x,z,limit: shoot the live actor nearest (x, z)
                    sn = r.monitor.read()
                    a = min(sn.actors, key=lambda a: math.hypot(a[3][0] - nums[0], a[3][2] - nums[1]))
                    res.setdefault('kills', []).append((st, a[0], hex(a[1]), a[2]))
                    r.monitor.shoot(r, a[0], a[1], 40.0, limit=int(nums[2]))
                    sn = r.monitor.read()
                    b = next((x for x in sn.actors if x[0] == a[0]), None)
                    res['kills'][-1] += (b[2] if b else 'gone', r.monitor.events[-3:])
                elif op == 'cut':
                    import segments
                    segments.curtain_cut_xz(r, nums[0], nums[1], nums[2])
                elif op == 'door':
                    rc.l18_door(r, nums[0], nums[1], nums[2], '%02X' % int(nums[3]) if len(nums) > 3 else '')
                elif op == 'fire':          # aim 10 ticks, Square 4, aim on N ticks
                    r.set_pad(rc.PAD['R1'])
                    r.step(10)
                    r.set_pad(rc.PAD['R1'] | rc.PAD['SQUARE'])
                    r.step(4)
                    r.set_pad(rc.PAD['R1'])
                    r.step(int(nums[0]))
                    r.set_pad(0)
            except Exception as exc:  # noqa: BLE001
                res.setdefault('errs', []).append((st, str(exc)[:200]))
            rows = r.rows[n0:]
            log.append((st, [([round(x, 1) for x in row['pos']], row['m1F0'], round(row.get('hp', -1)))
                             for row in rows[::6]][:40], a16_state(r)))
    res['end'] = where(r)


def g63_nodes(r, res, args) -> None:
    """GUIDED-39: no ticks: the live pool nodes within rad of (x, z) (arg 'x,z,rad')."""
    x, z, rad = (float(v) for v in args.arg.split(','))
    res['nodes'] = g13_nodes_at(r, x, z, rad)


# -- GUIDED-40 (FULL_RUN_PLAN 42): S35 (2), AREA16 sub 0 -> the panel [2], the slider [3], sub 1.
def g64_steps(r, res, args) -> None:
    """GUIDED-40: g63_water's step list plus: 'gogo:x,z[,x,z..]' a guarded walk (rock, melee), 'clear:R' clear_bugs
    within R, 'yes' the status page's prompt Yes, 'usep:x,z,yaw' a04_use waiting for any program or page,
    'items' the live pickups within 120, 'beats:a,b' run segment beats, 'vit' the vitals and items, 'near:R' the
    live pool nodes within R. A step's error is logged and the list goes on unless arg starts with '!'."""
    import segments
    from pathlib import Path
    stop = (args.arg or '').startswith('!')
    a = (args.arg or '').lstrip('!')
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in a.split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        n0 = len(r.rows)
        nums = [float(x) for x in v.split(',')] if v and op not in ('beats', 'tr', 'stick') else []
        out = None
        try:
            if op == 'gogo':
                with r.guarded(allow={'rock', 'melee'}):
                    out = rc.a04_go(r, list(zip(nums[::2], nums[1::2])), tol=1.0, limit=300)
            elif op == 'clear':
                segments.clear_bugs(r, nums[0] if nums else 14.0)
            elif op == 'yes':
                with r.calm():
                    rc.next_prompt_yes(r)
                    r.until(rc.in_control, 3000)
                    rc.a13_settle(r, 10)
            elif op == 'usep':
                with r.calm():
                    rc.a04_use(r, nums[0], nums[1], nums[2],
                               lambda row: not rc.in_control(row) or row['spad'][2:4] != '00' or row['m1F0'] == 0x41)
                    r.step(40)
                    out = (r.rows[-1]['ui'], r.rows[-1]['spad'], r.rows[-1]['m1F0'])
            elif op == 'items':
                sub = {}
                g17_items(r, sub, args)
                p = r.rows[-1]['pos']
                rad = nums[0] if nums else 120.0
                out = [i for i in sub['items'] if math.dist((i['pos'][0], i['pos'][2]), (p[0], p[2])) < rad]
                res.setdefault('items', []).append(out)
            elif op == 'near':
                p = r.rows[-1]['pos']
                out = g13_nodes_at(r, p[0], p[2], nums[0] if nums else 60.0)
            elif op == 'beats':
                for b in v.split(','):
                    segments.EXTRA_BEATS[b](r)
            elif op == 'watch':           # watch:N,R[,calm]: stand N ticks, every 10 the pool's movers within R
                out = []
                ctx = r.calm() if len(nums) > 2 else r.guarded(allow={'rock', 'melee'})
                static = {0x15A2C0, 0x1546C0, 0x158BD0, 0x158EC0, 0x1BB860, 0x1BC350, 0x1C4820, 0x1C5680, 0x1E2560,
                          0x1E2E80, 0x1EA240, 0x15AFA0, 0x219550, 0x1C1030, 0x1C1A80, 0x1BF6B0, 0x1BECC0}
                with ctx:
                    for k in range(int(nums[0])):
                        r.set_pad(0)
                        r.step(1)
                        if k % 10 == 0:
                            p = r.rows[-1]['pos']
                            out.append((k, round(r.rows[-1].get('inf', -1)), r.rows[-1]['m1F0'],
                                        [(b, q) for n, b, q, _ in g13_nodes_at(r, p[0], p[2], nums[1])
                                         if int(b, 16) not in static]))
            elif op == 'tr':              # tr:N[,BUTTON]: (press BUTTON 2 ticks, then) N calm ticks, each logged
                out = []
                with r.calm():
                    btn = v.split(',')[1] if ',' in v else None
                    if btn:
                        r.set_pad(rc.PAD[btn])
                    for k in range(int(v.split(',')[0])):
                        if btn and k == 2:
                            r.set_pad(0)
                        row = r.step(1)
                        out.append((k, [round(x, 2) for x in row['pos']], row['m1F0'], row.get('inf'), row['spad'][:8],
                                    row['ui'][:8]))
                nums = []
            elif op == 'appr':            # appr:x,z,yaw: approach and face, calm, no press
                with r.calm():
                    rc.approach(r, nums[0], nums[1])
                    rc.face(r, nums[2])
                    out = where(r)
            elif op == 'stab':           # stab:n,button: face the nearest bug, press the button, 45 ticks logged; n times
                import struct
                from threats import POOL, STRIDE
                n, btn = v.split(',')
                out = []
                with r.calm():
                    for _ in range(int(n)):
                        bug = sorted(g74_bugs(r), key=lambda b: b['d'])[0]
                        p = r.rows[-1]['pos']
                        try:
                            rc.a13_face(r, math.atan2(bug['pos'][0] - p[0], bug['pos'][2] - p[2]), tol=0.2, limit=15)
                        except Exception:  # noqa: BLE001
                            pass
                        r.press(btn, 2)
                        seen = []
                        for t in range(45):
                            r.step(1)
                            b = r.s.read(POOL + bug['slot'] * STRIDE, 0x40)
                            seen.append((struct.unpack_from('<h', b, 0x34)[0], struct.unpack_from('<H', b, 0x36)[0],
                                         hex(r.s.u32(0x8102C8)), r.rows[-1]['m1F0']))
                        out.append((bug['slot'], bug['d'], bug['b07'], sorted(set(seen))[:8], round(r.rows[-1]['inf'])))
            elif op == 'climb':           # climb:x,z,yaw: climb_at (push 30, three presses), calm
                with r.calm():
                    out = climb_at(r, nums[0], nums[1], nums[2], push=30, presses=3)
            elif op == 'col':             # col: each 0x8273F0 within 80: (+4, +5, +0x28, +0x2D4, +0x2E0, +0x2E4, +0x2E8,
                import struct            # +0x2EC, +0xE), D_00275B40[2] and its +0x80
                p = r.rows[-1]['pos']
                cell = r.s.u32(r.s.u32(0x275B40) + 8)
                out = dict(cell2=hex(cell), y80=struct.unpack('<f', r.s.read(cell + 0x80, 4))[0], cols=[])
                for n, q in segments.live_nodes(r, 0x8273F0):
                    if math.dist((q[0], q[2]), (p[0], p[2])) < 80:
                        b = r.s.read(n, 0x2F0)
                        out['cols'].append((hex(n), [round(v, 1) for v in q], b[4], b[5],
                                            struct.unpack_from('<h', b, 0x28)[0],
                                            struct.unpack_from('<i', b, 0x2D4)[0],
                                            round(struct.unpack_from('<f', b, 0x2E0)[0], 2),
                                            struct.unpack_from('<i', b, 0x2E4)[0],
                                            round(struct.unpack_from('<f', b, 0x2E8)[0], 2),
                                            struct.unpack_from('<i', b, 0x2EC)[0], hex(struct.unpack_from('<H', b, 0xE)[0])))
            elif op == 'png':             # png:N: the displayed field as field_N.png in the scout folder (scratch)
                import shutil
                k = int(nums[0]) if nums else 0
                r.s._client.call('gs_field', path=f'field_{k}.png')
                dst = Path(__file__).resolve().parents[2] / 'build/guided_scout' / args.name / f'field_{k}.png'
                shutil.copyfile(r.s._inst.root / f'field_{k}.png', dst)
                out = str(dst)
            elif op == 'gdoor':           # gdoor:x,z,yaw: l18_door with the monitor on (rock, melee)
                with r.guarded(allow={'rock', 'melee'}):
                    rc.l18_door(r, nums[0], nums[1], nums[2], '')
            elif op == 'rd':              # rd:addr,len (hex bytes, no ticks)
                out = r.s.read(int(nums[0]), int(nums[1])).hex()
            elif op == 'pads':            # the generator pads within R: (node, pos, kind +0x54, mode +0x56, +0x0A/+0x0B, +0x20)
                p = r.rows[-1]['pos']
                out = []
                for n, q in segments.live_nodes(r, 0x15A2C0):
                    if math.dist((q[0], q[2]), (p[0], p[2])) < (nums[0] if nums else 80.0):
                        b = r.s.read(n, 0x60)
                        out.append((hex(n), [round(v, 1) for v in q], b[0x54], b[0x56], b[4], b[5], b[0xA], b[0xB],
                                    int.from_bytes(b[0x20:0x24], 'little', signed=True), b[0xD]))
            elif op == 'ladder':          # ladder:x,z,yaw,N: to (x, z), face, Cross until a ladder action, up N
                with r.calm():
                    rc.a13d_go(r, nums[0], nums[1], tol=0.4, limit=150)
                    rc.a13_settle(r, 3)
                    rc.a13_face(r, nums[2])
                    rc.a19_press_until(r, lambda row: row['m1F0'] in (0x15, 0x16, 0x17), tries=4)
                    out = [hex(r.rows[-1]['m1F0'])]
                    for k in range(int(nums[3])):
                        r.set_pad(0, 0x7F, 0x00)
                        row = r.step(1)
                        if k % 10 == 0:
                            out.append((k, [round(x, 1) for x in row['pos']], hex(row['m1F0'])))
                    r.set_pad(0)
            elif op == 'stick':           # stick:lx,ly,N[,button]: hold the stick (and a button) N calm ticks
                out = []
                with r.calm():
                    btn = rc.PAD[v.split(',')[3]] if v.count(',') >= 3 else 0
                    for k in range(int(v.split(',')[2])):
                        r.set_pad(btn, int(v.split(',')[0]), int(v.split(',')[1]))
                        row = r.step(1)
                        if k % 8 == 0:
                            out.append((k, [round(x, 1) for x in row['pos']], hex(row['m1F0'])))
                    r.set_pad(0)
                nums = []
            elif op == 'vit':
                row = r.rows[-1]
                out = dict(hp=row.get('hp'), inf=row.get('inf'), charge=row.get('charge'), area=row.get('area4'),
                           inv=r.s.read(0x810C60, 0x60).hex())
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g63_water(r, sub, sub_args)
                out = (sub.get('errs'), sub.get('go'), sub.get('took'), sub.get('kills'))
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:240]))
            log.append((st, 'ERR', where(r)))
            if stop:
                break
            continue
        rows = r.rows[n0:]
        log.append((st, out, [([round(x, 1) for x in row['pos']], row['m1F0'], round(row.get('hp', -1)))
                              for row in rows[::12]][:25], where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'), charge=row.get('charge'))


def g68_booth(r, res, args) -> None:
    """GUIDED-44: the booth check (FULL_RUN_PLAN 46). From g63's end: the beats _g66_middle, _g66_slider2, _g66_down,
    onto the booth until action 0x41, the script 0x829970's PC (node +0x1F8) to record 24; then the player record's
    clip (+0x2C), +0x2F3, +4/+5, the clip time +0x3C, the rate +0x1F4, the anim flags +0x200 and clip 5's header end
    field (bank D_0028A490[0x96], clip = bank + (u32 at bank + 4 * 6) & ~3, s16 at +4); then a calm wait (no START)
    up to arg ticks (default 11000), logged every 50 ticks and at every PC or vitals change, until control is back
    with counter and flag 0x31 = 0xFF."""
    import segments
    import struct
    for b in ('_g66_middle', '_g66_slider2', '_g66_down'):
        segments.EXTRA_BEATS[b](r)
    rc.use_sixteenth_sampler(r)
    node = segments.live_nodes(r, 0x824690)[0][0]
    pl = segments.A16_PLAYER

    def snap():
        b = r.s.read(pl, 0x300)
        row = r.rows[-1]
        return dict(t=len(r.rows), pc=(r.s.u32(node + 0x1F8) - 0x829970) / 0x40, b4=b[4], b5=b[5], c2C=b[0x2C],
                    s2C=struct.unpack_from('<h', b, 0x2C)[0], b2F3=b[0x2F3],
                    t3C=round(struct.unpack_from('<f', b, 0x3C)[0], 3), r1F4=struct.unpack_from('<f', b, 0x1F4)[0],
                    r1F8=struct.unpack_from('<f', b, 0x1F8)[0], f200=hex(struct.unpack_from('<I', b, 0x200)[0]),
                    m=row['m1F0'], hp=row.get('hp'), inf=row.get('inf'), pos=[round(v, 1) for v in row['pos']])
    with r.calm():
        how = rc.a04_go(r, [(360, 250)], tol=1.0, limit=200, until=lambda row: row['m1F0'] == 0x41)
        if how != 'until':
            raise RuntimeError('the booth event did not start: ' + rc.summary(r.rows[-1]))
        t0 = len(r.rows)
        r.until(lambda row: r.s.u32(node + 0x1F8) == segments.A16_BOOTH_WAIT, 6000)
        res['to_rec24'] = len(r.rows) - t0
        res['at24'] = [snap()]
        for _ in range(4):
            r.step(1)
            res['at24'].append(snap())
        bank = r.s.u32(0x28A490 + 4 * 0x96)
        for clip in (5, res['at24'][0]['c2C']):
            off = r.s.u32(bank + 4 * (1 + clip))
            hdr = bank + (off & ~3)
            res.setdefault('clips', []).append(dict(clip=clip, bank=hex(bank), off=hex(off), hdr=hex(hdr),
                                                    s4=struct.unpack_from('<h', r.s.read(hdr, 16), 4)[0],
                                                    head=r.s.read(hdr, 16).hex()))
        log = res.setdefault('log', [])
        last = None
        budget = int(args.arg or 11000)
        for k in range(budget):
            r.set_pad(0)
            r.step(1)
            s = snap()
            key = (s['pc'], s['hp'], s['inf'], s['m'])
            if k % 50 == 0 or key != last:
                log.append(s)
            last = key
            if rc.in_control(r.rows[-1]) and segments.a16_c31(r) == (0xFF, 0xFF):
                break
        res['wait_ticks'] = len(r.rows) - t0
        res['c31'] = segments.a16_c31(r)
        res['end'] = snap()


def g68_rifle(r, res, args) -> None:
    """GUIDED-44: the column leaper (382.7, 104.9, 176.5) at g64's end with the rifle. Arg 'D,period,limit[,x,z]':
    wait for it, (walk to (x, z) or) walk at it to D, face it, R1 30 ticks, then Circle (2 ticks) every `period`
    ticks with R1 held until it dies or `limit` ticks; log every press (distance, its hp, ours)."""
    import segments
    a = [float(v) for v in (args.arg or '20,8,900').split(',')]
    dmax, period, limit = a[0], int(a[1]), int(a[2])
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    with r.calm():
        slot = None
        for _ in range(400):
            sn = r.monitor.read()
            near = [s_ for s_, b, hp, q in sn.actors if b == segments.LEAPER and hp > 0
                    and math.hypot(q[0] - 382.7, q[2] - 176.5) < 6]
            if near:
                slot = near[0]
                break
            r.set_pad(0)
            r.step(1)
        res['appear'] = (len(r.rows), slot)
        if slot is None:
            return
        if len(a) > 4:
            rc.a04_go(r, [(a[3], a[4])], tol=1.0, limit=300)
        else:
            for _ in range(400):
                sn = r.monitor.read()
                p = next(x[3] for x in sn.actors if x[0] == slot)
                if math.hypot(p[0] - sn.pos[0], p[2] - sn.pos[2]) <= dmax:
                    break
                r.stick_toward(p[0], p[2], 1.0)
                r.step(1)
        r.set_pad(0)
        r.step(1)
        sn = r.monitor.read()
        p = next(x[3] for x in sn.actors if x[0] == slot)
        segments.face_c(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.15, limit=20)
        r.set_pad(rc.PAD['R1'])
        r.step(30)
        for t in range(limit):
            sn = r.monitor.read()
            act = next((x for x in sn.actors if x[0] == slot), None)
            if act is None or act[2] <= 0:
                log.append(('dead', len(r.rows)))
                break
            if t % period == 0:
                r.set_pad(rc.PAD['R1'] | rc.PAD['CIRCLE'])
                r.step(2)
                r.set_pad(rc.PAD['R1'])
                q = act[3]
                log.append((len(r.rows), round(math.hypot(q[0] - sn.pos[0], q[2] - sn.pos[2]), 1), act[2],
                            r.rows[-1].get('hp'), r.rows[-1].get('inf'), r.rows[-1]['m1F0']))
                continue
            r.step(1)
        r.set_pad(0)
        r.step(4)
    res['end'] = where(r)


BIG = 0x12E3A0                              # the large creature (FULL_RUN_PLAN table 3.2)


def g69_big(r) -> list:
    """No ticks: the live large creatures (slot, hp, pos, distance from the player)."""
    sn = r.monitor.read()
    return [(s_, hp, [round(v, 1) for v in q], round(math.hypot(q[0] - sn.pos[0], q[2] - sn.pos[2]), 1))
            for s_, b, hp, q in sn.actors if b == BIG and hp > 0]


def g69_steps(r, res, args) -> None:
    """GUIDED-45: g64_steps plus 'heal' (the monitor's heal: status page, the first healing entry), 'cgo:x,z,..' a
    calm walk, 'cwatch:N' stand calm N ticks (the large creatures every 10), 'rf:period,limit,stopd' the rifle (R1,
    Circle every `period`) at the nearest large creature until it dies, `limit` ticks or it is within `stopd`,
    'sg:fire_at,wait' leaper_fight's shotgun stance at the nearest large creature. After every step the large
    creatures are logged. '!' stops at the first error."""
    import segments
    stop = (args.arg or '').startswith('!')
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').lstrip('!').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        nums = [float(x) for x in v.split(',')] if v and op in ('cgo', 'cwatch', 'rf', 'sg', 'lfl') else []
        out = None
        try:
            if op == 'heal':
                sn = r.monitor.read()
                h0 = sn.hp
                with r.calm():
                    r.monitor.heal(r, sn)
                    r.until(rc.in_control, 600)
                out = (h0, r.monitor.read().hp)
            elif op == 'cgo':
                with r.calm():
                    out = rc.a04_go(r, list(zip(nums[::2], nums[1::2])), tol=1.0, limit=300)
            elif op == 'cwatch':
                out = []
                with r.calm():
                    for k in range(int(nums[0])):
                        r.set_pad(0)
                        r.step(1)
                        if k % 10 == 0:
                            out.append((k, round(r.rows[-1]['hp']), r.rows[-1]['m1F0'], g69_big(r)))
            elif op == 'rf':
                period, limit, stopd = int(nums[0]), int(nums[1]), nums[2]
                out = []
                with r.calm():
                    big = sorted(g69_big(r), key=lambda t: t[3])
                    if not big:
                        raise RuntimeError('no large creature')
                    slot = big[0][0]
                    sn = r.monitor.read()
                    p = big[0][2]
                    segments.face_c(r, math.atan2(p[0] - sn.pos[0], p[2] - sn.pos[2]), tol=0.15, limit=20)
                    r.set_pad(rc.PAD['R1'])
                    r.step(30)
                    for t in range(limit):
                        sn = r.monitor.read()
                        act = next((x for x in sn.actors if x[0] == slot), None)
                        if act is None or act[2] <= 0:
                            out.append(('dead', len(r.rows)))
                            break
                        q = act[3]
                        d = math.hypot(q[0] - sn.pos[0], q[2] - sn.pos[2])
                        if d < stopd:
                            out.append(('close', len(r.rows), round(d, 1), act[2]))
                            break
                        if t % period == 0:
                            r.set_pad(rc.PAD['R1'] | rc.PAD['CIRCLE'])
                            r.step(2)
                            r.set_pad(rc.PAD['R1'])
                            out.append((len(r.rows), round(d, 1), act[2], round(r.rows[-1]['hp']), r.rows[-1]['m1F0']))
                            continue
                        r.step(1)
                    r.set_pad(0)
                    r.step(4)
            elif op == 'lfl':            # lfl:x,z,fire_at,wait: leaper_fight at the live leaper nearest (x, z)
                slot = segments.live_leaper(r, nums[0], nums[1], 40.0, 215.0)
                segments.leaper_fight(r, slot, nums[2], int(nums[3]))
                out = (slot, segments.shells(r), round(r.rows[-1]['hp']), r.rows[-1].get('inf'))
            elif op == 'sg':
                big = sorted(g69_big(r), key=lambda t: t[3])
                if not big:
                    raise RuntimeError('no large creature')
                segments.leaper_fight(r, big[0][0], nums[0], int(nums[1]))
                out = g69_big(r)
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g64_steps(r, sub, sub_args)
                out = (sub.get('errs'), sub.get('log', [[None, None]])[0][1] if sub.get('log') else None)
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:240]))
            log.append((st, 'ERR', where(r), g69_big(r)))
            if stop:
                break
            continue
        log.append((st, out, where(r), g69_big(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'), charge=row.get('charge'), shells=segments.shells(r))


def g71_steps(r, res, args) -> None:
    """GUIDED-46: g69_steps plus 'take:x,z,yaw' (segments.take_item, calm), 'rjump:tx,tz,axis,below,v' (segments.run_jump
    toward (tx, tz): Cross once pos[axis] passes v; below 1 / 0), 'arcs' the arc spawner's phase (no ticks), 'calm:N'
    (segments.arc_wait_calm with at least N calm frames left). Every other op goes to g69_steps."""
    import segments
    stop = (args.arg or '').startswith('!')
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').lstrip('!').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        n0 = len(r.rows)
        try:
            if op == 'take':
                x, z, yaw = (float(t) for t in v.split(','))
                out = segments.take_item(r, x, z, yaw, 'item')
            elif op == 'rjump':
                p = v.split(',')
                with r.calm():
                    segments.run_jump(r, float(p[0]), float(p[1]), p[2], p[3] == '1', float(p[4]))
            elif op == 'blog':           # blog:R[,every]: from now on log the bugs within R every `every` ticks
                import struct
                rad = float(v.split(',')[0]) if v else 40.0
                every = int(v.split(',')[1]) if v and ',' in v else 5
                blog = res.setdefault('blog', [])
                orig = r.raw_step

                def logged(orig=orig, rad=rad, every=every, blog=blog):
                    row = orig()
                    if r.frame_index % every == 0:
                        p = row['pos']
                        bugs = []
                        for i in range(0x100):
                            b = r.s.read(0x7A5640 + i * 0x2F0, 0xC0)
                            if not b[0] or struct.unpack_from('<I', b, 0x10)[0] not in (0x12A5D0, 0x128C10):
                                continue
                            q = struct.unpack_from('<3f', b, 0xB0)
                            d = math.hypot(q[0] - p[0], q[2] - p[2])
                            if d <= rad:
                                bugs.append((i, [round(t, 1) for t in q], round(d, 1),
                                             struct.unpack_from('<h', b, 0x34)[0], b[4:8].hex()))
                        blog.append((r.frame_index, [round(t, 1) for t in p], row['m1F0'], row['clip'], round(row.get('hp', -1)),
                                     round(row.get('inf', -1)), bugs))
                    return row
                r.raw_step = logged
            elif op in ('rk', 'sk'):     # rk:R,limit,n[,dy]: segments.rifle_bugs; sk: the same with Square every 34
                p = [float(t) for t in v.split(',')]
                kw = dict(button='SQUARE', period=34) if op == 'sk' else {}
                out = segments.rifle_bugs(r, p[0], int(p[1]), int(p[2]), p[3] if len(p) > 3 else 25.0,
                                          wait=int(p[4]) if len(p) > 4 else 0, **kw)
            elif op == 'rb':             # rb:a,b: route_capture or EXTRA beats by name, guarded as a segment's beats
                table = dict(segments.EXTRA_BEATS)
                for nm in dir(rc):
                    grp = getattr(rc, nm)
                    if nm.endswith('BEATS') and isinstance(grp, list):
                        table.update({b[0]: b[2] for b in grp if isinstance(b, tuple) and len(b) == 3})
                for b in v.split(','):
                    with r.guarded(heal_below=50.0, allow={'rock', 'melee', 'heal'}):
                        table[b](r)
            elif op == 'arcs':
                out = segments.arc_phase(r)
            elif op == 'calm':
                segments.arc_wait_calm(r, int(v or 0))
                out = segments.arc_phase(r)
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g69_steps(r, sub, sub_args)
                out = (sub.get('errs'), sub.get('log', [[None, None]])[0][1] if sub.get('log') else None)
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:240]))
            log.append((st, 'ERR', where(r)))
            if stop:
                break
            continue
        log.append((st, out, [(row['f'], [round(x, 1) for x in row['pos']], row['m1F0'], round(row.get('hp', -1)),
                               round(row.get('inf', -1))) for row in r.rows[n0::5]][:60], where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'), charge=row.get('charge'), shells=segments.shells(r))


def g71_jumplog(r, res, args) -> None:
    """GUIDED-46: from the catwalk (s36_e): the vaccine, the run-up at z arg[0], the running jump east, then the stick
    toward (arg[1], arg[2]) for arg[3] ticks; every tick after the jump starts: (f, pos, action, hp, inf) and the
    0x1546C0 / 0x15A2C0 nodes within 30 (+4 / +5 bytes) every 5 ticks."""
    import segments
    z, tx, tz, n = (float(v) for v in (args.arg or '-640,-173,-662,80').split(','))
    rc.use_sixteenth_sampler(r)
    segments.take_item(r, -242.5, -630.3, math.pi / 2, 'MTS vaccine')
    log = res.setdefault('log', [])
    with r.calm():
        rc.a04_go(r, [(-236, z)], tol=1.0, limit=200)
        for _ in range(120):
            if r.rows[-1]['pos'][0] > -214.0:
                break
            r.stick_toward(-120.0, z - 4.0)
            r.step(1)
        r.set_pad(rc.PAD['CROSS'], r.pad_state[1], r.pad_state[2])
        r.step(2)
        r.set_pad(0, r.pad_state[1], r.pad_state[2])
        n0 = len(r.rows)
        r.until(lambda row: row['m1F0'] not in (0x0C,) and len(r.rows) > n0 + 8, 240, 0,
                r.pad_state[1], r.pad_state[2])
        r.set_pad(0)
        r.until(lambda row: row['m1F0'] not in (0x0D, 0x0F), 120)
        for k in range(int(n)):
            r.stick_toward(tx, tz)
            r.step(1)
            if k % 5 == 0:
                p = r.rows[-1]['pos']
                log.append(('nodes', r.rows[-1]['f'],
                            [(b, q, s_[:12]) for _, b, q, s_ in g13_nodes_at(r, p[0], p[2], 80.0)
                             if b in ('0x1546c0', '0x147390')]))
        r.set_pad(0)
        r.step(30)
    for row in r.rows[n0:]:
        log.append((row['f'], [round(x, 1) for x in row['pos']], row['m1F0'], round(row.get('hp', -1)),
                    round(row.get('inf', -1))))
    res['end'] = where(r)


# ---- GUIDED-48: S37 (2) the tag-11 loop again (FULL_RUN_PLAN 50) ----

def g74_bugs(r) -> list:
    """Every live bug (0012A5D0 / 00128C10) in the pool: slot, position, the 3D distance to the player, HP (+0x34),
    the mailbox (+0x36), bytes +0..+7, the class bytes (+2, +3), the pose (+0xD), the home (sub+0x50 = +0x240) and the
    respawn byte (sub+0xE0 = +0x2D0)."""
    import struct
    from threats import POOL, STRIDE
    p = r.rows[-1]['pos']
    out = []
    for i in range(0x100):
        b = r.s.read(POOL + i * STRIDE, STRIDE)
        if not b[0] or struct.unpack_from('<I', b, 0x10)[0] not in (0x12A5D0, 0x128C10):
            continue
        q = struct.unpack_from('<3f', b, 0xB0)
        out.append(dict(slot=i, pos=[round(t, 1) for t in q], d=round(math.dist(q, p), 1),
                        hp=struct.unpack_from('<h', b, 0x34)[0], mb=struct.unpack_from('<h', b, 0x36)[0],
                        b07=b[0:8].hex(), cls=b[2:4].hex(), pose=b[0xD],
                        home=[round(t, 1) for t in struct.unpack_from('<3f', b, 0x240)], resp=b[0x2D0]))
    return out


def g74_steps(r, res, args) -> None:
    """GUIDED-48: g71_steps plus 'bugs' (g74_bugs), 'r2:hold,ly,limit,period' (the R2 stance at the nearest bug:
    faced, R2 held `hold` ticks, the stick's y at `ly` while the gun's dir y is above the bug's, then Circle every
    `period` ticks; per tick the locked target 0x8106E0, the gun dir and the bug's HP / mailbox), 'idle:N' (calm,
    pad released; the bugs every 30 ticks). Every other op goes to g71_steps."""
    import struct
    stop = (args.arg or '').startswith('!')
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').lstrip('!').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'bugs':
                out = g74_bugs(r)
            elif op == 'idle':
                out = []
                with r.calm():
                    for k in range(int(v)):
                        r.set_pad(0)
                        r.step(1)
                        if k % 30 == 0:
                            out.append((r.rows[-1]['f'], round(r.rows[-1]['inf']),
                                        [(b['slot'], b['pos'], b['d'], b['b07']) for b in g74_bugs(r) if b['d'] < 80]))
            elif op == 'vol':            # every live actor's hit-volume list (+0x58) and filter bytes (+0x5C..+0x5E)
                import struct
                from threats import POOL, STRIDE
                out = []
                for i in range(0x100):
                    b = r.s.read(POOL + i * STRIDE, 0x60)
                    if not b[0]:
                        continue
                    vl = struct.unpack_from('<I', b, 0x58)[0]
                    hdr = r.s.read(vl, 0x30).hex() if 0x100000 <= vl < 0x2000000 else ''
                    out.append((i, hex(struct.unpack_from('<I', b, 0x10)[0]), b[2:4].hex(), hex(vl), b[0x5C:0x5F].hex(), hdr))
            elif op == 'stab':           # stab:n,button: face the nearest bug, press the button, 45 ticks logged; n times
                import struct
                from threats import POOL, STRIDE
                n, btn = v.split(',')
                out = []
                with r.calm():
                    for _ in range(int(n)):
                        bug = sorted(g74_bugs(r), key=lambda b: b['d'])[0]
                        p = r.rows[-1]['pos']
                        try:
                            rc.a13_face(r, math.atan2(bug['pos'][0] - p[0], bug['pos'][2] - p[2]), tol=0.2, limit=15)
                        except Exception:  # noqa: BLE001
                            pass
                        r.press(btn, 2)
                        seen = []
                        for t in range(45):
                            r.step(1)
                            b = r.s.read(POOL + bug['slot'] * STRIDE, 0x40)
                            seen.append((struct.unpack_from('<h', b, 0x34)[0], struct.unpack_from('<H', b, 0x36)[0],
                                         hex(r.s.u32(0x8102C8)), r.rows[-1]['m1F0']))
                        out.append((bug['slot'], bug['d'], bug['b07'], sorted(set(seen))[:8], round(r.rows[-1]['inf'])))
            elif op == 'rbs':            # rbs:a,b: route / EXTRA beats guarded with the heavy stab for bugs (threats 'stab')
                import segments
                table = dict(segments.EXTRA_BEATS)
                for nm in dir(rc):
                    grp = getattr(rc, nm)
                    if nm.endswith('BEATS') and isinstance(grp, list):
                        table.update({b[0]: b[2] for b in grp if isinstance(b, tuple) and len(b) == 3})
                for b in v.split(','):
                    with r.guarded(heal_below=50.0, allow={'rock', 'stab', 'heal'}):
                        table[b](r)
                out = where(r)
            elif op == 'gidle':          # gidle:N: stand N ticks with the monitor's heavy stab on
                with r.guarded(heal_below=50.0, allow={'rock', 'stab', 'heal'}):
                    r.idle(int(v))
                out = [(b['slot'], b['pos'], b['d'], b['hp']) for b in g74_bugs(r) if b['d'] < 80]
            elif op == 'climb':          # climb:yaw,push: segments.climb_c (calm)
                import segments
                yaw, push = (float(t) for t in v.split(','))
                with r.calm():
                    segments.climb_c(r, yaw, int(push))
                out = where(r)
            elif op == 'dwalk':
                nums = [float(t) for t in v.split(',')]
                rc.use_a19b_sampler(r)
                with r.calm():
                    rc.a13d_walk(r, list(zip(nums[::2], nums[1::2])), 'dwalk')
            elif op == 'r2':
                from threats import POOL, STRIDE
                hold, ly, limit, period = (int(t) for t in v.split(','))
                gun = r.s.u32(rc.PLAYER + 0x20)
                p = r.rows[-1]['pos']
                bugs = sorted(g74_bugs(r), key=lambda b: b['d'])
                bug = bugs[0]
                out = dict(bug=bug, ticks=[])
                with r.calm():
                    try:
                        rc.a13_face(r, math.atan2(bug['pos'][0] - p[0], bug['pos'][2] - p[2]), tol=0.2, limit=20)
                    except Exception:  # noqa: BLE001
                        pass
                    for t in range(hold + limit):
                        b = r.s.read(POOL + bug['slot'] * STRIDE, 0x40)
                        g = struct.unpack('<3f', r.s.read(gun + 0xC0, 12))
                        e0 = r.s.u32(0x8106E0)
                        q = struct.unpack_from('<3f', r.s.read(POOL + bug['slot'] * STRIDE + 0xB0, 12))
                        pp = r.rows[-1]['pos']
                        want = (q[1] - pp[1] - 10.0) / max(1.0, math.dist((q[0], q[2]), (pp[0], pp[2])))
                        btn = rc.PAD['R2']
                        if t >= hold and (t - hold) % period == 0:
                            btn |= rc.PAD['CIRCLE']
                        sy = ly if g[1] > want / math.hypot(1, want) else 0x7F
                        r.set_pad(btn, 0x7F, sy)
                        r.step(1)
                        if t % 3 == 0 or b[0x36] or b[0x37]:
                            out['ticks'].append((t, hex(e0), [round(x, 2) for x in g], round(want, 2),
                                                 struct.unpack_from('<h', b, 0x34)[0],
                                                 hex(struct.unpack_from('<H', b, 0x36)[0]), b[0:8].hex(),
                                                 r.rows[-1]['m1F0'], round(r.rows[-1]['inf'])))
                        if not b[0] or struct.unpack_from('<h', b, 0x34)[0] <= 0:
                            break
                    r.set_pad(0)
                    r.step(4)
                out['after'] = [x for x in g74_bugs(r) if x['slot'] == bug['slot']]
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {'blog': res.setdefault('blog', [])}
                g71_steps(r, sub, sub_args)
                out = (sub.get('errs'), sub.get('log', [[None, None]])[-1][1] if sub.get('log') else None)
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:240]))
            log.append((st, 'ERR', where(r)))
            if stop:
                break
            continue
        log.append((st, out, where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'), charge=row.get('charge'))


def g76_gunners(r) -> list:
    """The live gunners (00147390): (slot, hp, (x, y, z), distance)."""
    import segments
    sn = r.monitor.read()
    return [(s_, h, [round(v, 1) for v in p], round(math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])), 1))
            for s_, b, h, p in sn.actors if b == segments.GUNNER and h > 0]


def g76_search(r, res, args) -> None:
    """GUIDED-51: AREA20 S38 (2). arg 'pre[:N]': the beats _g76_ladders, _g76_missiles, _g76_boxes (guarded, no heal),
    then N calm ticks watching the gunner every 10 (default 0). arg 'w:a,b,..[;use:x,z,yaw]': from a --save-exact
    state after the box, a fork checkpoint, then for each wait W: W calm ticks (the gunner logged every 20), the tag
    walk (segments.g76_tag8_walk) and the Use; the hits, C64 0x34, the place and the gunner per wait."""
    import segments
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    a = args.arg or 'pre'
    mode, _, rest = a.partition(':')
    res['gun0'] = g76_gunners(r)
    res['at0'] = where(r)
    if mode == 'pre':
        flog = res.setdefault('flyers', [])
        orig = r.raw_step

        def logged(orig=orig):
            row = orig()
            if r.frame_index % 10 == 0:
                sn = r.monitor.read()
                fl = [(s_, h, [round(v) for v in q]) for s_, b, h, q in sn.actors if b in (0x1383C0, 0x147390)
                      and h > 0 and math.dist((q[0], q[2]), (sn.pos[0], sn.pos[2])) < 100]
                if fl:
                    flog.append((r.frame_index, [round(v) for v in row['pos']], row['m1F0'], fl))
            return row
        r.raw_step = logged
        cli, mon = r.s._client, r.monitor
        ws = [int(v) for v in (rest or '0').split(',')]
        if len(ws) > 1:
            cli.call('checkpoint_save', name='g76p', timeout=60)
        ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
        n0 = len(r.rows)
        for w in ws:
            if len(ws) > 1:
                cli.call('checkpoint_restore', name='g76p', timeout=60)
                del r.rows[n0:]
                g15_refresh(r)
                mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
            n_ev = len(mon.events)
            segments.G76_DECK_WAIT = w
            rec = dict(w=w, beats=[])
            try:
                with r.guarded(allow={'rock', 'stab', 'melee', 'shoot'}):
                    for b in ('_g76_ladders', '_g76_boxes'):
                        segments.EXTRA_BEATS[b](r)
                        rec['beats'].append((b, where(r), g76_gunners(r)))
            except Exception as exc:  # noqa: BLE001
                rec['err'] = str(exc)[:160]
            rec['bad'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at'), e.get('near')) for e in mon.events[n_ev:]
                          if e['kind'] in ('hit', 'infected', 'rock', 'shoot')]
            res.setdefault('tries', []).append(rec)
            lost = sum(b[2] or 0 for b in rec['bad'] if b[0] == 'hit')
            if 'err' not in rec and lost <= 5:
                break
        res['c64_34'] = segments.c64(r, 0x34)
        return
    parts = rest.split(';')
    waits = [int(v) for v in parts[0].split(',')]
    use = None
    for p in parts[1:]:
        k, _, v = p.partition('=')
        if k == 'use':
            use = tuple(float(t) for t in v.split('/'))
    cli, mon = r.s._client, r.monitor
    cli.call('checkpoint_save', name='g76', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    out = res.setdefault('waits', [])
    for wait in waits:
        cli.call('checkpoint_restore', name='g76', timeout=60)
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        rec = dict(wait=wait, gun=[])
        try:
            with r.calm():
                for k in range(wait):
                    r.set_pad(0)
                    r.step(1)
                    if k % 40 == 0:
                        rec['gun'].append((k, g76_gunners(r)))
            with r.guarded(allow={'rock', 'stab', 'melee', 'shoot'}):
                segments.g76_tag8_walk(r, log=rec['gun'])
                rec['at_use'] = where(r)
                if use:
                    segments.take_item(r, use[0], use[1], use[2], 'dog tag 8 g[6]')
                else:
                    segments.g76_tag8_take(r)
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:160]
        rec['end'] = where(r)
        rec['c64_34'] = segments.c64(r, 0x34)
        rec['gun_end'] = g76_gunners(r)
        rec['ticks'] = len(r.rows) - n0
        rec['bad'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at')) for e in mon.events[n_ev:]
                      if e['kind'] in ('hit', 'infected', 'rock')]
        out.append(rec)
        if not rec['bad'] and 'err' not in rec and rec['c64_34']:
            break


def g77_search(r, res, args) -> None:
    """GUIDED-52: AREA20 S38 (3), g74's end to [32]'s quad (x 148..180, z 226..305, data 0x8273B0, an XZ test).
    arg 'w:a,b,..;pts:x,z/x,z/..[;guard:rock,stab,..][;take:i,x,z,yaw]': a fork checkpoint, then for each wait W: W calm ticks (the
    gunners every 20), a full-stick run through the points (guarded), then up to 300 ticks until counter 0x34
    (D_0081080C) is 2; per wait the hits, the trace every 10 ticks and the gunners. 'take': segments.take_item from
    (x, z) facing yaw before the run to point i."""
    parts = dict(p.partition(':')[::2] for p in (args.arg or '').split(';') if p)
    waits = [int(v) for v in parts.get('w', '0').split(',')]
    pts = [tuple(float(t) for t in p.split(',')) for p in parts.get('pts', '').split('/') if p]
    allow = set(parts.get('guard', 'rock,stab,melee,shoot').split(','))
    take = [float(t) for t in parts['take'].split(',')] if parts.get('take') else None
    rc.use_sixteenth_sampler(r)
    rc.a13_settle(r, 3)
    res['gun0'] = g76_gunners(r)
    cli, mon = r.s._client, r.monitor
    if len(waits) > 1:
        cli.call('checkpoint_save', name='g77', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events))
    n0 = len(r.rows)
    out = res.setdefault('waits', [])
    for wait in waits:
        if len(waits) > 1:
            cli.call('checkpoint_restore', name='g77', timeout=60)
            del r.rows[n0:]
            g15_refresh(r)
            mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
        n_ev = len(mon.events)
        rec = dict(wait=wait, gun=[], trace=[])
        try:
            with r.calm():
                for k in range(wait):
                    r.set_pad(0)
                    r.step(1)
                    if k % 20 == 0:
                        rec['gun'].append((k, g76_gunners(r)))
            with r.guarded(allow=allow):
                for i, (x, z) in enumerate(pts):
                    if take and i == int(take[0]):
                        import segments
                        rec['took'] = segments.take_item(r, take[1], take[2], take[3], 'take')
                        rec['at_take'] = where(r)
                    for _ in range(400):
                        row = r.rows[-1]
                        if math.hypot(row['pos'][0] - x, row['pos'][2] - z) <= 1.5 or r.s.read(0x81080C, 4)[0] == 2:
                            break
                        r.stick_toward(x, z, 1.0)
                        r.step(1)
                        if len(r.rows) % 10 == 0:
                            rec['trace'].append((len(r.rows) - n0, [round(v, 1) for v in r.rows[-1]['pos']],
                                                 r.rows[-1]['m1F0'], r.rows[-1].get('hp'),
                                                 [(g[2], g[3]) for g in g76_gunners(r) if g[3] < 70]))
                    else:
                        raise TimeoutError(f'not reached ({x}, {z}): ' + str(where(r)))
                r.set_pad(0)
                for _ in range(300):
                    if r.s.read(0x81080C, 4)[0] == 2:
                        break
                    r.step(1)
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:200]
        r.set_pad(0)
        rec['c34'] = r.s.read(0x81080C, 4)[0]
        rec['end'] = where(r)
        rec['ticks'] = len(r.rows) - n0
        rec['gun_end'] = g76_gunners(r)
        rec['bad'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at')) for e in mon.events[n_ev:]
                      if e['kind'] in ('hit', 'infected', 'rock', 'heal')]
        out.append(rec)
        if not rec['bad'] and 'err' not in rec and rec['c34'] == 2:
            break


G78_GUN = 0x8297C0      # AREA21 [62] the Gatling (overlay behaviour)
G78_CANNON = 0x828700   # AREA21 [61] the cannon


def g78_node(r, beh: int):
    """The live pool node with behaviour `beh` (POOL + slot * STRIDE), or None."""
    import struct
    from threats import POOL, STRIDE, SLOTS
    for i in range(SLOTS):
        b = r.s.read(POOL + i * STRIDE, 0x14)
        if b[0] and struct.unpack_from('<I', b, 0x10)[0] == beh:
            return POOL + i * STRIDE
    return None


def g78_gun(r, node) -> dict:
    """The Gatling's state bytes (+0, +4..+7), yaw +0xC4, heat +0x22C and the player's action / +0x230 / +0x302."""
    import struct
    from route_capture import PLAYER
    b = r.s.read(node, 0x230)
    p = r.s.read(PLAYER, 0x310)
    return dict(st=b[0:8].hex(), yaw=round(struct.unpack_from('<f', b, 0xC4)[0], 3),
                heat=round(struct.unpack_from('<f', b, 0x22C)[0], 1), m=p[0x1F0], m1=p[0x1F1],
                ctx=struct.unpack_from('<i', p, 0x230)[0], p302=p[0x302],
                pos=[round(v, 1) for v in struct.unpack_from('<3f', p, 0xA0)], pyaw=round(struct.unpack_from('<f', p, 0xC4)[0], 3))


def g78_steps(r, res, args) -> None:
    """GUIDED-52: AREA21 (before the trigger). Ops ';'-separated: 'grid' (g18_grid: grid.bin + the pool),
    'go:x,z/x,z..' (full-stick run, soft), 'face:yaw', 'press:BTN,n' (press BTN, then n ticks logged),
    'gun' (the Gatling and player state), 'hold:btns,lx,ly,n,every' (hold the pad n ticks, the gun state logged every
    `every`; btns '+'-joined names or 0), 'idle:n', 'near:d' (the live pool within d: slot, behaviour, +0x34,
    position), 'node:beh' (the node address), 'hp:slot' (+0x34 and mailbox +0x36 of a slot); any other op goes to
    g74_steps (ladder, stick, take, climb, ...). Each op's output, the place and the vitals are logged."""
    import struct
    from threats import POOL, STRIDE
    rc.use_sixteenth_sampler(r)
    try:                         # not in plain control (a cable hang, a mounted gun): no settle
        rc.a13_settle(r, 3)
    except TimeoutError:
        pass
    log = res.setdefault('log', [])
    stop = (args.arg or '').startswith('!')
    for st in (args.arg or '').lstrip('!').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'grid':
                g18_grid(r, res, args)
                out = res.get('grid')
            elif op == 'go':
                pts = [tuple(float(t) for t in p.split(',')) for p in v.split('/')]
                with r.calm():
                    rc.sixteenth_run(r, pts, tol=1.5, limit=400, soft=True)
                out = where(r)
            elif op == 'face':
                with r.calm():
                    rc.a13_face(r, float(v), tol=0.05, limit=60)
                out = where(r)
            elif op == 'press':
                btn, n = v.split(',')
                with r.calm():
                    r.press(btn, 2)
                    out = []
                    for k in range(int(n)):
                        r.set_pad(0)
                        r.step(1)
                        if k % 10 == 0:
                            row = r.rows[-1]
                            out.append((k, row['m1F0'], [round(t, 1) for t in row['pos']]))
                gn = g78_node(r, G78_GUN)
                if gn:
                    out.append(g78_gun(r, gn))
            elif op == 'mount':          # mount:x,z,yaw: rc.a04_use until the player's action is 0x38 (a gun seat)
                x, z, yaw = (float(t) for t in v.split(','))
                with r.calm():
                    rc.a04_use(r, x, z, yaw, lambda row: row['m1F0'] == 0x38)
                    r.idle(30)
                gn = g78_node(r, G78_GUN)
                out = g78_gun(r, gn) if gn else None
            elif op == 'gun':
                gn = g78_node(r, G78_GUN)
                out = dict(node=hex(gn) if gn else None, **(g78_gun(r, gn) if gn else {}))
            elif op == 'hold':
                btns, lx, ly, n, every = v.split(',')
                mask = 0
                for b in btns.split('+'):
                    if b and b != '0':
                        mask |= rc.PAD[b]
                gn = g78_node(r, G78_GUN)
                out = []
                with r.calm():
                    for k in range(int(n)):
                        r.set_pad(mask, int(lx, 0), int(ly, 0))
                        r.step(1)
                        if k % int(every) == 0 and gn:
                            out.append((k, g78_gun(r, gn)))
                    r.set_pad(0)
                    r.step(1)
                if gn:
                    out.append(('end', g78_gun(r, gn)))
            elif op == 'idle':
                with r.calm():
                    r.idle(int(v))
                out = where(r)
            elif op == 'near':
                sn = r.monitor.read()
                out = sorted((round(math.dist(p, sn.pos), 1), s_, hex(b), h, [round(t, 1) for t in p])
                             for s_, b, h, p in sn.actors if math.dist(p, sn.pos) < float(v))
            elif op == 'node':
                n_ = g78_node(r, int(v, 16))
                out = hex(n_) if n_ else None
            elif op == 'hp':
                b = r.s.read(POOL + int(v) * STRIDE, 0x40)
                out = (b[0:8].hex(), struct.unpack_from('<h', b, 0x34)[0], hex(struct.unpack_from('<H', b, 0x36)[0]))
            else:                        # every other op: g74_steps (ladder, stick, take, climb, ...)
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g74_steps(r, sub, sub_args)
                out = (sub.get('errs'), sub.get('log', [[None, None]])[-1][1] if sub.get('log') else None)
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:240]))
            log.append((st, 'ERR', where(r)))
            if stop:
                break
            continue
        log.append((st, out, where(r)))
    res['end'] = where(r)
    sn = r.monitor.read()
    res['vitals'] = dict(hp=sn.hp, inf=sn.inf)


G79_P1 = 0x14EC00       # phase 1, the horned column creature (0014EC00, 1000 HP)
G79_GUNPOS = (40.0, 75.0, 205.0)   # the Gatling [62]


def g79_pool(r, radius: float = 1e9, skip=(0x219550, 0x15AFA0, 0x15B030)) -> list:
    """Every live pool node (not pickups) within `radius`: (slot, behaviour, +0x34, +4..+7, position)."""
    import struct
    from threats import POOL, STRIDE, SLOTS
    p = r.rows[-1]['pos']
    out = []
    for i in range(SLOTS):
        b = r.s.read(POOL + i * STRIDE, 0xC0)
        if not b[0]:
            continue
        beh = struct.unpack_from('<I', b, 0x10)[0]
        q = struct.unpack_from('<3f', b, 0xB0)
        if beh in skip or math.dist(q, p) > radius:
            continue
        out.append((i, hex(beh), struct.unpack_from('<h', b, 0x34)[0], b[4:8].hex(), [round(v, 1) for v in q]))
    return out


def g79_p1(r, beh: int = G79_P1):
    """The phase creature's state: node, HP +0x34, mailbox +0x36, +0..+7, pattern +0x255, +0x5D, position, the
    bearing from the Gatling and the gun yaw that faces it (bearing - pi); None when no such node lives."""
    import struct
    n = g78_node(r, beh)
    if not n:
        return None
    b = r.s.read(n, 0x260)
    q = struct.unpack_from('<3f', b, 0xB0)
    g = G79_GUNPOS
    brg = math.atan2(q[0] - g[0], q[2] - g[2])
    want = (brg - math.pi + math.pi) % (2 * math.pi) - math.pi
    return dict(node=hex(n), hp=struct.unpack_from('<h', b, 0x34)[0], mb=hex(struct.unpack_from('<H', b, 0x36)[0]),
                st=b[0:8].hex(), pat=b[0x255], b5d=hex(b[0x5D]), pos=[round(v, 1) for v in q],
                d=round(math.dist((q[0], q[2]), (g[0], g[2])), 1), want=round(want, 3),
                pitch=round(math.atan2(q[1] - g[1] - 1.0, max(1.0, math.dist((q[0], q[2]), (g[0], g[2])))), 3))


def g79_rounds(r, beh: int = 0x825C70) -> list:
    """The Gatling's live rounds (effect behaviour 0x825C70): slot, position, +0xC0..+0xCC."""
    import struct
    from threats import POOL, STRIDE, SLOTS
    out = []
    for i in range(SLOTS):
        b = r.s.read(POOL + i * STRIDE, 0xD0)
        if b[0] and struct.unpack_from('<I', b, 0x10)[0] == beh:
            out.append((i, [round(v, 2) for v in struct.unpack_from('<3f', b, 0xB0)],
                        [round(v, 3) for v in struct.unpack_from('<4f', b, 0xC0)]))
    return out


def g79_steps(r, res, args) -> None:
    """GUIDED-53: the AREA21 fight. Ops: 'pool:R' (every live non-pickup node within R), 'p1[:beh]' (the phase
    creature, g79_p1), 'rounds' (the Gatling's rounds), 'rb:a,b' (segment beats, guard heal only), 'watch:N,every'
    (pad released N ticks; the creature, the gun and the vitals every `every`; blobs within 60), 'fire:N,lx,ly,every'
    (fire held N ticks with the stick at (lx, ly); gun, rounds and creature logged every `every`), 'track:N,every,
    maxheat,tol' (aim loop: the yaw stick steers the gun yaw +0xC4 to the creature's bearing - pi, fire while the
    creature's y > 10, the error < tol and the heat < maxheat; stop firing until the heat is under maxheat - 300);
    'mem:addr,len' (hex). Every other op goes to g78_steps."""
    import struct
    import segments
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    stop = (args.arg or '').startswith('!')
    for st in (args.arg or '').lstrip('!').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'pool':
                out = g79_pool(r, float(v) if v else 1e9)
            elif op == 'p1':
                out = g79_p1(r, int(v, 16) if v else G79_P1)
            elif op == 'rounds':
                out = g79_rounds(r)
            elif op == 'gun':
                gn = g78_node(r, G78_GUN)
                out = g78_gun(r, gn) if gn else None
            elif op == 'hull':           # hull:ymin: wait (pad released, <= 900 ticks) until the creature's y > ymin,
                n_ = g78_node(r, G79_P1)     # then its hull chain: the x5 records (mask byte 1 & 0x80) in full,
                with r.calm():               # the other records' centroid bounds, the node position and +0x5D
                    for _ in range(900):
                        if struct.unpack_from('<f', r.s.read(n_ + 0xB4, 4))[0] > float(v or 40):
                            break
                        r.set_pad(0)
                        r.step(1)
                recs = g14_hullrecs(r, n_)
                q = [round(t, 1) for t in struct.unpack_from('<3f', r.s.read(n_ + 0xB0, 12))]
                cs = [x[3] for x in recs if x[3]]
                out = dict(pos=q, b5d=hex(r.s.read(n_ + 0x5C, 4)[1]), n=len(recs),
                           x5=[x for x in recs if int(x[0][2:4], 16) & 0x80],
                           lo=[min(c[i] for c in cs) for i in range(3)], hi=[max(c[i] for c in cs) for i in range(3)],
                           masks=sorted({x[0] for x in recs}))
            elif op == 'aim':            # aim:n,every,maxheat,tol,blob_r,lead,aim_dy: g79_track
                a = [float(t) for t in v.split(',')]
                kw = dict(zip(('n', 'every', 'maxheat', 'tol', 'blob_r', 'lead', 'aim_dy'), a))
                kw['n'], kw['every'] = int(kw['n']), int(kw.get('every', 30))
                out = g79_track(r, **kw)
            elif op == 'p80':            # p80:n,every,maxheat,blob_r,aim_dy,gap,burst,hold,tol,stop_hp: g80_track
                a = [float(t) for t in v.split(',')]
                kw = dict(zip(('n', 'every', 'maxheat', 'blob_r', 'aim_dy', 'gap', 'burst', 'hold', 'tol', 'stop_hp',
                               'kill_lead', 'acc_lead', 'aim_body', 'ff', 'd0', 'd1'), a))
                if 'd0' in kw:
                    kw['dbg'] = (int(kw.pop('d0')), int(kw.pop('d1')))
                for key in ('n', 'every', 'burst', 'hold', 'stop_hp', 'aim_body'):
                    if key in kw:
                        kw[key] = int(kw[key])
                if 'dbg' in kw:
                    pass
                out = g80_track(r, **kw)
            elif op == 'bw':             # bw:n[,btn,lx,ly]: g80_blobwatch
                a_ = v.split(',')
                out = g80_blobwatch(r, int(a_[0]), *(a_[1:] or []))
            elif op == 'hc':             # hc:n,every: the creature's hull centroids by mask while the pad rests
                n_, e_ = (int(t) for t in v.split(','))
                out = []
                with r.calm():
                    for k_ in range(n_):
                        r.set_pad(0)
                        r.step(1)
                        if k_ % e_ == 0:
                            nd = g78_node(r, G79_P1)
                            q = struct.unpack_from('<3f', r.s.read(nd + 0xB0, 12))
                            st_ = r.s.read(nd + 4, 4)[:2]
                            grp = {}
                            for x in g14_hullrecs(r, nd):
                                if x[3]:
                                    grp.setdefault(x[0], []).append(x[3])
                            out.append((k_, st_.hex(), [round(t) for t in q], {m: [round(sum(c[i] for c in cs) / len(cs) - q[i])
                                        for i in range(3)] + [len(cs)] for m, cs in grp.items()}))
            elif op == 'fb':             # fb:hold,n: g80_burst
                h_, n_ = (int(t) for t in v.split(','))
                out = g80_burst(r, h_, n_)
            elif op == 'resp':           # resp:lx,ly,n,m: the stick n ticks then neutral m ticks; (yaw, pitch) every 5
                lx, ly, n, m = (int(t, 0) for t in v.split(','))
                gn = g78_node(r, G78_GUN)
                out = []
                with r.calm():
                    for k in range(n + m):
                        r.set_pad(0, lx, ly) if k < n else r.set_pad(0)
                        r.step(1)
                        if k % 5 == 4:
                            g = g79_gunstate(r, gn)
                            out.append((k + 1, round(g[0], 4), round(g[1], 4)))
            elif op == 'pad':            # pad:btn,lx,ly,n (btn a PAD name or 0), calm, then released one tick
                btn, lx, ly, n = v.split(',')
                with r.calm():
                    for _ in range(int(n)):
                        r.set_pad(rc.PAD[btn] if btn != '0' else 0, int(lx, 0), int(ly, 0))
                        r.step(1)
                    r.set_pad(0)
                    r.step(1)
                out = where(r)
            elif op == 'mem':
                a, n = v.split(',')
                out = r.s.read(int(a, 16), int(n, 0)).hex()
            elif op == 'rb':
                with r.guarded(allow={'heal'}):
                    for b in v.split(','):
                        segments.EXTRA_BEATS[b](r)
                out = where(r)
            elif op == 'watch':
                n, every = (int(t) for t in v.split(','))
                gn = g78_node(r, G78_GUN)
                out = []
                with r.calm():
                    for k in range(n):
                        r.set_pad(0)
                        r.step(1)
                        if k % every == 0:
                            row = r.rows[-1]
                            out.append((k, g79_p1(r), g78_gun(r, gn) if gn else None, row['m1F0'], round(row['hp']),
                                        round(row['inf']), g79_pool(r, 60.0)))
            elif op == 'fire':
                n, lx, ly, every = v.split(',')
                gn = g78_node(r, G78_GUN)
                out = []
                with r.calm():
                    for k in range(int(n)):
                        r.set_pad(rc.PAD['SQUARE'], int(lx, 0), int(ly, 0))
                        r.step(1)
                        if k % int(every) == 0:
                            out.append((k, g78_gun(r, gn), g79_rounds(r)[:3], g79_p1(r)))
                    r.set_pad(0)
                    r.step(1)
            elif op == 'track':
                n, every, maxheat, tol = v.split(',')
                n, every, maxheat, tol = int(n), int(every), float(maxheat), float(tol)
                gn = g78_node(r, G78_GUN)
                out = []
                cool = False
                with r.calm():
                    for k in range(n):
                        c = g79_p1(r)
                        gs = g78_gun(r, gn)
                        if c is None:
                            r.set_pad(0)
                            r.step(1)
                            if k % every == 0:
                                out.append((k, 'no creature', gs))
                            continue
                        err = (c['want'] - gs['yaw'] + math.pi) % (2 * math.pi) - math.pi
                        # lx 0xFF decreases the yaw (GUIDED-52); proportional, small dead band
                        lx = 0x7F if abs(err) < 0.02 else (0x00 if err > 0 else 0xFF) if abs(err) > 0.3 else \
                            int(0x7F - max(-0x7F, min(0x80, err / 0.3 * 0x7F)))
                        lx = max(0, min(0xFF, lx))
                        if gs['heat'] >= maxheat:
                            cool = True
                        elif gs['heat'] < maxheat - 300:
                            cool = False
                        fire = (not cool) and c['pos'][1] > 10 and abs(err) < tol
                        r.set_pad(rc.PAD['SQUARE'] if fire else 0, lx, 0x7F)
                        r.step(1)
                        if k % every == 0:
                            row = r.rows[-1]
                            out.append((k, c['hp'], c['pat'], c['st'], c['pos'], c['want'], gs['yaw'], gs['heat'],
                                        fire, round(row['hp']), round(row['inf']), gs['m'], gs['p302']))
                    r.set_pad(0)
                    r.step(1)
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g78_steps(r, sub, sub_args)
                out = (sub.get('errs'), sub.get('log', [[None, None]])[-1][1] if sub.get('log') else None)
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:240]))
            log.append((st, 'ERR', where(r)))
            if stop:
                break
            continue
        log.append((st, out, where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'))


G79_BLOB = 0x14C220      # phase 1's blobs (5 HP, aimed at the player; contact -15 / +15 and throws a gunner off)
_G79_SCAN = None


def g79_scan(r) -> list:
    """One PINE request: every live slot's (slot, behaviour, +0x34, position)."""
    import struct
    from threats import POOL, STRIDE, SLOTS
    global _G79_SCAN
    if _G79_SCAN is None:
        _G79_SCAN = b''.join(struct.pack('<BI', 2, POOL + i * STRIDE + o) for i in range(SLOTS)
                             for o in (0x00, 0x10, 0x34, 0xB0, 0xB4, 0xB8))
    d = r.s.pine.request(_G79_SCAN)
    out = []
    for i in range(SLOTS):
        st, beh, hp, x, y, z = struct.unpack_from('<IIi3f', d, i * 24)
        if st & 0xFF:
            out.append((i, beh, struct.unpack('<h', struct.pack('<H', hp & 0xFFFF))[0], (x, y, z)))
    return out


def g79_gunstate(r, gn) -> tuple:
    """(yaw +0xC4, pitch asin(+0x74), heat +0x22C, player action m1F0)."""
    import struct
    b = r.s.read(gn + 0x70, 0x1C0)
    yaw = struct.unpack_from('<f', b, 0xC4 - 0x70)[0]
    sp = max(-1.0, min(1.0, struct.unpack_from('<f', b, 0x74 - 0x70)[0]))
    heat = struct.unpack_from('<f', b, 0x22C - 0x70)[0]
    return yaw, math.asin(sp), heat


def g79_aim(tgt, vel, src=(40.0, 77.0, 205.0), speed: float = 7.0) -> tuple:
    """Yaw (bearing - pi) and pitch from the gun to `tgt` led by `vel` (per tick) over the rounds' flight."""
    p = tgt
    for _ in range(3):
        t = math.dist(p, src) / speed
        p = (tgt[0] + vel[0] * t, tgt[1] + vel[1] * t, tgt[2] + vel[2] * t)
    dx, dy, dz = p[0] - src[0], p[1] - src[1], p[2] - src[2]
    yaw = (math.atan2(dx, dz) - math.pi + math.pi) % (2 * math.pi) - math.pi
    return yaw, math.atan2(dy, math.hypot(dx, dz)), p


def g79_track(r, n: int, every: int = 30, maxheat: float = 850.0, tol: float = 0.03, blob_r: float = 220.0,
              lead: float = 1.0, aim_dy: float = 0.0, remount: bool = True, stop_hp: int = -1) -> dict:
    """The phase-1 aim loop from the Gatling seat, n ticks: per tick one pool scan; the target is the nearest blob
    within blob_r of the gun, else the creature (aimed at its node + aim_dy, led by its velocity x lead) while its
    y > 10, else its bearing at pitch 0. Yaw stick: lx 0xFF lowers the yaw; pitch stick: ly 0xFF raises the barrel
    (both proportional, saturating at 0.3 / 0.25 rad). Fire (Square) while both errors < tol and not cooling (cool
    from maxheat down to maxheat - 300). Thrown off (action not 0x38) and in control: remount (a04_use). Stops when
    the creature's HP <= stop_hp."""
    import segments
    gn = g78_node(r, G78_GUN)
    log, prev, cool, gprev = [], {}, False, None
    rmin, rdone, hp_last = {}, {}, None
    stats = dict(fired=0, remounts=0, blobs_shot=0, p1_hits=[], thrown=0)
    hp0 = None
    with r.calm():
        for k in range(n):
            row = r.rows[-1]
            if row['m1F0'] != 0x38:
                if row['m1F0'] in (0x3E,):
                    stats['thrown'] += 1 if (k == 0 or log and log[-1][0] != 'thrown') else 0
                r.set_pad(0)
                r.step(1)
                if remount and rc.in_control(r.rows[-1]):
                    try:
                        rc.a04_use(r, 40.0, 213.0, math.pi, lambda x: x['m1F0'] == 0x38)
                        stats['remounts'] += 1
                    except Exception as exc:  # noqa: BLE001
                        stats.setdefault('remount_fail', []).append((k, str(exc)[:90]))
                        if len(stats['remount_fail']) > 3:
                            stats['end'] = 'remount failed'
                            break
                    r.idle(20)
                continue
            sc = g79_scan(r)
            p1 = next((a for a in sc if a[1] == G79_P1), None)
            if p1 is None:
                r.set_pad(0)
                r.step(1)
                stats['end'] = 'no creature'
                break
            if hp0 is None:
                hp0 = p1[2]
            if p1[2] <= stop_hp:
                stats['end'] = f'hp {p1[2]}'
                break
            for a in sc:                 # each round's closest approach to the creature's node (offset kept)
                if a[1] == 0x825C70:
                    d = math.dist(a[3], p1[3])
                    m = rmin.get(a[0])
                    if m is None and a[0] in rdone and d < 60:
                        rdone.pop(a[0])
                    if m is None or d < m[0]:
                        rmin[a[0]] = (d, [round(a[3][i] - p1[3][i]) for i in range(3)], k)
                    elif d > m[0] + 30 and a[0] not in rdone:
                        rdone[a[0]] = rmin.pop(a[0])
                        stats.setdefault('rounds', []).append((rdone[a[0]][2], round(rdone[a[0]][0]), rdone[a[0]][1]))
            if hp_last is not None and p1[2] != hp_last:
                stats['p1_hits'].append((k, hp_last - p1[2]))
            hp_last = p1[2]
            vel = {}
            for a in sc:
                if a[0] in prev:
                    vel[a[0]] = tuple(a[3][i] - prev[a[0]][i] for i in range(3))
            prev = {a[0]: a[3] for a in sc if a[1] in (G79_P1, G79_BLOB)}
            blobs = sorted((math.dist(a[3], (40, 77, 205)), a) for a in sc if a[1] == G79_BLOB and a[2] > 0)
            yaw, pitch, heat = g79_gunstate(r, gn)
            kind = 'idle'
            if blobs and blobs[0][0] < blob_r:
                a = blobs[0][1]
                v = vel.get(a[0], (0.0, 0.0, 0.0))
                wy, wp, _ = g79_aim(a[3], v)
                kind = 'blob'
            elif p1[3][1] > 10:
                v = vel.get(p1[0], (0.0, 0.0, 0.0))
                wy, wp, _ = g79_aim((p1[3][0], p1[3][1] + aim_dy, p1[3][2]), tuple(lead * t for t in v))
                kind = 'p1'
            else:
                wy, wp, _ = g79_aim(p1[3], (0.0, 0.0, 0.0))
                wp = 0.0
            ey = (wy - yaw + math.pi) % (2 * math.pi) - math.pi
            ep = wp - pitch
            vy = ((yaw - gprev[0] + math.pi) % (2 * math.pi) - math.pi) if gprev else 0.0
            vp = (pitch - gprev[1]) if gprev else 0.0
            gprev = (yaw, pitch)
            # the gun's sticks are digital (0xA0 does nothing, 0xBF = full): acceleration about 0.0015 a tick^2,
            # and the turn stops about one tick after release; so bang-bang: hold toward the error, release once
            # the error is within the current speed (or the dead band)
            def bang(err, vel, dz=0.003):    # the stick reaches the gun about 2 ticks later (coast ~2.4 ticks)
                if abs(err) <= dz or (err * vel > 0 and abs(err) <= 2.6 * abs(vel) + dz):
                    return 0
                return 1 if err > 0 else -1
            sy, sp = bang(ey, vy), bang(ep, vp)
            lx = 0x7F if sy == 0 else (0x00 if sy > 0 else 0xFF)
            ly = 0x7F if sp == 0 else (0xFF if sp > 0 else 0x00)
            if heat >= maxheat:
                cool = True
            elif heat < maxheat - 300:
                cool = False
            fire = kind != 'idle' and not cool and abs(ey) < tol and abs(ep) < tol
            r.set_pad(rc.PAD['SQUARE'] if fire else 0, lx, ly)
            r.step(1)
            stats['fired'] += fire
            if k % every == 0:
                row = r.rows[-1]
                log.append((k, kind, p1[2], [round(t) for t in p1[3]], round(ey, 2), round(ep, 2), round(heat),
                            round(row['hp']), round(row['inf']), len(blobs)))
        r.set_pad(0)
        r.step(1)
    p1 = next((a for a in g79_scan(r) if a[1] == G79_P1), None)
    stats['hp'] = (hp0, p1[2] if p1 else None)
    return dict(stats=stats, log=log)


# ---- GUIDED-54: phase 1 paced fire (the hit tally 001513B0) and the blob guard -----------------------------------
G80_ROUND = 0x825C70     # a Gatling round (effect behaviour)
G80_SRC = (40.0, 89.0, 205.0)   # the rounds' line passes (40, 88.8, 205) (a round at birth, pitch 0.28)


def g80_tally(r, node: int) -> dict:
    """Phase 1's state +4/+5/+6 and its hit tally (ctl = +0x1F0): the window sum ctl+0x50, the leap total ctl+0x52,
    the grace ctl+0x60, the window ctl+0x61 (25 at a hit, counts down; a hit at 0 starts a new sum), the pattern
    ctl+0x65. 001513B0: in state 1 a window sum of 25 or more (or a 0xA000 hit) knocks it under (state 2)."""
    import struct
    a = r.s.read(node + 4, 4)
    b = r.s.read(node + 0x228, 0x30)
    climb, fall = struct.unpack_from('<2f', b, 0)
    b = b[0x18:]
    return dict(st=a[0], mv=a[1], step=a[2], sum=struct.unpack_from('<h', b, 0)[0],
                total=struct.unpack_from('<h', b, 2)[0], grace=b[0x10], win=b[0x11], pat=b[0x15],
                climb=climb, fall=fall)


def g80_lead(p, v, acc=(0.0, 0.0, 0.0), src=G80_SRC, speed: float = 7.0, delay: float = 2.0) -> tuple:
    """Yaw (bearing - pi), pitch and flight ticks from the gun to `p` moving at `v` with `acc` (per tick), the round
    leaving `delay` ticks from now."""
    q = p
    t = 0.0
    for _ in range(4):
        t = math.dist(q, src) / speed + delay
        q = tuple(p[i] + v[i] * t + 0.5 * acc[i] * t * t for i in range(3))
    dx, dy, dz = q[0] - src[0], q[1] - src[1], q[2] - src[2]
    yaw = (math.atan2(dx, dz) - math.pi + math.pi) % (2 * math.pi) - math.pi
    g80_lead.last = q
    return yaw, math.atan2(dy, math.hypot(dx, dz)), t - delay


def g80_track(r, n: int, every: int = 30, maxheat: float = 850.0, blob_r: float = 330.0, aim_dy: float = -35.0,
              gap: float = 30.0, burst: int = 2, hold: int = 8, tol: float = 0.02, stop_hp: int = -1,
              remount: bool = True, blob_first: bool = False, kill_lead: float = 45.0, acc_lead: float = 1.0, aim_body: int = 1, dbg=None, ff: float = 3.0,
              live_mount: bool = False, heal_at: float = 0.0, heal_items=(0x1E, 0x1F), heal_gap: int = 70) -> dict:
    """The phase-1 loop from the Gatling seat, n ticks. Blobs (0014C220, 5 HP: one round kills) within blob_r of the
    gun are shot first, led with their velocity and fall. The creature is shot in bursts of `burst` rounds (Square
    held `hold` ticks) so that hits closer than `gap` ticks never sum to 25 (the knock-under): a burst starts only
    when the chain of the tally's last hit, the rounds in flight (eta = distance / 7) and the new ones stays under
    25. GUIDED-64 options (off by default, as g81_track): live_mount remounts at the live point (g82_mount) after
    a throw (a04_use's approach let walkway bugs grab, scout s64_p1f); heal_at uses heal_items from the status page
    while seated (heal_gap ticks after a mount).
    25. Logs the blobs' lives, the player's hits and the creature's damage."""
    import struct
    gn = g78_node(r, G78_GUN)
    log, prev, pvel, gprev = [], {}, {}, None
    rounds, blobs_seen, ev = {}, {}, []
    stats = dict(fired=0, remounts=0, thrown=0, bursts=0, p1_hits=[], player_hits=[], blobs=[])
    cool, hp0, hp_last, burst_left, kind_last, eta_last = False, None, None, 0, 'idle', 0.0
    body_cache = {}
    wprev = None
    php = r.rows[-1]['hp']
    seated = heal_gap
    with r.calm():
        for k in range(n):
            row = r.rows[-1]
            if row['hp'] < php - 0.5:
                stats['player_hits'].append((k, round(php - row['hp'], 1), round(row['inf']), row['m1F0']))
            php = row['hp']
            if row['m1F0'] != 0x38:
                if not stats['thrown'] or ev[-1:] != [('thrown',)]:
                    stats['thrown'] += 1
                    ev.append(('thrown',))
                    log.append((k, 'thrown', row['m1F0']))
                seated = 0
                r.set_pad(0)
                r.step(1)
                if remount and rc.in_control(r.rows[-1]):
                    try:
                        if live_mount:
                            mres = g82_mount(r, tries=3)
                            if not mres['ok']:
                                raise TimeoutError('live mount: ' + json.dumps(mres['tries'][-1])[:200])
                        else:
                            rc.a04_use(r, 40.0, 213.0, math.pi, lambda x: x['m1F0'] == 0x38)
                        stats['remounts'] += 1
                        ev.append(('remount', k))
                        log.append((k, 'remount', r.rows[-1]['m1F0']))
                    except Exception as exc:  # noqa: BLE001
                        stats.setdefault('remount_fail', []).append((k, str(exc)[:90]))
                        if len(stats['remount_fail']) > 3:
                            stats['end'] = 'remount failed'
                            break
                    r.idle(20)
                    php = r.rows[-1]['hp']
                continue
            seated = seated + 1 if row['m1F0'] == 0x38 else 0
            if heal_at and row['hp'] <= heal_at and seated >= heal_gap:
                import segments
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_items if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        hb_ = segments.use_healing38(r, item)
                        stats.setdefault('heals', []).append((k, hex(item), hb_))
                    except Exception as exc:  # noqa: BLE001
                        stats.setdefault('heals', []).append((k, hex(item), str(exc)[:120]))
                        seated = 0
                    php = r.rows[-1]['hp']
                    continue
            sc = g79_scan(r)
            p1 = next((a for a in sc if a[1] == G79_P1), None)
            if p1 is None:
                r.set_pad(0)
                r.step(1)
                stats['end'] = 'no creature'
                break
            node = 0x7A5640 + p1[0] * 0x2F0
            ta = g80_tally(r, node)
            if hp0 is None:
                hp0 = p1[2]
            sk = (ta['st'], ta['mv'], ta['climb'] > 0)
            if stats.get('_sk') != sk:
                stats.setdefault('phases', []).append((k, ta['st'], ta['mv'], ta['step'], 'up' if sk[2] else 'down',
                                                       p1[2], round(p1[3][1])))
                stats['_sk'] = sk
            if hp_last is not None and p1[2] != hp_last:
                stats['p1_hits'].append((k, hp_last - p1[2], ta['st'], ta['sum'], round(p1[3][1]),
                                         round(math.dist(p1[3], G80_SRC))))
            hp_last = p1[2]
            if p1[2] <= stop_hp:
                stats['end'] = f'hp {p1[2]}'
                break
            # rounds: births (kind and eta at birth) and ends
            live = {a[0] for a in sc if a[1] == G80_ROUND}
            for s in live - set(rounds):
                rounds[s] = dict(born=k, kind=kind_last, eta=k + eta_last)
            for a in sc:                 # each p1 round's closest approach to the creature's node (offset kept)
                if a[1] == G80_ROUND and a[0] in rounds and rounds[a[0]]['kind'] == 'p1':
                    d_ = math.dist(a[3], p1[3])
                    if d_ < rounds[a[0]].get('md', (1e9,))[0]:
                        rounds[a[0]]['md'] = (round(d_), [round(a[3][i] - p1[3][i]) for i in range(3)],
                                              round(math.dist(p1[3], G80_SRC)), ta['st'])
            for s in set(rounds) - live:
                v_ = rounds.pop(s)
                if v_['kind'] == 'p1':
                    stats.setdefault('miss', []).append((v_['born'], k - v_['born'], v_.get('md')))
            # blobs: lives
            cur = {a[0]: a for a in sc if a[1] == G79_BLOB}
            for s, a in cur.items():
                b = blobs_seen.setdefault(s, dict(born=k, first=[round(t) for t in a[3]], mind=1e9))
                b['last'], b['hp'], b['seen'] = [round(t) for t in a[3]], a[2], k
                b['mind'] = min(b['mind'], math.dist(a[3], row['pos']))
            for s in [s for s in blobs_seen if s not in cur]:
                b = blobs_seen.pop(s)
                stats['blobs'].append((b['born'], b['seen'], b['first'], b['last'], b['hp'], round(b['mind'])))
            off = (0.0, aim_dy, 0.0)
            if aim_body == 2:            # the x5 records (mask 008000, bone 16): the point and its own motion
                bc = g80_body(r, node, body_cache, '008000')
                if bc:
                    p1 = (p1[0], p1[1], p1[2], bc)
            elif aim_body:
                bc = g80_body(r, node, body_cache)
                if bc:
                    off = tuple(bc[i] - p1[3][i] for i in range(3))
                    off = (off[0], off[1] + aim_dy, off[2])
            vel, acc = {}, {}
            for a in [x for x in sc if x[1] == G79_BLOB] + [p1]:
                if a[0] in prev:
                    vel[a[0]] = tuple(a[3][i] - prev[a[0]][i] for i in range(3))
                    if a[0] in pvel:
                        acc[a[0]] = tuple(vel[a[0]][i] - pvel[a[0]][i] for i in range(3))
            prev = {a[0]: a[3] for a in sc if a[1] == G79_BLOB}
            prev[p1[0]] = p1[3]
            pvel = vel
            yaw, pitch, heat = g79_gunstate(r, gn)
            kind = 'idle'
            near = sorted((math.dist(a[3], G80_SRC), a) for a in cur.values() if a[2] > 0)
            if blob_first and near and near[0][0] < blob_r:
                a = near[0][1]
                wy, wp, fl = g80_lead(a[3], vel.get(a[0], (0.0, 0.0, 0.0)), acc.get(a[0], (0.0, 0.0, 0.0)))
                kind = 'blob'
                ktol = max(0.008, min(0.04, 4.0 / max(1.0, near[0][0])))
            elif ta['st'] in (1, 2) and p1[3][1] > -110:
                wy, wp, fl = g80_lead(tuple(p1[3][i] + off[i] for i in range(3)), vel.get(p1[0], (0.0, 0.0, 0.0)),
                                      tuple(acc_lead * t for t in acc.get(p1[0], (0.0, 0.0, 0.0))))
                kind = 'p1' if g80_lead.last[1] - off[1] > 15 else 'aim'
                ktol = tol
            else:
                wy, wp, fl = g80_lead(p1[3], (0.0, 0.0, 0.0))
                wp = 0.0
                ktol = tol
            ey = (wy - yaw + math.pi) % (2 * math.pi) - math.pi
            ep = wp - pitch
            vy = ((yaw - gprev[0] + math.pi) % (2 * math.pi) - math.pi) if gprev else 0.0
            vp = (pitch - gprev[1]) if gprev else 0.0
            gprev = (yaw, pitch)

            def bang(err, v, dz=0.003):
                if abs(err) <= dz or (err * v > 0 and abs(err) <= 2.6 * abs(v) + dz):
                    return 0
                return 1 if err > 0 else -1
            # feed-forward: the aim point's own angular rate (the gun stops ~2 ticks after a release)
            wyv = ((wy - wprev[0] + math.pi) % (2 * math.pi) - math.pi) if wprev and kind == kind_last else 0.0
            wpv = (wp - wprev[1]) if wprev and kind == kind_last else 0.0
            wprev = (wy, wp)
            wyv, wpv = max(-0.03, min(0.03, wyv)), max(-0.03, min(0.03, wpv))
            sy, sp = bang(ey + ff * wyv, vy), bang(ep + ff * wpv, vp)
            lx = 0x7F if sy == 0 else (0x00 if sy > 0 else 0xFF)
            ly = 0x7F if sp == 0 else (0xFF if sp > 0 else 0x00)
            if heat >= maxheat:
                cool = True
            elif heat < maxheat - 300:
                cool = False
            aimed = abs(ey) < ktol and abs(ep) < ktol
            fire = False
            if kind == 'blob':
                burst_left = 0
                fire = aimed and not cool
            elif kind == 'p1' and ta['st'] == 1 and ta['mv'] == 0 and ta['step'] == 2 and ta['climb'] > 0 \
                    and ta['fall'] < 0 and ta['climb'] / -ta['fall'] - fl - 2 < kill_lead:
                # rising to the top of a leap (the spray at the top, half the time): knock it under first
                burst_left = 0
                fire = not cool and abs(ey) < 2 * ktol and abs(ep) < 2 * ktol
                if fire and (not ev or ev[-1][0] != 'kill'):
                    ev.append(('kill', k))
                    stats['kills'] = stats.get('kills', 0) + 1
            elif kind == 'p1' and ta['st'] == 2:
                # knocked under (00150260): the tally adds every hit and cannot knock it again; fire at will
                burst_left = 0
                fire = not cool and abs(ey) < 2 * ktol and abs(ep) < 2 * ktol
            elif kind == 'p1':
                if burst_left > 0:
                    fire = not cool and abs(ey) < 2 * ktol and abs(ep) < 2 * ktol
                    burst_left -= 1
                elif aimed and not cool:
                    # the chain: the tally's last hit, the rounds in flight at the creature, the new burst
                    t_new = k + 2 + fl
                    evs = [(v['eta'], 10) for v in rounds.values() if v['kind'] == 'p1' and v['eta'] > k - 3]
                    if ta['win'] > 0 and ta['st'] == 1:
                        evs.append((k - (25 - ta['win']), ta['sum']))
                    total, last = 10 * burst, t_new
                    for t, w in sorted(evs, reverse=True):
                        if last - t < gap:
                            total += w
                            last = t
                        else:
                            break
                    if total < 25 and ta['st'] == 1:
                        burst_left = hold - 1
                        stats['bursts'] += 1
                        fire = True
                    else:
                        stats.setdefault('why', {}).setdefault('chain', []).append(k)
                else:
                    stats.setdefault('why', {}).setdefault('aim' if not aimed else 'cool', []).append(
                        (k, round(ey, 3), round(ep, 3)) if not aimed and k % 5 == 0 else k)
            if dbg and dbg[0] <= k < dbg[1]:
                stats.setdefault('dbg', []).append((k, kind, ta['st'], round(p1[3][1]), round(g80_lead.last[1]),
                                                    round(ey, 3), round(ep, 3), fire, round(fl)))
            kind_last, eta_last = kind, (fl if kind == 'p1' else 0.0)
            r.set_pad(rc.PAD['SQUARE'] if fire else 0, lx, ly)
            r.step(1)
            stats['fired'] += fire
            if k % every == 0:
                row = r.rows[-1]
                log.append((k, kind, p1[2], ta['st'], ta['mv'], ta['pat'], [round(t) for t in p1[3]], round(ey, 2),
                            round(ep, 2), round(heat), round(row['hp']), round(row['inf']), len(near)))
        r.set_pad(0)
        r.step(1)
    p1 = next((a for a in g79_scan(r) if a[1] == G79_P1), None)
    stats['hp'] = (hp0, p1[2] if p1 else None)
    return dict(stats=stats, log=log)


def g80_burst(r, hold: int, n: int = 40) -> list:
    """Square held `hold` ticks from rest, then released; the ticks (from the press) at which new rounds appear."""
    seen = {a[0] for a in g79_scan(r) if a[1] == G80_ROUND}
    out = []
    with r.calm():
        for k in range(n):
            r.set_pad(rc.PAD['SQUARE'] if k < hold else 0)
            r.step(1)
            live = {a[0] for a in g79_scan(r) if a[1] == G80_ROUND}
            out += [(k, s) for s in live - seen]
            seen = live
    return out


def g80_blobwatch(r, n: int, btn: str = '0', lx: str = '0x7F', ly: str = '0x7F') -> dict:
    """n ticks with the pad held (btn, lx, ly): the player's hits, the blobs' lives (born, last seen, first/last
    position, nearest approach to the player) and where the player ended."""
    hits, seen, done = [], {}, []
    php = r.rows[-1]['hp']
    with r.calm():
        for k in range(n):
            r.set_pad(rc.PAD[btn] if btn != '0' else 0, int(lx, 0), int(ly, 0))
            r.step(1)
            row = r.rows[-1]
            if row['hp'] < php - 0.5:
                hits.append((k, round(php - row['hp'], 1), round(row['inf']), [round(t) for t in row['pos']]))
            php = row['hp']
            cur = {a[0]: a for a in g79_scan(r) if a[1] == G79_BLOB}
            for s_, a in cur.items():
                b = seen.setdefault(s_, dict(born=k, first=[round(t) for t in a[3]], mind=1e9))
                b['last'], b['seen'] = [round(t) for t in a[3]], k
                b['mind'] = min(b['mind'], round(math.dist(a[3], row['pos'])))
            for s_ in [s_ for s_ in seen if s_ not in cur]:
                b = seen.pop(s_)
                done.append((s_, b['born'], b['seen'], b['first'], b['last'], b['mind']))
    return dict(hits=hits, dead=done, alive=[(s_, b['born'], b['last'], b['mind']) for s_, b in seen.items()],
                end=[round(t, 1) for t in r.rows[-1]['pos']], m=r.rows[-1]['m1F0'])


def g80_body(r, node: int, cache: dict, mask: str = '000101'):
    """The world centroid of the creature's main hull group (38 records of mask 000101 on phase 1): the records'
    local vertex centroids are read once (cache), then each tick only the bone matrices (+0x110 table, +0x90)."""
    import struct
    if cache.get('node') != node:
        cache.clear()
        cache['node'] = node
        h = r.s.u32(node + 0x58)
        n = r.s.u32(h)
        rec, per = h + 4, {}
        for _ in range(min(n, 200)):
            head = r.s.read(rec, 8)
            stride, vc = struct.unpack_from('<Hh', head, 4)
            if vc > 0 and head[:3].hex() == mask:
                body = r.s.read(rec + 8, 16 + 12 * vc)
                vs = [struct.unpack_from('<3f', body, 16 + 12 * k) for k in range(vc)]
                c = [sum(v[i] for v in vs) / vc for i in range(3)]
                b = per.setdefault(head[3], [0, [0.0, 0.0, 0.0]])
                b[0] += 1
                for i in range(3):
                    b[1][i] += c[i]
            if not stride:
                break
            rec += stride
        cache['per'] = per
        cache['nb'] = max(per) + 1 if per else 0
    per = cache['per']
    if not per:
        return None
    tbl = r.s.read(node + 0x110, 4 * cache['nb'])
    tot, acc = 0, [0.0, 0.0, 0.0]
    for bone, (cnt, sc) in per.items():
        bp = struct.unpack_from('<I', tbl, 4 * bone)[0]
        m = struct.unpack('<16f', r.s.read(bp + 0x90, 64))
        for i in range(3):
            acc[i] += sc[0] * m[i] + sc[1] * m[4 + i] + sc[2] * m[8 + i] + cnt * m[12 + i]
        tot += cnt
    return tuple(a / tot for a in acc)


# ---- GUIDED-56: phase 2 (00151590, 2000 HP; endgame plan phase23, FULL_RUN_PLAN 57) --------------------------------
G81_P2 = 0x151590        # phase 2, the second form (state +4, move +5, step +6; ctl = +0x1F0)
G81_PIECE = 0x153540     # a burst piece (six a burst)
G81_BLOB = 0x14D1E0      # the burst's blobs (kind 1) and the double's (kind 2)
G81_BUG = 0x12A5D0       # a volley bug


def g81_ctl(r, node: int) -> dict:
    """Phase 2's bytes: state / move / step (+4..+6), hit points +0x34, the pending hit +0x36, and the control block:
    the clip event ctl+0, the stun total ctl+0x40, the volley pause ctl+0x42, the burst pause ctl+0x44, the hit
    pause ctl+0x50 (signed), ctl+0x57, the far flag ctl+0x58."""
    import struct
    a = r.s.read(node, 0x38)
    c = r.s.read(node + 0x1F0, 0x60)
    return dict(st=a[4], mv=a[5], step=a[6], hp=struct.unpack_from('<h', a, 0x34)[0],
                hit=struct.unpack_from('<H', a, 0x36)[0], ev=c[0], stun=struct.unpack_from('<h', c, 0x40)[0],
                volley=struct.unpack_from('<h', c, 0x42)[0], burst=struct.unpack_from('<h', c, 0x44)[0],
                pause=struct.unpack_from('<b', c, 0x50)[0], b57=c[0x57], far=c[0x58])


def g81_group(r, node: int, cache: dict, pred):
    """The world centroid of the hull records whose 3 mask bytes satisfy pred (records' local centroids read once,
    the bone matrices each call), as g80_body."""
    import struct
    key = (node, pred.__name__ if hasattr(pred, '__name__') else id(pred))
    if cache.get('key') != key:
        cache.clear()
        cache['key'] = key
        h = r.s.u32(node + 0x58)
        n = r.s.u32(h)
        rec, per = h + 4, {}
        for _ in range(min(n, 200)):
            head = r.s.read(rec, 8)
            stride, vc = struct.unpack_from('<Hh', head, 4)
            if vc > 0 and pred(head[:3]):
                body = r.s.read(rec + 8, 16 + 12 * vc)
                vs = [struct.unpack_from('<3f', body, 16 + 12 * k) for k in range(vc)]
                c = [sum(v[i] for v in vs) / vc for i in range(3)]
                b = per.setdefault(head[3], [0, [0.0, 0.0, 0.0]])
                b[0] += 1
                for i in range(3):
                    b[1][i] += c[i]
            if not stride:
                break
            rec += stride
        cache['per'] = per
        cache['nb'] = max(per) + 1 if per else 0
    per = cache['per']
    if not per:
        return None
    tbl = r.s.read(node + 0x110, 4 * cache['nb'])
    tot, acc = 0, [0.0, 0.0, 0.0]
    for bone, (cnt, sc) in per.items():
        bp = struct.unpack_from('<I', tbl, 4 * bone)[0]
        m = struct.unpack('<16f', r.s.read(bp + 0x90, 64))
        for i in range(3):
            acc[i] += sc[0] * m[i] + sc[1] * m[4 + i] + sc[2] * m[8 + i] + cnt * m[12 + i]
        tot += cnt
    return tuple(a / tot for a in acc)


def g81_bones(r, node: int, cache: dict, pred) -> dict:
    """Per bone, the world centroid of the hull records whose mask bytes satisfy pred (g81_group by bone)."""
    import struct
    g81_group(r, node, cache, pred)
    per = cache.get('per') or {}
    tbl = r.s.read(node + 0x110, 4 * cache['nb']) if per else b''
    out = {}
    for bone, (cnt, sc) in per.items():
        bp = struct.unpack_from('<I', tbl, 4 * bone)[0]
        m = struct.unpack('<16f', r.s.read(bp + 0x90, 64))
        out[bone] = tuple((sc[0] * m[i] + sc[1] * m[4 + i] + sc[2] * m[8 + i]) / cnt + m[12 + i] for i in range(3))
    return out


def g81_is_x5(head) -> bool:
    return bool(head[1] & 0x80)


def g81_track(r, n: int, mode: str = 'body', every: int = 30, maxheat: float = 850.0, tol: float = 0.02,
              body_mask: str = '', remount: bool = True, stop_hp: int = 0, stop_c36: bool = True,
              x5_from: int = 0, dbg=None, live_mount: bool = True, barrel: bool = True, heal_at: float = 0.0,
              heal_items=(0x1F,), brake_a: float = 0.01, heal_gap: int = 70, x5_face: bool = True,
              min_mag: float = 0.55, pause_gate: bool = True, heal_late=None) -> dict:
    """The phase-2 loop from the Gatling seat, n ticks. mode 'idle': no fire, the gun on the body; 'body': fire at
    the body (the records of body_mask, or every non-x5 record) whenever aimed and not cooling (850 / 550);
    'cancel': as body, but during a burst windup (state 1, move 5) aim at the x5 records (mask byte 1 & 0x80) and
    fire once the windup step is >= x5_from. Logs state changes, hits taken by the creature, pieces / blobs / bugs
    (birth, end, nearest approach to the player), the player's hits and each round's end point."""
    import struct
    gn = g78_node(r, G78_GUN)
    log, stats, ev = [], dict(fired=0, remounts=0, thrown=0, hits=[], player_hits=[], spawns=[], states=[],
                              rounds_end=[]), []
    prev, pvel, gprev, cool = {}, {}, None, False
    seen, rounds = {}, {}
    body_cache, x5_cache = {}, {}
    php = r.rows[-1]['hp']
    hp_last, sk_last, x5_bone = None, None, None
    body_pred = (lambda h: h.hex() == body_mask) if body_mask else (lambda h: not (h[1] & 0x80))
    body_pred.__name__ = 'body_' + (body_mask or 'nx5')
    seated = 0
    with r.calm():
        for k in range(n):
            row = r.rows[-1]
            if row['hp'] < php - 0.5:
                stats['player_hits'].append((k, round(php - row['hp'], 1), round(row['inf']), row['m1F0']))
            php = row['hp']
            if row['m1F0'] == 0x3F or row['hp'] <= 0:
                stats['end'] = 'dead'
                break
            if stop_c36 and r.s.read(0x81080C, 4)[2] in (2, 3):
                stats['end'] = 'c36 %d' % r.s.read(0x81080C, 4)[2]
                break
            if row['m1F0'] != 0x38:
                seated = 0
                if not ev or ev[-1] != 'thrown':
                    stats['thrown'] += 1
                    ev.append('thrown')
                    log.append((k, 'thrown', row['m1F0'], [round(t) for t in row['pos']]))
                r.set_pad(0)
                r.step(1)
                if remount and rc.in_control(r.rows[-1]):
                    try:
                        if live_mount:
                            mres = g82_mount(r, tries=3)
                            if not mres['ok']:
                                raise TimeoutError('live mount: ' + json.dumps(mres['tries'][-1])[:200])
                        else:
                            rc.a04_use(r, 40.0, 213.0, math.pi, lambda x: x['m1F0'] == 0x38)
                        stats['remounts'] += 1
                        ev.append('remount')
                        log.append((k, 'remount', r.rows[-1]['m1F0']))
                    except Exception as exc:  # noqa: BLE001
                        stats.setdefault('remount_fail', []).append((k, str(exc)[:90]))
                        if len(stats['remount_fail']) > 3:
                            stats['end'] = 'remount failed'
                            break
                    r.idle(20)
                    php = r.rows[-1]['hp']
                continue
            seated = seated + 1 if row['m1F0'] == 0x38 else 0
            if heal_late and k == heal_late[0]:
                heal_at = heal_late[1]
            if heal_at and row['hp'] <= heal_at and seated >= heal_gap:
                import segments
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_items if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        hb_ = segments.use_healing38(r, item)
                        stats.setdefault('heals', []).append((k, hex(item), hb_))
                    except Exception as exc:  # noqa: BLE001
                        stats.setdefault('heals', []).append((k, hex(item), str(exc)[:120]))
                        seated = 0
                    php = r.rows[-1]['hp']
                    continue
            sc = g79_scan(r)
            p2 = next((a for a in sc if a[1] == G81_P2), None)
            if p2 is None:
                r.set_pad(0)
                r.step(1)
                stats['end'] = 'no creature'
                break
            node = 0x7A5640 + p2[0] * 0x2F0
            ct = g81_ctl(r, node)
            sk = (ct['st'], ct['mv'], ct['step'])
            if sk != sk_last:
                stats['states'].append((k, sk, ct['hp'], [round(t) for t in p2[3]], ct['volley'], ct['burst'],
                                        ct['pause'], ct['far']))
                sk_last = sk
            if hp_last is not None and ct['hp'] != hp_last:
                stats['hits'].append((k, hp_last - ct['hp'], sk, ct['pause']))
            hp_last = ct['hp']
            if ct['hp'] <= stop_hp and ct['st'] != 1:
                stats['end'] = f"hp {ct['hp']}"
                break
            # pieces, blobs, bugs: lives
            cur = {a[0]: a for a in sc if a[1] in (G81_PIECE, G81_BLOB, G79_BLOB, G81_BUG)}
            for s_, a in cur.items():
                b = seen.setdefault(s_, dict(born=k, beh=hex(a[1]), first=[round(t) for t in a[3]], mind=1e9))
                b['last'], b['seen'] = [round(t) for t in a[3]], k
                b['mind'] = min(b['mind'], round(math.dist(a[3], row['pos'])))
            for s_ in [s_ for s_ in seen if s_ not in cur]:
                b = seen.pop(s_)
                stats['spawns'].append((b['beh'], b['born'], b['seen'], b['first'], b['last'], b['mind']))
            live = {a[0]: a for a in sc if a[1] == G80_ROUND}
            for s_, a in live.items():
                rounds[s_] = (rounds.get(s_, (k,))[0], [round(t) for t in a[3]], [round(t) for t in p2[3]])
            for s_ in [s_ for s_ in rounds if s_ not in live]:
                b = rounds.pop(s_)
                if len(stats['rounds_end']) < 400:
                    stats['rounds_end'].append((b[0], k - b[0], b[1], b[2]))
            windup = ct['st'] == 1 and ct['mv'] == 5
            tgt = None
            if mode == 'cancel' and windup and x5_face and ct['step'] >= x5_from:
                o_, _d = g82_barrel(r, gn)
                pts = g82_x5recs(r, node, x5_cache)
                face_ = [i for i, (c, nv) in enumerate(pts)
                         if sum(nv[j] * (o_[j] - c[j]) for j in range(3)) > 0]
                cand = face_ or list(range(len(pts)))
                if cand:
                    if x5_bone not in cand:
                        x5_bone = min(cand, key=lambda i: math.dist(pts[i][0], o_))
                    tgt = pts[x5_bone][0]
                    kind = 'x5'
            elif mode == 'cancel' and windup:
                bones = g81_bones(r, node, x5_cache, g81_is_x5)
                if bones:
                    near = sorted((math.dist(c, G80_SRC), b_) for b_, c in bones.items())
                    if x5_bone not in bones or math.dist(bones[x5_bone], G80_SRC) > near[0][0] + 8:
                        x5_bone = near[0][1]
                    tgt = bones[x5_bone]
                    kind = 'x5'
            if tgt is None:
                tgt = g81_group(r, node, body_cache, body_pred)
                kind = 'body'
            if tgt is None:
                tgt = p2[3]
            vel = tuple(tgt[i] - prev[kind][i] for i in range(3)) if kind in prev else (0.0, 0.0, 0.0)
            acc = tuple(vel[i] - pvel[kind][i] for i in range(3)) if kind in pvel else (0.0, 0.0, 0.0)
            prev, pvel = {kind: tgt}, {kind: vel}
            yaw, pitch, heat = g79_gunstate(r, gn)
            if barrel:      # GUIDED-57: the true barrel line (origin and direction from the gun's bone matrix)
                o, dv = g82_barrel(r, gn)
                wy, wp, fl = g80_lead(tgt, vel, acc, src=o)
                by = (math.atan2(dv[0], dv[2]) - math.pi + math.pi) % (2 * math.pi) - math.pi
                bp = math.atan2(dv[1], math.hypot(dv[0], dv[2]))
                ey = (wy - by + math.pi) % (2 * math.pi) - math.pi
                ep = wp - bp
            else:
                wy, wp, fl = g80_lead(tgt, vel, acc)
                ey = (wy - yaw + math.pi) % (2 * math.pi) - math.pi
                ep = wp - pitch
            vy = ((yaw - gprev[0] + math.pi) % (2 * math.pi) - math.pi) if gprev else 0.0
            vp = (pitch - gprev[1]) if gprev else 0.0
            gprev = (yaw, pitch)

            def bang(err, v, dz=0.003):
                if brake_a:      # GUIDED-57 (measured): the stick accelerates the gun ~0.003 rad/tick^2 at full
                    if abs(err) <= dz:      # deflection (in proportion), to ~0.078; neutral stops it at ~0.01 rad/tick^2.
                        return 0            # Brake (neutral) inside the stopping distance v^2 / 2a + v; small errors use
                    if err * v > 0 and abs(err) <= v * v / (2 * brake_a) + abs(v):   # part of the stick.
                        return 0
                    mag = max(min_mag, min(1.0, abs(err) / 0.12))
                    return mag if err > 0 else -mag
                if abs(err) <= dz or (err * v > 0 and abs(err) <= 2.6 * abs(v) + dz):
                    return 0
                return 1 if err > 0 else -1
            sy, sp = bang(ey, vy), bang(ep, vp)
            if brake_a:
                lx = max(0, min(255, round(0x7F - 127 * sy)))
                ly = max(0, min(255, round(0x7F + 128 * sp)))
            else:
                lx = 0x7F if sy == 0 else (0x00 if sy > 0 else 0xFF)
                ly = 0x7F if sp == 0 else (0xFF if sp > 0 else 0x00)
            if heat >= maxheat:
                cool = True
            elif heat < maxheat - 300:
                cool = False
            aimed = abs(ey) < tol and abs(ep) < tol
            fire = False
            if mode != 'idle' and ct['st'] == 1 and not cool and aimed and (not pause_gate or ct['pause'] <= 0):
                fire = kind != 'x5' or ct['step'] >= x5_from
            if dbg and dbg[0] <= k < dbg[1]:
                stats.setdefault('dbg', []).append((k, kind, sk, [round(t) for t in tgt], round(ey, 3), round(ep, 3),
                                                    fire, round(heat)))
            r.set_pad(rc.PAD['SQUARE'] if fire else 0, lx, ly)
            r.step(1)
            stats['fired'] += fire
            if k % every == 0:
                row = r.rows[-1]
                log.append((k, kind, ct['hp'], sk, [round(t) for t in p2[3]], ct['volley'], ct['burst'],
                            ct['pause'], ct['far'], round(ey, 2), round(ep, 2), round(heat), round(row['hp']),
                            round(row['inf'])))
        r.set_pad(0)
        r.step(1)
    stats['alive'] = [(b['beh'], b['born'], b['last'], b['mind']) for b in seen.values()]
    p2 = next((a for a in g79_scan(r) if a[1] == G81_P2), None)
    stats['hp_end'] = p2[2] if p2 else None
    return dict(stats=stats, log=log)


class G81Trace:
    """A per-tick tracer of phase 2 hooked into r.raw_step (reads only): its state changes (tick, state / move /
    step, hp, position, volley / burst pause, far flag, the player's position), the lives of pieces / blobs / bugs
    (behaviour, born, ended, first / last position, nearest approach to the player) and the player's hits."""

    def __init__(self, r):
        self.r, self.k, self.sk, self.seen = r, 0, None, {}
        self.states, self.spawns, self.hits, self.behs = [], [], [], {}
        self.php = r.rows[-1]['hp'] if r.rows else None
        self.pinf = r.rows[-1]['inf'] if r.rows else None
        self.orig = r.raw_step
        r.raw_step = self.step

    def step(self):
        row = self.orig()
        self.k += 1
        k, r = self.k, self.r
        if self.php is not None and row['hp'] < self.php - 0.5:
            self.hits.append((k, round(self.php - row['hp'], 1), round(row['inf']), [round(t) for t in row['pos']],
                              row['m1F0']))
        self.php = row['hp']
        if self.pinf is not None and row['inf'] > self.pinf + 0.5 and not (self.hits and self.hits[-1][0] == k):
            self.hits.append((k, 0.0, round(row['inf']), [round(t) for t in row['pos']], row['m1F0']))
        self.pinf = row['inf']
        sc = g79_scan(r)
        if self.hits and self.hits[-1][0] == k:
            self.hits[-1] += ([(hex(a[1]), a[2], [round(t) for t in a[3]]) for a in sc
                               if a[1] not in (G80_ROUND,) and math.dist(a[3], row['pos']) < 40],)
        for a in sc:
            if a[1] not in self.behs:
                self.behs[a[1]] = (k, [round(t) for t in a[3]])
        p2 = next((a for a in sc if a[1] == G81_P2), None)
        if p2:
            ct = g81_ctl(r, 0x7A5640 + p2[0] * 0x2F0)
            sk = (ct['st'], ct['mv'], ct['step'])
            if sk != self.sk:
                self.states.append((k, sk, ct['hp'], [round(t) for t in p2[3]], ct['volley'], ct['burst'], ct['far'],
                                    ct['b57'], [round(t) for t in row['pos']]))
                self.sk = sk
        cur = {a[0]: a for a in sc if a[1] in (G81_PIECE, G81_BLOB, G79_BLOB, G81_BUG)}
        for s_, a in cur.items():
            b = self.seen.setdefault(s_, dict(born=k, beh=hex(a[1]), first=[round(t) for t in a[3]], mind=1e9))
            b['last'], b['seen'] = [round(t) for t in a[3]], k
            b['mind'] = min(b['mind'], round(math.dist(a[3], row['pos'])))
        for s_ in [s_ for s_ in self.seen if s_ not in cur]:
            b = self.seen.pop(s_)
            self.spawns.append((b['beh'], b['born'], b['seen'], b['first'], b['last'], b['mind']))
        return row

    def dump(self) -> dict:
        self.r.raw_step = self.orig
        return dict(states=self.states, spawns=self.spawns, hits=self.hits,
                    behs={hex(b): v for b, v in self.behs.items()},
                    alive=[(b['beh'], b['born'], b['last'], b['mind']) for b in self.seen.values()])


def g81_steps(r, res, args) -> None:
    """GUIDED-56 phase 2. Ops (';'-separated): 'heal:item' (segments.use_healing, hex C64 id, e.g. 1e = recovery A),
    'heal38:item' (the mounted variant), 'h2' (phase 2's hull groups by mask, relative to the node; the x5 records in
    full), 'p2' (g81_ctl + position), 't2:n,mode,every,maxheat,tol,x5_from' (g81_track), 'idle:n'. Others go to
    g79_steps."""
    import struct
    import segments
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    stop = (args.arg or '').startswith('!')
    for st in (args.arg or '').lstrip('!').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'heal':
                out = segments.use_healing(r, int(v, 16))
            elif op == 'heal38':
                out = segments.use_healing38(r, int(v, 16))
            elif op == 'tr':
                res['_tr'] = G81Trace(r)
                out = 'on'
            elif op == 'trd':
                out = res.pop('_tr').dump()
                res.setdefault('traces', []).append(out)
                out = len(out['states'])
            elif op == 'idle':
                with r.calm():
                    r.set_pad(0)
                    r.step(int(v))
                out = where(r)
            elif op == 'p2':
                nd = g78_node(r, G81_P2)
                out = dict(g81_ctl(r, nd), pos=[round(t, 1) for t in struct.unpack_from('<3f', r.s.read(nd + 0xB0, 12))],
                           node=hex(nd)) if nd else None
            elif op == 'h2':
                nd = g78_node(r, G81_P2)
                q = struct.unpack_from('<3f', r.s.read(nd + 0xB0, 12))
                grp = {}
                x5 = []
                for x in g14_hullrecs(r, nd):
                    if x[3]:
                        grp.setdefault(x[0], []).append((x[1], x[3]))
                        if int(x[0][2:4], 16) & 0x80:
                            x5.append((x[0], x[1], x[2], [round(x[3][i] - q[i], 1) for i in range(3)]))
                out = dict(pos=[round(t, 1) for t in q], x5=x5,
                           groups={m: (len(cs), sorted({c[0] for c in cs}),
                                       [round(sum(c[1][i] for c in cs) / len(cs) - q[i], 1) for i in range(3)])
                                   for m, cs in grp.items()})
            elif op == 't2':
                a = v.split(',')
                kw = dict(n=int(a[0]))
                if len(a) > 1:
                    kw['mode'] = a[1]
                for key, conv, i in (('every', int, 2), ('maxheat', float, 3), ('tol', float, 4), ('x5_from', int, 5)):
                    if len(a) > i and a[i]:
                        kw[key] = conv(a[i])
                out = g81_track(r, **kw)
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g79_steps(r, sub, sub_args)
                out = (sub.get('errs'), sub.get('log', [[None, None]])[-1][1] if sub.get('log') else None)
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:300]))
            log.append((st, 'ERR', where(r)))
            if stop:
                break
            continue
        log.append((st, out, where(r)))
    if '_tr' in res:
        res.setdefault('traces', []).append(res.pop('_tr').dump())
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'))


def g81_search(r, res, args) -> None:
    """GUIDED-56: the walk from g77's end to the Gatling seat. arg 'w:a,b,..[;pre:x,z/x,z..][;guard:a,b][;heal:1]':
    a fork checkpoint, then per wait W: W calm ticks, the pre points (full stick, guarded), the beats _g79_tower,
    _g79_zip, _g79_mount (guarded); per wait the hits / infections, ticks, the end and phase 2's state changes.
    Stops at the first wait with no hit."""
    import segments
    parts = dict(p.partition(':')[::2] for p in (args.arg or '').split(';') if p)
    waits = [int(v) for v in parts.get('w', '0').split(',')]
    pts = [tuple(float(t) for t in p.split(',')) for p in parts.get('pre', '').split('/') if p]
    allow = set(parts.get('guard', 'rock,stab,melee,shoot,heal').split(','))
    rc.use_sixteenth_sampler(r)
    cli, mon = r.s._client, r.monitor
    if len(waits) > 1:
        cli.call('checkpoint_save', name='g81', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), len(mon.events), dict(mon.stats))
    n0 = len(r.rows)
    out = res.setdefault('waits', [])
    for wait in waits:
        if len(waits) > 1:
            cli.call('checkpoint_restore', name='g81', timeout=60)
            del r.rows[n0:]
            g15_refresh(r)
            mon.tick, mon.last, mon.near, mon.cool = ms[0], ms[1], dict(ms[2]), dict(ms[3])
            mon.stats = dict(ms[5])
        n_ev = len(mon.events)
        tr = G81Trace(r)
        rec = dict(wait=wait)
        try:
            with r.calm():
                r.set_pad(0)
                r.step(wait) if wait else None
            with r.guarded(allow=allow):
                if parts.get('heal'):
                    rec['heal'] = segments.use_healing(r, 0x1E)
                for x, z in pts:
                    for _ in range(400):
                        row = r.rows[-1]
                        if math.hypot(row['pos'][0] - x, row['pos'][2] - z) <= 1.5:
                            break
                        r.stick_toward(x, z, 1.0)
                        r.step(1)
                    else:
                        raise TimeoutError(f'not reached ({x}, {z}): ' + str(where(r)))
                for b in ('_g79_tower', '_g79_zip', '_g79_mount'):
                    segments.EXTRA_BEATS[b](r)
                    rec[b] = len(r.rows) - n0
            rec['air'] = [(hex(a[1]), [round(t) for t in a[3]]) for a in g79_scan(r)
                          if a[1] in (G79_BLOB, G81_PIECE, G81_BLOB)]
            if parts.get('fight'):
                t = tr.dump()
                rec['walk_hits'] = [x[:5] for x in t['hits']]
                tr = G81Trace(r)
                with r.calm():
                    r.set_pad(0)
                    r.step(61)
                f = g81_track(r, int(parts['fight']), mode=parts.get('mode', 'cancel'))['stats']
                rec['fight'] = dict(thrown=f['thrown'], remounts=f['remounts'], fired=f['fired'],
                                    big=[h for h in f['hits'] if h[1] >= 40], dmg=sum(h[1] for h in f['hits']),
                                    hp=f['hp_end'], down=[x[0] for x in f['states'] if x[1][0] == 2],
                                    bursts=[x[0] for x in f['states'] if x[1][1] == 5 and x[1][2] == 0],
                                    spawn=[x[0] for x in f['states'] if x[1][1] == 5 and x[1][2] == 4])
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:200]
        r.set_pad(0)
        t = tr.dump()
        rec['states'] = [(x[0], x[1], x[3]) for x in t['states']]
        rec['hits'] = [x[:5] for x in t['hits']]
        rec['end'] = where(r)
        rec['inf'] = round(r.rows[-1]['inf'])
        rec['ticks'] = len(r.rows) - n0
        rec['mon'] = [(e['kind'], e.get('t'), e.get('lost'), e.get('at')) for e in mon.events[n_ev:]
                      if e['kind'] in ('rock', 'heal', 'healed', 'melee', 'shoot')]
        out.append(rec)
        print(json.dumps(dict(wait=wait, walk=rec.get('walk_hits'), hits=rec['hits'], err=rec.get('err'),
                              ticks=rec['ticks'], m=rec['end'].get('m'), hp=round(r.rows[-1]['hp']), inf=rec['inf'],
                              air=rec.get('air'), fight=rec.get('fight'))), flush=True)
        if not rec['hits'] and 'err' not in rec:
            break


# -- GUIDED-57 (FULL_RUN_PLAN 58): phase 2's remount at the live mount point and the blobs' hull layers.
G82_A9A0 = 0x28A9A0                 # must be 0 for the mount test 001AAA90
G82_C4 = (0x275B7C, 0x275B84)       # the class-4 list (pointer, count): the Gatling must be in it
G82_C2 = (0x275B8C, 0x275B94)       # the class-2 list (pointer, count): what player rounds can hit
G82_BLOB_HULL = 0x28A720            # *(0x28A720) = the blobs' hull chain (+0x58)


def g82_point(r, gn: int | None = None) -> tuple:
    """The Gatling's live mount point (001AAA90): (0, 0, 8) through the gun's world matrix at gun+0xD0, i.e.
    x = m[12] + 8 m[8], z = m[14] + 8 m[10]."""
    import struct
    gn = gn or g78_node(r, G78_GUN)
    m = struct.unpack('<16f', r.s.read(gn + 0xD0, 64))
    return m[12] + 8.0 * m[8], m[14] + 8.0 * m[10]


def g82_info(r) -> dict:
    """The mount test's inputs: the live point, the player's horizontal distance to it and height, gun+0, the gun's
    yaw, 0x28A9A0, the class-4 count, the player's action."""
    import struct
    gn = g78_node(r, G78_GUN)
    x, z = g82_point(r, gn)
    row = r.rows[-1]
    p = row['pos']
    return dict(pt=(round(x, 2), round(z, 2)), d=round(math.hypot(p[0] - x, p[2] - z), 2), py=round(p[1], 2),
                pos=[round(v, 1) for v in p], gun0=r.s.read(gn, 4)[0],
                yaw=round(struct.unpack_from('<f', r.s.read(gn + 0xC4, 4))[0], 3),
                a9a0=r.s.u32(G82_A9A0), c4n=r.s.u32(G82_C4[1]), in_c4=g82_inlist(r, G82_C4, gn), m=row['m1F0'],
                cam=[round(v, 1) for v in struct.unpack('<3f', r.s.read(0x8105D0, 12))])


def g82_inlist(r, lst, node) -> int:
    """The index of `node` in a class list (pointer, count), -1 when absent (the first 64 entries)."""
    import struct
    p, n = r.s.u32(lst[0]), min(r.s.u32(lst[1]), 64)
    if not (0 < n and 0x100000 <= p < 0x2000000):
        return -2
    ents = struct.unpack(f'<{n}I', r.s.read(p, 4 * n))
    return ents.index(node) if node in ents else -1


def g82_mount(r, tries: int = 5, tol: float = 3.0, limit: int = 240) -> dict:
    """Remount the Gatling at its live mount point (fix 1): shake off a grab, walk (half stick) toward the point
    from gun+0xD0 re-read every tick until within `tol` (or blocked), Cross, wait up to 60 ticks for action 0x38.
    No facing step (001AAA90 does not test facing). Returns the attempts."""
    gn = g78_node(r, G78_GUN)
    out = []
    for attempt in range(tries):
        rc.a04_shake(r)
        r.until(lambda row: rc.in_control(row), 900)
        last, still = None, 0
        for _ in range(limit):
            x, z = g82_point(r, gn)
            if r.stick_toward(x, z, 0.5) <= tol:
                break
            row = r.step(1)
            if row['m1F0'] in rc.A04_GRABS or not (rc.in_control(row) or row['m1F0'] == 0):
                break
            p = (row['pos'][0], row['pos'][2])
            still = still + 1 if last and math.dist(p, last) < 0.02 else 0
            last = p
            if still > 20:
                break
        r.set_pad(0)
        r.step(1)
        info = g82_info(r)
        r.press('CROSS', 2)
        try:
            r.until(lambda row: row['m1F0'] == 0x38, 60)
            out.append(dict(info, ok=True))
            return dict(ok=True, tries=out)
        except TimeoutError:
            out.append(dict(info, ok=False, after=r.rows[-1]['m1F0']))
            rc.a04_shake(r)
            r.until(lambda row: row['m1F0'] not in rc.A04_GRABS, 600)
    return dict(ok=False, tries=out)


def g82_x5recs(r, node: int, cache: dict) -> list:
    """Phase 2's x5 hull records (mask byte 1 & 0x80), each as (world centroid, world plane normal); the records'
    local centroids / normals read once (cache), the bone matrices each call."""
    import struct
    if cache.get('key') != ('x5r', node):
        cache.clear()
        cache['key'] = ('x5r', node)
        h = r.s.u32(node + 0x58)
        n = r.s.u32(h)
        rec, recs = h + 4, []
        for _ in range(min(n, 200)):
            head = r.s.read(rec, 8)
            stride, vc = struct.unpack_from('<Hh', head, 4)
            if vc > 0 and head[1] & 0x80:
                body = r.s.read(rec + 8, 16 + 12 * vc)
                nv = struct.unpack_from('<3f', body, 0)
                vs = [struct.unpack_from('<3f', body, 16 + 12 * k) for k in range(vc)]
                recs.append((head[3], tuple(sum(v[i] for v in vs) / vc for i in range(3)), nv))
            if not stride:
                break
            rec += stride
        cache['recs'] = recs
        cache['nb'] = max((x[0] for x in recs), default=-1) + 1
    recs = cache['recs']
    if not recs:
        return []
    tbl = r.s.read(node + 0x110, 4 * cache['nb'])
    mats, out = {}, []
    for bone, c, nv in recs:
        if bone not in mats:
            bp = struct.unpack_from('<I', tbl, 4 * bone)[0]
            mats[bone] = struct.unpack('<16f', r.s.read(bp + 0x90, 64))
        m = mats[bone]
        out.append((tuple(c[0] * m[i] + c[1] * m[4 + i] + c[2] * m[8 + i] + m[12 + i] for i in range(3)),
                    tuple(nv[0] * m[i] + nv[1] * m[4 + i] + nv[2] * m[8 + i] for i in range(3))))
    return out


def g82_barrel(r, gn: int) -> tuple:
    """The Gatling's true barrel line (origin_fixes): M = *(gun+0x118) + 0x90, origin = M (0, 4, -8.2), direction =
    normalise(M (0, 4, -8.2) - M (0, 4, 0))."""
    import struct
    m = struct.unpack('<16f', r.s.read(r.s.u32(gn + 0x118) + 0x90, 64))

    def tf(x, y, z):
        return tuple(x * m[i] + y * m[4 + i] + z * m[8 + i] + m[12 + i] for i in range(3))
    o, b = tf(0.0, 4.0, -8.2), tf(0.0, 4.0, 0.0)
    d = tuple(o[i] - b[i] for i in range(3))
    n = math.sqrt(sum(t * t for t in d)) or 1.0
    return o, tuple(t / n for t in d)


def g82_gunyaw(r, target: float, tol: float = 0.03, limit: int = 400) -> dict:
    """Seated: turn the Gatling (left stick x, bang-bang as g81_track) to yaw `target`."""
    gn = g78_node(r, G78_GUN)
    prev = None
    for _ in range(limit):
        yaw, _p, _h = g79_gunstate(r, gn)
        e = (target - yaw + math.pi) % (2 * math.pi) - math.pi
        v = ((yaw - prev + math.pi) % (2 * math.pi) - math.pi) if prev is not None else 0.0
        prev = yaw
        if abs(e) <= tol or r.rows[-1]['m1F0'] != 0x38:
            break
        s = 0 if (e * v > 0 and abs(e) <= 2.6 * abs(v)) else (1 if e > 0 else -1)
        r.set_pad(0, 0x7F if s == 0 else (0x00 if s > 0 else 0xFF), 0x7F)
        r.step(1)
    r.set_pad(0)
    r.step(1)
    return dict(yaw=round(g79_gunstate(r, gn)[0], 3), m=r.rows[-1]['m1F0'])


def g82_blobhull(r) -> list:
    """Fix 2: every live blob (0x14C220 / 0x14D1E0): its +0x58 chain (and *(0x28A720)), +0x5C..+0x5E, whether it is in
    the class-2 list, and every hull record's 3 mask bytes, bone, vertex count and centroid relative to the node."""
    import struct
    c2p, c2n = r.s.u32(G82_C2[0]), r.s.u32(G82_C2[1])
    c2 = list(struct.unpack(f'<{min(c2n, 64)}I', r.s.read(c2p, 4 * min(c2n, 64)))) if 0 < c2n and c2p else []
    out = []
    for a in g79_scan(r):
        if a[1] not in (G79_BLOB, G81_BLOB):
            continue
        nd = 0x7A5640 + a[0] * 0x2F0
        b = r.s.read(nd, 0x60)
        h = struct.unpack_from('<I', b, 0x58)[0]
        rec = dict(slot=a[0], beh=hex(a[1]), hp=a[2], pos=[round(t) for t in a[3]], h=hex(h),
                   tbl=hex(r.s.u32(G82_BLOB_HULL)), f5c=b[0x5C:0x5F].hex(), in_c2=nd in c2, c2n=c2n)
        try:
            n = r.s.u32(h)
            rec['n'] = n
            recs = g14_hullrecs(r, nd)
            rec['recs'] = [(x[0], x[1], x[2], [round(x[3][i] - a[3][i], 1) for i in range(3)] if x[3] else None)
                           for x in recs[:24]]
        except Exception as exc:  # noqa: BLE001
            rec['err'] = str(exc)[:120]
            try:
                rec['raw'] = r.s.read(h, 0x40).hex()
            except Exception:  # noqa: BLE001
                pass
        out.append(rec)
    return out


def g82_steps(r, res, args) -> None:
    """GUIDED-57. Ops (';'-separated): 'mp' (g82_info), 'gy:yaw' (g82_gunyaw), 'off' (Cross from the seat, then
    until in control), 'ctl' (until in control, 900), 'use0' (the old a04_use from (40, 213) facing pi, one try),
    'use' (g82_mount), 'hb' (g82_blobhull), 'wait:n' (n idle ticks, mp every 10). Others go to g81_steps."""
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            with r.calm():
                if op == 'mp':
                    out = g82_info(r)
                elif op == 'gy':
                    out = g82_gunyaw(r, float(v))
                elif op == 'off':
                    r.press('CROSS', 2)
                    r.until(lambda row: rc.in_control(row), 600)
                    out = g82_info(r)
                elif op == 'ctl':
                    r.until(lambda row: rc.in_control(row), 900)
                    out = g82_info(r)
                elif op == 'use0':
                    try:
                        rc.a04_use(r, 40.0, 213.0, math.pi, lambda x: x['m1F0'] == 0x38, tries=1)
                        out = dict(ok=True, **g82_info(r))
                    except TimeoutError as exc:
                        out = dict(ok=False, err=str(exc)[:100], **g82_info(r))
                elif op == 'use':
                    out = g82_mount(r)
                elif op == 'hb':
                    out = g82_blobhull(r)
                elif op == 'beat':          # beat:name: one segments.EXTRA_BEATS beat
                    import segments
                    out = segments.EXTRA_BEATS[v](r)
                elif op == 'stk':          # stk:lx,ly,n: hold the stick n ticks, the gun's yaw / pitch each tick
                    lx, ly, n = (int(t, 0) for t in v.split(','))
                    gn = g78_node(r, G78_GUN)
                    out = []
                    for _ in range(n):
                        r.set_pad(0, lx, ly)
                        r.step(1)
                        y_, p_, h_ = g79_gunstate(r, gn)
                        out.append((round(y_, 4), round(p_, 4)))
                elif op == 't3':           # t3:{json kwargs of g81_track}
                    out = g81_track(r, **json.loads(v))
                    res.setdefault('tracks', []).append(out)
                    st_ = out['stats']
                    out = dict(fired=st_['fired'], remounts=st_['remounts'], thrown=st_['thrown'], end=st_.get('end'),
                               hp_end=st_.get('hp_end'), player_hits=st_['player_hits'])
                elif op == 'wait':
                    out = []
                    for k in range(int(v)):
                        r.set_pad(0)
                        r.step(1)
                        if k % 10 == 0:
                            out.append(g82_info(r))
                else:
                    sub_args = type(args)(**vars(args))
                    sub_args.arg = st
                    sub = {}
                    g81_steps(r, sub, sub_args)
                    out = dict(errs=sub.get('errs'), log=sub.get('log'), traces=sub.get('traces'))
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:300]))
            log.append((st, 'ERR', where(r)))
            continue
        log.append((st, out, where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'))


# -- GUIDED-58 (FULL_RUN_PLAN 59): phase 3, the double (00137830, 2000 HP; port em_area21_boot.c). It does not move;
# side byte +0xD = 1 fires the bone-4 beam (001B3C30, 15 a hit); its blobs (0014D1E0 kind 2) come from ctl+0x32.
# Body rounds never make it "hurt" (001381D0: a sum of 160 in 45 frames, an x5 hit or HP 0); every body round counts.
G83_P3 = 0x137830                   # phase 3, the double (state +4, move +5, step +6, side +0xD; ctl = +0x1F0)
G83_C37 = 0x81080F                  # counter 0x37: 1 at the double's HP 0 (00137C80), then [53] starts 0x82CBD0
G83_END_SCRIPT = 0x82CBD0
G83_ALLOW = {'rock', 'stab', 'melee', 'shoot', 'heal'}


def g83_c37(r) -> int:
    return r.s.read(G83_C37 - 3, 4)[3]


def g83_ctl(r, node: int) -> dict:
    """The double's bytes: state / move / step (+4..+6), header +0, side +0xD, hit points +0x34, the hit word +0x36;
    ctl: the side countdown ctl+4, the damage sum ctl+0x30, the blob countdown ctl+0x32, the guard ctl+0x40, the sum
    window ctl+0x42, the x5 strip ctl+0x44."""
    import struct
    a = r.s.read(node, 0x38)
    c = r.s.read(node + 0x1F0, 0x48)
    return dict(hd=a[0], st=a[4], mv=a[5], step=a[6], side=a[0xD], hp=struct.unpack_from('<h', a, 0x34)[0],
                hit=struct.unpack_from('<H', a, 0x36)[0], sidec=struct.unpack_from('<I', c, 4)[0],
                sum=struct.unpack_from('<h', c, 0x30)[0], blob=struct.unpack_from('<h', c, 0x32)[0],
                guard=c[0x40], win=c[0x42], strip=struct.unpack_from('<b', c, 0x44)[0])


def g83_beam(r, node: int) -> tuple:
    """The double's beam line (001B3C30): origin (5.62, 0.98, 0) in bone 4's matrix (node+0x110 table, +0x90), the
    direction bone 4's local x axis (normalised); the segment is 200 long."""
    import struct
    m = struct.unpack('<16f', r.s.read(r.s.u32(node + 0x110 + 16) + 0x90, 64))
    o = tuple(5.62 * m[i] + 0.98 * m[4 + i] + m[12 + i] for i in range(3))
    d = (m[0], m[1], m[2])
    n = math.sqrt(sum(t * t for t in d)) or 1.0
    return o, tuple(t / n for t in d)


class G83Trace:
    """A per-tick tracer of phase 3 hooked into r.raw_step (reads only): the double's state changes, its side flips
    (beam time), its hit points, blob lives (born, ended, first / last, nearest approach), every new behaviour seen,
    and the player's hits with the side, the nearest blob and the action at that tick."""

    def __init__(self, r):
        self.r, self.k, self.sk, self.seen = r, 0, None, {}
        self.states, self.spawns, self.hits, self.behs, self.sides = [], [], [], {}, []
        self.side, self.side1, self.hp, self.c37 = None, 0, None, None
        self.php = r.rows[-1]['hp'] if r.rows else None
        self.pinf = r.rows[-1]['inf'] if r.rows else None
        self.orig = r.raw_step
        r.raw_step = self.step

    def step(self):
        row = self.orig()
        self.k += 1
        k, r = self.k, self.r
        sc = g79_scan(r)
        p3 = next((a for a in sc if a[1] == G83_P3), None)
        ct = g83_ctl(r, 0x7A5640 + p3[0] * 0x2F0) if p3 else None
        blobs = [a for a in sc if a[1] in (G81_BLOB, G79_BLOB)]
        nb = min((math.dist(a[3], row['pos']) for a in blobs), default=None)
        if self.php is not None and row['hp'] < self.php - 0.5:
            self.hits.append((k, round(self.php - row['hp'], 1), round(row['inf']), [round(t) for t in row['pos']],
                              row['m1F0'], ct['side'] if ct else None, round(nb) if nb is not None else None))
        self.php = row['hp']
        self.pinf = row['inf']
        for a in sc:
            if a[1] not in self.behs:
                self.behs[a[1]] = (k, [round(t) for t in a[3]])
        if ct:
            sk = (ct['st'], ct['mv'], ct['step'])
            if sk != self.sk:
                self.states.append((k, sk, ct['hp'], [round(t) for t in row['pos']]))
                self.sk = sk
            if ct['side'] != self.side:
                self.sides.append((k, ct['side']))
                self.side = ct['side']
            self.side1 += ct['side'] == 1
            self.hp = ct['hp']
        c37 = g83_c37(r)
        if c37 != self.c37:
            self.states.append((k, 'c37', c37))
            self.c37 = c37
        cur = {a[0]: a for a in blobs}
        for s_, a in cur.items():
            b = self.seen.setdefault(s_, dict(born=k, beh=hex(a[1]), first=[round(t) for t in a[3]], mind=1e9))
            b['last'], b['seen'] = [round(t) for t in a[3]], k
            b['mind'] = min(b['mind'], round(math.dist(a[3], row['pos'])))
        for s_ in [s_ for s_ in self.seen if s_ not in cur]:
            b = self.seen.pop(s_)
            self.spawns.append((b['beh'], b['born'], b['seen'], b['first'], b['last'], b['mind']))
        return row

    def dump(self) -> dict:
        self.r.raw_step = self.orig
        return dict(ticks=self.k, states=self.states, sides=len(self.sides), side1=self.side1, hp=self.hp,
                    spawns=self.spawns, hits=self.hits, behs={hex(b): v for b, v in self.behs.items()},
                    alive=[(b['beh'], b['born'], b['last'], b['mind']) for b in self.seen.values()])


def g83_track(r, n: int, mode: str = 'body', every: int = 60, maxheat: float = 850.0, tol: float = 0.02,
              aim_dy: float = 0.0, remount: bool = True, heal_at: float = 0.0, heal_items=(0x1F,), heal_gap: int = 70,
              brake_a: float = 0.01, min_mag: float = 0.55, blob_r: float = 0.0, stop_c37: bool = True,
              dbg=None) -> dict:
    """Phase 3 from the Gatling seat, n ticks: the gun on the double's body records (non-x5 hull records, the
    centroid raised by aim_dy), fire when aimed and not cooling (850 / 550) in state 1. mode 'idle': no fire.
    blob_r > 0: while a blob is within blob_r of the barrel and in the class-2 list, aim and fire at it instead.
    Remount at the live point after a throw (g82_mount); recovery from the status page while seated at heal_at.
    Stops at counter 0x37 = 1 (the double's HP 0)."""
    import struct
    gn = g78_node(r, G78_GUN)
    log, stats = [], dict(fired=0, remounts=0, thrown=0, hits=[], player_hits=[], blob_shots=0)
    prev, pvel, gprev, cool = {}, {}, None, False
    body_cache = {}
    php = r.rows[-1]['hp']
    hp_last, seated = None, 0
    body_pred = (lambda h: not (h[1] & 0x80))
    body_pred.__name__ = 'body_nx5'
    with r.calm():
        for k in range(n):
            row = r.rows[-1]
            if row['hp'] < php - 0.5:
                stats['player_hits'].append((k, round(php - row['hp'], 1), round(row['inf']), row['m1F0']))
            php = row['hp']
            if row['m1F0'] == 0x3F or row['hp'] <= 0:
                stats['end'] = 'dead'
                break
            if stop_c37 and g83_c37(r) == 1:
                stats['end'] = 'c37'
                break
            if row['m1F0'] != 0x38:
                seated = 0
                if not log or log[-1][1] != 'thrown':
                    stats['thrown'] += 1
                    log.append((k, 'thrown', row['m1F0'], [round(t) for t in row['pos']]))
                r.set_pad(0)
                r.step(1)
                if remount and rc.in_control(r.rows[-1]):
                    mres = g82_mount(r, tries=3)
                    if mres['ok']:
                        stats['remounts'] += 1
                        log.append((k, 'remount', r.rows[-1]['m1F0']))
                    else:
                        stats.setdefault('remount_fail', []).append((k, json.dumps(mres['tries'][-1])[:160]))
                        if len(stats['remount_fail']) > 3:
                            stats['end'] = 'remount failed'
                            break
                    r.idle(20)
                    php = r.rows[-1]['hp']
                continue
            seated += 1
            if heal_at and row['hp'] <= heal_at and seated >= heal_gap:
                import segments
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_items if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        hb_ = segments.use_healing38(r, item)
                        stats.setdefault('heals', []).append((k, hex(item), hb_))
                    except Exception as exc:  # noqa: BLE001
                        stats.setdefault('heals', []).append((k, hex(item), str(exc)[:120]))
                        seated = 0
                    php = r.rows[-1]['hp']
                    continue
            sc = g79_scan(r)
            p3 = next((a for a in sc if a[1] == G83_P3), None)
            if p3 is None:
                r.set_pad(0)
                r.step(1)
                stats['end'] = 'no double'
                break
            node = 0x7A5640 + p3[0] * 0x2F0
            ct = g83_ctl(r, node)
            if hp_last is not None and ct['hp'] != hp_last:
                stats['hits'].append((k, hp_last - ct['hp']))
            hp_last = ct['hp']
            o, dv = g82_barrel(r, gn)
            tgt, kind = None, 'body'
            if blob_r:
                c2p, c2n = r.s.u32(G82_C2[0]), r.s.u32(G82_C2[1])
                c2 = set(struct.unpack(f'<{min(c2n, 64)}I', r.s.read(c2p, 4 * min(c2n, 64)))) if 0 < c2n and c2p else set()
                bl = [(math.dist(a[3], o), a) for a in sc if a[1] in (G81_BLOB, G79_BLOB)
                      and 0x7A5640 + a[0] * 0x2F0 in c2]
                bl = [x for x in bl if x[0] <= blob_r]
                if bl:
                    tgt, kind = min(bl)[1][3], 'blob%d' % min(bl)[1][0]
            if tgt is None:
                g = g81_group(r, node, body_cache, body_pred)
                tgt = (g[0], g[1] + aim_dy, g[2]) if g else p3[3]
            vel = tuple(tgt[i] - prev[kind][i] for i in range(3)) if kind in prev else (0.0, 0.0, 0.0)
            acc = tuple(vel[i] - pvel[kind][i] for i in range(3)) if kind in pvel else (0.0, 0.0, 0.0)
            prev, pvel = {kind: tgt}, {kind: vel}
            yaw, pitch, heat = g79_gunstate(r, gn)
            wy, wp, fl = g80_lead(tgt, vel, acc, src=o)
            by = (math.atan2(dv[0], dv[2]) - math.pi + math.pi) % (2 * math.pi) - math.pi
            bp = math.atan2(dv[1], math.hypot(dv[0], dv[2]))
            ey = (wy - by + math.pi) % (2 * math.pi) - math.pi
            ep = wp - bp
            vy = ((yaw - gprev[0] + math.pi) % (2 * math.pi) - math.pi) if gprev else 0.0
            vp = (pitch - gprev[1]) if gprev else 0.0
            gprev = (yaw, pitch)

            def bang(err, v, dz=0.003):
                if abs(err) <= dz:
                    return 0
                if err * v > 0 and abs(err) <= v * v / (2 * brake_a) + abs(v):
                    return 0
                mag = max(min_mag, min(1.0, abs(err) / 0.12))
                return mag if err > 0 else -mag
            sy, sp = bang(ey, vy), bang(ep, vp)
            lx = max(0, min(255, round(0x7F - 127 * sy)))
            ly = max(0, min(255, round(0x7F + 128 * sp)))
            if heat >= maxheat:
                cool = True
            elif heat < maxheat - 300:
                cool = False
            aimed = abs(ey) < tol and abs(ep) < tol
            fire = mode != 'idle' and not cool and aimed and (ct['st'] == 1 or kind != 'body')
            if dbg and dbg[0] <= k < dbg[1]:
                stats.setdefault('dbg', []).append((k, kind, [round(t) for t in tgt], round(ey, 3), round(ep, 3),
                                                    fire, round(heat)))
            r.set_pad(rc.PAD['SQUARE'] if fire else 0, lx, ly)
            r.step(1)
            stats['fired'] += fire
            stats['blob_shots'] += fire and kind != 'body'
            if k % every == 0:
                row = r.rows[-1]
                log.append((k, kind, ct['hp'], (ct['st'], ct['mv'], ct['step']), ct['side'], ct['blob'],
                            round(ey, 2), round(ep, 2), round(heat), round(row['hp']), round(row['inf'])))
        r.set_pad(0)
        r.step(1)
    p3 = next((a for a in g79_scan(r) if a[1] == G83_P3), None)
    stats['hp_end'] = p3[2] if p3 else None
    stats['c37'] = g83_c37(r)
    return dict(stats=stats, log=log)


def g83_steps(r, res, args) -> None:
    """GUIDED-58 phase 3. Ops (';'-separated): 'p3' (g83_ctl + position + c37), 'tr' / 'trd' (G83Trace on / dump),
    'idle:n', 'walk' (the beats _g79_tower, _g79_zip, then g82_mount), 'f3:{json kwargs of g83_track}',
    'heal:item' / 'heal38:item' (hex C64 id). Others go to g82_steps."""
    import struct
    import segments
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'p3':
                nd = g78_node(r, G83_P3)
                out = dict(g83_ctl(r, nd), node=hex(nd), c37=g83_c37(r),
                           pos=[round(t, 1) for t in struct.unpack_from('<3f', r.s.read(nd + 0xB0, 12))]) if nd \
                    else dict(node=None, c37=g83_c37(r))
            elif op == 'tr':
                res['_tr'] = G83Trace(r)
                out = 'on'
            elif op == 'trd':
                out = res.pop('_tr').dump()
                res.setdefault('traces', []).append(out)
                out = dict(hits=out['hits'], states=len(out['states']), side1=out['side1'], ticks=out['ticks'])
            elif op == 'idle':
                with r.calm():
                    r.set_pad(0)
                    r.step(int(v))
                out = where(r)
            elif op == 'walk':
                n0 = len(r.rows)
                out = {}
                with r.guarded(allow=set(v.split(',')) if v else G83_ALLOW):   # default: the segment's guard
                    for b in ('_g79_tower', '_g79_zip'):
                        segments.EXTRA_BEATS[b](r)
                        out[b] = len(r.rows) - n0
                with r.calm():
                    m = g82_mount(r)
                out['mount'] = dict(ok=m['ok'], t=len(r.rows) - n0, tries=len(m['tries']))
            elif op == 'f3':
                o_ = g83_track(r, **json.loads(v))
                res.setdefault('tracks', []).append(o_)
                st_ = o_['stats']
                out = dict(fired=st_['fired'], remounts=st_['remounts'], thrown=st_['thrown'], end=st_.get('end'),
                           hp_end=st_.get('hp_end'), c37=st_['c37'], player_hits=st_['player_hits'],
                           heals=st_.get('heals'), blob_shots=st_['blob_shots'], dmg=sum(h[1] for h in st_['hits']))
            elif op == 'go':            # go:x,z/x,z..: full stick through the points (calm), the path every 10 ticks
                out = []
                al, _, v = v.rpartition('@')        # go:[allow,allow@]x,z/x,z
                with r.guarded(allow=set(al.split(',')) if al else G83_ALLOW):
                    for pt in v.split('/'):
                        x, z = (float(t) for t in pt.split(','))
                        last, still = None, 0
                        for i in range(600):
                            row = r.rows[-1]
                            if math.hypot(row['pos'][0] - x, row['pos'][2] - z) <= 1.5:
                                break
                            if i % 10 == 0:
                                out.append([round(t, 1) for t in row['pos']] + [row['m1F0'], round(row['hp'])])
                            p_ = (row['pos'][0], row['pos'][2])
                            still = still + 1 if last and math.dist(p_, last) < 0.05 and rc.in_control(row) else 0
                            last = p_
                            if still > 30:
                                raise TimeoutError(f'stuck short of ({x}, {z}): {where(r)}')
                            r.stick_toward(x, z, 1.0)
                            r.step(1)
                        else:
                            raise TimeoutError(f'not reached ({x}, {z}): {where(r)}')
                    r.set_pad(0)
                    r.step(1)
                res.setdefault('paths', []).append(out)
                out = len(out)
            elif op == 'beam':          # beam:n: n idle ticks, the bone-4 beam line each tick (g83_beam)
                out = []
                with r.calm():
                    for _ in range(int(v)):
                        r.set_pad(0)
                        r.step(1)
                        nd = g78_node(r, G83_P3)
                        o_, d_ = g83_beam(r, nd)
                        out.append((r.rows[-1]['f'], r.s.read(nd + 0xC, 4)[1], [round(t, 2) for t in o_],
                                    [round(t, 3) for t in d_], round(r.rows[-1]['hp'])))
                res.setdefault('beams', []).append(out)
                out = len(out)
            elif op == 'lines':         # lines:x,z/x,z|x,z/..: each line from a checkpoint (rock guard), its end
                cli, mon = r.s._client, r.monitor
                cli.call('checkpoint_save', name='g83', timeout=60)
                ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), dict(mon.stats))
                n0 = len(r.rows)
                out = []
                for line in v.split('|'):
                    cli.call('checkpoint_restore', name='g83', timeout=60)
                    del r.rows[n0:]
                    g15_refresh(r)
                    mon.tick, mon.last, mon.near, mon.cool, mon.stats = ms[0], ms[1], dict(ms[2]), dict(ms[3]), dict(ms[4])
                    path, err = [], None
                    with r.guarded(allow={'rock'}):
                        for pt in line.split('/'):
                            x, z = (float(t) for t in pt.split(','))
                            last, still = None, 0
                            for i in range(500):
                                row = r.rows[-1]
                                if math.hypot(row['pos'][0] - x, row['pos'][2] - z) <= 1.5:
                                    break
                                if i % 20 == 0:
                                    path.append([round(row['pos'][0]), round(row['pos'][1], 1), round(row['pos'][2]),
                                                 row['m1F0'], round(row['hp'])])
                                p_ = (row['pos'][0], row['pos'][2])
                                still = still + 1 if last and math.dist(p_, last) < 0.05 and row['m1F0'] == 1 else 0
                                last = p_
                                if still > 30 or row['hp'] <= 0:
                                    break
                                r.stick_toward(x, z, 1.0)
                                r.step(1)
                            if still > 30 or r.rows[-1]['hp'] <= 0:
                                err = f'stuck at {where(r)}' if still > 30 else 'dead'
                                break
                        r.set_pad(0)
                        r.step(1)
                    out.append(dict(line=line, err=err, end=where(r), ticks=len(r.rows) - n0, path=path))
                res.setdefault('lines', []).extend(out)
                out = [(o_['line'], o_['err'], o_['end']['pos'], o_['ticks'], o_['end']['hp']) for o_ in out]
            elif op == 'climbs':        # climbs:x,z,yaw|..: from a checkpoint, walk to (x, z) (until blocked), try_climb
                cli, mon = r.s._client, r.monitor
                cli.call('checkpoint_save', name='g83c', timeout=60)
                ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), dict(mon.stats))
                n0 = len(r.rows)
                out = []
                for spec in v.split('|'):
                    cli.call('checkpoint_restore', name='g83c', timeout=60)
                    del r.rows[n0:]
                    g15_refresh(r)
                    mon.tick, mon.last, mon.near, mon.cool, mon.stats = ms[0], ms[1], dict(ms[2]), dict(ms[3]), dict(ms[4])
                    x, z, yaw = (float(t) for t in spec.split(','))
                    rec = dict(spec=spec)
                    try:
                        with r.guarded(allow={'rock'}):
                            last, still = None, 0
                            for i in range(500):
                                row = r.rows[-1]
                                if math.hypot(row['pos'][0] - x, row['pos'][2] - z) <= 1.0 or row['hp'] <= 0:
                                    break
                                p_ = (row['pos'][0], row['pos'][2])
                                still = still + 1 if last and math.dist(p_, last) < 0.05 and row['m1F0'] == 1 else 0
                                last = p_
                                if still > 20:
                                    break
                                r.stick_toward(x, z, 1.0)
                                r.step(1)
                            rec['at'] = where(r)
                        with r.calm():
                            r.until(lambda row_: rc.in_control(row_), 300)
                            rec['climb'] = try_climb(r, yaw, push=25)
                    except Exception as exc:  # noqa: BLE001
                        rec['err'] = str(exc)[:160]
                    rec['end'], rec['ticks'] = where(r), len(r.rows) - n0
                    out.append(rec)
                res.setdefault('climbs', []).extend(out)
                out = [(o_['spec'], o_.get('climb', {}).get('grabbed'), o_['end']['pos'], o_['end']['hp'], o_.get('err'))
                       for o_ in out]
            elif op == 'pool':          # pool:radius: every live node near the player (g79_pool)
                out = g79_pool(r, float(v or 20))
            elif op == 'heal':          # latched infection: the idle clip is not 0, so any clip settles
                out = segments.use_healing(r, int(v, 16), clips=range(4096))
            elif op == 'heal38':
                out = segments.use_healing38(r, int(v, 16))
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g82_steps(r, sub, sub_args)
                out = dict(errs=sub.get('errs'), log=sub.get('log'))
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:300]))
            log.append((st, 'ERR', where(r)))
            continue
        log.append((st, out, where(r)))
    if '_tr' in res:
        res.setdefault('traces', []).append(res.pop('_tr').dump())
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'))


# -- GUIDED-59 (FULL_RUN_PLAN 60): phase 3 with the knife at the double's feet (the double read's plan 1, FULL_RUN_PLAN 60 / 70.5).
# The heavy stab (Square, no R1) is knife class 0x1000: 15 x 4 = 60 a hit on the double (001381D0). The beam
# (001B3C30) starts at bone 4's hand ~10 in front of the double; a player close in on its north side is behind it.
def g84_beam_rel(r, node: int, pos) -> tuple:
    """(t, perpendicular distance) of the player's centre (y + 5) on the beam line: t < 0 is behind the origin."""
    o, d = g83_beam(r, node)
    p = (pos[0] - o[0], pos[1] + 5.0 - o[1], pos[2] - o[2])
    t = sum(p[i] * d[i] for i in range(3))
    perp = math.sqrt(max(0.0, sum(v * v for v in p) - t * t))
    return round(t, 1), round(perp, 1), [round(v, 1) for v in o]


def g84_knife(r, n: int, spot=(103.0, 167.0), tol: float = 1.0, face_tol: float = 0.25, gap: int = 0,
              blob_r: float = 6.0, aim=None, heal_at: float = 0.0, every: int = 120, stop_c37: bool = True,
              max_stabs: int = 1000, reach: float = 0.0, heal_order=(0x1E, 0x1F), via=None, walk_only: bool = False,
              heal_lat: float = 0.0) -> dict:
    """Phase 3 on foot, n ticks: walk to `spot` (full stick), face the double (or `aim` (x, z)) with a light stick,
    heavy stab (Square 2 ticks), wait for control (action 0), `gap` idle ticks, repeat. A live double blob or volley
    bug within blob_r is faced and stabbed first. Recovery from the status page at heal_at (free play only, never
    while c37 can turn). Logs each stab (press tick, back-in-control tick, the double's HP drop and the tick it
    landed, the hit word seen), every player hit (with the beam's (t, perp) and side), blob lives and side flips.
    GUIDED-67: with `reach`, the walk goes to the double's live (x, z) and only stops when blocked within `reach` of
    its centre (the 14.8 ring); a stall farther out takes a 30-tick detour 10 to one side (alternating), and after
    six detours it stabs from where it is. `heal_order` picks the recovery item order. `via` (x, z): walk there
    first; `walk_only`: end once blocked on the ring; `heal_lat`: the heal threshold once infection is latched at 100
    (health is capped at 60 then, so heal lower)."""
    import struct
    import segments
    st = dict(stabs=[], player_hits=[], hitwords=[], sides=[], blobs={}, flags=[], heals=[], beam_on=0, behind=0,
              walk=0, turns=0, detours=[])
    det = dict(left=0, side=1, n=0, to=None)
    log = []
    php, hp_last, side, flag = r.rows[-1]['hp'], None, None, None
    pend = None           # the stab in flight: dict(k, kind, hp0)
    k = 0

    def tick(buttons=0, lx=0x7F, ly=0x7F):
        nonlocal k
        r.set_pad(buttons, lx, ly)
        r.step(1)
        k += 1
        return observe()

    def observe():
        nonlocal php, hp_last, side, flag
        row = r.rows[-1]
        sc = g79_scan(r)
        p3 = next((a for a in sc if a[1] == G83_P3), None)
        node = 0x7A5640 + p3[0] * 0x2F0 if p3 else None
        ct = g83_ctl(r, node) if node else None
        rel = g84_beam_rel(r, node, row['pos']) if node else None
        if ct:
            if ct['side'] != side:
                st['sides'].append((k, ct['side']))
                side = ct['side']
            if ct['side'] == 1:
                st['beam_on'] += 1
                st['behind'] += rel[0] < 0
            if ct['hit']:
                st['hitwords'].append((k, hex(ct['hit']), ct['hp'], ct['guard']))
            if hp_last is not None and ct['hp'] != hp_last and pend is not None:
                pend.setdefault('dmg', []).append((k - pend['k'], hp_last - ct['hp'], ct['guard']))
            hp_last = ct['hp']
        fl = r.s.read(0x8102B0, 4)[0] & 4
        if fl != flag:
            st['flags'].append((k, fl))
            flag = fl
        if row['hp'] < php - 0.5:
            st['player_hits'].append((k, round(php - row['hp'], 1), row['m1F0'], [round(v, 1) for v in row['pos']],
                                      ct['side'] if ct else None, rel[:2] if rel else None))
        php = row['hp']
        for a in sc:
            if a[1] in (G81_BLOB, G79_BLOB, G81_BUG):
                b = st['blobs'].setdefault(a[0], dict(beh=hex(a[1]), born=k, first=[round(v) for v in a[3]],
                                                       mind=999.0))
                b['last'], b['seen'], b['hp'] = [round(v) for v in a[3]], k, a[2]
                b['mind'] = min(b['mind'], round(math.dist(a[3], row['pos']), 1))
        return dict(row=row, sc=sc, p3=p3, ct=ct, rel=rel)

    def facing(row, x, z):
        want = math.atan2(x - row['pos'][0], z - row['pos'][2])
        return (want - row['yaw'] + math.pi) % (2 * math.pi) - math.pi

    o = observe()
    with r.calm():
        while k < n:
            row = o['row']
            if row['m1F0'] == 0x3F or row['hp'] <= 0:
                st['end'] = 'dead'
                break
            if stop_c37 and g83_c37(r) == 1:
                st['end'] = 'c37'
                break
            if o['p3'] is None:
                st['end'] = 'no double'
                break
            if len(st['stabs']) >= max_stabs:
                st['end'] = 'max stabs'
                break
            if row['m1F0'] in (0x3B, 0x3C, 0x3D):       # a grab: rock the stick
                o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F)
                continue
            if via is not None:
                if math.hypot(row['pos'][0] - via[0], row['pos'][2] - via[1]) > 2.0 and k < 600:
                    if row['spad'][2:4] == '00' and row['ui'][2:4] == '00' and row['m1F0'] in (0, 1, 5):
                        r.stick_toward(via[0], via[1], 1.0)
                        o = tick(*r.pad_state)
                    else:
                        o = tick()
                    continue
                via = None
                st['via_k'] = k
            if walk_only and st.get('blocked'):
                st['end'] = 'on the ring'
                break
            if heal_lat and row['inf'] >= 99.5:
                heal_at = heal_lat
            if reach and heal_at and row['hp'] <= heal_at and row['m1F0'] in (1, 5) and not st.get('hold_heal'):
                st['hold_heal'] = 1               # GUIDED-67: heal before the walk goes on (stop the stick a tick)
                o = tick()
                continue
            st['hold_heal'] = 0
            if reach and heal_at and row['hp'] <= heal_at and rc.in_control(row):
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_order if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        st['heals'].append((k, hex(item), segments.use_healing(r, item, clips=range(4096))))
                    except Exception as exc:  # noqa: BLE001
                        st['heals'].append((k, hex(item), str(exc)[:120]))
                        heal_at = 0.0
                    k += 1
                    o = observe()
                    continue
            if reach and st.get('blocked') and \
                    math.hypot(row['pos'][0] - o['p3'][3][0], row['pos'][2] - o['p3'][3][2]) > reach + 2.0:
                st.setdefault('reapproach', []).append(k)          # thrown back: walk in again
                st['blocked'], det['n'] = None, 0
                st['best'] = [999.0, 0]
            if reach and not st.get('blocked'):
                spot = (o['p3'][3][0], o['p3'][3][2])
            if reach and det['left'] > 0 and row['spad'][2:4] == '00' and row['ui'][2:4] == '00':
                det['left'] -= 1
                r.stick_toward(det['to'][0], det['to'][1], 1.0)
                o = tick(*r.pad_state)
                continue
            if math.hypot(row['pos'][0] - spot[0], row['pos'][2] - spot[1]) > (tol if not st['stabs'] else 3 * tol) \
                    and row['spad'][2:4] == '00' and row['ui'][2:4] == '00' and not (reach and st.get('blocked')):
                r.stick_toward(spot[0], spot[1], 1.0 if not st['stabs'] else 0.5)     # the walk ignores bugs
                st['walk'] += 1
                dd = math.hypot(row['pos'][0] - spot[0], row['pos'][2] - spot[1])
                best = st.setdefault('best', [999.0, 0])
                if dd < best[0] - 0.05:
                    best[0], best[1] = dd, 0
                elif row['m1F0'] in (0, 1, 5):
                    best[1] += 1
                    if best[1] > 40 and (not st['stabs'] or reach):      # blocked: stab from here
                        if reach and dd > reach and det['n'] < 6:   # GUIDED-67: too far out, detour round it
                            ux, uz = (spot[0] - row['pos'][0]) / (dd or 1.0), (spot[1] - row['pos'][2]) / (dd or 1.0)
                            det['to'] = (row['pos'][0] + 5 * ux - 10 * det['side'] * uz,
                                         row['pos'][2] + 5 * uz + 10 * det['side'] * ux)
                            det['left'], det['side'], det['n'] = 30, -det['side'], det['n'] + 1
                            st['detours'].append((k, round(dd, 1), [round(v, 1) for v in row['pos']]))
                            best[0], best[1] = 999.0, 0
                        else:
                            st['blocked'] = (k, [round(v, 1) for v in row['pos']], round(dd, 1))
                            spot = (row['pos'][0], row['pos'][2])
                o = tick(*r.pad_state)
                continue
            if not rc.in_control(row):
                o = tick()
                continue
            if heal_at and row['hp'] <= heal_at:
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_order if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        hb = segments.use_healing(r, item, clips=range(4096))
                        st['heals'].append((k, hex(item), hb))
                    except Exception as exc:  # noqa: BLE001
                        st['heals'].append((k, hex(item), str(exc)[:120]))
                        heal_at = 0.0
                    k = k + 1
                    o = observe()
                    continue
            # the target: a live blob / bug within blob_r, else the double
            near = [(math.dist(a[3], row['pos']), a) for a in o['sc']
                    if a[1] in (G81_BLOB, G79_BLOB, G81_BUG) and a[2] > 0]
            near = [x for x in near if x[0] <= blob_r]
            if near:
                tgt, kind = min(near, key=lambda x: x[0])[1][3], 'blob'
            else:
                tgt, kind = (aim or (o['p3'][3][0], o['p3'][3][2])), 'double'
                tgt = (tgt[0], 0.0, tgt[-1]) if len(tgt) == 2 else tgt
            err = facing(row, tgt[0], tgt[2])
            if abs(err) > face_tol:
                r.stick_toward(row['pos'][0] + 100 * math.sin(row['yaw'] + err),
                               row['pos'][2] + 100 * math.cos(row['yaw'] + err), 0.6)
                st['turns'] += 1
                o = tick(*r.pad_state)
                continue
            pend = dict(k=k, kind=kind, hp0=o['ct']['hp'], pos=[round(v, 1) for v in row['pos']],
                        rel=o['rel'][:2], side=o['ct']['side'])
            o = tick(rc.PAD['SQUARE'])
            o = tick(rc.PAD['SQUARE'])
            j = 0
            while j < 150 and not rc.in_control(o['row']) or j < 3:
                if o['row']['m1F0'] in (0x3B, 0x3C, 0x3D):
                    o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F)
                else:
                    o = tick()
                j += 1
            pend['back'] = k - pend['k']
            pend['acts'] = None
            st['stabs'].append(pend)
            pend = None
            for _ in range(gap):
                o = tick()
            if k % every < 40:
                log.append((k, o['ct']['hp'] if o['ct'] else None, round(o['row']['hp']), round(o['row']['inf']),
                            len(st['stabs']), o['rel'][:2] if o['rel'] else None))
        r.set_pad(0)
        r.step(1)
    p3 = next((a for a in g79_scan(r) if a[1] == G83_P3), None)
    st['hp_end'] = p3[2] if p3 else None
    st['c37'] = g83_c37(r)
    st['ticks'] = k
    return dict(stats=st, log=log)


def g84_steps(r, res, args) -> None:
    """GUIDED-59 phase 3 on foot. Ops (';'-separated): 'knife:{json kwargs of g84_knife}' (n required); 'rel' (the
    beam's (t, perp) for the player now); 'save:name' (fork checkpoint) / 'load:name'; others go to g83_steps."""
    import struct
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'knife':
                o_ = g84_knife(r, **json.loads(v))
                res.setdefault('knife', []).append(o_)
                s_ = o_['stats']
                dm = [sum(d[1] for d in x.get('dmg', [])) for x in s_['stabs'] if x['kind'] == 'double']
                out = dict(end=s_.get('end'), hp_end=s_['hp_end'], c37=s_['c37'], ticks=s_['ticks'],
                           stabs=len(s_['stabs']), dbl_stabs=len(dm), dmg=sum(dm), hits=sorted(set(dm)),
                           player_hits=s_['player_hits'][:30], beam_on=s_['beam_on'], behind=s_['behind'],
                           heals=s_['heals'])
            elif op == 'rel':
                nd = g78_node(r, G83_P3)
                out = g84_beam_rel(r, nd, r.rows[-1]['pos'])
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g83_steps(r, sub, sub_args)
                out = dict(errs=sub.get('errs'), log=sub.get('log'))
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:300]))
            log.append((st, 'ERR', where(r)))
            continue
        log.append((st, out, where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'))


def g83_zipdbg(r, res, args) -> None:
    """GUIDED-60: from the AREA19 cable's pad: face arg[0] (yaw), Cross until action 0x29 / 0x2A, then hold the stick
    (lx arg[1], ly arg[2]) arg[3] ticks; every tick (f, pos, action, clip, hp) logged every 3 ticks."""
    p = (args.arg or '3.1416,127,255,400').split(',')
    yaw, lx, ly, n = float(p[0]), int(p[1]), int(p[2]), int(p[3])
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    with r.calm():
        r.set_pad(0)
        r.step(3)
        rc.a13_face(r, yaw, tol=0.08)
        rc.a19_press_until(r, lambda row: row['m1F0'] in (0x29, 0x2A), tries=4)
        for k in range(int(n)):
            r.set_pad(0, lx, ly)
            row = r.step(1)
            if k % 3 == 0:
                log.append((row['f'], [round(v, 1) for v in row['pos']], row['m1F0'], row['clip'], round(row.get('hp', -1))))
            if row['m1F0'] == 0x2B and not res.get('end2b'):
                res['end2b'] = (row['f'], [round(v, 1) for v in row['pos']])
        if len(p) > 4 and p[4] == 'drop':       # release, Cross until the hang ends, then control
            r.set_pad(0)
            r.step(10)
            rc.a19_press_until(r, lambda row: row['m1F0'] not in (0x2A, 0x2B), tries=4)
            for k in range(600):
                row = r.step(1)
                if k % 3 == 0:
                    log.append((row['f'], [round(v, 1) for v in row['pos']], row['m1F0'], row['clip'],
                                round(row.get('hp', -1))))
                if rc.in_control(row) and row['pos'][1] < 270:
                    break
            rc.a13_settle(r, 5)
    res['end'] = where(r)


# ---- GUIDED-61 (FULL_RUN_PLAN 62): AREA04's upper level east -> west ----

def g84_jsearch(r, res, args) -> None:
    """GUIDED-61: segments.turn_jump tries from one fork checkpoint (arg 'p;p;..', each p 'sx,sz,yaw,fx,fz,tax,tv,tx,tz,
    pax,pv'); per try the take-off, the landing, health and the monitor's hits. Ends on the last try's result."""
    import segments
    cli = r.s._client
    mon = r.monitor
    rc.use_sixteenth_sampler(r)
    cli.call('checkpoint_save', name='g84j', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), list(mon.events))
    n0 = len(r.rows)
    tries = res.setdefault('tries', [])
    sets = [s for s in (args.arg or '').split(';') if s]
    for k, st in enumerate(sets):
        if k:
            cli.call('checkpoint_restore', name='g84j', timeout=60)
            del r.rows[n0:]
            g15_refresh(r)
            mon.tick, mon.last, mon.near, mon.cool, mon.events = ms[0], ms[1], dict(ms[2]), dict(ms[3]), list(ms[4])
        p = st.split(',')
        f = [float(v) if i not in (5, 9) else v for i, v in enumerate(p)]
        err, out = None, None
        try:
            out = segments.turn_jump(r, f[0], f[1], f[2], f[3], f[4], (f[5], f[6]), f[7], f[8], (f[9], f[10]))
        except Exception as exc:  # noqa: BLE001
            err = str(exc)[:200]
        sn = mon.read()
        tries.append(dict(p=st, err=err, out=out, end=where(r), hp=sn.hp,
                          hits=[e for e in mon.events[len(ms[4]):] if e['kind'] == 'hit'][:4]))


# ---- GUIDED-63 (FULL_RUN_PLAN 63): the re-recorded s37c..s38c from g71's end ----

def g85_trace(r, res, args) -> None:
    """GUIDED-63: run beats (arg 'a,b,..[|guard1,..][@R]') with every tick from the first beat logged: frame, pos, yaw,
    action, clip, stick pad, hp, and the pool's actors within R (default 60) as (slot, behaviour, hp, pos, distance)."""
    import traceback
    import segments
    spec, _, rad = (args.arg or '').partition('@')
    names, _, guard = spec.partition('|')
    raw = rad.endswith('!')            # '@R!': every live pool record (any behaviour), not only threats.POLICY's
    rad = float(rad.rstrip('!')) if rad.rstrip('!') else 60.0
    log = res.setdefault('ticks', [])
    orig = r.raw_step

    def logged(orig=orig):
        import struct
        row = orig()
        sn = r.monitor.read()
        acts = sn.actors
        if raw:
            acts = []
            for i in range(0x100):
                b = r.s.read(0x7A5640 + i * 0x2F0, 0xBC)
                if b[0]:
                    acts.append((i, struct.unpack_from('<I', b, 0x10)[0], struct.unpack_from('<h', b, 0x34)[0],
                                 struct.unpack_from('<3f', b, 0xB0)))
        near = [(s_, hex(b), h, [round(t, 1) for t in p], round(math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])), 1))
                for s_, b, h, p in acts if math.dist((p[0], p[2]), (sn.pos[0], sn.pos[2])) < rad]
        log.append((r.frame_index, [round(t, 2) for t in row['pos']], round(row['yaw'], 3), row['m1F0'], row['clip'],
                    row['spad'][:16], round(row.get('hp', -1)), near))
        return row
    r.raw_step = logged

    class _Seg:
        attempt = 0
    res['at0'] = where(r)
    try:
        segments.beats(tuple(names.split(',')), guard=set(guard.split(',')) if guard else {'rock'})(_Seg, r, {'target': ''})
    except Exception as exc:  # noqa: BLE001
        res['err'] = str(exc)[:400]
        res['tb'] = traceback.format_exc()[-1500:]
    r.raw_step = orig
    res['end'] = where(r)
    sn = r.monitor.read()
    res['hp_inf'] = (sn.hp, sn.inf)


def g86_search(r, res, args) -> None:
    """GUIDED-64: a checkpoint search of a segments wait constant (arg 'VAR,step,count,first,beat1,beat2..|guards'):
    for wait = first, first + step, ... set segments.VAR = wait - 2 (two pad-released ticks come before the
    checkpoint, so `wait` counts from the state's start; first >= 2), run the beats from one fork checkpoint; a try fails on any
    health loss or an error; every try is logged and the first clean wait is res['found'] (the search goes on to
    `count` tries only with a trailing '+' on the guards part)."""
    import segments
    spec, _, guard = (args.arg or '').partition('|')
    allt = guard.endswith('+')
    guard = guard.rstrip('+')
    parts = spec.split(',')
    var, step, count, first = parts[0], int(parts[1]), int(parts[2]), int(parts[3])
    names = tuple(parts[4:])
    cli = r.s._client
    mon = r.monitor
    rc.use_sixteenth_sampler(r)
    r.set_pad(0)                 # a restore puts the checkpoint's controller back: hold nothing across it
    r.step(2)                    # so a try's wait w is w - 2 ticks of the wait beat after these two
    cli.call('checkpoint_save', name='g86s', timeout=60)
    ms = (mon.tick, mon.last, dict(mon.near), dict(mon.cool), list(mon.events))
    n0 = len(r.rows)
    tries = res.setdefault('tries', [])
    for k in range(count):
        wait = first + k * step
        cli.call('checkpoint_restore', name='g86s', timeout=60)
        r.s.pad(0)               # the restore's controller is the state's carried hold: resend the released pad
        del r.rows[n0:]
        g15_refresh(r)
        mon.tick, mon.last, mon.near, mon.cool, mon.events = ms[0], ms[1], dict(ms[2]), dict(ms[3]), list(ms[4])
        hp0 = mon.read().hp
        err = None

        class _Seg:
            attempt = 0
        setattr(segments, var, max(0, wait - 2))
        try:
            segments.beats(names, guard=set(guard.split(',')) if guard else {'rock'})(_Seg, r, {'target': ''})
        except Exception as exc:  # noqa: BLE001
            err = str(exc)[:160]
        sn = mon.read()
        hits = [e for e in mon.events[len(ms[4]):] if e['kind'] == 'hit']
        tries.append(dict(wait=wait, err=err, hp=sn.hp, inf=sn.inf, hits=len(hits), end=where(r),
                          ticks=len(r.rows) - n0))
        if err is None and not hits and sn.hp >= hp0 and 'found' not in res:
            res['found'] = wait
            if not allt:
                break


# -- GUIDED-65: phase 3 with the six-shot grenade launcher (D_00810CA6 = 3: R1 stance, Square HELD fires, 0017A970)
G87_GREN = 0x810CAA        # the grenade pool (u16)


def g87_gren(r) -> int:
    import struct
    return struct.unpack_from('<H', r.s.read(G87_GREN & ~3, 4), G87_GREN & 3)[0]   # Pine reads are 32-bit aligned


def g87_gl(r, n: int, spot=None, tol: float = 1.5, keep: int = 0, pre: int = 20, hold: int = 6, post: int = 40,
           face_tol: float = 0.2, knife: bool = False, knife_spot=None, blob_r: float = 0.0, heal_at: float = 0.0,
           stop_c37: bool = True, max_shots: int = 40, pre2=None, vacc_at: float = 0.0, hit_gap: int = 0,
           reach: float = 0.0, heal_order=(0x1E, 0x1F), approach: bool = False, via=None, heal_lat: float = 0.0) -> dict:
    """Phase 3 on foot, n ticks: walk to `spot` (or stay), face the double, R1 `pre` ticks, R1 + Square `hold`
    ticks, R1 `post` ticks, release; repeat while grenades > keep. With `knife`, once the grenades are at `keep`
    (or while the double is in a hurt state after a hit) walk to `knife_spot` and heavy-stab as g84_knife.
    Logs every shot (grenades spent, the double's hp drops with their tick and state), the double's state changes,
    player hits with the side, blobs / bugs within blob_r (stabbed first when knife).
    GUIDED-66: with `pre2`, R1 stays held after a shot and the next shot arms only `pre2` ticks while the stance held;
    with `vacc_at`, the MTS vaccine (0x20) once infection reaches it.
    GUIDED-67: with `hit_gap`, a shot is pressed only `hit_gap` ticks after the double's last hp drop, so it lands
    after the 60-frame guard (a hit inside the guard is dropped and only the blast's 30 lands after it)."""
    import segments
    st = dict(shots=[], states=[], player_hits=[], heals=[], stabs=[], sides=0)
    k = 0
    php = r.rows[-1]['hp']
    last = dict(hp=None, sk=None, side=None)
    cur = None

    def observe():
        nonlocal php
        row = r.rows[-1]
        sc = g79_scan(r)
        p3 = next((a for a in sc if a[1] == G83_P3), None)
        ct = g83_ctl(r, 0x7A5640 + p3[0] * 0x2F0) if p3 else None
        if ct:
            sk = (ct['st'], ct['mv'], ct['step'])
            if sk != last['sk']:
                st['states'].append((k, sk, ct['hp'], ct['side']))
                last['sk'] = sk
            if ct['side'] != last['side']:
                st['sides'] += 1
                last['side'] = ct['side']
            if last['hp'] is not None and ct['hp'] != last['hp'] and cur is not None:
                cur.setdefault('dmg', []).append((k - cur['k'], last['hp'] - ct['hp'], sk))
            if last['hp'] is not None and ct['hp'] < last['hp']:
                last['hk'] = k
            last['hp'] = ct['hp']
        if row['hp'] < php - 0.5:
            st['player_hits'].append((k, round(php - row['hp'], 1), row['m1F0'], [round(v, 1) for v in row['pos']],
                                      ct['side'] if ct else None))
        php = row['hp']
        return dict(row=row, sc=sc, p3=p3, ct=ct)

    def tick(buttons=0, lx=0x7F, ly=0x7F):
        nonlocal k
        r.set_pad(buttons, lx, ly)
        r.step(1)
        k += 1
        return observe()

    def facing(row, x, z):
        want = math.atan2(x - row['pos'][0], z - row['pos'][2])
        return (want - row['yaw'] + math.pi) % (2 * math.pi) - math.pi

    o = observe()
    if approach:     # GUIDED-67: walk onto the double's ring first (g84_knife's walk), fire from there
        ap = g84_knife(r, 1500, reach=reach or 16.5, via=via, walk_only=True, heal_at=heal_at, heal_lat=heal_lat,
                       heal_order=tuple(heal_order), blob_r=blob_r or 6.0, stop_c37=stop_c37)['stats']
        st['approach'] = dict(end=ap.get('end'), ticks=ap['ticks'], blocked=ap.get('blocked'), heals=ap['heals'])
        st['heals'] += ap['heals']
        k += ap['ticks']
        o = observe()
    with r.calm():
        while k < n:
            row = o['row']
            if heal_lat and row['inf'] >= 99.5:
                heal_at = heal_lat
            if row['m1F0'] == 0x3F or row['hp'] <= 0:
                st['end'] = 'dead'
                break
            if stop_c37 and g83_c37(r) == 1:
                st['end'] = 'c37'
                break
            if o['p3'] is None:
                st['end'] = 'no double'
                break
            if row['m1F0'] in (0x3B, 0x3C, 0x3D):
                o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F)
                continue
            stance = pre2 is not None and r.pad_state[0] == rc.PAD['R1'] and row['m1F0'] not in (0x3B, 0x3C, 0x3D, 0x3E)
            if not rc.in_control(row) and not stance:      # the R1 stance is not "in control": keep it (pre2)
                o = tick()
                continue
            if heal_at and row['hp'] <= heal_at:
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_order if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        st['heals'].append((k, hex(item), segments.use_healing(r, item, clips=range(4096))))
                    except Exception as exc:  # noqa: BLE001
                        st['heals'].append((k, hex(item), str(exc)[:120]))
                        heal_at = 0.0
                    k += 1
                    o = observe()
                    continue
            if vacc_at and row['inf'] >= vacc_at and r.s.read(0x810C80, 8)[2 + segments.HEAL_KINDS[0x20]]:
                try:
                    st['heals'].append((k, '0x20', segments.use_healing(r, 0x20, clips=range(4096))))
                except Exception as exc:  # noqa: BLE001
                    st['heals'].append((k, '0x20', str(exc)[:120]))
                vacc_at = 0.0
                k += 1
                o = observe()
                continue
            gren = g87_gren(r)
            stab = knife and gren <= keep
            if stab:
                # GUIDED-67: the knife phase is g84_knife's walk and stab loop (it reached the 14.8 stop from this
                # start; the old walk here released the stick whenever the action left 0 and gave up 56 away)
                r.set_pad(0)
                r.step(1)
                k += 1
                kn = g84_knife(r, max(1, n - k), spot=tuple(knife_spot or (103.0, 167.0)), heal_at=heal_at,
                               blob_r=blob_r or 6.0, stop_c37=stop_c37, reach=reach, heal_order=tuple(heal_order),
                               heal_lat=heal_lat)
                ks = kn['stats']
                st['knife'] = dict(end=ks.get('end'), ticks=ks['ticks'], blocked=ks.get('blocked'), detours=ks['detours'],
                                   stabs=[(x['k'], x['kind'], x['pos'], x.get('back'), x.get('dmg')) for x in ks['stabs']],
                                   player_hits=ks['player_hits'], heals=ks['heals'], walk=ks['walk'])
                st['stabs'] = ks['stabs']
                st['heals'] += ks['heals']
                st['player_hits'] += [(k + h[0],) + tuple(h[1:]) for h in ks['player_hits']]
                k += ks['ticks']
                st['end'] = ks.get('end')
                break
            if len(st['shots']) >= max_shots and not knife:
                st['end'] = 'max shots'
                break
            if not knife and gren <= keep:
                st['end'] = 'keep'
                break
            want = (knife_spot if stab and knife_spot else spot)
            if want and math.hypot(row['pos'][0] - want[0], row['pos'][2] - want[1]) > tol:
                bl = st.setdefault('blk', {}).setdefault(f'{want[0]},{want[1]}', [999.0, 0])   # a JSON key
                dd = math.hypot(row['pos'][0] - want[0], row['pos'][2] - want[1])
                if dd < bl[0] - 0.05:
                    bl[0], bl[1] = dd, 0
                else:
                    bl[1] += 1
                if bl[1] <= 40:
                    r.stick_toward(want[0], want[1], 1.0)
                    o = tick(*r.pad_state)
                    continue
            near = [(math.dist(a[3], row['pos']), a) for a in o['sc']
                    if a[1] in (G81_BLOB, G79_BLOB, G81_BUG) and a[2] > 0]
            near = [x for x in near if x[0] <= blob_r]
            if near and knife:
                tgt, kind = min(near, key=lambda x: x[0])[1][3], 'blob'
            else:
                tgt, kind = o['p3'][3], 'double'
            err = facing(row, tgt[0], tgt[2])
            if abs(err) > face_tol:
                r.stick_toward(row['pos'][0] + 100 * math.sin(row['yaw'] + err),
                               row['pos'][2] + 100 * math.cos(row['yaw'] + err), 0.6)
                o = tick(*r.pad_state)
                continue
            if hit_gap and kind == 'double' and last.get('hk') is not None and k - last['hk'] < hit_gap:
                o = tick(rc.PAD['R1']) if (pre2 is not None and r.pad_state[0] == rc.PAD['R1']) else tick()
                continue
            cur = dict(k=k, kind=kind, hp0=o['ct']['hp'], pos=[round(v, 1) for v in row['pos']],
                       d=round(math.dist(row['pos'], o['p3'][3]), 1), side=o['ct']['side'], g0=gren)
            if stab or kind == 'blob':
                o = tick(rc.PAD['SQUARE'])
                o = tick(rc.PAD['SQUARE'])
                j = 0
                while j < 150 and not rc.in_control(o['row']) or j < 3:
                    o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F) if o['row']['m1F0'] in (0x3B, 0x3C, 0x3D) \
                        else tick()
                    j += 1
                cur['back'] = k - cur['k']
                st['stabs'].append(cur)
            else:
                held = pre2 is not None and r.pad_state[0] == rc.PAD['R1']
                for _ in range(pre2 if held else pre):
                    o = tick(rc.PAD['R1'])
                for _ in range(hold):
                    o = tick(rc.PAD['R1'] | rc.PAD['SQUARE'])
                for _ in range(post):
                    o = tick(rc.PAD['R1'])
                if pre2 is None:
                    o = tick()
                cur['spent'] = gren - g87_gren(r)
                cur['pre'] = pre2 if held else pre
                cur['back'] = k - cur['k']
                st['shots'].append(cur)
            cur = None
        r.set_pad(0)
        r.step(1)
    p3 = next((a for a in g79_scan(r) if a[1] == G83_P3), None)
    st['hp_end'] = p3[2] if p3 else None
    st['c37'] = g83_c37(r)
    st['ticks'] = k
    st['gren'] = g87_gren(r)
    return st


def g88_x5(r, n: int, stop=(88.2, 163.8), via=(86.0, 168.0), tol: float = 1.2, pre: int = 20, hold: int = 6,
           post: int = 40, face_tol: float = 0.2, land: int = 29, heal_at: float = 45.0, heal_lat: float = 25.0,
           heal_order=(0x1F, 0x1E), stop_c37: bool = True, knife: bool = True, stall: int = 60) -> dict:
    """GUIDED-67 phase 3 from the west stop: a grenade fired from (88.2, 163.8) (the 14.8 ring west of the double)
    struck an x5 record: 400 and the hurt state (2, 0..1, 0) for ~216 ticks with the side at 0 (no beam). Walk to
    `stop` (by `via` from the north), face the double, and fire (R1 `pre`, R1 + Square `hold`, R1 `post`) only when
    the shot lands (`land` ticks after the press starts) outside the hurt state, the 60-frame guard ctl+0x40 and the
    240-frame x5 strip ctl+0x44. Out of grenades, heavy-stab from the stop (`knife`). Heals at `heal_at` (`heal_lat`
    once infection is latched at 100, when health is capped at 60). Logs every shot and stab with its damage."""
    import segments
    st = dict(shots=[], stabs=[], states=[], player_hits=[], heals=[], walks=[], waits=0)
    k = 0
    php = r.rows[-1]['hp']
    last = dict(hp=None, sk=None)
    cur = None

    def observe():
        nonlocal php
        row = r.rows[-1]
        sc = g79_scan(r)
        p3 = next((a for a in sc if a[1] == G83_P3), None)
        ct = g83_ctl(r, 0x7A5640 + p3[0] * 0x2F0) if p3 else None
        if ct:
            sk = (ct['st'], ct['mv'], ct['step'])
            if sk != last['sk']:
                st['states'].append((k, sk, ct['hp'], ct['side']))
                last['sk'] = sk
            if last['hp'] is not None and ct['hp'] != last['hp'] and cur is not None:
                cur.setdefault('dmg', []).append((k - cur['k'], last['hp'] - ct['hp'], sk))
            last['hp'] = ct['hp']
        if row['hp'] < php - 0.5:
            st['player_hits'].append((k, round(php - row['hp'], 1), row['m1F0'], [round(v, 1) for v in row['pos']],
                                      ct['side'] if ct else None))
        php = row['hp']
        return dict(row=row, sc=sc, p3=p3, ct=ct)

    def tick(buttons=0, lx=0x7F, ly=0x7F):
        nonlocal k
        r.set_pad(buttons, lx, ly)
        r.step(1)
        k += 1
        return observe()

    def facing(row, x, z):
        want = math.atan2(x - row['pos'][0], z - row['pos'][2])
        return (want - row['yaw'] + math.pi) % (2 * math.pi) - math.pi

    walk = None
    o = observe()
    with r.calm():
        while k < n:
            row, ct = o['row'], o['ct']
            if row['m1F0'] == 0x3F or row['hp'] <= 0:
                st['end'] = 'dead'
                break
            if stop_c37 and g83_c37(r) == 1:
                st['end'] = 'c37'
                break
            if o['p3'] is None:
                st['end'] = 'no double'
                break
            if row['m1F0'] in (0x3B, 0x3C, 0x3D):
                o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F)
                continue
            thr = heal_lat if (heal_lat and row['inf'] >= 99.5) else heal_at
            if thr and row['hp'] <= thr and rc.in_control(row):
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_order if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        st['heals'].append((k, hex(item), segments.use_healing(r, item, clips=range(4096))))
                    except Exception as exc:  # noqa: BLE001
                        st['heals'].append((k, hex(item), str(exc)[:120]))
                        heal_at = heal_lat = 0.0
                    k += 1
                    o = observe()
                    continue
            dd = math.hypot(row['pos'][0] - stop[0], row['pos'][2] - stop[1])
            if dd > tol and (walk is None or walk['n'] < stall):
                if row['spad'][2:4] != '00' or row['ui'][2:4] != '00' or row['m1F0'] not in (0, 1, 5):
                    o = tick()
                    continue
                if walk is None:
                    walk = dict(k=k, best=dd, n=0, from_=[round(v, 1) for v in row['pos']])
                if dd < walk['best'] - 0.05:
                    walk['best'], walk['n'] = dd, 0
                else:
                    walk['n'] += 1
                far = row['pos'][2] > 168.5 and math.hypot(row['pos'][0] - via[0], row['pos'][2] - via[1]) > 2.0
                tx, tz = via if far else stop
                r.stick_toward(tx, tz, 1.0 if dd > 3 else 0.5)
                o = tick(*r.pad_state)
                continue
            if walk is not None:
                st['walks'].append((walk['k'], k, walk['from_'], [round(v, 1) for v in row['pos']], round(dd, 2)))
                walk = None
                if dd > tol:                      # stalled short of it: this is the stop now
                    stop = (row['pos'][0], row['pos'][2])
            if not rc.in_control(row):
                o = tick()
                continue
            err = facing(row, o['p3'][3][0], o['p3'][3][2])
            if abs(err) > face_tol:
                r.stick_toward(row['pos'][0] + 100 * math.sin(row['yaw'] + err),
                               row['pos'][2] + 100 * math.cos(row['yaw'] + err), 0.4)
                o = tick(*r.pad_state)
                continue
            gren = g87_gren(r)
            if gren > 0:
                if ct['st'] == 2 or ct['strip'] > land - 2 or ct['guard'] > land - 2:
                    st['waits'] += 1
                    o = tick()
                    continue
                cur = dict(k=k, kind='gren', hp0=ct['hp'], pos=[round(v, 1) for v in row['pos']],
                           d=round(math.dist(row['pos'], o['p3'][3]), 1), g0=gren, strip=ct['strip'],
                           guard=ct['guard'], sk=(ct['st'], ct['mv']))
                for _ in range(pre):
                    o = tick(rc.PAD['R1'])
                for _ in range(hold):
                    o = tick(rc.PAD['R1'] | rc.PAD['SQUARE'])
                for _ in range(post):
                    o = tick(rc.PAD['R1'])
                o = tick()
                cur['spent'] = gren - g87_gren(r)
                st['shots'].append(cur)
                cur = None
                continue
            if not knife:
                st['end'] = 'no grenades'
                break
            if ct['st'] == 2:
                st['waits'] += 1
                o = tick()
                continue
            cur = dict(k=k, kind='stab', hp0=ct['hp'], pos=[round(v, 1) for v in row['pos']])
            o = tick(rc.PAD['SQUARE'])
            o = tick(rc.PAD['SQUARE'])
            j = 0
            while j < 150 and not rc.in_control(o['row']) or j < 3:
                o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F) if o['row']['m1F0'] in (0x3B, 0x3C, 0x3D) \
                    else tick()
                j += 1
            cur['back'] = k - cur['k']
            st['stabs'].append(cur)
            cur = None
        r.set_pad(0)
        r.step(1)
    p3 = next((a for a in g79_scan(r) if a[1] == G83_P3), None)
    st['hp_end'] = p3[2] if p3 else None
    st['c37'] = g83_c37(r)
    st['ticks'] = k
    st['gren'] = g87_gren(r)
    return st


def g87_steps(r, res, args) -> None:
    """GUIDED-65 phase 3 with grenades. Ops (';'-separated): 'fit:unit' (segments.fit_lower_unit), 'gl:{json kwargs
    of g87_gl}' (n required), 'gren' (the pool, the fitted unit); others go to g84_steps."""
    import segments
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'fit':
                n0 = len(r.rows)
                out = dict(unit=segments.fit_lower_unit(r, int(v)), t=len(r.rows) - n0)
            elif op == 'gren':
                out = dict(gren=g87_gren(r), fitted=r.s.read(segments.FITTED & ~3, 4)[segments.FITTED & 3],
                           units=r.s.read(segments.LOWER_UNITS, 8)[:5].hex())
            elif op == 'x5':
                s_ = g88_x5(r, **json.loads(v))
                res.setdefault('x5', []).append(s_)
                out = dict(end=s_.get('end'), hp_end=s_['hp_end'], c37=s_['c37'], ticks=s_['ticks'], gren=s_['gren'])
            elif op == 'gl':
                s_ = g87_gl(r, **json.loads(v))
                res.setdefault('gl', []).append(s_)
                out = dict(end=s_.get('end'), hp_end=s_['hp_end'], c37=s_['c37'], ticks=s_['ticks'], gren=s_['gren'],
                           shots=[(x['k'], x['d'], x.get('spent'), x.get('dmg')) for x in s_['shots']],
                           stabs=len(s_['stabs']), stab_dmg=sum(d[1] for x in s_['stabs'] for d in x.get('dmg', [])),
                           player_hits=s_['player_hits'][:30], heals=s_['heals'])
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g84_steps(r, sub, sub_args)
                out = dict(errs=sub.get('errs'), log=sub.get('log'))
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:300]))
            log.append((st, 'ERR', where(r)))
            continue
        log.append((st, out, where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'))


# -- GUIDED-68 (FULL_RUN_PLAN 68): phase 3, the combined line: grenades from the west stop (x5 chance), timed off the
# double's live guard, fired from a held R1 stance; bugs stabbed; walk back after throws; then the knife.
def g89_combo(r, n: int, stop=(88.2, 163.8), via=(86.0, 168.0), tol: float = 2.0, stall: int = 25, back: float = 3.5,
              fly: int = 9, gmar: int = 4, hold: int = 6, post: int = 4, arm_max: int = 40, arm_min: int = 20,
              arm2: int = 2, stance_modes=None, face_tol: float = 0.2, heal_at: float = 45.0, heal_lat: float = 25.0,
              heal_order=(0x1F, 0x1E), blob_r: float = 0.0, knife: bool = True, reach: float = 16.5,
              stop_c37: bool = True, wait_strip: bool = False) -> dict:
    """Walk to `stop` (by `via` while north of z 168.5), stall `stall` ticks = stop here. Grenades: arm R1 (until the
    action is in `stance_modes`, at least `arm_min` and at most `arm_max` ticks; R1 then stays held), fire with R1 +
    Square `hold` ticks, R1 `post` ticks, only when the double is not hurt (state 2) and its guard ctl+0x40 is at most
    the arm time + `fly` - `gmar` (the hit lands `fly` ticks after Square, after the guard). Each press logs its action sequence (m1F0 per tick), spent, damage.
    A throw or a heal drops the stance; farther than `back` from the stop walks back. A live volley bug / blob within
    `blob_r` is faced and heavy-stabbed (no R1). Heals at `heal_at` (`heal_lat` once infection is latched). Out of
    grenades: g84_knife with `reach` from where it stands."""
    import segments
    st = dict(shots=[], stabs=[], states=[], player_hits=[], heals=[], walks=[], throws=0, waits=dict(hurt=0, guard=0,
              strip=0))
    k = 0
    php = r.rows[-1]['hp']
    last = dict(hp=None, sk=None)
    cur = None
    home = tuple(stop)

    def observe():
        nonlocal php
        row = r.rows[-1]
        sc = g79_scan(r)
        p3 = next((a for a in sc if a[1] == G83_P3), None)
        ct = g83_ctl(r, 0x7A5640 + p3[0] * 0x2F0) if p3 else None
        if ct:
            sk = (ct['st'], ct['mv'], ct['step'])
            if sk != last['sk']:
                st['states'].append((k, sk, ct['hp'], ct['side']))
                last['sk'] = sk
            if last['hp'] is not None and ct['hp'] != last['hp']:
                (cur if cur is not None else st).setdefault('dmg', []).append(
                    (k - (cur['k'] if cur is not None else 0), last['hp'] - ct['hp'], sk))
            last['hp'] = ct['hp']
        if row['hp'] < php - 0.5:
            st['player_hits'].append((k, round(php - row['hp'], 1), row['m1F0'], [round(v, 1) for v in row['pos']],
                                      ct['side'] if ct else None, round(row['inf'])))
        php = row['hp']
        return dict(row=row, sc=sc, p3=p3, ct=ct)

    def tick(buttons=0, lx=0x7F, ly=0x7F):
        nonlocal k
        r.set_pad(buttons, lx, ly)
        r.step(1)
        k += 1
        o_ = observe()
        if cur is not None and 'seq' in cur:
            cur['seq'].append(o_['row']['m1F0'])
        return o_

    def facing(row, x, z):
        want = math.atan2(x - row['pos'][0], z - row['pos'][2])
        return (want - row['yaw'] + math.pi) % (2 * math.pi) - math.pi

    R1 = rc.PAD['R1']
    walk = None
    walked = False
    o = observe()
    with r.calm():
        while k < n:
            row, ct = o['row'], o['ct']
            if row['m1F0'] == 0x3F or row['hp'] <= 0:
                st['end'] = 'dead'
                break
            if stop_c37 and g83_c37(r) == 1:
                st['end'] = 'c37'
                break
            if o['p3'] is None:
                st['end'] = 'no double'
                break
            if row['m1F0'] in (0x3B, 0x3C, 0x3D):
                o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F)
                continue
            if row['m1F0'] == 0x3E:
                if r.pad_state != (0, 0x7F, 0x7F):
                    st['throws'] += 1
                o = tick()
                continue
            stance = r.pad_state[0] == R1 and row['m1F0'] != 0
            if not rc.in_control(row) and not stance and row['m1F0'] not in (1, 5):
                o = tick()
                continue
            thr = heal_lat if (heal_lat and row['inf'] >= 99.5) else heal_at
            if thr and row['hp'] <= thr:
                if stance or r.pad_state[0]:
                    o = tick()
                    continue
                cnt = r.s.read(0x810C80, 8)[2:7]
                item = next((i for i in heal_order if cnt[segments.HEAL_KINDS[i]]), None)
                if item is not None:
                    try:
                        st['heals'].append((k, hex(item), round(row['hp']), round(row['inf']),
                                            segments.use_healing(r, item, clips=range(4096))))
                    except Exception as exc:  # noqa: BLE001
                        st['heals'].append((k, hex(item), str(exc)[:120]))
                        heal_at = heal_lat = 0.0
                    k += 1
                    o = observe()
                    continue
            dd = math.hypot(row['pos'][0] - stop[0], row['pos'][2] - stop[1])
            if (not walked and dd > tol) or (walked and math.hypot(row['pos'][0] - home[0], row['pos'][2] - home[1]) > back
                                             and walk is None and dd > back) or walk is not None:
                if walk is None:
                    if stance:
                        o = tick()
                        continue
                    stop = home
                    dd = math.hypot(row['pos'][0] - stop[0], row['pos'][2] - stop[1])
                    walk = dict(k=k, best=dd, n=0, from_=[round(v, 1) for v in row['pos']])
                if dd <= tol or walk['n'] >= stall:
                    st['walks'].append((walk['k'], k, walk['from_'], [round(v, 1) for v in row['pos']], round(dd, 2)))
                    if dd > tol:
                        stop = (row['pos'][0], row['pos'][2])
                    walk, walked = None, True
                    o = tick()
                    continue
                if not rc.in_control(row) and row['m1F0'] not in (1, 5):
                    o = tick()
                    continue
                if dd < walk['best'] - 0.05:
                    walk['best'], walk['n'] = dd, 0
                else:
                    walk['n'] += 1
                far = row['pos'][2] > 168.5 and math.hypot(row['pos'][0] - via[0], row['pos'][2] - via[1]) > 2.0
                tx, tz = via if far else stop
                r.stick_toward(tx, tz, 1.0 if dd > 3 else 0.5)
                o = tick(*r.pad_state)
                continue
            # a live bug / blob close in: face it and stab (no R1)
            near = [(math.dist(a[3], row['pos']), a) for a in o['sc']
                    if a[1] in (G81_BLOB, G79_BLOB, G81_BUG) and a[2] > 0] if blob_r else []
            near = [x for x in near if x[0] <= blob_r]
            if near:
                if stance:
                    o = tick()
                    continue
                tgt = min(near, key=lambda x: x[0])[1][3]
                err = facing(row, tgt[0], tgt[2])
                if abs(err) > 0.3:
                    r.stick_toward(row['pos'][0] + 100 * math.sin(row['yaw'] + err),
                                   row['pos'][2] + 100 * math.cos(row['yaw'] + err), 0.6)
                    o = tick(*r.pad_state)
                    continue
                cs = dict(k=k, kind='bug', d=round(min(near, key=lambda x: x[0])[0], 1))
                o = tick(rc.PAD['SQUARE'])
                o = tick(rc.PAD['SQUARE'])
                j = 0
                while j < 150 and not rc.in_control(o['row']) or j < 3:
                    o = tick(0, 0x00 if (k // 2) % 2 else 0xFF, 0x7F) if o['row']['m1F0'] in (0x3B, 0x3C, 0x3D) \
                        else tick()
                    j += 1
                cs['back'] = k - cs['k']
                st['stabs'].append(cs)
                continue
            gren = g87_gren(r)
            if gren > 0:
                hold_pad = R1 if stance else 0
                if ct['st'] == 2:
                    st['waits']['hurt'] += 1
                    o = tick(hold_pad)
                    continue
                if ct['guard'] > (arm2 if stance else arm_min) + fly - gmar:
                    st['waits']['guard'] += 1
                    o = tick(hold_pad)
                    continue
                if wait_strip and ct['strip'] > (arm2 if stance else arm_min) + fly - gmar:
                    st['waits']['strip'] += 1
                    o = tick(hold_pad)
                    continue
                if not stance:
                    err = facing(row, o['p3'][3][0], o['p3'][3][2])
                    if abs(err) > face_tol:
                        r.stick_toward(row['pos'][0] + 100 * math.sin(row['yaw'] + err),
                                       row['pos'][2] + 100 * math.cos(row['yaw'] + err), 0.4)
                        o = tick(*r.pad_state)
                        continue
                cur = dict(k=k, hp0=ct['hp'], pos=[round(v, 1) for v in row['pos']],
                           d=round(math.dist(row['pos'], o['p3'][3]), 1), g0=gren, strip=ct['strip'],
                           guard=ct['guard'], sk=(ct['st'], ct['mv']), held=stance, seq=[row['m1F0']])
                j = 0
                while j < arm_max:
                    if j >= (arm2 if stance else arm_min) and (stance_modes is None or o['row']['m1F0'] in stance_modes):
                        break
                    if o['row']['m1F0'] in (0x3B, 0x3C, 0x3D, 0x3E, 0x3F):
                        break
                    o = tick(R1)
                    j += 1
                cur['arm'] = j
                if o['row']['m1F0'] in (0x3B, 0x3C, 0x3D, 0x3E, 0x3F) or o['row']['hp'] <= 0:
                    cur['spent'] = 0
                    cur['abort'] = o['row']['m1F0']
                else:
                    for _ in range(hold):
                        o = tick(R1 | rc.PAD['SQUARE'])
                    for _ in range(post):
                        o = tick(R1)
                    cur['spent'] = gren - g87_gren(r)
                cur['seq'] = ''.join('%02x' % v for v in cur['seq'])
                st['shots'].append(cur)
                cur = None
                continue
            if not knife:
                st['end'] = 'no grenades'
                break
            # out of grenades: the knife (g84_knife's walk to the ring and stab loop)
            o = tick()
            kn = g84_knife(r, max(1, n - k), heal_at=heal_at, heal_lat=heal_lat, heal_order=tuple(heal_order),
                           blob_r=blob_r or 6.0, stop_c37=stop_c37, reach=reach, spot=(stop[0], stop[1]))
            ks = kn['stats']
            st['knife'] = dict(k0=k, end=ks.get('end'), ticks=ks['ticks'], blocked=ks.get('blocked'),
                               detours=ks['detours'], stabs=[(x['k'], x['kind'], x.get('dmg')) for x in ks['stabs']],
                               player_hits=ks['player_hits'][:40], heals=ks['heals'], walk=ks['walk'])
            st['heals'] += ks['heals']
            k += ks['ticks']
            st['end'] = ks.get('end')
            break
        r.set_pad(0)
        r.step(1)
    p3 = next((a for a in g79_scan(r) if a[1] == G83_P3), None)
    st['hp_end'] = p3[2] if p3 else None
    st['c37'] = g83_c37(r)
    st['ticks'] = k
    st['gren'] = g87_gren(r)
    return st


def g89_steps(r, res, args) -> None:
    """GUIDED-68 phase 3, the combined line. Ops (';'-separated): 'combo:{json kwargs of g89_combo}' (n required);
    others go to g87_steps (fit:3, gren, gl, x5, ...)."""
    rc.use_sixteenth_sampler(r)
    log = res.setdefault('log', [])
    for st in (args.arg or '').split(';'):
        if not st:
            continue
        op, _, v = st.partition(':')
        out = None
        try:
            if op == 'combo':
                s_ = g89_combo(r, **json.loads(v))
                res.setdefault('combo', []).append(s_)
                out = dict(end=s_.get('end'), hp_end=s_['hp_end'], c37=s_['c37'], ticks=s_['ticks'], gren=s_['gren'],
                           shots=[(x['k'], x['d'], x.get('spent'), x.get('dmg'), x.get('arm')) for x in s_['shots']],
                           stabs=len(s_['stabs']), heals=s_['heals'], walks=s_['walks'], throws=s_['throws'],
                           waits=s_['waits'], knife=(s_.get('knife') or {}).get('stabs'))
            else:
                sub_args = type(args)(**vars(args))
                sub_args.arg = st
                sub = {}
                g87_steps(r, sub, sub_args)
                out = dict(errs=sub.get('errs'), log=sub.get('log'))
        except Exception as exc:  # noqa: BLE001
            res.setdefault('errs', []).append((st, str(exc)[:300]))
            log.append((st, 'ERR', where(r)))
            continue
        log.append((st, out, where(r)))
    res['end'] = where(r)
    row = r.rows[-1]
    res['vitals'] = dict(hp=row.get('hp'), inf=row.get('inf'))


# -- GUIDED-69 (FULL_RUN_PLAN 69): the ending. Script 0x82CBD0 (its lines advanced with Cross every 120 ticks while
# a line holds the player; NEVER START: a skip sets 0x70003B93 = 2 and the end task jumps over the credits), the end
# task 001AD740 runs in the gameplay task slot 0x28A750 (001ACEC0; the scratchpad pointer 0x70003B6C names the task
# running at the moment, so between frames it holds another slot, measured 0x28A7B0): +9 the dispatcher mode (1
# gameplay, 3 the end task), +0xA the end task's state, +0xB its sub-state: 1 the credits, 2 the NG+ reset, 3 the two
# pictures, 4/5 the card screen 00225AC0(1), 6 the teardown, which sets +9 = 4. The script's lines that wait for
# Cross are op0C sub 1 (001B7D60) with its handshake word D_00282224 = 1 until bit 0x8000. The clear save runs on the
# card screen's record m = D_00810040 (decomp C 00225AC0, 00225D20, 00226070, 00227300; port docs SAVE_GAME.md
# section 6). Every input is gated on these bytes.
G90_TASKP = 0x70003B6C
G90_SLOT = 0x28A750
G90_HAND = 0x282224
G90_CARD = 0x810040


def g90_task(r) -> tuple:
    """No ticks: (dispatcher mode +9, end-task state +0xA, sub-state +0xB) of the gameplay task slot."""
    b = r.s.read(G90_SLOT + 8, 4)
    return (b[1], b[2], b[3])


def g90_hand(r) -> int:
    """No ticks: op0C sub 1's handshake word D_00282224 (1 = a line waits for Cross, bit 0x8000 = answered)."""
    return int.from_bytes(r.s.read(G90_HAND, 4)[:2], 'little')


def g90_card(r) -> bytes:
    """No ticks: the card screen's record m (0x80 bytes)."""
    return r.s.read(G90_CARD, 0x80)


def _g90_mark(r, st: dict, kind: str, key) -> None:
    """Log `key` under `kind` when it changes (the tick and the value)."""
    last = st.setdefault('_last', {})
    if last.get(kind) != key:
        last[kind] = key
        st.setdefault('events', []).append((r.rows[-1]['f'], kind, key))


def g90_script(r, st: dict, every: int = 120, limit: int = 15000) -> None:
    """From the kill: the ending script 0x82CBD0 plays in full. A Cross only while a line waits for it (op0C sub 1's
    handshake D_00282224 = 1, bit 0x8000 clear), `every` ticks into the wait and every `every` while it still waits;
    no START, no other input. Ends at the end task (the slot's dispatcher mode 3)."""
    f0 = r.rows[-1]['f']
    w = 0
    st['presses'] = []
    st['waits'] = []
    with r.calm():
        while True:
            t = g90_task(r)
            h = g90_hand(r)
            row = r.rows[-1]
            mm = r.s.read(0x2821B0, 8)
            _g90_mark(r, st, 'task', t)
            _g90_mark(r, st, 'msg', (hex(h), mm[0], mm[4]))
            _g90_mark(r, st, 'scene', (row['spad'][2:4], row['spad'][14:16], hex(row['m1F0'])))
            if t[0] == 3:
                break
            if row['f'] - f0 > limit:
                raise RuntimeError('the end task did not start: ' + rc.summary(row))
            if h & 0x8001 == 1:
                if w == 0:
                    st['waits'].append(row['f'] - f0)
                w += 1
                if w % every == 0:
                    st['presses'].append(row['f'] - f0)
                    r.press('CROSS', 2)
                    continue
            else:
                w = 0
            r.set_pad(0)
            r.step(1)
    st['script_ticks'] = r.rows[-1]['f'] - f0
    st['mode_byte'] = r.rows[-1]['spad'][14:16]
    r.monitor.log('end_task', ticks=st['script_ticks'], presses=len(st['presses']), mode=st['mode_byte'])
    if st['mode_byte'] != '01':
        raise RuntimeError(f"0x70003B93 = {st['mode_byte']}, not 1: the credits would be skipped")


def g90_credits(r, st: dict, limit: int = 40000) -> None:
    """The end task's credits (state 1), the NG+ reset (2) and the pictures (3) with no input, until the card
    screen runs (state 5) and its record is past its fade-in (m[0] = 1)."""
    f0 = r.rows[-1]['f']
    st['marks'] = {}
    r.set_pad(0)
    with r.calm():
        while True:
            t = g90_task(r)
            _g90_mark(r, st, 'task', t)
            st['marks'].setdefault(f'{t[0]}.{t[1]}.{t[2]}', r.rows[-1]['f'] - f0)
            if t[0] == 3 and t[1] == 5 and g90_card(r)[0] == 1:
                break
            if t[0] != 3:
                raise RuntimeError(f'the end task left before the card screen: {t}')
            if r.rows[-1]['f'] - f0 > limit:
                raise RuntimeError(f'the card screen did not come: {t}')
            r.step(1)
    st['credits_ticks'] = r.rows[-1]['f'] - f0
    r.monitor.log('card_screen', ticks=st['credits_ticks'])


def _g90_edge(r, name: str) -> None:
    """One press edge: 2 ticks held, then 8 released (the screens act on D_00810E74's press edge)."""
    r.press(name, 2, after=8)


def g90_reseat(r, st: dict, idle: int = 120, frames: int = 60) -> dict:
    """On the card screen, before the port choice: the slot-1 card pulled and put back (DebugServer 0.5.0
    `card_reseat`, from the next vsync, out for `frames` vsyncs), as a player re-seats a card, then `idle` ticks
    with pad 0 (at least about 65: the card back and the game's check past it; FORK-CARD's proof used 120). The
    game then reads a changed, formatted card and saves (FULL_RUN_PLAN 70 / 71). The input log marks it and every
    replay re-schedules it (record_original_play.schedule_card_events)."""
    reply = r.s._client.call('card_reseat', port=0, slot=0, frames=frames, after_vsyncs=1)
    st['reseat'] = dict(scheduled=reply.get('scheduled'), now_vsync=reply.get('now_vsync'), idle=idle)
    r.monitor.log('card_reseat', **st['reseat'])
    r.set_pad(0)
    with r.calm():
        r.step(idle)
    status = r.s._client.call('card_status')
    st['reseat']['after'] = [{k: c.get(k) for k in ('port', 'slot', 'present', 'out', 'terminator')}
                             for c in status.get('cards', [])]
    return reply


def g90_save(r, st: dict, limit: int = 6000, fmt: bool = False) -> None:
    """The card screen 00225AC0(1), driven by m = D_00810040 (never Circle or Triangle; START never):
    m[0x15] 1 the port choice 00226070 (m[1] = 2 drawn, port 1 found m[0x28], m[0x48] = 0): Cross;
    m[0x15] 2 the slot screen 00227300: m[1] = 4 m[2] = 0 (the card answers format word 0) the format prompt, only
    with `fmt` (scouts, --arg format=1): Cross, Yes, Cross, the game's Format (it fails in the fork: -2, FULL_RUN_PLAN 70);
    m[1] = 2 m[2] = 0 the cursor (m[0xA] = 0 = EX_DATA.00, presence m[0x6C] = 0):
    Cross; m[2] = 1 the confirmation: m[9] to 1 (Yes) by the d-pad, the direction read back from m[9], then Cross;
    m[2] = 2 the write, 3 the done message: wait. An error screen (m[1] = 4) or a failure (m[2] = 4) fails the beat.
    The pre-question (m[0x15] = 0 with m[0x19] set) comes only after a back-out, which this never presses.
    Ends when the end task leaves state 5."""
    f0 = r.rows[-1]['f']
    st['inputs'] = []
    st['yes_dir'] = None
    r.set_pad(0)
    with r.calm():
        while True:
            t = g90_task(r)
            if t[0] != 3 or t[1] != 5:
                break
            m = g90_card(r)
            f = r.rows[-1]['f'] - f0
            key = (m[0], m[0x15], m[1], m[2], m[9], m[0xA], m[0x48], m[0x19], bytes(m[0x6C:0x71]).hex(), m[3],
                   m[4], bytes(m[0x50:0x64]).hex(), m[0x20])
            _g90_mark(r, st, 'card', key)
            if f > limit:
                raise RuntimeError(f'the save did not finish: {key}')
            if m[0] != 1:
                r.step(1)
                continue
            if m[0x15] == 0 and m[0x19]:
                raise RuntimeError(f'the pre-question came (a back-out): {key}')
            if m[0x15] == 1 and m[1] == 2:
                if not m[0x28] or int.from_bytes(m[0x48:0x4C], 'little') != 0:
                    raise RuntimeError(f'port 1 not chosen: {key}')
                st['inputs'].append((f, 'CROSS', 'port 1'))
                _g90_edge(r, 'CROSS')
                continue
            if fmt and m[0x15] == 2 and m[1] == 4 and m[2] == 0:
                # error screen 0 (00226E90 -> 00227C60 / 00227DE0): the card answers format word 0, the save
                # mode's format prompt. m[3] 1 the prompt (m[4] 1 line 0xD: Cross; m[4] 2 line 0x1F: m[9] to 1 =
                # Yes by the d-pad, read back, then Cross), 2 formatting, 3 done (the save goes to slot 0), 4 failed.
                if m[3] == 4:
                    raise RuntimeError(f'the format failed: {key}')
                if m[3] == 1 and m[4] == 1:
                    st['inputs'].append((f, 'CROSS', 'format prompt'))
                    _g90_edge(r, 'CROSS')
                    continue
                if m[3] == 1 and m[4] == 2:
                    if m[9] == 1:
                        st['inputs'].append((f, 'CROSS', 'format yes'))
                        _g90_edge(r, 'CROSS')
                        continue
                    for d in ('LEFT', 'RIGHT'):
                        st['inputs'].append((f, d, 'format to yes'))
                        _g90_edge(r, d)
                        if g90_card(r)[9] == 1:
                            st['format_yes_dir'] = d
                            break
                    else:
                        raise RuntimeError(f'the format prompt m[9] did not reach 1: {key}')
                    continue
                r.step(1)
                continue
            if m[0x15] == 2 and m[1] == 4 or m[0x15] == 2 and m[1] == 2 and m[2] == 4:
                raise RuntimeError(f'a card error: {key}')
            if m[0x15] == 2 and m[1] == 2 and m[2] == 0:
                if m[0xA] != 0 or m[0x6C] != 0:
                    raise RuntimeError(f'slot 0 not chosen or not empty: {key}')
                st['inputs'].append((f, 'CROSS', 'slot 0'))
                _g90_edge(r, 'CROSS')
                continue
            if m[0x15] == 2 and m[1] == 2 and m[2] == 1:
                if m[9] == 1:
                    st['inputs'].append((f, 'CROSS', 'yes'))
                    _g90_edge(r, 'CROSS')
                    continue
                if st['yes_dir'] is None:
                    for d in ('LEFT', 'RIGHT'):
                        st['inputs'].append((f, d, 'to yes'))
                        _g90_edge(r, d)
                        if g90_card(r)[9] == 1:
                            st['yes_dir'] = d
                            break
                    else:
                        raise RuntimeError(f'm[9] did not reach 1: {key}')
                    continue
                st['inputs'].append((f, st['yes_dir'], 'to yes'))
                _g90_edge(r, st['yes_dir'])
                continue
            r.step(1)
    st['save_ticks'] = r.rows[-1]['f'] - f0
    st['task_after'] = g90_task(r)
    r.monitor.log('saved', ticks=st['save_ticks'], inputs=len(st['inputs']), yes=st['yes_dir'])


def g90_after(r, st: dict, observe: int = 0) -> None:
    """After the card screen: idle until the dispatcher leaves the end task (state 6's teardown sets +9 = 4), then
    `observe` more ticks with no input (scouts only: what follows is not read)."""
    f0 = r.rows[-1]['f']
    r.set_pad(0)
    with r.calm():
        while g90_task(r)[0] == 3:
            if r.rows[-1]['f'] - f0 > 2000:
                raise RuntimeError(f'the end task did not end: {g90_task(r)}')
            r.step(1)
        st['teardown_ticks'] = r.rows[-1]['f'] - f0
        for _ in range(observe):
            row = r.rows[-1]
            _g90_mark(r, st, 'task', g90_task(r))
            _g90_mark(r, st, 'after', (row['area'][:6], row['spad'][2:4], row['spad'][14:16], hex(row['m1F0']),
                                       row['ui'][:8]))
            r.step(1)


def g90_ending(r, res, args) -> None:
    """--arg 'stop=script|credits|save|after;from=script|credits|save;observe=N;idle=N;format=0|1;reseat=0|1;
    reseat_idle=N': the ending from g79's end (see g90_save; idle = ticks before the card check, format = take the
    format prompt; FULL_RUN_PLAN 70; reseat (default 1) = g90_reseat before the save, reseat_idle its idle ticks,
    default 120; FULL_RUN_PLAN 71)."""
    rc.use_sixteenth_sampler(r)
    opts = dict(kv.split('=', 1) for kv in (args.arg or '').split(';') if '=' in kv)
    stop = opts.get('stop', 'after')
    st: dict = {}
    res['st'] = st
    try:
        if res.get('skip_script') is None and opts.get('from', 'script') == 'script':
            g90_script(r, st)
        if stop == 'script':
            return
        if opts.get('from', 'script') in ('script', 'credits'):
            g90_credits(r, st)
        if stop == 'credits':
            return
        if int(opts.get('idle', 0)):
            # idle before the card check (GUIDED-70 tested whether the card's answer changes with time after a
            # state load: it does not, FULL_RUN_PLAN 70).
            r.set_pad(0)
            with r.calm():
                r.step(int(opts['idle']))
        if opts.get('reseat', '1') != '0':
            g90_reseat(r, st, idle=int(opts.get('reseat_idle', 120)))
        g90_save(r, st, fmt=opts.get('format', '0') == '1')
        if stop == 'save':
            return
        g90_after(r, st, int(opts.get('observe', 0)))
    finally:
        st.pop('_last', None)
        res['task_end'] = g90_task(r)
        m = g90_card(r)
        res['card_end'] = dict(m0=m[0], m15=m[0x15], m1=m[1], m2=m[2], m9=m[9], mA=m[0xA], pres=bytes(m[0x6C:0x71]).hex())


def g90_probe(r, res, args) -> None:
    """--arg N: N idle ticks (no input), logging the op0C handshake word D_00282224, the message machine
    D_002821B0 (mode, state), the task slot pointer 0x70003B6C and the slot 0x28A750 +8..+B, and the scene bytes."""
    rc.use_sixteenth_sampler(r)
    st: dict = {}
    res['st'] = st
    r.set_pad(0)
    with r.calm():
        for _ in range(int(args.arg or 400)):
            row = r.rows[-1]
            h = int.from_bytes(r.s.read(0x282224, 4)[:2], 'little')
            mm = r.s.read(0x2821B0, 8)
            _g90_mark(r, st, 'msg', (hex(h), mm[0], mm[4]))
            _g90_mark(r, st, 'taskp', (r.s.read(G90_TASKP, 4).hex(), r.s.read(0x28A758, 4).hex()))
            _g90_mark(r, st, 'scene', (row['spad'], hex(row['m1F0']), row['ui'][:8]))
            r.step(1)
    st.pop('_last', None)
