"""Checks of Sumo, Cookie Crumble, Hot Bomb and Zombie Tag on the HUD frame, on top of hud_shots.py and party_checks.py
(editor open, UE_MCP_URL set). Each takes about a minute:

    python Tools/hud/games/elim_checks.py play HotCookie [150]   every event once; a client's alerts, feed and meter on record
    python Tools/hud/games/elim_checks.py rounds Sumo [swap]     two rounds: knocked out, then rolled off alone (swap: the reverse)
    python Tools/hud/games/elim_checks.py last                   Sumo to LAST STAND! at normal speed
    python Tools/hud/games/elim_checks.py size ZombieTag 4 [16:10]   ball size in pixels at the widest spread, and each ball against the bar
    python Tools/hud/games/elim_checks.py last_zombie ZombieTag [150]  every horde zombie until the bar goes, then the results
    python Tools/hud/games/elim_checks.py leave ZombieTag        leave for the lobby in mid round
    python Tools/hud/games/elim_checks.py showdown               host menu: Sumo and Hot Bomb, then the lobby
    python Tools/hud/games/elim_checks.py board CookieCrumble    host menu: the board, one of these games, and back
"""
import os, subprocess, sys, tempfile
from pathlib import Path
import party_checks as pc

HERE = Path(__file__).resolve().parent
COMMON = r'''
FR = []
def frame(w=None):                                             # after travel the last map's frame can still be in memory
    return next((x for x in u.WidgetLibrary.get_all_widgets_of_class(w or C, u.UserWidget, False) if gp(x, 'SeenPhase') != 'ERR' and gp(x, 'PlacePill') != 'ERR' and x.is_in_viewport()), None)
async def rec():
    """Every frame on the client: time, meter shown, its value, alert, status, feed, watching, frame phase."""
    t0 = time.monotonic()
    while worlds():
        try:
            f, s = frame(C), state(C)
            FR.append((round(time.monotonic() - t0, 2), bool(s.get('MeterPill')), round(gp(gp(f, 'Meter'), 'Percent'), 3), s.get('AlertText', ''),
                       s.get('StatusText', '') if s.get('ZoneStatus') else '', tuple(s['feed']), bool(s.get('ZoneSpectate')), s.get('PlaceText') if s.get('PlacePill') else ''))
        except Exception:
            pass
        await asyncio.sleep(0)
def dig():
    out = {'samples': len(FR), 'longest_gap': round(max([b[0] - a[0] for a, b in zip(FR, FR[1:])] or [0]), 2)}
    for name, i in (('alerts', 3), ('status', 4), ('feed', 5), ('watching', 6), ('meter', 1), ('place', 7)):
        runs = []
        for s in FR:
            if runs and runs[-1][0] == s[i]: runs[-1][2] = s[0]
            else: runs.append([s[i], s[0], s[0]])
        out[name] = [(r[0], r[1], round(r[2] - r[1], 2)) for r in runs if r[0]]
    out['meter_back'] = [(a[0], a[2], b[2]) for a, b in zip(FR, FR[1:]) if a[1] and b[1] and b[2] < a[2] - .003 ][:12]
    return out
def name(i): return gs(S).call_method('BallName', (gp(pcs()[i].get_editor_property('player_state'), 'BallIndex'),))
def ball(i): return pcs()[i].get_controlled_pawn()
def al(word): return lambda: word in state()['AlertText'] and state()
def fd(word): return lambda: any(word in x for x in state()['feed'])
async def shoot(nm, fn, secs=6, w=None):
    ok = await until(fn, secs); await asyncio.sleep(.12); await snap(nm, w); log[nm] = ok
def clear():
    for a in u.GameplayStatics.get_all_actors_of_class(S, u.Character):
        if gp(a, 'bBot') is True: a.destroy_actor()
async def quiet(secs=5): return await until(lambda: state()['AlertText'] == '', secs)

async def do_Sumo():
    for _ in range(3): ball(1).call_method('ModifyLaunch', (ball(0), V(1, 0, 0)))
    ball(1).call_method('TellSmash', (ball(0),)); await shoot('smash', al('SMASH')); await quiet()
    ball(2).call_method('ModifyLaunch', (ball(1), V(1, 0, 0))); out(2); await shoot('you_ko', al('YOU KNOCKED')); await quiet()
    await shoot('ring', al('OUTER RING'), 26); await asyncio.sleep(5)
    ball(1).call_method('ModifyLaunch', (ball(0), V(1, 0, 0))); out(1); await shoot('ko_by', al('KNOCKED OUT BY')); await asyncio.sleep(2.5); await snap('watching')
async def do_CookieCrumble():
    out(2); await shoot('other_out', fd('IS OUT')); gm().call_method('SuddenDeath', ()); await shoot('sudden', al('SUDDEN')); await quiet()
    out(1); await shoot('me_out', al("YOU'RE OUT")); await asyncio.sleep(2.5); await snap('watching')
async def do_HotCookie():
    G = gm(); G.call_method('SetHot', (ball(1),)); await shoot('pass_it', al('PASS THE BOMB')); G.call_method('SetHot', (ball(2),)); await quiet()
    G.call_method('PlayerFell', (ball(1),)); await shoot('washed', al('WASHED UP')); await quiet(); G.call_method('PlayerFell', (ball(2),)); await shoot('other_washed', fd('WASHED UP'))
    if gp(gs(S), 'Phase') == 1: G.call_method('Explode', ()); await shoot('other_blew', fd('BLEW UP'))
    await asyncio.sleep(1); G.call_method('SetHot', (ball(1),)); await until(al('PASS THE BOMB'), 4); await asyncio.sleep(.6); G.call_method('Explode', ()); await shoot('me_out', al("YOU'RE OUT")); await asyncio.sleep(2.5); await snap('watching')
async def do_ZombieTag():
    G = gm(); clear(); G.call_method('Infect', (ball(2),)); await shoot('other_bitten', fd('WAS INFECTED')); 
    await shoot('multiply', al('MORE ZOMBIES'), 32); clear(); await quiet(); G.call_method('Infect', (ball(1),)); await shoot('bitten', al('ZOMBIE')); await asyncio.sleep(2.6); await snap('zombie')
'''
HOOK = {
    'play': r'''
async def hook():
    log.pop('timeline', None); log['names'] = [str(name(i)) for i in range(N)]
    task = asyncio.ensure_future(rec())
    try: await globals()['do_' + GAME]()
    except Exception: log['stopped'] = traceback.format_exc()[-600:]
    task.cancel(); log['digest'] = dig()
    return log
''',
    'rounds': r'''
async def hook():
    log.pop('timeline', None); log['names'] = [str(name(i)) for i in range(N)]
    task = asyncio.ensure_future(rec())
    for r, pushed in ((1, not SWAP), (2, SWAP)):
        FR.append((round(FR[-1][0] if FR else 0, 2), False, 0, '== ROUND %d %s' % (r, 'knocked' if pushed else 'alone'), '', (), False, ''))
        await asyncio.sleep(1.5)
        if pushed: ball(1).call_method('ModifyLaunch', (ball(0), V(1, 0, 0)))
        out(1); await until(lambda: state()['AlertText'] != '', 4); await asyncio.sleep(.2); await snap('r%d_%s' % (r + 2 * SWAP, 'knocked' if pushed else 'alone')); await asyncio.sleep(2.2)
        if r == 2: break
        G = gm(); G.call_method('FinishMinigame'); await until(lambda: gp(gs(C), 'Phase') == 2, 8); await asyncio.sleep(1)
        t = asyncio.ensure_future(dice(lambda: gsv('Phase') == 1)); await until(lambda: gsv('Phase') == 0 and all(ball(i) for i in range(N)), 30); t.cancel(); await asyncio.sleep(1)
        if gsv('LobbyOpen'): G.call_method('StartMatch')
        await asyncio.sleep(1)
        if gsv('Phase') != 1: G.call_method('StartRound')
        log['next%d' % r] = await until(lambda: gp(gs(C), 'Phase') == 1 and ball(1), 12)
    task.cancel(); log['digest'] = dig()
    return log
''',
    'last': r'''
async def hook():
    log.pop('timeline', None); task = asyncio.ensure_future(rec())
    for i in range(2):                                         # stand on the red dot in the middle
        c = gp(gs(S), 'ArenaCentre'); put(ball(i), u.Vector(c.x + 60 * (2 * i - 1), c.y, ball(i).get_actor_location().z))
    await shoot('last_stand', al('LAST STAND'), 68); await asyncio.sleep(5); await snap('after_last'); task.cancel(); log['digest'] = dig()
    return log
''',
    'size': pc.HOOK['wide'][:pc.HOOK['wide'].index('async def hook')] + r'''
def ballpx(b):                                                  # centre x, y, radius on the client's screen
    c = u.GameplayStatics.get_player_controller(C, 0); r = 25.0
    up = c.player_camera_manager.get_camera_rotation().get_up_vector() if hasattr(u.Rotator, 'get_up_vector') else u.MathLibrary.get_up_vector(c.player_camera_manager.get_camera_rotation())
    l = b.get_actor_location(); p = c.project_world_location_to_screen(l); q = c.project_world_location_to_screen(l + up * r)
    return (round(p.x, 1), round(p.y, 1), round(math.hypot(p.x - q.x, p.y - q.y), 2))
async def hook():
    log.pop('timeline', None); clear(); v = u.WidgetLayoutLibrary.get_viewport_size(C); k = 1080.0 / v.y
    H, c = gp(gs(S), 'PlotHalf') - 35, gp(gs(S), 'ArenaCentre'); log['window'], log['PlotHalf'] = (v.x, v.y), H + 35
    ways = {'ends': [(H, 0), (-H, 0)], 'sides': [(0, H), (0, -H)], 'corners': [(H, H), (-H, -H)]} if N == 2 else {'corners': [(H, H), (H, -H), (-H, H), (-H, -H)], 'cross': [(H, 0), (0, H), (-H, 0), (0, -H)]}
    for nm, spots in ways.items():
        t0 = time.monotonic()
        while time.monotonic() - t0 < 5.5:                       # held there while the camera eases out
            for i, (x, y) in enumerate(spots): put(ball(i), u.Vector(c.x + x, c.y + y, ball(i).get_actor_location().z))
            clear(); await asyncio.sleep(.25)
        px = {n: ballpx(b) for n, b in ((str(gs(C).call_method('BallName', (gp(b, 'ColorIndex'),))), b) for b in u.GameplayStatics.get_all_actors_of_class(C, u.Character) if gp(b, 'bBot') is False)}
        log[nm] = {'diameter_at_1080': {a: round(p[2] * 2 * k, 1) for a, p in px.items()}, 'top_edge_at_1080': {a: round((p[1] - p[2]) * k) for a, p in px.items()}, 'at': {a: (round(p[0] / v.x, 3), round(p[1] / v.y, 3)) for a, p in px.items()}}
        await snap(nm)
    return log
''',
    'last_zombie': r'''
async def hook():
    log.pop('timeline', None); task = asyncio.ensure_future(rec()); clear()
    for i in range(1, 4):                                       # 30, 60 and 90 s of a 120 s round; the client's clock is let settle after each slomo
        u.SystemLibrary.execute_console_command(S, 'slomo 1' if LAG else 'slomo 3'); await until(lambda: gsv('HordeAt') and gs(S).get_server_world_time_seconds() > gsv('HordeAt') - 5, 45 if LAG else 20)
        u.SystemLibrary.execute_console_command(S, 'slomo 1')
        await until(lambda: alert('MORE ZOMBIES'), 12); await asyncio.sleep(.3)
        log['rise%d' % i] = (gsv('TimeLeft'), state()['AlertText'], bool(state().get('MeterPill'))); await snap('rise%d' % i); clear()
    await asyncio.sleep(2.2); await snap('no_bar'); log['bar_after_last'] = bool(state().get('MeterPill'))
    gm().call_method('Infect', (ball(1),)); await shoot('bitten_end', al('SURVIVES'), 5)
    log['over'] = await until(lambda: gp(gs(C), 'Phase') == 2, 8); await asyncio.sleep(2.5); await snap('results')
    task.cancel(); log['digest'] = dig(); return log
''',
    'leave': pc.HOOK['leave'],
    'showdown': pc.HOOK['showdown'].replace('MoleInOne', 'Sumo').replace("'ShadeParade'", "'HotCookie'").replace("'Mole' in first", "'Sumo' in first"),
    'board': pc.HOOK['board'].replace("from_lobby(3, 'Meltdown')", "from_lobby(JAR, GAME)").replace("onto('Meltdown')", 'onto(GAMEMAP)')
        .replace("await end_round('board_game_results')", "await end_round('board_game_results'); await asyncio.sleep(2.5); await snap('board_results_late'); log['phase'] = gsv('Phase')")}


