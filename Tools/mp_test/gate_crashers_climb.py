# Gate Crashers, the whole climb (25 December 2026): python Tools/mp_test/run.py Tools/mp_test/gate_crashers_climb.py
# with the GateCrashers map open and not playing. Host and one client, about 100 s: twelve gates at least, so no shorter.
# Gates one to twelve as the game deals them: both balls are held in a hole, following its slide, and must get through every one.
# Then both miss: they all come back twice, and the third time they go out together and share the place. Pictures in Saved/MpTest.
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
def put(i, x, y, z=2027):
    """one ball, on both machines at once, so neither corrects the other"""
    for w in (H, C):
        b = copy(w, i); b.character_movement.stop_movement_immediately(); b.set_actor_location(V(x, y, z), False, True)
def frame(w): return gp(gs(w), 'ActiveFrame')
def cue(i): return next((gp(p, 'Cue'), gp(p, 'CueWord'), gp(p, 'FailedGate')) for p in G.get_all_actors_of_class(H, u.PlayerController) if gp(p, 'player_state') and ident_ps(p) == i)
def ident_ps(p): return gp(gp(p, 'player_state'), 'player_id')
def table(w): return {gp(p, 'player_id'): (gp(p, 'isPlayerAlive'), gp(p, 'Placement')) for p in gs(w).get_editor_property('player_array')}
def left(f): return gp(f, 'PlaneX')


def hold(i, x, k):
    f = frame(H); h = gp(f, 'Holes')[k]
    put(i, x, h.x + gp(f, 'Slide'), 2027 if h.y < 1 else 2000 + h.y)
async def dealt(n):
    await until(lambda: all(gp(gs(w), 'GateIndex') == n and frame(w) and gp(frame(w), 'GateIndex') == n and len(gp(frame(w), 'Holes')) for w in (H, C)), 'gate %d on both machines' % n, 15)
    await until(lambda: left(frame(H)) > 1000, 'gate %d in the castle' % n, 6)
    a, b = [([(round(h.x), round(h.y), round(h.z)) for h in gp(frame(w), 'Holes')], list(gp(frame(w), 'Shapes'))) for w in (H, C)]
    assert a == b, ('the machines show different holes', n, a, b)
    return a

try:
    assert await start_pie(2, 30), 'play did not start'
    H = srv(); C = next(w for w in worlds() if w != H); g = gm()
    me, you = ident(mypawn(H)), ident(mypawn(C))
    await asyncio.sleep(3); began = os.path.getsize(log_path)
    g.call_method('StartMatch'); await asyncio.sleep(.5)
    if gsv('Phase') == 0: g.call_method('StartRound')
    await until(lambda: gsv('Phase') == 1 and gp(gs(C), 'Phase') == 1, 'the round')
    t0 = time.monotonic(); apart = 0
    for n in range(1, 13):
        holes, shapes = await dealt(n); f = frame(H); most = 0; snapped = False
        say('gate', n, 'at %.0f s' % (time.monotonic() - t0), [Shapes.NAMES[s] for s in shapes], 'speed', round(gp(f, 'Speed')), 'slide', round(gp(f, 'SlideSpeed')))
        while left(f) > -300:
            hold(me, 90, 0); hold(you, -90, len(holes) - 1); most = max(most, abs(gp(f, 'Slide')))
            if left(f) < 900: apart = max(apart, abs(gp(f, 'Slide') - gp(frame(C), 'Slide')))
            if n in (4, 8, 12) and left(f) < 500 and not snapped: snapped = True; await shot(C, 'gc_climb_%d' % n, 1500)
            await asyncio.sleep(.015)
        assert cue(me)[:2] == cue(you)[:2] == (1, 'THROUGH!'), (n, holes, shapes, cue(me), cue(you))
        if n >= 9: assert most > 25, ('gate %d did not slide' % n, most)
    say('slide, host to client, at most', round(apart, 1))
    for n in (13, 14, 15):
        holes, shapes = await dealt(n)
        spot = lambda: max(range(-320, 321, 10), key=lambda y: min(abs(y - h[0] - gp(frame(H), 'Slide')) for h in holes))
        await until(lambda: copy(H, me) and copy(H, you) and copy(C, me) and copy(C, you), 'both balls are back', 5)
        while left(frame(H)) > 150 and gsv('Phase') == 1:
            y = spot(); put(me, 0, y); put(you, -100, y); await asyncio.sleep(.015)
        await until(lambda: cue(me)[2] == cue(you)[2] == n or gsv('Phase') == 2, 'both failed gate %d' % n, 4)
        if n == 13: await asyncio.sleep(1.1); await shot(C, 'gc_climb_back', 1500)
        say('gate', n, 'missed by both, phase', gsv('Phase'), cue(me), cue(you))
    await until(lambda: gsv('Phase') == 2 and gp(gs(C), 'Phase') == 2, 'the end on both machines', 8)
    await asyncio.sleep(3); say('places (alive, place)', table(H), table(C)); await shot(H, 'gc_climb_end_host', 1500); await shot(C, 'gc_climb_end_client', 1500)
    assert all(v[1] == 1 for v in table(H).values()) and table(H) == table(C), 'shared place'
    OUT['result'] = 'PASSED'
except Exception as e:
    OUT['result'] = 'FAILED ' + repr(e)[:600]
finally:
    stop_pie()
with open(log_path, 'rb') as f:
    f.seek(began); text = f.read().decode('utf8', 'replace')
OUT['script_errors'] = sorted({l[l.index('Script'):][:200] for l in text.splitlines() if 'Blueprint Runtime Error' in l or 'Accessed None' in l})[:8]
json.dumps(OUT)
