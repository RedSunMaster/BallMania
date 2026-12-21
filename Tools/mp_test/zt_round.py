# Zombie Tag: end at one survivor, the horde and the fixed overview camera (21 December 2026).
# Run from the Lobby with PIE stopped:  python Tools/mp_test/run.py Tools/mp_test/zt_round.py
# Set MODE: 'two' (bite ends it, camera, controls), 'three' (first bite doesn't end it, second does),
# 'solo' (ends only at 0 survivors), 'cap' (horde at 30 s, then the time cap with two survivors),
# 'split' (one machine, a second local player added in the round: both seats' framing and ball size).
MODE = 'two'
PLAYERS = {'two': 2, 'three': 3, 'solo': 1, 'cap': 2, 'split': 1}[MODE]
LAG = 0
# Client window size; (1920, 1080) judges ball and tag size at 1080p directly (the editor viewport host isn't 16:9).
WINDOW = (1920, 1080)
import json

_st = u.get_default_object(u.LevelEditorPlaySettings)
_keep = {k: _st.get_editor_property(k) for k in ('client_window_width', 'client_window_height')}
if WINDOW:
    _st.set_editor_property('client_window_width', WINDOW[0]); _st.set_editor_property('client_window_height', WINDOW[1])
assert await start_pie(PLAYERS)
await asyncio.sleep(1.0)
if MODE == 'split':
    u.GameplayStatics.create_player(srv(), -1, True)    # a second pad on the host, before the trip to the game
    await asyncio.sleep(2.0)
u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Minigames/ZombieTag/ZombieTag')
out = {'mode': MODE}


def zt(w):
    return chars(w, 'ZT_Ball')


def bots(w=None):
    return [b for b in zt(w or srv()) if gp(b, 'bBot')]


def players(w=None):
    return [b for b in zt(w or srv()) if not gp(b, 'bBot')]


def far_bots(keep=None):
    """Park the AI zombies in a far corner so only the scripted bite happens."""
    c = gp(gm(), 'ArenaCentre')
    h = gp(gm(), 'HalfSize')
    for i, b in enumerate(bots()):
        if b != keep:
            b.set_actor_location(V(c.x + h - 80 - 90 * i, c.y + h - 80, c.z + 80), False, True)


