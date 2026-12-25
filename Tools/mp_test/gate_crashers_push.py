# Gate Crashers, the gate pushes (25 December 2026): python Tools/mp_test/run.py Tools/mp_test/gate_crashers_push.py
# with the GateCrashers map open and not playing. Host and one client, once with no lag and once with 75 ms each way, about a minute and a half.
# Gate one: both balls stand in front of bare wood, are pushed, then roll sideways into a hole: both THROUGH!
# Gate two, hanging holes: the client is pushed, then jumps through. The host never moves: out, but only at the barbican. The client wins.
# Pictures of both windows, pushed, in Saved/MpTest (gc_push_*).
import importlib, json, time, sys
G = u.GameplayStatics
sys.path.insert(0, u.Paths.convert_relative_path_to_full(u.Paths.project_dir()) + 'Tools')
import gate_crashers_shapes as Shapes
importlib.reload(Shapes)                                    # the editor keeps the copy it first read
assert not worlds() and u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() == 'GateCrashers', 'open the GateCrashers map first, not playing'
LAGS = (0, 75)
OUT = dict(steps=[], result={})
say = lambda *a: OUT['steps'].append(' '.join(map(str, a)))
log_path = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'
STAND = Shapes.PUSHED['Standoff']; END = -Shapes.BRIDGE / 2

async def until(f, what, seconds=12):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if f(): return
        await asyncio.sleep(.01)
    raise AssertionError('timed out: ' + what)

def ident(p):
    s = gp(p, 'player_state'); return gp(s, 'player_id') if s and s != 'ERR' else None
def copy(w, i): return next((b for b in chars(w, 'BP_GC_Ball') if gp(b, 'player_state') and gp(b, 'player_state') != 'ERR' and ident(b) == i), None)
def frame(w): return gp(gs(w), 'ActiveFrame')
def wood(w): return gp(frame(w), 'PlaneX')
def pc(i): return next(p for p in G.get_all_actors_of_class(H, u.PlayerController) if gp(p, 'player_state') and ident(p) == i)
def cue(i): return gp(pc(i), 'Cue'), gp(pc(i), 'CueWord'), gp(pc(i), 'FailedGate')
def table(w): return {gp(p, 'player_id'): (gp(p, 'isPlayerAlive'), gp(p, 'Placement')) for p in gs(w).get_editor_property('player_array')}

def put(i, x, y):
    """one ball, on both machines at once"""
    for w in (H, C):
        b = copy(w, i); b.character_movement.stop_movement_immediately(); b.set_actor_location(V(x, y, 2027), False, True)

async def gate(n):
    await until(lambda: all(gp(gs(w), 'GateIndex') == n and frame(w) and gp(frame(w), 'GateIndex') == n and len(gp(frame(w), 'Holes')) for w in (H, C)), 'gate %d on both machines' % n, 15)
    hs = [(round(h.x), round(h.y), round(h.z)) for h in gp(frame(H), 'Holes')]
    say('gate', n, [Shapes.NAMES[s] for s in gp(frame(H), 'Shapes')], hs, 'speed', gp(frame(H), 'Speed'))
    return hs

def bare(holes, but=None):
    """the place across the bridge farthest from every hole, and from the other ball"""
    room = lambda y: min(abs(y - h[0]) - h[2] for h in holes)
    return max(range(-320, 321, 5), key=lambda y: min(room(y), 60) + (0 if but is None else min(abs(y - but), 120)))

async def stand(places):
    """hold both balls still until the wood is nearly there"""
    await until(lambda: wood(H) > 1000 and wood(C) > 1000, 'the gate in the castle', 8)
    while wood(H) > max(x for x, _ in places.values()) + 350:
        for i, (x, y) in places.items(): put(i, x, y)
        await asyncio.sleep(.05)

def look(far):
    """a ball on the wood is where the wood is, on its own machine and on the other's"""
    for w in (H, C):
        for i in (me, you):
            b = copy(w, i)
            if b and gp(b, 'OnWood'):
                k = ('own' if (w == H) == (i == me) else 'other'); d = abs(b.get_actor_location().x - max(wood(w) - STAND, END + 27))
                far[k] = max(far.get(k, 0), round(d))

async def steer(w, i, holes, far):
    """on its own machine: once pushed, roll to the nearest hole on the deck"""
    await until(lambda: gp(copy(w, i), 'OnWood'), 'the wood catches ball %s' % i, 6)
    began = time.monotonic(); y0 = copy(w, i).get_actor_location().y
    say('caught', i, 'at x', round(copy(w, i).get_actor_location().x))
    await until(lambda: pictured[0] or time.monotonic() - began > 1, 'the pictures', 2)
    y = min((h[0] for h in holes), key=lambda q: abs(q - y0))
    while gp(copy(w, i), 'OnWood') and time.monotonic() - began < 5:
        b = copy(w, i); at = b.get_actor_location().y; v = b.get_velocity().y
        b.add_movement_input(V(0, 1 if y - at - v * abs(v) / 2000 > 0 else -1, 0), 1, False)
        look(far)
        await asyncio.sleep(.01)
    say('off the wood', i, 'at wood', round(wood(w)), 'after', round(time.monotonic() - began, 2), 's')

