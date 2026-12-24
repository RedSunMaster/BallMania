"""Hey Presto, musical chairs with spotlights. HeyPresto open, play stopped, nothing unsaved:
    (echo "HP_MODE='rules';HP_LAG=0"; cat Tools/mp_test/hey_presto_lights.py) > x.py; python Tools/mp_test/run.py x.py
Modes (windows): rules (3: whole game played by bots, then a second one), duel (2: a straight fight), fight (2: first in holds, knocked out, set is final, no boost when set),
  crowd (1 and 11 extra seats: 12 balls), idle (3: nobody moves), wet (2: both in the water at the stop), leave (3 seats: one leaves in the fight, one joins late), travel (2: leaving the map in every step), look (3: pictures),
  back (3: a set ball that is lost comes back in its own light), share (3: three games, host against clients, added to tests/share-<lag>.json: run it six times at each lag).
Run rules, duel, fight, back and share at HP_LAG 0 and 150 (one way). Balls are driven with ordinary movement input on their own machine; nothing is ever put in place (back takes a ball away on the host).
Every mode reports 'sides': how often a host's and a client's ball went out against its fair share, who was in a light first, and how much later than on its own screen the host counted a ball as in.
Results: Saved/playtest24/hey-presto/tests/<mode>-<lag>.json. Saves no asset."""
import json, math, random, re, time, traceback
from pathlib import Path
MODE, LAG = globals().get('HP_MODE', 'rules'), globals().get('HP_LAG', 0)
G = u.GameplayStatics; HP = '/Game/BallMania/Minigames/HeyPresto/'
OUT = Path('G:/Documents/Projects/BallMania/Saved/playtest24/hey-presto/tests'); OUT.mkdir(parents=True, exist_ok=True)
rec = dict(mode=MODE, lag=LAG, rounds=[], failures=[], notes=[], worst={}); MARK = f'HPLIGHTS{time.time()}'


def fail(*a):
    if len(rec['failures']) < 25: rec['failures'].append([str(x)[:220] for x in a])
def check(ok, *a):
    if not ok: fail(*a)
def worst(k, v, note=None):
    if v > rec['worst'].get(k, [-1])[0]: rec['worst'][k] = [round(v, 3), note]
async def until(f, limit, what):
    end = time.monotonic()+limit
    while True:
        try:
            if f(): return
        except Exception: pass
        assert time.monotonic() < end, 'waited too long: '+what
        await asyncio.sleep(.01)


now = lambda: gs().get_server_world_time_seconds()
ball_no = lambda pc: gp(gp(pc, 'player_state'), 'BallIndex')
stage = lambda w: next(a for a in G.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name() == 'BP_HP_Stage_C')
flat = lambda a, b: math.hypot(a.x-b.x, a.y-b.y)


class Seat:
    """one player: its controller on its own machine and on the host"""
    def __init__(s, w, pc): s.w, s.pc, s.no = w, pc, ball_no(pc); s.home = V(0, 0, 0); s.skill = 1; s.next = 0; s.mode = 'play'; s.light = -1; s.entered = None
    def pawn(s): return s.pc.get_controlled_pawn()
    def host(s): return next((pc for pc in (G.get_player_controller(srv(), k) for k in range(16)) if pc and gp(pc, 'player_state') and ball_no(pc) == s.no), None)


def seats():
    out = {}
    for w in worlds():
        for k in range(G.get_num_local_player_controllers(w)):
            pc = G.get_player_controller(w, k)
            if pc and gp(pc, 'player_state'): out[ball_no(pc)] = Seat(w, pc)
    return out


