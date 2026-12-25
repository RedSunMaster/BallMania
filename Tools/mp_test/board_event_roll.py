# Chance, swap and eruption wait for the turn player's press (Richard, 25 December 2026). From a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_event_roll.py
# Host and one client, real key presses in each player's own window, no script timers.
# Cookie Grab: chance (host), swap onto a chance space, so a chain asks twice (client), eruption (host).
# Race: an eruption's two dice (client). At every wait, on both machines: stage 14, the right die floating still over the
# roller, "{jump} ROLL" for them and "is rolling" for the other, nothing given away; the other player's press does nothing.
# Captures: Saved/MpTest/eventroll_<case>_<wait or air>_<host or client>.png
log = []
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()


async def until(f, secs=30, what=''):
    for _ in range(int(secs * 30)):
        if f():
            return
        await asyncio.sleep(1 / 30)
    raise AssertionError((what, gsv('Stage'), gsv('EventText'), log[-3:]))


def pc(w):
    return u.GameplayStatics.get_player_controller(w, 0)


def ball(p):
    return gp(p, 'BallIndex')


async def both(tag, res=1280):
    for name, w in zip(('host', 'client'), machines):
        await shot(w, 'eventroll_%s_%s' % (tag, name), res)


async def my_turn(p):
    for _ in range(6):
        await until(lambda: gsv('Stage') == 1, 30, 'turn')
        g.call_method('ClearTurnTimers')
        if gsv('TurnPlayer') == p:
            return
        g.call_method('EndTurn')
        await asyncio.sleep(.2)
    raise AssertionError('no turn for this player')


async def wait_and_press(tag, me, die, word):
    """the board is waiting for player `me` (0 host, 1 client): check both machines, then press"""
    await until(lambda: all(gp(gs(w), 'Stage') == 14 for w in machines), 20, tag)
    text = str(gsv('EventText'))
    crumbs = [gp(p, 'MatchPoints') for p in players]
    await asyncio.sleep(2.2)            # longer than a throw: nothing may roll by itself, and the camera has settled
    for i, w in enumerate(machines):
        s, d = gs(w), gp(gs(w), 'Die')
        assert gp(s, 'Stage') == 14 and gp(s, 'EventDie') == die and gp(s, 'Dice') == 0, (tag, i, gp(s, 'Stage'), gp(s, 'EventDie'))
        assert text == str(gp(s, 'EventText')) and word in text and not any(x in text for x in ('WIN', 'LOSE', 'FORWARD')), text
        assert gp(d, 'Shown') and gp(d, 'Flight') == 0 and gp(s, 'ThrowAlpha') == 0, tag
        assert gp(d, 'PlayerDie').is_visible() == (die == 7) and gp(d, 'Mesh').is_visible() == (die == 8), tag
        over = d.get_actor_location() - gp(gp(s, 'TurnPlayer'), 'DrawPos')
        assert (over.x ** 2 + over.y ** 2) ** .5 < 30 and 150 < over.z < 420, (tag, i, str(over))
        line = str(gp(gp(pc(w), 'BoardHUD'), 'Line'))
        assert text in line and ('{jump} ROLL' if i == me else 'is rolling') in line, (tag, i, line)
        log.append((tag, ('host', 'client')[i], line))
    if die == 7:
        assert len(gsv('PickBalls')) == 6 and list(gsv('PickBalls')) == list(gp(gs(machines[1]), 'PickBalls')) and gsv('PickResult') == -1
    await both(tag + '_wait')
    await key(machines[1 - me], ['SpaceBar'])
    await asyncio.sleep(.4)
    assert gsv('Stage') == 14 and crumbs == [gp(p, 'MatchPoints') for p in players], 'the other player rolled'
    await key(machines[me], ['SpaceBar'])
    await until(lambda: gsv('Stage') == die, 3, tag + ' press')
    await until(lambda: all(gp(gp(gs(w), 'Die'), 'Flight') > .15 for w in machines), 4, tag + ' throw')
    for w in machines:                  # the die flies over the player who pressed (read before the captures: they take a while)
        over = gp(gs(w), 'Die').get_actor_location() - gp(gp(gs(w), 'TurnPlayer'), 'DrawPos')
        assert (over.x ** 2 + over.y ** 2) ** .5 < 30, (tag, str(over))
    await both(tag + '_air')
    face = gsv('TargetFace')
    await until(lambda: gsv('Stage') != die or (gsv('Dice') > 0 if die == 8 else gsv('PickResult') >= 0), 5, tag + ' result')
    log.append((tag, 'face', face, 'result', gsv('Dice') if die == 8 else gsv('PickResult'), str(gsv('EventText'))))


async def land(me, kind):
    await my_turn(players[me])
    g.call_method('DevPlace', (players[me], spot[kind]))
    await asyncio.sleep(.6)
    g.call_method('Land')


async def begin(mode):
    global g, machines, players, spot
    await start_board_pie(2, mode, 3, 30, event_wait=0)
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('ForkWait', .4)
    await roll_for_order()
    machines = [srv()] + [w for w in worlds() if w != srv()]
    mine = [ball(gp(pc(w), 'player_state')) for w in machines]
    players = [next(p for p in gsv('Order') if ball(p) == b) for b in mine]
    spaces = list(gp(g, 'SpaceList'))
    # mid-board, so a move back or forward has room
    spot = {k: next(s for s in spaces if s and gp(s, 'Kind') == k and gp(s, 'Index') > 8 and s != gsv('JarSpace')) for k in (1, 4, 7, 8)}


settings = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(settings, k) for k in ('new_window_width', 'new_window_height', 'client_window_width', 'client_window_height')}
for k in dims:
    settings.set_editor_property(k, 1280 if k.endswith('width') else 718)
try:
    await begin(1)
    for p in players:
        g.call_method('DevPurse', (p, 12, 0))
    await land(0, 4)
    await wait_and_press('chance', 0, 8, 'CHANCE!')
    await until(lambda: gsv('Stage') in (0, 1), 20, 'chance ends')
    assert abs(gp(players[0], 'MatchPoints') - 12) == gp(g, 'Amount')

    g.call_method('DevPlace', (players[0], spot[4]))
    await land(1, 7)
    await wait_and_press('swap', 1, 7, 'SWAP!')
    await wait_and_press('chain', 1, 8, 'CHANCE!')
    await until(lambda: gsv('Stage') in (0, 1), 20, 'chain ends')
    assert gp(players[1], 'Space') == spot[4] and gp(players[0], 'Space') == spot[7]

    crumbs = gp(players[1], 'MatchPoints')
    await land(0, 8)
    await wait_and_press('eruption', 0, 7, 'ERUPTION!')
    await until(lambda: gsv('Stage') in (0, 1), 20, 'eruption ends')
    assert gp(players[1], 'MatchPoints') == max(crumbs - 5, 0)
    stop_pie()
    await asyncio.sleep(1)

    await begin(0)
    await my_turn(players[1])
    g.call_method('DevPlace', (players[0], spot[1]))
    await land(1, 8)
    await wait_and_press('race_eruption', 1, 7, 'ERUPTION!')
    await wait_and_press('race_how_far', 1, 8, 'HOW FAR BACK?')
    await until(lambda: gsv('Stage') == 10, 10, 'the target rolls back')
    assert gsv('FocusPS') == players[0] and 3 <= gsv('MovesLeft') <= 5
finally:
    if worlds():
        stop_pie()
    for k, v in dims.items():
        settings.set_editor_property(k, v)
log