def main():
    test = sys.argv[1]
    game = sys.argv[2] if len(sys.argv) > 2 else 'Sumo'
    lag = sys.argv[3] if len(sys.argv) > 3 else ''
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'hook.py'
        head = '\nSWAP = %d' % (lag == 'swap') + '\nJAR, GAMEMAP = 4, %r\n' % {'CookieCrumble': 'Cookie', 'HotCookie': 'Hot', 'Sumo': 'Sumo'}.get(game, game)
        shape = {'16:10': (1440, 900), '21:9': (1424, 610)}.get(sys.argv[4] if len(sys.argv) > 4 else '', (1424, 801))
        head += 'SHAPE = %r\n' % (shape,)
        if test == 'size':
            players, lag = lag or '2', ''
        p.write_text((HERE / 'party_shots.py').read_text('utf-8') + head + pc.COMMON + COMMON + HOOK[test], 'utf-8')
        n = {'play': '4', 'rounds': '3', 'size': test == 'size' and players}.get(test, '2')
        cmd = [sys.executable, str(HERE.parents[1] / 'mp_test/hud_shots.py'), game, '--tag', 'e_' + test + lag + (players + (sys.argv[4].replace(':', 'x') if len(sys.argv) > 4 else '') if test == 'size' else '') + os.environ.get('SHOT_TAG', ''), '--at', '1', '--hook', str(p), '--players', n]
        cmd += ['--lag', lag] if lag.isdigit() else []
        cmd += ['--results'] if test == 'play' and not lag else []
        cmd += ['--mode', 'showdown'] if test in ('showdown', 'board') else []
        sys.exit(subprocess.run(cmd).returncode)


if __name__ == '__main__':
    main()
