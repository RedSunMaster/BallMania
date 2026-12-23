"""Hey Presto's rules. HeyPresto open, play stopped:
    HP="HP_MODE='rules';HP_LAG=0"; (echo "$HP"; cat Tools/mp_test/hey_presto.py) > x.py; python Tools/mp_test/run.py x.py
Modes (windows): rules, zero, clock, camera, leave, look, still, wander, boost, back (2). trio, deal (3, briefly). seats (1). Extra seats stand in for players in deal and seats.
The swap itself is tested by Saved/new_games/hey-presto/opus-review/step0 with bSwapTestOnly on (offline/swap_mode.py).
Balls are put in place just before a swap, by the game's own owner move. Placed balls are fixtures, not natural play.
Results: Saved/new_games/hey-presto/tests/. Saves no asset, but class defaults changed for a test are put back and leave the game mode marked unsaved."""
import json, math, random, re, time, traceback
from pathlib import Path
MODE, LAG = globals().get('HP_MODE', 'rules'), globals().get('HP_LAG', 0)
G = u.GameplayStatics; HP = '/Game/BallMania/Minigames/HeyPresto/'
LEAD = .16 if MODE == 'trio' and LAG >= 100 else .11          # how long before the swap a ball is put in place: three windows with lag need longer
OUT = Path('G:/Documents/Projects/BallMania/Saved/new_games/hey-presto/tests'); OUT.mkdir(parents=True, exist_ok=True)
rec = dict(mode=MODE, lag=LAG, cases=[], failures=[], notes=[])
STILL = V(0, 0, 0); TRAP_LOW = V(560, 90, 1962)        # 1962 and falling: under EarlyZ at the swap


def fail(*a): rec['failures'].append([str(x)[:200] for x in a])
def check(ok, *a):
    if not ok: fail(*a)


class Game:
    """One play session: the host's controllers beside each one's copy on its own machine."""
    def pairs(s):
        own = {}
        for w in worlds():
            for k in range(G.get_num_local_player_controllers(w)):
                pc = G.get_player_controller(w, k); ps = gp(pc, 'player_state') if pc else None
                if ps: own[gp(ps, 'BallIndex')] = pc
        s.host = {}
        for k in range(16):
            pc = G.get_player_controller(srv(), k)
            if pc and gp(pc, 'player_state'): s.host[gp(gp(pc, 'player_state'), 'BallIndex')] = pc
        s.own = {k: own.get(k, pc) for k, pc in s.host.items()}; s.ids = sorted(s.host)
        s.stage = next(a for a in G.get_all_actors_of_class(srv(), u.Actor) if a.get_class().get_name() == 'BP_HP_Stage_C')
    def now(s): return gs().get_server_world_time_seconds()
    def points(s): return {k: gp(gp(pc, 'player_state'), 'Points') for k, pc in s.host.items()}
    def pos(s, k):
        p = s.host[k].get_controlled_pawn(); return p.get_actor_location() if p else None
    def gap(s, p): return s.stage.call_method('WaterGap', (p,))
    def marks(s, t): return [s.stage.call_method('MarkPos', (i, t)) for i in range(s.stage.call_method('MarkCount'))]
    def dark(s, t, n):
        """n places clear of every light at time t, of the water and of each other"""
        out = []
        for y in (300, 100, -100, 450, -250):
            for x in range(-800, 801, 200):
                p = V(x, y, 2027)
                if s.gap(p) > 200 and all(math.hypot(m.x-x, m.y-y) > 260 for m in s.marks(t)): out.append(p)
        random.Random(int(t)).shuffle(out); assert len(out) >= n, 'no dark places'
        return out[:n]
    def put(s, k, p, v=STILL):
        for pc in {s.host[k], s.own[k]}:
            if pc.get_controlled_pawn(): pc.call_method('HP_ApplyOwnerMove', (p, v, 0.0))
    def groups(s):
        by = {}
        for pc, g in zip(gp(gm(), 'Order'), gp(gm(), 'OrderGroup')): by.setdefault(g, []).append(gp(gp(pc, 'player_state'), 'BallIndex'))
        return list(by.values())


g = Game()


