"""Ducks in a Row, host and one client. Editor open on the DucksInARow map, Play stopped:
    python Tools/mp_test/run.py Tools/mp_test/ducks_round.py
MODE 'rules' (about a minute): every rule once, places and duck counts forced through the game mode's DevRules, the cuts themselves real boosts by the client.
MODE 'late': a client's real cut in the last moment before a bell, by its own meter, is paid by that bell.
MODE 'leave': ducks over the cap and a leaver's ducks go loose.
MODE 'round': one normal round on its own clock with both balls rolling about, then a second round starts clean. LAG is one way, in ms.
Change the two lines below, or set DR_MODE and DR_LAG before this file runs. Returns what was seen; a failed check raises. Play is stopped at the end either way."""
import math
import random
import time
from pathlib import Path

MODE = globals().get('DR_MODE', 'rules')
LAG = globals().get('DR_LAG', 0)
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'new_games/2026-12-25/ducks/game/shots/'
LOG = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())) / 'BallMania.log'
BALL = 'BP_DR_Ball'
said = []


def index(b): return gp(b.get_editor_property('player_state'), 'BallIndex')
def balls(w): return {index(b): b for b in chars(w, BALL) if b.get_editor_property('player_state')}
def ducks(w): return {i: gp(b, 'DuckCount') for i, b in sorted(balls(w).items())}
def points(w): return {gp(p, 'BallIndex'): gp(p, 'Points') for p in gs(w).get_editor_property('player_array')}
def loose(w): return [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name().startswith('BP_DR_Loose')]
def rule(op, b=None, n=0): gm().call_method('DevRules', (op, b, n))
def flat(a, b): return math.hypot(a.x - b.x, a.y - b.y)
def ok(what, seen=''): said.append('%s: %s' % (what, seen))


async def until(test, limit=6, what=''):
    end = time.monotonic() + limit
    while not test():
        if time.monotonic() > end:
            raise AssertionError('timed out: %s | %s' % (what, dict(ducks=[ducks(w) for w in worlds()], why=gp(gm(), 'LastWhy'), cuts=gp(gm(), 'CutsDone'), phase=gsv('Phase'), left=gsv('TimeLeft'))))
        await asyncio.sleep(.02)


async def same(what, limit=3):
    """Both machines show the same line lengths."""
    await asyncio.sleep(.1 + 3 * LAG / 1000)
    await until(lambda: ducks(host) == ducks(client), limit, what + ': both machines agree')


def place(w, x, y, yaw):
    """Forced: put a window's own ball somewhere, on that machine and on the host."""
    me = mypawn(w)
    for b in {me, balls(srv())[index(me)]}:
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(x, y, 2027), False, True)
    u.GameplayStatics.get_player_controller(w, 0).set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=yaw))


async def grab(name):
    """Pictures of both windows. The capture can lose the UI and says so in a warning: ask again, and note it if it stays lost."""
    for w, who in ((host, 'host'), (client, 'client')):
        for n in range(3):
            r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
            lost = 'could not be captured' in str({k: v for k, v in r.items() if k != 'image'})
            if not lost:
                break
            await asyncio.sleep(.1)
        if lost:
            said.append('capture: no UI in %s_%s after three tries (the capture, not the game)' % (name, who))
        os.makedirs(SHOTS, exist_ok=True)
        open(SHOTS + '%s_%s_%d.png' % (name, who, LAG), 'wb').write(base64.b64decode(r['image']['data']))


def frame_of(w): return gp(u.GameplayStatics.get_player_controller(w, 0), 'HudFrame')
def tub(w): return next(a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name().startswith('BP_DR_Tub'))


def hud_on(what):
    """The shared HUD is really on both screens, whatever the pictures show, and the YOU tag with it."""
    seen = {who: (frame_of(w).is_in_viewport(), frame_of(w).is_visible(), gp(frame_of(w), 'MarkerOn')) for w, who in ((host, 'host'), (client, 'client'))}
    assert all(all(v) for v in seen.values()), ('HUD in viewport, visible, YOU tag', seen)
    ok(what, 'HUD in the viewport, visible, YOU tag on: %s' % seen)


