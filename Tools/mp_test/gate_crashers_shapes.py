# Gate Crashers with shaped holes (25 December 2026): python Tools/mp_test/run.py Tools/mp_test/gate_crashers_shapes.py
# with the GateCrashers map open and not playing (load it in a call of its own first). Host and one client, about a minute, all placements forced.
# Gate one: both balls in the SAME hole, both get through. Gate two: the client jumps through a hanging hole, the host too.
# Gate three: the client stands at a hole, the host in front of the wood: the host is out, the client wins. Pictures of both windows in Saved/MpTest.
import json, math, time
import sys
G = u.GameplayStatics
sys.path.insert(0, u.Paths.convert_relative_path_to_full(u.Paths.project_dir()) + 'Tools')
import gate_crashers_shapes as Shapes
assert not worlds() and u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() == 'GateCrashers', 'open the GateCrashers map first, not playing'
OUT = dict(steps=[])
say = lambda *a: OUT['steps'].append(' '.join(map(str, a)))
log_path = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'

async def until(f, what, seconds=12):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if f(): return
        await asyncio.sleep(.02)
    raise AssertionError('timed out: ' + what)

def ident(b): return gp(gp(b, 'player_state'), 'player_id')
def copy(w, i): return next((b for b in chars(w, 'BP_') if gp(b, 'player_state') and gp(b, 'player_state') != 'ERR' and ident(b) == i), None)
def put(i, x, y):
    """one ball, on both machines at once, so neither corrects the other"""
    for w in (H, C):
        b = copy(w, i); b.character_movement.stop_movement_immediately(); b.set_actor_location(V(x, y, 2027), False, True)
def frame(w): return gp(gs(w), 'ActiveFrame')
def cue(i): return next((gp(p, 'Cue'), gp(p, 'CueWord'), gp(p, 'FailedGate')) for p in G.get_all_actors_of_class(H, u.PlayerController) if gp(p, 'player_state') and ident_ps(p) == i)
def ident_ps(p): return gp(gp(p, 'player_state'), 'player_id')
def table(w): return {gp(p, 'player_id'): (gp(p, 'isPlayerAlive'), gp(p, 'Placement')) for p in gs(w).get_editor_property('player_array')}
def left(f): return gp(f, 'PlaneX')

async def gate(n):
    await until(lambda: all(gp(gs(w), 'GateIndex') == n and frame(w) and gp(frame(w), 'GateIndex') == n and len(gp(frame(w), 'Holes')) for w in (H, C)), 'gate %d on both machines' % n, 15)
    f = frame(H); hs = [(round(h.x), round(h.y), round(h.z)) for h in gp(f, 'Holes')]; cs = [(round(h.x), round(h.y), round(h.z)) for h in gp(frame(C), 'Holes')]
    assert hs == cs and list(gp(f, 'Shapes')) == list(gp(frame(C), 'Shapes')), ('the machines show different holes', hs, cs)
    say('gate', n, [Shapes.NAMES[s] for s in gp(f, 'Shapes')], hs, 'speed', gp(f, 'Speed'))
    return hs

