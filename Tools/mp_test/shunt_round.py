"""Shunt!, host and one client. Editor open on the Shunt map, Play stopped:
    python Tools/mp_test/run.py Tools/mp_test/shunt_round.py
MODE 'rules' (about a minute): every rule once. Balls are put in place and wagons re-centred by force; the rams, the lever, the block and the crash are real touches.
At the end the client leaves in play, so a filler must take its side and start where it was.
MODE 'round': one normal round on its own clock with both balls ramming, then a second round starts clean. MODE 'large': the yard for 7 or more, with two players, for a picture.
MODE 'rams': the client rams six times from a full run-up, boosting at different places; none may be refused. MODE 'view': pictures of lining up a ram, with the camera's height left as the game gives it, then a level result, forced. LAG is one way, in ms. SHU_PITCH holds the camera at another height.
Change the two lines below, or set SHU_MODE and SHU_LAG before this file runs. Returns what was seen; a failed check raises. Play is stopped at the end either way."""
import math
import time
from pathlib import Path

MODE = globals().get('SHU_MODE', 'rules')
LAG = globals().get('SHU_LAG', 0)
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'new_games/2026-12-25/shunt/game/shots/'
LOG = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())) / 'BallMania.log'
FLOOR = 2000
WHY = 'nothing', 'no round', 'frozen', 'no such kind', 'too soon', 'ball too far', 'no wagon there', 'not at the wagon', 'the kind does not fit', 'no wagon'
PITCH = globals().get('SHU_PITCH', None if MODE == 'view' else -30)       # None: leave the camera's height alone
said = []
touches, seen, tick = [], dict(sent=0, no=0, yes=0, at=0, **{'from': None}), None


def ok(what, seen=''): said.append('%s: %s' % (what, seen))
def actors(w, name): return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name() == name + '_C']
def players(w): return {gp(p, 'BallIndex'): p for p in gs(w).get_editor_property('player_array')}
def index(b): return gp(b.get_editor_property('player_state'), 'BallIndex')
def balls(w): return {index(b): b for b in actors(w, 'BP_SHU_Ball') if b.get_editor_property('player_state')}
def wagon(w): return actors(w, 'BP_SHU_Wagon')[0]
def vel(w): return gp(wagon(w), 'SimVel').x
def where(w): return gp(wagon(w), 'SimPos').x
def now(): return gs().get_server_world_time_seconds()
def team(w): return {i: gp(p, 'TeamIndex') for i, p in sorted(players(w).items())}
def points(w): return {i: gp(p, 'Points') for i, p in sorted(players(w).items())}
def score(w): return list(gp(gs(w), 'TeamScores'))
def toward(i): return 1 if team(srv())[i] == 0 else -1          # ORANGE (0) pushes to +X


def rings(w):
    return {i: (gp(b, 'TeamRing').get_editor_property('Team'), gp(b, 'TeamRing').get_editor_property('static_mesh').get_name() if gp(b, 'TeamRing').get_editor_property('static_mesh') else None) for i, b in sorted(balls(w).items())}


async def until(test, limit=6, what=''):
    end = time.monotonic() + limit
    while not test():
        if time.monotonic() > end:
            raise AssertionError('timed out: %s | %s' % (what, dict(score=[score(w) for w in worlds()], points=[points(w) for w in worlds()], phase=gsv('Phase'), left=gsv('TimeLeft'), wagon=[(round(where(w)), round(vel(w)), gp(wagon(w), 'bLive')) for w in worlds() if actors(w, 'BP_SHU_Wagon')])))
        await asyncio.sleep(.01)


def face(w, yaw):
    pc = u.GameplayStatics.get_player_controller(w, 0)
    pc.set_control_rotation(u.Rotator(roll=0, pitch=pc.get_control_rotation().pitch if PITCH is None else PITCH, yaw=yaw))


def place(w, x, y, z=27, yaw=0):
    """Forced: put a window's own ball somewhere, on that machine and on the host."""
    me = mypawn(w)
    for b in {me, balls(srv())[index(me)]}:
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(x, y, FLOOR + z), False, True)
    face(w, yaw)


async def grab(name):
    for w, who in ((host, 'host'), (client, 'client')):
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
        os.makedirs(SHOTS, exist_ok=True)
        open(SHOTS + '%s_%s_%d.png' % (name, who, LAG), 'wb').write(base64.b64decode(r['image']['data']))