async def keep_time():
    """Both machines' time to the bell, read in the same frames up to the bell. The client's clock digits come one trip late and can't be moved here."""
    gaps, zero, shown = [], {}, {}
    no, end, left = gsv('BellNo'), time.monotonic() + 8, (60, 45, 30, 15, 1)[gsv('BellNo')]
    while time.monotonic() < end and (gsv('BellNo') == no or len(shown) < 2):
        h, c = (gs(w).call_method('ToBell') for w in (host, client))
        if .1 < h < 5 and gsv('BellNo') == no:
            gaps.append(c - h)
        now = time.monotonic()
        for who, v, w in (('host', h, host), ('client', c, client)):
            if v <= 0:
                zero.setdefault(who, now)
            if gp(gs(w), 'TimeLeft') <= left:
                shown.setdefault(who, now)
        await asyncio.sleep(.01)
    mean = sum(gaps) / len(gaps)
    digits = {k: round(shown[k] - zero[k], 3) for k in zero if k in shown}
    ok('bell clock', 'client minus host: mean %.3f s, from %.3f to %.3f; digits change this long after the zero: %s' % (mean, min(gaps), max(gaps), digits))
    assert abs(mean) < .06, mean


async def pointing(hold):
    """The arrow while the suds come up: away from the patch and facing away it shows and points there, facing the patch from near it doesn't."""
    hold()                         # the clock is held back so the bell waits for this check
    s = gp(gs(client), 'RiseSpot')
    d = math.hypot(s.x, s.y)
    away = (-900 * s.x / d, -500 * s.y / d) if d > 1 else (900, 500)
    yaw = math.degrees(math.atan2(away[1] - s.y, away[0] - s.x))
    place(client, away[0], away[1], yaw)
    await asyncio.sleep(.5 + 2 * LAG / 1000)
    t, me = tub(client), mypawn(client).get_actor_location()
    p = gp(t, 'Pointer')
    turn = abs((p.get_world_rotation().yaw - math.degrees(math.atan2(s.y - me.y, s.x - me.x)) + 180) % 360 - 180)
    assert gp(t, 'bPoint') and p.is_visible() and turn < 3 and flat(p.get_world_location(), me) < 150, (gp(t, 'bPoint'), p.is_visible(), turn)
    h, mine = gp(tub(host), 'Pointer'), balls(host)[ci].get_actor_location()
    assert not h.is_visible() or flat(h.get_world_location(), mypawn(host).get_actor_location()) < 150 < flat(h.get_world_location(), mine), 'the host draws the client\'s arrow'
    await grab('pointer')
    hold()
    u.GameplayStatics.get_player_controller(client, 0).set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=yaw + 180))
    place(client, s.x + (me.x - s.x) * .35, s.y + (me.y - s.y) * .35, yaw + 180)
    await asyncio.sleep(.6 + 2 * LAG / 1000)
    assert not gp(t, 'bPoint') and not p.is_visible(), 'the arrow stays though the patch is on screen'
    place(client, away[0], away[1], yaw)
    await asyncio.sleep(.2 + 2 * LAG / 1000)
    ok('arrow to the next patch', 'shown off screen within %.1f degrees of it, gone on screen' % turn)


async def begin():
    gm().call_method('StartMatch')
    await asyncio.sleep(.3)
    gm().call_method('StartRound')
    await until(lambda: all(gp(gs(w), 'Phase') == 1 for w in worlds()), 5, 'round starts')


