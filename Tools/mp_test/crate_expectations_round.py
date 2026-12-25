"""Crate Expectations, host and one client. Editor open on the CrateExpectations map, Play stopped:
    python Tools/mp_test/run.py Tools/mp_test/crate_expectations_round.py
MODE 'rules' (one round, about 80 s): every rule once. Places are forced (the ball is put there on both machines) and so is the crane's target (ForceCell); holds, bonks,
the shove, the way out of a crate, the splash and the scoring are the real thing. MODE 'landing' (about 40 s), at CE_LAG 0 and 150: the client really jumps so that
it comes down on a lid at the very moment the crate turns solid, ten times. The crane's target and where each jump starts from are forced, the jumps are not.
MODE 'leave': the client disconnects while it holds a lid. MODE 'hide': the see-through window. MODE 'round': one normal round, nothing forced, both balls driven by keys, then a second round.
MODE 'view': the large dock as if seven were playing (the unseen walls are told that two are enough), what the camera shows of it, the winner's view, a second round, then the small dock again.
LAG is one way, in ms. LOSS is packets lost at random, in per cent, both ways. BURST 1 (landing only): the client's sending is cut for a tenth of a second round every landing,
so the message about its box is always lost the first time: forced, and harsher than any real line. Change the lines below, or set CE_MODE, CE_LAG, CE_LOSS and CE_BURST before this file runs. A failed check raises. Play is stopped at the end either way."""
import datetime
import math
import re
import time
from pathlib import Path

MODE = globals().get('CE_MODE', 'rules')
LAG = globals().get('CE_LAG', 0)
LOSS = globals().get('CE_LOSS', 0)
BURST = globals().get('CE_BURST', 0)
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'new_games/2026-12-25/crate/game/shots/'
LOG = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())) / 'BallMania.log'
said, mine = [], False


def index(b): return gp(b.get_editor_property('player_state'), 'BallIndex')
def balls(w): return {index(b): b for b in chars(w, 'BP_CE_Ball') if gp(b, 'player_state') not in (None, 'ERR')}
def points(w): return {gp(p, 'BallIndex'): gp(p, 'Points') for p in gs(w).get_editor_property('player_array')}
def of(w, cls): return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name().startswith(cls)]
def crates(w): return of(w, 'BP_CE_Crate')
def spot(cell): return (cell % 10 - 4.5) * 150, (cell // 10 - 4.5) * 150
def top(w, cell): return max((c for c in crates(w) if gp(c, 'Cell') == cell), key=lambda c: gp(c, 'Level'), default=None)
def clock(): return u.GameplayStatics.get_time_seconds(host) - gp(gm(), 'roundStarted')
def at(c): return gp(c, 'LandAt') - gp(gm(), 'roundStarted')
def ok(what, seen=''): said.append('%s: %s' % (what, seen))
def height(cell): return gsv('Heights')[cell]


def lose(percent, where=None):
    for w in where or worlds():
        u.SystemLibrary.execute_console_command(w, 'NetEmulation.PktLoss %d' % percent)


def causes(text):
    """the host's corrections, by what happened just before (0.7 s for a crack, 2 s for a ball coming back, whose first moves arrive late): how many of 2 cm and more, and the largest. A forced move can fall in the same time"""
    when = lambda t: datetime.datetime.strptime(t, '%Y.%m.%d-%H.%M.%S:%f')
    events = [(when(t), k) for t, k in re.findall(r'\[([\d.:-]+)\]\[[ \d]+\][^\n]*FUN\|[-\d.]+\|(crack|back)\|', text)]
    found = {'after a crack': [], 'after coming back': [], 'other': []}
    for t, size in re.findall(r'\[([\d.:-]+)\]\[[ \d]+\][^\n]*Server: Error for \S+ at Time=[\d.]+ is ([\d.]+)', text):
        near = [k for e, k in events if 0 <= (when(t) - e).total_seconds() < (.7 if k == 'crack' else 2)]
        if float(size) >= 2:
            found['other' if not near else 'after a crack' if near[-1] == 'crack' else 'after coming back'].append(float(size))
    return ', '.join('%s %d (largest %d cm)' % (k, len(v), max(v, default=0)) for k, v in found.items()) + ', cracks %d, returns %d' % tuple(sum(k == x for _, k in events) for x in ('crack', 'back'))


async def until(test, limit=6, what=''):
    end = time.monotonic() + limit
    while not test():
        if time.monotonic() > end:
            raise AssertionError('timed out: %s | %s' % (what, dict(clock=round(clock(), 2), phase=gsv('Phase'), points=[points(w) for w in worlds()], balls=[{i: r1(b.get_actor_location()) for i, b in balls(w).items()} for w in worlds()])))
        await asyncio.sleep(.01)


def put(i, x, y, z):
    """Forced: one ball, on both machines at once, so neither corrects the other."""
    both = [balls(w).get(i) for w in (host, client)]
    if None in both:
        raise AssertionError('ball %s is not there to be put at %s (host, client window: %s) at %.1f s' % (i, (x, y, z), [b is not None for b in both], clock()))
    for b in both:
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(x, y, z), False, True)