def watch(_):
    """Every frame: what the client sent, and what the host made of it. The reasons are the host's own numbers just after."""
    if seen.get('error') or not actors(client, 'BP_SHU_Ball'):       # the client has left
        return
    try:
        mine_, his = mypawn(client), balls(host)[ci]
        n = gp(mine_, 'TouchSent')
        if n > seen['sent']:
            v, c = mine_.get_actor_location(), wagon(client)
            seen['from'], seen['speed'] = v, gp(mine_, 'Speed')
            touches.append('%.2f sent %d at %d: ball %s, wagon %d at %d on the client' % (now(), n, seen['speed'], r1(v), round(vel(client)), round(c.get_actor_location().x)))
        no, yes = gp(his, 'TouchRefused'), gp(his, 'TouchTaken')
        if no > seen['no'] or yes > seen['yes']:
            c = wagon(host)
            since = now() - 2 * gp(his, 'BmpAge') - .2
            touches.append('%.2f %s: gap %d of %d, live %s, frozen %s, phase %s, since the one before %.2f, look back %.2f, out of the wagon by %d (%d allowed), wagon at %d going %d' % (now(), 'REFUSED, %s, gap then %d' % (WHY[gp(his, 'RefusedWhy')], gp(his, 'RefusedGap')) if no > seen['no'] else 'taken', gp(his, 'Gap'), gp(his, 'GapMax'), gp(c, 'bLive'), gp(his, 'Frozen'), gsv('Phase'), u.GameplayStatics.get_time_seconds(host) - seen['at'], now() - since, c.call_method('ProofGap', (seen['from'], since)), gp(his, 'TouchProof'), round(where(host)), round(vel(host))))
        seen.update(sent=n, no=no, yes=yes, at=gp(his, 'HostTouchedAt'))
    except Exception as e:
        seen['error'] = repr(e)[:200]


async def begin():
    gm().call_method('StartMatch')
    await asyncio.sleep(.3)
    if gsv('Phase') != 1:
        gm().call_method('StartRound')
    await until(lambda: all(gp(gs(w), 'Phase') == 1 for w in worlds()), 6, 'round starts')


async def answered():
    """Every touch the client sent has its answer. Moving its ball while one is on its way would get an honest touch refused."""
    end = time.monotonic() + 4
    while time.monotonic() < end:
        n = gp(mypawn(client), 'TouchSent')
        await asyncio.sleep(.1 + 2 * LAG / 1000)
        b = balls(host)[ci]
        if n == gp(mypawn(client), 'TouchSent') == gp(b, 'TouchTaken') + gp(b, 'TouchRefused'):
            return


async def centre():
    """Forced: the wagon back in the middle, still, by its own Open. Both balls well out of its way."""
    await answered()
    place(host, -toward(hi) * 1500, 900, 200)
    place(client, -toward(ci) * 1500, -900, 200)
    await asyncio.sleep(.1 + 2 * LAG / 1000)      # a touch already on its way has to find the wagon where the client saw it
    wagon(srv()).call_method('Open')
    await until(lambda: all(abs(where(w)) < 5 and abs(vel(w)) < 5 for w in worlds()), 3, 'wagon in the middle on both')


async def ram(w, i, boost=620):
    """A real run-up along the track into the wagon's end. The start is forced. Returns the push the host gave the wagon."""
    d, taken = toward(i), gp(balls(srv())[i], 'TouchTaken')
    place(w, -d * 1550, 0, yaw=0 if d > 0 else 180)
    await asyncio.sleep(.15 + 2 * LAG / 1000)
    was = vel(srv())
    roll = kick(w, ['W'], 2.4)
    if boost:
        await until(lambda: abs(mypawn(w).get_actor_location().x - wagon(w).get_actor_location().x) < boost, 4, 'close enough to boost')
        kick(w, ['LeftShift'], .1)
    await until(lambda: gp(balls(srv())[i], 'TouchTaken') > taken, 4, 'the ram counts')
    await asyncio.sleep(.03)
    return roll, (vel(srv()) - was) * d


def claim(b, at, kind, d):
    """Forced: put the host's copy of a ball there and report a touch from it, in one go. Taken or not, the wagon's speed, the score."""
    n = gp(b, 'TouchTaken')
    b.set_actor_location(at, False, True)
    b.call_method('Server_Touch', (wagon(host), kind, 700., float(d), 1., at))
    return gp(b, 'TouchTaken') > n, round(vel(host)), score(host)