async def go(lag):
    global H, C, me, you, pictured
    assert await start_pie(2, 30), 'play did not start'
    H = srv(); C = next(w for w in worlds() if w != H)
    await until(lambda: all(mypawn(w) and isinstance(ident(mypawn(w)), int) for w in (H, C)), 'both players known'); g = gm(); me, you = ident(mypawn(H)), ident(mypawn(C)); far = {}; pictured = [False]
    set_lag(lag, False)
    await asyncio.sleep(5)                                       # the client's clock settles, as the briefing gives it time to in a real game
    g.call_method('StartMatch'); await asyncio.sleep(.5)
    if gsv('Phase') == 0: g.call_method('StartRound')
    await until(lambda: gsv('Phase') == 1 and gp(gs(C), 'Phase') == 1, 'the round')
    # gate one: pushed, then rolled into a hole
    holes = await gate(1); assert all(h[1] == 0 for h in holes), holes
    g.set_editor_property('TestShapes', [5, 6])                  # for gate two: a circle and a star
    a = bare(holes); b = bare(holes, a)
    await stand({me: (700, a), you: (700, b)})
    two = [asyncio.ensure_future(steer(H, me, holes, far)), asyncio.ensure_future(steer(C, you, holes, far))]
    await until(lambda: gp(mypawn(H), 'OnWood') and gp(mypawn(C), 'OnWood'), 'both on the wood', 6)
    held = gp(mypawn(H), 'AheadOf'), gp(mypawn(C), 'AheadOf')
    await shot(H, 'gc_push_%d_host' % lag); await shot(C, 'gc_push_%d_client' % lag); pictured[0] = True
    await asyncio.gather(*two)
    await until(lambda: cue(me)[0] == 1 and cue(you)[0] == 1, 'both THROUGH! at gate one: %s' % [cue(me), cue(you)], 4)
    assert cue(me)[2] == cue(you)[2] == 0, (cue(me), cue(you))
    say('gate 1:', cue(me), cue(you), 'wood', round(wood(H)), 'gate key', held)
    # gate two: the client is pushed, then jumps. The host stays
    holes = await gate(2); assert all(h[1] > 150 for h in holes), holes
    dry = max(range(-320, 321, 10), key=lambda y: min(abs(y - h[0]) for h in holes))
    was = gp(pc(you), 'CueSerial'); mine = gp(pc(me), 'CueSerial')
    await stand({me: (300, dry), you: (600, holes[0][0])})
    await until(lambda: gp(mypawn(C), 'OnWood'), 'the client on the wood', 6); x0 = mypawn(C).get_actor_location().x
    await asyncio.sleep(.25); look(far); assert gp(mypawn(C), 'OnWood') and gp(pc(you), 'CueSerial') == was, 'pushed, not judged yet'
    carried = x0 - mypawn(C).get_actor_location().x; say('gate 2: carried along the bridge', round(carried), 'cm before the jump'); assert carried > 100, 'the wood did not carry the client along: %d cm' % carried
    await shot(C, 'gc_push_%d_client_jump' % lag)
    mypawn(C).jump(); await asyncio.sleep(.12); mypawn(C).stop_jumping()
    await until(lambda: gp(pc(you), 'CueSerial') > was, 'the client THROUGH!: %s' % (cue(you),), 3)
    say('gate 2: client', cue(you), 'caught at', round(x0), 'through at', round(mypawn(C).get_actor_location().x), 'speed along the bridge', round(mypawn(C).get_velocity().x))
    assert cue(you)[1] == 'THROUGH!', cue(you)
    assert abs(mypawn(C).get_velocity().x) < 60, 'flung along the bridge on release'
    shot2 = False; late = time.monotonic() + 8
    while gp(pc(me), 'CueSerial') == mine:
        assert time.monotonic() < late, 'the host was never put out'; look(far)
        if not shot2 and gp(mypawn(H), 'OnWood') and wood(H) < 0: shot2 = True; await shot(H, 'gc_push_%d_host_late' % lag)
        await asyncio.sleep(.01)
    x = round(copy(H, me).get_actor_location().x) if copy(H, me) else None
    say('gate 2: host', cue(me), 'out at x', x); assert cue(me)[1] == 'MISSED!' and x is not None and x < END + 150, (cue(me), x)
    await until(lambda: gsv('Phase') == 2 and gp(gs(C), 'Phase') == 2, 'the end on both machines', 8)
    await asyncio.sleep(1); rows = [table(H), table(C)]; say('places (alive, place)', rows)
    assert rows[0] == rows[1] and rows[0][you][1] == 1 and rows[0][me][1] == 2, rows
    say('on the wood, farthest from where it should be (cm):', far, '| refused', gp(g, 'SlipRefused')); assert gp(g, 'SlipRefused') == 0, 'the host refused a slip'
    assert far.get('own', 0) <= 60, far                          # PlaneX is a frame older than the ball, up to 1500 cm/s

began = os.path.getsize(log_path)
for lag in LAGS:
    try:
        await go(lag); OUT['result'][lag] = 'PASSED'
    except Exception as e:
        OUT['result'][lag] = 'FAILED ' + repr(e)[:600]
    finally:
        stop_pie()
    for _ in range(100):
        await asyncio.sleep(.1)
        if not worlds(): break
    await asyncio.sleep(1)
with open(log_path, 'rb') as f:
    f.seek(began); text = f.read().decode('utf8', 'replace')
OUT['script_errors'] = sorted({l[l.index('Script'):][:200] for l in text.splitlines() if 'Script' in l and ('Blueprint Runtime Error' in l or 'Accessed None' in l)})[:8]
json.dumps(OUT)