def on_top(i, cell, dx=0):
    x, y = spot(cell)
    put(i, x + dx, y, 2000 + 160 * height(cell) + 8 + 27)


def inside(w, i, c):
    """how deep that machine's copy of the ball is in the crate"""
    b = balls(w).get(i)
    if not b or not c:
        return -1
    p, q = b.get_actor_location(), c.get_actor_location()
    return min(99 - max(abs(p.x - q.x), abs(p.y - q.y)), 109 - abs(p.z - q.z - 84))


async def grab(name):
    """Pictures of both windows. The capture can lose the HUD without failing: ask again, and say so if it stays lost."""
    for w, who in ((host, 'host'), (client, 'client')):
        for n in range(3):
            r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
            lost = 'could not be captured' in str({k: v for k, v in r.items() if k != 'image'})
            if not lost:
                break
            await asyncio.sleep(.1)
        if lost:
            said.append('capture: no HUD in %s_%s after three tries (the capture, not the game)' % (name, who))
        os.makedirs(SHOTS, exist_ok=True)
        open(SHOTS + '%s_%s_%d.png' % (name, who, LAG), 'wb').write(base64.b64decode(r['image']['data']))


async def agree(what, limit=3):
    await until(lambda: points(host) == points(client), limit, what + ': points agree')


async def begin():
    gm().call_method('StartMatch')
    await asyncio.sleep(.3)
    # the dev menu's HOLD THE START is saved per computer and may stop the countdown: play then starts when the countdown would have ended
    demo = next(c for c in crates(host) if gp(c, 'bGold'))
    await until(lambda: gsv('Phase') == 1 or u.GameplayStatics.get_time_seconds(host) >= gp(demo, 'LandAt') + 2, 14, 'the countdown runs out')
    if gsv('Phase') == 0:
        gm().call_method('StartRound')
    await until(lambda: all(gp(gs(w), 'Phase') == 1 for w in worlds()), 5, 'round starts on both')


def hud_on():
    """the shared HUD is really on both screens, whatever the pictures show"""
    frames = [gp(u.GameplayStatics.get_player_controller(w, 0), 'HudFrame') for w in (host, client)]
    seen = [(f.is_in_viewport(), f.is_visible()) for f in frames]
    assert all(all(s) for s in seen), ('HUD in the viewport, visible (host, client)', seen)
    ok('HUD on both screens', seen)


def words():
    """why the host barred a client's ball or did not act on its word (BP_CE_Ball.WordLog)"""
    return [str(s) for b in balls(host).values() for s in gp(b, 'WordLog')]


