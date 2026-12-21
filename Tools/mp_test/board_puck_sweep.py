# Disc labels must read upright from every viewer's camera (board_features item A, 21 Dec 2026).
# Run from a clean Lobby:  python Tools/mp_test/run.py Tools/mp_test/board_puck_sweep.py
# Set MODE 1 for The Crater (jars), 0 for Magma Foundry (race). Host + client window, plus a split-screen seat on the
# client. The turn player is placed on space after space; at each stop, for every viewer (host, client, split seat),
# each numbered disc on screen is checked: its numeral's up (the puck mesh's +X, the top of the "3") must point up the
# screen within LIMIT degrees. Then the game is paused and the same is checked again. The script only measures, so it
# also serves as the reproduction sweep before the fix. Writes Saved/MpTest/puck_sweep<MODE>.json and a few shots.
import json, math
MODE = 1
LIMIT = 60.0
PREFIX = 'puck_sweep%d' % MODE
config = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(config, k) for k in ('client_window_width', 'client_window_height')}
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
config.set_editor_property('client_window_width', 1280)
config.set_editor_property('client_window_height', 718)
NUMBERED = ('Blue', 'Red', 'Loss', 'Yellow')


def pucks(w):
    out = []
    for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor):
        if 'BoardSpace' not in a.get_class().get_name():
            continue
        c = gp(a, 'Mesh')
        if c == 'ERR' or not c.static_mesh:
            continue
        if c.static_mesh.get_name().split('_')[-1] in NUMBERED:
            out.append((a, c))
    return out


def screen(pc, p):
    r = u.GameplayStatics.project_world_to_screen(pc, p, True)
    if isinstance(r, tuple):
        r = next((x for x in r if isinstance(x, u.Vector2D)), None)
    return r


def check(pc, items, tag, where, bad, counts):
    size = pc.get_viewport_size()
    sx, sy = (size[0], size[1]) if isinstance(size, tuple) else (size.x, size.y)
    eye = pc.player_camera_manager.get_camera_location()
    for a, c in items:
        top = c.get_world_location() + V(0, 0, 29.5)
        if (top - eye).length() > 9000:
            continue
        s0 = screen(pc, top)
        s1 = screen(pc, top + c.get_forward_vector() * 25.0)
        if not s0 or not s1 or not (0 <= s0.x <= sx and 0 <= s0.y <= sy):
            continue
        dx, dy = s1.x - s0.x, s1.y - s0.y
        if math.hypot(dx, dy) < 2:
            continue
        ang = abs(math.degrees(math.atan2(dx, -dy)))   # 0 = numeral up points up the screen
        counts[tag] = counts.get(tag, 0) + 1
        if ang > LIMIT:
            bad.append((where, tag, a.get_actor_label(), round(ang)))


result = None
try:
    await start_board_pie(2, MODE, 3, 6)
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 180.)
    host = srv()
    client = next(w for w in worlds() if w != host)
    u.GameplayStatics.create_player(client, -1, True)
    viewers = [(host, 0, 'host'), (client, 0, 'client'), (client, 1, 'split')]
    bad, counts = [], {}
    await asyncio.sleep(.5)
    items = {w: pucks(w) for w in (host, client)}
    # the intro fly-through (stage 12, server-timed): the camera circles the board
    for i in range(200):
        if gsv('Stage') != 12 or (gsv('IntroEnd') > 0 and gs().get_server_world_time_seconds() > gsv('IntroEnd') + .3):
            break
        for w, seat, tag in viewers:
            pc = u.GameplayStatics.get_player_controller(w, seat)
            if pc:
                check(pc, items[w], tag + '_intro', 'intro%d' % i, bad, counts)
        if i % 16 == 3:
            await shot(client, '%s_intro_%d' % (PREFIX, i), 1280)
        await asyncio.sleep(.25)
    # the space tour from the ready screen: the camera visits one space of each kind
    await asyncio.sleep(.5)
    me = gp(u.GameplayStatics.get_player_controller(host, 0), 'player_state')
    g.call_method('RequestTour', (me,))
    for i in range(200):
        await asyncio.sleep(.25)
        if not gsv('TourSpot'):
            break
        for w, seat, tag in viewers:
            pc = u.GameplayStatics.get_player_controller(w, seat)
            if pc:
                check(pc, items[w], tag + '_tour', 'tour_' + gsv('TourSpot').get_actor_label(), bad, counts)
        if i % 15 == 8:
            await shot(client, '%s_tour_%d' % (PREFIX, i), 1280)
    await roll_for_order()
    g.call_method('ClearTurnTimers')
    for _ in range(60):
        if len(gsv('Order')) == 3:
            break
        await asyncio.sleep(.15)
    g.call_method('ClearTurnTimers')
    spaces = list(gp(g, 'SpaceList'))
    if MODE:
        # the new jar's reveal: the camera flies to the jar
        g.call_method('DevJar', (spaces[40],))
        for i in range(14):
            await asyncio.sleep(.25)
            for w, seat, tag in viewers:
                pc = u.GameplayStatics.get_player_controller(w, seat)
                if pc:
                    check(pc, items[w], tag + '_jarshot', 'jar%d' % i, bad, counts)
            if i == 6:
                await shot(client, PREFIX + '_jarshot', 1280)
        await asyncio.sleep(1.5)
    stops = spaces[::3]
    for turn in range(2):          # the host's ball and then another player's ball takes the turn
        player = gsv('TurnPlayer')
        for i, sp in enumerate(stops):
            g.call_method('DevPlace', (player, sp))
            await asyncio.sleep(1.0)
            for w, seat, tag in viewers:
                pc = u.GameplayStatics.get_player_controller(w, seat)
                if pc:
                    check(pc, items[w], tag, sp.get_actor_label(), bad, counts)
            if i % 12 == 0:
                await shot(client, '%s_%d_%s' % (PREFIX, turn, sp.get_actor_label()), 1280)
            if i % 9 == 4:
                u.GameplayStatics.set_game_paused(host, True)
                await asyncio.sleep(.6)
                for w, seat, tag in viewers:
                    pc = u.GameplayStatics.get_player_controller(w, seat)
                    if pc:
                        check(pc, items[w], tag + '_paused', sp.get_actor_label(), bad, counts)
                u.GameplayStatics.set_game_paused(host, False)
                await asyncio.sleep(.3)
        g.call_method('ClearTurnTimers')
        g.call_method('EndTurn')
        for _ in range(100):
            if gsv('Stage') == 1:
                break
            await asyncio.sleep(.05)
        g.call_method('ClearTurnTimers')
    with open(SHOTS + PREFIX + '.json', 'w') as fp:
        json.dump({'limit': LIMIT, 'checked': counts, 'bad': bad}, fp)
    result = {'checked': counts, 'bad': len(bad), 'worst': sorted(bad, key=lambda b: -b[3])[:12]}
finally:
    if worlds():
        stop_pie()
    for k, v in dims.items():
        config.set_editor_property(k, v)
result
