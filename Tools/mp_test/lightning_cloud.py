# Lightning Rod's storm cloud: the intro camera's path, then the cloud from the floor, a ball's camera and the side,
# through one charge and strike. Host only. python Tools/mp_test/run.py Tools/mp_test/lightning_cloud.py
import math, time
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/cloud/'
F = 2000.0; res = {'intro': [], 'shots': {}}
VIEWS = {'floor': ((0, -1500, 60), 32), 'ball': ((0, -900, 700), 2), 'side': ((-2100, -900, 420), 24)}


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
try:
    await start_pie(1, timeout=30)
    S = srv(); pc = u.GameplayStatics.get_player_controller(S, 0)
    if gp(gs(), 'LobbyOpen'): gm().call_method('StartMatch')
    t0 = time.monotonic(); k = 0
    while time.monotonic() - t0 < 14 and gsv('Phase') != 1:
        l = pc.player_camera_manager.get_camera_location(); r = pc.player_camera_manager.get_camera_rotation()
        res['intro'].append([round(time.monotonic() - t0, 1), round(l.x), round(l.y), round(l.z - F), round(r.pitch)])
        if k in (1, 6): await vp(S, 'intro_%d' % k)
        k += 1; await asyncio.sleep(0.4)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    cam = u.GameplayStatics.get_all_actors_of_class(S, u.CameraActor)[0]   # borrow one that the match already spawned
    res['cam'] = cam.get_name(); cam.camera_component.set_field_of_view(90)
    cam.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    plan = [('floor', -4.5), ('side', -2.0), ('floor', -0.7), ('floor', 0.03), ('side', 0.12), ('ball', 0.3)]
    i = 0; t0 = time.monotonic(); slow = False
    while i < len(plan) and time.monotonic() - t0 < 40:
        dt = gs().get_server_world_time_seconds() - (gsv('StrikeAt') or 1e9); n, at = plan[i]
        l = mypawn(S).get_actor_location()
        if dt < -0.4 and math.hypot(l.x, l.y - 450) > 60: mypawn(S).set_actor_location(u.Vector(0, 450, F + 640), False, True)
        p, pitch = VIEWS[n]
        cam.set_actor_location_and_rotation(u.Vector(p[0], p[1], F + p[2]), u.Rotator(0, pitch, math.degrees(math.atan2(450 - p[1], -p[0]))), False, True)
        pc.set_view_target_with_blend(cam, 0.0)
        if not slow and -0.9 < dt < 0: slow = True; u.GameplayStatics.set_global_time_dilation(S, 0.08)
        if dt >= at and dt < at + 1:
            await asyncio.sleep(0.05); await vp(S, '%d_%s' % (i, n)); res['shots']['%d_%s' % (i, n)] = round(dt, 2); i += 1
        await asyncio.sleep(0)
finally:
    stop_pie(2)
res
