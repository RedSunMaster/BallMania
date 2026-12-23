# Lightning Rod, Clockwork Square: one full 60 s round with every window driven by a simple bot. Set N at the top.
# Open the LightningSquare map first. python Tools/mp_test/run.py Tools/mp_test/lightning_square_bots.py
# Bots: 0 chaser (rides towers, bails late), 1 lurker (stays a step lower), 2 camper (parks on the top terrace), repeating.
import math, time, random, sys
if 'G:/Documents/Projects/BallMania/Tools/blender/assets' not in sys.path: sys.path.append('G:/Documents/Projects/BallMania/Tools/blender/assets')
import clockwork_square as C
N = 6  # PLAYERS
OUT = 'G:/Documents/Projects/BallMania/Saved/LightningRod/square/'
FLOOR = 2000.0
T = C.layout()['towers']; rnd = random.Random(5); res = {'n': N}


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1600)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


# many windows in one process: draw them small and cheap so the game runs at a playable rate; all put back at the end
CV = {'r.ScreenPercentage': 25, 'r.ShadowQuality': 0, 'r.PostProcessAAQuality': 0, 'r.Lumen.DiffuseIndirect.Allow': 0, 'r.Lumen.Reflections.Allow': 0,
      'r.BloomQuality': 0, 'r.AmbientOcclusionLevels': 0, 'r.VSync': 0}