async def drawn_on():
    """A wagon stopped at speed: for one trip the client still draws it rolling, and a ball in front of it there is believed. All forced."""
    await centre()
    d, b, cart = toward(hi), balls(host)[ci], wagon(host)
    for _ in range(6):            # pushes add up, so a few make it fast
        if abs(vel(host)) < 1250:
            cart.call_method('Struck', (balls(host)[hi], 1, 2200., float(d)))
    await asyncio.sleep(.35)
    v, trip = abs(vel(host)), gp(b, 'BmpAge')
    cart.call_method('Struck', (balls(host)[hi], 4, 0., float(d)))
    stop, t0 = where(host), now()
    assert abs(vel(host)) < 1, 'the lever did not stop it'
    await until(lambda: now() - t0 > trip, 1, 'one trip')
    got = claim(b, V(stop + d * (v * trip + 285), 0, FLOOR + 27), 2, -d)
    assert got[0] and got[1] == 0 and abs(where(host) - stop) < 1, ('in front of a wagon just stopped', got, v, trip, WHY[gp(b, 'RefusedWhy')])
    ok('in front of a wagon just stopped (asked directly)', 'going %d, trip %.2f, believed %d further on, wagon still' % (v, trip, v * trip))


async def rams():
    """The client's rams only. Every one has to be believed, however far the host's copy lags."""
    await begin()
    gaps, pushes = [], []
    for boost in (620, 900, 450, 750, 620, 900):
        if gsv('TimeLeft') < 12:
            break
        await centre()
        try:
            roll, push = await ram(client, ci, boost)
        except AssertionError:
            raise AssertionError(('no ram counted', WHY[gp(balls(host)[ci], 'RefusedWhy')], gp(balls(host)[ci], 'RefusedGap')))
        gaps.append((round(gp(balls(host)[ci], 'Gap')), round(gp(balls(host)[ci], 'GapMax'))))
        pushes.append(round(push))
        await roll
    await answered()
    b = balls(host)[ci]
    honest = gp(b, 'TouchRefused')
    # the wider bound itself, asked directly: the host's copy of a boosted ball lags by 450, then by 650
    far = []
    for lag in (450, 650):
        await centre()
        d = toward(ci)
        place(client, -d * 1550, 0, yaw=0 if d > 0 else 180)
        await asyncio.sleep(.15 + 2 * LAG / 1000)
        roll = kick(client, ['W', 'LeftShift'], .8)
        await until(lambda: gp(b, 'LastVelocity').x * d > 1000, 3, 'the host has it boosting')
        n = gp(b, 'TouchTaken')
        b.set_actor_location(V(-d * (285 + lag), 0, FLOOR + 27), False, True)
        b.call_method('Server_Touch', (wagon(host), 1, 1200., float(d), 1., V(-d * 285, 0, FLOOR + 27)))
        far.append((lag, 'taken' if gp(b, 'TouchTaken') > n else 'refused, ' + WHY[gp(b, 'RefusedWhy')], round(gp(b, 'Gap')), round(gp(b, 'GapMax')), round(vel(host))))
        await roll
    ok('a lag made by force (gap, answer, gap seen, allowed, wagon speed)', far)
    ok('client rams', 'gap of allowed %s, pushes %s, sent %d, taken %d, refused %d' % (gaps, pushes, gp(mypawn(client), 'TouchSent'), gp(b, 'TouchTaken'), honest))
    said.extend(touches)
    assert len(gaps) >= 5 and honest == 0, 'an honest ram was refused, or too few were made'
    assert far[0][1] == 'taken' and 'too far' in far[1][1], far


