# Gate Crashers, how the push looks on each player's own window, frame by frame: python Tools/mp_test/run.py Tools/mp_test/gate_crashers_push_feel.py
# with the GateCrashers map open and not playing. Host and one client, 75 ms each way. After gate_crashers_push.py, which tests the rules.
# Gate 1: the client stands beside a hole and steers into it late, near the barbican. Gate 2: both balls stand in line beside the only hole,
# are pushed together, then both steer into it. Gate 3 at the top speed: the host stands in the way beside the hole and does nothing, the client shoves past it.
# Every frame of both windows goes to Saved/MpTest/gc_feel.json; the figures printed are the worst step of any one frame.
import importlib, json, time, sys
G = u.GameplayStatics
sys.path.insert(0, u.Paths.convert_relative_path_to_full(u.Paths.project_dir()) + 'Tools')
import gate_crashers_shapes as Shapes
importlib.reload(Shapes)
assert not worlds() and u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() == 'GateCrashers', 'open the GateCrashers map first, not playing'
LAG = 75
STAND = Shapes.PUSHED['Standoff']; END = -Shapes.BRIDGE / 2
OUT = dict(steps=[]); ROWS = []
say = lambda *a: OUT['steps'].append(' '.join(map(str, a)))
log_path = u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir()) + 'BallMania.log'

async def until(f, what, seconds=12):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if f(): return
        await asyncio.sleep(.005)
    raise AssertionError('timed out: ' + what)

def ident(p):
    s = gp(p, 'player_state'); return gp(s, 'player_id') if s and s != 'ERR' else None
def copy(w, i): return next((b for b in chars(w, 'BP_GC_Ball') if gp(b, 'player_state') and gp(b, 'player_state') != 'ERR' and ident(b) == i), None)
def frame(w): return gp(gs(w), 'ActiveFrame')
def wood(w): return gp(frame(w), 'PlaneX')
def pc(i): return next(p for p in G.get_all_actors_of_class(H, u.PlayerController) if gp(p, 'player_state') and ident(p) == i)
def put(i, x, y):
    for w in (H, C):
        b = copy(w, i); b.character_movement.stop_movement_immediately(); b.set_actor_location(V(x, y, 2027), False, True)

def record(dt):
    """after each frame, what each window shows of both balls"""
    try:
        for n, w in (('host', H), ('client', C)):
            own = mypawn(w); cam = G.get_player_camera_manager(w, 0).get_camera_location()
            for i in (me, you):
                b = copy(w, i)
                if not b: continue
                p, v = b.get_actor_location(), b.get_velocity()
                ROWS.append(dict(w=n, own=b == own, i=i, t=round(G.get_time_seconds(w), 4), gate=gp(gs(w), 'GateIndex'), wood=round(wood(w), 1), x=round(p.x, 1), y=round(p.y, 1), z=round(p.z, 1),
                                 vx=round(v.x), vy=round(v.y), cam=round(cam.x - p.x, 1), camy=round(cam.y - p.y, 1), camz=round(cam.z - p.z, 1), on=gp(b, 'OnWood') is True))
    except Exception as e:
        OUT.setdefault('record', repr(e)[:300])

async def gate(n):
    await until(lambda: all(gp(gs(w), 'GateIndex') == n and frame(w) and gp(frame(w), 'GateIndex') == n and len(gp(frame(w), 'Holes')) for w in (H, C)), 'gate %d' % n, 15)
    hs = [(round(h.x), round(h.y), round(h.z)) for h in gp(frame(H), 'Holes')]
    say('gate', n, [Shapes.NAMES[s] for s in gp(frame(H), 'Shapes')], hs, 'speed', gp(frame(H), 'Speed'))
    return hs

def bare(holes):
    return max(range(-320, 321, 5), key=lambda y: min(min(abs(y - h[0]) - h[2] * 1.6 for h in holes), 60) - abs(y) / 1000)

async def stand(places):
    await until(lambda: wood(H) > 1000 and wood(C) > 1000, 'the gate in the castle', 8)
    while wood(H) > max(x for x, _ in places.values()) + 350:
        for i, (x, y) in places.items(): put(i, x, y)
        await asyncio.sleep(.02)