old = {k: u.SystemLibrary.get_console_variable_string_value(k) for k in CV}
PS = u.get_default_object(u.LevelEditorPlaySettings); oldwin = {k: PS.get_editor_property(k) for k in ('new_window_width', 'new_window_height')}
for k, v in dict(new_window_width=480, new_window_height=270).items(): PS.set_editor_property(k, v)
for k, v in CV.items(): u.SystemLibrary.execute_console_command(None, '%s %s' % (k, v))
try:
    ok = await start_pie(N, timeout=30 + 8 * N)
    ws = worlds(); S = srv()
    if gp(gs(), 'LobbyOpen'): gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') != 1: gm().call_method('StartRound')
    res['started'] = ok; res['windows'] = len(ws)
    tw = sorted([a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'BP_MovingPlatform' in a.get_class().get_name()],
                key=lambda a: math.degrees(math.atan2(a.get_actor_location().y, a.get_actor_location().x)) % 360)
    bots = [dict(w=w, kind=i % 3, goal=None, until=0, bail=rnd.uniform(0.6, 1.5), stuck=0, longest=0, last=None) for i, w in enumerate(ws)]
    pay = [0] * 5; samples = near = 0; seq = gsv('StrikeSeq') or 0; strikes = []; leads = 0; leader = None; hist = []; t0 = time.monotonic(); nxt = 1; frames = 0; cost = 0.0; shots = {8, 22, 40}
    while time.monotonic() - t0 < 75 and gsv('Phase') == 1:
        t = time.monotonic() - t0; frames += 1; c0 = time.monotonic()
        G = gs(); left = (gp(G, 'StrikeAt') or 0) - G.get_server_world_time_seconds(); rods = [q for q in (gp(G, 'Rods') or []) if q]
        rodn = {q.get_player_name() for q in rods}
        for b in bots:
            p = mypawn(b['w'])
            if not p: continue
            l = p.get_actor_location(); r = math.hypot(l.x, l.y) or 1; z = l.z - FLOOR
            me = pname(p)
            if b['kind'] == 2:
                b['goal'] = b['goal'] or (l.x / r * 1290, l.y / r * 1290)
            elif me in rodn and 0 < left < b['bail'] and z > 300:
                b['goal'] = (l.x / r * 520, l.y / r * 520); b['until'] = t + left + 0.3
            elif t > b['until']:
                b['until'] = t + rnd.uniform(0.6, 1.3); best = (-9, None)
                for k, (x, y, h) in enumerate(T):
                    off, stt = gp(tw[k], 'Offset'), gp(tw[k], 'State'); d = math.hypot(x - l.x, y - l.y)
                    if off - max(C.height_ue(l.x, l.y), 0 if d > 230 else off) > 230: continue
                    v = {0: 3.4, 1: 4.0, 2: 3.8, 3: 2.6}[stt] - d / 900 - (1.2 if b['kind'] == 1 and stt in (1, 2) else 0) + rnd.uniform(-.3, .3)
                    if v > best[0]: best = (v, (x + rnd.uniform(-90, 90), y + rnd.uniform(-90, 90)))
                a = math.atan2(l.y, l.x) + rnd.uniform(-.5, .5); v = 2.6 - abs(1240 - r) / 900 + rnd.uniform(-.3, .3)
                if v > best[0]: best = (v, (1240 * math.cos(a), 1240 * math.sin(a)))
                b['goal'] = best[1]
            to = b['goal']; d = math.hypot(to[0] - l.x, to[1] - l.y); vel = p.get_velocity(); sp = math.hypot(vel.x, vel.y)
            if d > 45: p.add_movement_input(u.Vector((to[0] - l.x) / d, (to[1] - l.y) / d, 0), 1.0, False)
            if d > 110 and sp < 90 and abs(vel.z) < 5: p.call_method('Jump')
            if d > 110 and b['last'] and math.hypot(l.x - b['last'][0], l.y - b['last'][1]) < 12: b['stuck'] += t - b['last'][2]; b['longest'] = max(b['longest'], b['stuck'])
            else: b['stuck'] = 0
            b['last'] = (l.x, l.y, t)
        if t > nxt:
            nxt += 1; ps = chars(S, 'LR_Ball'); L_ = [q.get_actor_location() for q in ps]
            for i, a in enumerate(L_):
                pay[sum(a.z - FLOOR >= q for q in (177, 327, 477, 597))] += 1; samples += 1
                near += any(j != i and math.hypot(a.x - q.x, a.y - q.y) < 600 for j, q in enumerate(L_))
                if math.hypot(a.x, a.y) > 1450 or a.z < FLOOR - 50: res['escaped'] = res.get('escaped', 0) + 1
            sc = dict(pts()); hist.append(sc); ld = max(sc, key=lambda q: sc[q] or 0)
            if leader and ld != leader and sc[ld] > sc.get(leader, 0): leads += 1
            leader = ld
        if (gsv('StrikeSeq') or 0) != seq:
            seq = gsv('StrikeSeq'); q = [b for b in gsv('StrikeBalls') if b]
            strikes.append(len(q)); res.setdefault('strike_quarters', [0] * 4)
            for b in q: a = b.get_actor_location(); res['strike_quarters'][int(math.degrees(math.atan2(a.y, a.x)) % 360 // 90)] += 1
        for h in list(shots):
            if t > h: shots.discard(h); await vp(ws[(h // 3) % len(ws)], 'round%d_%ds' % (N, h))
        cost = max(cost, 0) + time.monotonic() - c0
        await asyncio.sleep(0)
    res.update(bot_ms=round(1000 * cost / frames), round_s=round(time.monotonic() - t0), fps=round(frames / (time.monotonic() - t0)), balls_per_strike=strikes, lead_changes=leads, near_pct=round(100 * near / max(1, samples)),
               time_at_pay0_4=[round(100 * q / max(1, samples)) for q in pay], longest_stuck_s=round(max(b['longest'] for b in bots), 1), stuck_per_bot=[round(b['longest'], 1) for b in bots], balls=len(chars(S, 'LR_Ball')))
    names = {pname(mypawn(b['w'])): 'chaser lurker camper'.split()[b['kind']] for b in bots if mypawn(b['w'])}
    res['points'] = sorted(((v, names.get(next((n for n in names if n.endswith(k)), ''), '?')) for k, v in hist[-1].items()), reverse=True)
    res['phase_after'] = gsv('Phase')
finally:
    stop_pie(2)
    for k, v in old.items(): u.SystemLibrary.execute_console_command(None, '%s %s' % (k, v))
    for k, v in oldwin.items(): PS.set_editor_property(k, v)
res
