# Lightning Rod rework captures (22 December 2026): the arena with a lift up, and a strike as the
# host and the client see it, plus a world camera on the victim. 2 windows, LightningRod map open.
# python Tools/mp_test/run.py Tools/mp_test/lightning_shots.py
import math
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/rework/'
os.makedirs(OUT, exist_ok=True)


async def world_shot(w, name, eye, target, fov=55):
    dx, dy, dz = (target[i] - eye[i] for i in range(3))
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world={'refPath': w.get_path_name()},
                        camera={'location': dict(x=eye[0], y=eye[1], z=eye[2]),
                                'rotation': dict(pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))),
                                                 yaw=math.degrees(math.atan2(dy, dx)), roll=0), 'fOV': fov},
                        mode='Lit', options=dict(width=1600, height=900, screenPercentage=1))
    img = r.get('image') or {}
    if 'data' not in img:
        return str(r)[:300]
    open(OUT + name + '.png', 'wb').write(base64.b64decode(img['data']))
    return OUT + name + '.png'


async def vp_shot(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',
                        world={'refPath': w.get_path_name()}, maxResolution=1280)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
    return OUT + name + '.png'


res = {}
try:
    ok = await start_pie(2, timeout=30)
    S = srv()
    C = next(w for w in worlds() if w != S)
    G = gs()
    if gp(G, 'LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1:
        gm().call_method('StartRound')
    # host drives into lift shaft 0 so a lift ride is in shot
    lift = sorted([a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor)
                   if 'BP_MovingPlatform' in a.get_class().get_name()], key=lambda a: a.get_name())[0]
    sh = lift.get_actor_location()
    shots = 0
    seq0 = gsv('StrikeSeq')
    for i in range(1200):
        hp = mypawn(S)
        if hp:
            l = hp.get_actor_location()
            d = math.hypot(sh.x - l.x, sh.y - l.y)
            if d > 60:
                hp.add_movement_input(u.Vector((sh.x - l.x) / d, (sh.y - l.y) / d, 0), 1.0, False)
        seq = gsv('StrikeSeq')
        if seq != seq0 and seq >= 2 and shots == 0:
            at = gp(G, 'StrikeAt')
            balls = list(gp(G, 'StrikeBalls') or [])
            while G.get_server_world_time_seconds() < at + 0.05:
                await asyncio.sleep(0)
            res['host_strike'] = await vp_shot(S, 'strike_host')
            res['client_strike'] = await vp_shot(C, 'strike_client')
            if balls:
                v = balls[0].get_actor_location()
                res['victim'] = await world_shot(S, 'strike_world', (v.x + 900, v.y - 900, v.z + 500), (v.x, v.y, v.z + 150), 60)
            await asyncio.sleep(0.45)
            bolts = [a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'BP_LR_Bolt' in a.get_class().get_name()]
            if bolts:
                v = gp(bolts[0], 'Impact')
                res['scorch'] = await world_shot(S, 'strike_world_after', (v.x + 700, v.y - 700, v.z + 450), (v.x, v.y, v.z + 60), 60)
            res['host_after'] = await vp_shot(S, 'strike_host_after')
            res['client_after'] = await vp_shot(C, 'strike_client_after')
            shots = 1
        if shots == 1 and gsv('StrikeSeq') >= seq0 + 3:
            res['arena'] = await world_shot(S, 'arena_pie', (3900, -3900, 4700), (0, 0, 1850), 58)
            res['lift'] = await world_shot(S, 'lift_pie', (sh.x + 700, sh.y - 1100, sh.z + 900), (sh.x, sh.y, sh.z + 300), 60)
            break
        await asyncio.sleep(0.05)
finally:
    stop_pie(2)
res
