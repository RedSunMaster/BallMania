# The board economy (board_features item D, 21 Dec 2026; tuning in Tools/board_economy_sim.py). Run from a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_economy.py
# The Crater, host + client (75 ms lag). Checks:
#  - everyone starts with 5 crumbs; GS JarBase 15, JarStep 0 (a flat price);
#  - every jar costs 15: 14 crumbs cannot open the first (card: "15 CRUMBS   NEED 1 MORE", the server refuses), 15
#    opens it (0 left), 14 cannot open the second either, 20 opens it (5 left);
#  - the jar card shows held crumbs when the player can pay ("HAVE 20"), and the standings row shows the crumbs held;
#  - the board-only minigame payout (BP_MatchRules.BoardShards): 6 for one player, 10/4 for two, 10 down to 2 for more
#    (24 December 2026).
#    Free play and showdown payouts are covered by rolloff.py ([10, 7, 5] unchanged).
# Writes Saved/MpTest/economy.json and economy_*.png.
import json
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


def expected_payout(rank, n):
    if n <= 1:
        return 6
    if n == 2:
        return 10 if rank == 1 else 4
    k = min(max(rank - 1, 0), n - 1)
    return int(2 + 8 * ((n - 1 - k) / (n - 1)) ** 1.25 + .5)


try:
    await start_board_pie(2, 1, 3, 8)
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 180.)
    await roll_for_order()
    host = srv()
    client = next(w for w in worlds() if w != host)
    assert all(gp(p, 'MatchPoints') == 5 for p in gsv('Order')), [gp(p, 'MatchPoints') for p in gsv('Order')]
    assert (gsv('JarBase'), gsv('JarStep')) == (15, 0), (gsv('JarBase'), gsv('JarStep'))
    set_lag(75, False)
    me = gp(u.GameplayStatics.get_player_controller(host, 0), 'player_state')
    for _ in range(4):
        await until(lambda: gsv('Stage') == 1)
        g.call_method('ClearTurnTimers')
        if gsv('TurnPlayer') == me:
            break
        g.call_method('EndTurn')
    assert gsv('TurnPlayer') == me
    hud = gp(u.GameplayStatics.get_player_controller(host, 0), 'BoardHUD')
    jar = gp(g, 'SpaceList')[4]    # a plain stone: nothing goes off once the jar has left it
    g.call_method('DevJar', (jar,))
    await asyncio.sleep(3.4)
    cases = [(14, 0, False, 'NEED 1 MORE', 15), (15, 0, True, 'HAVE 15', 15), (14, 1, False, 'NEED 1 MORE', 15), (20, 1, True, 'HAVE 20', 15)]
    rows = []
    for shards, jars, opens, text, price in cases:
        g.call_method('ClearTurnTimers')
        g.call_method('DevPlace', (me, gsv('JarSpace')))
        g.call_method('DevPurse', (me, shards, jars))
        g.call_method('AskJar', (me,))
        assert await until(lambda: gsv('Stage') == 9)
        assert gsv('Price') == price, (shards, jars, gsv('Price'))
        await asyncio.sleep(.5)
        card = str(gp(hud, 'PriceText').get_text()).upper()
        assert ('%d CRUMBS' % price) in card and text in card, card
        jrow = gp(gp(u.GameplayStatics.get_player_controller(client, 0), 'BoardHUD'), 'JarRows').get_child_at(list(gsv('Order')).index(me))
        assert await until(lambda: str(gp(jrow, 'Balance').get_text()) == str(shards), 40), str(gp(jrow, 'Balance').get_text())
        await shot(host, 'economy_%d_%d' % (shards, jars), 1280)
        g.call_method('RequestJar', (me, 1))
        await asyncio.sleep(.3)
        if opens:
            assert await until(lambda: gsv('CookieUntil') > 0, 40)
            await until(lambda: gsv('CookieUntil') == 0, 400)
            assert gp(me, 'Jars') == jars + 1 and gp(me, 'MatchPoints') == shards - price, (gp(me, 'Jars'), gp(me, 'MatchPoints'))
        else:
            assert gsv('Stage') == 9 and gp(me, 'Jars') == jars and gp(me, 'MatchPoints') == shards
            g.call_method('RequestJar', (me, 0))
        rows.append((shards, jars, card))
        await until(lambda: gsv('Stage') != 9, 100)
        await asyncio.sleep(1.5)
    log['jar'] = rows
    rules = gp(u.GameplayStatics.get_game_instance(host), 'Rules')
    pay = {}
    for n in range(1, 13):
        got = [rules.call_method('BoardShards', (r, n)) for r in range(1, n + 1)]
        want = [expected_payout(r, n) for r in range(1, n + 1)]
        assert got == want, (n, got, want)
        pay[n] = got
    log['payout'] = pay
    with open(SHOTS + 'economy.json', 'w') as fp:
        json.dump(log, fp)
    result = log
finally:
    set_lag(0, False)
    if worlds():
        stop_pie()
    for k, v in dims.items():
        config.set_editor_property(k, v)
result