async def until(f, limit=10, what=''):
    end = time.monotonic()+limit
    while not f():
        if time.monotonic() > end: raise AssertionError('waited too long: '+what)
        await asyncio.sleep(.01)


async def begin(windows, extra=0):
    assert await start_pie(windows, 40); g.fence = asyncio.create_task(fence()); await asyncio.sleep(1.5)
    ws = [srv()]+[w for w in worlds() if w != srv()]          # four seats a machine at most
    for i in range(extra): G.create_player(ws[i % len(ws)], -1, True); await asyncio.sleep(.2)
    await until(lambda: len(gp(gs(), 'player_array')) == windows+extra, 10, 'all seats'); await asyncio.sleep(.5)
    set_lag(LAG, MODE not in ('look', 'camera'))
    await live(); await asyncio.sleep(.1); g.pairs(); assert len(g.ids) == windows+extra, (g.ids, windows+extra)


async def live():
    if gsv('Phase') != 1: gm().call_method('StartMatch'); await asyncio.sleep(.6)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    await until(lambda: gsv('Phase') == 1, 40, 'round start')


def ticking(): return u.SystemLibrary.is_timer_active(gm(), 'GateTick')


async def fence():
    """All session: how high balls go, and any that leave the play area"""
    rec['highest'] = 0; sunk = {}
    while worlds():
        try:
            for w in worlds():
                for p in chars(w, 'BP_HP_Ball'):
                    q = p.get_actor_location(); rec['highest'] = max(rec['highest'], round(q.z)); out = abs(q.x) > 1010 or q.y > 665 or q.y < -935
                    if q.z > 1835:
                        sunk.pop(p, None)
                        if out and len(rec['failures']) < 20: fail('ball outside', r1(q))
                    else:          # under the water: it is taken away when the host says so, half a round trip later on the others. More than 1.2 s is wrong
                        t = time.monotonic(); s0 = sunk.setdefault(p, t); k = 'host' if w == srv() else 'client'; d = rec.setdefault('sunk', {}); e = d.setdefault(k, [0, 9999, 0]); d[k] = [round(max(e[0], t-s0), 2), min(e[1], round(q.z)), e[2]+(s0 == t)]
                        if t-s0 > 1.2 and len(rec['failures']) < 20: fail('ball left under the water', k, r1(q), round(t-s0, 2)); sunk[p] = t+99
        except Exception: pass          # a map being left
        await asyncio.sleep(.05)


async def armed(last):
    """the next announced swap; its number and time"""
    await until(lambda: gp(gm(), 'GateId') > last and not gp(gm(), 'Resolved'), 15, 'next swap armed'); return gp(gm(), 'GateId'), gp(gm(), 'GateAt')


async def swap(name, last, plan, want, settle=2.6):
    """plan: {ball: (place, speed)}, the rest wait in the dark. want: points gained by each ball by `settle` s after the swap"""
    z, at = await armed(last)
    await until(lambda: g.now() >= at-1.2, 15, name); await until(lambda: all(g.pos(k) for k in g.ids), 1, name+': every ball back')
    dark = dict(zip(g.ids, g.dark(at, len(g.ids)))); before = g.points()
    for k in g.ids: g.put(k, dark[k])
    plan = plan(at) if callable(plan) else plan
    dealt, todo, seen = g.groups(), dict(plan), {}
    while todo:                                        # each just before its own machine's swap moment
        for k in [k for k in todo if gp(g.own[k], 'Clock') >= at-LEAD]: g.put(k, *todo.pop(k))
        await asyncio.sleep(.002)
    while g.now() < at+settle:
        if g.now() > at+.55 and 'pos' not in seen: seen['pos'] = {k: r1(g.pos(k)) if g.pos(k) else None for k in g.ids}
        await asyncio.sleep(.01)
    got = {k: v-before.get(k, 0) for k, v in g.points().items()}; want = {k: want.get(k, 0) for k in g.ids}
    row = dict(name=name, swap=z, got=got, want=want, groups=dealt, started={k: r1(plan[k][0] if k in plan else dark[k]) for k in g.ids}, at_half_second=seen.get('pos'), at_swap={k: (r1(gp(g.host[k], 'HP_SnapPos')), r1(gp(g.host[k], 'HP_SnapVel'))) for k in g.ids})
    late = [k for k in plan if near(row['at_swap'][k][0], r1(dark[k]), 60) and not near(r1(plan[k][0]), r1(dark[k]), 60)]
    if late: fail('INVALID, a long frame made the test place ball', late, 'after the swap:', name, '- run it again')
    rec['cases'].append(row); check(got == want, name, 'points', got, 'wanted', want); return z, row


