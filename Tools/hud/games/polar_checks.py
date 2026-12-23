"""Checks of Polar Shuffle on the HUD frame (editor open and not playing, UE_MCP_URL set). About a minute each:

    python Tools/hud/games/polar_checks.py look            run-up, slide, ring, score, both knock-outs, stones, sea: host and client
    python Tools/hud/games/polar_checks.py ice             the last 5 s before the break, the break, the bar's new marks
    python Tools/hud/games/polar_checks.py look --lag 150  (also --players 4, --shape 16:10, 21:9, or small for four windows)
    python Tools/hud/games/polar_checks.py full            two whole rounds driven by the stick alone (--rounds 2), with a rematch between them
    python Tools/hud/games/polar_checks.py leave | showdown | board | brief
Balls are put in place and pushed by script except in `full`. Captures: Saved/HUD/games/PolarShuffle/."""
import argparse, os, subprocess, sys, tempfile
from pathlib import Path
import party_checks as pc

HERE = Path(__file__).resolve().parent
TOOLS = r'''
import random
SHOWN = {}


def bar(w=None):
    """The speed bar on one machine: shown, and where its lower edge stands against the controls pill's upper one."""
    h = next((x for x in u.WidgetLibrary.get_all_widgets_of_class(w or C, u.UserWidget, False) if x.get_class().get_name() == 'WBP_PSh_HUD_C'), None)
    if not h:
        return None
    f, vis = frame(w), lambda x: gp(x, 'Visibility') if gp(x, 'Visibility') != 'ERR' else x.get_visibility()
    return dict(shown=gp(h, 'Row').is_visible(), pill=gp(f, 'ZoneControls').is_visible(), y=round(gp(h, 'BarY')), goal=round(gp(h, 'GoalY')),
                rest=round(gp(h, 'RestY')), entry=round(gp(h, 'Entry')), wind=gp(h, 'Wind').is_visible() and round(gp(h, 'WindSeen'), 2), edges=[round(e) for e in gp(h, 'Edges')])


def lane(w, x, y, vx=0):
    """Put a machine's ball on the sheet, still or sliding, on its own copy and the host's."""
    pc_ = u.GameplayStatics.get_player_controller(w, 0)
    for b in {mine(w), mypawn(w)}:
        b.character_movement.stop_movement_immediately()
        b.set_actor_location(V(x, y, 2027), False, True)
        if vx:
            b.launch_character(V(vx, 0, 0), True, True)
    pc_.set_control_rotation(u.Rotator(pitch=-19, yaw=0, roll=0))


def drive(w, secs):
    return asyncio.ensure_future(key(w, ['W'], secs))


def hits(w, v):                                                 # who has hit whom so far, as that player's machine has it
    return list(gp(u.GameplayStatics.get_player_controller(v, 0), 'Knocks'))


async def settled(w):
    """This machine's ball has scored and is back on the snow."""
    def there():
        try:
            return mypawn(w).get_actor_location().x < -1000 and mine(w).get_actor_location().x < -1000
        except (AttributeError, StopIteration, TypeError):      # between two balls, for as long as the lag is
            return False
    await until(there, 8)
    await asyncio.sleep(0.2)


async def both(name):
    await snap(name + '_client', C)
    await snap(name + '_host', S)


def words(w):
    s = state(w) or {}
    return dict(alert=s.get('AlertText', '') if 'AlertText' in s else '', feed=s.get('feed'), value=str(gp(frame(w), 'ValueText').get_text()) if 'ValueText' in s else '')


async def watch2():
    """What both screens said, whenever it changed: seconds, who, alert, feed, value beside the ball, meter."""
    t0, last, log['said'] = time.monotonic(), {}, []
    while worlds():
        for n, w in (('host', S), ('client', C)):
            try:
                s = words(w)
                s['meter'] = 'MeterPill' in (state(w) or {})
                if s != last.get(n):
                    last[n] = s
                    log['said'].append('%5.1f %-6s %s' % (time.monotonic() - t0, n, ' | '.join('%s=%s' % (k, v) for k, v in s.items() if v)))
            except Exception:
                pass
        await asyncio.sleep(0.08)


async def travelled(name):
    await play_on(name)
'''
HOOK = {
    'look': r'''
async def hook():
    log.pop('timeline')
    task = asyncio.ensure_future(watch2())
    try:
        lane(C, -1800, 0)
        d = drive(C, 2.35)
        await asyncio.sleep(1.8)
        await snap('runup')
        log['runup'] = bar()
        await d
        await until(lambda: mypawn(C).get_actor_location().x > 60, 6)
        log['crossed'] = bar()
        await until(lambda: mypawn(C).get_actor_location().x > 500, 4)
        await snap('slide')
        old = mypawn(C)
        await until(lambda: gp(mypawn(C), 'StillFrac') > 0.4, 9)
        await both('ring')
        await until(lambda: mypawn(C) != old, 4)
        await asyncio.sleep(0.25)
        await snap('scored')
        log['after_score'] = bar(), pts()
        # the client hits the host's resting ball
        lane(S, 2100, -300); lane(C, 1000, -300, 950)
        await until(lambda: hits(S, S), 4)
        await asyncio.sleep(0.35)
        await both('i_hit')
        await settled(C)
        # and the other way round
        lane(C, 2100, 500); lane(S, 1000, 500, 950)
        await until(lambda: len(hits(S, S)) > 1, 4)
        await asyncio.sleep(0.35)
        await both('hit_me')
        await settled(S)
        lane(S, 1300, -900)                                     # the host stops, leaves a stone, and the client knocks it out
        old = mypawn(S)
        await until(lambda: mypawn(S) != old, 5)
        lane(C, 500, -900, 900)
        await until(lambda: len(hits(S, S)) > 2, 4)
        await asyncio.sleep(0.35)
        await both('stone')
        await settled(C)
        lane(C, 3450, 900, 700)
        old = mypawn(C)
        await until(lambda: 'SPLASH' in str(words(C)), 5)
        await asyncio.sleep(0.2)
        await snap('splash')
        lane(C, 480, 0)
        old = mypawn(C)
        await until(lambda: gp(mypawn(C), 'StillFrac') > 0.4, 5)
        await snap('short_ring')
        await until(lambda: mypawn(C) != old, 5)
        await asyncio.sleep(0.25)
        await snap('short')
        log['knocks'] = {'host': hits(S, S), 'client': hits(S, C)}
        me, you = [gp(gp(mypawn(w), 'player_state'), 'BallIndex') for w in (C, S)]
        want = [me * 1000 + you * 10, you * 1000 + me * 10, me * 1000 + you * 10 + 1]
        log['knocks_right'] = [k[-len(want):] == want for k in log['knocks'].values()], want
        log['time'] = round(u.GameplayStatics.get_time_seconds(S) - gsv('Epoch'), 1)
    finally:
        task.cancel()
    return log
''',
    'knocks': r'''
async def hook():
    """Client and host, each hitting the other's ball and then the other's stone, with what the host knew at that moment."""
    log.pop('timeline')
    u.SystemLibrary.execute_console_command(S, 'r.ScreenPercentage 40')
    await settled(C); await settled(S)
    ix = {w: gp(gp(mypawn(w), 'player_state'), 'BallIndex') for w in (C, S)}
    stones = lambda: [a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'PSh_Stone' in a.get_class().get_name()]
    name = lambda o: o.get_name() if o and o != 'ERR' else str(o)
    log['cases'] = []
    for n, (who, prey, stone) in enumerate(((C, S, False), (S, C, False), (C, S, True), (S, C, True))):
        y = -1100 + 550 * n
        await settled(who); await settled(prey)
        lane(prey, 2100, y)
        if not stone and LAG:                                   # let the other machine see it stop there first
            await asyncio.sleep(0.4)
        if stone:
            await until(lambda: any(gp(a, 'OwnerIndex') == ix[prey] and gp(a, 'Stage') == 0 and abs(gp(a, 'Home').y - y) < 5 for a in stones()), 5)
            await settled(prey)
        await until(lambda: mypawn(who) and mine(who), 3)
        base = len(hits(S, S))
        lane(who, 1000 if stone else 1800, y, 950 if stone else 700)  # a resting ball is only there for 2 s
        ball = mine(who)
        count = gp(ball, 'HitCount')
        if STALL and stone:                                     # frames of 0.6 s round the touch; a ball aimed at a ball would miss
            await until(lambda: ball.get_actor_location().x > 1750, 3)
            u.SystemLibrary.execute_console_command(S, 't.MaxFPS 1.6')
        ok = await until(lambda: gp(ball, 'HitCount') > count, 8)
        await asyncio.sleep(0)
        u.SystemLibrary.execute_console_command(S, 't.MaxFPS 0')
        t = u.GameplayStatics.get_time_seconds(S)
        ref = next(a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'BumpReferee' in a.get_class().get_name())
        knew = dict(hitter=name(ball), last=(name(gp(ref, 'LastA')), name(gp(ref, 'LastB'))), stones=[dict(owner=gp(a, 'OwnerIndex'), stage=gp(a, 'Stage'), hitby=name(gp(a, 'HitBy')),
                    hit_ago=round(t - gp(a, 'HitAt'), 3), stage_ago=round(t - gp(a, 'StageAt'), 3), away=round((gp(a, 'Home') - ball.get_actor_location()).length())) for a in stones()])
        await asyncio.sleep(0.5)
        want = ix[who] * 1000 + ix[prey] * 10 + int(stone)
        sent = [hits(S, w)[base:] for w in (S, C)]
        log['cases'].append(dict(case='%s hits %s %s' % ('client' if who == C else 'host', 'client' if prey == C else 'host', 'stone' if stone else 'ball'), hit=ok, right=sent == [[want], [want]],
                            sent=sent, want=want, host_says=words(S), client_says=words(C), others=[words(w).get('feed') for w in worlds() if w not in (S, C)], knew=knew))
        await both('knock%d' % n)
    u.SystemLibrary.execute_console_command(S, 'r.ScreenPercentage 100')
    return log
''',
    'ice': r'''
async def hook():
    log.pop('timeline')
    at = lambda: u.GameplayStatics.get_time_seconds(S) - gsv('Epoch')
    lane(C, -1500, 0)
    await until(lambda: at() > 16.5, 20)                        # the wind has changed once
    await snap('wind')
    log['wind'] = bar(), round(gsv('WindNow'), 2)
    await until(lambda: at() > 38, 40)
    task = asyncio.ensure_future(watch2())
    await until(lambda: at() > 42.7, 8)
    lane(C, -1500, 0)
    await both('count')
    log['before'] = bar()
    lane(S, 3400, 300)                                          # the host goes down with the floe
    await until(lambda: at() > 45.15, 5)
    await both('broken')
    await asyncio.sleep(2.2)
    lane(C, -1500, 0)
    await asyncio.sleep(0.2)
    await snap('after')
    log['after'] = bar()
    task.cancel()
    return log
''',
    'full': r'''
async def hook():
    """Whole rounds by the stick alone: every player runs up, half of them aiming at somebody. The names each machine was sent
    are kept side by side."""
    log.pop('timeline')
    rng = random.Random(7)
    async def play(w):
        while gp(gs(S), 'Phase') == 1:
            try:
                b = mypawn(w)
                if b and b.get_actor_location().x < -1200:
                    b.get_controller().set_control_rotation(u.Rotator(pitch=-19, yaw=rng.uniform(-3, 3), roll=0))
                    prey = [c for c in chars(w, 'PSh_Ball') if c != b and c.get_actor_location().x > 500] + [a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'PSh_Stone' in a.get_class().get_name() and gp(a, 'Stage') == 0 and gp(a, 'OwnerIndex') != gp(b, 'ColorIndex')]
                    if prey:
                        t, a = min(prey, key=lambda p: abs(p.get_actor_location().y - b.get_actor_location().y)).get_actor_location(), b.get_actor_location()
                        b.get_controller().set_control_rotation(u.Rotator(pitch=-19, yaw=math.degrees(math.atan2(t.y - a.y, t.x - a.x)), roll=0))
                    await key(w, ['W'], rng.uniform(2.15, 2.4))
            except Exception:
                pass
            await asyncio.sleep(0.2)
    out = []
    for n in range(ROUNDS):
        if n:
            await until(lambda: gp(gs(S), 'Phase') == 2, 10)     # the results, a dice roll-off if two are level, then the wait for a rematch
            await dice(lambda: gp(gs(S), 'Phase') == 0)
            await asyncio.sleep(0.7)
            gm().call_method('DevRelease')
            again = await until(lambda: all(gp(gs(w), 'Phase') == 1 for w in worlds()), 50)
            log['again'] = again, [hits(S, w) for w in worlds()], bar(), [pts(w) for w in worlds()]
        base = {i: len(hits(S, w)) for i, w in enumerate(worlds())}
        seen = {i: [] for i in range(N)}
        jobs = [asyncio.ensure_future(play(w)) for w in worlds()]
        t0 = time.monotonic()
        while gp(gs(S), 'Phase') == 1 and time.monotonic() - t0 < 90:
            for i, w in enumerate(worlds()):
                try:
                    s = words(w)
                    for m in [s['alert']] + list(s['feed'] or []):
                        if m and m not in seen[i][-6:]:
                            seen[i].append(m)
                except Exception:
                    pass
            await asyncio.sleep(0.15)
        for j in jobs: j.cancel()
        await asyncio.sleep(0.8)
        out.append(dict(seconds=round(time.monotonic() - t0, 1), points=[pts(w) for w in worlds()], sent=[hits(S, w)[base[i]:] for i, w in enumerate(worlds())], said=seen))
    log['rounds'] = out
    return log
''',
    'leave': pc.HOOK['leave'],
    'brief': pc.HOOK['brief'],
}
HOOK['showdown'] = pc.HOOK['showdown'].replace("'MoleInOne', 'ShadeParade'", "'PolarShuffle', 'ShadeParade'").replace('MoleInOne', 'PolarShuffle').replace('Mole', 'Polar')
HOOK['stale'] = HOOK['showdown'].split("    task = asyncio.ensure_future(dice")[0] + r'''    # what a map change does for a few frames, held still: the client's player state is destroyed while the results are up
    ps = [p for p in gs(S).get_editor_property('player_array') if p != u.GameplayStatics.get_player_controller(S, 0).player_state][0]
    mine_ = u.GameplayStatics.get_player_controller(C, 0).player_state
    ps.destroy_actor()
    n = 0
    for _ in range(20):
        await asyncio.sleep(0.05)
        n += 1
        if not u.SystemLibrary.is_valid(mine_): break
    log['stale'] = dict(client_state_valid=u.SystemLibrary.is_valid(mine_), after=n)
    await asyncio.sleep(1.0)
    await snap('stale')
    return log
'''
SLOW = '''    [u.SystemLibrary.execute_console_command(S, c) for c in ('s.AsyncLoadingTimeLimit 0.4', 's.AsyncLoadingUseFullTimeLimit 0', 's.PriorityAsyncLoadingExtraTime 0')]
'''
QUICK = '''    [u.SystemLibrary.execute_console_command(srv(), c) for c in ('s.AsyncLoadingTimeLimit 5', 's.AsyncLoadingUseFullTimeLimit 1', 's.PriorityAsyncLoadingExtraTime 15')]
'''
HOOK['board'] = pc.HOOK['board'].replace('Meltdown', 'PolarShuffle')