async def steer(w, i, y, when):
    """on its own machine, as a player's stick would: from the moment `when` says so, toward y until it is off the wood"""
    await until(lambda: gp(copy(w, i), 'OnWood') is True and when(), 'ball %s pushed and time to steer' % i, 8)
    x0, y0 = copy(w, i).get_actor_location().x, copy(w, i).get_actor_location().y
    while gp(copy(w, i), 'OnWood') is True and gp(copy(w, i), 'ToldMissed') != gp(copy(w, i), 'GateKey'):
        b = copy(w, i); at = b.get_actor_location().y; v = b.get_velocity().y
        b.add_movement_input(V(0, 1 if y - at - v * abs(v) / 2000 > 0 else -1, 0), 1, False)
        await asyncio.sleep(0)
    b = copy(w, i); say('ball', i, 'steered from x', round(x0), 'y', round(y0), '-> off the wood at x', round(b.get_actor_location().x), 'y', round(b.get_actor_location().y))

async def go():
    global H, C, me, you, hook
    assert await start_pie(2, 30), 'play did not start'
    H = srv(); C = next(w for w in worlds() if w != H)
    await until(lambda: all(mypawn(w) and isinstance(ident(mypawn(w)), int) for w in (H, C)), 'both players known'); g = gm(); me, you = ident(mypawn(H)), ident(mypawn(C))
    OUT['who'] = dict(host=me, client=you); set_lag(LAG, False); await asyncio.sleep(5)
    g.call_method('StartMatch'); await asyncio.sleep(.5)
    if gsv('Phase') == 0: g.call_method('StartRound')
    await until(lambda: gsv('Phase') == 1 and gp(gs(C), 'Phase') == 1, 'the round')
    hook = u.register_slate_post_tick_callback(record)
    holes = await gate(1); g.set_editor_property('TestShapes', [4]); far = bare(holes); near = min((h[0] for h in holes), key=lambda q: abs(q - far))
    mid = holes[1][0]
    await stand({me: (300, mid), you: (700, far)})
    # W held and a boost straight into the wood, with real keys, then nothing until late
    await until(lambda: gp(copy(C, you), 'OnWood') is True and wood(C) < 450, 'the client pushed', 6)
    G.get_player_controller(C, 0).set_control_rotation(u.Rotator(0, -10, 0)); await asyncio.sleep(.05)
    await key(C, ['W', 'LeftShift'], .35); say('boosted into the wood: x off its place by', round(copy(C, you).get_actor_location().x - wood(C) + STAND, 1), 'still pushed', gp(copy(C, you), 'OnWood'))
    await steer(C, you, near, lambda: wood(C) < END + 420)
    await until(lambda: gp(pc(you), 'Cue') == 1 and gp(pc(me), 'Cue') == 1, 'both THROUGH! at gate 1', 4)
    say('late slip counted:', gp(pc(you), 'CueWord'), 'failed', gp(pc(you), 'FailedGate'))
    holes = await gate(2); g.set_editor_property('TestShapes', [0, 4])
    y = holes[0][0]; side = -1 if y > 0 else 1; start = max(-320, min(320, y + side * 190)); m, k = gp(pc(me), 'CueSerial'), gp(pc(you), 'CueSerial')
    await stand({me: (560, start), you: (700, start)})          # in line, not in one spot: two bodies put in one place throw each other
    ready = lambda: wood(H) < 150
    two = [asyncio.ensure_future(steer(H, me, y, ready)), asyncio.ensure_future(steer(C, you, y, ready))]
    await until(lambda: wood(H) < 400, 'pushed together')
    assert abs(copy(H, me).get_actor_location().y - copy(H, you).get_actor_location().y) > 40, 'one ball inside the other'
    say('together: apart on the host', round(abs(copy(H, me).get_actor_location().y - copy(H, you).get_actor_location().y)), 'on the client', round(abs(copy(C, me).get_actor_location().y - copy(C, you).get_actor_location().y)))
    await shot(H, 'gc_feel_together_host'); await shot(C, 'gc_feel_together_client')
    await asyncio.gather(*two)
    await until(lambda: gp(pc(me), 'CueSerial') > m and gp(pc(you), 'CueSerial') > k, 'both judged at gate 2', 4)
    say('together: host', gp(pc(me), 'CueWord'), 'client', gp(pc(you), 'CueWord'))
    holes = await gate(3); near, edge = holes[0][0], holes[0][2]; k = gp(pc(you), 'CueSerial')
    await stand({me: (560, near + edge + 25), you: (700, near + edge + 90)})
    await steer(C, you, near, lambda: wood(C) < 700)
    await until(lambda: gp(pc(you), 'CueSerial') > k, 'the client judged at gate 3', 10); await asyncio.sleep(.3)
    say('fast: client', gp(pc(you), 'CueWord'), 'host', gp(pc(me), 'CueWord'), 'refused', gp(g, 'SlipRefused'))