def near(a, b, d): return a and b and math.hypot(a[0]-b[0], a[1]-b[1]) <= d


def edge(at, want=0):
    """110 from the front edge a tenth of a second before the swap, rolling at it, at the dark place nearest to x = want"""
    ok = [x for x in range(-340, 341, 20) if all(math.hypot(m.x-x, m.y+616) > 200 for m in g.marks(at))]
    x = min(ok, key=lambda x: abs(x-want)); return V(x, -540+650*(LEAD-.11), 2027), V(0, -740, 0)


async def rules():
    """Every scoring rule once, in one round of two players, then the ending and a second round."""
    await begin(2); a, b = g.ids
    lit = lambda k: lambda at: {k: (g.marks(at)[0]+V(0, 0, 27), STILL)}
    z, r = await swap('plain swap', 0, {}, {})
    check(near(r['at_half_second'][a], r['started'][b], 40) and near(r['at_half_second'][b], r['started'][a], 40), 'places not exchanged', r['at_half_second'], r['started'])
    z, r = await swap('spotlight pays the ball that was in it', z, lit(b), {b: 2})
    z, r = await swap('plunge: partner splashes, loses nothing', z, lambda at: {b: edge(at)}, {b: 2})
    # swaps are 6 s apart from here
    z, r = await swap('partner falls early: innocent ball stays put', z, {a: (TRAP_LOW, V(0, 0, -300))}, {a: -min(1, g.points()[a])})
    check(near(r['at_half_second'][b], r['started'][b], 40), 'the innocent ball moved', r['at_half_second'], r['started'])
    z, r = await swap('partner falls early: a real plunge still pays, and is stopped', z, lambda at: {a: (TRAP_LOW, V(0, 0, -300)), b: edge(at, 200)}, {a: -min(1, g.points()[a]), b: 2})
    check(r['at_half_second'][b] and r['at_half_second'][b][2] > 2010 and g.gap(V(*r['at_half_second'][b])) > 60, 'the plunging ball was not saved', r['at_half_second'])
    z, r = await swap('both plunge: both splash', z, lambda at: {a: edge(at, -300), b: edge(at, 300)}, {a: 2, b: 2})
    # by yourself: outside the two seconds of credit, before the next swap
    z, at = await armed(z); await until(lambda: g.now() > at+2.15 and all(g.pos(k) for k in g.ids), 9, 'after the credit'); p0 = g.points()
    if gp(gm(), 'GateId') == z or gp(gm(), 'GateAt') > g.now()+1.2:
        for k in (a, b): g.put(k, V(560 if k == a else -560, 90, 2000), V(0, 0, -400))
        await asyncio.sleep(.9); p1 = g.points(); want = {k: -min(1, v) for k, v in p0.items()}
        got = {k: p1[k]-p0[k] for k in p0}; rec['cases'].append(dict(name='falling in alone costs 1', got=got, want=want)); check(got == want, 'falling alone', got, want)
        t0 = g.now(); await until(lambda: all(g.pos(k) for k in g.ids), 4, 'returns'); spots = [x.get_actor_location() for x in G.get_all_actors_with_tag(srv(), 'HPReturn')]
        where = [r1(g.pos(k)) for k in g.ids]; rec['notes'].append(['returned after', round(g.now()-t0+.9, 2), where])
        check(all(min(math.hypot(q[0]-p.x, q[1]-p.y) for p in spots) < 60 for q in where), 'not at a return spot', where); check(not near(*where, 60), 'both came back to one spot')
    else: fail('falling alone not run: no time before the next swap')
    check(min(g.points().values()) >= 0, 'score below zero')
    await until(lambda: gsv('Phase') == 2, 40, 'results'); await asyncio.sleep(.6)
    check(not gp(gm(), 'bLive') and not ticking(), 'the timer still runs after the round'); check(all(g.pos(k) and g.pos(k).z > 1950 for k in g.ids), 'a ball left in the water at the end')
    for w in worlds():
        rows = sorted((gp(p, 'Points'), gp(p, 'Placement'), str(gp(p, 'ResultText'))) for p in gp(gs(w), 'player_array')); rec['notes'].append(['results', rows])
        for x in rows: check(x[1] == 1+sum(y[0] > x[0] for y in rows), 'finishing order', rows); check(str(x[0]) in x[2], 'result text', x)
    # second round, in the same map: scores, credit and announcements start clean
    last = gp(gm(), 'GateId'); gm().call_method('NewRound'); await asyncio.sleep(.5); await live(); g.pairs()
    check(set(g.points().values()) == {0}, 'scores carried over', g.points()); check(gp(gm(), 'GateId') > last, 'swap numbers went back')
    await swap('second round: first swap works', last, lambda at: {b: (g.marks(at)[0]+V(0, 0, 27), STILL)}, {b: 2})


