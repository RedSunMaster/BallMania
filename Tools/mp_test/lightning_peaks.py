# Lightning Rod peaks rework (22 December 2026): can balls climb every hill, do the four pay bands pay, do the bowl
# and a lift still work, and what does it look like. 2 windows, LightningRod map open. About 55 s.
# python Tools/mp_test/run.py Tools/mp_test/lightning_peaks.py
import math, time
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/peaks/'
os.makedirs(OUT, exist_ok=True)
FLOOR = 2000.0
SUMMIT, WEST, EAST, BOWL = (0.0, 450.0), (-1048.3, -680.8), (1090.3, -708.0), (0.0, -1350.0)


async def world_shot(w, name, eye, target, fov=55):
    dx, dy, dz = (target[i] - eye[i] for i in range(3))
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world={'refPath': w.get_path_name()},
                        camera={'location': dict(x=eye[0], y=eye[1], z=eye[2]),
                                'rotation': dict(pitch=math.degrees(math.atan2(dz, math.hypot(dx, dy))),
                                                 yaw=math.degrees(math.atan2(dy, dx)), roll=0), 'fOV': fov},
                        mode='Lit', options=dict(width=1600, height=900, screenPercentage=1))
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
    return name


async def vp_shot(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',
                        world={'refPath': w.get_path_name()}, maxResolution=1600)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
    return name


def drive(p, to, stop=40.0):
    l = p.get_actor_location()
    d = math.hypot(to[0] - l.x, to[1] - l.y)
    if d > stop:
        p.add_movement_input(u.Vector((to[0] - l.x) / d, (to[1] - l.y) / d, 0), 1.0, False)
    return d


def points(w, pawn):
    ps = pawn.get_editor_property('player_state') if pawn else None
    return (gp(ps, 'Points') or 0) if ps else 0


res = {'shots': []}
try:
    await start_pie(2, timeout=30)
    S = srv()
    C = next(w for w in worlds() if w != S)
    if gp(gs(), 'LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1:
        gm().call_method('StartRound')
    lift = sorted([a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor)
                   if 'BP_MovingPlatform' in a.get_class().get_name()], key=lambda a: a.get_name())[0]
    lp = lift.get_actor_location()
    # host: summit, then the bowl, then the east hill. client: west hill, then lift 0
    plan = {'host': [('summit', SUMMIT, 9.0), ('bowl', BOWL, 5.0), ('east', EAST, 6.0)],
            'client': [('west', WEST, 9.0), ('lift', (lp.x, lp.y), 60.0)]}
    step = {'host': 0, 'client': 0}
    arrived = {'host': None, 'client': None}
    log = {'host': {}, 'client': {}}
    pay = {'host': {}, 'client': {}}           # leg -> largest points gained in one second
    last_pts = {'host': (0.0, 0), 'client': (0.0, 0)}
    lift_z = [9e9, -9e9]
    seq0 = gsv('StrikeSeq') or 0
    t0 = time.monotonic()
    shot_done = set()
    while time.monotonic() - t0 < 52:
        t = time.monotonic() - t0
        for who, w in (('host', S), ('client', C)):
            p = mypawn(w)
            if not p or step[who] >= len(plan[who]):
                continue
            name, to, hold = plan[who][step[who]]
            d = drive(p, to)
            z = p.get_actor_location().z - FLOOR
            rec = log[who].setdefault(name, dict(start=round(t, 1), reach=None, zmax=-9e9, zmin=9e9))
            rec['zmax'] = round(max(rec['zmax'], z)); rec['zmin'] = round(min(rec['zmin'], z))
            sp = mypawn(S) if who == 'host' else next((b for b in u.GameplayStatics.get_all_actors_of_class(S, u.Pawn)
                                                       if b != mypawn(S) and 'LR_Ball' in b.get_class().get_name()), None)
            pts = points(S, sp)
            if t - last_pts[who][0] >= 1.0:
                pay[who][name] = max(pay[who].get(name, 0), pts - last_pts[who][1])
                last_pts[who] = (t, pts)
            if name == 'lift':
                lift_z[0] = min(lift_z[0], z); lift_z[1] = max(lift_z[1], z)
            if d < 60 and arrived[who] is None:
                arrived[who] = t
                rec['reach'] = round(t - rec['start'], 1)
            if arrived[who] is not None:
                key = who + '_' + name
                if key not in shot_done and t - arrived[who] > 1.2:
                    shot_done.add(key)
                    res['shots'].append(await vp_shot(w, 'vp_' + key))
                if t - arrived[who] > hold:
                    step[who] += 1
                    arrived[who] = None
        if 'arena' not in shot_done and t > 14:
            shot_done.add('arena')
            res['shots'].append(await world_shot(S, 'arena_pie', (300, -5200, 5000), (0, 0, 2200), 58))
            res['shots'].append(await world_shot(S, 'arena_low', (3300, -2600, 2750), (0, 100, 2250), 60))
        await asyncio.sleep(0.03)
    res.update(log=log, pay=pay, lift_z=[round(v) for v in lift_z], strikes=(gsv('StrikeSeq') or 0) - seq0,
               points=[points(S, b) for b in u.GameplayStatics.get_all_actors_of_class(S, u.Pawn) if 'LR_Ball' in b.get_class().get_name()])
finally:
    stop_pie(2)
res