async def cross(k):
    """The client boosts across the host's rolling line at duck k, as the client draws it."""
    rule(2)
    rule(0, H(), 8)
    rule(0, C(), 3)
    await same('counts set')
    place(host, -1150, 0, 0)
    place(client, -250, -420, 90)
    await asyncio.sleep(.35 + 3 * LAG / 1000)
    before, foe = gp(gm(), 'CutsDone'), balls(client)[hi]
    roll = kick(host, ['W'], 2.6)
    await until(lambda: len(gp(foe, 'LineAt')) > k and gp(foe, 'LineAt')[k].x > -250 - 250, 4, 'line on its way')
    push = kick(client, ['W', 'LeftShift'], .6)
    t0, trace, shot = time.monotonic(), [], None
    while gp(gm(), 'CutsDone') == before and time.monotonic() < t0 + 2.5:
        me, line = mypawn(client), gp(foe, 'LineAt')
        trace.append((round(time.monotonic() - t0, 2), r1(me.get_actor_location())[:2], round(me.get_velocity().length()), min((round(flat(p, me.get_actor_location())), i) for i, p in enumerate(line[:8])), gp(me, 'bCutOpen')))
        await asyncio.sleep(.03)
    if gp(gm(), 'CutsDone') == before:
        raise AssertionError(('no cut', gp(gm(), 'LastWhy'), gp(foe, 'ToldDuck'), 'time, place, speed, nearest duck, open', trace))
    await asyncio.sleep(.45)
    await grab('cut')
    await asyncio.gather(roll, push)
    await same('after a cut')
    told = gp(foe, 'ToldDuck')
    now = ducks(host)
    assert now[hi] == told and now[hi] + now[ci] == 11, (now, told)
    ok('cut across a rolling line (places forced, boost real)', 'aimed at duck %d, client touched %d, counts %s on both, host saw a gap of %d' % (k, told, now, gp(gm(), 'CutGap')))