async def view():
    """What a player sees: the camera's height is the game's own, only its heading is turned. Each window stands at its own end, facing the wagon."""
    await begin()
    for who, w, i in (('host', host, hi), ('client', client, ci)):
        await centre()
        for x, n in ((host, hi), (client, ci)):
            place(x, -toward(n) * 1550, 0, yaw=0 if toward(n) > 0 else 180)
        await asyncio.sleep(1)
        said.append('  camera pitch %s' % [round(u.GameplayStatics.get_player_controller(x, 0).get_control_rotation().pitch, 1) for x in (host, client)])
        await grab('view%s_%s_1_runup'  % ('' if PITCH is None else PITCH, who))
        roll = kick(w, ['W'], 2.6)
        await until(lambda: abs(mypawn(w).get_actor_location().x - wagon(w).get_actor_location().x) < 700, 4, 'near the wagon')
        await grab('view%s_%s_2_near'  % ('' if PITCH is None else PITCH, who))
        await until(lambda: vel(host) * toward(i) > 200, 4, 'rolling at the other window')
        await grab('view%s_%s_3_coming'  % ('' if PITCH is None else PITCH, who))
        await roll
    # the wagon's own tag, from the side: the host rams, the client looks on
    await centre()
    roll, _ = await ram(host, hi)
    place(client, toward(hi) * 250, -900, 60, yaw=90)
    await asyncio.sleep(.3)
    await grab('view_tag')
    words = [str(gp(gp(wagon(w), 'CreditTag').get_user_widget_object(), 'NameText').get_text()) for w in (host, client)]
    assert words[0] == words[1] and words[0].startswith('PUSHED BY '), words
    ok('the tag over the wagon, on both', words[0])
    await roll
    ok('pictures', 'view_host_* while the host rams, view_client_* while the client does; the other window is the one it comes at')
    for side in (0, 1):           # forced: a level round
        gp(gm(), 'Teams').call_method('AddTeamScore', (side, 2 - score(host)[side]))
    gm().call_method('FinishMinigame')
    await results('results_level')
    assert gsv('WinnerName') == 'DRAW!' or '\n2-2, ON ' in gsv('WinnerName'), gsv('WinnerName')


