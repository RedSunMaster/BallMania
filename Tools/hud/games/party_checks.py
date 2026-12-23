"""Checks of the six party games on the HUD frame, on top of hud_shots.py and party_shots.py (editor open, UE_MCP_URL set):

    python Tools/hud/games/party_checks.py lag MoleInOne        150 ms: samples a client's bar, alerts and event flag every frame
    python Tools/hud/games/party_checks.py timing ShadeParade 150   (or UpAndAway; lag in ms) how full the bar is when the event reaches the client
    python Tools/hud/games/party_checks.py pays ShadeParade     a real pay to each player: which +N each machine shows
    python Tools/hud/games/party_checks.py full Meltdown        the round runs out by itself
    python Tools/hud/games/party_checks.py brief UpAndAway 2    the briefing with this many players, then Ready and the host's start
    python Tools/hud/games/party_checks.py leave LightningRod   leave for the lobby in mid round, then read the log
    python Tools/hud/games/party_checks.py wide HighAndDry 16:10    (or 21:9) captures with long alerts, to measure for overlaps
    python Tools/hud/games/party_checks.py showdown             Mole in One, then Shade Parade, then the lobby
    python Tools/hud/games/party_checks.py board                Cookie Grab board, Meltdown, and back
"""
import os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = r'''
async def watch_all():
    """Every frame on the client: seconds, its clock, bar shown, bar value, alert, status, the game's own event."""
    t0, seen = time.monotonic(), []
    log['frames'] = seen
    while worlds():
        try:
            f, s = frame(C), state(C)
            on = {'MoleInOne': lambda: gp(gs(C), 'bGold'), 'ShadeParade': lambda: gp(gs(C), 'bBullseyeOnly'),
                  'UpAndAway': lambda: gp(mypawn(C), 'bInFlight')}.get(GAME, lambda: False)()
            seen.append((round(time.monotonic() - t0, 3), bool(s.get('MeterPill')), round(gp(gp(f, 'Meter'), 'Percent'), 3),
                         s.get('AlertText', '') , s.get('StatusText', '') if s.get('ZoneStatus') else '', bool(on)))
        except Exception:
            pass
        await asyncio.sleep(0)


def digest(seen):
    out = {'samples': len(seen), 'longest_gap': round(max([b[0] - a[0] for a, b in zip(seen, seen[1:])] or [0]), 2)}
    for name, i in (('bar', 1), ('alert', 3), ('status', 4), ('event', 5)):
        runs = []
        for s in seen:
            if runs and runs[-1][0] == s[i]:
                runs[-1][2] = s[0]
            else:
                runs.append([s[i], s[0], s[0]])
        out[name] = [(r[0], r[1], round(r[2] - r[1], 2)) for r in runs if r[0]]
    out['full_at'] = [b[0] for a, b in zip(seen, seen[1:]) if a[1] and a[2] < 0.995 <= b[2]]
    out['peak_before_drop'] = [(a[0], a[2]) for a, b in zip(seen, seen[1:]) if a[1] and a[2] > 0.5 and (b[2] < a[2] - 0.2 or not b[1])]
    out['bar_steps_back'] = sum(1 for a, b in zip(seen, seen[1:]) if a[1] and b[1] and a[2] - 0.2 < b[2] < a[2] - 0.004)
    return out


def huds(w):
    return sorted(x.get_class().get_name() for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False)
                  if x.get_class().get_name().startswith(('WBP_HudFrame', 'WBP_ScoreHUD', 'WBP_MinigameHUD', 'WBP_BoardHUD')) and x.is_in_viewport())


async def onto(part):
    global S, C, OTHERS
    ok = await until(lambda: len(worlds()) == N and all(part in w.get_name() for w in worlds()) and all(mypawn(w) or 'Board_' in w.get_name() for w in worlds()), 40)
    S = srv()
    _w = [w for w in worlds() if w != S]
    C, OTHERS = _w[0], _w[1:]
    return ok


async def from_lobby(mode, *games):
    """Back to the lobby, then the host's own menu: the mode, these games alone, start (nothing saved)."""
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Lobby/Lobby')
    log['lobby_first'] = await onto('Lobby')
    await asyncio.sleep(3)
    log['lobby_first_huds'] = [huds(w) for w in worlds()]
    pc, gi = u.GameplayStatics.get_player_controller(S, 0), u.GameplayStatics.get_game_instance(S)
    pc.call_method('ToggleHostMenu')
    menu = gp(pc, 'HostMenu')
    for call_, arg in (('ChooseMode', (mode,)), ('EnterRules', ()), ('OpenShelf', ())):
        menu.call_method(call_, arg)
    for i, game in enumerate(list(gp(menu, 'FilteredGames'))):
        if i and i % 2 == 0:
            menu.call_method('CyclePage', (1,))
        if game.get_name()[6:] not in games:
            menu.call_method('PickGame', (3 * (i % 2),))
    pool = [g.get_name()[6:] for g in gp(gi, 'All') if g not in gp(gi, 'Excluded')]
    assert sorted(pool) == sorted(games), pool
    pc.call_method('ToggleHostMenu')
    gm().call_method('StartMatch')


async def play_on(name, secs=4):
    await asyncio.sleep(2)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1.5)
    if gsv('Phase') != 1:
        gm().call_method('StartRound')
    ok = await until(lambda: gp(gs(C), 'Phase') == 1, 15)
    await asyncio.sleep(secs)
    await snap(name)
    log[name] = (ok, gsv('MatchType'), [huds(w) for w in worlds()], state())


async def end_round(name):
    for c in gm().get_components_by_class(u.ActorComponent):     # different scores: no dice
        if 'BP_MGModule_Score' in c.get_class().get_name():
            for i, pc in enumerate(pcs()):
                c.call_method('AddScore', (pc, 100 * (i + 1)))
    gm().call_method('FinishMinigame')
    await until(lambda: gp(gs(C), 'Phase') == 2, 10)
    await asyncio.sleep(2)
    await snap(name)
    log[name] = [gp(p, 'MatchPoints') for p in gs().get_editor_property('player_array')]


async def dice(stop):
    for _ in range(300):
        try:
            if stop():
                return True
            for x in worlds():
                kick(x, ['SpaceBar'], 0.1)
        except Exception:
            pass
        await asyncio.sleep(0.4)
'''
HOOK = {
    'pays': r'''
def pops(w):                                                    # the world pops on one machine: words, and where they point
    out = []
    for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False):
        if x.get_class().get_name() in ('WBP_WorldPop_C', 'WBP_MO_SinkPop_C'):
            out.append((str(gp(x, 'PopText').get_text()) if gp(x, 'PopText') != 'ERR' else '?', r1(gp(x, 'WorldAt'))))
    return out
async def hook():                                               # Shade Parade: a real pay to each ball in turn, 25 m apart
    log.pop('timeline')
    for who, name in ((mine(C), 'client_paid'), (mine(S), 'host_paid')):
        own = next(w for w in worlds() if gp(gp(mypawn(w), 'player_state'), 'BallIndex') == gp(gp(who, 'player_state'), 'BallIndex'))
        t, first, score = time.monotonic(), True, lambda: gp(gp(who, 'player_state'), 'Points')
        was = score()
        while time.monotonic() - t < 12 and score() <= was:
            c = gs(S).call_method('ShadeCentre', (3, now() - gp(gs(S), 'RoundStartTime')))
            if first:
                put(who, V(c.x, c.y, 2027)); who.call_method('ResetTrail'); first = False
            mypawn(own).set_actor_location(V(c.x, c.y, 2027), False, True)
            await asyncio.sleep(0.012)
        await asyncio.sleep(0.2)
        log[name] = dict(points=(was, pts(S)), client_pops=pops(C), host_pops=pops(S), client_ball=r1(mypawn(C).get_actor_location()),
                         host_ball=r1(mypawn(S).get_actor_location()), frame_value=[(str(gp(frame(w), 'ValueText').get_text()), 'ValueText' in state(w)) for w in (C, S)])
        await snap(name + '_client', C)
        await snap(name + '_host', S)
        put(who, V(2400, -2400, 2027))                          # out of every shadow
        await asyncio.sleep(2.5)
    return log
''',
    'timing': r'''
def carts(w):
    return sorted([a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'UA_Basket' in a.get_class().get_name() and gp(a, 'Seats')],
                  key=lambda a: gp(a, 'LiftAt'))
async def hook():
    log.pop('timeline')
    if GAME == 'UpAndAway':
        first = carts(C)[0]
        fire = lambda: gp(first, 'bLifted')
    else:
        fire = lambda: gp(gs(C), 'bBullseyeOnly')
    t0, last, gap, was = time.monotonic(), time.monotonic(), 0, []
    while time.monotonic() - t0 < 80 and not fire():
        n = time.monotonic()
        gap, last = max(gap, n - last), n
        was.append((round(n - t0, 3), round(gp(gp(frame(C), 'Meter'), 'Percent'), 4), (state(C) or {}).get('AlertText', '')))
        await asyncio.sleep(0)
    log['at_event'] = (round(time.monotonic() - t0, 3), round(gp(gp(frame(C), 'Meter'), 'Percent'), 4))
    log['just_before'], log['longest_gap'] = was[-3:], round(gap, 3)
    log['bar_first_full'] = next((x[0] for x in was if x[1] >= 0.999), None)
    log['blinks'] = [(a, b) for a, b, c in zip(was, was[1:], was[2:]) if a[2] and not b[2] and c[2]]
    return log
''',
    'lag': r'''
_snap = snap
async def snap(name, w=None):                                   # a capture holds the game up: few of them here
    if name.startswith(('0_', '9_')):
        return await _snap(name, w)
async def hook():
    task = asyncio.ensure_future(watch_all())
    try:
        await globals()['run_' + GAME]()
    except Exception:
        log['stopped'] = traceback.format_exc()[-600:]
    task.cancel()
    log['digest'] = digest(log.pop('frames'))
    log.pop('timeline')
    return log
''',
    'full': r'''
async def hook():
    task = asyncio.ensure_future(watch_all() if GAME == 'UpAndAway' else watch())
    t0 = time.monotonic()
    log['tower'] = 'not this game'
    if GAME == 'HighAndDry':
        log['tower'] = await until(lambda: alert('TOWER OPEN'), 120)
        await snap('tower_open')
    log['ran_out'] = await until(lambda: gp(gs(C), 'Phase') == 2, 170)
    log['seconds'] = round(time.monotonic() - t0, 1)
    task.cancel()
    if 'frames' in log:
        log['digest'] = digest(log.pop('frames'))
    return log
''',
    'brief': r'''
_start = start_pie
async def start_pie(*a, **k):
    ok = await _start(*a, **k)
    if MODE != 'showdown':                                      # from the lobby: once there, by hook()
        await look()
    return ok
async def look():                                               # the briefing as everybody first sees it, then R and the host's start
    global S, C
    await asyncio.sleep(2)
    S = srv()
    rest = [w for w in worlds() if w != S]
    C = rest[0] if rest else S

    def foot(w):
        b = next((x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if x.get_class().get_name() == 'WBP_Briefing_C'), None)
        shown = lambda n: gp(b, n).get_visibility() != u.SlateVisibility.COLLAPSED
        return b and dict(text=str(gp(b, 'ReadyCountText').get_text()), covers=shown('Whole'), ready=shown('ReadyPill'), host=shown('HostLine'), wait=shown('WaitText'))
    log['arrive'] = [foot(w) for w in worlds()]
    await snap('client', C)
    await snap('host', S)
    for w in worlds():
        await key(w, ['R'], 0.1)
    await asyncio.sleep(0.6)
    log['after_R'] = [foot(w) for w in worlds()], [gp(p, 'bReady') for p in gs(S).get_editor_property('player_array')], gsv('LobbyOpen')
    await key(S, ['Enter'], 1.2)
    await asyncio.sleep(0.5)
    log['after_start'] = [foot(w) for w in worlds()], gsv('LobbyOpen'), gsv('Phase'), gsv('Countdown')
    await snap('after_start', C)
    res['brief'] = dict(log)
async def hook():
    return ''
''',
    'joins': r'''
_start = start_pie
async def start_pie(*a, **k):                                   # Up and Away's briefing while a client leaves and rejoins, ready check on, then off
    global S, C
    st = u.get_default_object(u.LevelEditorPlaySettings)         # three big windows don't fit on the graphics card
    st.set_editor_property('client_window_width', 960)
    st.set_editor_property('client_window_height', 540)
    ok = await _start(*a, **k)
    await asyncio.sleep(2)
    S = srv()
    C, L = [w for w in worlds() if w != S]
    gi = u.GameplayStatics.get_game_instance(S)
    count = lambda: len(gs(S).get_editor_property('player_array'))
    ready = lambda: [gp(p, 'bReady') for p in gs(S).get_editor_property('player_array')]

    def foot(w):
        b = next(x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if x.get_class().get_name() == 'WBP_Briefing_C')
        shown = lambda n: gp(b, n).get_visibility() != u.SlateVisibility.COLLAPSED
        line = lambda n: str(gp(gp(b, n), 'Line'))
        return [str(gp(b, 'ReadyCountText').get_text()), line('ReadyLine') if shown('ReadyPill') else '-', line('HostLine') if shown('HostLine') else '-', str(gp(b, 'WaitText').get_text()) if shown('WaitText') else '-']

    async def look(name, press=True):
        await asyncio.sleep(1.2)
        res[name] = dict(host=foot(S), client=foot(C))
        await snap(name + '_host', S)
        await snap(name + '_client', C)
        if press:
            a = ready()
            await key(C, ['R'], 0.1)
            await asyncio.sleep(0.5)
            res[name]['R'] = [a, ready(), 'own copy', gp(gp(mypawn(C), 'player_state'), 'bReady')]
            if ready() != a:
                await key(C, ['R'], 0.1)

    async def leave():
        u.SystemLibrary.execute_console_command(L, 'disconnect')
        return await until(lambda: count() == 2, 10)

    # this editor's own session: 17777 is whichever editor played first, so a fixed port can join somebody else's game
    with open(LOG, encoding='utf-8', errors='replace') as f:
        f.seek(LOG0)
        port = re.findall(r'IpNetDriver listening on port (\d+)', f.read())[-1]
    res['port'] = port

    async def join():
        nonlocal L
        L = [w for w in worlds() if w not in (S, C)][0]
        u.SystemLibrary.execute_console_command(L, 'open 127.0.0.1:' + port)
        r = await until(lambda: count() == 3, 20)
        await asyncio.sleep(2)
        L = [w for w in worlds() if w not in (S, C)][0]
        return r
    for tag, secs in (('on', 90), ('off', 0)):
        if not secs:
            gm().call_method('CheckAutoStart')                  # copies ReadySeconds (0 here) to the game state; the dev hold skips this, so it starts as on
        await asyncio.sleep(0.5)
        res['check_' + tag] = gp(gi, 'ReadySeconds'), gsv('bReadyCheck'), gsv('ReadyLeft')
        if tag == 'on':
            res['left'] = await leave()
        await look('joins_%s_2' % tag)
        res['joined_' + tag] = await join()
        await look('joins_%s_3' % tag, tag == 'on')
        res['left_' + tag] = await leave()
        await look('joins_%s_2b' % tag, False)
    t = time.monotonic()
    await key(S, ['Enter'], 1.2)
    res['to_lobby'] = await until(lambda: 'Lobby' in srv().get_name(), 8), round(time.monotonic() - t, 1)
    raise Exception('done')
''',
    'lobbybrief': r'''
async def hook():                                               # the same screen, reached from the lobby (a map change, not PIE's own map)
    log.pop('timeline')
    u.SystemLibrary.execute_console_command(srv(), 'servertravel ' + _map)
    await asyncio.sleep(1)
    log['there'] = await onto(_name)
    await asyncio.sleep(2)
    b = next(x for x in u.WidgetLibrary.get_all_widgets_of_class(C, u.UserWidget, False) if x.get_class().get_name() == 'WBP_Briefing_C')
    log['art'], log['tint'] = str(gp(gp(b, 'ClipImage'), 'Brush').get_editor_property('ResourceObject')), str(gp(gp(b, 'ClipImage'), 'ColorAndOpacity').to_tuple())
    await snap('client', C)
    return log
''',
    'pop': r'''
async def hook():                                               # Mole in One's pops thrown up right under an alert
    log.pop('timeline')
    cam = u.GameplayStatics.get_player_camera_manager(C, 0)
    a, r = cam.get_camera_location(), cam.get_camera_rotation()
    f, up = u.MathLibrary.get_forward_vector(r), u.MathLibrary.get_up_vector(r)
    p = a + f * 1500.0 + up * 430.0
    him = next(c for c in chars(C, 'MO_Ball') if c != mypawn(C))
    for name, shots in (('one', [('+8', 130.0, 1.6)]), ('two', [('+8', 130.0, 1.6), ('+3 LONG SHOT!', 230.0, 0.8)])):
        call(C, 'PushAlert', 'HAT STOLEN!', u.LinearColor(1, .22, .02, 1), 5, 2.5)
        await asyncio.sleep(0.4)
        for msg, lift, size in shots:
            him.call_method('WorldPop', (msg, u.LinearColor(0, .35, .5, 1), None, None, p, p, lift, 0.0, size, 1.6))
        await asyncio.sleep(0.03)
        await snap(name + '_start')
        await asyncio.sleep(0.4)
        await snap(name)
        log[name] = [(round(gp(x, 'PopX')), round(gp(x, 'PopY'))) for x in u.WidgetLibrary.get_all_widgets_of_class(C, u.UserWidget, False) if x.get_class().get_name() == 'WBP_MO_SinkPop_C']
        await asyncio.sleep(2.2)
    return log
''',
    'signs': r'''
async def hook():                                               # Mole in One: look straight at each cup in turn with an alert up
    log.pop('timeline')
    pc = mypawn(C).get_controller()
    for i, m in enumerate(u.GameplayStatics.get_all_actors_of_class(C, u.Actor)):
        if m.get_class().get_name() != 'BP_MO_Mole_C':
            continue
        aim = u.MathLibrary.find_look_at_rotation(mypawn(C).get_actor_location(), m.get_actor_location())
        pc.set_control_rotation(u.Rotator(pitch=pc.get_control_rotation().pitch, yaw=aim.yaw, roll=0))
        call(C, 'PushAlert', 'HAT STOLEN!', u.LinearColor(1, .22, .02, 1), 5, 2.0)
        await asyncio.sleep(0.7)
        hud = [x for x in u.WidgetLibrary.get_all_widgets_of_class(C, u.UserWidget, False) if x.get_class().get_name() == 'WBP_MO_HUD_C']
        n = 'cup%d' % gp(m, 'SlotId')
        log[n] = [[round(v) for v in gp(gp(h, 'Sign%d' % gp(m, 'SlotId')), 'RenderTransform').translation.to_tuple()] for h in hud]
        await snap(n)
        await asyncio.sleep(1.6)
    return log
''',
    'notice': r'''
async def hook():                                               # Shade Parade: the host's own ball paid, seen on both screens
    log.pop('timeline')
    mine(S).call_method('SendNotice', (6, True))
    seen = {'host': [], 'client': []}
    for _ in range(12):
        await asyncio.sleep(0.1)
        for k, w in (('host', S), ('client', C)):
            for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False):
                if x.get_class().get_name() == 'WBP_WorldPop_C' and x.get_name() not in seen[k]:
                    seen[k].append(x.get_name())
        if _ == 3:
            await snap('host', S)
            await snap('client', C)
    log['world_pops'] = seen
    return log
''',
    'leave': r'''
async def hook():
    log.pop('timeline')
    await asyncio.sleep(2)
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Lobby/Lobby')
    log['to_lobby'] = await onto('Lobby')
    await asyncio.sleep(4)
    log['lobby_huds'] = [huds(w) for w in worlds()]
    return log
''',
    'wide': r'''
_start = start_pie
async def start_pie(*a, **k):
    st = u.get_default_object(u.LevelEditorPlaySettings)
    st.set_editor_property('client_window_width', SHAPE[0])
    st.set_editor_property('client_window_height', SHAPE[1])
    return await _start(*a, **k)
async def hook():
    log['held'] = await until(lambda: alert('GET UP HIGH'), 20)
    await snap('get_up_high')
    for i, words in enumerate(('TO THE TOWER  3', 'YOU GOT THE HAT!')):
        call(C, 'SetHeldAlert', '', u.LinearColor(1, 1, 1, 1))
        call(C, 'PushAlert', words, u.LinearColor(1, .6, .02, 1), 9, 2.0)
        call(C, 'PushFeed', 'PLAYER LONGNAME GOT SWEPT', u.LinearColor(1, 1, 1, 1)) if i else None
        await asyncio.sleep(0.6)
        await snap('long%d' % i)
    log.pop('timeline')
    return log
''',
    'showdown': r'''
async def hook():
    log.pop('timeline')
    await from_lobby(1, 'MoleInOne', 'ShadeParade')
    log['to_game1'] = await until(lambda: 'Lobby' not in srv().get_name() and 'Transition' not in srv().get_name(), 30) and await onto(srv().get_name())
    first = srv().get_name()
    await play_on('game1')
    log['game1_map'] = first
    await end_round('game1_results')
    task = asyncio.ensure_future(dice(lambda: srv().get_name() not in (first, 'Transition')))
    log['to_game2'] = await onto('ShadeParade' if 'Mole' in first else 'MoleInOne')
    task.cancel()
    await play_on('game2')
    await end_round('game2_results')
    await asyncio.sleep(3)
    await snap('champion')
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Lobby/Lobby')
    log['to_lobby'] = await onto('Lobby')
    await asyncio.sleep(3)
    log['lobby_huds'] = [huds(w) for w in worlds()]
    await snap('lobby')
    return log
''',
    'board': r'''
async def hook():
    log.pop('timeline')
    await from_lobby(3, 'Meltdown')
    log['to_board'] = await onto('Board_')
    await roll_for_order()
    log['board_huds'] = [huds(w) for w in worlds()]
    gm().call_method('ClearTurnTimers')
    gm().call_method('EndBoardRound')
    log['to_game'] = await onto('Meltdown')
    await play_on('board_game')
    await end_round('board_game_results')
    task = asyncio.ensure_future(dice(lambda: 'Board_' in srv().get_name()))
    log['back'] = await onto('Board_')
    task.cancel()
    await asyncio.sleep(5)
    log['back_huds'] = [huds(w) for w in worlds()]
    log['round'] = gsv('BoardRound')
    await snap('board_back')
    return log
'''}


