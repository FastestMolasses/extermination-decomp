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
