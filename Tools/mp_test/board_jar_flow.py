# The cookie jar opening and the new jar's reveal (21 Dec 2026): camera on host and client every frame, from OPEN
# until the next turn. Run from a clean Lobby:  python Tools/mp_test/run.py Tools/mp_test/board_jar_flow.py
# Writes Saved/MpTest/jarflow.json and jarflow_*.png.
import json, math, time


def cam(w):
    m = u.GameplayStatics.get_player_camera_manager(w, 0)
    l, r = m.get_camera_location(), m.get_camera_rotation()
    return (round(l.x, 1), round(l.y, 1), round(l.z, 1), round(r.pitch, 2), round(r.yaw, 2))


log = {'rows': [], 'checks': {}}
await start_board_pie(2, 1, 3)
try:
    g = gm()
    st = gs()
    host = srv()
    client = next(w for w in worlds() if w != host)
    for _ in range(200):
        if gp(st, 'Stage') == 12 and gp(st, 'IntroEnd') > 0:
            break
        await asyncio.sleep(0.05)
    g.call_method('DevReadyAll')
    await roll_for_order()
    await asyncio.sleep(2.5)
    g.call_method('ClearTurnTimers')
    p = gp(st, 'TurnPlayer')
    space = gp(g, 'SpaceList')[4]
    g.call_method('DevJar', (space,))
    g.call_method('DevPlace', (p, space))
    g.call_method('DevPurse', (p, 15, 0))
    g.call_method('UpdateRanks')
    await asyncio.sleep(2.0)
    g.call_method('AskJar', (p,))
    await asyncio.sleep(2.5)
    old = gp(st, 'JarSpace')
    g.call_method('RequestJar', (p, 1))
    t0 = time.time()
    marks = {}
    while time.time() - t0 < 24:
        now = st.get_server_world_time_seconds()
        el = time.time() - t0
        js = gp(st, 'JarShowUntil')
        log['rows'].append((round(el, 3), cam(host), cam(client), gp(st, 'Stage'), round(js - now, 3), round(gp(st, 'CookieUntil') - now, 3) if gp(st, 'CookieUntil') > 0 else None,
                            str(gp(st, 'TurnPlayer').get_player_name()) if gp(st, 'TurnPlayer') else None))
        left = js - now
        for name, cond in (('opened', left > 8.2), ('in', 5.6 < left < 6.0), ('hold', 3.0 < left < 3.4), ('back', 0.0 < left < 0.3)):
            if cond and name not in marks:
                marks[name] = el
                asyncio.ensure_future(shot(client, 'jarflow_%s_client' % name, 640))
        await asyncio.sleep(0)
    log['checks']['marks'] = marks
    log['checks']['moved'] = gp(st, 'JarSpace') != old
    log['checks']['jars'] = gp(p, 'Jars')
finally:
    stop_pie()
open(SHOTS + 'jarflow.json', 'w').write(json.dumps(log))
log['checks']
