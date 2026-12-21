# Fork arrows on the board (board_features item B, 21 Dec 2026). Run from a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_fork_arrows.py
# MODE 1 checks The Crater (jars), 0 Magma Foundry (race). Host + a client with 75 ms lag + a split-screen seat on the
# client. Checks, on every machine:
#  - the highlight starts on the way to the jar (race: toward the temple): GS ForkPick == the lower ExitCost;
#  - both arrows show, the highlighted one larger; watchers see the same highlight;
#  - a pill by each arrow (WBP_ForkTag in every local player's board HUD, split seat included) names the way and
#    gives the spaces to the jar (racing: "n TO THE TEMPLE"), the highlighted one with the yellow rim;
#  - the HUD shows only "{jump} GO" to the turn player and nothing to anyone else (no key bar, no labels);
#  - no time limit: the fork waits 6 s untouched;
#  - real input from the client window: a d-pad push toward the other arrow on screen moves the highlight (at once on
#    the client, then on the server), Q swaps back, {jump} goes the highlighted way;
#  - the split-screen seat's HUD and choice (its turn is driven through its own controller's server RPC: the input
#    tool only reaches seat 0).
# Writes Saved/MpTest/fork_arrows<MODE>.json and fork_*.png.
import json, math
MODE = 1
PREFIX = 'fork_arrows%d' % MODE
config = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(config, k) for k in ('client_window_width', 'client_window_height')}
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
config.set_editor_property('client_window_width', 1280)
config.set_editor_property('client_window_height', 718)
log = {}


async def until(f, n=200):
    for _ in range(n):
        if f():
            return True
        await asyncio.sleep(.05)
    return False


def pc_of(w, seat=0):
    return u.GameplayStatics.get_player_controller(w, seat)


def best_way(fork):
    nxt, alt = gp(fork, 'Next'), gp(fork, 'AltNext')
    if MODE:
        d = list(gsv('Distances'))
        return int(d[gp(alt, 'Index')] < d[gp(nxt, 'Index')])
    return int(gp(alt, 'ToGoal') < gp(nxt, 'ToGoal'))


def arrows(w):
    fa = gp(gs(w), 'ForkArrows')
    return [gp(fa, 'Arrow0'), gp(fa, 'Arrow1')], fa


def screen(pc, p):
    r = u.GameplayStatics.project_world_to_screen(pc, p, True)
    if isinstance(r, tuple):
        r = next((x for x in r if isinstance(x, u.Vector2D)), None)
    return r


def server_ps(w, seat):
    # a client's own PlayerState is a replica: find the server's by BallIndex
    pid = gp(gp(pc_of(w, seat), 'player_state'), 'BallIndex')
    return next(p for p in gsv('player_array') if gp(p, 'BallIndex') == pid)


async def take_turn(ps):
    for _ in range(6):
        await until(lambda: gsv('Stage') == 1)
        gm().call_method('ClearTurnTimers')
        if gsv('TurnPlayer') == ps:
            return
        gm().call_method('EndTurn')
    raise AssertionError('turn never reached ' + str(ps))