def drive(s, st):
    """one frame of a simple player, from what its own machine shows"""
    p = s.pawn()
    if not p or s.mode == 'still': return
    g = gs(s.w); at, v = p.get_actor_location(), p.get_velocity(); goal = None
    if gp(s.pc, 'MyLight') >= 0: return                                   # the game rolls it home itself
    if s.mode == 'home': goal = s.home
    elif gp(st, 'Now') >= gp(g, 'StopAt')+.25 and len(gp(g, 'Stops')) and gp(g, 'Step') == 2:
        free = [(i, q) for i, q in enumerate(gp(g, 'Stops')) if gp(g, 'SetBy')[i] < 0]
        if free:
            hold = gp(g, 'Holder'); i, q = min(free, key=lambda x: flat(at, x[1])+(400 if hold[x[0]] not in (-1, s.no) else 0)); goal = q
            foe = next((b for b in chars(s.w, 'BP_HP_Ball') if gp(b, 'ColorIndex') == hold[i] != s.no), None) if hold[i] not in (-1, s.no) else None
            if foe:
                goal = foe.get_actor_location()
                if flat(at, goal) < 420 and time.monotonic() > s.next: s.next = time.monotonic()+2.7; d = goal-at; p.add_movement_input(V(d.x, d.y, 0).normal(), 1, False); s.pc.call_method('TryBoost'); return
    else:
        if flat(at, s.home) < 90: s.home = V(random.uniform(-500, 500), random.uniform(-150, 450), 2027)
        goal = s.home
    if goal is None: return
    d = V((goal.x-at.x)/90-v.x/260, (goal.y-at.y)/90-v.y/260, 0)
    gap = st.call_method('WaterGap', (at+v*.3,))
    if gap < 60: d += V(-at.x/900, .9, 0) if at.y < -350 else V(.8 if (abs(at.x) > 560) == (at.x > 0) else -.8, 0, 0)          # away from the pit or round the trapdoor
    if d.length() > .02: p.add_movement_input(d.normal()*min(1, d.length()), 1, False)


class Watch:
    """every frame, on every machine: the rules, the lights, the clock, and how balls move"""
    def __init__(s): s.last = {}; s.round = 0; s.set_at = {}; s.seen_out = set(); s.alive0 = None; s.stops = {}; s.drawn = {}; s.kind = {}; s.first = {}
    def tick(s, players, stages):
        g = gs(); step, n = gp(g, 'Step'), gp(g, 'RoundNo'); t = now()
        for no, p in players.items(): s.kind[no] = 'host' if p.w == srv() else 'client'
        s.arrivals(players, stages, g, step)
        alive = [gp(p, 'BallIndex') for p in gp(g, 'player_array') if gp(p, 'isPlayerAlive')]
        if n != s.round and gsv('Phase') == 1:
            if s.round: rec['rounds'][-1].update(alive_after=sorted(alive), length=round(t-rec['rounds'][-1]['began'], 2)); check(len(alive) == len(rec['rounds'][-1]['alive'])-1, 'not one out in a round', rec['rounds'][-1])
            s.round = n; s.set_at = {}; s.first = {}; rec['rounds'].append(dict(no=n, began=round(t, 2), alive=sorted(alive), lights=gp(g, 'LightCount'), radius=round(gp(g, 'LightR')))); check(gp(g, 'LightCount') == max(1, len(alive)-1), 'wrong number of lights', gp(g, 'LightCount'), alive)
        taken = [q for q in gp(g, 'SetBy') if q >= 0]; check(len(set(taken)) == len(taken), 'one ball in two lights', taken)
        for q in taken: s.set_at.setdefault(q, t)
        if step == 3 and rec['rounds'] and 'out' not in rec['rounds'][-1]: rec['rounds'][-1].update(out=gp(g, 'OutBall'), grab=round(t-gp(g, 'StopAt'), 2), set=dict(s.set_at)); check(gp(g, 'OutBall') not in taken, 'a set ball is out', gp(g, 'OutBall'), taken); rec['rounds'][-1].update(kinds={str(q): s.kind.get(q, 'host') for q in rec['rounds'][-1]['alive']}, first=dict(s.first))
        for w in worlds():
            c, st = gs(w), stages[w]; k = 'host' if w == srv() else 'client'
            if gp(c, 'Phase') == 1 and gp(c, 'RoundNo') == n and n and t-rec['rounds'][-1]['began'] > .6: worst('clock error s, '+k, abs(gp(st, 'Now')-t), n)
            if gp(c, 'RoundNo') == n and len(gp(c, 'Stops')) and len(gp(c, 'Stops')) == len(gp(g, 'Stops')) and step in (2, 3):
                for a, b in zip(gp(c, 'Stops'), gp(g, 'Stops')): check(flat(a, b) < .1, 'stops differ between machines')
                if t > gp(g, 'StopAt')+.35:
                    for i, q in enumerate(gp(g, 'Stops')): worst('light drawn off its stop cm, '+k, flat(gp(st, 'ShownAt')[i], q), n)
            if gp(c, 'Step') == 1:                    # flying: no light may jump on any screen
                for i in range(gp(c, 'LightCount')):
                    q = gp(st, 'ShownAt')[i]; b = s.drawn.get((w, i)); T = gp(st, 'Now')          # that machine's own game clock: wall time between two looks says nothing about how far a frame moved
                    if b and b[2] == n and .004 < T-b[1] < .1: worst('light speed on screen m/s, '+('gliding to its next flight, ' if b[1] < gp(c, 'SweepAt')+.6 else 'coming to its stop, ' if gp(c, 'StopAt') and T > gp(c, 'StopAt')-.75 else '')+k, flat(q, b[0])/(T-b[1])/100, n)
                    s.drawn[(w, i)] = (V(q.x, q.y, 0), T, n)
            for p in chars(w, 'BP_HP_Ball'):          # a ball moves as fast as its own speed says: anything more is a jump
                q, v, T = p.get_actor_location(), p.get_velocity(), G.get_time_seconds(w); b = s.last.get(p); no = gp(p, 'ColorIndex')
                if b and T-b[1] < .08 and gsv('Phase') == 1:
                    j = flat(q, b[0])-max(b[2], math.hypot(v.x, v.y), 200)*(T-b[1])*1.6
                    if j > 0: worst('ball jump cm, '+k+(', own ball' if p == mypawn(w) else ', another ball'), j, (n, step, no))
                s.last[p] = (q, T, math.hypot(v.x, v.y))
                if no in s.set_at and step == 2 and t > s.set_at[no]+.8+2*LAG/1000 and q.z > 1990: i = list(gp(g, 'SetBy')).index(no) if no in gp(g, 'SetBy') else -1; worst('set ball off its light cm, '+k, flat(q, gp(g, 'Stops')[i]) if i >= 0 else 0, n)


    def arrivals(s, players, stages, g, step):
        """host against client: when a ball rolls into a light on its own screen, and when the host counts it as in"""
        if step != 2:
            for p in players.values(): p.light, p.entered = -1, None
            return
        for i, q in enumerate(gp(g, 'Holder')):
            if q >= 0: s.first.setdefault(i, q)
        for no, p in players.items():
            own, ball, h = gs(p.w), p.pawn(), p.host()
            if not ball or not h or not len(gp(own, 'Stops')) or gp(stages[p.w], 'Now') < gp(own, 'StopAt'): p.light, p.entered = -1, None; continue
            at = ball.get_actor_location(); i = next((k for k, q in enumerate(gp(own, 'Stops')) if flat(at, q) <= gp(own, 'LightR') and at.z < 2085), -1)
            if i != p.light: p.light = i; p.entered = (i, max(gp(stages[p.w], 'Now'), gp(own, 'StopAt'))) if i >= 0 else None
            if p.entered and gp(h, 'InLight') == i and gp(h, 'InSince') >= p.entered[1]-.1: rec.setdefault('arrivals', []).append([s.kind[no], round((gp(h, 'InSince')-p.entered[1])*1000)]); p.entered = None


