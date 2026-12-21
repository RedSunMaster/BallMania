# Gold route glints (board_features item C, 21 Dec 2026). Run from a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_route.py
# MODE 1 checks The Crater (to the jar), 0 Magma Foundry (to the temple). Host + client (75 ms lag). For several
# starting spaces, on both machines:
#  - BP_BoardRoute's Glints has instances, the same number on host and client;
#  - every glint lies near the shortest route (steepest descent of GS Distances / ToGoal, the same rule as
#    BP_BoardSpace.BestExit), so nothing previews the other branch;
#  - none sit on the first 1.3 m by the piece;
# Writes Saved/MpTest/route<MODE>.json and route_*.png.
import json, math
MODE = 1
PREFIX = 'route%d' % MODE
NEAR = 160.0          # cm from the route's polyline (paths curve between spaces)
config = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(config, k) for k in ('client_window_width', 'client_window_height')}
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
config.set_editor_property('client_window_width', 1280)
config.set_editor_property('client_window_height', 718)
log = []


async def until(f, n=200):
    for _ in range(n):
        if f():
            return True
        await asyncio.sleep(.05)
    return False


def cost(s):
    if not s or s == 'ERR':
        return 9999
    if MODE:
        d = list(gsv('Distances'))
        return d[gp(s, 'Index')] if gp(s, 'Index') < len(d) and d[gp(s, 'Index')] >= 0 else 9999
    return gp(s, 'ToGoal')


def route_from(s):
    pts = [s.get_actor_location()]
    jar = gsv('JarSpace') if MODE else None
    for _ in range(80):
        if (MODE and s == jar) or (not MODE and gp(s, 'Kind') == 6):
            break
        alt, nxt = gp(s, 'AltNext'), gp(s, 'Next')
        knots = gp(s, 'AltPath' if cost(alt) < cost(nxt) else 'NextPath')
        s = alt if cost(alt) < cost(nxt) else nxt
        if not s or s == 'ERR':
            break
        pts += [k for k in (knots if knots != 'ERR' else [])] + [s.get_actor_location()]
    return pts


def seg_dist(p, a, b):
    ab, ap = b - a, p - a
    t = max(0.0, min(1.0, ab.dot(ap) / max(ab.dot(ab), 1e-6)))
    return (a + ab * t - p).length()


def glints(w):
    comp = gp(gp(gs(w), 'Route'), 'Glints')
    out = []
    for i in range(comp.get_instance_count()):
        r = comp.get_instance_transform(i, True)
        tr = r[-1] if isinstance(r, tuple) else r
        out.append(tr.translation)
    return out


try:
    await start_board_pie(2, MODE, 3, 8)
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 180.)
    await roll_for_order()
    g.call_method('ClearTurnTimers')
    host = srv()
    client = next(w for w in worlds() if w != host)
    set_lag(75, False)
    spaces = list(gp(g, 'SpaceList'))
    player = gsv('TurnPlayer')
    for n, sp in enumerate(spaces[1::11][:6]):
        g.call_method('DevPlace', (player, sp))
        await asyncio.sleep(3.0)                    # the camera glides over from the last space
        line = route_from(sp)
        start = sp.get_actor_location()
        counts = {}
        for w, tag in ((host, 'host'), (client, 'client')):
            pts = glints(w)
            counts[tag] = len(pts)
            far = [round(min(seg_dist(p, a, b) for a, b in zip(line, line[1:])) if len(line) > 1 else 0) for p in pts]
            assert all(f <= NEAR for f in far), (tag, sp.get_actor_label(), max(far))
            assert all((p - start).length() > 120 for p in pts), (tag, sp.get_actor_label(), 'glint on the piece')
        assert counts['host'] == counts['client'], counts
        if len(line) > 3:
            assert counts['host'] > 0, ('no glints', sp.get_actor_label(), len(line))
        log.append((sp.get_actor_label(), len(line), counts))
        if n < 3:
            await shot(client, '%s_%s' % (PREFIX, sp.get_actor_label()), 1280)
    # (GS bRouteGuide can't be set on an instance from Python, so the off switch is not exercised here)
    # while moving: the glints under the piece fade (material Cut) and come back for the next turn
    g.call_method('Forward', ('', 3, ''))
    g.call_method('BeginMove')
    await asyncio.sleep(.5)
    await shot(client, PREFIX + '_moving', 1280)
    with open(SHOTS + PREFIX + '.json', 'w') as fp:
        json.dump(log, fp)
    result = log
finally:
    set_lag(0, False)
    if worlds():
        stop_pie()
    for k, v in dims.items():
        config.set_editor_property(k, v)
result