try:
    await start_board_pie(2, MODE, 3, 8)
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 180.)
    g.set_editor_property('ForkWait', 0.)
    await roll_for_order()
    host = srv()
    client = next(w for w in worlds() if w != host)
    u.GameplayStatics.create_player(client, -1, True)
    assert await until(lambda: len(gsv('Order')) == 3, 100)
    set_lag(75, False)
    spaces = list(gp(g, 'SpaceList'))
    if MODE:
        g.call_method('DevJar', (spaces[22],))
        before = spaces[40]
        fork = gp(before, 'Next')
        await asyncio.sleep(3.4)
    else:
        fork = next(s for s in spaces if gp(s, 'Kind') == 5)
        before = gp(fork, 'Prev')
    seats = [(client, 0, 'client'), (client, 1, 'split')]
    for w, seat, tag in seats:
        ps = server_ps(w, seat)
        await take_turn(ps)
        # a real move onto the fork with one step left (as crater_network.py does)
        g.call_method('ClearTurnTimers')
        g.call_method('DevPlace', (ps, before))
        g.call_method('Forward', ('', 2, ''))
        g.call_method('BeginMove')
        assert await until(lambda: gsv('Stage') == 4, 200), ('no fork', gsv('Stage'))
        assert gsv('ForkSpace') == fork and gsv('MovesLeft') == 1, (str(gsv('ForkSpace')), gsv('MovesLeft'))
        best = best_way(fork)
        assert gsv('ForkPick') == best, (tag, gsv('ForkPick'), best)
        await asyncio.sleep(.8)                         # grow in, replicate
        for peer in (host, client):
            (a0, a1), fa = arrows(peer)
            assert a0.is_visible() and a1.is_visible(), (tag, peer.get_name())
            big = a1 if best else a0
            small = a0 if best else a1
            assert big.get_world_scale().x > small.get_world_scale().x, (tag, peer.get_name())
        # the pills: drawn by each local player's own board HUD, so every seat (split screen included) has them
        for w2, s2, t2 in [(host, 0, 'host')] + seats:
            hud = gp(pc_of(w2, s2), 'BoardHUD')
            for k in (0, 1):
                wid = gp(hud, 'ForkTag%d' % k)
                succ = gp(fork, 'AltNext' if k else 'Next')
                n = 1 + (list(gsv('Distances'))[gp(succ, 'Index')] if MODE else gp(succ, 'ToGoal'))
                want = (str(n) if MODE else '%d TO THE TEMPLE' % n)
                assert wid.is_visible(), (t2, k, 'pill hidden')
                assert str(gp(gp(wid, 'Name'), 'text')) == str(gp(fork, 'AltLabel' if k else 'NextLabel')), (t2, k, str(gp(gp(wid, 'Name'), 'text')))
                assert str(gp(gp(wid, 'Number'), 'text')) == want, (t2, k, str(gp(gp(wid, 'Number'), 'text')), want)
                assert (gp(wid, 'Highlight').get_render_opacity() > .5) == (k == best), (t2, k, best)
        lines = {}
        for w2, s2, t2 in [(host, 0, 'host')] + seats:
            lines[t2] = gp(gp(pc_of(w2, s2), 'BoardHUD'), 'Line')
        assert lines[tag] == '{jump} GO' and all(v == '' for k, v in lines.items() if k != tag), lines
        await asyncio.sleep(1.5)                        # let the camera settle on the fork view
        await shot(client, PREFIX + '_' + tag + '_start', 1280)     # keyboard icons until a pad is used
        await shot(host, PREFIX + '_' + tag + '_watch', 1280)
        await asyncio.sleep(6)                          # no time limit
        assert gsv('Stage') == 4 and gsv('ForkPick') == best
        entry = {'best': best, 'lines': lines}
        # what stands between this player's camera and the fork (the race fork sits under a cliff)
        cpc = pc_of(w, seat)
        look, goal = gp(cpc, 'CamLook'), gp(cpc, 'CamGoal')
        camloc = cpc.player_camera_manager.get_camera_location()
        entry['cam'] = {'look': [round(v) for v in (look.x, look.y, look.z)], 'goal': [round(v) for v in (goal.x, goal.y, goal.z)],
                        'at': [round(v) for v in (camloc.x, camloc.y, camloc.z)]}
        for ch, q in (('camera', u.TraceTypeQuery.TRACE_TYPE_QUERY2), ('visibility', u.TraceTypeQuery.TRACE_TYPE_QUERY1)):
            hit = u.SystemLibrary.line_trace_single(w, look, camloc, q, False, [], u.DrawDebugTrace.NONE, True)
            entry['cam'][ch] = None
            if hit:
                parts = u.GameplayStatics.break_hit_result(hit)
                entry['cam'][ch] = [str(p.get_name()) if hasattr(p, 'get_name') else None for p in parts if isinstance(p, (u.Actor, u.PrimitiveComponent))]
        pc = pc_of(client)
        if seat == 0:
            pc = pc_of(client)
            c = screen(pc, fork.get_actor_location())
            dirs = []
            for k in (0, 1):
                (a0, a1), _ = arrows(client)
                p = screen(pc, (a0 if k == 0 else a1).get_world_location())
                v = (p.x - c.x, p.y - c.y)
                n = math.hypot(*v) or 1
                dirs.append((v[0] / n, v[1] / n))
            want = 1 - best
            pushed = None
            for name, k in (('Gamepad_DPad_Right', (1, 0)), ('Gamepad_DPad_Left', (-1, 0)), ('Gamepad_DPad_Up', (0, -1)), ('Gamepad_DPad_Down', (0, 1))):
                da = dirs[0][0] * k[0] + dirs[0][1] * k[1]
                db = dirs[1][0] * k[0] + dirs[1][1] * k[1]
                if max(da, db) > .2 and int(db > da) == want:
                    pushed = name
                    break
            await key(client, [pushed or 'Q'])
            assert await until(lambda: gp(arrows(client)[1], 'LocalPick') == want, 10), 'client highlight'
            assert await until(lambda: gsv('ForkPick') == want), ('server highlight', want, gsv('ForkPick'), gp(pc, 'ForkHover'), gp(pc, 'ForkSent'), gp(arrows(client)[1], 'LocalPick'), pushed, gsv('Stage'))
            assert await until(lambda: gp(gs(host), 'ForkPick') == want)
            await asyncio.sleep(.5)
            await shot(host, PREFIX + '_moved_watch', 1280)
            # prompts follow the last device: a stick push makes this player's icons the pad's (it may also move the
            # highlight; Q below puts it back on the best way before going)
            await key(client, ['Gamepad_LeftX'], .4)
            await asyncio.sleep(.4)
            await shot(client, PREFIX + '_pad_glyphs', 1280)
            entry['pad'] = gp(pc, 'bUsingGamepad')
            for _ in range(2):
                if gsv('ForkPick') != best:
                    await key(client, ['Q'])
                    await until(lambda: gsv('ForkPick') == best, 40)
            assert gsv('ForkPick') == best, 'Q swap'
            await key(client, ['SpaceBar'])
            entry['pushed'] = pushed
        else:
            pc_of(client, 1).call_method('Server_Fork', (best,))
        assert await until(lambda: gsv('Stage') != 4, 100), 'fork not taken'
        target = gp(fork, 'AltNext') if best else gp(fork, 'Next')
        assert await until(lambda: gp(ps, 'Space') != fork, 100)
        entry['went'] = gp(ps, 'Space').get_actor_label()
        assert gp(ps, 'Space') == target, (tag, entry['went'], target.get_actor_label())
        entry['expected_first'] = target.get_actor_label()
        log[tag] = entry
        await asyncio.sleep(.6)
        for peer in (host, client):
            (a0, a1), _ = arrows(peer)
            assert not a0.is_visible() and not a1.is_visible(), ('arrows left up', peer.get_name())
        await until(lambda: gsv('Stage') in (1, 5, 6), 200)
        g.call_method('ClearTurnTimers')
        g.call_method('EndTurn')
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
