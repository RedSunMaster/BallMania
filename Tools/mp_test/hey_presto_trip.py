"""Hey Presto reached the way players reach it, two windows, from a clean Lobby with play stopped:
    (echo "TRIP='showdown'"; cat Tools/mp_test/hey_presto_trip.py) > x.py; python Tools/mp_test/run.py x.py      or TRIP='board'
The lobby's own menu picks the game, one real swap is watched, points are given, the round is ended early and the way out is checked.
The board trip ends in a tie. The definition is enabled in memory only and put back. Saves nothing."""
import json, math, time
from pathlib import Path
G = u.GameplayStatics; HERE = '/Game/BallMania/Minigames/HeyPresto/HeyPresto'; OUT = Path('G:/Documents/Projects/BallMania/Saved/new_games/hey-presto/tests')
rec = dict(trip=TRIP, notes=[], failures=[]); ix = lambda p: gp(gp(p, 'player_state'), 'BallIndex')


def check(ok, *a):
    if not ok: rec['failures'].append([str(x)[:250] for x in a])
async def until(f, limit, what):
    end = time.monotonic()+limit
    while True:
        try:
            if f(): return
        except Exception: pass          # between two maps
        assert time.monotonic() < end, 'waited too long: '+what
        await asyncio.sleep(.05)


async def choose():
    pc = G.get_player_controller(srv(), 0); pc.call_method('ToggleHostMenu'); menu = gp(pc, 'HostMenu')
    menu.call_method('ChooseMode', (1 if TRIP == 'showdown' else 3,)); menu.call_method('EnterRules'); menu.call_method('OpenShelf')
    for i, game in enumerate(list(gp(menu, 'FilteredGames'))):
        if i and not i % 2: menu.call_method('CyclePage', (1,))
        if gp(game, 'MapPath') != HERE: menu.call_method('PickGame', (3*(i % 2),))
    gi = G.get_game_instance(srv()); left = [gp(x, 'MapPath') for x in gp(gi, 'All') if x not in gp(gi, 'Excluded')]; assert left == [HERE], left
    pc.call_method('ToggleHostMenu'); gm().call_method('StartMatch')


async def board_order():
    await until(lambda: len(worlds()) == 2 and all('Board_' in w.get_name() and gs(w) for w in worlds()), 60, 'the board'); await asyncio.sleep(2)
    await until(lambda: gsv('Stage') in (1, 13) or (gsv('Stage') == 12 and gsv('IntroEnd') > 0), 40, 'board intro')
    if gsv('Stage') == 12: gm().call_method('DevReadyAll')
    await until(lambda: gsv('Stage') in (1, 13), 40, 'board opening')
    if gsv('Stage') == 13:
        for i, p in enumerate(list(gsv('Order'))): gm().call_method('DevOpening', (p, 6-i))
        await until(lambda: gsv('Stage') == 1, 40, 'first turn')
    gm().call_method('ClearTurnTimers'); gm().call_method('EndBoardRound')