async def rules():
    g, trip = gm(), LAG / 1000
    gm().set_editor_property('ForceCell', 44)
    assert await_same_dock(), 'the machines see different crates'
    ok('start', '%d crates on both, heights %s' % (len(crates(host)), sum(gsv('Heights'))))
    await begin()
    hud_on()
    # 1. the demo lid, worth 1
    on_top(ci, 44)
    demo = top(host, 44)
    await until(lambda: gp(demo, 'HolderNo') == ci and gp(top(client, 44), 'HolderNo') == ci, 1.5, 'client holds the first lid on both windows')
    t0 = gp(demo, 'HoldFrom')
    await until(lambda: points(host)[ci] == 1, 2.5, 'the first lid cracks')
    took = gp(demo, 'OpenAt') - t0
    await agree('first lid')
    assert 1.2 <= took < 1.6, took
    ok('lid cracked by the client', 'after %.2f s of holding, 1 point on both' % (took - .12))
    # 2. under the drop on purpose: the next crate comes down on the same cell
    await until(lambda: height(44) == 2, 3, 'the forced drop is announced')
    new = top(host, 44)
    put(ci, *spot(44), 2160 + 27)
    await asyncio.sleep(.5)
    await grab('telegraph')
    high = 0
    while clock() < at(new) + .35 + trip:
        high = max([high] + [balls(w)[ci].get_actor_location().z for w in (host, client) if ci in balls(w)])
        await asyncio.sleep(.01)
    deep = [round(inside(w, ci, top(w, 44))) for w in (host, client)]
    await grab('bonked')
    assert max(deep) <= 5, ('left inside the box', deep)
    x, y = spot(44)
    out = [round(max(abs(balls(w)[ci].get_actor_location().x - x), abs(balls(w)[ci].get_actor_location().y - y))) for w in (host, client)]
    assert high > 2160 + 27 + 60 and min(out) > 75, (high, out)
    ok('bonk', 'client thrown %d up and %s out from the middle (host, client window), nobody in the box' % (high - 2187, out))
    # 3. holding a lid, shoved off half way
    empty = lambda c: height(c) == 0
    far = next(c for c in (66, 33, 63, 36, 65, 56, 46, 64, 53, 35, 55) if empty(c) and any(empty(c + d) for d in (1, -1, 10, -10)))      # not beside cell 44
    g.set_editor_property('ForceCell', far)
    on_top(ci, 44, -25)
    await until(lambda: gp(new, 'HolderNo') == ci, 1.5, 'client holds the second lid')
    await asyncio.sleep(.35)
    on_top(hi, 44, 45)
    path = [r1(balls(host)[i].get_actor_location())[:2] for i in (hi, ci)]
    kick(host, ['D'], .3)                                    # D is -X on this camera
    await asyncio.sleep(.06)
    kick(host, ['LeftShift'], .1)
    real = 'by a real boost'
    for _ in range(6 + int(trip * 40)):                     # the throw takes a trip and the news of it another
        await asyncio.sleep(.08)
        path += [r1(b.get_actor_location())[:2] for b in (balls(host)[hi], balls(host)[ci])]
    ok('  the shove (host, client in turn)', path)
    if gp(new, 'HolderNo') == ci:
        real = 'FORCED: the boost did not move it'
        put(ci, *spot(next(far + d for d in (1, -1, 10, -10) if empty(far + d))), 2027)
    on_top(hi, 44)
    await until(lambda: gp(new, 'HolderNo') == hi and gp(top(client, 44), 'HolderNo') == hi, 2, 'host takes the lid over')
    before = points(host)[hi]
    await until(lambda: points(host)[hi] == before + 2, 3, 'host cracks it')
    await agree('second lid')
    ok('taken over', 'client off %s, host started from nothing and scored 2 on both' % real)
    # 4. a crate that lands round a ball
    await until(lambda: height(far) >= 1 and top(host, far) and at(top(host, far)) > clock() + .5, 8, 'a drop on the empty cell')
    box, x, y = top(host, far), *spot(far)
    await until(lambda: max(clock(), client_clock() - gp(gm(), 'roundStarted')) >= at(box) - .15, 4, 'it is about to land')      # a few frames early: put into a box already solid on the client, it is stuck, which play can't do
    floor = 2000 + 160 * (gp(box, 'Level') - 1)
    put(ci, x + 20, y, floor + 27)
    spare = gp(top(client, far), 'LandAt') - client_clock()
    ok('  put under the crate', '%d ms before it lands on the client, whose clock is %d ms ahead of the host' % (spare * 1000, (client_clock() - gp(gm(), 'roundStarted') - clock()) * 1000))
    assert spare > 0, 'the test was late: the crate had already landed on the client'
    seen, track, end = [False, False], [[], []], at(box) + 1.3 + trip
    while clock() < end:
        for k, w in enumerate((host, client)):
            b = balls(w).get(ci)
            if b:
                seen[k] |= gp(b, 'BanCrate' if k == 0 else 'InCrate') == top(w, far)      # its own machine steers it out, the host bars it from the lid
                track[k].append((clock(), inside(w, ci, top(w, far)), b.get_actor_location()))
        await asyncio.sleep(.005)
    free = [next((t - at(box) for t, d, _ in tr if t > at(box) and d <= 5), None) for tr in track]
    jump = [max(math.dist((p.x, p.y, p.z), (q.x, q.y, q.z)) / max(b - a, .008) for (a, _, p), (b, _, q) in zip(tr, tr[1:])) for tr in track]
    assert all(seen) and all(f is not None and f < 1.1 for f in free), (seen, free)
    assert all(tr[-1][1] <= 5 for tr in track), 'still in the box at the end'
    ok('caught in a crate (place forced)', 'out after %s s (host, client window), fastest move %s cm/s' % ([round(f, 2) for f in free], [round(j) for j in jump]))
    # 5. the tide takes the client
    low = next(c for c in range(11, 89) if 1 <= c % 10 <= 8 and height(c) == 0 and c != far)
    put(ci, *spot(low), 2027)
    had = points(host)[ci]
    levels = [round(gp(of(w, 'BP_CE_Dock')[0], 'WaterZ')) for w in (host, client)]
    assert abs(levels[0] - levels[1]) <= 3, levels
    await until(lambda: mypawn(client) is None and ci not in balls(host), 24 - min(clock(), 20), 'splash')
    t0 = clock()
    await grab('splash')
    await until(lambda: mypawn(client) is not None and ci in balls(host), 4, 'back in')
    back = clock() - t0
    await asyncio.sleep(trip + .1)
    await grab('backin')
    await asyncio.sleep(1)
    p = balls(host)[ci].get_actor_location()
    q = balls(client)[ci].get_actor_location()
    assert p.z > gp(of(host, 'BP_CE_Dock')[0], 'WaterZ') + 20 and points(host)[ci] == points(client)[ci] == had and math.dist((p.x, p.y, p.z), (q.x, q.y, q.z)) < 30, (r1(p), r1(q))
    ok('tide', 'splash at %.1f s, back after %.1f s on %s, points kept' % (t0, back, r1(p)))
    # 6. the last drop pays its level, like any other
    g.set_editor_property('ForceCell', far)
    await until(lambda: clock() > 34, 40, '34 s')
    await grab('play')
    await until(lambda: clock() > 51.3 and all({hi, ci} <= set(balls(w)) for w in (host, client)), 21, '51 s, both balls in')
    # (50 s is when the drop before the last is aimed)
    # both up on the dry, five high by now: a low top floods at 46 s and the next one at 58 s
    assert height(far) >= 3, height(far)
    on_top(ci, far, -40)
    on_top(hi, far, 40)
    level = height(44) + 1
    g.set_editor_property('ForceCell', 44)
    await until(lambda: height(44) == level, 4, 'the last drop is announced')
    last = top(host, 44)
    assert gp(last, 'Worth') == level and abs(at(last) - 55) < .02, (gp(last, 'Worth'), at(last))
    await asyncio.sleep(1)
    await grab('last')
    await until(lambda: clock() > at(last) + .2 + trip, 4, 'it lands')
    had = points(host)[ci]
    on_top(ci, 44)
    await until(lambda: points(host)[ci] == had + level, 3, 'the last lid cracks')
    await grab('crack')
    await agree('last lid')
    ok('last drop', 'level %d paid %d' % (level, level))
    await results()
    await again()


