# Board game paths with real network players (docs/board-game.md): a fork chosen from a client,
# a yellow boost and the goal ending.
#   python Tools/mp_test/run.py Tools/mp_test/board_paths.py
# Pieces are put where each check needs them with the game mode's DevPlace(Player, Space).
# Screenshots: Saved/MpTest/board_fork_client.png, board_goal_host.png, board_results_client.png.
out = []
MODE = 0  # race only. The loop is tested in crater_network.py
await start_board_pie(2, MODE)




async def wait_for(fn, maxs=60):
    for _ in range(int(maxs * 20)):
        if fn():
            return True
        await asyncio.sleep(0.05)
    return False


def label(sp):
    return sp.get_actor_label()[6:] if sp else None


await asyncio.sleep(4)
await roll_for_order()
w0 = srv()
cl = [w for w in worlds() if w != w0][0]
g = gm()
g.set_editor_property('bMinigames', False)   # stay on the board (board_minigame.py tests the minigames)
spaces = [a for a in u.GameplayStatics.get_all_actors_of_class(w0, u.Actor) if 'BoardSpace' in a.get_class().get_name()]
fork = next(s for s in spaces if gp(s, 'Kind') == 5)
pre_goal = next(s for s in spaces if gp(s, 'ToGoal') == 1)
cl_idx = gp(u.GameplayStatics.get_player_controller(cl, 0).get_editor_property('player_state'), 'BallIndex')
ps_by = {gp(p, 'BallIndex'): p for p in gs().get_editor_property('player_array')}
cps = ps_by[cl_idx]
hps = next(p for i, p in ps_by.items() if i != cl_idx)


def ahead(s, n):
    for _ in range(n):
        if gp(s, 'Kind') in (5, 6):
            return None
        s = gp(s, 'Next')
        if not s:
            return None
    return s


# 1. a yellow boost: whoever rolls first is moved so that the roll lands on a yellow space
g.set_editor_property('RollWait', 1.0)
g.call_method('RequestRoll',(gsv('TurnPlayer'),))
await wait_for(lambda: gsv('Stage') == 2 and gsv('TurnPlayer') is not None, 60)
d, tp = gsv('MovesLeft'), gsv('TurnPlayer')
src = next(s for s in spaces if ahead(s, d) and gp(ahead(s, d), 'Kind') == 3 and gp(ahead(s,d),'Index') != 16)
g.call_method('DevPlace', (tp, src))
trace, last = [], None
while gsv('TurnPlayer') == tp:
    cur = (gsv('Stage'), gsv('MovesLeft'), label(gp(tp, 'Space')))
    if cur[0] in (5,3) and gp(gp(tp,'Space'),'Kind')==3 and cur[1]==3 and not any(t[0]==5 for t in trace):
        await asyncio.sleep(.35)
        await shot(cl,'boost_preview%d'%MODE,1280)
    if cur != last:
        trace.append(cur); last = cur
    await asyncio.sleep(0.05)
out.append(('boost', d, label(src), trace))

# 2. the client's turn on the fork: roll and take the drawbridge (way 1) from the client window with the fork arrows:
#    Q swaps the highlighted arrow if it isn't already on the drawbridge, then {jump} goes
g.set_editor_property('RollWait', 30.0); g.set_editor_property('ForkWait', 30.0)
await wait_for(lambda: gsv('Stage') == 1 and gsv('TurnPlayer') == cps)
g.call_method('DevPlace', (cps, fork))
await asyncio.sleep(0.5)
await key(cl, ['SpaceBar'])
asked = await wait_for(lambda: gsv('Stage') == 4, 10)
await asyncio.sleep(0.6)
await shot(cl, 'board_fork_client', 1280)
if gp(gs(cl), 'ForkPick') != 1:
    await key(cl, ['Q'])
    assert await wait_for(lambda: gsv('ForkPick') == 1, 5)
await key(cl, ['SpaceBar'])
await wait_for(lambda: gsv('Stage') in (5,7,8,10,0), 15)
out.append(('fork', asked, label(gp(cps, 'Space'))))  # a Short_ space: the drawbridge

# 3. A race ends on reaching the temple. In jars the next step after it boards the cart.
await wait_for(lambda: gsv('Stage') == 1 and gsv('TurnPlayer') == hps)
g.call_method('DevPlace', (hps, pre_goal))
await asyncio.sleep(0.5)
await key(w0, ['SpaceBar'])
assert gsv('Mode') == 0
assert await wait_for(lambda: gsv('Phase') == 2, 15)
await asyncio.sleep(1.5)
await shot(w0, 'board_goal_host', 1280)
await asyncio.sleep(1.5)
await shot(cl, 'board_results_client', 1280)
out.append(('goal', label(gp(hps, 'Space')), str(gsv('WinnerName')), gp(hps, 'BallIndex'),
            [(gp(p, 'BallIndex'), gp(p, 'Placement'), str(gp(p, 'ResultText'))) for p in gs().get_editor_property('player_array')]))
stop_pie()
out
