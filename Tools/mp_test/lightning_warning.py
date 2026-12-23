# Lightning Rod: the held warning ("YOU'RE HIT IN 3") counts down for the ball that will be struck, on host and client. 2 windows, about 30 s.
# python Tools/mp_test/run.py Tools/mp_test/lightning_warning.py
import math, time
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/warning/'
os.makedirs(OUT, exist_ok=True)


def held(w):
    f = gp(u.GameplayStatics.get_player_controller(w, 0), 'HudFrame')
    return gp(f, 'HeldText') if f and f != 'ERR' else 'ERR'


async def vp_shot(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport',
                        world={'refPath': w.get_path_name()}, maxResolution=1600)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


seen = {'host': [], 'client': []}
err, wrong, shots = [], [], set()
try:
    await start_pie(2, timeout=30)
    S = srv()
    C = next(w for w in worlds() if w != S)
    if gp(gs(), 'LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1:
        gm().call_method('StartRound')
    t0 = time.monotonic()
    while time.monotonic() - t0 < 20:
        t = time.monotonic() - t0
        # host climbs first, then swaps with the client so both are warned
        up, down = (S, C) if t < 10 else (C, S)
        for w, to in ((up, (0.0, 450.0)), (down, (0.0, -1350.0))):
            p = mypawn(w)
            if p:
                l = p.get_actor_location()
                d = math.hypot(to[0] - l.x, to[1] - l.y)
                if d > 40:
                    p.add_movement_input(u.Vector((to[0] - l.x) / d, (to[1] - l.y) / d, 0), 1.0, False)
        for who, w in (('host', S), ('client', C)):
            G = u.GameplayStatics.get_game_state(w)
            txt = held(w)
            if txt and txt != 'ERR':
                left = gp(G, 'StrikeAt') - G.get_server_world_time_seconds()
                n = int(txt.split()[-1])
                if abs(n - max(math.ceil(left), 1)) > 1:
                    wrong.append((who, txt, round(left, 2)))
            if not seen[who] or seen[who][-1] != txt:
                seen[who].append(txt)
            if txt and txt.endswith(' 2') and who not in shots:
                shots.add(who)
                await vp_shot(w, 'warn_' + who)
        await asyncio.sleep(0.03)
finally:
    stop_pie(2)
{"last": {k: v[-4:] for k, v in seen.items()}, 'wrong': wrong[:5], 'shots': sorted(shots)}
