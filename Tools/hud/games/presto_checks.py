"""Checks of Hey Presto on the HUD frame (editor open and not playing, UE_MCP_URL set). About a minute each; captures in Saved/HUD/games/HeyPresto/:

    python Tools/hud/games/presto_checks.py back [--shape 16:10|21:9] [--players 4]   balls along the back edge through a zap, and where every text stands
    python Tools/hud/games/presto_checks.py news       spotlight, splash, falling in, a partner missing: both screens
    python Tools/hud/games/presto_checks.py full       one whole round, both players rolling about by the stick
    python Tools/hud/games/presto_checks.py showdown | board | brief | leave"""
import argparse, subprocess, sys, tempfile
from pathlib import Path
import party_checks as pc, polar_checks as polar

HERE = Path(__file__).resolve().parent
TOOLS = polar.TOOLS + r'''
def stage(w=None):
    return next(a for a in u.GameplayStatics.get_all_actors_of_class(w or S, u.Actor) if a.get_class().get_name() == 'BP_HP_Stage_C')


def lay(places):
    """Every ball where it is told, still, on the host's copy and the owner's."""
    for w, (x, y) in zip(worlds(), places):
        z = mypawn(w).get_actor_location().z
        for b in {mine(w), mypawn(w)}:
            b.character_movement.stop_movement_immediately()
            b.set_actor_location(V(x, y, FLOOR), False, True)


def box(widget):
    """A widget's place on the client's screen in viewport units: left, top, right, bottom."""
    g = widget.get_cached_geometry()
    n = u.SlateLibrary.get_local_size(g)
    at = [u.SlateLibrary.local_to_viewport(C, g, u.Vector2D(*p))[1] for p in ((0, 0), (n.x, n.y))]
    return [round(v) for v in (at[0].x, at[0].y, at[1].x, at[1].y)]


def texts():
    f, out = frame(), {}
    for k in ('AlertText', 'MeterPill', 'ZoneStatus', 'ZoneScores', 'ZoneFeed', 'ZoneControls'):
        w = gp(f, k)
        if w != 'ERR' and w.is_visible():
            out[k] = box(w)
    out['balls'] = []
    for b in chars(C, 'HP_Ball'):
        got = u.GameplayStatics.project_world_to_screen(u.GameplayStatics.get_player_controller(C, 0), b.get_actor_location() + V(0, 0, 90), False)
        p = got[1] if isinstance(got, tuple) else got
        if p:
            k = u.WidgetLayoutLibrary.get_viewport_scale(C)
            out['balls'].append([round(p.x / k), round(p.y / k)])
    return out


def line(w):
    s = state(w) or {}
    return {k: v for k, v in dict(alert=s.get('AlertText', ''), status=s.get('StatusText', '') if 'ZoneStatus' in s else '', feed=s.get('feed'), notes=s.get('rows'),
            value=str(gp(frame(w), 'ValueText').get_text()) if 'ValueText' in s else '', tag=str(gp(gp(frame(w), 'MeterTag'), 'Text')) if gp(frame(w), 'MeterTag') != 'ERR' else '', meter='MeterPill' in s).items() if v}


async def listen():
    t0, last, log['said'] = time.monotonic(), {}, []
    while worlds():
        for n, w in (('host', S), ('client', C)):
            try:
                s = line(w)
                if s != last.get(n):
                    last[n] = s
                    log['said'].append('%5.1f %-6s %s' % (time.monotonic() - t0, n, s))
            except Exception:
                pass
        await asyncio.sleep(0.1)

now = lambda: gs(S).get_server_world_time_seconds()
def lead():
    p = u.GameplayStatics.get_player_controller(C, 0)
    return gp(p, 'ZapAt') - now() if gp(p, 'ZapId') > gp(p, 'SentId') else -1
FLOOR = 0.0
'''
HOOK = {
    'back': r'''
async def hook():
    global FLOOR
    log.pop('timeline')
    st = stage()
    FLOOR = mypawn(S).get_actor_location().z
    log['floor'], log['half'] = FLOOR, gp(st, 'HalfWidth')
    log['cam'] = [r1(gp(st, k)) for k in ('CamPos', 'CamAim')], gp(st, 'CamFov')
    row = [(x, BACK) for x in ((-150, 150, 450, -450) if N > 2 else (-120, 120))]
    task = asyncio.ensure_future(listen())
    await until(lambda: 3.4 < lead() < 4.5, 20)
    lay(row)
    await until(lambda: 0 < lead() < 2.6, 10)
    lay(row)
    await asyncio.sleep(0.15)
    await snap('zap3')
    log['zap3'] = texts()
    await until(lambda: 0 < lead() < 0.8, 10)
    await snap('zap1')
    await until(lambda: lead() < 0 or lead() > 3, 10)
    await asyncio.sleep(1.2)
    lay(row)
    await asyncio.sleep(0.2)
    await snap('after')
    log['after'] = texts()
    task.cancel()
    return log
''',
    'news': r'''
async def hook():
    """Each piece of news the host can send, one at a time, told to both screens as the game mode tells them. Kinds: 1 spotlight,
    2 splash (Who fell, By dunked them), 3 fell in alone, 4 no partner, 5 no partner but it counts."""
    log.pop('timeline')
    row = lambda w: gp(u.GameplayStatics.get_player_controller(w, 0).player_state, 'BallIndex')
    h, c = row(S), row(C)
    task = asyncio.ensure_future(listen())
    await until(lambda: 5 < lead() < 7.5, 20)
    for name, news in (('spot', (1, c, -1)), ('dunk', (2, h, c)), ('fell', (3, c, -1)), ('saved', (5, c, -1)), ('alone', (4, c, -1))):
        for w in (S, C):
            u.GameplayStatics.get_player_controller(w, 0).call_method('HP_News', news)
        await asyncio.sleep(0.35)
        for n, w in (('host', S), ('client', C)):
            log[name + '_' + n] = line(w)
        await snap(name)
        if name == 'dunk':
            await snap(name + '_host', S)
        await asyncio.sleep(1.9)
    task.cancel()
    return log
''',
    'full': r'''
async def hook():
    """A whole round by the stick alone: each player heads for a spotlight, or for the water when somebody else holds one."""
    log.pop('timeline')
    rng = random.Random(5)
    async def play(w, i):
        k = 0
        while gp(gs(S), 'Phase') == 1:
            try:
                k += 1
                await key(w, [rng.choice(['W', 'A', 'S', 'D'])] + ([rng.choice(['A', 'D'])] if k % 2 else []), rng.uniform(0.25, 0.7))
            except Exception:
                pass
            await asyncio.sleep(rng.uniform(0.1, 0.5))
    jobs = [asyncio.ensure_future(play(w, i)) for i, w in enumerate(worlds())] + [asyncio.ensure_future(listen())]
    t0 = time.monotonic()
    shots = {20: 'mid', 60: 'late'}
    while gp(gs(S), 'Phase') == 1 and time.monotonic() - t0 < 100:
        t = 75 - gsv('TimeLeft')
        for k in list(shots):
            if t >= k:
                await snap(shots.pop(k))
        await asyncio.sleep(0.2)
    for j in jobs:
        j.cancel()
    log['rounds'] = round(time.monotonic() - t0, 1), [huds(w) for w in worlds()]
    return log
''',
}
HOOK['brief'], HOOK['leave'] = pc.HOOK['brief'], pc.HOOK['leave']
HOOK['showdown'] = pc.HOOK['showdown'].replace("'MoleInOne', 'ShadeParade'", "'HeyPresto', 'ShadeParade'").replace('MoleInOne', 'HeyPresto').replace('Mole', 'Hey')
HOOK['board'] = pc.HOOK['board'].replace('Meltdown', 'HeyPresto')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('test', choices=list(HOOK))
    p.add_argument('--players', default='2')
    p.add_argument('--lag', default='0')
    p.add_argument('--shape', default='')
    p.add_argument('--back', type=float, default=620, help='the back edge is at 650, less the ball')
    p.add_argument('--tag', default='')
    a = p.parse_args()
    tag = a.tag + a.test + (a.players if a.players != '2' else '') + ('_lag' if a.lag != '0' else '') + ('_' + a.shape.replace(':', 'x') if a.shape else '')
    src = (HERE / 'party_shots.py').read_text('utf-8') + pc.COMMON + TOOLS + '\nBACK = %r\n' % a.back
    if a.shape:
        src += "\nSHAPE = %r\n" % ({'16:10': (1440, 900), '21:9': (1424, 610), 'small': (960, 540)}[a.shape],) + pc.HOOK['wide'].split('async def hook')[0]
    trip = a.test in ('showdown', 'board')
    if trip:
        src += polar.ENABLE.replace('PolarShuffle', 'HeyPresto')
    try:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / 'hook.py'
            f.write_text(src + HOOK[a.test], 'utf-8')
            sys.exit(subprocess.run([sys.executable, str(HERE.parents[1] / 'mp_test/hud_shots.py'), 'HeyPresto', '--tag', tag, '--at', '1', '--players', a.players, '--lag', a.lag, '--hook', str(f)]
                                    + (['--mode', 'showdown'] if trip else []) + (['--results'] if a.test == 'full' else [])).returncode)
    finally:
        if trip:
            polar.disable('HeyPresto')