ENABLE = r"""
_begin = start_pie
async def start_pie(*a, **k):                                   # a match drops games that are off: on for this run only, never saved
    u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_PolarShuffle').set_editor_property('Enabled', True)
    return await _begin(*a, **k)
"""


def disable(game='PolarShuffle'):                               # the games are on for good since 24 December 2026
    sys.path.insert(0, str(HERE.parents[1] / 'board'))
    import mcp
    print('enabled now:', mcp.py("import unreal as u\nd = u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_PolarShuffle')\nd.set_editor_property('Enabled', True)\nd.get_editor_property('Enabled')".replace('PolarShuffle', game)))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('test', choices=list(HOOK))
    p.add_argument('--players', default='2')
    p.add_argument('--lag', default='0')
    p.add_argument('--shape', default='')
    p.add_argument('--stall', action='store_true')
    p.add_argument('--rounds', type=int, default=1)
    a = p.parse_args()
    tag = a.test + (a.players if a.players != '2' else '') + ('_lag' if a.lag != '0' else '') + ('_' + a.shape.replace(':', 'x') if a.shape else '')
    src = (HERE / 'party_shots.py').read_text('utf-8') + pc.COMMON + TOOLS + '\nROUNDS, STALL, LAG = %d, %r, %s\n' % (a.rounds, a.stall, a.lag)
    if a.shape:
        src += "\nSHAPE = %r\n" % ({'16:10': (1440, 900), '21:9': (1424, 610), 'small': (960, 540)}[a.shape],) + pc.HOOK['wide'].split('async def hook')[0]
    if a.stall and a.test == 'showdown':                       # maps load slowly, so the client lives on for a while after its player state has gone
        HOOK['showdown'] = HOOK['showdown'].replace("    task = asyncio.ensure_future(dice", SLOW + "    task = asyncio.ensure_future(dice").replace("    task.cancel()\n", "    task.cancel()\n" + QUICK)
    trip = a.test in ('showdown', 'board', 'stale')
    if trip:
        src += ENABLE
    try:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'hook.py'
            f.write_text(src + HOOK[a.test], 'utf-8')
            sys.exit(subprocess.run([sys.executable, str(HERE.parents[1] / 'mp_test/hud_shots.py'), 'PolarShuffle', '--tag', tag, '--at', '1', '--players', a.players, '--lag', a.lag, '--hook', str(f)]
                                    + (['--mode', 'showdown'] if trip else []) + (['--results'] if a.test in ('look', 'full') else [])).returncode)
    finally:
        if trip:
            disable()
