# Back on the board after a minigame (22 December 2026). Run from a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_return.py
# The Crater, host + one client. Ends round 1 at once, ends the minigame after a few seconds and follows the return:
#  - the opening camera's focus (GS IntroFocus) is the first roller's space, not the cookie jar, and neither camera
#    looks at the jar on the way down (smallest angle between each camera's view and the jar, every 0.1 s);
#  - the minigame's payout (PS ShardPayout) flies into each ball on both machines once the fly-through is over
#    (BP_BoardShardBurst, a gain of that many shards), with a capture mid-flight.
# Writes Saved/MpTest/board_return.json and board_return_*.png.
import json, math
config = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(config, k) for k in ('client_window_width', 'client_window_height')}
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
config.set_editor_property('client_window_width', 1280)
config.set_editor_property('client_window_height', 718)
log = {'events': []}


def gi():
    return u.GameplayStatics.get_game_instance(srv())


def bursts(w):
    return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'ShardBurst' in a.get_class().get_name()]


def jar_angle(w):
    pc = u.GameplayStatics.get_player_controller(w, 0)
    jar = gp(gs(w), 'JarSpace')
    if not pc or not jar or jar == 'ERR':
        return None
    cam = pc.player_camera_manager
    eye, fwd = cam.get_camera_location(), cam.get_camera_rotation().get_forward_vector()
    d = jar.get_actor_location() + V(0, 0, 200) - eye
    n = d.length() or 1
    return round(math.degrees(math.acos(max(-1, min(1, (d.x * fwd.x + d.y * fwd.y + d.z * fwd.z) / n)))), 1)


try:
    await start_board_pie(2, 1, 3, 4)
    g = gm()
    g.set_editor_property('RollWait', 0.)
    await roll_for_order()
    jar0 = gsv('JarSpace')
    log['jar_before'] = jar0.get_actor_label() if jar0 else None
    g.call_method('ClearTurnTimers')
    g.call_method('EndBoardRound')
    # the minigame: end it after 5 s, press for any roll-off
    t, finished = 0.0, False
    while t < 120:
        await asyncio.sleep(.25)
        t += .25
        try:
            w = srv()
        except StopIteration:
            continue
        m = w.get_name()
        if m == 'Transition' or not gm() or not gs():
            continue
        if 'Board_' in m and finished:
            break
        if 'Board_' not in m:
            ph = gsv('Phase')
            if ph == 0 and t > 10:
                gm().call_method('StartMatch'); gm().call_method('StartRound')
            if ph == 1 and not finished:
                await asyncio.sleep(5)
                gm().call_method('FinishMinigame')
                finished = True
                log['events'].append((t, 'minigame', m))
            if ph == 2:
                for x in worlds():
                    kick(x, ['SpaceBar'], .1)
    assert finished, 'no minigame'
    # back on the board: sample both machines until the first roll
    samples = []
    host = None
    for i in range(500):
        await asyncio.sleep(.1)
        try:
            host = srv()
        except StopIteration:
            continue
        if 'Board_' not in host.get_name() or not gs() or len(worlds()) < 2:
            continue
        client = next(x for x in worlds() if x != host)
        s = gs()
        row = {'t': round(i * .1, 1), 'stage': gp(s, 'Stage'), 'intro_end': round(gp(s, 'IntroEnd') - gp(s, 'IntroAt'), 2) if gp(s, 'IntroEnd') else 0,
               'left': round(gp(s, 'IntroEnd') - s.get_server_world_time_seconds(), 2) if gp(s, 'IntroEnd') else None,
               'jar_deg': {'host': jar_angle(host), 'client': jar_angle(client)},
               'bursts': {'host': [(gp(b, 'Count'), gp(b, 'Gain')) for b in bursts(host)], 'client': [(gp(b, 'Count'), gp(b, 'Gain')) for b in bursts(client)]}}
        samples.append(row)
        if 'focus' not in log and gp(s, 'IntroEnd'):
            tp = gp(s, 'TurnPlayer')
            f = gp(s, 'IntroFocus')
            log['focus'] = {'focus': [round(f.x), round(f.y)], 'first_space': gp(tp, 'Space').get_actor_label(),
                            'to_first': round((gp(tp, 'Space').get_actor_location() - f).length()),
                            'to_jar': round((gp(s, 'JarSpace').get_actor_location() - f).length()) if gp(s, 'JarSpace') else None,
                            'payouts': [(gp(p, 'BallIndex'), gp(p, 'ShardPayout'), gp(p, 'MatchPoints')) for p in gp(s, 'Order')],
                            'glide': gp(s, 'IntroGlide'), 'hold': gp(s, 'IntroHold'), 'orbit': gp(s, 'IntroOrbit')}
        if row['bursts']['client'] and 'burst_shot' not in log:
            await asyncio.sleep(.3)
            log['burst_shot'] = [await shot(client, 'board_return_payout_client', 1280), await shot(host, 'board_return_payout_host', 1280)]
        if row['stage'] == 1 and row['left'] is not None and row['left'] < -2:
            break
    log['samples'] = samples
    intro = [r for r in samples if r['left'] is not None and r['left'] > 0]
    log['min_jar_deg_during_intro'] = {k: min((r['jar_deg'][k] for r in intro if r['jar_deg'][k] is not None), default=None) for k in ('host', 'client')}
    log['bursts_seen'] = {k: sorted({tuple(b) for r in samples for b in r['bursts'][k]}) for k in ('host', 'client')}
    log['first_burst_left'] = next((r['left'] for r in samples if r['bursts']['client']), None)
    with open(SHOTS + 'board_return.json', 'w') as fp:
        json.dump(log, fp, default=str)
    result = {k: v for k, v in log.items() if k != 'samples'}
finally:
    if worlds():
        stop_pie()
    for k, v in dims.items():
        config.set_editor_property(k, v)
result
