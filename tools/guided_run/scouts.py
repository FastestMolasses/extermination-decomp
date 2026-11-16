"""scouts.py - hidden scouting scripts of the guided run (FULL_RUN_PLAN 9 step 3).

Run by `record_guided_run.py scout NAME --state S --script FN`: FN(r, res, args)
gets a threats.GuidedRoute on a hidden session started from one of our own
states, and fills `res` with what it found. Scratch only: the output folder is
deleted once its findings are written into FULL_RUN_PLAN.md. Sources: our route
beats (route_capture), our code reads, and what these scouts measure ("new").
"""
from __future__ import annotations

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
