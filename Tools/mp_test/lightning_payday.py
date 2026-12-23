# Lightning Rod payday rules on the hills map: does sitting just under the highest ball beat the old loop (summit, run to
# the bowl, climb back)? One full round. N windows; bots alternate looper / hugger. Set WALLS to throw a ball at the walls first.
# python Tools/mp_test/run.py Tools/mp_test/lightning_payday.py
import math, time, random, sys
A = 'G:/Documents/Projects/BallMania/Tools/blender/assets'
if A not in sys.path: sys.path.append(A)
import olympus_peaks as P
N = 4  # PLAYERS
WALLS = False
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/payday/'
F = 2000.0; ZS = (150, 300, 450, 570); rnd = random.Random(7); res = {'n': N}
GRID = [(x, y, P.height_ue(x, y)) for x in range(-2100, 2101, 100) for y in range(-2100, 2101, 100) if math.hypot(x, y) < 2150]
GRID = [g for g in GRID if g[2] > 150 and min(math.hypot(g[0] - 1494, g[1] - 1253), math.hypot(g[0] + 1494, g[1] - 1253)) > 420]
band = lambda h: sum(h >= z for z in ZS)


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1600)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


CV = {'r.ScreenPercentage': 40, 'r.ShadowQuality': 0, 'r.Lumen.DiffuseIndirect.Allow': 0, 'r.Lumen.Reflections.Allow': 0, 'r.AmbientOcclusionLevels': 0, 'r.VSync': 0} if N > 2 else {}
oldcv = {k: u.SystemLibrary.get_console_variable_string_value(k) for k in CV}
for k, v in CV.items(): u.SystemLibrary.execute_console_command(None, '%s %s' % (k, v))
try:
    res['started'] = await start_pie(N, timeout=30 + 8 * N)
    ws = worlds(); S = srv()
    if gp(gs(), 'LobbyOpen'): gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    if WALLS:
        far = low = 0; ball = mypawn(S)
        for deg in (40, 140, 220, 320):
            a = math.radians(deg); c, s = math.cos(a), math.sin(a)
            ball.set_actor_location(u.Vector(2150 * c, 2150 * s, F + 1100), False, True)
            ball.launch_character(u.Vector(2600 * c, 2600 * s, 900), True, True)
            e = time.monotonic() + 1.6
            while time.monotonic() < e:
                l = ball.get_actor_location(); far = max(far, math.hypot(l.x, l.y)); low = min(low, l.z - F); await asyncio.sleep(0.02)
        res['walls'] = dict(furthest=round(far), lowest=round(low))
    bots = [dict(w=w, kind='looper' if i % 2 == 0 else 'hugger', goal=None, until=0) for i, w in enumerate(ws)]
    seq = gsv('StrikeSeq') or 0; strikes = []; t0 = time.monotonic(); frames = 0; low_t = {}; status = set(); shot = set(); sc = {}; minz = 0
    while time.monotonic() - t0 < 75 and gsv('Phase') == 1:
        t = time.monotonic() - t0; frames += 1
        G = gs(); left = (gp(G, 'StrikeAt') or 0) - G.get_server_world_time_seconds(); ch = chars(S, 'LR_Ball')
        z_of = {pname(q): q.get_actor_location().z - F - 27 for q in ch}
        for b in bots:
            p = mypawn(b['w'])
            if not p: continue
            l = p.get_actor_location(); me = pname(p); z = l.z - F - 27; minz = min(minz, z)
            b['name'] = me; k = low_t.setdefault(b['kind'], [0, 0]); k[0] += z < 100; k[1] += 1
            if b['kind'] == 'looper': b['goal'] = (0, -1350) if 0 < left < 2.0 else (0, 450)
            elif t > b['until']:
                b['until'] = t + rnd.uniform(0.25, 0.4)
                top = max([v for n, v in z_of.items() if n != me] or [0]); reach = 450 * max(left, 0.4)
                early = left < 0 or left > 2.5
                def val(g):
                    d = math.hypot(g[0] - l.x, g[1] - l.y); pay = band(g[2])
                    if early: return pay - d / 1500 - (1.5 if pay == 4 else 0)
                    return (pay if g[2] < top - 25 else 0.2) - d / 1500 - (3 if d > reach else 0)
                b['goal'] = max(GRID, key=val)[:2]
            dx, dy = b['goal'][0] - l.x, b['goal'][1] - l.y; d = math.hypot(dx, dy)
            if d > 40: p.add_movement_input(u.Vector(dx / d, dy / d, 0), 1.0, False)
        fr = gp(u.GameplayStatics.get_player_controller(ws[-1], 0), 'HudFrame')
        if fr: status.add(gp(fr, 'StatusShown'))
        if (gsv('StrikeSeq') or 0) != seq:
            seq = gsv('StrikeSeq'); before = dict(pts()); hit = [pname(q) for q in gsv('StrikeBalls') if q]; last = gsv('bLastStrike')
            due = gsv('StrikeAt'); names = {b.get('name'): b['kind'] for b in bots}
            while gs().get_server_world_time_seconds() < due + 0.15: await asyncio.sleep(0.01)
            if last or len(strikes) == 2: await vp(ws[-1], 'n%d_%s' % (N, 'last' if last else 'strike3'))
            strikes.append(dict(t=round(due, 1), left=gsv('TimeLeft'), hit=[names.get(h, h) for h in hit], missed=[int(v) for v in gsv('StrikeLosses')], last=last,
                                heights={names.get(n, n) + str(i): round(v) for i, (n, v) in enumerate(z_of.items())}, gained=[(a, (v or 0) - (before.get(a) or 0)) for a, v in pts().items()] if isinstance(pts(), dict) else [str(before), str(dict(pts()))]))
        if gsv('bLastStrike') and 'warn' not in shot and left < 2.5: shot.add('warn'); await vp(ws[-1], 'n%d_warn' % N)
        if t > 11 and 'mid' not in shot: shot.add('mid'); await vp(ws[-1], 'n%d_mid' % N)
        sc = dict(pts())
        await asyncio.sleep(0)
    res.update(round_s=round(time.monotonic() - t0), fps=round(frames / (time.monotonic() - t0)), strikes=strikes, points=sc, kinds={b.get('name'): b['kind'] for b in bots},
               low_pct={k: round(100 * a / max(1, b)) for k, (a, b) in low_t.items()}, status=sorted(str(s) for s in status), lowest=round(minz), finale=gsv('bFinale'), phase_after=gsv('Phase'))
finally:
    stop_pie(2)
    for k, v in oldcv.items(): u.SystemLibrary.execute_console_command(None, '%s %s' % (k, v))
res