async def rules():
    assert ducks(host) == ducks(client) == {hi: 3, ci: 3}, (ducks(host), ducks(client))
    assert len(loose(host)) == len(loose(client)) == 6, (len(loose(host)), len(loose(client)))
    a, b = balls(host), balls(client)
    apart = max(flat(p, q) for i in a for p, q in zip(gp(a[i], 'LineAt')[:3], gp(b[i], 'LineAt')[:3]))
    assert apart < 12, apart
    ok('start', '3 ducks each and 6 loose on both machines, lines %d apart at most' % apart)
    await begin()
    # collecting: nothing forced
    u.GameplayStatics.get_player_controller(client, 0).set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=math.degrees(math.atan2(-mypawn(client).get_actor_location().y, -mypawn(client).get_actor_location().x))))
    await key(client, ['W'], 1.6)
    for d in loose(client)[:]:
        if ducks(host)[ci] > 3:
            break
        p, m = d.get_actor_location(), mypawn(client).get_actor_location()
        u.GameplayStatics.get_player_controller(client, 0).set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=math.degrees(math.atan2(p.y - m.y, p.x - m.x))))
        await key(client, ['W'], min(1.2, .15 + flat(p, m) / 650))
    await same('collected')
    assert ducks(host)[ci] > 3, ducks(host)
    ok('client collected by rolling', ducks(host))
    hud_on('during play')
    await grab('patch')
    rule(1, None, 75)              # the clock is held back while the rules are tried
    await cross(4)
    rule(1, None, 75)
    await asyncio.sleep(2.6)
    # a curled line: the pass touches several ducks and the one nearest the ball counts
    rule(0, H(), 14)
    rule(0, C(), 0)
    place(host, 0, -190, 0)
    pc = u.GameplayStatics.get_player_controller(host, 0)
    roll, t0 = kick(host, ['W'], 2.4), time.monotonic()
    while time.monotonic() < t0 + 2.1:
        pc.set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=(time.monotonic() - t0) * 200))
        await asyncio.sleep(.01)
    place(client, -620, 0, 0)
    await asyncio.sleep(.25 + 2 * LAG / 1000)
    n = gp(gm(), 'CutsDone')
    await key(client, ['W', 'LeftShift'], .8)
    await until(lambda: gp(gm(), 'CutsDone') > n, 3, 'curled line cut')
    await asyncio.sleep(1)
    await roll
    await same('after the curl')
    told = gp(balls(client)[hi], 'ToldDuck')
    assert ducks(host)[hi] == told and sum(ducks(host).values()) == 14, (ducks(host), told)
    ok('curled line', 'cut at duck %d in %d steps, counts %s on both' % (told, gp(gm(), 'CutsDone') - n, ducks(host)))
    rule(1, None, 75)
    # refused: asked of the host directly
    rule(0, H(), 5)
    rule(0, C(), 3)
    t, why = gs().get_server_world_time_seconds(), []
    line = gp(H(), 'LineAt')
    place(client, line[2].x, line[2].y, 0)
    await asyncio.sleep(.2)
    for k, at, want in ((2, t - 5, 'boost'), (9, gs().get_server_world_time_seconds(), 'gone')):
        gm().call_method('OfferCut', (C(), H(), k, at))
        why.append(gp(gm(), 'LastWhy'))
        assert why[-1] == want, why
    place(client, 1000 if line[2].x < 0 else -1000, 300, 0)
    await asyncio.sleep(.3)
    gm().call_method('OfferCut', (C(), H(), 0, gs().get_server_world_time_seconds()))
    why.append(gp(gm(), 'LastWhy'))
    n = gp(gm(), 'CutsDone')
    await key(client, ['W'], .4)
    assert why[-1] == 'far' and gp(gm(), 'CutsDone') == n and ducks(host)[hi] == 5, (why, ducks(host))
    ok('refused (asked directly)', why)
    # bells: the clock is hurried, each bell itself is the real one
    for no, left in enumerate((60, 45, 30, 15, 1)):
        if no == 2:                # before the next suds, or the arrow would rightly stay for those
            rule(1, None, left + 12)
            await taken()
            rule(0, H(), 3)
            rule(0, C(), 5)
            await same('counts put back')
        rule(1, None, left + 4)
        if no == 0:
            rule(4, None, 2)
        await until(lambda: gsv('BellNo') == no and gsv('TimeLeft') <= left + 3, 6, 'before bell %d' % no)
        was, spot = points(host), gsv('PatchSpot').copy()
        if no < 4:
            await until(lambda: all(gp(gs(w), 'bRising') for w in worlds()), 4, 'suds rise')
        if no == 1:
            await pointing(lambda: rule(1, None, left + 3))
        if no == 2:
            await keep_time()
        if no == 3:
            await grab('rise')
        await until(lambda: gsv('BellNo') == no + 1, 6, 'bell %d' % no)
        held, pay = ducks(host), 2 if no == 4 else 1
        gain = {i: points(host)[i] - was[i] for i in was}
        assert gain == {i: held[i] * pay for i in held}, (no, gain, held)
        await until(lambda: points(client) == points(host), 3, 'points agree')
        if no < 4:
            hop = flat(gsv('PatchSpot'), spot)
            assert hop >= 799 or no == 3, hop
            assert no != 3 or flat(gsv('PatchSpot'), V(0, 0, 0)) < 1
        ok('bell %d' % (no + 1), 'paid %s' % gain)
        if no == 3:
            # the whirlpool: hands off, then drive out
            place(client, 500, -300, 90)
            place(host, -900, -600, 0)
            await asyncio.sleep(.4 + 2 * LAG / 1000)
            far = [mypawn(client).get_actor_location()]
            await asyncio.sleep(3)
            far.append(mypawn(client).get_actor_location())
            await grab('whirlpool')
            r = [math.hypot(p.x, p.y) for p in far]
            away = math.degrees(math.atan2(far[1].y, far[1].x))
            u.GameplayStatics.get_player_controller(client, 0).set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=away))
            await key(client, ['W'], 1.0)
            out = mypawn(client).get_actor_location()
            assert flat(*far) > 40 and r[1] < r[0] and math.hypot(out.x, out.y) > r[1] + 150, (r, math.hypot(out.x, out.y))
            ok('whirlpool', 'drifted %d with nothing held, %d nearer the drain, rolled out %d in a second' % (flat(*far), r[0] - r[1], math.hypot(out.x, out.y) - r[1]))
    await results()


async def results():
    await until(lambda: all(gp(gs(w), 'Phase') == 2 for w in worlds()), 12, 'the round ends')
    await asyncio.sleep(3)
    look = lambda w: sorted((gp(p, 'BallIndex'), gp(p, 'Points'), gp(p, 'Placement')) for p in gs(w).get_editor_property('player_array'))
    await until(lambda: look(host) == look(client), 5, 'results agree')
    await grab('results')
    up = {who: sorted(x.get_class().get_name() for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, True) if x.is_in_viewport() and x.is_visible()) for w, who in ((host, 'host'), (client, 'client'))}
    assert up['host'] and {n for n in up['client'] if 'Result' in n} <= set(up['host']), up
    ok('on screen at the results', up)
    ok('results agree on both windows', look(host))