async def rules():
    # the split, the rings and the wagon, before the round
    assert sorted(team(host).values()) == [0, 1] and team(host) == team(client), (team(host), team(client))
    assert rings(host) == rings(client) and {v[1] for v in rings(host).values()} == {'SM_Team_Ring', 'SM_Team_Spikes'}, (rings(host), rings(client))
    assert not actors(host, 'BP_SHU_Bot') and len(actors(client, 'BP_SHU_Wagon')) == 1
    for i, b in balls(host).items():
        assert b.get_actor_location().x * toward(i) < 0, 'started on the wrong side'
    ok('split and rings', rings(host))
    sizes = [round(gp(b, 'TeamRing').get_editor_property('relative_scale3d').x, 2) for w in (host, client) for i, b in sorted(balls(w).items(), key=lambda q: q[1] != mypawn(w))]
    assert sizes == [1.15, 1, 1.15, 1], sizes
    ok('ring sizes, your own then the other, host then client', sizes)
    walls = {who: [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.StaticMeshActor) if any(str(t).endswith('ExtensionWall') for t in a.tags)] for who, w in (('host', host), ('client', client))}
    drawn = {who: [str(a.tags[0]) for a in v if not a.get_editor_property('hidden')] for who, v in walls.items()}
    assert all(len(v) == 8 for v in walls.values()) and not any(drawn.values()), (drawn, {k: len(v) for k, v in walls.items()})
    ok('invisible walls hidden on both', '8 each')
    await begin()
    await centre()
    # the client's ram: boost at the end of a run-up
    before = points(host)[ci]
    roll, push = await ram(client, ci)
    assert push > 700, push
    back = balls(host)[ci].get_velocity().x * toward(ci)
    await until(lambda: vel(client) * toward(ci) > 200, 1.5, 'the client sees it roll')
    await grab('ram')
    await until(lambda: all(points(w)[ci] >= before + 3 for w in worlds()), 3, 'metres paid')
    assert index_of(gp(wagon(host), 'Holder')) == index_of(gp(wagon(client), 'Holder')) == ci
    assert back < 100, ('the rammer was not thrown back', back)
    await roll
    ok('client ram with a run-up (start forced)', 'push %d, metres so far %s' % (push, points(host)))
    # the lever, on a wagon the host sends at the client's buffers
    done = False
    for go in range(3):
        await centre()
        roll, push = await ram(host, hi)
        had, taken = points(host)[ci], gp(balls(host)[ci], 'TouchTaken')
        place(client, wagon(client).get_actor_location().x + vel(client) * .1, 0, 345)
        await asyncio.sleep(.6 + 2 * LAG / 1000)
        done = gp(balls(host)[ci], 'TouchTaken') > taken and abs(vel(host)) < 5
        if go == 0 and not done or done:
            await grab('lever')
        await roll
        if done:
            break
    assert done, 'the lever never stopped it'
    await until(lambda: abs(vel(client)) < 5, 2, 'stopped on the client too')
    assert points(host)[ci] == had + 5, (had, points(host))
    ok('client on the lever (put above it by force)', 'stopped dead on both, +5 m, try %d' % (go + 1))
    # a body in the way
    await centre()
    roll, push = await ram(host, hi)
    v0, taken = abs(vel(host)), gp(balls(host)[ci], 'TouchTaken')
    place(client, where(client) + toward(hi) * 620, 40)
    await until(lambda: gp(balls(host)[ci], 'TouchTaken') > taken, 3, 'the block counts')
    await asyncio.sleep(.05)
    v1 = abs(vel(host))
    assert v0 - v1 > 110, (v0, v1)
    ok('client in the way', 'wagon %d to %d, drag included' % (v0, v1))
    await roll
    # a slow touch, the wagon's side, and a touch the host cannot believe: none moves it
    for hold in (.25, .2, .15, .12):          # a slow window rolls further on the same key: it has to touch below the ram speed
        await centre()
        place(client, -toward(ci) * 345, 0, yaw=0 if toward(ci) > 0 else 180)
        await asyncio.sleep(.1 + 2 * LAG / 1000)
        sent = gp(mypawn(client), 'TouchSent')
        await key(client, ['W'], hold)
        await asyncio.sleep(.3)
        await answered()
        if gp(mypawn(client), 'TouchSent') > sent and seen['speed'] < 300:
            break
        said.append('  slow touch tried again: %d touches, the last at %d' % (gp(mypawn(client), 'TouchSent') - sent, seen.get('speed', 0)))
    assert abs(where(host)) < 5, ('a slow touch moved the wagon', where(host), seen['speed'])
    slow = gp(mypawn(client), 'TouchSent') - sent
    for go in range(4):           # the slow touch's own knock may still be under way and undo the placing
        place(client, 0, -700, yaw=90)
        await asyncio.sleep(.3 + 2 * LAG / 1000)
        if all(math.dist((b.get_actor_location().x, b.get_actor_location().y), (0, -700)) < 60 for b in (mypawn(client), balls(host)[ci])):
            break
    else:
        raise AssertionError(('the ball would not stay beside the wagon', r1(mypawn(client).get_actor_location())))
    sent = gp(mypawn(client), 'TouchSent')
    start = mypawn(client).get_actor_location()
    roll, t0 = kick(client, ['W'], 1.6), time.monotonic()
    while time.monotonic() < t0 + 1.8 and gp(mypawn(client), 'TouchSent') == sent:
        await asyncio.sleep(.02)
    said.append('  side: rolled from %s to %s' % (r1(start), r1(mypawn(client).get_actor_location())))
    await roll
    await answered()
    # still, then every touch sent must have been answered. One that is neither taken nor refused was lost
    place(client, -toward(ci) * 1500, 0)
    await asyncio.sleep(.2 + 2 * LAG / 1000)
    await until(lambda: gp(mypawn(client), 'TouchSent') == gp(balls(host)[ci], 'TouchTaken') + gp(balls(host)[ci], 'TouchRefused'), 2, 'every touch sent is answered')
    side = gp(mypawn(client), 'TouchSent') - sent
    no = gp(balls(host)[ci], 'TouchRefused')
    sent, took = gp(mypawn(client), 'TouchSent'), gp(balls(host)[ci], 'TouchTaken')
    assert no == 0 and sent == took, ('an honest touch was refused', sent, took, no)
    ok('the client\'s own touches so far', 'sent %d, taken %d, refused %d' % (sent, took, no))
    place(client, -toward(ci) * 1500, 0)
    await asyncio.sleep(.3)
    balls(host)[ci].call_method('Server_Touch', (wagon(host), 1, 1500., float(toward(ci)), 1., V(-toward(ci) * 1500, 0, FLOOR + 27)))
    refused = gp(balls(host)[ci], 'TouchRefused') - no
    assert gp(balls(host)[ci], 'RefusedWhy') == 7, WHY[gp(balls(host)[ci], 'RefusedWhy')]
    assert abs(vel(host)) < 1 and abs(where(host)) < 5 and side > 0 and refused == 1, (vel(host), where(host), slow, side, refused)
    ok('slow touches, the side, and a false claim (asked directly)', 'touches %d and %d, refused %d, wagon still' % (slow, side, refused))
    if LAG:
        await drawn_on()
    # full steam, on the wagon's own clock, then one ram from the middle crashes it
    age = gp(wagon(host), 'SteamAt') - now()
    await until(lambda: gp(wagon(host), 'bSteam'), 14, 'full steam')
    await asyncio.sleep(.6)
    tilt = [round(gp(wagon(w), 'LeverTilt')) for w in (host, client)]
    assert min(tilt) > 80 and gp(wagon(host), 'Drag') < 150, (tilt, gp(wagon(host), 'Drag'))
    await grab('steam')
    ok('full steam', '%.1f s after we looked, lever down on both, drag %d' % (age, gp(wagon(host), 'Drag')))
    side = team(host)[ci]
    roll, push = await ram(client, ci)
    await until(lambda: score(host)[side] == 1, 6, 'the crash scores')
    late = V(where(host) - toward(ci) * 285, 0, FLOOR + 27)
    after = claim(balls(host)[hi], late, 1, toward(ci))
    assert after == (True, 0, score(host)) and score(host)[side] == 1, ('a touch just after the crash', after)
    await until(lambda: all(score(w)[side] == 1 for w in worlds()), 6, 'the crash scores on both')
    await grab('crash')
    crash = gp(wagon(host), 'CrashAt')
    assert not gp(wagon(host), 'bLive') and score(host) == score(client)
    falls = {}

    def landed():
        # while the new wagon falls, note where each window draws it
        for w in worlds():
            if not gp(wagon(w), 'bLive') and 0 < gp(wagon(w), 'DropAt') - gs(w).get_server_world_time_seconds() < .3:
                falls.setdefault(w.get_name() + str(w == host), []).append(round(gp(wagon(w), 'PuckMesh').get_world_location().x))
        return all(gp(wagon(w), 'bLive') for w in worlds())
    await until(landed, 4, 'a new wagon')
    gap = now() - crash
    assert len(falls) == 2 and all(abs(x) < 40 for v in falls.values() for x in v), ('the new wagon has to fall over its mark in the middle', falls)
    assert abs(where(host)) < 5 and not gp(wagon(host), 'bSteam') and 2.3 < gap < 3.3, (where(host), gap)
    again = claim(balls(host)[hi], late, 1, toward(ci))
    assert not again[0] and again[1] == 0 and abs(where(host)) < 5, ('the same claim on the new wagon', again)
    ok('a touch just after the crash (asked directly)', 'taken, moved and scored nothing; on the new wagon refused: ' + WHY[gp(balls(host)[hi], 'RefusedWhy')])
    ok('crash by the client', 'push %d, score %s on both, new wagon after %.1f s, falling in the middle on both' % (push, score(host), gap))
    await roll
    # results, forced early
    gm().call_method('FinishMinigame')
    await results()
    assert gp(players(host)[ci], 'Placement') == 1 and gp(players(host)[hi], 'Placement') == 2
    await second()
    # the client leaves in play: a filler takes its side, from where it was. The place is forced, far from every start marker (y 1650)
    await begin()
    place(host, -toward(hi) * 1700, 1300, 330)
    place(client, -toward(ci) * 1300, -300)
    await asyncio.sleep(.5 + 2 * LAG / 1000)
    ball = balls(host)[ci].get_actor_location()
    left = (ball.x, ball.y)
    assert math.dist(left, (-toward(ci) * 1300, -300)) < 100, ('the ball to leave from is not in place', left)
    theirs = toward(ci)         # its player state goes with it
    u.SystemLibrary.execute_console_command(client, 'disconnect')
    await until(lambda: len(actors(host, 'BP_SHU_Bot')) == 1, 6, 'a filler for the leaver')
    bot = actors(host, 'BP_SHU_Bot')[0]
    first = bot.get_actor_location()
    away = math.dist(left, (first.x, first.y))
    assert gp(bot, 'TeamRing').get_editor_property('Team') == 1 - team(host)[hi]
    assert away < 150, ('the filler did not start where the leaver was', left, first)
    await until(lambda: gp(bot, 'TouchTaken') > 0, 14, 'the filler reaches the wagon')
    n = gp(bot, 'TouchTaken')
    bot.set_actor_location(V(-theirs * 2330, 0, FLOOR + 27), False, True)
    await until(lambda: abs(bot.get_actor_location().x) < 2000 and gp(bot, 'TouchTaken') > n, 12, 'the filler finds its way out from behind the buffers')
    ok('filler behind the buffers (put there by force)', 'came round them and reached the wagon again')
    ok('client left in play', 'a filler took its side %d cm from where the ball was, and reached the wagon' % away)


