# A board match with a minigame between rounds, with real network players (docs/board-game.md).
#   python Tools/mp_test/run.py Tools/mp_test/board_minigame.py
# Opens Board_MagmaFoundry with PLAYERS windows as a free-play board (which starts a board match by itself), shortens
# it to ROUNDS rounds with quick automatic rolls, and follows it: the round's end, the travel to a minigame, that
# minigame's finishing order, the travel back, and whether the pieces, cookie shards, jars and turn order came back right.
# Screenshots: Saved/MpTest/board_minigame_time.png (the round's end) and board_resumed_client.png (the next round).
# A minigame is ended by the script after MINIGAME_SECONDS (FinishMinigame) so the test doesn't wait on test players.
PLAYERS, ROUNDS, MINIGAME_SECONDS, SECONDS = 3, 2, 25, 420
MODE, JARS = 1, 3          # 0 race to the temple, 1 cookie jars (shards paid by the minigame, jars kept)
MAP = '/Game/BallMania/Board/Maps/Board_MagmaFoundry'
if not worlds():
    L.load_level(MAP)
await start_pie(PLAYERS)
u.GameplayStatics.get_game_instance(srv()).call_method('SetBoardMode', (MODE, JARS))

log, t = [], 0.0
last_map, map_since, phase_since, last_phase = None, 0.0, 0.0, None
board_saved, mg_places, tuned, ended = None, None, set(), set()


def gi():
    return u.GameplayStatics.get_game_instance(srv())


def pieces():
    return sorted((gp(p, 'BallIndex'), (gp(p, 'Space').get_actor_label()[6:] if gp(p, 'Space') else None), gp(p, 'MatchPoints'), gp(p, 'Jars'))
                  for p in gs().get_editor_property('player_array'))


while t < SECONDS:
    await asyncio.sleep(0.5)
    t += 0.5
    try:
        w = srv()
    except StopIteration:
        continue                          # between maps
    g, s = gm(), gs()
    if not g or not s:
        continue
    m = w.get_name()
    if m == 'Transition':                 # seamless travel's stop between maps
        continue
    if m != last_map:
        log.append((t, 'map', m, gp(gi(), 'MatchType'), gp(gi(), 'BoardActive'), gp(gi(), 'BoardRound')))
        last_map, map_since, phase_since, last_phase = m, t, t, None
    on_board = 'Board_' in m
    ph = gp(s, 'Phase')
    if ph != last_phase:
        last_phase, phase_since = ph, t
    key_ = (m, map_since)
    if on_board and key_ not in tuned:
        g.set_editor_property('RollWait', 1.0); g.set_editor_property('ForkWait', 1.0)
        if not gp(gi(), 'BoardActive'):
            g.set_editor_property('MaxRounds', ROUNDS)
        tuned.add(key_)
    # held start (HOLD THE START saved on) or a slow ready check: release it
    if ph == 0 and t - phase_since > 9 and t - map_since > 9:
        g.call_method('StartMatch'); g.call_method('StartRound'); phase_since = t
    if on_board:
        st = gp(s, 'Stage')
        if ph == 1 and len(gp(gi(), 'BoardSpaces') or []) and board_saved is None:
            board_saved = (pieces(), list(gp(gi(), 'BoardSpaces')), list(gp(gi(), 'BoardTokens')), list(gp(gi(), 'BoardJars')), gp(gi(), 'BoardJarSpace'))
            log.append((t, 'saved', board_saved))
            await asyncio.sleep(0.4)
            await shot(w, 'board_minigame_time', 1280)
        if ph == 1 and mg_places and st == 1 and ('resumed' not in [e[1] for e in log]):
            order = [gp(p, 'BallIndex') for p in gp(s, 'Order')]
            log.append((t, 'resumed', 'round', gp(s, 'BoardRound'), 'order', order, 'gi order', list(gp(gi(), 'BoardOrder')),
                        'pieces', pieces()))
            await asyncio.sleep(0.3)
            await shot([x for x in worlds() if x != w][0], 'board_resumed_client', 1280)
        if ph == 2 and 'board end' not in [e[1] for e in log]:
            log.append((t, 'board end', str(gp(s, 'WinnerName')), pieces(), gp(gi(), 'MatchType'), gp(gi(), 'BoardActive')))
        if 'board end' in [e[1] for e in log] and ph == 1 and gp(s, 'BoardRound') == 1 and 'restarted' not in [e[1] for e in log]:
            log.append((t, 'restarted', pieces(), gp(gi(), 'MatchType'), gp(gi(), 'BoardActive')))
            break
    else:
        if ph == 1 and t - phase_since > MINIGAME_SECONDS and key_ not in ended:
            g.call_method('FinishMinigame'); ended.add(key_)
        if ph == 2 and mg_places is None:
            await asyncio.sleep(0.5)
            mg_places = sorted((gp(p, 'Placement'), gp(p, 'BallIndex')) for p in gs().get_editor_property('player_array'))
            log.append((t, 'minigame result', m, mg_places, 'gi order', list(gp(gi(), 'BoardOrder'))))
log
