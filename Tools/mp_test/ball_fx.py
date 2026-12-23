# The shared ball effects: rolling, boost, jump, landing and a real bump, in slow motion, host and client.
# python Tools/mp_test/run.py Tools/mp_test/ball_fx.py   (any map with a ball; no PIE running). Shots in Saved/BallFX/shots.
import time, math
OUT = 'G:/Documents/Projects/BallMania/Saved/BallFX/shots/'
res = {'log': [], 'errs': []}


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


def slow(k): u.GameplayStatics.set_global_time_dilation(S, k)


# never set_editor_property on a live ball's components: it reruns the construction script and resets the ball
async def roll(b, way, secs, speed=None):
    t = u.GameplayStatics.get_time_seconds(S)
    if speed: b.launch_character(way*speed, True, False)
    while u.GameplayStatics.get_time_seconds(S) - t < secs:
        b.add_movement_input(way, 1.0)
        await asyncio.sleep(0)


MAP = '/Game/BallMania/Maps/Sumo/Sumo'
edw = lambda: u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]
back = edw()
if back != MAP:
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'unsaved map open'
    L.load_level(MAP); assert edw() == MAP, edw()
try:
    size0 = os.path.getsize('G:/Documents/Projects/BallMania/Saved/Logs/BallMania.log')
    await start_pie(2, timeout=30)
    S = srv(); C = next(w for w in worlds() if w != S)
    if gp(gs(), 'LobbyOpen'): gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    await asyncio.sleep(1.0)
    h = mypawn(S); c = next(b for b in chars(S, '_Ball') + chars(S, 'BP_Character') if b != h)
    pc = u.GameplayStatics.get_player_controller(S, 0)
    home = h.get_actor_location(); res['home'] = r1(home); res['map'] = S.get_name()
    look = lambda yaw: pc.set_control_rotation(u.Rotator(0, -22, yaw))
    out = V(-home.x, -home.y, 0); n = max(out.length(), 1); f = V(out.x/n, out.y/n, 0); yaw = math.degrees(math.atan2(f.y, f.x))
    side = V(-f.y, f.x, 0)
    u.GameplayStatics.get_player_controller(C, 0).set_control_rotation(u.Rotator(0, -9, yaw + 180))
    look(yaw); h.set_actor_location(home, False, True); await asyncio.sleep(0.3)
    await roll(h, side, 0.9); slow(0.03); res['log'].append(('puffs', gp(gp(h, 'FxPool'), 'Next'))); await vp(S, '1_roll_side'); slow(1)
    h.set_actor_location(home, False, True); await asyncio.sleep(0.3)
    await roll(h, f, 0.9); slow(0.03); await vp(S, '2_roll_behind'); slow(1)
    for name, way in (('3_boost_behind', f), ('4_boost_side', side)):
        h.set_actor_location(home, False, True); await asyncio.sleep(0.4)
        for w in (S, C):
            for b in chars(w, 'Ball'):
                if pname(b) == pname(h): b.call_method('PlayBoostFX')
        await roll(h, way, 0.16, 1400); slow(0.02)
        res['log'].append((name, round(gp(h, 'BoostFX'), 2), gp(h, 'bFxStreak'), [round(x) for x in gp(h, 'FxFlow').to_tuple()], r1(h.get_velocity())))
        await vp(S, name + '_a'); await vp(C, name + '_client'); slow(1)
        await roll(h, way, 0.2); slow(0.02); await vp(S, name + '_b'); slow(1)
    h.set_actor_location(home, False, True); await asyncio.sleep(0.5)
    h.jump()
    await asyncio.sleep(0.12); slow(0.03); await vp(S, '5_jump'); slow(1)
    h.set_actor_location(home + V(0, 0, 260), False, True); t0 = time.monotonic()
    while h.character_movement.is_falling() is False and time.monotonic() - t0 < 1: await asyncio.sleep(0)
    while h.character_movement.is_falling() and time.monotonic() - t0 < 3: await asyncio.sleep(0)
    await asyncio.sleep(0.12); slow(0.03); await vp(S, '6_land'); slow(1)
    # a real bump: the referee judges it
    h.set_actor_location(home, False, True); c.set_actor_location(home + f*160, False, True); look(yaw + 60); await asyncio.sleep(0.6); h.launch_character(f*900, True, False)
    t0 = time.monotonic(); hit = False
    while time.monotonic() - t0 < 2.5 and not hit:
        h.add_movement_input(f, 1.0)
        hit = any('ImpactBurst' in a.get_class().get_name() for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor)); await asyncio.sleep(0)
    slow(0.03); await asyncio.sleep(0.9); await vp(S, '7_bump'); await vp(C, '7_bump_client'); slow(1); res['hit'] = hit
    res['pools'] = [len([a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BP_BallFX' in a.get_class().get_name()]) for w in (S, C)]
    n = 0; t0 = time.monotonic()
    while time.monotonic() - t0 < 2: h.add_movement_input(f, 1.0); n += 1; await asyncio.sleep(0)
    res['fps'] = round(n/2)
finally:
    slow(1); stop_pie(2)
    with open('G:/Documents/Projects/BallMania/Saved/Logs/BallMania.log', errors='replace') as fh:
        fh.seek(size0); res['errs'] = sorted({l.split('Error:')[-1].strip()[:260] for l in fh if 'Runtime Error' in l or 'Failed to compile' in l})[:12]
res
