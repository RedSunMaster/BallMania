# Lightning Rod effects: captures of the crackle, the payday burst and the last strike, host and client, one round.
# Balls are held in place: host on the summit (struck), client one band down (paid), swapped every other strike.
# python Tools/mp_test/run.py Tools/mp_test/lightning_effects.py
import math, time
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/effects/'
F = 2000.0; res = {'shots': [], 'seen': []}
SPOT = [(0, 450, 627), (-235, 115, 512), (-480, 60, 420), (-760, -20, 270)]


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data'])); res['shots'].append(name)
try:
    await start_pie(2, timeout=30)
    S = srv(); C = next(w for w in worlds() if w != S)
    if gp(gs(), 'LobbyOpen'): gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    n = 0; seq = gsv('StrikeSeq') or 0; done = set(); t0 = time.monotonic(); frames = 0
    while time.monotonic() - t0 < 66 and gsv('Phase') == 1:
        frames += 1; now = gs().get_server_world_time_seconds(); at = gsv('StrikeAt') or 0; left = at - now
        hb = mypawn(S); cb = next(b for b in chars(S, 'LR_Ball') if b != hb)
        if 0.35 < left < 5:
            low = SPOT[1 + n % 3]; a, b = (hb, cb) if n % 2 == 0 else (cb, hb)
            for q, s in ((a, SPOT[0]), (b, low)):
                l = q.get_actor_location()
                if math.hypot(l.x - s[0], l.y - s[1]) > 60: q.set_actor_location(u.Vector(s[0], s[1], F + s[2] + 12), False, True)
        if (gsv('StrikeSeq') or 0) != seq:
            seq = gsv('StrikeSeq'); last = gsv('bLastStrike'); tag = 'last' if last else 's%d' % n
            while gs().get_server_world_time_seconds() < at + 0.12: await asyncio.sleep(0.005)
            await vp(C if n % 2 == 0 else S, tag + '_paid_a')
            await vp(S if n % 2 == 0 else C, tag + '_struck')
            for w in (S, C):
                for q in chars(w, 'LR_Ball'): res['seen'].append((tag, 'host' if w == S else 'client', pname(q)[-4:], gp(q, 'FxBand'), round(gp(q, 'FxAge'), 2), gp(q, 'FxOn')))
            n += 1
        elif 0.7 < left < 1.6 and ('c', n) not in done and (n < 3 or gsv('bLastStrike')):
            done.add(('c', n)); await vp(S if n % 2 == 0 else C, 'charge%d_own' % n); await vp(C if n % 2 == 0 else S, 'charge%d_other' % n)
        elif gsv('bLastStrike') and left > 3 and 'w' not in done:
            done.add('w'); await vp(C, 'last_start')
        await asyncio.sleep(0)
    res['fps'] = round(frames / (time.monotonic() - t0)); res['strikes'] = n
finally:
    stop_pie(2)
res
