"""Ducks in a Row: soaps, sponge and swim ring stop a ball. Host and one client, about a minute and a half. Editor open on the DucksInARow map, Play stopped:
    python Tools/mp_test/run.py Tools/mp_test/ducks_obstacles.py
Both balls are put 330 from an obstacle's middle, on eight sides of all five, and roll, then boost, straight at it with real keys. The clock is held back and the
boost's wait is shortened, so that a try can follow straight on the last; a try ends as soon as both balls are over or have stood against the obstacle.
Then a real boosted ram pushes a ball that stands beside a soap into it. A ball is over when its middle is well inside the obstacle's outline or it has climbed.
Set before this file runs: DR_LAG (one way, ms), DR_STEP (another step height for these balls, this run only), DR_SEE (True: report, don't fail), DR_SIDES (some of 0 to 7: a shorter run). Play is stopped at the end."""
import math
import time
from pathlib import Path

LAG, STEP, SEE, SIDES = globals().get('DR_LAG', 0), globals().get('DR_STEP'), globals().get('DR_SEE', False), globals().get('DR_SIDES', range(8))
LOG = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())) / 'BallMania.log'
WATER, said, over, tries = 2000, [], [], 0
# as in Tools/ducks_layout.py: name, x, y, yaw, half length, half width
THINGS = [('soap 1', -1140, -430, 28, 125, 75), ('soap 2', 575, -575, -45, 125, 75), ('soap 3', -575, 575, -45, 125, 75), ('sponge', 1170, -420, 24, 150, 100), ('swim ring', 1130, 440, 0, 150, 150)]


def index(b): return gp(b.get_editor_property('player_state'), 'BallIndex')
def balls(w): return {index(b): b for b in chars(w, 'BP_DR_Ball') if b.get_editor_property('player_state')}
def inside(x, y, m): return abs(x) <= 1600 - m and abs(y) <= 1000 - m and math.hypot(max(0, abs(x) - 900), max(0, abs(y) - 300)) <= 700 - m


async def until(test, limit, what):
    end = time.monotonic() + limit
    while not test():
        assert time.monotonic() < end, 'timed out: ' + what
        await asyncio.sleep(.02)


def place(w, x, y, yaw):
    me = mypawn(w)
    for b in {me, balls(host)[index(me)]}:
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(x, y, WATER + 4), False, True)
    u.GameplayStatics.get_player_controller(w, 0).set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=yaw))


def depth(p, thing):
    """How far a ball's middle is inside the drawn outline (below 0: outside)."""
    _, x, y, yaw, hx, hy = thing
    if hx == hy:
        return hx - math.hypot(p.x - x, p.y - y)
    a = math.radians(-yaw)
    return min(hx - abs((p.x - x) * math.cos(a) - (p.y - y) * math.sin(a)), hy - abs((p.x - x) * math.sin(a) + (p.y - y) * math.cos(a)))


async def follow(secs, jobs, early=False):
    """jobs: (window, thing). Highest and deepest point and top speed of each ball, on every machine that shows it."""
    end, out, stood = time.monotonic() + secs, {i: [0, -999, 0] for i in range(len(jobs))}, {}
    while time.monotonic() < end and not (early and len(stood) == len(jobs) and time.monotonic() > max(stood.values()) + .2):
        for i, (w, thing) in enumerate(jobs):
            me = index(mypawn(w))
            for m in worlds():
                b = balls(m)[me]
                p, v = b.get_actor_location(), b.get_velocity().length()
                deep = depth(p, thing)
                out[i] = [max(out[i][0], p.z - WATER), max(out[i][1], deep), max(out[i][2], v)]
                if m == w and i not in stood and (deep > 20 or (out[i][2] > 400 and deep > -45 and v < 150)):
                    stood[i] = time.monotonic()
        await asyncio.sleep(.01)
    return out


def side(thing, k):
    a = math.radians(45 * k + 10)
    return thing[1] + 330 * math.cos(a), thing[2] + 330 * math.sin(a), 45 * k + 190


async def attempt(how, two, seen):
    """Put the balls down, roll or boost them at their obstacles and count what happened. Gives back the ones that never got up to speed."""
    global tries
    slow = []
    for w, _, at in two:
        place(w, *at)
    await asyncio.sleep(.2 + 2 * LAG / 1000)
    held = [kick(w, ['W'] + ['LeftShift'] * (how == 'boost'), .5 if how == 'boost' else .8) for w, _, _ in two]
    got = await follow(.6 if how == 'boost' else .9, [(w, thing) for w, thing, _ in two], True)
    for h in held:
        await h
    for i, (w, thing, at) in enumerate(two):
        s, (top, deep, fast) = seen[thing[0]][how], got[i]
        if fast < (900 if how == 'boost' else 400):
            slow.append((how, (w, thing, at)))
            continue
        bad = top > 15 or deep > 12
        tries += 1
        s[0] += 1; s[1] += bad; s[2] = max(s[2], round(top)); s[3] = max(s[3], round(deep)); s[4] = min(s[4], round(fast))
        if bad:
            over.append((thing[0], how, 'client' if w == client else 'host', 'from %d, %d' % at[:2], 'up %d' % top, 'in %d' % deep))
    return slow