try:
    assert await start_pie(2, 30), 'play did not start'
    H = srv(); C = next(w for w in worlds() if w != H); g = gm()
    me, you = ident(mypawn(H)), ident(mypawn(C))
    await asyncio.sleep(4)                                       # the client's clock settles, as the briefing gives it time to in a real game
    began = os.path.getsize(log_path)
    g.call_method('StartMatch'); await asyncio.sleep(.5)
    if gsv('Phase') == 0: g.call_method('StartRound')
    await until(lambda: gsv('Phase') == 1 and gp(gs(C), 'Phase') == 1, 'the round')
    # gate one, laid out before the round: both through the same hole, one behind the other
    holes = await gate(1); assert len(holes) == 4 and all(h[1] == 0 for h in holes), holes
    put(me, 120, holes[1][0]); put(you, -120, holes[1][0])
    g.set_editor_property('TestShapes', [5, 6])                  # for gate two: a circle and a star
    await until(lambda: left(frame(H)) < 700, 'gate one on its way')
    drawn = [round(left(frame(w))) for w in (H, C)]; say('drawn at', drawn); assert abs(drawn[0] - drawn[1]) < 80, drawn
    await shot(H, 'gc_shapes_1_host'); await shot(C, 'gc_shapes_1_client')
    await until(lambda: cue(me)[0] == 1 and cue(you)[0] == 1, 'both THROUGH! at gate one: %s' % [cue(me), cue(you)])
    say('gate 1:', cue(me), cue(you))
    # gate two: both jump, each on its own machine. The top of the jump meets the gate
    holes = await gate(2); assert all(h[1] > 150 for h in holes), holes
    put(me, 60, holes[0][0]); put(you, -60, holes[1][0])
    g.set_editor_property('TestShapes', [1, 3])                  # for gate three: a square and a house
    was = [gp(p, 'CueSerial') for p in G.get_all_actors_of_class(H, u.PlayerController)]
    m = mypawn(H).character_movement; rise = m.get_editor_property('jump_z_velocity') / (980. * m.get_editor_property('gravity_scale'))
    speed = gp(frame(H), 'Speed'); jumped = {}; high = {me: 0, you: 0}
    async def leap(w, i, x):
        await until(lambda: left(frame(w)) > 1000, 'gate two in the castle', 6)          # for a tick after it is dealt, PlaneX is still where gate one ended
        await until(lambda: left(frame(w)) - x < speed * rise * .95, 'the moment to jump', 6)
        mypawn(w).jump(); await asyncio.sleep(.12); mypawn(w).stop_jumping()
    two = [asyncio.ensure_future(leap(H, me, 60)), asyncio.ensure_future(leap(C, you, -60))]
    while not all(t.done() for t in two) or left(frame(H)) > -250:
        await asyncio.sleep(.025)
        for w, i in ((H, me), (C, you)): high[i] = max(high[i], round(copy(w, i).get_actor_location().z - 2000) if copy(w, i) else 0)
        if 'air' not in jumped and high[you] > 180: jumped['air'] = 1; await shot(C, 'gc_shapes_2_client'); 
    await asyncio.gather(*two)
    say('gate 2: highest', high, cue(me), cue(you)); assert cue(me)[:2] == cue(you)[:2] == (1, 'THROUGH!') and cue(me)[2] == cue(you)[2] == 0, (cue(me), cue(you))
    assert [gp(p, 'CueSerial') for p in G.get_all_actors_of_class(H, u.PlayerController)] == [k + 1 for k in was], 'one cue each'
    # gate three: the host in front of the wood, as far from both holes as the bridge allows
    holes = await gate(3)
    dry = max(range(-320, 321, 10), key=lambda y: min(abs(y - h[0]) for h in holes))
    put(me, 0, dry); put(you, 0, holes[0][0])
    await until(lambda: cue(me)[0] == 3, 'the host crashes'); say('gate 3:', cue(me), cue(you)); await shot(H, 'gc_shapes_3_host')
    await until(lambda: gsv('Phase') == 2 and gp(gs(C), 'Phase') == 2, 'the end on both machines', 8)
    await asyncio.sleep(.6); rows = [table(H), table(C)]; say('places (alive, place)', rows)
    assert rows[0] == rows[1] and rows[0][you][1] == 1 and rows[0][me][1] == 2, rows
    await shot(H, 'gc_shapes_end_host'); await shot(C, 'gc_shapes_end_client')
    with open(log_path, 'rb') as f:
        f.seek(began); text = f.read().decode('utf8', 'replace')
    OUT['script_errors'] = sorted({l[l.index('Script'):][:200] for l in text.splitlines() if 'Blueprint Runtime Error' in l or 'Accessed None' in l})[:8]
    OUT['result'] = 'PASSED' if not OUT['script_errors'] else 'PASSED, but read the script errors'
except Exception as e:
    OUT['result'] = 'FAILED ' + repr(e)[:600]
finally:
    stop_pie()
json.dumps(OUT)