def ball_view(w, seat=0, seats=1):
    """Apparent ball size on this seat's screen, scaled to a 1080-high window, and whether every ball is on screen.
    With two seats the window is split top and bottom, so a seat is half the window's height."""
    pc = u.GameplayStatics.get_player_controller(w, seat)
    cam = gp(pc, 'Cam')
    vs = pc.get_viewport_size()
    vs = (vs[0], vs[1] // seats)
    right = cam.get_actor_right_vector()
    own = pc.get_controlled_pawn()
    sizes, off, mine = [], 0, None
    for b in zt(w):
        c = b.get_actor_location()
        a = pc.project_world_location_to_screen(c, False)
        e = pc.project_world_location_to_screen(c + right * 25.0, False)
        if a is None or e is None:
            off += 1
            continue
        d = round(2 * ((e.x - a.x) ** 2 + (e.y - a.y) ** 2) ** 0.5 * 1080.0 / (vs[1] * seats), 1)
        sizes.append(d)
        if not (0 <= a.x <= vs[0] and 0 <= a.y <= vs[1]):
            off += 1
        if own and pname(b) == pname(own):
            mine = d
    return dict(own_px1080=mine, min_px1080=min(sizes) if sizes else None, max_px1080=max(sizes) if sizes else None,
                balls=len(sizes), offscreen=off, cam=r1(cam.get_actor_location()), viewport=vs)


async def hold(spots, secs, label):
    """Hold the balls at given plot offsets (players first, then bots) for secs, then measure and shoot every machine."""
    c = gp(gm(), 'ArenaCentre')
    pl = players()
    bt = bots()
    for _ in range(int(secs * 10)):
        for b, (x, y) in zip(pl + bt, spots):
            b.set_actor_location(V(c.x + x, c.y + y, c.z + 30), False, True)
        await asyncio.sleep(0.1)
    res = []
    for i, w in enumerate(worlds()):
        r = ball_view(w)
        r['shot'] = await shot(w, 'zt_%s_%s%d' % (MODE, label, i), 1920)
        res.append(r)
    return res


async def wait_phase(p, maxs=30):
    for _ in range(int(maxs * 20)):
        if gsv('Phase') == p:
            return True
        await asyncio.sleep(0.05)
    return False


async def bite(victim_pawn):
    """Put an awake bot beside a player's ball on the host and wait for the bite."""
    for _ in range(100):
        awake = [b for b in bots() if not gp(b, 'Frozen')]
        if awake:
            break
        far_bots()
        await asyncio.sleep(0.05)
    b = awake[0]
    for _ in range(40):
        far_bots(keep=b)
        b.set_actor_location(victim_pawn.get_actor_location() + V(45, 0, 0), False, True)
        await asyncio.sleep(0.05)
        if gp(victim_pawn, 'bZombie'):
            return round(u.GameplayStatics.get_time_seconds(srv()), 2)
    return None


try:
    for i in range(400):
        await asyncio.sleep(0.1)
        if len(worlds()) == PLAYERS and all('ZombieTag' in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()):
            break
    if LAG:
        set_lag(LAG)
    await asyncio.sleep(1.5)
    rec = Rec()
    gm().call_method('StartMatch')
    await asyncio.sleep(0.5)
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    assert await wait_phase(1)
    t0 = u.GameplayStatics.get_time_seconds(srv())
    out['gs_class'] = gs().get_class().get_name()
    out['plot_half'] = [gp(gs(w), 'PlotHalf') for w in worlds()]
    for _ in range(20):
        far_bots()
        await asyncio.sleep(0.1)
    # camera: every machine's own controller
    cams6 = []
    for w in worlds():
        pc = u.GameplayStatics.get_player_controller(w, 0)
        cam = gp(pc, 'Cam')
        half = gp(gs(w), 'PlotHalf')
        c = gp(gs(w), 'ArenaCentre')
        f = half + 150
        vs = pc.get_viewport_size()
        proj = {}
        for nm, (x, y, z) in [('nearL', (-f, -f, 0)), ('nearR', (-f, f, 0)), ('farL', (f, -f, 0)), ('farR', (f, f, 0)), ('farTop', (f, 0, 272))]:
            sp = pc.project_world_location_to_screen(V(c.x + x, c.y + y, c.z + z), False)
            proj[nm] = (round(sp.x / vs[0], 3), round(sp.y / vs[1], 3))
        want = cam.get_actor_location()
        got = cam.get_actor_location()
        cams6.append(dict(view=gp(pc, 'ViewMode'), target=pc.get_view_target().get_name(), yaw=round(pc.get_control_rotation().yaw, 1),
                          fence_on_screen=proj, viewport=vs, cam=r1(got), fov=round(cam.camera_component.field_of_view, 1),
                          look_ignored=pc.is_look_input_ignored()))
    out['camera'] = cams6
    out['balls_start'] = [ball_view(w) for w in worlds()]
    if MODE == 'split':
        w = srv()
        await asyncio.sleep(2.0)
        out['seats'] = u.GameplayStatics.get_num_local_player_controllers(w)
        h = gp(gm(), 'HalfSize')
        for label, spots in [('spread', [(-h + 60, -h + 60), (-h + 60, h - 60), (h - 60, h - 60), (h - 60, -h + 60)]),
                             ('huddle', [(0, -110), (0, 110), (320, 260), (320, -260)])]:
            c = gp(gm(), 'ArenaCentre')
            for _ in range(60):
                for b, (x, y) in zip(players() + bots(), spots):
                    b.set_actor_location(V(c.x + x, c.y + y, c.z + 30), False, True)
                await asyncio.sleep(0.1)
            out[label] = [dict(ball_view(w, k, 2), view=gp(u.GameplayStatics.get_player_controller(w, k), 'ViewMode'),
                               aspect=round(gp(u.GameplayStatics.get_player_controller(w, k), 'SeatAspect'), 3)) for k in range(2)]
            out[label + '_shot'] = await shot(w, 'zt_split_%s' % label, 1920)
    if MODE == 'two':
        h = gp(gm(), 'HalfSize')
        # spread to the corners: the widest (whole-plot) shot
        out['spread'] = await hold([(-h + 60, -h + 60), (-h + 60, h - 60), (h - 60, h - 60), (h - 60, -h + 60), (h - 60, 0)], 6, 'spread')
        # huddle: everyone within a few metres of the middle, the camera closes in
        out['huddle'] = await hold([(0, -110), (0, 110), (320, 260), (320, -260), (-330, 0)], 6, 'huddle')
    for i, w in enumerate(worlds()):
        out['shot%d' % i] = await shot(w, 'zt_%s_view%d' % (MODE, i), 1280)
    rec.tick(0)

    if MODE == 'two':
        cw = worlds()[1]
        cpc = u.GameplayStatics.get_player_controller(cw, 0)
        # controls follow the screen: W on the client moves +X; mouse doesn't turn the view
        far_bots()
        p0 = mypawn(cw).get_actor_location()
        task = kick(cw, ['W'], 0.8)
        vel = []
        for _ in range(7):
            await asyncio.sleep(0.1)
            far_bots()
            v = mypawn(cw).get_velocity()
            vel.append((round(v.x), round(v.y)))
        await task
        out['client_W_velocity'] = vel
        out['client_W_moved'] = r1(mypawn(cw).get_actor_location() - p0)
        yaw0 = cpc.get_control_rotation().yaw
        await call_tool('InputToolset.InputToolset.ApplyInput', request={'entries': [{'key': {'keyName': 'MouseX'}, 'value': {'x': 40, 'y': 0, 'z': 0}}], 'durationSeconds': 0.4, 'world': {'refPath': cw.get_path_name()}})
        out['client_yaw_after_mouse'] = (round(yaw0, 1), round(cpc.get_control_rotation().yaw, 1))
        # bite the client: the game must end with the host first
        host_ball = mypawn(worlds()[0])
        client_name = pname(mypawn(cw))
        victim = next(b for b in players() if pname(b) == client_name)
        tb = await bite(victim)
        out['bite_at'] = round(tb - t0, 2) if tb else None
        for _ in range(10):
            await asyncio.sleep(0.05)
            rec.tick(0)
        out['ending'] = gp(gm(), 'bEnding')
        out['last_standing'] = pname(gp(gm(), 'LastStanding')) if gp(gm(), 'LastStanding') else None
        out['host_name'] = pname(host_ball)
        await wait_phase(2, 10)
        await asyncio.sleep(0.5)
        out['placements'] = [(ps.get_player_name()[-6:], gp(ps, 'Placement'), gp(ps, 'ResultText')) for ps in gs().get_editor_property('player_array')]
        out['winner_ball'] = pname(gsv('WinnerBall')) if gsv('WinnerBall') else None
        out['rolloff_state'] = gsv('RollOffState')
        out['client_callout'] = gp(gs(cw), 'Callout')
    elif MODE == 'three':
        ws = worlds()
        names = [pname(mypawn(w)) for w in ws]
        vict = [next(b for b in players() if pname(b) == names[k]) for k in (1, 2)]
        out['bite1'] = await bite(vict[0])
        for _ in range(10):
            far_bots()
            await asyncio.sleep(0.05)
        out['after_first'] = dict(phase=gsv('Phase'), ending=gp(gm(), 'bEnding'), survivors=gp(gm(), 'Survivors'))
        # role tags with one bitten player: everyone apart (no bites during the hold), shots on every machine
        h = gp(gm(), 'HalfSize')
        out['bitten'] = await hold([(-600, -600), (-600, 600), (600, 600), (h - 60, -h + 60), (h - 60, h - 60), (-h + 60, 0)], 3, 'bitten')
        out['bite2'] = await bite(vict[1])
        await asyncio.sleep(0.3)
        rec.tick(0)
        out['after_second'] = dict(ending=gp(gm(), 'bEnding'), last=pname(gp(gm(), 'LastStanding')) if gp(gm(), 'LastStanding') else None)
        await wait_phase(2, 10)
        await asyncio.sleep(0.5)
        out['placements'] = [(ps.get_player_name()[-6:], gp(ps, 'Placement'), gp(ps, 'ResultText')) for ps in gs().get_editor_property('player_array')]
    elif MODE == 'solo':
        out['bite'] = await bite(players()[0])
        await asyncio.sleep(0.3)
        rec.tick(0)
        out['ending'] = gp(gm(), 'bEnding')
        await wait_phase(2, 10)
        await asyncio.sleep(0.5)
        out['placements'] = [(ps.get_player_name()[-6:], gp(ps, 'Placement'), gp(ps, 'ResultText')) for ps in gs().get_editor_property('player_array')]
    elif MODE == 'cap':
        counts = []
        t = 0
        while t < 33:
            far_bots()
            await asyncio.sleep(0.1)
            t += 0.1
            rec.tick(t)
            if abs(t - round(t)) < 0.05 and round(t) in (25, 29, 31, 32):
                counts.append((round(t), len(bots()), [len(bots(w)) for w in worlds()]))
        out['bots_over_time'] = counts
        out['horde_raised'] = gp(gm(), 'HordeRaised')
        gm().call_method('FinishMinigame')    # what the Timer module does at 0
        await asyncio.sleep(1.5)
        out['placements'] = [(ps.get_player_name()[-6:], gp(ps, 'Placement'), gp(ps, 'ResultText')) for ps in gs().get_editor_property('player_array')]
        out['rolloff_state'] = gsv('RollOffState')
        out['winner_name'] = gsv('WinnerName')
    out['callouts'] = rec.calls
    for i, w in enumerate(worlds()):
        await shot(w, 'zt_%s_end%d' % (MODE, i), 1280)
finally:
    stop_pie(1)
    for k, v in _keep.items(): _st.set_editor_property(k, v)
out
