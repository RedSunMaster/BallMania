# The board's two modes and new spaces with real network players (docs/board-game.md): cookie jars (open from the
# host, skip from the client, the last jar wins), the mine-cart ride, and the swap, eruption, chance, red and lava
# chute spaces in a race.
#   python Tools/mp_test/run.py Tools/mp_test/board_jars.py
# The game instance's mode can't be set from Python, so the test uses the game mode's DevMode, then PrepJars; DevJar
# and DevPurse put the jar and set a player's shards and jars.
# Pieces are put where each check needs them with DevPlace(Player, Space).
# Screenshots: Saved/MpTest/jar_ask_host.png, jar_moved_host.png, jar_skip_client.png, ride_host.png,
# pick_die_host.png, number_die_client.png, jar_win_client.png.
MAP = '/Game/BallMania/Board/Maps/Board_MagmaFoundry'
out = []
if not worlds():
    L.load_level(MAP)
await start_pie(2)


async def wait_for(fn, maxs=60):
    for _ in range(int(maxs * 20)):
        if fn():
            return True
        await asyncio.sleep(0.05)
    return False


def label(sp):
    return sp.get_actor_label().replace('Space_', '') if sp else None


await asyncio.sleep(4)
if gsv('Phase') == 0:
    gm().call_method('StartMatch'); gm().call_method('StartRound')
await wait_for(lambda: gsv('Phase') == 1, 30)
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
    return await wait_for(lambda: gsv('Stage') == 1 and gsv('TurnPlayer') == ps, maxs)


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


def shards(ps):
    return gp(ps, 'MatchPoints')


# 1. cookie jars: everyone starts with 10 shards, the jar is away from everyone
g.call_method('DevMode', (1, 2))
g.call_method('PrepJars')
jar = gsv('JarSpace')
start = next(s for s in spaces if gp(s, 'Kind') == 0)
out.append(('prep', shards(hps), shards(cps), label(jar), round(jar.get_actor_location().distance(start.get_actor_location()) / 100)))

# 2. the host passes the jar with 25 shards and opens it ({jump})
g.set_editor_property('RollWait', 30.0)
g.set_editor_property('JarWait', 30.0)
blue = [s for s in spaces if gp(s, 'Kind') == 1 and gp(gp(s, 'Prev'), 'Kind') not in (0, 5, 11) and 'Short' not in s.get_actor_label()]
await turn_of(hps)
g.call_method('DevJar', (blue[3],))
g.call_method('DevPlace', (hps, gp(blue[3], 'Prev')))
g.call_method('DevPurse', (hps, 25, 0))
await asyncio.sleep(0.4)
await key(w0, ['SpaceBar'])
asked = await wait_for(lambda: gsv('Stage') == 9, 15)
await asyncio.sleep(0.8)
await shot(w0, 'jar_ask_host', 1280)
await key(w0, ['SpaceBar'])
await wait_for(lambda: gsv('JarSpace') != blue[3], 5)
await asyncio.sleep(1.0)
await shot(w0, 'jar_moved_host', 1280)
moved = gsv('JarSpace')
await turn_over(hps)
out.append(('open', asked, gp(hps, 'Jars'), shards(hps), label(blue[3]), label(moved)))

# 3. the client passes the new jar and skips it ({prev})
await turn_of(cps)
g.call_method('DevJar', (blue[6],))
g.call_method('DevPlace', (cps, gp(blue[6], 'Prev')))
g.call_method('DevPurse', (cps, 30, 0))
await asyncio.sleep(0.4)
await key(cl, ['SpaceBar'])
asked = await wait_for(lambda: gsv('Stage') == 9, 15)
await asyncio.sleep(0.8)
await shot(cl, 'jar_skip_client', 1280)
await key(cl, ['Left'])
tr = await turn_over(cps)
out.append(('skip', asked, gp(cps, 'Jars'), shards(cps), label(gsv('JarSpace')), tr[-3:]))

# 4. the mine cart: from the temple, any roll rides down to the start for free
goal = next(s for s in spaces if gp(s, 'Kind') == 6)
await turn_of(hps)
g.call_method('DevPlace', (hps, goal))
await asyncio.sleep(0.3)
g.call_method('DoRoll')
await wait_for(lambda: gsv('bRiding'), 20)
await asyncio.sleep(1.5)
await shot(w0, 'ride_host', 1280)
tr = await turn_over(hps)
rails = [t for t in tr if t[2] and 'Rail' in t[2]]
out.append(('ride', gsv('Dice'), len(rails), tr[-1] if tr else None, label(gp(hps, 'Space'))))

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
    d = gsv('Dice')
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
        await shot(cl, 'number_die_client', 1280)
    tr = await turn_over(who)
    g.set_editor_property('RollWait', 0.5)
    out.append((name, d, before, (gp(gp(who, 'Space'), 'ToGoal'), gp(gp(other, 'Space'), 'ToGoal')), [t for t in tr if t[0] >= 5][:6]))

# 6. the last jar wins: the client has 1 of 2 jars and passes the jar
g.call_method('DevMode', (1, 2))
await turn_of(cps)
g.set_editor_property('RollWait', 0.5)
g.set_editor_property('JarWait', 1.0)
g.call_method('DevJar', (blue[2],))
g.call_method('DevPlace', (cps, gp(blue[2], 'Prev')))
g.call_method('DevPurse', (cps, 40, 1))
await asyncio.sleep(0.3)
g.call_method('DoRoll')
await wait_for(lambda: gsv('Phase') == 2, 30)
await asyncio.sleep(2.5)
await shot(cl, 'jar_win_client', 1280)
out.append(('win', str(gsv('WinnerName')), gp(cps, 'BallIndex'),
            [(gp(p, 'BallIndex'), gp(p, 'Placement'), str(gp(p, 'ResultText'))) for p in G.get_editor_property('player_array')]))
stop_pie()
out