def lands_after(rise):
    """seconds from a jump (700 up, gravity 980) to coming down that much higher"""
    return (700 + math.sqrt(700 ** 2 - 2 * 980 * rise)) / 980


def client_clock():
    """the client's corrected clock, the one its crates turn solid by (BP_CE_Dock.Now)"""
    return gs(client).get_server_world_time_seconds() + gp(of(client, 'BP_CE_Dock')[0], 'Lead')


async def landing():
    """The moment that matters: down on the lid within a few hundredths of LandAt. Two cells side by side take the drops in turn; the client jumps from one onto the crate
    landing on the other. Its own machine decides whether it was caught. The host has to agree with it every time, and an uncaught ball has to get the lid."""
    g, trip = gm(), LAG / 1000
    pair = next((c, c + 1) for c in range(11, 88) if 1 <= c % 10 <= 7 and 1 <= c // 10 <= 8 and height(c) == height(c + 1) == 0 and not {c, c + 1} & {34, 43, 44, 45, 54})
    g.set_editor_property('ForceCell', pair[1])
    await begin()
    jumps = []
    for n, late in enumerate((-.02, -.03, -.025, -.04, -.01, -.035, -.015, -.06, -.03, -.05)):       # a frame late by itself: these straddle the moment, and the last few should be caught
        here, there = pair[n % 2], pair[1 - n % 2]
        side = 1 if there > here else -1
        (x0, y0), (x1, _) = spot(here), spot(there)
        want = n // 2 + 1
        await until(lambda: height(there) == want and top(client, there) and gp(top(client, there), 'Level') == want, 5, 'drop %d is announced on both' % n)
        g.set_editor_property('ForceCell', here)                 # the drop after this one
        box, copy = top(host, there), top(client, there)
        land = gp(copy, 'LandAt')
        me = balls(client)[ci]
        z = 2000 + 160 * height(here) + (35 if n else 27)          # a ball that was caught last time is down on the floor
        put(ci, x0 + 30 * side, y0, z)                            # 120 from the middle of the other cell: outside the column when it falls
        lid = copy.get_actor_location().z + 168 + 27
        await asyncio.sleep(.25)
        await until(lambda: client_clock() >= land - lands_after(lid - me.get_actor_location().z) + late, 4, 'time to jump')
        me.jump()
        down, old, snap, zero, cut = None, None, 0, None, 0
        while client_clock() < land + 1:
            now, p, v = client_clock(), me.get_actor_location(), me.get_velocity()
            left = land - now
            if BURST and cut < 2 and left < (.06 if cut == 0 else -.05):
                cut += 1
                lose(100 if cut == 1 else LOSS, [client])
            if zero is None and left <= 0:
                zero = datetime.datetime.utcnow() - datetime.timedelta(seconds=-left)
            if old and -.9 < left < .1:                             # how far the owner's ball moved beyond what its speed explains
                q, u0, t1 = old
                snap = max(snap, math.dist((p.x, p.y, p.z), (q.x, q.y, q.z)) - max(v.length(), u0.length()) * (now - t1))
            old = p, v, now
            if left < .5:
                me.stop_jumping()
            if -.1 < left < .42:                                   # over it, once the crate has let go: no key, but the input a key makes
                speed = (x1 - 40 * side - p.x) / max(left, .06)
                me.add_movement_input(V(1, 0, 0), max(-1, min(1, (speed - v.x) / 100)))
            if down is None and left < .3 and v.z <= 0 and p.z <= lid + .5:
                down = now - land
            await asyncio.sleep(0)
        caught = gp(me, 'BanCrate') == copy
        there_too = balls(host)[ci]
        a, b = there_too.get_actor_location(), me.get_actor_location()
        jumps.append(dict(down=None if down is None else round(down, 3), caught=caught, barred=gp(there_too, 'BanCrate') == box, holder=gp(box, 'HolderNo'), start=round(gp(box, 'HoldStart') - gp(box, 'LandAt'), 2),
                          apart=round(math.dist((a.x, a.y, a.z), (b.x, b.y, b.z)) - me.get_velocity().length() * (trip + .06)), high=round(b.z - lid), snap=round(snap), zero=zero))      # apart: less what the trip explains
    fixes = [datetime.datetime.strptime(x, '%Y.%m.%d-%H.%M.%S:%f') for x in re.findall(r'\[([\d.:-]+)\]\[[ \d]+\][^\n]*Server: Error for', LOG.read_bytes()[start_at:].decode('utf8', 'ignore'))]
    for j in jumps:                                                # when the host corrected the client, in ms from LandAt
        zero = j.pop('zero')
        j['fixes'] = [round((f - zero).total_seconds() * 1000) for f in fixes if -.1 < (f - zero).total_seconds() < 1]
    near = [j for j in jumps if j['down'] is not None and abs(j['down']) <= .03]
    kept = [j for j in near if not j['caught']]
    said.append('jumps (seconds from LandAt to coming down): ' + ' | '.join(str(j) for j in jumps))
    said.append('why the host barred: ' + ' | '.join(words()))
    wrong = [j for j in jumps if j['caught'] != j['barred'] or j['apart'] > 30 or (j['down'] is not None and not j['caught'] and (j['holder'] != ci or j['start'] > max(j['down'], 0) + .3))]
    assert not wrong, ('the machines disagree, or an uncaught ball did not get the lid', wrong)
    assert len(near) >= 5 and len(kept) >= 3, 'not proven: %d jumps came down within 0.03 s of LandAt, %d of them on the lid' % (len(near), len(kept))
    ok('landing at LandAt', '%d jumps within 0.03 s, %d kept the lid, both machines agree on all %d, corrections %d' % (len(near), len(kept), len(jumps), sum(len(j['fixes']) for j in jumps)))


async def leave():
    """the client disconnects half way through holding the first lid: it empties, the host takes it from nothing, the round goes on"""
    gm().set_editor_property('ForceCell', 44)
    await begin()
    demo = top(host, 44)
    on_top(ci, 44)
    await until(lambda: gp(demo, 'HolderNo') == ci, 2, 'client holds the lid')
    await asyncio.sleep(.3)
    u.SystemLibrary.execute_console_command(client, 'disconnect')
    await until(lambda: gp(demo, 'HolderNo') == -1, 6, 'the lid empties')
    assert gp(demo, 'OpenAt') <= 0 and ci not in balls(host)
    b = balls(host)[hi]
    x, y = spot(44)
    b.character_movement.stop_movement_immediately()
    b.set_actor_location(V(x, y, 2160 + 35), False, True)
    if gp(demo, 'bCovered'):
        await until(lambda: False, .1, 'covered before the host could try')
    await until(lambda: points(host)[hi] == 1, 3, 'the host cracks it')
    await until(lambda: height(44) == 2, 8, 'the next crate is still sent')
    ok('client left while holding', 'lid emptied, host cracked it, crates keep coming')


def await_same_dock():
    look = lambda w: sorted((gp(c, 'Cell'), gp(c, 'Level'), gp(c, 'Worth'), round(gp(c, 'LandAt'), 2)) for c in crates(w))
    return look(host) == look(client)


async def results():
    await until(lambda: all(gp(gs(w), 'Phase') == 2 for w in worlds()), 15, 'the round ends')
    await asyncio.sleep(3)
    look = lambda w: sorted((gp(p, 'BallIndex'), gp(p, 'Points'), gp(p, 'Placement')) for p in gs(w).get_editor_property('player_array'))
    await until(lambda: look(host) == look(client), 5, 'results agree')
    await grab('results')
    ok('results agree on both windows (ball, points, place)', look(host))


async def again():
    gm().set_editor_property('ForceCell', -1)
    gm().call_method('NewRound')
    await until(lambda: gsv('Phase') == 0 and all(len(balls(w)) == 2 for w in worlds()), 8, 'a second round')
    await until(lambda: len(crates(host)) == len(crates(client)) == 13, 4, 'thirteen crates on both')
    await asyncio.sleep(1)
    water = [round(gp(of(w, 'BP_CE_Dock')[0], 'WaterZ')) for w in (host, client)]
    assert await_same_dock() and sum(gsv('Heights')) == 13 and water == [1960, 1960] and set(points(host).values()) == {0}, (water, sum(gsv('Heights')), points(host))
    ok('a second round starts clean', '13 crates, water %s, no points' % water)


async def normal():
    """Nothing forced: both balls go for the nearest gold lid with the keys a player has."""
    await begin()
    shots = {12: 'round12', 30: 'round30', 50: 'round50'}
    while gsv('Phase') == 1:
        jobs = []
        for w, i in ((host, hi), (client, ci)):
            b = mypawn(w)
            goals = [c for c in crates(w) if gp(c, 'bGold') and not gp(c, 'bOpen')]
            if not b or not goals:
                continue
            p = b.get_actor_location()
            goal = min(goals, key=lambda c: math.dist((p.x, p.y), (c.get_actor_location().x, c.get_actor_location().y)))
            q = goal.get_actor_location()
            dx, dy = q.x - p.x, q.y - p.y
            keys = (['A'] if dx > 30 else ['D'] if dx < -30 else []) + (['W'] if dy > 30 else ['S'] if dy < -30 else [])
            if q.z + 160 > p.z - 20 and max(abs(dx), abs(dy)) > 70:
                keys.append('SpaceBar')
            if keys:
                jobs.append(key(w, keys, .18))
        await (asyncio.gather(*jobs) if jobs else asyncio.sleep(.1))
        for s in [s for s in shots if clock() > s]:
            await grab(shots.pop(s))
    ok('a normal round', 'points %s' % points(host))
    await results()
    await again()


async def hide():
    """the see-through window: a ball put on the floor behind a tower, and one in plain sight. Pictures, and what each screen's own window thinks"""
    await begin()
    cell = max((c for c in range(11, 79) if height(c) >= 2 and height(c + 10) == 0), key=height)
    free = next(c for c in range(21, 79) if height(c) == 0 and all(height(c - 10 * k) == 0 for k in (1, 2)) and 1 <= c % 10 <= 8)
    put(ci, *spot(cell + 10), 2027)
    put(hi, *spot(free), 2027)
    await asyncio.sleep(.6)
    look = [(gp(of(w, 'BP_CE_See')[0], 'Hidden'), round(gp(of(w, 'BP_CE_See')[0], 'OpenNow'), 2)) for w in (host, client)]
    await grab('hidden')
    put(ci, *spot(free + 1 if height(free + 1) == 0 else free), 2027)
    await asyncio.sleep(.6)
    after = gp(of(client, 'BP_CE_See')[0], 'OpenNow')
    assert look == [(False, 0), (True, 1)] and after == 0, (cell, free, look, after)
    ok('see-through window', 'opens on the client behind a tower %d high, shut on the host in plain sight, shuts again' % height(cell))


def lens(w):
    """that screen's own camera: how tall its view is (1.6 shows more than 2.35), and where a place in the world is on the screen, 0 to 1 from the top left"""
    pc = u.GameplayStatics.get_player_controller(w, 0)
    wide, tall = pc.get_viewport_size()

    def where(x, y, z):
        q = pc.project_world_location_to_screen(V(x, y, z), False)
        return (round(q.x / wide, 3), round(q.y / tall, 3)) if q else None
    return round(gp(pc, 'Cam').camera_component.get_editor_property('aspect_ratio'), 2), where


def framed(what, big):
    """the nearest edge of the front row's floor and the farthest edge of the back row's lids, five up, at both ends and in the middle, on both screens"""
    edge = 750 if big else 600
    for w, who in ((host, 'host'), (client, 'client')):
        shape, where = lens(w)
        front, back = ([where(x, y, z) for x in (-edge, 0, edge)] for y, z in ((-edge, 2000), (edge, 2808)))
        assert shape == (1.6 if big else 2.2), (what, who, shape)
        assert all(q and 0 <= q[0] <= 1 and 0 <= q[1] <= 1 for q in front + back), (what, who, front, back)
        ok('  %s, %s' % (what, who), 'camera %s, front row edge %s of the way down, top of the back row %s' % (shape, front[1][1], back[1][1]))


async def view():
    """the large dock with two balls. Crates are sent by hand (DropCrate), so where they stand is forced; the camera is the game's own"""
    def size(big):
        for w in worlds():                                         # two players open the unseen walls. The crates are laid small and have to follow at the start of play (ReadSize)
            for walls in of(w, 'BP_ArenaExtension'):
                walls.set_editor_property('MinPlayers', 2 if big else 7)
    g, drop = gm(), lambda *a: gm().call_method('DropCrate', a)
    try:
        size(True)
        await asyncio.sleep(.5)
        g.set_editor_property('ForceCell', 95)
        assert len(crates(host)) == 13
        await begin()
        await until(lambda: all(len(crates(w)) == 17 for w in worlds()), 3, 'the four extra crates come in with the walls')
        ok('laid for a small dock, walls opened in the countdown', '13 crates became 17 on both')
        await until(lambda: all(gp(gs(w), 'bLarge') for w in worlds()) and gp(of(host, 'BP_ArenaExtension')[0], 'bOpen'), 3, 'the large dock on both')
        for c in (90, 95, 99):                                     # 95 five high: the crane has nowhere to go and stays out of the pictures
            while height(c) < 4:
                drop(c, 0.0, 0, False)
        now = u.GameplayStatics.get_time_seconds(host)
        for c in (90, 95, 99, 0, 5, 9):
            drop(c, now + 3, height(c) + 1, True)
        put(hi, *spot(2), 2027)
        put(ci, *spot(7), 2027)
        await asyncio.sleep(1.5)
        framed('large dock', True)
        await grab('large_stripes')
        await asyncio.sleep(2.2)
        on_top(hi, 5)
        on_top(ci, 95)
        await asyncio.sleep(.5)
        await grab('large_lids')
        assert await_same_dock(), 'the machines see different crates'
        g.call_method('FinishMinigame')
        await until(lambda: all(gp(gs(w), 'Phase') == 2 for w in worlds()), 5, 'the round ends')
        await asyncio.sleep(2)
        ok("winner's view", 'camera %s (its own is 2.35)' % [lens(w)[0] for w in (host, client)])
        assert all(lens(w)[0] == 2.35 for w in (host, client)), "the winner's view kept the play camera's shape"
        for big, what in ((True, 'large dock, second round'), (False, 'small dock, third round')):
            size(big)
            await asyncio.sleep(.5)
            g.call_method('NewRound')
            await until(lambda: gsv('Phase') == 0 and all(len(balls(w)) == 2 and len(crates(w)) == 13 for w in worlds()), 8, what)
            await begin()
            await asyncio.sleep(1)
            assert [len(crates(w)) for w in worlds()] == [17 if big else 13] * 2, [len(crates(w)) for w in worlds()]
            assert all(gp(c, 'bOpen') is False and gp(c, 'LidSolid').get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN) == u.CollisionResponseType.ECR_BLOCK for c in crates(host) if gp(c, 'bGold') and gp(c, 'bLanded')), 'a lid is not solid in a new round'
            framed(what, big)
            await grab('large_again' if big else 'small')
            if big:
                g.call_method('FinishMinigame')
                await until(lambda: all(gp(gs(w), 'Phase') == 2 for w in worlds()), 5, 'the second round ends')
                await asyncio.sleep(1)
    finally:
        size(False)
    ok('the camera fits both docks', 'also after the winner and in a new round')


