# A board match with a minigame between rounds, with real network players (docs/board-game.md).
#   python Tools/mp_test/run.py Tools/mp_test/board_minigame.py
# Opens the board selected by MODE with PLAYERS windows as a free-play board (which starts a board match by itself), shortens
# it to ROUNDS rounds with quick automatic rolls, and follows it: the round's end, the travel to a minigame, that
# minigame's finishing order, the travel back, and whether the pieces, cookie shards, jars and turn order came back right.
# Screenshots: Saved/MpTest/board_minigame_time.png (the round's end) and board_resumed_client.png (the next round).
# A minigame is ended by the script after MINIGAME_SECONDS (FinishMinigame) so the test doesn't wait on test players.
PLAYERS, ROUNDS, MINIGAME_SECONDS, SECONDS = 3, 2, 5, 240
FAST = False  # True skips first-round rolls and the restart check
MODE, JARS = 1, 3          # 0 race to the temple, 1 cookie jars (shards paid by the minigame, jars kept)
await start_board_pie(PLAYERS, MODE, JARS, ROUNDS)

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
    if on_board:
        assert ('Board_MagmaLoop' if MODE else 'Board_MagmaFoundry') in m
    if on_board and key_ not in tuned:
        g.set_editor_property('RollWait', 1.0); g.set_editor_property('ForkWait', 1.0); g.set_editor_property('JarWait', 1.0)     # 0 waits for a player for good
        if not gp(gi(), 'BoardActive'):
            g.set_editor_property('MaxRounds', ROUNDS)
        tuned.add(key_)
    # held start (HOLD THE START saved on) or a slow ready check: release it
    if not on_board and ph == 0 and t - phase_since > 9 and t - map_since > 9:
        g.call_method('StartMatch'); g.call_method('StartRound'); phase_since = t
    if on_board:
        st = gp(s, 'Stage')
        if st == 12 and gp(s, 'IntroEnd') > 0 and gp(s, 'BoardRound') == 1:
            g.call_method('DevReadyAll')  # the opening waits for everyone to be ready, with no time limit (21 Dec 2026)
        if st == 1 and gp(s,'BoardRound')==2 and gsv('BonusSides')>0 and not any(e[1]=='waiting'+str(gsv('BonusSides')) for e in log):
            log.append((t,'waiting'+str(gsv('BonusSides'))))
            await asyncio.sleep(1.6)
            for x in worlds():
                await shot(x,'bonuswait%d_%d_%s'%(PLAYERS,gsv('BonusSides'),'host' if x==w else 'client'),1280)
        if st == 13:
            assert gp(s,'BoardRound')==1
            for i,entry in enumerate(gp(s,'Order')):
                g.call_method('DevOpening',(entry,6-i%6))
        if FAST and st == 1 and gp(s,'BoardRound') == 1 and not board_saved:
            g.call_method('ClearTurnTimers')
            g.call_method('EndBoardRound')
        if mg_places and gp(s,'BoardRound') == 2 and t-map_since in (1,3):
            await shot(next(x for x in worlds() if x != w), 'return%d_%ds' % (MODE,t-map_since))

        if ph == 1 and len(gp(gi(), 'BoardSpaces') or []) and board_saved is None:
            trails={gp(ps,'BallIndex'):list(gp(ps,'Trail')) for ps in gsv('Order')}
            log.append(('trails',trails))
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
            rewards = [gp(p,'Bonus') for p in gp(s,'Order')]
            expected = ([6,3]+[0]*(PLAYERS-2)) if PLAYERS>2 else ([6,0] if PLAYERS==2 else [0])
            log.append(('bonuses',rewards,expected))
            assert all(list(gp(ps,'Trail'))==trails[gp(ps,'BallIndex')] for ps in gsv('Order')),log
            assert rewards==expected,log
            for x in worlds():
                assert [gp(p,'Bonus') for p in gp(gs(x),'Order')]==expected
            g.set_editor_property('RollWait',2.0)
        if st == 11 and gp(s,'BoardRound')==2:
            assert gsv('MovesLeft')==0
        if st == 2 and gp(s,'BoardRound')==2 and gsv('BonusSides')>0:
            sides=gsv('BonusSides')
            assert 1<=gsv('BonusFace')<=sides
            assert gsv('MovesLeft')==gsv('Dice')+gsv('BonusFace')
            if not any(e[1]=='rolled'+str(sides) for e in log):
                log.append((t,'rolled'+str(sides),gsv('Dice'),gsv('BonusFace'),gsv('MovesLeft')))
                await asyncio.sleep(.22)
                await shot(next(x for x in worlds() if x!=w),'bonus%d_%d'%(PLAYERS,sides),1280)
        if ph == 2 and 'board end'  not in [e[1] for e in log]:
            await asyncio.sleep(2.2)
            await shot(next(x for x in worlds() if x!=w),'final%d_%d'%(PLAYERS,MODE),1280)
            log.append((t, 'board end', str(gp(s, 'WinnerName')), pieces(), gp(gi(), 'MatchType'), gp(gi(), 'BoardActive')))
        if FAST and any(e[1]=='board end' for e in log): break
        if 'board end' in [e[1] for e in log] and ph == 1 and gp(s, 'BoardRound') == 1 and 'restarted' not in [e[1] for e in log]:
            log.append((t, 'restarted', pieces(), gp(gi(), 'MatchType'), gp(gi(), 'BoardActive')))
            break
    else:
        if ph == 1 and t - phase_since > MINIGAME_SECONDS and key_ not in ended:
            g.call_method('FinishMinigame'); ended.add(key_)
        if ph == 2 and int(t * 2) % 4 == 0:
            for x in worlds():  # a tie on the results screen rolls off: every tied player presses jump to throw
                kick(x, ['SpaceBar'], 0.1)
        if ph == 2 and mg_places is None:
            await asyncio.sleep(0.5)
            mg_places = sorted((gp(p, 'Placement'), gp(p, 'BallIndex')) for p in gs().get_editor_property('player_array'))
            await asyncio.sleep(1.6)
            await shot(next(x for x in worlds() if x!=w),'rewards%d_%d'%(PLAYERS,MODE),1280)
            log.append((t, 'minigame result', m, mg_places, 'gi order', list(gp(gi(), 'BoardOrder'))))
stop_pie()
log