def main():
    test = sys.argv[1]
    game = sys.argv[2] if len(sys.argv) > 2 else {'showdown': 'MoleInOne', 'board': 'Meltdown'}[test]
    shape = {'16:10': (1440, 900), '21:9': (1424, 610)}.get(sys.argv[3] if len(sys.argv) > 3 else '', (1440, 900))
    tag = test + (sys.argv[3].replace(':', 'x') if len(sys.argv) > 3 else '')
    lag = sys.argv[3] if test == 'timing' else '150'
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'hook.py'
        p.write_text((HERE / 'party_shots.py').read_text('utf-8') + '\nSHAPE = %r\n' % (shape,) + COMMON + HOOK[test], 'utf-8')
        cmd = [sys.executable, str(HERE.parents[1] / 'mp_test/hud_shots.py'), game, '--tag', tag, '--at', '1', '--hook', str(p),
               '--players', sys.argv[3] if test == 'brief' else '3' if game == 'UpAndAway' else '2']
        cmd += {'lag': ['--lag', lag], 'timing': ['--lag', lag], 'full': ['--results'], 'showdown': ['--mode', 'showdown'], 'board': ['--mode', 'showdown'], 'lobbybrief': ['--mode', 'showdown']}.get(test, [])
        sys.exit(subprocess.run(cmd).returncode)


if __name__ == '__main__':
    main()