def index_of(ps): return gp(ps, 'BallIndex') if ps and ps != 'ERR' else -1


async def results(name='results'):
    await until(lambda: all(gp(gs(w), 'Phase') == 2 for w in worlds()), 12, 'the round ends')
    look = lambda w: [(i, gp(p, 'TeamIndex'), gp(p, 'Points'), gp(p, 'Placement'), str(gp(p, 'ResultText'))) for i, p in sorted(players(w).items())]
    await until(lambda: look(host) == look(client) and score(host) == score(client) and gsv('WinnerName') == gp(gs(client), 'WinnerName'), 5, 'results agree')
    await asyncio.sleep(3)
    await grab(name)
    assert gsv('WinnerName') == 'DRAW!' or gsv('WinnerName').startswith('TEAM '), gsv('WinnerName')
    a, b = score(host)
    won = {i: p for i, t, _, p, _ in look(host) if a != b and t == (0 if a > b else 1)}
    assert not won or max(won.values()) < min(p for i, _, _, p, _ in look(host) if i not in won), look(host)
    ok('results agree on both windows', (gsv('WinnerName'), score(host), look(host)))


async def second():
    gm().call_method('NewRound')
    await until(lambda: all(gp(gs(w), 'Phase') == 0 and len(balls(w)) == 2 and len(actors(w, 'BP_SHU_Wagon')) == 1 for w in worlds()), 8, 'second round')
    await asyncio.sleep(1)
    assert score(host) == score(client) == [0, 0] and set(points(host).values()) == {0} and abs(where(host)) < 1 and not gp(wagon(host), 'bSteam'), (score(host), points(host), where(host))
    assert sorted(team(host).values()) == [0, 1] and team(host) == team(client) and rings(host) == rings(client)
    ok('a second round starts clean', 'teams %s' % team(host))


