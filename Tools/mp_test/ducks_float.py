"""Ducks in a Row: the balls float half under the water with foam that follows them. Host and one client, about 45 s. Editor open on the DucksInARow map, Play stopped:
    python Tools/mp_test/run.py Tools/mp_test/ducks_float.py
Places and one throw into the air are forced (this game has no jump); rolling and boosting are real keys on the client. Every check reads the client's ball on both machines.
Pictures of both windows at rest, rolling and boosting: Saved/playtest25b/ducks/shots/. LAG (one way, ms) can be set as DR_LAG before this file runs. Play is stopped at the end."""
import math
import time
from pathlib import Path

LAG = globals().get('DR_LAG', 0)
PICS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'playtest25b/ducks/shots/'
LOG = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())) / 'BallMania.log'
WATER, said = 2000, []


def index(b): return gp(b.get_editor_property('player_state'), 'BallIndex')
def balls(w): return {index(b): b for b in chars(w, 'BP_DR_Ball') if b.get_editor_property('player_state')}
def both(): return dict(host=balls(host)[ci], client=balls(client)[ci])
def ok(what, seen=''): said.append('%s: %s' % (what, seen))
def foam(b): return dict(wet=round(gp(b, 'WetNow'), 2), bow=round(gp(b, 'BowAt').length(), 2), wake=round(gp(b, 'WakeNow'), 2), long=round(gp(b, 'WakeLong')), shown=gp(b, 'FoamCard').is_visible())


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
    c = u.GameplayStatics.get_player_controller(w, 0)            # the pitch stays: faces are lifted from the player's usual view
    c.set_control_rotation(u.Rotator(roll=0, pitch=c.get_control_rotation().pitch, yaw=yaw))


async def grab(name):
    os.makedirs(PICS, exist_ok=True)
    for w, who in ((host, 'host'), (client, 'client')):
        r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
        open(PICS + '%s_%s.png' % (name, who), 'wb').write(base64.b64decode(r['image']['data']))


async def watch(secs):
    """Both machines' numbers for the client's ball while it moves: the highest of each."""
    top, path, end = {k: dict(bow=0, wake=0, long=0) for k in both()}, [], time.monotonic() + secs
    while time.monotonic() < end:
        for who, b in both().items():
            f = foam(b)
            top[who] = {k: max(v, f[k]) for k, v in top[who].items()}
        p = mypawn(client).get_actor_location()
        path.append((p.x, p.y, p.z))
        await asyncio.sleep(.02)
    return top, path


async def run():
    gm().call_method('StartMatch')
    await asyncio.sleep(.3)
    gm().call_method('StartRound')
    await until(lambda: all(gp(gs(w), 'Phase') == 1 for w in worlds()), 6, 'the round starts')
    place(host, -1400, 200, 0)                                  # clear of the soaps and of the first patch's ring of suds
    place(client, -1400, -50, 0)
    await asyncio.sleep(3.5)                                   # long enough to look back at the camera, face in view
    # 1. at rest: half under, on both machines
    for who, b in both().items():
        z, card, f = b.get_actor_location().z, gp(b, 'FoamCard').get_world_location().z, foam(b)
        under = (WATER - (z - 25)) / 50
        assert .4 <= under <= .5, (who, 'is under by', under)
        assert f['shown'] and f['wet'] > .99 and f['wake'] < .1 and 2 < card - WATER < 5, (who, f, card)
        chin = (gp(b, 'AimPitch') - gp(b, 'HeadBase')) * 1.3
        assert gp(b, 'bChinUp') and chin > 15, (who, 'face not lifted', chin)
        assert all(abs(p.z - WATER) < 1 for p in gp(b, 'LineAt')), 'the ducks left the water'
        ok('at rest, ' + who, '%d%% under, foam card %.1f above the water, face lifted %.0f degrees, %s' % (under * 100, card - WATER, chin, f))
    await grab('rest')
    # 2. rolling, then boosting: bow wave and wake grow on both machines
    push = kick(client, ['W'], 1.6)
    await asyncio.sleep(1.1)
    roll = {k: foam(b) for k, b in both().items()}             # before the pictures: they can outlast the key
    await grab('roll')
    await push
    assert all(f['bow'] > .4 and f['wake'] > .4 and f['long'] > 40 for f in roll.values()), roll
    ok('rolling', roll)
    await until(lambda: all(gp(b, 'WakeNow') < .15 for b in both().values()), 6, 'the wake dies away after letting go')
    still = {k: foam(b) for k, b in both().items()}
    assert all(f['shown'] for f in still.values()), ('the ring at rest is gone', still)
    ok('after stopping', still)
    place(client, -1400, -50, 0)
    await asyncio.sleep(.6)
    push = kick(client, ['W', 'LeftShift'], 1.2)
    top, _ = await watch(.5)                                   # not beside the capture: a sampler running next to an awaited call_tool sees nothing
    await grab('boost')
    await push
    assert all(top[k]['bow'] > roll[k]['bow'] and top[k]['wake'] > roll[k]['wake'] for k in top), ('a boost is no stronger', top, roll)
    ok('boosting, highest', top)
    # 3. thrown up, as a hard bump does: no foam in the air, a plop on landing
    place(client, -1400, -50, 0)
    await asyncio.sleep(1.2)
    for b in both().values():
        b.launch_character(V(0, 0, 600), False, True)
    dry, plop, end = set(), {}, time.monotonic() + 2.2
    while time.monotonic() < end:
        for who, b in both().items():
            if not gp(b, 'FoamCard').is_visible():
                dry.add(who)
            elif who in dry:
                plop[who] = max(plop.get(who, 0), gp(b, 'PlopNow'))
        await asyncio.sleep(.01)
    assert len(dry) == 2 and len(plop) == 2 and min(plop.values()) > .5, ('in the air', dry, plop)
    ok('thrown up', 'foam gone in the air and a plop on landing, on both')
    # 4. the swim ring and the tub's side stop a ball at its new depth. (All five obstacles from every side: ducks_obstacles.py)
    place(client, 1130, 100, 90)
    await asyncio.sleep(.4)
    push = kick(client, ['W'], 1.3)
    _, path = await watch(1.3)
    await push
    far = max(p[1] for p in path)
    assert 250 < far < 290 and max(p[2] for p in path) < WATER + 15, ('the swim ring', far, max(p[2] for p in path))
    ok('the swim ring', 'stopped the ball %.0f from its middle' % (440 - far))
    place(client, 1300, 0, 0)
    await asyncio.sleep(.4)
    push = kick(client, ['W', 'LeftShift'], 1)
    _, path = await watch(1)
    await push
    far, low = max(p[0] for p in path), min(p[2] for p in path)
    assert 1500 < far < 1600 and low > WATER - 10, ("the tub's side", far, low)
    ok("the tub's side", 'stopped the ball at %.0f of 1600' % far)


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
    ci = index(mypawn(client))
    await run()
except Exception as e:
    raise RuntimeError('\n'.join(said + [repr(e)[:3000]]))
finally:
    text = LOG.read_bytes()[start_at:].decode('utf8', 'ignore')
    said.append('log: Accessed None %d, script errors %d' % (text.count('Accessed None'), text.count('Script Msg') + text.count('LogScript: Error')))
    print('\n'.join(said))
    if mine:
        stop_pie()
'\n'.join(said)
