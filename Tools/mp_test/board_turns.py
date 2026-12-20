# Board game turns and dice with real network players (docs/board-game.md).
#   python Tools/mp_test/run.py Tools/mp_test/board_turns.py
# Opens Board_MagmaFoundry, starts a listen server with PLAYERS windows, shortens the waits so the game rolls for
# idle players quickly, then records the turn state on the host and on a client for SECONDS.
PLAYERS, SECONDS = 2, 45
MAP = '/Game/BallMania/Board/Maps/Board_MagmaFoundry'

if not worlds():
    L.load_level(MAP)
st = u.get_default_object(u.LevelEditorPlaySettings)
st.set_editor_property('play_number_of_clients', PLAYERS)
st.set_editor_property('play_net_mode', u.PlayNetMode.PIE_LISTEN_SERVER)
st.set_editor_property('run_under_one_process', True)
if not worlds():
    L.editor_request_begin_play()
for _ in range(60):
    await asyncio.sleep(0.5)
    if len(worlds()) >= PLAYERS and gm():
        break


def bstate(w):
    g = gs(w)
    if not g:
        return None
    tp = gp(g, 'TurnPlayer')
    pieces = []
    for p in g.get_editor_property('player_array'):
        sp, pc = gp(p, 'Space'), gp(p, 'Piece')
        pieces.append((gp(p, 'BallIndex'), sp.get_actor_label()[6:] if sp and sp != 'ERR' else None,
                       gp(p, 'Tokens'), r1(pc.get_actor_location()) if pc and pc != 'ERR' else None))
    return dict(ph=gp(g, 'Phase'), st=gp(g, 'Stage'), turn=gp(tp, 'BallIndex') if tp else None, dice=gp(g, 'Dice'),
                left=gp(g, 'MovesLeft'), rnd=gp(g, 'BoardRound'), pieces=pieces)


g = gm()
g.set_editor_property('bMinigames', False)   # stay on the board (board_minigame.py tests the minigames)
g.set_editor_property('RollWait', 1.5)
g.set_editor_property('ForkWait', 1.5)
log, t, started = [], 0.0, False
while t < SECONDS:
    if not started and gsv('Phase') == 0 and t > 8:
        g.call_method('StartMatch'); g.call_method('StartRound'); started = True
    if int(t * 2) % 4 == 0:
        log.append((round(t, 1), 'host', bstate(srv())))
        cl = [w for w in worlds() if w != srv()]
        if cl:
            log.append((round(t, 1), 'client', bstate(cl[0])))
    await asyncio.sleep(0.5)
    t += 0.5
log