async def zero():
    """Falling with no points, and a tie. Two players."""
    await begin(2); a, b = g.ids; z, r = await swap('fell early with no points: stays at 0', 0, {a: (TRAP_LOW, V(0, 0, -300))}, {})
    gm().call_method('FinishMinigame'); await asyncio.sleep(.5)
    check([gp(p, 'Placement') for p in gp(gs(), 'player_array')] == [1, 1], 'a tie does not share first place')
    await until(lambda: gsv('RollOffState') in (2, 3, 5), 10, 'dice roll-off'); rec['notes'].append('tie went to the dice')


async def trio():
    """Three players: each takes the next one's place, a plunge drops the one who gets the plunger's place, an early fall leaves a pair."""
    await begin(3); z, r = await swap('trio goes round', 0, {}, {})
    def ring(): o = r['groups'][0]; return {o[i]: o[(i+1) % 3] for i in range(3)}         # who: whose place they take
    check(len(r['groups']) == 1 and len(r['groups'][0]) == 3, 'not one trio', r['groups'])
    for who, frm in ring().items(): check(near(r['at_half_second'][who], r['started'][frm], 45), 'trio place', who, frm, r['at_half_second'], r['started'])
    await armed(z); x = g.groups()[0][1]; z, r = await swap('trio: plunger is paid once', z, lambda at: {x: edge(at)}, {x: 2})
    await armed(z); o = g.groups()[0]; z, r = await swap('trio: one falls early, the other two swap', z, {o[0]: (TRAP_LOW, V(0, 0, -300))}, {o[0]: -min(1, g.points()[o[0]])})
    check(near(r['at_half_second'][o[1]], r['started'][o[2]], 45) and near(r['at_half_second'][o[2]], r['started'][o[1]], 45), 'the other two did not swap', r['at_half_second'], r['started'])


