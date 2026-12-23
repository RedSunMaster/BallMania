# Lightning Rod's bolt, frame by frame: the first strike at 1/12 speed, seen by the struck host and a client nearby.
# python Tools/mp_test/run.py Tools/mp_test/lightning_bolt.py
import math, time
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/bolt/'
F = 2000.0; res = {}
# the client's clock can run a little ahead while time is slowed, so its shots come first
STEPS = [('C', -0.1), ('C', 0.02), ('C', 0.07), ('C', 0.15), ('S', 0.02), ('S', 0.09), ('S', 0.16), ('S', 0.24), ('S', 0.36), ('S', 0.7), ('S', 1.6)]


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
try:
    await start_pie(2, timeout=30)
    S = srv(); C = next(w for w in worlds() if w != S)
    if gp(gs(), 'LobbyOpen'): gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    t0 = time.monotonic(); slow = False; i = 0
    while time.monotonic() - t0 < 45 and i < len(STEPS):
        dt = gs().get_server_world_time_seconds() - (gsv('StrikeAt') or 1e9)
        hb = mypawn(S); cb = next(b for b in chars(S, 'LR_Ball') if b != hb)
        if -4 < dt < -0.4:
            for q, s in ((hb, (0, 450, 627)), (cb, (-470, -250, 380))):
                l = q.get_actor_location()
                if math.hypot(l.x - s[0], l.y - s[1]) > 60: q.set_actor_location(u.Vector(s[0], s[1], F + s[2] + 12), False, True)
            pc = u.GameplayStatics.get_player_controller(C, 0); l = mypawn(C).get_actor_location()
            pc.set_control_rotation(u.Rotator(0, 14, math.degrees(math.atan2(450 - l.y, -l.x))))
        if -2.6 < dt < -1.5 and 'mark' not in res: res['mark'] = round(dt, 2); await vp(S, '99_S')   # the marker, part filled
        if not slow and -0.25 < dt < 0: slow = True; u.GameplayStatics.set_global_time_dilation(S, 0.08)
        cg = u.GameplayStatics.get_game_state(C); cdt = cg.get_server_world_time_seconds() - (gp(cg, 'StrikeAt') or 1e9)   # each window by its own clock
        if slow and (dt if STEPS[i][0] == 'S' else cdt) >= STEPS[i][1]:
            who, at = STEPS[i]; await vp(S if who == 'S' else C, '%02d_%s' % (i, who)); res['%02d' % i] = (round(dt, 3), round(cdt, 3)); i += 1
            if i == len(STEPS) - 2: u.GameplayStatics.set_global_time_dilation(S, 0.4)
        await asyncio.sleep(0)
finally:
    stop_pie(2)
res