def drive(w, i):
    """Behind the wagon and at it; boost near its end."""
    me, cart, d = mypawn(w).get_actor_location(), wagon(w).get_actor_location(), toward(i)
    behind = (cart.x - me.x) * d
    if abs(me.x) > 2060:          # behind the buffers: out to the side first
        s = 1 if me.y >= cart.y else -1
        go = V(0 if abs(me.y - cart.y) < 260 else -me.x, cart.y + s * 330 - me.y, 0)
    elif behind < 330:
        go = V(cart.x - d * 900 - me.x, (420 if me.y >= cart.y else -420) - (me.y - cart.y), 0)
    elif abs(me.y - cart.y) > 90 and behind < 800:
        go = V(-d * 300, cart.y - me.y, 0)
    else:
        go = V(cart.x - me.x, cart.y - me.y, 0)
    face(w, math.degrees(math.atan2(go.y, go.x)))
    return abs(me.x) < 2060 and abs(me.y - cart.y) < 90 and 330 < behind < 650


async def normal():
    await begin()
    t0, shot_at, crashes, steam, why, no = time.monotonic(), 5, [], 0, [], 0
    theirs = balls(host)[ci]
    while gsv('Phase') == 1 and time.monotonic() < t0 + 90:
        await asyncio.gather(*[key(w, ['W', 'LeftShift'] if drive(w, i) else ['W'], .18) for w, i in ((host, hi), (client, ci))])
        if sum(score(host)) > len(crashes):
            crashes.append((gsv('TimeLeft'), score(host)))
        steam = max(steam, int(gp(wagon(host), 'bSteam')))
        if gp(theirs, 'TouchRefused') > no:      # why the host said no to an honest touch
            no, cart, at = gp(theirs, 'TouchRefused'), wagon(host), u.GameplayStatics.get_time_seconds(host)
            why.append(dict(why=WHY[gp(theirs, 'RefusedWhy')], gap_then=round(gp(theirs, 'RefusedGap')), clock=gsv('TimeLeft'), live=gp(cart, 'bLive'), gap=round(gp(theirs, 'Gap')), most=round(gp(theirs, 'GapMax')), since_last=round(at - gp(theirs, 'HostTouchedAt'), 2), wagon=round(cart.get_actor_location().x), ball=str(theirs.get_actor_location()), on_client=str(mypawn(client).get_actor_location())))
        if time.monotonic() > t0 + shot_at:
            await grab('play%d' % shot_at)
            shot_at += 25
    ok('a normal round', 'lasted %d s, crashes (clock, score) %s, full steam seen %s, client sent %d, touches taken %s, refused %s' % (time.monotonic() - t0, crashes, bool(steam), gp(mypawn(client), 'TouchSent'), [gp(b, 'TouchTaken') for b in balls(host).values()], [gp(b, 'TouchRefused') for b in balls(host).values()]))
    if why:
        ok('refused because', why)
    await results()
    await second()


