# Board opening flow (21 Dec 2026): no briefing flash on travel, a smooth fly-through on host and client, no time
# limits on the ready screen, the roll for turn order, rolls and forks. Run from a clean Lobby:
#     python Tools/mp_test/run.py Tools/mp_test/board_flow.py
# Writes Saved/MpTest/flow.json (per-frame camera and briefing samples) and flow_*.png.
import json, math, time
PLAYERS = 2
MODE = 1
LAG = 150

BRIEF = u.load_class(None, '/Game/BallMania/UI/WBP_Briefing.WBP_Briefing_C')


def briefs():
    """Every briefing widget that is on screen and not collapsed, by world."""
    seen = []
    for o in u.ObjectIterator(BRIEF):
        try:
            if not o.is_in_viewport():
                continue
            whole = o.get_editor_property('Whole')
            vis = str(whole.get_visibility()) if whole else '?'
            if 'COLLAPSED' in vis.upper() or 'HIDDEN' in vis.upper():
                continue
            pc = o.get_owning_player()
            seen.append((o.get_world().get_name() if o.get_world() else '?', pc.get_class().get_name() if pc else None, vis))
        except Exception as e:
            seen.append(('err', str(e)[:80]))
    return seen


def cam(w):
    m = u.GameplayStatics.get_player_camera_manager(w, 0)
    if not m:
        return None
    l, r = m.get_camera_location(), m.get_camera_rotation()
    return (round(l.x, 1), round(l.y, 1), round(l.z, 1), round(r.pitch, 2), round(r.yaw, 2))


log = {'travel': [], 'intro': [], 'checks': {}}
t0 = time.time()
assert not worlds(), 'PIE running'
if u.EditorLevelLibrary.get_editor_world().get_name() != 'Lobby':
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unsaved editor map'
    L.load_level('/Game/BallMania/Lobby/Lobby')
assert await start_pie(PLAYERS)
await asyncio.sleep(1.0)
try:
    gi = u.GameplayStatics.get_game_instance(srv())
    gi.call_method('SetBoardMode', (MODE, 3))
    set_lag(LAG, False)  # packet lag on every machine: the client's clock must still play the shots smoothly
    board = 'Board_MagmaLoop' if MODE else 'Board_MagmaFoundry'
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Board/Maps/' + board)
    # 1. every frame through travel and the first seconds on the board: no briefing may be visible
    t1 = time.time()
    while time.time() - t1 < 8:
        ws = worlds()
        cs = []
        for w in ws:
            try:
                g0 = u.GameplayStatics.get_game_state(w)
                cs.append((cam(w), g0.get_server_world_time_seconds() if g0 else None))
            except Exception:
                cs.append(None)
        log['travel'].append((round(time.time() - t1, 3), [w.get_name() for w in ws], briefs(), cs))
        await asyncio.sleep(0)
    flashes = [s for s in log['travel'] if s[2]]
    log['checks']['briefing_frames'] = len(flashes)
    log['checks']['briefing_first'] = flashes[:5]
    assert len(worlds()) == PLAYERS and all(board in w.get_name() for w in worlds()), [w.get_name() for w in worlds()]
    host = srv()
    client = next(w for w in worlds() if w != host)
    # 2. the fly-through: sample both cameras every frame until it ends, plus a few seconds after
    g = gs()
    for _ in range(200):
        if gp(g, 'IntroEnd') > 0:
            break
        await asyncio.sleep(0.05)
    ia, ie = gp(g, 'IntroAt'), gp(g, 'IntroEnd')
    log['checks']['intro'] = dict(at=ia, end=ie, len=round(ie - ia, 2), orbit=gp(g, 'IntroOrbit'), glide=gp(g, 'IntroGlide'),
                                 hold=gp(g, 'IntroHold'), sweep=gp(g, 'IntroSweep'), startyaw=gp(g, 'IntroStartYaw'),
                                 radius=gp(g, 'MapRadius'), stage=gp(g, 'Stage'))
    shots = {}
    t1 = time.time()
    while True:
        now = g.get_server_world_time_seconds()
        el = now - ia
        log['intro'].append((round(el, 3), cam(host), cam(client), gp(g, 'Stage'), u.GameplayStatics.get_time_seconds(host)))
        for mark in (0.5, 3, 6, 9, 12, 15, 18, 21):
            if el >= mark and mark not in shots and mark < ie - ia + 3:
                shots[mark] = 1
                asyncio.ensure_future(shot(client, 'flow_intro_%04.1f_client' % mark, 640))
        if now > ie + 3 or time.time() - t1 > 60:
            break
        await asyncio.sleep(0)
    # 3. the ready screen has no time limit: wait 12 s, nothing may start
    await asyncio.sleep(1.0)
    await shot(host, 'flow_ready_host', 960)
    await shot(client, 'flow_ready_client', 960)
    await asyncio.sleep(11)
    log['checks']['stage_after_wait_ready'] = gp(g, 'Stage')
    await key(host, ['SpaceBar'])
    await asyncio.sleep(2)
    log['checks']['stage_after_host_ready'] = gp(g, 'Stage')
    await shot(client, 'flow_ready_waiting_client', 960)
    await key(client, ['SpaceBar'])
    for _ in range(100):
        if gp(g, 'Stage') == 13:
            break
        await asyncio.sleep(0.1)
    log['checks']['stage_after_both_ready'] = gp(g, 'Stage')
    # 4. the roll for turn order: 12 s idle, then each player rolls
    await asyncio.sleep(12)
    log['checks']['opening_faces_after_wait'] = [gp(p, 'OpeningFace') for p in gp(g, 'Order')]
    log['checks']['stage_after_wait_13'] = gp(g, 'Stage')
    await shot(host, 'flow_dice_host', 960)
    await key(host, ['SpaceBar'])
    await asyncio.sleep(4)
    log['checks']['stage_after_one_roll'] = gp(g, 'Stage')
    await key(client, ['SpaceBar'])
    for _ in range(200):
        if gp(g, 'Stage') == 13 and all(gp(p, 'OpeningFace') == 0 for p in gp(g, 'Order')):
            # a tie: both roll again
            await asyncio.sleep(1.0)
            await key(host, ['SpaceBar'])
            await key(client, ['SpaceBar'])
        if gp(g, 'Stage') == 1:
            break
        await asyncio.sleep(0.1)
    log['checks']['stage_first_turn'] = gp(g, 'Stage')
    # 5. a turn roll has no time limit: 15 s idle
    await asyncio.sleep(15)
    log['checks']['stage_after_wait_turn'] = gp(g, 'Stage')
    log['checks']['deadline'] = gp(g, 'StageDeadline')
    await shot(host, 'flow_turn_host', 960)
    # 6. positive control for the briefing check: a minigame does show it
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Maps/Sumo/Sumo')
    t1 = time.time()
    ctl = []
    while time.time() - t1 < 10:
        b = briefs()
        if b:
            ctl.append((round(time.time() - t1, 2), b))
        await asyncio.sleep(0.05)
    log['checks']['control_sumo_briefing_samples'] = len(ctl)
    log['checks']['control_first'] = ctl[:1]
finally:
    stop_pie()
log['checks']['secs'] = round(time.time() - t0)
open(SHOTS + 'flow.json', 'w').write(json.dumps(log))
log['checks']