async def normal():
    """Both balls roll about and boost now and then, on the round's own clock."""
    await begin()
    t0, seen, bells = time.monotonic(), 0, []
    random.seed(5)
    shot_at = 6
    while gsv('Phase') == 1 and time.monotonic() < t0 + 90:
        jobs = []
        for w in (host, client):
            me = mypawn(w).get_actor_location()
            near = sorted(loose(w), key=lambda d: flat(d.get_actor_location(), me))
            foe = balls(w)[ci if w == host else hi]
            aim = near[0].get_actor_location() if near and random.random() < .75 else gp(foe, 'LineAt')[0] if gp(foe, 'DuckCount') and len(gp(foe, 'LineAt')) else V(random.uniform(-900, 900), random.uniform(-600, 600), 0)
            u.GameplayStatics.get_player_controller(w, 0).set_control_rotation(u.Rotator(roll=0, pitch=-55, yaw=math.degrees(math.atan2(aim.y - me.y, aim.x - me.x))))
            jobs.append(key(w, ['W', 'LeftShift'] if random.random() < .2 else ['W'], .35))
        await asyncio.gather(*jobs)
        if gsv('BellNo') != seen:
            seen = gsv('BellNo')
            bells.append((seen, gsv('TimeLeft'), points(host)))
        if time.monotonic() > t0 + shot_at:
            await grab('play%d' % shot_at)
            shot_at += 30
    ok('a normal round', 'lasted %d s, bells (number, clock, points) %s, cuts %d, refused %d' % (time.monotonic() - t0, bells, gp(gm(), 'CutsDone'), gp(gm(), 'CutsRefused')))
    assert [b[0] for b in bells] in ([1, 2, 3, 4], [1, 2, 3, 4, 5]), bells
    await results()
    gm().call_method('NewRound')
    await until(lambda: gsv('Phase') == 0 and all(len(balls(w)) == 2 for w in worlds()), 8, 'second round')
    await asyncio.sleep(1.5)
    assert ducks(host) == ducks(client) == {hi: 3, ci: 3} and gsv('BellNo') == 0 and gsv('PlugAt') == 0 and len(loose(host)) == 6 and len(loose(client)) == 6, (ducks(host), gsv('BellNo'), len(loose(host)))
    ok('a second round starts clean')


async def taken():
    """The arrow goes when the patch is empty. The host's ball is put on each duck in turn (places forced, collecting real); the client only watches."""
    s = gp(gs(client), 'PatchSpot')
    d = math.hypot(s.x, s.y)
    x, y = -900 * s.x / d, -500 * s.y / d
    place(client, x, y, math.degrees(math.atan2(y - s.y, x - s.x)))
    await until(lambda: gp(gs(client), 'bPatchUp') and gp(tub(client), 'bPoint') and gp(tub(client), 'Pointer').is_visible(), 3, 'arrow to a patch that is up')
    end = time.monotonic() + 8
    while gsv('bPatchUp') and time.monotonic() < end:
        assert gp(tub(client), 'bPoint'), 'the arrow went too early'
        for a in loose(host)[:1]:
            place(host, a.get_actor_location().x, a.get_actor_location().y, 0)
        await asyncio.sleep(.25)
    await until(lambda: not gp(gs(client), 'bPatchUp') and not gp(tub(client), 'Pointer').is_visible(), 3, 'the arrow goes with the patch')
    ok('patch taken', 'the arrow is gone on the client')


