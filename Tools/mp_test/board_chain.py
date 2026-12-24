# Cookie Grab: spaces that chain, plain stones, and where the new jar goes (24 December 2026). From a clean Lobby:
#   python Tools/mp_test/run.py Tools/mp_test/board_chain.py
# Three windows on The Crater at 75 ms, minigames off, each case placed by hand on the real map:
#  - the 90 spaces' kinds and meshes match Tools/magma_loop_layout.py on every machine (plain stones, no blue)
#  - a plain stone pays nothing; a forward 3 onto a red loses 3 and says CHAIN x2! on every machine
#  - two players on swap spaces stop at ONLY ONCE A TURN!; the lava chute's landing counts; a chain at the cap stops
#  - a jar reached by a swap is offered and bought, the turn goes on, and the new jar comes from the same draw as
#    layout.place_jar works out from everyone's place
#  - the space under the jar waits: too poor, a red takes nothing (THE JAR COVERS THIS SPACE); bought, the jar leaves
#    and the red counts
#  - a player who leaves while a chain is called out: the next player's turn starts
#  - the last cookie bought in a chain ends the game
# Then the race board: a forward 3 onto a red still says NO CHAIN.
# Offline twin, much wider: Saved/playtest24/board/bp_check.py. Writes Saved/MpTest/chain.json and chain_*.png
import sys, json
sys.path.insert(0, u.Paths.convert_relative_path_to_full(u.Paths.project_dir()) + 'Tools')
import importlib, magma_loop_layout as layout
importlib.reload(layout)
KIND = dict(Start=0, B=1, R=2, Y=3, E=4, Fork=5, W=7, X=8, G=9, C=10)
MESH = dict(B='Blank', R='Loss', Y='Yellow', E='Purple', Fork='Green', W='Orange', X='Charcoal', G='Cyan', C='Brown')
CODE = [s['kind'] for s in layout.SPACES]
SPOT = {k: [s['id'] for s in layout.SPACES if s['kind'] == k] for k in KIND}
log = {}
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()


async def until(f, secs=30, what=''):
    for _ in range(int(secs * 30)):
        if f():
            return
        await asyncio.sleep(1 / 30)
    raise AssertionError((what, gsv('Stage'), gsv('EventText'), gsv('MovesLeft'), log))


def idx(p):
    return gp(gp(p, 'Space'), 'Index')


async def my_turn(p):
    for _ in range(12):
        await until(lambda: gsv('Stage') == 1, 30, 'turn')
        call('ClearTurnTimers')
        if gsv('TurnPlayer') == p:
            return
        call('EndTurn')
        await asyncio.sleep(.2)
    raise AssertionError('no turn for this player')


async def land(p, i, stop=None):
    """puts the player on a space, sets it off and follows the turn; returns every line of text shown, by machine"""
    await my_turn(p)
    call('DevPlace', p, spaces[i])
    await asyncio.sleep(.4)
    seen = [[] for _ in machines]
    last = [gp(gs(w), 'CalloutId') for w in machines]
    call('Land')
    for _ in range(3000):
        for m, w in enumerate(machines):
            if gp(gs(w), 'CalloutId') != last[m]:       # what Shout shows (EventText is the line at the bottom)
                last[m] = gp(gs(w), 'CalloutId')
                seen[m].append(str(gp(gs(w), 'Callout')))
        links = list(gp(g, 'ChainSeen'))
        assert len(set(links)) == len(links) <= gp(g, 'ChainMax'), links
        if gsv('Stage') in (0, 1) or gsv('Phase') != 1 or stop and stop():
            return seen
        await asyncio.sleep(1 / 30)
    raise AssertionError(('a turn that never ends', seen))


class Draw:
    def choice(self, x):
        self.x = sorted(x)
        return x[0]


settings = u.get_default_object(u.LevelEditorPlaySettings)
dims = {k: gp(settings, k) for k in ('new_window_width', 'new_window_height', 'client_window_width', 'client_window_height')}
for k in dims:
    settings.set_editor_property(k, 1280 if k.endswith('width') else 718)
