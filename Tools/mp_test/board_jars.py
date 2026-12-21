# Race space regression. Run crater_network.py for jar interactions on the loop.
out = []
MODE = 0  # 0 race, 1 cookie jars
await start_board_pie(2, MODE)




async def wait_for(fn, maxs=60):
    for _ in range(int(maxs * 20)):
        if fn():
            return True
        await asyncio.sleep(0.05)
    return False


def label(sp):
    return sp.get_actor_label().replace('Space_', '') if sp else None


await asyncio.sleep(4)
await roll_for_order()
w0 = srv()
cl = [w for w in worlds() if w != w0][0]
g = gm()
G = gs()
g.set_editor_property('bMinigames', False)
spaces = [a for a in u.GameplayStatics.get_all_actors_of_class(w0, u.Actor) if 'BoardSpace' in a.get_class().get_name()]
cl_idx = gp(u.GameplayStatics.get_player_controller(cl, 0).get_editor_property('player_state'), 'BallIndex')
ps_by = {gp(p, 'BallIndex'): p for p in G.get_editor_property('player_array')}
cps = ps_by[cl_idx]
hps = next(p for i, p in ps_by.items() if i != cl_idx)


def ahead(s, n):
    for _ in range(n):
        if gp(s, 'Kind') in (5, 6, 11):
            return None
        s = gp(s, 'Next')
        if not s:
            return None
    return s


def lands_on(kind, d):
    return next(s for s in spaces if gp(s, 'Kind') not in (0, 5, 6, 11) and ahead(s, d) and gp(ahead(s, d), 'Kind') == kind
                and 'Short' not in s.get_actor_label())


async def turn_of(ps, maxs=90):
    # Only skip unrelated turns while waiting for this test's subject.
    for _ in range(maxs*10):
        if gsv('Stage')==1:
            if gsv('TurnPlayer')==ps:
                return True
            g.call_method('ClearTurnTimers')
            g.call_method('EndTurn')
        await asyncio.sleep(.1)
    raise AssertionError((gsv('Stage'),out))


async def turn_over(ps, maxs=60):
    trace, last = [], None
    for _ in range(maxs * 20):
        if gsv('TurnPlayer') != ps or gsv('Phase') != 1:
            break
        cur = (gsv('Stage'), gsv('MovesLeft'), label(gp(ps, 'Space')))
        if cur != last:
            trace.append(cur); last = cur
        await asyncio.sleep(0.05)
    return trace


# 5. a race: swap (the player die), eruption and chance (the number die), red and the lava chute
g.call_method('DevMode', (0, 2))
g.call_method('DevJar', (None,))
for kind, name in ((7, 'swap'), (8, 'eruption'), (4, 'chance'), (2, 'red'), (10, 'chute')):
    who = cps if name in ('eruption', 'chance') else hps
    other = hps if who == cps else cps
    await turn_of(who)
    g.set_editor_property('RollWait', 30.0)
    # the other piece well ahead, so it is the leader the dice favour
    g.call_method('DevPlace', (other, next(s for s in spaces if gp(s, 'ToGoal') == 14)))
    await asyncio.sleep(0.3)
    g.call_method('DoRoll')
    assert await wait_for(lambda: gsv('Stage') == 2 and gsv('Dice') > 0, 4)
    d = gsv('MovesLeft')
    src = lands_on(kind, d)
    g.call_method('DevPlace', (who, src))
    before = (gp(who, 'Space').get_actor_label(), gp(other, 'Space').get_actor_label(), gp(who, 'Space') and gp(gp(who, 'Space'), 'ToGoal'), gp(gp(other, 'Space'), 'ToGoal'))
    if name == 'swap':
        await wait_for(lambda: gsv('Stage') == 7, 15)
        await asyncio.sleep(1.0)
        await shot(w0, 'pick_die_host', 1280)
    if name == 'eruption':
        await wait_for(lambda: gsv('Stage') == 8 and gsv('Dice') > 0, 25)
        await asyncio.sleep(0.4)
        assert gp(gs(cl),'Dice')==gp(g,'Amount')
        await shot(cl, 'number_die_client', 1280)
    tr = await turn_over(who)
    g.set_editor_property('RollWait', 30.0)
    out.append((name, d, before, (gp(gp(who, 'Space'), 'ToGoal'), gp(gp(other, 'Space'), 'ToGoal')), [t for t in tr if t[0] >= 5][:6]))

stop_pie()
out