async def large():
    """The big yard with only two players (sized as if seven had joined): both tracks, a wagon on each, and the walls that count."""
    await begin()
    gm().call_method('SizeYard', (7,))       # the start has just sized it for the two who are really here
    await asyncio.sleep(2)
    for w in worlds():
        assert sorted(round(a.get_actor_location().y) for a in actors(w, 'BP_SHU_Wagon')) == [-600, 600], [r1(a.get_actor_location()) for a in actors(w, 'BP_SHU_Wagon')]
        tags = lambda tag: [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.StaticMeshActor) if a.actor_has_tag(tag)]
        drawn = [(w == host, a.get_name(), [str(x) for x in a.tags]) for k in ('NoExtension', 'ExtensionWall', 'NoExtensionWall') for a in tags(k) if not a.get_editor_property('hidden')]
        assert not drawn, ('small-yard pieces or walls are drawn', len(drawn), drawn[:4], [gp(e, 'bOpen') for e in actors(w, 'BP_ArenaExtension')])
        assert not any(a.get_editor_property('hidden') for a in tags('Extension')), 'a large-yard piece is hidden'
        assert all(a.get_actor_enable_collision() for a in tags('ExtensionWall')) and not any(a.get_actor_enable_collision() for a in tags('NoExtensionWall')), 'the wrong walls stop balls'
    ok('large yard on both', 'a wagon on each track, large pieces drawn, walls hidden, only the outer walls stop balls')
    place(host, -toward(hi) * 1700, 0, 200, 0 if toward(hi) > 0 else 180)
    await asyncio.sleep(1.5)
    await grab('large')


start_at = LOG.stat().st_size
mine = False
try:
    if worlds():
        raise RuntimeError('Play is already running: leave it alone')
    if not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().endswith('/Shunt.Shunt'):
        raise RuntimeError('Open the Shunt map first')
    mine = True
    assert await start_pie(2), 'two windows did not start'
    host = srv()
    client = next(w for w in worlds() if w != host)
    await until(lambda: all(len(balls(w)) == 2 for w in worlds()), 10, 'both balls on both machines')
    await asyncio.sleep(1.5)
    if MODE == 'large':
        assert not actors(host, 'BP_SHU_Wagon'), 'the yard is already sized'
        # as if seven had joined: the game mode's own steps, in OnPlayersKnown's order
        gm().call_method('SizeYard', (7,))
        for step in ('StageAll', 'SeedYard'):
            gm().call_method(step)
    if not actors(host, 'BP_SHU_Wagon'):
        gm().call_method('OnPlayersKnown')
    await until(lambda: all(actors(w, 'BP_SHU_Wagon') for w in worlds()), 5, 'the wagon on both machines')
    await asyncio.sleep(.5)
    set_lag(LAG, True)
    hi, ci = index(mypawn(host)), index(mypawn(client))
    tick = u.register_slate_post_tick_callback(watch)
    await grab('start')
    await {'round': normal, 'large': large, 'rams': rams, 'view': view}.get(MODE, rules)()
except Exception as e:
    raise RuntimeError('\n'.join(said + touches[-16:] + [repr(e)[:3500], seen.get('error', '')]))
finally:
    text = LOG.read_bytes()[start_at:].decode('utf8', 'ignore')
    said.append('log: Accessed None %d, script errors %d, corrections %d' % (text.count('Accessed None'), text.count('Script Msg') + text.count('Blueprint Runtime Error') + text.count('LogScript: Error'), text.count('Server: Error for')))
    if MODE == 'round':      # 'rules' ends with one false claim, which has to be refused
        said.append('the client\'s touches: ' + '\n    '.join(touches))
    said.append('watcher: %d lines%s' % (len(touches), ', stopped by ' + seen['error'] if 'error' in seen else ''))
    if tick:
        u.unregister_slate_post_tick_callback(tick)
    if mine:
        for w in worlds():        # the correction markers stay on after Play otherwise
            u.SystemLibrary.execute_console_command(w, 'p.NetShowCorrections 0')
        stop_pie()
    print('\n'.join(said))
'\n'.join(said)