try:
    await start_board_pie(3, 1, 3, 30)
    g = gm()

    def call(name, *a):
        return g.call_method(name, a)
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 90.)
    g.set_editor_property('ForkWait', .4)
    await roll_for_order()
    machines = [srv()] + [w for w in worlds() if w != srv()]
    set_lag(75, False)
    spaces = list(gp(g, 'SpaceList'))
    by_ball = {gp(p, 'BallIndex'): p for p in gsv('Order')}

    def owner(w):
        return by_ball[gp(gp(u.GameplayStatics.get_player_controller(w, 0), 'player_state'), 'BallIndex')]
    a, b, c = (owner(w) for w in machines)      # host, client 1, client 2

    # the map, on every machine
    for w in machines:
        here = {gp(s, 'Index'): s for s in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BoardSpace' in s.get_class().get_name()}
        assert len(here) == 90
        for i, s in here.items():
            assert gp(s, 'Kind') == KIND[CODE[i]] and gp(s, 'JarOK') == (CODE[i] in layout.JAR_KINDS), i
            mesh = s.get_component_by_class(u.StaticMeshComponent).static_mesh
            assert i == 0 or mesh.get_name() == 'SM_Board_Space_' + MESH[CODE[i]], (i, mesh.get_name())
    log['map'] = {k: len(v) for k, v in SPOT.items()}
    first = Draw()
    layout.place_jar(first, [0, 0, 0])
    assert gp(gsv('JarSpace'), 'Index') in first.x, 'the first jar'

    # a plain stone
    call('DevJar', spaces[SPOT['B'][0]])
    quiet = SPOT['B'][4]
    call('DevPurse', a, 5, 0)
    seen = await land(a, quiet)
    assert gp(a, 'MatchPoints') == 5 and not any('CRUMB' in t for t in seen[0]), seen
    await shot(machines[1], 'chain_plain', 1280)
    log['plain'] = seen[0]

    # forward 3 onto a red (whichever way the fork on the way goes, if there is one)
    def ends(i, n):
        if not n:
            return {i}
        return set().union(*(ends(j, n - 1) for j in layout.exits(layout.SPACES[i])))
    red = next(i for i in SPOT['Y'] if {CODE[j] for j in ends(i, 3)} == {'R'})
    call('DevPurse', b, 5, 0)
    seen = await land(b, red)
    assert idx(b) in ends(red, 3) and gp(b, 'MatchPoints') == 2, (idx(b), gp(b, 'MatchPoints'), seen)
    assert all('CHAIN x2!' in s for s in seen), seen
    log['forward onto red'] = (red, idx(b), seen[0])

    # the cap
    g.set_editor_property('ChainMax', 1)
    call('DevPurse', a, 5, 0)
    seen = await land(a, red)
    assert 'CHAIN OVER!' in seen[0] and gp(a, 'MatchPoints') == 5, seen
    g.set_editor_property('ChainMax', 6)
    log['cap'] = seen[0]

    # the jar stands on that red: too poor to buy, and the red waits (at a fork AutoFork takes the way to the jar)
    under = min(ends(red, 3))
    call('DevJar', spaces[under])
    seen = await land(a, red)
    assert idx(a) == under and gp(a, 'MatchPoints') == 5 and all('THE JAR COVERS THIS SPACE' in s for s in seen), (idx(a), seen)
    call('DevJar', spaces[SPOT['B'][0]])
    log['covered'] = seen[0]

    # the lava chute: back 8, then that space counts
    chute = SPOT['C'][0]
    seen = await land(a, chute)
    links = list(gp(g, 'ChainSeen'))
    assert links[0] == chute and (len(links) > 1 or CODE[idx(a)] in ('B', 'Start', 'Fork')), (links, seen)
    log['chute'] = (links, seen[0])

    # swaps: everyone else stands on a swap space, so the chain runs until a space comes up twice
    w1, w2, w3 = SPOT['W'][:3]
    call('DevPlace', b, spaces[w2])
    call('DevPlace', c, spaces[w3])
    seen = await land(a, w1)
    links = list(gp(g, 'ChainSeen'))
    assert 'ONLY ONCE A TURN!' in seen[0] and set(links) <= {w1, w2, w3} and len(links) >= 2, (links, seen)
    assert sorted(idx(p) for p in (a, b, c)) == sorted((w1, w2, w3))
    log['swaps'] = (links, seen[0])

    # a jar reached by a swap: bought, and the new jar drawn as place_jar draws it
    g.set_editor_property('JarWait', 1.)
    # the first jar stands on a plain stone, the second on a red, which takes its 3 crumbs once the jar has left
    for buyer, others, jar, left in ((b, (a, c), SPOT['B'][5], 5), (a, (b, c), SPOT['R'][5], 2)):
        for q in others:
            call('DevPlace', q, spaces[jar])
            call('DevPurse', q, 4, 0)
        call('DevJar', spaces[jar])
        call('DevPurse', buyer, 20, 0)
        task = asyncio.ensure_future(land(buyer, w1))
        await until(lambda: gsv('JarSpace') != spaces[jar], 40, 'jar moves')
        everyone = [a, b, c]
        order = list(gsv('Order'))
        want = Draw()
        layout.place_jar(want, [idx(p) for p in everyone], jar, everyone.index(buyer), gsv('MovesLeft'),
                         {i for i, p in enumerate(everyone) if order.index(p) <= gp(g, 'TurnIndex')}, [gp(p, 'Standing') - 1 for p in everyone])
        got = sorted(gp(s, 'Index') for s in gp(g, 'JarCands'))
        assert got == want.x, (got, want.x, [idx(p) for p in everyone])
        new = gp(gsv('JarSpace'), 'Index')
        assert new in got and layout.SPACES[new]['zone'] != layout.SPACES[jar]['zone'] and new not in [idx(p) for p in everyone]
        await task
        assert gp(buyer, 'Jars') == 1 and gp(buyer, 'MatchPoints') == left, (gp(buyer, 'Jars'), gp(buyer, 'MatchPoints'))
        log.setdefault('jar by swap', []).append((jar, new, got))

    # leaving while the chain is called out
    leaver = machines[2]
    call('DevJar', spaces[SPOT['B'][0]])
    task = asyncio.ensure_future(land(c, red, stop=lambda: str(gsv('Callout')).startswith('CHAIN') or gsv('TurnPlayer') != c))
    await task
    u.SystemLibrary.execute_console_command(leaver, 'disconnect')
    machines = machines[:2]
    await until(lambda: len(gsv('Order')) == 2 and gsv('Stage') == 1, 20, 'next turn after a leaver')
    log['leaver'] = gp(gsv('TurnPlayer'), 'BallIndex')

    # the last cookie, bought in a chain
    jar = SPOT['B'][5]
    call('DevPlace', b, spaces[jar])
    call('DevJar', spaces[jar])
    call('DevPurse', a, 15, 2)
    await land(a, w1)
    await until(lambda: gsv('Phase') == 2, 20, 'the end')
    assert gp(a, 'Jars') == 3 and gp(a, 'Placement') == 1
    await asyncio.sleep(2)
    await shot(machines[1], 'chain_win', 1280)
    log['win'] = True
    set_lag(0, False)
    stop_pie()
    await asyncio.sleep(1)

    # the race: nothing has changed
    await start_board_pie(2, 0)
    g = gm()
    g.set_editor_property('bMinigames', False)
    g.set_editor_property('RollWait', 90.)
    await roll_for_order()
    machines = [srv()]
    spaces = list(gp(g, 'SpaceList'))

    def third(s):
        for _ in range(3):
            s = gp(s, 'Next') if s and gp(s, 'Kind') not in (5, 6, 11) else None
        return s
    start = next(i for i, s in enumerate(spaces) if gp(s, 'Kind') == 3 and third(s) and gp(third(s), 'Kind') in (2, 3, 4, 7, 8))
    p = gsv('TurnPlayer')
    await my_turn(p)
    call('DevPlace', p, spaces[start])
    await asyncio.sleep(.4)
    call('Land')
    race = []
    for _ in range(600):
        t = str(gsv('Callout'))
        if t and t not in race:
            race.append(t)
        if gsv('Stage') in (0, 1):
            break
        await asyncio.sleep(1 / 30)
    assert 'NO CHAIN' in race and gp(p, 'Space') == third(spaces[start]), race
    log['race'] = race
finally:
    set_lag(0, False)
    if worlds():
        stop_pie()
    for k, v in dims.items():
        settings.set_editor_property(k, v)
    with open(SHOTS + 'chain.json', 'w') as fp:
        json.dump(log, fp, indent=1)
log