start_at = LOG.stat().st_size
try:
    if worlds():
        raise RuntimeError('Play is already running: leave it alone')
    if not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().endswith('CrateExpectations.CrateExpectations'):
        raise RuntimeError('Open the CrateExpectations map first')
    mine = True
    assert await start_pie(2), 'two windows did not start'
    host = srv()
    client = next(w for w in worlds() if w != host)
    await until(lambda: all(len(balls(w)) == 2 for w in worlds()), 10, 'both balls on both machines')
    set_lag(LAG, True)
    lose(LOSS)
    await asyncio.sleep(4)                                   # the client's clock settles, as the briefing lets it in a real game
    hi, ci = index(mypawn(host)), index(mypawn(client))
    if not crates(host):
        gm().call_method('OnPlayersKnown')
        await asyncio.sleep(1)
    await grab('overview')
    await dict(rules=rules, landing=landing, round=normal, leave=leave, hide=hide, view=view)[MODE]()
except Exception as e:
    said.append('FAILED ' + repr(e)[:900])
    try:
        said.append("  the client's clock is %d ms ahead of the host's; the host's notes: %s" % ((client_clock() - gp(gm(), 'roundStarted') - clock()) * 1000, words()))
    except Exception:
        pass
finally:
    text = LOG.read_bytes()[start_at:].decode('utf8', 'ignore')
    said.append('log: Accessed None %d, script errors %d, corrections %d' % (text.count('Accessed None'), text.count('Blueprint Runtime Error'), text.count('Server: Error for')))
    said.append('corrections of 2 cm and more: ' + causes(text))
    if mine:
        lose(0)
        set_lag(0, False)                                    # these stay on in the editor otherwise
        stop_pie()
'\n'.join(said)