async def run():
    gm().call_method('StartMatch')
    await asyncio.sleep(.3)
    gm().call_method('StartRound')
    await until(lambda: all(gp(gs(w), 'Phase') == 1 for w in worlds()), 6, 'the round starts')
    if STEP is not None:
        for w in worlds():
            for b in balls(w).values():
                b.character_movement.set_editor_property('max_step_height', STEP)
    said.append('step height %s, lag %d' % ([b.character_movement.get_editor_property('max_step_height') for w in worlds() for b in balls(w).values()], LAG))
    for w in worlds():
        for c in u.GameplayStatics.get_all_actors_of_class(w, u.PlayerController):
            c.set_editor_property('BoostCooldown', .3)
    jobs = [(t, k) for k in SIDES for t in range(5)]
    seen = {t[0]: {'roll': [0, 0, 0, -999, 9999], 'boost': [0, 0, 0, -999, 9999]} for t in THINGS}      # tried, over, highest, deepest, slowest top speed
    again = []
    for t, k in jobs:
        gm().call_method('DevRules', (1, None, 75))
        two = [(client, THINGS[t], side(THINGS[t], k)), (host, THINGS[(t + 2) % 5], side(THINGS[(t + 2) % 5], k))]
        two = [x for x in two if inside(x[2][0], x[2][1], 40)]
        for how in ('roll', 'boost'):
            again += await attempt(how, two, seen)
    for how, one in again:                                      # a key that didn't take, or a boost that wasn't ready: once more, alone
        await asyncio.sleep(.5)
        assert not await attempt(how, [one], seen), ('too slow twice', how, one[1][0], one[2])
    said.append('tries repeated because the ball was too slow: %d' % len(again))
    for name, s in seen.items():
        said.append('%s (tried, over, highest, deepest in, slowest top speed): %s' % (name, s))
    # a ball beside a soap, rammed into it by a boost
    for thing in THINGS[:3]:
        for k, (hit, ram) in enumerate(((client, host), (host, client))):
            a = math.radians(thing[3] + 90)
            s = -1 if inside(thing[1] - 420 * math.cos(a), thing[2] - 420 * math.sin(a), 30) else 1
            at = lambda d: (thing[1] + s * d * math.cos(a), thing[2] + s * d * math.sin(a), math.degrees(a) + (180 if s > 0 else 0))
            gm().call_method('DevRules', (1, None, 75))
            await asyncio.sleep(.4)
            place(hit, *at(125)); place(ram, *at(400))
            await asyncio.sleep(.5 + 2 * LAG / 1000)
            push = kick(ram, ['W', 'LeftShift'], .6)
            got = await follow(1.4, [(hit, thing), (ram, thing)])
            await push
            said.append('%s, %s rammed: hit ball up %d, in %d, speed %d; ramming ball up %d, in %d, speed %d' % (thing[0], 'client' if hit == client else 'host', *got[0], *got[1]))
    said.append('over: %d of %d %s' % (len(over), tries, over))
    assert tries == 20 * len(SIDES), ('tries that counted', tries)
    assert SEE or not over, 'a ball got over'


start_at, mine = LOG.stat().st_size, False
try:
    if worlds():
        raise RuntimeError('Play is already running: leave it alone')
    if not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().endswith('DucksInARow.DucksInARow'):
        raise RuntimeError('Open the DucksInARow map first')
    mine = True
    assert await start_pie(2), 'two windows did not start'
    host = srv()
    client = next(w for w in worlds() if w != host)
    await until(lambda: all(len(balls(w)) == 2 for w in worlds()), 10, 'both balls on both machines')
    await asyncio.sleep(1.5)
    set_lag(LAG, False)
    await run()
except Exception as e:
    raise RuntimeError('\n'.join(said + [repr(e)[:3000]]))
finally:
    text = LOG.read_bytes()[start_at:].decode('utf8', 'ignore')
    said.append('log: Accessed None %d, script errors %d, corrections %d' % (text.count('Accessed None'), text.count('Script Msg') + text.count('LogScript: Error'), text.count('Server: Error for')))
    print('\n'.join(said))
    if mine:
        stop_pie()
'\n'.join(said)
