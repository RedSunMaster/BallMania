"""Chosen ball colours on a whole trip (Lobby, host menu, game, results, the board), host and one client, every machine checked:

    python Tools/mp_test/ball_colours_trip.py showdown Meltdown DucksInARow     (or: board HotCookie)

Needs the Lobby open and nothing playing. Pictures: Saved/MpTest/coltrip_<game>_*.png. The settings file is not touched."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import game_trip
T = open(HERE + '/ball_colours.py').read()
BODY = T[T.index("BALL, LOOK = "):T.index("bad, rec = ")] + T[T.index("def pc(w)"):T.index("async def go()")] + r'''
PICK = (16, 24)
_check, _choose, _board = check, choose, board_order


def ask():
    H = srv(); C = next(w for w in worlds() if w != H)
    for w, c in zip((H, C), PICK): pc(w).call_method('Server_SetLook', (c, 13, 3, 5, 1, 0, 4))
    return {ps(w).get_player_name(): c for w, c in zip((H, C), PICK)}


async def choose():
    global want
    want = ask(); await asyncio.sleep(1); check('lobby', want)
    await _choose()


def after_travel(step):
    """The saved settings are asked for again on every map; here both windows share one file, so one of the two keeps what it had."""
    got = {gp(p, 'LookMain') for p in gsv('player_array')}
    rec[step] = sorted(got)
    if not got & set(PICK) or len(got) != 2: bad.append((step, 'a chosen colour did not survive the travel', sorted(got)))


async def board_order():
    await _board()
    after_travel('on the board'); w = ask(); await asyncio.sleep(1)
    for m in worlds():
        for p in gs(m).get_editor_property('player_array'):
            b, c = gp(p, 'Piece'), COLS[w[p.get_player_name()]]
            if not near(gp(b, 'Ball').get_material(0).get_vector_parameter_value('Color'), c): bad.append(('piece', m.get_name(), p.get_player_name()))
    for i, m in enumerate(worlds()): await shot(m, 'coltrip_board_%d' % i, 1500)


async def inside(host, client):
    after_travel('in the game'); await until(lambda: all(ps(m) for m in worlds()), 10, 'the player states'); w = ask(); await asyncio.sleep(1.2)
    if GAME not in ('RockPaperStampede', 'PinsVsBalls', 'HotCookie'): check('game', w)      # these paint balls their own way (a hot one pulses)
    else:
        for m in worlds():
            for p in gs(m).get_editor_property('player_array'):
                b = p.get_editor_property('pawn_private')
                if not near(list(gp(b, 'BallColours'))[gp(b, 'ColorIndex') % 12], COLS[w[p.get_player_name()]]): bad.append(('trail colour', m.get_name()))
    await asyncio.sleep(2)
    for i, m in enumerate((host, client)): await shot(m, 'coltrip_%s_%d' % (GAME, i), 1500)
    if GAME == 'Shunt':
        for b in chars(host, 'SHU_Bot'):
            if gp(b, 'ColorIndex') in [gp(p, 'LookMain') for p in gsv('player_array')]: bad.append('a filler wears a player\'s colour')
    if GAME == 'DucksInARow': rec['ducks'] = [(gp(b, 'PaintedFor'), gp(b, 'DuckCount')) for m in worlds() for b in chars(m, 'DR_Ball')]

    async def results():
        await until(lambda: gsv('Phase') == 2, 20, 'results'); await asyncio.sleep(.8); await shot(client, 'coltrip_%s_results' % GAME, 1500)
    asyncio.ensure_future(results())
'''
if __name__ == '__main__':
    for g in sys.argv[2:]: print(g, 'bad:', game_trip.go(g, sys.argv[1], BODY), flush=True)