async def trip():
    assert not worlds() and u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() == 'Lobby'
    st = u.get_default_object(u.LevelEditorPlaySettings); before = {k: gp(st, k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}
    d = u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_HeyPresto'); assert d; was_on = gp(d, 'Enabled')
    log = max((Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))/'Logs').glob('BallMania.log'), key=lambda p: p.stat().st_mtime); at0 = log.stat().st_size
    try:
        d.set_editor_property('Enabled', True); assert await start_pie(2, 40); await asyncio.sleep(1); await choose()
        if TRIP == 'board': await board_order()
        await until(lambda: len(worlds()) == 2 and all(w.get_name().endswith('HeyPresto') and mypawn(w) for w in worlds()), 60, 'Hey Presto'); await asyncio.sleep(1)
        rec['notes'].append(['arrived', [w.get_name() for w in worlds()], 'phase', gsv('Phase')])
        if gsv('Phase') != 1 and gp(gs(), 'LobbyOpen') is True: gm().call_method('StartMatch')
        await asyncio.sleep(1)
        if gsv('Phase') == 0: gm().call_method('StartRound')
        await until(lambda: gsv('Phase') == 1, 60, 'the round')
        await until(lambda: gp(gm(), 'GateId') > 0 and not gp(gm(), 'Resolved'), 15, 'a swap announced'); at = gp(gm(), 'GateAt')
        now = lambda: gs().get_server_world_time_seconds(); balls = lambda w: {ix(p): r1(p.get_actor_location()) for p in chars(w, 'BP_HP_Ball') if gp(p, 'player_state')}
        await until(lambda: now() > at-.1, 20, 'the swap'); a = balls(srv()); await until(lambda: now() > at+1, 5, 'after it'); b = {w: balls(w) for w in worlds()}
        i, j = sorted(a); far = lambda p, q: math.dist(p, q); rec['notes'].append(['before', a, 'after', list(b.values())])
        for q in b.values(): check(set(q) == {i, j} and far(q[i], a[j]) < 40 and far(q[j], a[i]) < 40, 'the swap did not exchange places', a, q)
        gm_, sc = gm(), gp(gm(), 'Score')
        if TRIP == 'showdown': sc.call_method('AddScore', (G.get_player_controller(srv(), 0), 3))
        now0 = {gp(p, 'BallIndex'): gp(p, 'Points') for p in gsv('player_array')}; gm().call_method('FinishMinigame'); await asyncio.sleep(.8)
        rows = [sorted((gp(p, 'BallIndex'), gp(p, 'Points'), gp(p, 'Placement'), str(gp(p, 'ResultText'))) for p in gp(gs(w), 'player_array')) for w in worlds()]
        rec['notes'].append(['points', now0, 'results', rows]); check(rows[0] == rows[1], 'windows disagree', rows); check(not gp(gm_, 'bLive'), 'swaps still running in the results')
        if TRIP == 'showdown':
            await asyncio.sleep(1); mp = sorted((gp(p, 'MatchPoints') for p in gsv('player_array')), reverse=True); rec['notes'].append(['match points', mp]); check(mp == [10, 7], 'match points', mp)
        else:
            check(now0[i] == now0[j], 'not the tie it was meant to be', now0); places = [r[2] for r in rows[0]]; check(places == [1, 1], 'a tie does not share first', places); rec['notes'].append(['roll-off', gsv('RollOffState')])
            t = time.monotonic()
            while time.monotonic()-t < 75 and not (len(worlds()) == 2 and all('Board_' in w.get_name() and gs(w) for w in worlds())):
                try:
                    if gsv('RollOffState') == 2: [gp(gm(), 'RollOff').call_method('ThrowFor', (p,)) for p in gsv('player_array') if gp(p, 'bRollWaiting')]
                except Exception: pass
                await asyncio.sleep(1)
            await until(lambda: all('Board_' in w.get_name() and gp(gs(w), 'BoardRound') == 2 for w in worlds()), 45, 'back on the board'); await asyncio.sleep(3)
            rec['notes'].append(['back', [(w.get_name(), gp(gs(w), 'BoardRound'), sorted((gp(p, 'BallIndex'), gp(p, 'Bonus'), gp(p, 'MatchPoints')) for p in gp(gs(w), 'player_array'))) for w in worlds()]])
            paid = sorted(gp(p, 'Bonus') for p in gp(gs(srv()), 'player_array')); check(paid == [0, 6], 'the dice should leave one winner paid and one not', paid)
    except Exception as e: rec['failures'].append(repr(e)[:400])
    finally:
        d.set_editor_property('Enabled', was_on)
        if worlds():
            stop_pie()
            while worlds(): await asyncio.sleep(.2)
        for k, v in before.items(): st.set_editor_property(k, v)
        with log.open('rb') as f: f.seek(at0); t = f.read().decode('utf8', 'ignore')
        bad = [l for l in t.splitlines() if 'Blueprint Runtime Error' in l or 'Accessed None' in l]
        shared = [l for l in bad if l.rsplit('Blueprint:', 1)[-1].strip().startswith(('BP_Minigame_PC', 'WBP_MinigameHUD'))]          # known, not this game's: a player state being destroyed as the map changes
        own = [l for l in bad if l not in shared]; rec['shared_errors'] = len(shared); rec['script_errors'] = [len(own), sorted({l[-300:] for l in own})[:6]]; check(not own, 'script errors', rec['script_errors'])
        rec['passed'] = not rec['failures']; (OUT/f'trip-{TRIP}.json').write_text(json.dumps(rec, indent=1, default=str))
    return json.dumps(rec, default=str)
await trip()