def worst():
    """for every ball on the wood, on every window: how far from its place, and how unevenly it and the camera move from one frame to the next"""
    out = {}
    for key in sorted({(r['gate'], r['w'], r['own']) for r in ROWS}):
        rs = [r for r in ROWS if (r['gate'], r['w'], r['own']) == key]; d = dict(frames=0, off=0, back=0, hop=0, jolt_y=0, cam_x=0, cam_y=0, cam_z=0, vx=0)
        for a, b in zip(rs, rs[1:]):
            if not (a['on'] and b['on']) or b['t'] <= a['t'] or b['wood'] <= END + 90: continue
            dt = b['t'] - a['t']; d['frames'] += 1
            d['off'] = max(d['off'], abs(b['x'] - b['wood'] + STAND)); d['back'] = max(d['back'], b['x'] - a['x']); d['hop'] = max(d['hop'], abs(b['z'] - a['z']))
            d['jolt_y'] = max(d['jolt_y'], abs(b['y'] - a['y'] - (a['vy'] + b['vy']) / 2 * dt)); d['vx'] = max(d['vx'], abs(b['vx']))
            for c in ('cam', 'camy', 'camz'): k = dict(cam='cam_x', camy='cam_y', camz='cam_z')[c]; d[k] = max(d[k], abs(b[c] - a[c]))
        out['gate %d, %s window, %s ball' % (key[0], key[1], 'own' if key[2] else 'other')] = {k: round(v, 1) for k, v in d.items()}
    return out

began = os.path.getsize(log_path); hook = None
# a round's own numbers can't be changed in play, so the class default is lent the top speed for gate 3 and given its own back
CDO = u.get_default_object(u.load_asset('/Game/BallMania/Minigames/GateCrashers/BP_MG_GateCrashers_GM').generated_class()); SPEEDS = list(CDO.get_editor_property('Speeds'))
GMP = '/Game/BallMania/Minigames/GateCrashers/BP_MG_GateCrashers_GM'; CLEAN = GMP not in [str(p.get_name()) for p in u.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
try:
    CDO.set_editor_property('Speeds', SPEEDS[:2] + [SPEEDS[-1]] * (len(SPEEDS) - 2))
    await go(); OUT['result'] = 'DONE'
except Exception as e:
    OUT['result'] = 'FAILED ' + repr(e)[:600]
finally:
    if hook: u.unregister_slate_post_tick_callback(hook)
    stop_pie()
for _ in range(100):
    await asyncio.sleep(.1)
    if not worlds(): break
await asyncio.sleep(1)
CDO.set_editor_property('Speeds', SPEEDS); OUT['speeds'] = list(CDO.get_editor_property('Speeds')) == SPEEDS
if CLEAN and OUT['speeds']: OUT['saved again'] = u.EditorAssetLibrary.save_asset(GMP, False)      # unchanged, but lending the speed marked it unsaved
open(SHOTS + 'gc_feel.json', 'w').write(json.dumps(dict(OUT, rows=ROWS)))
OUT['worst'] = worst()
with open(log_path, 'rb') as f:
    f.seek(began); text = f.read().decode('utf8', 'replace')
OUT['script_errors'] = sorted({l[l.index('Script'):][:200] for l in text.splitlines() if 'Script' in l and ('Blueprint Runtime Error' in l or 'Accessed None' in l)})[:8]
json.dumps(OUT)
