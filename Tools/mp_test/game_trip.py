"""One game reached the way players reach it, host and one client: Lobby, the host's own menu, a showdown or the board race, the game, and
out again. Used by `button_it_hold.py trip` and `polar_no_landing.py --trip`; not run by itself. The way in and out is the one from
hey_presto_trip.py, which has run in the editor. Saves nothing: the game must already be enabled.

A test gives a body with `async def inside(host, client)`, which plays the round and puts what is wrong in the list `bad`."""
import json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..")).replace("\\", "/")
TRAVEL = r'''
import json, math, time
from pathlib import Path
G = u.GameplayStatics
rec, bad = dict(game=GAME, trip=TRIP), []
MAP = '/Game/BallMania/Minigames/%s/%s' % (GAME, GAME)
LOGS = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())) / 'Logs'
LOG_NOW = max((p for p in LOGS.glob('BallMania*.log') if 'backup' not in p.name), key=lambda p: p.stat().st_mtime)      # a second editor writes BallMania_2.log


def log_since(at):
    with LOG_NOW.open('rb') as f:
        f.seek(at)
        return f.read().decode('utf8', 'ignore').splitlines()


async def until(f, limit, what):
    end = time.monotonic() + limit
    while True:
        try:
            if f(): return
        except Exception: pass          # between two maps
        assert time.monotonic() < end, 'waited too long: ' + what
        await asyncio.sleep(.05)


def rows(w): return sorted((gp(p, 'BallIndex'), gp(p, 'Points'), gp(p, 'Placement'), str(gp(p, 'ResultText'))) for p in gp(gs(w), 'player_array'))


async def choose():
    pc = G.get_player_controller(srv(), 0)
    pc.call_method('ToggleHostMenu')
    menu = gp(pc, 'HostMenu')
    menu.call_method('ChooseMode', (1 if TRIP == 'showdown' else 3,))
    menu.call_method('EnterRules')
    menu.call_method('OpenShelf')
    for i, game in enumerate(list(gp(menu, 'FilteredGames'))):
        if i and not i % 2: menu.call_method('CyclePage', (1,))
        if gp(game, 'MapPath') != MAP: menu.call_method('PickGame', (3 * (i % 2),))
    gi = G.get_game_instance(srv())
    left_in = [gp(x, 'MapPath') for x in gp(gi, 'All') if x not in gp(gi, 'Excluded')]
    assert left_in == [MAP], 'the menu left %s in' % left_in
    pc.call_method('ToggleHostMenu')
    gm().call_method('StartMatch')


async def board_order():
    await until(lambda: len(worlds()) == 2 and all('Board_' in w.get_name() and gs(w) for w in worlds()), 60, 'the board')
    await asyncio.sleep(2)
    await until(lambda: gsv('Stage') in (1, 13) or (gsv('Stage') == 12 and gsv('IntroEnd') > 0), 40, 'the board intro')
    if gsv('Stage') == 12: gm().call_method('DevReadyAll')
    await until(lambda: gsv('Stage') in (1, 13), 40, 'the board opening')
    if gsv('Stage') == 13:
        for i, p in enumerate(list(gsv('Order'))): gm().call_method('DevOpening', (p, 6 - i))
        await until(lambda: gsv('Stage') == 1, 40, 'the first turn')
    gm().call_method('ClearTurnTimers')
    gm().call_method('EndBoardRound')


async def trip():
    assert not worlds(), 'stop playing first'
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() == 'Lobby', 'open the Lobby map'
    settings = u.get_default_object(u.LevelEditorPlaySettings)
    keep = {k: gp(settings, k) for k in ('play_number_of_clients', 'play_net_mode', 'run_under_one_process')}
    at = LOG_NOW.stat().st_size
    try:
        assert await start_pie(2, 40), 'play did not start'
        await asyncio.sleep(1)
        await choose()
        if TRIP == 'board': await board_order()
        await until(lambda: len(worlds()) == 2 and all(w.get_name().endswith(GAME) and mypawn(w) for w in worlds()), 60, GAME)
        await asyncio.sleep(1)
        if gsv('Phase') != 1 and gsv('LobbyOpen') is True: gm().call_method('StartMatch')
        await asyncio.sleep(1)
        if gsv('Phase') == 0: gm().call_method('StartRound')
        await until(lambda: gsv('Phase') == 1, 60, 'the round')
        host = srv()
        client = next(w for w in worlds() if w != host)
        await inside(host, client)
        points = {i: p for i, p, _, _ in rows(host)}
        rec['points'] = points
        if len(set(points.values())) < 2 and gp(gm(), 'Score') != 'ERR': gp(gm(), 'Score').call_method('AddScore', (G.get_player_controller(host, 0), 3))      # forced: no dice
        gm().call_method('FinishMinigame')
        await until(lambda: all(gp(gs(w), 'Phase') == 2 for w in worlds()), 10, 'the results')
        await asyncio.sleep(1.5)
        rec['results'] = [rows(w) for w in worlds()]
        if rec['results'][0] != rec['results'][1]: bad.append('the windows show different results: %s' % rec['results'])
        if sorted(r[2] for r in rec['results'][0]) != [1, 2]: bad.append('places: %s' % rec['results'][0])
        if TRIP == 'showdown':
            rec['match_points'] = sorted((gp(p, 'MatchPoints') for p in gsv('player_array')), reverse=True)
            if rec['match_points'] != [10, 7]: bad.append('match points: %s' % rec['match_points'])
        else:
            await until(lambda: len(worlds()) == 2 and all('Board_' in w.get_name() and gp(gs(w), 'BoardRound') == 2 for w in worlds()), 60, 'the way back to the board')
            await asyncio.sleep(3)
            first = next(r[0] for r in rec['results'][0] if r[2] == 1)
            rec['paid'] = {gp(p, 'BallIndex'): gp(p, 'Bonus') for p in gsv('player_array')}
            if any(v >= rec['paid'][first] for k, v in rec['paid'].items() if k != first): bad.append('the board did not pay the winner, ball %s, more: %s' % (first, rec['paid']))
    except Exception as e: bad.append(repr(e)[:400])
    finally:
        if worlds(): stop_pie(keep['play_number_of_clients'])
        for _ in range(60):
            if not worlds(): break
            await asyncio.sleep(.2)
        for k, v in keep.items(): settings.set_editor_property(k, v)
        wrong = [l for l in log_since(at) if 'Blueprint Runtime Error' in l or 'Accessed None' in l]
        shared = [l for l in wrong if l.rsplit('Blueprint:', 1)[-1].strip().startswith(('BP_Minigame_PC', 'WBP_MinigameHUD'))]      # known, no game's own: a player state destroyed as the map changes
        own = sorted({l[-300:] for l in wrong if l not in shared})
        rec['shared_errors'] = len(shared)
        if own: bad.append('Blueprint errors: %s' % own[:4])
        rec['bad'] = bad
        open(TRIP_OUT, 'w').write(json.dumps(rec, default=str))
    return rec
'''


def scenario(body): return TRAVEL + body + "\nawait trip()\n"


def go(game, how, body, head=""):
    """Sends one trip to the editor and gives the list of what was wrong."""
    sys.path.insert(0, HERE)
    import run
    out = "%s/Saved/MpTest/trip_%s_%s.json" % (ROOT, game, how)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out): os.remove(out)      # an old record must not stand in for a run that never got going
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "case.py")
        open(f, "w", encoding="utf-8").write("GAME, TRIP, TRIP_OUT, ROOT = %r, %r, %r, %r\n" % (game, how, out, ROOT) + head + scenario(body))
        run.main(f)
    return json.load(open(out)).get("bad", ["no record"]) if os.path.exists(out) else ["the trip stopped before it began: see above"]