async def late():
    """Boosts by the client timed so that its touch comes just before its own meter is full. Places and counts forced."""
    await begin()
    took, seen = None, []
    for n, aim in enumerate((None, .12, .09, .15, .2)):
        no = gsv('BellNo')
        left = (60, 45, 30, 15, 1)[no]
        rule(1, None, left + 12)
        rule(2)
        rule(0, H(), 8)
        rule(0, C(), 3)
        await same('counts set')
        place(host, -1100, 0, 0)
        await key(host, ['W'], 1.7)
        await asyncio.sleep(.6 + 2 * LAG / 1000)
        foe, cs = balls(client)[hi], gs(client)
        p = gp(foe, 'LineAt')[3]
        place(client, p.x, p.y - 420, 90)
        await asyncio.sleep(2)
        if aim:
            rule(1, None, left + 3)
            await asyncio.sleep(.5 + 2 * LAG / 1000)
            while cs.call_method('ToBell') > took + aim:
                await asyncio.sleep(.004)
        told, t0, was, cuts = gp(foe, 'ToldBoost'), time.monotonic(), points(host), gp(gm(), 'CutsDone')
        push = kick(client, ['W', 'LeftShift'], .5)
        while gp(foe, 'ToldBoost') == told and time.monotonic() < t0 + 2:
            await asyncio.sleep(.004)
        touch, d = cs.call_method('ToBell'), time.monotonic() - t0
        assert d < 2, 'the boost touched nothing'
        await push
        if not aim:
            took = d
            continue
        await until(lambda: gsv('BellNo') == no + 1, 4, 'the bell')
        await asyncio.sleep(.3)
        gain, now = {i: points(host)[i] - was[i] for i in was}, ducks(host)
        seen.append(dict(left_on_client=round(touch, 3), gain=gain, ducks=now, cuts=gp(gm(), 'CutsDone') - cuts))
    ok('cuts in the last moment, by the client\'s own meter (press to touch %.2f s)' % took, seen)
    sure = [s for s in seen if s['left_on_client'] >= .05]
    assert len(sure) >= 2 and all(s['cuts'] and s['gain'][ci] > 3 for s in sure), seen


async def leaving():
    """Over the cap the rest go loose, then the client leaves and its line goes loose. Counts forced, cut and leaving real."""
    await begin()
    rule(2)
    rule(0, H(), 8)
    rule(0, C(), 22)
    await same('counts set')
    place(host, -1150, 0, 0)
    place(client, -250, -420, 90)
    await asyncio.sleep(.4)
    foe = balls(client)[hi]
    roll = kick(host, ['W'], 2.2)
    await until(lambda: len(gp(foe, 'LineAt')) > 4 and gp(foe, 'LineAt')[3].x > -500, 4, 'line on its way')
    await key(client, ['W', 'LeftShift'], .6)
    await until(lambda: gp(gm(), 'CutsDone') > 0, 3, 'the cut counts')
    seen = dict(ducks(host)), len(loose(host))
    await roll
    assert seen[0][ci] == 24 and sum(seen[0].values()) + seen[1] == 30, seen
    ok('over the cap', 'counts %s, %d loose' % seen)
    held, before = ducks(host)[ci], len(loose(host))
    place(host, 1200, 700, 0)
    u.SystemLibrary.execute_console_command(client, 'disconnect')
    await until(lambda: len(chars(host, BALL)) == 1, 8, 'the client has left')
    assert len(loose(host)) >= before + held - 2, (before, held, len(loose(host)))
    ok('the client left', 'held %d, loose went from %d to %d, phase %s' % (held, before, len(loose(host)), gsv('Phase')))
    await asyncio.sleep(1)


start_at = LOG.stat().st_size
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
    if gsv('PatchSpot').z < 1:
        gm().call_method('OnPlayersKnown')
    set_lag(LAG, True)
    hi, ci = index(mypawn(host)), index(mypawn(client))
    H, C = (lambda: balls(srv())[hi]), (lambda: balls(srv())[ci])
    if not loose(host):
        rule(4, None, 2)          # the ducks come up when the match starts: show them now, before the round
    await until(lambda: len(loose(host)) == len(loose(client)) > 0, 8, 'loose ducks on both machines')
    await asyncio.sleep(1)
    await grab('start')
    await (normal() if MODE == 'round' else leaving() if MODE == 'leave' else late() if MODE == 'late' else rules())
except Exception as e:
    raise RuntimeError('\n'.join(said + [repr(e)[:3500]]))
finally:
    text = LOG.read_bytes()[start_at:].decode('utf8', 'ignore')
    said.append('log: Accessed None %d, script errors %d, corrections %d' % (text.count('Accessed None'), text.count('Script Msg') + text.count('LogScript: Error'), text.count('Server: Error for')))
    print('\n'.join(said))
    if globals().get('mine'):
        for w in worlds():        # the correction markers stay on after Play otherwise
            u.SystemLibrary.execute_console_command(w, 'p.NetShowCorrections 0')
        stop_pie()
'\n'.join(said)
