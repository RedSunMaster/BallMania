# A player leaving the board on their turn and joining again, with real network players (docs/board-game.md).
#   python Tools/mp_test/run.py Tools/mp_test/board_leave.py
# Three windows, minigames off. On the last client's first turn its piece is put on index 20, then that client
# disconnects: the turn must pass to the next player and the leaver must leave the turn order. The same window then
# rejoins (open 127.0.0.1:17777): it must get its colour, its space and tokens back, and the last place in the order.
out = []
MODE = 0  # 0 race, 1 cookie jars
await start_board_pie(3, MODE)


async def wait_for(fn, maxs=60):
    for _ in range(int(maxs * 10)):
        try:
            if fn(): return True
        except Exception: pass
        await asyncio.sleep(0.1)
    return False
g = gm(); g.set_editor_property('bMinigames', False); g.set_editor_property('RollWait', 1.5); g.set_editor_property('ForkWait', 1.0)
await asyncio.sleep(4)
await roll_for_order()
w0 = srv()
cls = [w for w in worlds() if w != w0]
def order():
    return [gp(p, 'BallIndex') if p else None for p in gsv('Order')]
out.append(('order', order()))
# Seed the same colour order used on return from a minigame, with all players tied.
gi=u.GameplayStatics.get_game_instance(w0)
g.call_method('SaveBoard')
gi.call_method('RecordBoardOrder',(gs(),))
podium=list(gp(gi,'BoardOrder'))
def colour(w):
    return gp(u.GameplayStatics.get_player_controller(w,0).get_editor_property('player_state'),'BallIndex')
leaver=next(w for w in cls if colour(w) in podium[:2])
other=next(w for w in cls if w!=leaver)
for player in gsv('player_array'):
    g.call_method('RestorePS',(player,))

lidx = gp(u.GameplayStatics.get_player_controller(leaver, 0).get_editor_property('player_state'), 'BallIndex')
lps = next(p for p in gs().get_editor_property('player_array') if gp(p, 'BallIndex') == lidx)
expected=6 if podium[0]==lidx else 3
assert gp(lps,'Bonus')==expected
# Leave before consuming the award. If last, disconnect before the first roller
# so the next round cannot start until after the reconnection.
last = order()[-1] == lidx
assert await wait_for(lambda: (last or gsv('TurnPlayer') == lps) and gsv('Stage') == 1, 60)
round_left=gsv('BoardRound')
g.set_editor_property('RollWait',45.)
await asyncio.sleep(.3)
await shot(other,'bonus_holder%d'%MODE,1280)
out.append(('leaver turn', lidx, gsv('Stage')))
spaces = [a for a in u.GameplayStatics.get_all_actors_of_class(w0, u.Actor) if 'BoardSpace' in a.get_class().get_name()]
g.call_method('DevPlace', (lps, next(a for a in spaces if gp(a,'Index')==20)))
await asyncio.sleep(0.3)
left_at = (gp(lps, 'Space').get_actor_label()[6:] if gp(lps, 'Space') else None, gp(lps, 'MatchPoints'), gp(lps, 'Jars'))
u.SystemLibrary.execute_console_command(leaver, 'disconnect')
t0 = 0
seen = []
for _ in range(12):
    await asyncio.sleep(0.25)
    tp = gsv('TurnPlayer')
    cur = (gp(tp, 'BallIndex') if tp else None, gsv('Stage'), len(gs().get_editor_property('player_array')))
    if not seen or seen[-1] != cur: seen.append(cur)
assert lidx not in order() and len(order())==2,order()
out.append(('after leave', seen, order()))
# rejoin from the same window
others = [w for w in worlds() if w.get_path_name() not in (w0.get_path_name(), other.get_path_name())]
out.append(('worlds now', [w.get_name() for w in worlds()]))
if others:
    u.SystemLibrary.execute_console_command(others[0], 'open 127.0.0.1:17777')
ok = await wait_for(lambda: len(gs().get_editor_property('player_array')) == 3, 30)
out.append(('rejoined', ok, order(), 'left from', left_at, [(gp(p,'BallIndex'), gp(p,'Space').get_actor_label()[6:] if gp(p,'Space') else None, gp(p,'MatchPoints'),gp(p,'Jars')) for p in gs().get_editor_property('player_array')]))
assert ok
await asyncio.sleep(.7)
returned=next(p for p in gsv('player_array') if gp(p,'BallIndex')==lidx)
assert gsv('BoardRound')==round_left and gp(returned,'Bonus')==expected
if MODE:
    assert gp(gp(returned,'Space'),'Index')==20 and gp(returned,'ToJar')==gsv('Distances')[20]
out.append(('restored bonus',expected))
await shot(other,'bonus_rejoined%d'%MODE,1280)
out.append(('later', order(), gsv('BoardRound'), gp(gsv('TurnPlayer'), 'BallIndex') if gsv('TurnPlayer') else None))
stop_pie()
out