def sides(rounds, arrivals):
    """one line for each side: rounds played, times out against its fair share (one in as many as were left), lights it was first in, and how late the host counted it"""
    out = {}
    for k in ('host', 'client'):
        rs = [x for x in rounds if x.get('out', -1) >= 0 and 'kinds' in x]; mine = [sum(v == k for v in x['kinds'].values())/len(x['kinds']) for x in rs]
        a = sorted(x[1] for x in arrivals if x[0] == k); firsts = [(x['kinds'].get(str(q)), m) for x, m in zip(rs, mine) for q in x['first'].values()]
        out[k] = dict(rounds=len(rs), out=sum(x['kinds'].get(str(x['out'])) == k for x in rs), fair_share=round(sum(mine), 1), chance_spread=round(sum(m*(1-m) for m in mine)**.5, 1), first_in_a_light=sum(f == k for f, _ in firsts), fair_first=round(sum(m for _, m in firsts), 1),
                      counted_late_ms=dict(times=len(a), middle=a[len(a)//2], mean=round(sum(a)/len(a)), worst=a[-1]) if a else None)
    return out


async def begin(windows, extra=0):
    assert await start_pie(windows, 40); await asyncio.sleep(1.5)
    for i in range(extra): G.create_player(srv(), -1, True); await asyncio.sleep(.15)
    await until(lambda: len(gsv('player_array')) == windows+extra, 12, 'all seats'); await asyncio.sleep(.4); set_lag(LAG, MODE != 'look'); await asyncio.sleep(1+LAG/100); await live()
async def live():
    if gsv('Phase') != 1: gm().call_method('StartMatch'); await asyncio.sleep(.6)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    await until(lambda: gsv('Phase') == 1, 40, 'round start')


async def play(stop=lambda: False, limit=260, w=None, ps=None):
    ps = ps or seats(); st = {x: stage(x) for x in worlds()}; w = w or Watch(); end = time.monotonic()+limit
    while gsv('Phase') == 1 and not stop():
        assert time.monotonic() < end, ('the game never ended', gsv('Step'), gsv('RoundNo'))
        for s in ps.values():
            try: drive(s, st[s.w])
            except AttributeError: pass               # its ball went this very frame
        w.tick(ps, st); await asyncio.sleep(0)
    return ps, w


def places(n):
    await_ = [sorted((gp(p, 'Placement'), gp(p, 'BallIndex'), str(gp(p, 'ResultText'))) for p in gp(gs(w), 'player_array')) for w in worlds()]; rec['notes'].append(['places', await_[0]])
    check(all(x == await_[0] for x in await_), 'windows disagree on the places', await_); check([x[0] for x in await_[0]] == list(range(1, n+1)), 'places are not 1 to n', await_[0])
def limits():
    for k, top in {'clock error s, host': .02, 'clock error s, client': .15, 'light drawn off its stop cm, host': 2, 'light drawn off its stop cm, client': 2, 'light speed on screen m/s, host': 22, 'light speed on screen m/s, client': 22, 'light speed on screen m/s, coming to its stop, host': 60, 'light speed on screen m/s, coming to its stop, client': 60,
                   'ball jump cm, host, own ball': 40, 'ball jump cm, client, own ball': 40, 'set ball off its light cm, host': 60, 'set ball off its light cm, client': 60}.items():
        if k in rec['worst']: check(rec['worst'][k][0] <= top, 'over its limit', k, rec['worst'][k], 'limit', top)


async def rules(windows=3, again=True, extra=0):
    await begin(windows, extra); n = windows+extra; t = now(); await play(); rec['notes'].append(['game length', round(now()-t, 1)]); await asyncio.sleep(1.2+LAG/500); places(n); limits()
    check(not u.SystemLibrary.is_timer_active(gm(), 'JudgeTick'), 'the timer runs on in the results')
    if again:
        gm().call_method('NewRound'); await asyncio.sleep(.6); check(gsv('RoundNo') == 0 and gsv('Step') == 0, 'the second game starts dirty', gsv('RoundNo'), gsv('Step')); first = len(rec['rounds']); await live(); await play(); await asyncio.sleep(1.2+LAG/500); places(n); limits()
        check(rec['rounds'][first]['no'] == 1 and len(rec['rounds'][first]['alive']) == n, 'second game: not everyone is back', rec['rounds'][first])


async def fight():
    """a walks into the light and holds; b knocks it out; then b fills its ring, is set, and can't be moved or boost"""
    await begin(2); ps = seats(); a, b = [ps[k] for k in sorted(ps)]; a.mode = b.mode = 'home'; st = {x: stage(x) for x in worlds()}; w = Watch(); seen = dict(holders=[], a_ring=0, shared=False)
    a.home, b.home = V(-150, 300, 2027), V(150, 300, 2027)
    def frame():
        for s in (a, b): drive(s, st[s.w])
        w.tick(ps, st); h = gp(gs(), 'Holder')
        if h and (not seen['holders'] or seen['holders'][-1] != h[0]): seen['holders'].append(h[0])
        if h and h[0] == a.no and 0 < gp(gs(), 'RingRate')[a.no] < 1: seen['shared'] = True
    async def go(f, limit, what):
        end = time.monotonic()+limit
        while not f(): assert time.monotonic() < end, what; frame(); await asyncio.sleep(0)
    await go(lambda: len(gsv('Stops')) == 1 and gsv('Step') == 2, 9, 'the stop'); L = gsv('Stops')[0]
    b.home = L+V(-330 if L.x > 0 else 330, 0, 0) if st[srv()].call_method('WaterGap', (L+V(-330 if L.x > 0 else 330, 0, 0),)) > 60 else L+V(0, 330 if L.y < 100 else -330, 0); a.home = L
    await go(lambda: gp(gs(), 'Holder')[0] == a.no, 7, 'a never held the light'); t0 = now(); check(t0-gsv('StopAt') < 5, 'slow'); await go(lambda: now() > t0+.8, 3, '')
    r = gs().call_method('Progress', (a.no, now())); check(.02 < r < .5, 'ring after 0.8 s alone', r)
    for w2 in worlds(): worst('ring differs between machines', abs(gs(w2).call_method('Progress', (a.no, t0+.7))-gs().call_method('Progress', (a.no, t0+.7))))
    t1 = now(); b.mode = 'play'; a.mode = 'still'; await go(lambda: gp(gs(), 'Holder')[0] == b.no or gsv('Step') == 3, 9, 'b never took it'); rec['notes'].append(['holders', seen, 'taken after', round(now()-t1, 2)]); check(gp(gs(), 'Holder')[0] == b.no, 'the light never changed hands')
    a.mode = 'home'; a.home = V(L.x, min(L.y+420, 600), 2027) if L.y < 100 else V(L.x, L.y-420, 2027); await go(lambda: gp(gs(), 'SetBy')[0] == b.no, 14, 'b never got set')
    rec['notes'].append(['set after', round(now()-gsv('StopAt'), 2)]); check(gsv('Step') == 3 and gsv('OutBall') == a.no, 'the other is not the one out', gsv('Step'), gsv('OutBall'))
    for pc in {b.pc, b.host()}:
        await until(lambda: gp(b.pc, 'MyLight') == 0, 2, 'its own machine knows it is set'); check(pc.call_method('CanUseBoost', (pc.get_controlled_pawn(),)) is False, 'a set ball may boost')
    p = b.host().get_controlled_pawn(); p.call_method('LchServerLaunch', (V(900, 0, 200),)); q = p.get_actor_location(); await asyncio.sleep(.25); check(flat(p.get_actor_location(), q) < 90, 'a set ball was launched', r1(q), r1(p.get_actor_location()))
    await until(lambda: gsv('Phase') == 2, 5, 'the end'); await asyncio.sleep(1); places(2); limits()


async def back():
    """one ball is set, then lost, as when it had already been knocked towards the water: it must come back inside its own light, still set, on every machine. First a client's ball, then the host's"""
    await begin(3)
    todo = ['client', 'host']; k = -1          # a light can stop on a standing ball, and then the round is over at once: that try shows nothing, so the side goes again
    while todo and k < 7:
        k += 1; side = todo.pop(0)
        if k: gm().call_method('NewRound'); await asyncio.sleep(.6); await live()
        ps = seats(); me = next(s for s in ps.values() if (s.w == srv()) == (side == 'host'))
        for s in ps.values(): s.mode = 'play' if s is me else 'still'
        mine = lambda: me.no in gp(gs(), 'SetBy'); await play(stop=lambda: mine() or gsv('RoundNo') > 1, limit=30, ps=ps); check(mine(), side, 'never got set')
        if not mine(): continue
        i = list(gp(gs(), 'SetBy')).index(me.no); L, R = gp(gs(), 'Stops')[i], gsv('LightR'); n0 = gsv('RoundNo'); rec['notes'].append([side, 'set', round(now()-gsv('StopAt'), 2), 's after the stop', list(gp(gs(), 'SetBy')), 'step', gsv('Step')]); 
        if gsv('Step') != 2: rec['notes'].append([side, 'the round was already over, again']); todo.append(side); continue
        me.host().get_controlled_pawn().destroy_actor(); t = now()
        await until(lambda: me.host().get_controlled_pawn(), 4, 'the ball to come back'); d = flat(me.host().get_controlled_pawn().get_actor_location(), L); rec['notes'].append([side, 'back after', round(now()-t, 2), 'cm from the middle', round(d), 'round', n0, gsv('RoundNo'), 'step', gsv('Step')])
        if gsv('RoundNo') != n0 or gsv('Step') != 2: rec['notes'].append([side, 'the round ended while it was away, again']); todo.append(side); continue
        check(d <= R, 'a set ball came back outside its light', side, round(d), 'light', R); trace = [(round(now()-t, 2), r1(me.host().get_controlled_pawn().get_actor_location()), 'light', r1(L))]; await asyncio.sleep(.35+LAG/250); end = now()+1
        while now() < end and gsv('Step') == 2:
            for w in worlds():
                p = next((b for b in chars(w, 'BP_HP_Ball') if gp(b, 'ColorIndex') == me.no), None); check(p, 'not on every machine', side); p and w == srv() and trace.append((round(now()-t, 2), r1(p.get_actor_location()), r1(p.get_velocity()))); p and worst('set ball after its return cm, '+('host' if w == srv() else 'client'), flat(p.get_actor_location(), L), side)
            check(mine(), side, 'no longer set'); await asyncio.sleep(0)
        check(gp(me.host().get_controlled_pawn(), 'bSet') is True, side, 'its new ball is not marked as set'); check(me.pc.call_method('CanUseBoost', (me.pawn(),)) is False, side, 'may boost after its return')
        if max(flat(V(*x[1]), L) for x in trace) > R: rec['notes'].append([side, 'trace', trace[::4]])
        for k2, v in rec['worst'].items():
            if k2.startswith('set ball after'): check(v[0] <= R, 'left its light after the return', k2, v)

    check(not todo, 'never tested', todo)


async def share():
    """three games of three players with equal bots, for the 'sides' table. A bias by machine shows first in counted_late_ms; the outcomes need many rounds"""
    await begin(3)
    for k in range(3):
        if k: gm().call_method('NewRound'); await asyncio.sleep(.6); await live()
        await play(); await asyncio.sleep(.8+LAG/500)
    p = OUT/f'share-{LAG}.json'; old = json.loads(p.read_text()) if p.exists() else dict(runs=[]); old = old if 'runs' in old else dict(runs=[])
    old['runs'].append(dict(rounds=rec['rounds'], arrivals=rec.get('arrivals', []))); old['sides'] = sides([r for x in old['runs'] for r in x['rounds']], [a for x in old['runs'] for a in x['arrivals']])
    p.write_text(json.dumps(old, indent=1, default=str)); rec['notes'].append(['all runs so far', len(old['runs']), old['sides']])


async def idle():
    await begin(3); ps = seats()
    w = Watch(); st = {x: stage(x) for x in worlds()}; end = time.monotonic()+90
    while gsv('Phase') == 1: assert time.monotonic() < end, 'idle players hold the game up'; w.tick(ps, st); await asyncio.sleep(0)
    await asyncio.sleep(1); places(3); check(all(r.get('grab', 0) < 20.6 for r in rec['rounds']), 'over the time limit')


async def wet():
    """both roll into the water before the stop: both come back, and one still wins"""
    await begin(2); ps = seats()
    for s in ps.values(): s.mode = 'home'; s.home = V(0, -900, 2027)
    st = {x: stage(x) for x in worlds()}; gone = set(); end = time.monotonic()+9
    while len(gone) < 2:
        assert time.monotonic() < end, 'nobody fell'
        for s in ps.values():
            p = s.pawn()
            if p: p.add_movement_input(V(0, -1, 0), 1, False)
            elif s.no not in gone: gone.add(s.no)
        await asyncio.sleep(0)
    t = now(); await until(lambda: all(s.host().get_controlled_pawn() for s in ps.values()), 4, 'returns'); rec['notes'].append(['back after', round(now()-t, 2)])
    a, b = [s.host().get_controlled_pawn().get_actor_location() for s in ps.values()]; check(flat(a, b) > 150, 'both came back on one spot', r1(a), r1(b)); check(gsv('Phase') == 1 and len([p for p in gsv('player_array') if gp(p, 'isPlayerAlive')]) == 2, 'falling put somebody out')
    await play(); await asyncio.sleep(1.2+LAG/500); places(2)


async def leave():
    """one window, five seats: a seat leaves in the fight (nobody else goes that round) and one joins (watches, and plays the next game)"""
    await begin(1, 4); await until(lambda: gsv('Step') == 2, 9, 'the stop'); before = {gp(p, 'BallIndex') for p in gsv('player_array')}; new = G.create_player(srv(), -1, True); await asyncio.sleep(.6)
    late = next(gp(p, 'BallIndex') for p in gsv('player_array') if gp(p, 'BallIndex') not in before); ps = seats(); check(not ps[late].pawn(), 'a late joiner has a ball'); check(gsv('Step') == 2, 'the round moved on by itself')
    who = next(s for k, s in ps.items() if k not in (late, 0) and not gp(s.host(), 'SetIn')); G.remove_player(who.pc, True); await until(lambda: gsv('Step') == 3, 3, 'the round to end'); check(gsv('OutBall') == -1, 'a leaver cost somebody else the round', gsv('OutBall'))
    await until(lambda: gsv('RoundNo') == 2, 5, 'the next round'); check(gsv('LightCount') == 3, 'lights after a leaver', gsv('LightCount')); await play(); await asyncio.sleep(1)
    gm().call_method('NewRound'); await asyncio.sleep(.6); await live(); check(len([p for p in gsv('player_array') if gp(p, 'isPlayerAlive')]) == 5, 'the late joiner is not in the next game')


async def travel():
    LOBBY, HERE = '/Game/BallMania/Lobby/Lobby', HP+'HeyPresto'; count = lambda: sum('Blueprint Runtime Error' in l or 'Accessed None' in l for l in logged().splitlines())
    async def go(tag, where):
        old, n = gm(), count(); u.SystemLibrary.execute_console_command(srv(), 'servertravel '+where)
        await until(lambda: len(worlds()) == 2 and gm() != old and all(where.rsplit('/', 1)[1] in w.get_name() and mypawn(w) for w in worlds()), 60, 'travel '+tag); await asyncio.sleep(1.5); e = count()-n; rec['notes'].append([tag, e]); check(not e, 'errors on leaving', tag, e)
    await begin(2)
    for step, name in ((1, 'while the lights fly'), (2, 'in the fight'), (3, 'in the reveal')): await play(stop=lambda: gsv('Step') == step); await go(name, HERE); await live(); check(gsv('RoundNo') == 1, 'not a fresh game', gsv('RoundNo'))
    await play(); await asyncio.sleep(1); await go('results, to the lobby', LOBBY)


async def look():
    await begin(3); names = {1: 'flying', 2: 'grab', 3: 'reveal'}; done = set()
    async def snap():
        while gsv('Phase') == 1:
            k = (min(gsv('RoundNo'), 2), gsv('Step')); t = now()-gsv('StopAt')
            if k not in done and (k[1] != 2 or t > 1.4) and (k[1] != 1 or t > -1): done.add(k); [await shot(w, f'hp_lights_{k[0]}_{names.get(k[1])}_{i}', 1600) for i, w in enumerate(worlds())]
            await asyncio.sleep(.05)
    job = asyncio.ensure_future(snap()); await play(); await job; rec['notes'].append(sorted(done))


def logged():
    for p in (Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Logs').glob('BallMania*.log'):
        with p.open('rb') as f:
            f.seek(max(0, p.stat().st_size-6_000_000)); d = f.read().decode('utf8', 'ignore')
            if MARK in d: return d.split(MARK, 1)[1]
    return ''


async def main():
    assert not worlds() and u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name() == HP+'HeyPresto.HeyPresto', 'open HeyPresto first'
    st = u.get_default_object(u.LevelEditorPlaySettings); keep = {k: gp(st, k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process', 'new_window_width', 'new_window_height')}; u.log_warning(MARK)
    try:
        st.set_editor_property('new_window_width', 960); st.set_editor_property('new_window_height', 540)
        await dict(rules=rules, duel=lambda: rules(2, False), crowd=lambda: rules(1, False, 11), fight=fight, idle=idle, wet=wet, leave=leave, travel=travel, look=look, back=back, share=share)[MODE]()
    except Exception: fail('script', traceback.format_exc()[-700:])
    finally:
        if worlds():
            stop_pie()
            while worlds(): await asyncio.sleep(.2)
        for k, v in keep.items(): st.set_editor_property(k, v)
    await asyncio.sleep(1); text = logged(); check(text, 'log not found: script errors not checked')
    errs = [l[-330:] for l in text.splitlines() if 'Blueprint Runtime Error' in l or 'Accessed None' in l or 'LogScript: Error' in l]; check(not errs, 'log errors', len(errs), errs[:2])
    rec['news'] = [m.group(0) for m in re.finditer(r'FUN\|[0-9.]+\|hp\w+\|[^|\r\n]*\|[^\r\n]*', text)][:120]; rec['corrections'] = text.count('Server: Error for'); rec['passed'] = not rec['failures']
    rec['sides'] = sides(rec['rounds'], rec.get('arrivals', []))
    (OUT/f'{MODE}{"-last" if MODE == "share" else ""}-{LAG}.json').write_text(json.dumps(rec, indent=1, default=str)); return json.dumps({k: v for k, v in rec.items() if k not in ('news', 'arrivals', 'rounds' if MODE == 'share' else '')}, default=str)[:7000]

await main()