async def deal():
    """Group sizes for 1 to 12, then real deals with 12 and 11 players: nobody left out, nobody twice, partners change."""
    await begin(3, 9); m = gm(); await armed(0)
    seen, deals = set(), []
    while len(deals) < 5:
        z = gp(m, 'GateId')
        if z not in seen:
            seen.add(z); gr = g.groups(); deals.append((round(gp(m, 'ZapTime')), gr)); flat = sorted(x for q in gr for x in q)
            check(flat == g.ids and all(len(q) == 2 for q in gr), '12 players', gr)
        await asyncio.sleep(.05)
        if gsv('Phase') != 1: break
    pairs = [{frozenset(q) for q in d[1]} for d in deals]; rec['notes'].append(['deals', deals])
    check(len(pairs) > 3 and pairs[0] == pairs[1], 'partners should last two swaps'); check(len(pairs) > 3 and not pairs[1] & pairs[2], 'partners repeated', pairs[1:3])
    check(g.stage.call_method('MarkCount') == 4, 'spotlights for 12', g.stage.call_method('MarkCount'))
    m.call_method('CancelArm'); keep = list(gp(m, 'OrderGroup'))
    for n in range(1, 13):
        m.call_method('MakeGroups', (n,)); q = list(gp(m, 'OrderGroup')); size = [q.count(i) for i in sorted(set(q))]
        check(size == ([] if n < 2 else [3]*(n % 2)+[2]*((n-3*(n % 2))//2)), 'groups', n, size)


async def seats():
    """A player joins during a countdown and another leaves in the next. One window; the extra players are seats on the host."""
    await begin(1, 2); z, at = await armed(0); await until(lambda: g.now() > at-3, 12)
    new = G.create_player(srv(), -1, True); await asyncio.sleep(.8); old = set(g.ids); g.pairs(); joined = (set(g.ids)-old).pop() if set(g.ids)-old else None
    check(joined is not None and g.pos(joined), 'joiner has no ball'); check(all(joined not in q for q in g.groups()), 'joiner dealt into a swap already announced')
    check(gp(g.own[joined], 'ZapId') == z, 'joiner not told of the coming swap')
    await until(lambda: gp(gm(), 'GateId') > z and not gp(gm(), 'Resolved'), 12); gr = g.groups(); rec['notes'].append(['after joining', gr])
    z = gp(gm(), 'GateId')
    if joined not in [x for q in gr for x in q]: rec['notes'].append('joiner still waiting one more swap (partners last two)'); await until(lambda: gp(gm(), 'GateId') > z and not gp(gm(), 'Resolved'), 12); gr = g.groups(); z = gp(gm(), 'GateId')
    check(sorted(x for q in gr for x in q) == g.ids, 'joiner never dealt in', gr)
    at = gp(gm(), 'GateAt'); await until(lambda: g.now() > at-1, 12); G.remove_player(new, True); await until(lambda: gp(gm(), 'GateId') > z and not gp(gm(), 'Resolved'), 12)
    g.pairs(); gr = g.groups(); rec['notes'].append(['after leaving', gr]); check(joined not in [x for q in gr for x in q] and sorted(x for q in gr for x in q) == g.ids, 'leaver still dealt, or somebody left out', gr)


async def clock():
    """The dev menu's clock skip: swaps follow the clock on both machines."""
    await begin(2); await armed(0); t = next(c for c in gm().get_components_by_class(u.ActorComponent) if 'BP_MGModule_Timer' in c.get_class().get_name())
    for _ in range(20): t.call_method('ClockStep')
    await asyncio.sleep(1.6); left = gsv('TimeLeft'); z, at = await armed(0); times = list(gp(gm(), 'ZapTimes')); shown = 60-left; due = min(x for x in times if x > shown+1)
    real = at-g.now(); rec['notes'].append(['clock', left, 'next swap in', round(real, 2), 'wanted about', due-shown]); check(abs(real-(due-shown)) < 1.6, 'swap time after a clock skip', real, due-shown)
    await until(lambda: g.now() > at+1, 15); check(all(gp(g.own[k], 'SentId') == z for k in g.ids), 'a machine missed the swap after the skip')


async def camera():
    """Turning the mouse or stick does nothing: same picture, and up is still up the stage."""
    await begin(2)
    for w in worlds():
        pc = G.get_player_controller(w, 0); p = pc.get_controlled_pawn(); cam = pc.player_camera_manager; a = (cam.get_camera_location(), cam.get_camera_rotation()); worst = 0
        k = next(i for i in g.ids if g.own[i] == pc); g.put(k, V(-200, 0, 2027)); await asyncio.sleep(.3); y0 = p.get_actor_location(); job = kick(w, ['W'], .5)
        for _ in range(60):
            p.add_controller_yaw_input(8.0); p.add_controller_pitch_input(3.0); await asyncio.sleep(.008); b = (cam.get_camera_location(), cam.get_camera_rotation())
            worst = max(worst, (b[0]-a[0]).length(), abs(b[1].yaw-a[1].yaw), abs(b[1].pitch-a[1].pitch))
        await job; y1 = p.get_actor_location(); rec['notes'].append(['camera moved', round(worst, 2), 'ball moved', r1(y1-y0)])
        check(worst < .5, 'the player can turn the camera', worst); check(y1.y-y0.y > 40 and abs(y1.x-y0.x) < 30, 'up is not up the stage', r1(y0), r1(y1))


async def leave():
    """The match leaves the map at five moments, by the game's own command. No script errors, and the next map works."""
    LOBBY, HERE = '/Game/BallMania/Lobby/Lobby', HP+'HeyPresto'; count = lambda: sum('Blueprint Runtime Error' in l or 'Accessed None' in l for l in logged().splitlines())
    async def go(tag, where):
        old, name, n, phase = gm(), where.rsplit('/', 1)[1], count(), gsv('Phase'); u.SystemLibrary.execute_console_command(srv(), 'servertravel '+where)
        def there():
            try: return len(worlds()) == 2 and gm() != old and all(name in w.get_name() and mypawn(w) for w in worlds())
            except Exception: return False
        await until(there, 60, 'travel '+tag); await asyncio.sleep(1.5); e = count()-n; rec['cases'].append(dict(name='leave: '+tag, phase=phase, errors=e)); check(not e, 'errors on leaving', tag, e)
    async def play(): await live(); await asyncio.sleep(.1); g.pairs()
    assert await start_pie(2, 40); g.fence = asyncio.create_task(fence()); await asyncio.sleep(2); set_lag(LAG, MODE not in ('look', 'camera'))
    await go('before the round, to the lobby', LOBBY); await go('back', HERE); await play(); await armed(0); await asyncio.sleep(2)
    await go('mid-round, to the same map', HERE); await play(); z, r = await swap('first swap after leaving', 0, {}, {}); a, b = g.ids
    check(near(r['at_half_second'][a], r['started'][b], 40) and near(r['at_half_second'][b], r['started'][a], 40), 'no swap after coming straight back', r['at_half_second'], r['started'])
    z, at = await armed(z); await until(lambda: g.now() > at+.1, 15); await go('in the puff, to the lobby', LOBBY); await go('back', HERE); await play(); z, at = await armed(0)
    g.put(g.ids[1], V(560, 90, 2000), V(0, 0, -400)); await until(lambda: g.pos(g.ids[1]) is None, 4, 'the fall'); await go('a ball waiting to come back, to the lobby', LOBBY); await go('back', HERE); await play(); await armed(0)
    gm().call_method('FinishMinigame'); await until(lambda: gsv('Phase') == 2, 5); await asyncio.sleep(1.5); check(not ticking(), 'the timer runs on in the results'); await go('results, to the lobby', LOBBY)


async def look():
    """Pictures of both windows round two swaps, for the HUD, lights, lines, puff and splash. Saved/MpTest/hp-look-*.png"""
    await begin(2); a, b = g.ids; z = 0
    for n in range(2):
        z, at = await armed(z); await until(lambda: g.now() > at-2.4, 15); todo = [(-2.4, 'three'), (-.6, 'one'), (.15, 'puff'), (.75, 'after'), (1.1, 'later')]
        d = g.dark(at, 2); g.put(a, d[0])
        if n == 0: g.put(b, g.marks(at)[0]+V(0, 0, 27))
        for t, what in todo:
            if n and what == 'puff':
                await until(lambda: g.now() >= at-.11, 5); g.put(b, *edge(at))
            await until(lambda: g.now() >= at+t, 5)
            for i, w in enumerate(worlds()): rec['notes'].append([round(g.now()-at, 2), await shot(w, f'hp-look-{LAG}-{n}-{what}-{i}', 1280)])


async def pilot(k, style):
    """A stand-in player on ball k. 'plunge' waits by the front, rolls at the water just before the swap and drives to safety after it."""
    pc = g.own[k]; w = pc.get_world(); rng = random.Random(k); d = (0, 0); nextturn = 0
    while worlds() and gsv('Phase') == 1:
        p = pc.get_controlled_pawn(); t = g.now()
        if p:
            q = p.get_actor_location(); left = gp(pc, 'ZapAt')-gp(pc, 'Clock'); boost = False
            if style == 'back': d = (-q.x/400, (480-q.y)/100)
            elif style in ('wander', 'boost'):
                if t > nextturn: ang = rng.uniform(0, 6.28); d = (math.cos(ang), math.sin(ang)); nextturn = t+rng.uniform(.4, 1.2)
                boost = style == 'boost'
            elif style == 'plunge':
                v = p.get_velocity(); gap = g.gap(q)
                if gp(pc, 'ZapId') <= gp(pc, 'SentId') or left > 1.15: tx = 0 if abs(q.x) < 350 else q.x*.3; d = ((tx-q.x)/150-v.x/500, (-60-q.y)/150-v.y/500)
                else: d = (0, -1) if gap-abs(v.y)*max(0, left) > 25 else (0, 1)
            n = math.hypot(*d)
            if style != 'still' and n > .05: p.add_movement_input(V(d[0]/max(1, n), d[1]/max(1, n), 0), 1.0, False)
            if boost: pc.call_method('TryBoost')
        await asyncio.sleep(0)


async def lazy(style, rounds=2):
    """A lazy ball against one that plunges. The lazy one must not win. Both also show how often a round changes hands."""
    await begin(2); a, b = g.ids
    for n in range(rounds):
        if n: gm().call_method('NewRound'); await asyncio.sleep(.5); await live(); g.pairs()
        me, other = (b, a) if n % 2 == 0 else (a, b); line = []; jobs = [asyncio.create_task(pilot(me, style)), asyncio.create_task(pilot(other, 'plunge'))]
        while gsv('Phase') == 1:
            line.append((round(g.now(), 1), g.points())); await asyncio.sleep(.25)
        for j in jobs: await j
        p = line[-1][1]; lead = [max(x, key=x.get) for _, x in line if len(set(x.values())) > 1]
        rec['cases'].append(dict(name=style, round=n, lazy=p[me], active=p[other], lead_changes=sum(x != y for x, y in zip(lead, lead[1:])))); check(p[me] < p[other], style, 'did as well as an active ball', p[me], p[other])
        await until(lambda: gsv('Phase') == 2, 5)


def logged():
    for p in (Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Logs').glob('BallMania*.log'):
        with p.open('rb') as f:
            f.seek(max(0, p.stat().st_size-6_000_000)); d = f.read().decode('utf8', 'ignore')
            if MARK in d: return d.split(MARK, 1)[1]
    return ''


MARK = f'HPRULES{time.time()}'


async def main():
    assert not worlds() and u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name() == HP+'HeyPresto.HeyPresto', 'open HeyPresto first'
    st = u.get_default_object(u.LevelEditorPlaySettings); keep = {k: gp(st, k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process', 'new_window_width', 'new_window_height')}
    cdo = u.get_default_object(u.load_asset(HP+'BP_MG_HeyPresto_GM').generated_class()); tune = {'bFunLog': True, 'bSwapTestOnly': False}; old = {k: gp(cdo, k) for k in tune}
    u.log_warning(MARK)
    try:
        for k, v in tune.items(): cdo.set_editor_property(k, v)
        st.set_editor_property('new_window_width', 960); st.set_editor_property('new_window_height', 540)
        jobs = dict(rules=rules, zero=zero, trio=trio, deal=deal, seats=seats, clock=clock, look=look, camera=camera, leave=leave)
        await (jobs[MODE]() if MODE in jobs else lazy(MODE))
    except Exception: fail('script', traceback.format_exc()[-700:])
    finally:
        if worlds():
            u.SystemLibrary.execute_console_command(srv(), 'p.NetShowCorrections 0'); stop_pie()
            while worlds(): await asyncio.sleep(.2)
        for k, v in keep.items(): st.set_editor_property(k, v)
        for k, v in old.items(): cdo.set_editor_property(k, v)
    await asyncio.sleep(1); text = logged()
    check(text, 'log not found: script errors not checked')
    errs = [l[-330:] for l in text.splitlines() if 'Blueprint Runtime Error' in l or 'Accessed None' in l or 'LogScript: Error' in l]
    check(not errs, 'log errors', len(errs), errs[:2]); rec['news'] = [m.group(0) for m in re.finditer(r'FUN\|[0-9.]+\|hp\d\|[^|\r\n]*\|[^\r\n]*', text)]
    rec['corrections'] = text.count('Server: Error for'); rec['passed'] = not rec['failures']
    (OUT/f'{MODE}-{LAG}.json').write_text(json.dumps(rec, indent=1, default=str))
    return json.dumps(rec, default=str)[:7000]

await main()
