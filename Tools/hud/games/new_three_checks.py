"""Checks of Button It, Red Rag Rodeo and Gate Crashers on the HUD frame (Zombie Tag's trips too), on top of elim_checks.py.
Editor open and not playing, UE_MCP_URL set. Saves nothing: the games are switched on in memory for a trip, then off again.

    python Tools/hud/games/new_three_checks.py play ButtonIt [150]          briefing, Ready, the host's start, the real countdown, every event, results
    python Tools/hud/games/new_three_checks.py rags RedRagRodeo            can a held rag be taken by rolling over its old spot? (23 December 2026: yes)
    python Tools/hud/games/new_three_checks.py leave GateCrashers [moment]  to the lobby in mid round (early, or busy: something of the game's under way)
    python Tools/hud/games/new_three_checks.py quit GateCrashers           three players, one pulls out in mid round, the round ends for the rest
    python Tools/hud/games/new_three_checks.py showdown ButtonIt RedRagRodeo
    python Tools/hud/games/new_three_checks.py board ZombieTag

`play` keeps, for host and client, every run of an alert, status, feed line and meter with its start and length in seconds.
A play run lasts as long as the round needs (Gate Crashers' last gate is at 59 s): slomo would skew a lagging client's clock."""
import os, subprocess, sys, tempfile
from pathlib import Path
import elim_checks as ec, party_checks as pc

HERE = Path(__file__).resolve().parent
THREE = ('ButtonIt', 'RedRagRodeo', 'GateCrashers')
COMMON = r'''
REC, STARTED, SAMPLE = {}, [], {}
def full(w):
    s = state(w) or {}
    f = frame(w)
    return (s.get('AlertText', ''), s.get('StatusText', '') if s.get('ZoneStatus') else '', tuple(s.get('feed', [])), bool(s.get('MeterPill')), bool(s.get('ZoneSpectate')),
            round(gp(gp(f, 'Meter'), 'Percent'), 3), str(gp(f, 'ValueText').get_text()) if s.get('ValueText') else '')
async def rec2():
    t0 = time.monotonic(); STARTED.append(t0)
    while worlds():
        for n, w in (('host', S), ('client', C)):
            try:
                REC.setdefault(n, []).append((round(time.monotonic() - t0, 2),) + full(w))
                if REC[n][-1][1] == 'STRUCK! -17':              # the Designer's sample text: only ever behind the briefing
                    b = next((x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if x.get_class().get_name() == 'WBP_Briefing_C'), None)
                    k = 'covered' if b and gp(b, 'Whole').is_visible() else 'IN SIGHT'
                    SAMPLE[n + ' ' + k] = SAMPLE.get(n + ' ' + k, 0) + 1
            except Exception: pass
        await asyncio.sleep(0)
def dig2():
    out = {}
    for n, fr in REC.items():
        d = out[n] = {'samples': len(fr), 'longest_gap': round(max([b[0] - a[0] for a, b in zip(fr, fr[1:])] or [0]), 2)}
        for name_, i in (('alerts', 1), ('status', 2), ('feed', 3), ('meter', 4), ('watching', 5), ('value', 7)):
            runs = []
            for s in fr:
                v = re.sub(r'\d+(\.\d+)?%?$', '#', s[i]) if name_ == 'status' else s[i]     # a countdown is one run
                if runs and runs[-1][0] == v: runs[-1][2] = s[0]
                else: runs.append([v, s[0], s[0]])
            d[name_] = [(r[0], r[1], round(r[2] - r[1], 2)) for r in runs if r[0]]
        d['blinks'] = [(a[0], a[1]) for a, b, c in zip(*(lambda r: (r, r[1:], r[2:]))([[k, t, l] for k, t, l in _runs(fr)])) if a[0] and not b[0] and c[0] == a[0] and b[2] < .25]
        d['meter_back'] = [(a[0], a[6], b[6]) for a, b in zip(fr, fr[1:]) if a[4] and b[4] and b[6] < a[6] - .003][:14]
    return out
def _runs(fr):
    r = []
    for s in fr:
        for i in (1,):
            if r and r[-1][0] == s[i]: r[-1][2] = round(s[0] - r[-1][1], 2)
            else: r.append([s[i], s[0], 0.0])
    return r
def mark(word): MARKS.append((round(time.monotonic() - STARTED[0], 2), word))
MARKS = []
def now(): return gs(S).get_server_world_time_seconds()
def on(w, word): return lambda: word in state(w)['AlertText']
_shoot = snap
async def pic(nm, w=None, wait=None, secs=5, settle=.18):
    """A capture, once `wait` is true. Under lag only the shouts: a capture holds the game up."""
    ok = await until(wait, secs) if wait else True
    await asyncio.sleep(settle)
    if not LAG or nm.startswith('new_'): await _shoot(nm, w)
    log[nm] = ok
    return ok
async def calm(secs=5): return await until(lambda: not state(C)['AlertText'] and not state(S)['AlertText'], secs)
def both_at(i, p):
    """A player's ball stood somewhere on the host's copy and its own."""
    w = next(w for w in worlds() if gp(gp(mypawn(w), 'player_state'), 'BallIndex') == gp(pcs()[i].get_editor_property('player_state'), 'BallIndex'))
    for b in {ball(i), mypawn(w)}:
        b.character_movement.stop_movement_immediately(); b.set_actor_location(p, False, True)

_start = start_pie
async def start_pie(*a, **k):
    global S, C
    st = u.get_default_object(u.LevelEditorPlaySettings); st.set_editor_property('client_window_width', 1200); st.set_editor_property('client_window_height', 675)
    ok = await _start(*a, **k)
    await asyncio.sleep(2); S = srv(); C = next(w for w in worlds() if w != S)
    if LAG: set_lag(LAG, False); await asyncio.sleep(1)
    _brief = lambda w: next(x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if x.get_class().get_name() == 'WBP_Briefing_C')
    res['brief'] = [(str(gp(_brief(w), 'ReadyCountText').get_text()), gp(_brief(w), 'ReadyPill').is_visible(), gp(_brief(w), 'HostLine').is_visible()) for w in (S, C)]
    await _shoot('brief', C); await _shoot('brief_host', S)
    REC_TASK.append(asyncio.ensure_future(rec2()))
    for w in worlds(): await key(w, ['R'], .1)
    await asyncio.sleep(.5 + LAG / 200.0); res['ready'] = [gp(p, 'bReady') for p in gs(S).get_editor_property('player_array')]
    await key(S, ['Enter'], 1.2); await asyncio.sleep(.4)
    res['started_by_host'] = (not gsv('LobbyOpen'), gsv('Phase'), gsv('Countdown'))
    try: gm().call_method('DevRelease')                         # the editor holds a start for tests; from here it is the real countdown
    except Exception:                                           # Gate Crashers has no such event: step the held countdown by hand
        for _ in range(14):
            if gsv('Phase') == 1: break
            gm().call_method('CheckAutoStart'); await asyncio.sleep(1)
    res['real_countdown'] = await until(lambda: gp(gs(C), 'Phase') == 1, 12)
    return ok
REC_TASK = []

async def play_ButtonIt():
    y = next(a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'BI_Yarn' in a.get_class().get_name() and not gp(a, 'bGolden'))
    def stamp():                                                # the judge's time the yarn's own events read
        d = y.get_actor_location() - ball(0).get_actor_location(); d.z = 0
        y.call_method('QueueContact', (ball(0), now(), 700.0, d.normal()))
    both_at(0, V(-1300, -900, ball(0).get_actor_location().z)); both_at(1, V(-1300, 900, ball(1).get_actor_location().z))
    stamp(); await asyncio.sleep(.3); mark('host owns, client steals'); y.call_method('OnPuckHit', (ball(0), 300., 900.)); y.call_method('OnPuckHit', (ball(1), 640., 900.))
    await pic('stolen_host', S, on(S, 'STOLEN')); await pic('your_yarn'); await calm()
    async def over(owner, prey, words):                          # not in the seconds a squashed ball can't be squashed again
        await until(lambda: ball(prey).call_method('IsFlatImmune') is False and not ball(prey).call_method('IsFlat'), 6)
        l = y.get_actor_location(); both_at(prey, V(-1300 if l.x > 0 else 1300, -900 if l.y > 0 else 900, ball(prey).get_actor_location().z))      # clear of the real yarn, which could flatten it first
        stamp(); await asyncio.sleep(.2); y.call_method('OnPuckHit', (ball(owner), 640., 900.)); mark(words); y.call_method('OnPuckOverrun', (ball(prey),))
    await over(1, 0, 'client yarn flattens host')
    await pic('button', C, on(C, 'BUTTON!')); await pic('flat_host', S); await calm(6)
    await over(0, 1, 'host yarn flattens client')
    await pic('flat', C, on(C, 'FLATTENED BY')); await calm(6)
    await until(lambda: now() > gsv('GoldenAt') - 3, 60); await pic('golden_soon')
    mark('golden due'); await pic('new_golden', C, on(C, 'GOLDEN YARN'), 8); await pic('new_golden_host', S); await calm()
    mark('gold button'); gm().call_method('AwardButton', (pcs()[1].get_editor_property('player_state'), True)); await pic('gold_button', C, on(C, 'GOLD BUTTON')); await asyncio.sleep(2)
async def play_RedRagRodeo():
    G = gm(); r1_, r2_ = gsv('Rags'); hold = lambda b: G.call_method('DevRules', (0, ball(0), now() + b))
    hold(100); f = ball(0).get_actor_location().z
    both_at(0, V(-900, 0, f)); both_at(1, V(-80, 0, f)); mark('client takes the rag'); await pic('got_rag', C, on(C, 'GOT THE RAG'), 6); await calm()
    both_at(1, V(-500, -700, f)); await asyncio.sleep(.6)            # off the middle: a ball rolling over the rag's old spot takes it from whoever holds it
    # robbed: a real sweep of the host's ball through the client's, with the boost window a steal needs
    async def rob(thief, victim, tag):
        G.call_method('DevRules', (2, ball(victim), 0.)); v = ball(victim).get_actor_location(); both_at(thief, v + V(-380, 0, 0)); await asyncio.sleep(.5 + LAG / 250.0)
        w = S if thief == 0 else C                              # by the keys: roll at the victim and boost
        u.GameplayStatics.get_player_controller(w, 0).set_control_rotation(u.Rotator(pitch=-18, yaw=0, roll=0)); mark(tag)
        kick(w, ['W'], .7); await asyncio.sleep(.12); kick(w, ['LeftShift'], .15)
        ok = await until(lambda: gp(ball(thief), 'RagIndex') >= 0, 2)
        if not ok:                                              # the same messages, sent by the game's own event
            log[tag + ' forced'] = True; G.call_method('NotifyBall', (ball(victim), 'ROBBED!', False)); G.call_method('NotifyBall', (ball(thief), 'STOLE IT!', True)); G.call_method('SetHolder', (r1_, ball(thief)))
    await rob(0, 1, 'host robs client'); await pic('new_robbed', C, on(C, 'ROBBED')); await pic('stole_host', S); await calm()
    await asyncio.sleep(1.2); await rob(1, 0, 'client robs host'); await pic('stole', C, on(C, 'STOLE IT')); await pic('robbed_host', S); await calm()
    mark('bull set loose on the client'); hold(0); await pic('bull', C, on(C, 'BULL!'), 14); await pic('dodge', C, on(C, 'DODGE'), 8)
    log['gored_by_bull'] = await until(lambda: gp(ball(1), 'GoredUntil') > now(), 5)
    if not log['gored_by_bull']: G.call_method('Gore', (ball(1), gsv('Bulls')[0]))
    mark('client gored'); await pic('new_gored', C, on(C, 'GORED'), 4); hold(100); await calm()
    if not TWO:                                                 # seven or more: two rags, and the client's is the one that goes
        await until(lambda: gp(ball(1), 'GoredUntil') <= now(), 4); G.call_method('SetHolder', (r1_, ball(0))); await asyncio.sleep(.3)
        G.call_method('DevRules', (5, ball(1), 0.)); await asyncio.sleep(1); mark('merge'); G.call_method('MergeRags')
        await pic('new_rag_gone', C, on(C, 'RAG GONE'), 5); await pic('new_last_rag', C, on(C, 'LAST RAG'), 5); await calm(6)
        log['value'] = [gp(x, 'bRetired') for x in (r1_, r2_)]
    else:
        await until(lambda: gsv('TimeLeft') <= 21, 60); mark('20 s left'); await pic('new_two_bulls', C, on(C, 'TWO BULLS'), 5); await pic('new_two_bulls_host', S); await asyncio.sleep(3)
async def play_GateCrashers():
    async def gate(kind, nm):
        f_ = gp(gs(S), 'ActiveFrame'); codes = list(gp(f_, 'Codes')); ys = [abs(c) - 1000 for c in codes]; n = gp(pcs()[1], 'CueSerial'); low = [abs(c) - 1000 for c in codes if c > 0]
        await until(lambda: ball(1) and mypawn(C) and mypawn(C).get_actor_location().z > 1950, 3)
        x = gp(f_, 'PlaneX') + gp(f_, 'Dir') * 420; z = ball(1).get_actor_location().z
        wall = min((v for v in range(-430, 431, 10)), key=lambda v: -min(abs(v - q) for q in ys))
        y1 = (low or ys)[0] if kind == 'pass' else wall
        both_at(1, V(x, y1, z)); both_at(0, V(x, [q for q in ys if q != y1][-1] if len(ys) > 1 else wall, z)); mark('%s at gate %d %s' % (kind, gsv('GateIndex'), codes))
        ok = await until(lambda: gp(pcs()[1], 'CueSerial') != n, 7); log[nm + '_word'] = (ok, gp(pcs()[1], 'CueWord'), gp(pcs()[0], 'CueWord')); await pic(nm, C, on(C, str(gp(pcs()[1], 'CueWord'))), 2)
    nxt = lambda i, s=12: until(lambda: gp(gs(C), 'GateIndex') >= i, s)
    await nxt(1); await asyncio.sleep(1); await gate('pass', 'through'); await nxt(2); await asyncio.sleep(1); await gate('crash', 'crash')
    await nxt(3); await asyncio.sleep(1); await gate('crash', 'crash2')
    await nxt(6, 40); await asyncio.sleep(3.5); await pic('gold_next')
    await nxt(7); mark('gate 7'); await pic('new_gold_gates', C, on(C, 'GOLD GATES'), 4); await pic('new_gold_gates_host', S); await gate('pass', 'gold_gate')
    await nxt(9, 30); mark('gate 9'); await pic('new_last_gate', C, on(C, 'LAST GATE'), 4); await pic('new_last_gate_host', S); await gate('crash', 'last_crash')
    await until(lambda: gp(gs(C), 'Phase') == 2, 12)
'''
PLAY = r'''
async def hook():
    log.pop('timeline', None); log['names'] = [str(name(i)) for i in range(N)]; FR.clear()
    try: await globals()['play_' + GAME]()
    except Exception: log['stopped'] = traceback.format_exc()[-700:]
    for t in REC_TASK: t.cancel()
    log['marks'] = MARKS; log['sample_text_frames'] = SAMPLE; log['digest'] = dig2()
    return log
'''
RAGS = r'''
async def hook():                                               # two players, one rag: can anybody pick up the rag that is out of the game?
    log.pop('timeline', None); G = gm(); a, b = gsv('Rags'); G.call_method('DevRules', (0, ball(0), now() + 100.)); z = ball(0).get_actor_location().z
    look = lambda: [(gp(x, 'Index'), gp(x, 'bRetired'), gp(x, 'Holder').get_name() if gp(x, 'Holder') else None, r1(gp(x, 'GroundSpot'))) for x in (a, b)]
    both_at(0, V(-900, 300, z)); both_at(1, V(-900, -300, z)); await asyncio.sleep(.5); log['start'] = look()
    both_at(1, V(-60, 0, z)); await until(lambda: gp(ball(1), 'RagIndex') >= 0, 4); both_at(1, V(-60, -600, z)); await asyncio.sleep(1); log['client_took_one'] = look()
    both_at(0, V(-300, 0, z)); await asyncio.sleep(.4)
    kick(S, ['W'], .9); u.GameplayStatics.get_player_controller(S, 0).set_control_rotation(u.Rotator(pitch=-18, yaw=0, roll=0)); await asyncio.sleep(2); log['host_rolled_over_the_middle'] = look(); await _shoot('rags', S); await _shoot('rags_client', C)
    return log
'''
LEAVE = r'''
async def hook():
    log.pop('timeline', None); await asyncio.sleep(1)
    if BUSY and GAME == 'RedRagRodeo':
        both_at(1, V(-80, 0, ball(1).get_actor_location().z)); log['held'] = await until(lambda: gp(ball(1), 'RagIndex') >= 0, 6); gm().call_method('DevRules', (0, ball(0), now()))
        log['charging'] = await until(lambda: any(gp(b, 'Phase') in (3, 4) for b in gsv('Bulls')), 14)
    if BUSY and GAME == 'GateCrashers': log['gate'] = await until(lambda: gsv('GateIndex') >= 2, 14); await asyncio.sleep(2)
    if BUSY and GAME == 'ButtonIt':
        y = next(a for a in u.GameplayStatics.get_all_actors_of_class(S, u.Actor) if 'BI_Yarn' in a.get_class().get_name())
        y.call_method('QueueContact', (ball(0), now(), 700.0, V(1, 0, 0))); await asyncio.sleep(.2); y.call_method('OnPuckHit', (ball(1), 640., 900.)); await asyncio.sleep(.4)
    log['phase'] = gsv('Phase'); u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Lobby/Lobby')
    log['to_lobby'] = await onto('Lobby'); await asyncio.sleep(3); log['lobby_huds'] = [huds(w) for w in worlds()]
    return log
'''
ON = r'''
_begin = start_pie
async def start_pie(*a, **k):                                   # a match drops games that are off: on in memory for this run, never saved
    for g in %r: u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + g).set_editor_property('Enabled', True)
    st = u.get_default_object(u.LevelEditorPlaySettings); st.set_editor_property('client_window_width', 1200); st.set_editor_property('client_window_height', 675)
    return await _begin(*a, **k)
'''


QUIT = r'''
_begin = start_pie
async def start_pie(*a, **k):                                   # three big windows don't fit on the graphics card
    st = u.get_default_object(u.LevelEditorPlaySettings); st.set_editor_property('client_window_width', 960); st.set_editor_property('client_window_height', 540)
    return await _begin(*a, **k)
async def hook():                                               # three players, the third pulls out in mid round; the other two play on
    global GONE
    log.pop('timeline', None); GONE = [w for w in worlds() if w not in (S, C)][0]
    chips = lambda: {n: len([x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if 'ScoreChip' in x.get_class().get_name() and x.is_visible()]) for n, w in (('host', S), ('client', C))}
    count = lambda: len(gs(S).get_editor_property('player_array')); await asyncio.sleep(2); t = gsv('TimeLeft')
    log['before'] = (count(), chips(), gsv('Phase'), t); await _shoot('before', C)
    u.SystemLibrary.execute_console_command(GONE, 'disconnect'); log['gone'] = await until(lambda: count() == 2, 15)
    await asyncio.sleep(.4); await _shoot('gone', C); await asyncio.sleep(2.5); await _shoot('gone_later', C); await _shoot('gone_host', S)
    log['after'] = (count(), len(gs(C).get_editor_property('player_array')), chips(), gsv('Phase'), gsv('TimeLeft')); log['states'] = [state(S), state(C)]
    log['leaver'] = [(w.get_name(), huds(w)) for w in worlds() if w not in (S, C)]
    if gsv('Phase') == 1:                                       # and the round still ends for the two left
        for c in gm().get_components_by_class(u.ActorComponent):
            if 'BP_MGModule_Score' in c.get_class().get_name():
                for i, p in enumerate(pcs()): c.call_method('AddScore', (p, 100 * (i + 1)))
        gm().call_method('FinishMinigame')
    log['over'] = await until(lambda: gp(gs(C), 'Phase') == 2, 10); await asyncio.sleep(2.5); await _shoot('results', C)
    return log
'''

ZOMBIE = r'''
_end_round = end_round
async def end_round(nm):                                        # Zombie Tag ends by its own rules: the corners, a zombie rising, then the last bite
    if 'Zombie' not in srv().get_name(): return await _end_round(nm)
    log[nm + '_meter'] = (bool(state().get('MeterPill')), str(gp(gp(frame(), 'MeterTag'), 'text')) if gp(frame(), 'MeterTag') != 'ERR' else [k for k in state()])
    H, c = gp(gs(S), 'PlotHalf') - 35, gp(gs(S), 'ArenaCentre')
    for t, x in (('a', 1), ('b', -1)):
        t0 = time.monotonic()
        while time.monotonic() - t0 < 5:
            for b, k in ((ball(1), 1), (ball(0), -1)): put(b, u.Vector(c.x + H * k, c.y + H * k * x, b.get_actor_location().z))
            clear(); await asyncio.sleep(.25)
        s_ = state(C); log[nm + '_corner_' + t] = (s_.get('StatusText'), 'pill shown' if s_.get('ZoneStatus') else 'pill hidden'); await snap(nm + '_corner_' + t)
    log[nm + '_more'] = [await until(al('MORE ZOMBIES'), 30) and state(w).get('AlertText') for w in (S, C)]; await asyncio.sleep(.2); await snap(nm + '_more'); clear(); await quiet()
    t0 = time.monotonic(); gm().call_method('Infect', (ball(1),)); ok = await until(al('SURVIVES'), 5); await asyncio.sleep(.15)
    log[nm + '_last_bite'] = (bool(ok), round(time.monotonic() - t0, 2), state(S).get('AlertText'), state(C).get('AlertText')); await snap(nm + '_survives')
    log[nm + '_over'] = await until(lambda: gp(gs(C), 'Phase') == 2, 10); await asyncio.sleep(2.5); await snap(nm)
    log[nm] = [gp(p, 'MatchPoints') for p in gs().get_editor_property('player_array')]
'''

RODEO = r'''
_quiet = start_pie
async def start_pie(*a, **k):                                   # somebody may be playing in the other editor: our own port, small windows, few frames
    st = u.get_default_object(u.LevelEditorPlaySettings); st.set_editor_property('server_port', 18002)
    for k_ in ('client_window_width', 'new_window_width'): st.set_editor_property(k_, 960)
    for k_ in ('client_window_height', 'new_window_height'): st.set_editor_property(k_, 540)
    st.set_editor_property('game_gets_mouse_control', False); u.SystemLibrary.execute_console_command(None, 't.MaxFPS 30'); u.SystemLibrary.execute_console_command(None, 'r.Streaming.PoolSize 600')
    return await _quiet(*a, **k)
_end_round = end_round
async def end_round(nm):                                        # Red Rag Rodeo to its own end: a rag taken, not rolled up, stolen each way, the last 20 s, the pay
    if 'Rodeo' not in srv().get_name(): return await _end_round(nm)
    G = gm(); r = gsv('Rags')[0]; now = lambda: gs(S).get_server_world_time_seconds(); R = log[nm + '_rodeo'] = res['rodeo'] = {}
    ix = lambda w: gp(gp(mypawn(w), 'player_state'), 'BallIndex'); H, K = [next(p for p in gp(gs(S), 'player_array') if gp(p, 'BallIndex') == ix(w)) for w in (S, C)]
    pawn = lambda p: p.get_owner().get_controlled_pawn(); win = lambda p: S if p == H else C
    who = lambda w=None: (lambda h: gp(gp(h, 'player_state'), 'BallIndex') if h else None)(gp(gp(gs(w or S), 'Rags')[0], 'Holder'))
    def lay(p, x, y, yaw=0):
        w = win(p); z = pawn(p).get_actor_location().z
        for b in {pawn(p), mypawn(w)}: b.character_movement.stop_movement_immediately(); b.set_actor_location(V(x, y, z), False, True)
        u.GameplayStatics.get_player_controller(w, 0).set_control_rotation(u.Rotator(pitch=-18, yaw=yaw, roll=0))
    pts_ = lambda w: sorted((gp(p, 'BallIndex'), gp(p, 'Points')) for p in gp(gs(w), 'player_array'))
    seen, apart, stop = [], [], []
    async def watch():
        last, was, t0, off_ = who(), pts_(S), time.monotonic(), None; al_ = {}
        wanted = gp(r, 'Wanted')
        while not stop:
            try:
                h = who()
                if h != last:
                    seen.append(('holder', round(time.monotonic() - t0, 2), last, '->', h, 'wanted', wanted, 'points', was, pts_(S))); last = h
                was, wanted = pts_(S), gp(r, 'Wanted')
                if pts_(S) != pts_(C): off_ = off_ or time.monotonic()
                elif off_: apart.append(round(time.monotonic() - off_, 2)); off_ = None
                for n, w in (('host', S), ('client', C)):
                    t = state(w)['AlertText']
                    if t != al_.get(n): al_[n] = t; t and seen.append((n, round(time.monotonic() - t0, 2), t))
            except Exception as e: R.setdefault('watch', repr(e)[:200])
            await asyncio.sleep(0)
    task = asyncio.ensure_future(watch())
    G.call_method('DevRules', (0, pawn(H), now() + 100.)); lay(H, -900, 300); lay(K, -300, 0); await asyncio.sleep(.4)
    kick(C, ['W'], .8); R['client_rolled_it_up'] = await until(lambda: who() == ix(C), 3); await asyncio.sleep(.2); await snap(nm + '_got', C)
    lay(K, -300, -700); lay(H, -300, 0); await asyncio.sleep(.5); kick(S, ['W'], .9); await asyncio.sleep(1.8)
    R['held_rag_rolled_over'] = 'still held' if who() == ix(C) else 'TAKEN'
    lay(H, -520, -700); await asyncio.sleep(.4); kick(S, ['W'], .7); await asyncio.sleep(1.3); R['holder_touched_without_boost'] = 'still held' if who() == ix(C) else 'TAKEN'
    async def rob(thief, victim, nm_):
        for t_ in range(3):
            await until(lambda: now() - gp(pawn(thief), 'BoostHitUntil') + .45 > 2.8, 5)
            G.call_method('DevRules', (2, pawn(victim), 0.)); G.call_method('DevRules', (2, pawn(thief), 0.)); lay(victim, 0, -600, 0); lay(thief, -330, -600, 0); await asyncio.sleep(.5)
            touch = []; q = pawn(thief); v_ = pawn(victim); cb = lambda c, o, oc, i, h_: touch.append(1) if o == v_ else None; q.capsule_component.on_component_hit.add_callable(cb)
            n0 = len([x for x in seen if x[0] == 'holder']); kick(win(thief), ['W'], .8); await asyncio.sleep(.12); kick(win(thief), ['LeftShift'], .15)
            ok = await until(lambda: who() == ix(win(thief)), 1.6); await asyncio.sleep(.15)
            if ok: await snap(nm + '_' + nm_, win(thief))
            q.capsule_component.on_component_hit.remove_callable(cb); await asyncio.sleep(.8)
            R[nm_ + '_try%d' % t_] = dict(stole=ok, touched=bool(touch), changes=len([x for x in seen if x[0] == 'holder']) - n0, client_sees=who(C), host_sees=who())
            if ok: return
    await rob(H, K, 'host_steals'); await rob(K, H, 'client_steals'); G.call_method('DevRules', (0, pawn(H), now()))
    R['left_after_steals'] = gsv('TimeLeft')
    if 'board' not in nm:                                       # two rags, as with seven players: the client's goes at 20 s
        G.call_method('DevRules', (0, pawn(H), now() + 100.)); G.call_method('SetHolder', (r, pawn(H))); await until(lambda: gsv('TimeLeft') <= 24, 60); G.call_method('DevRules', (5, pawn(K), 0.)); R['two_rags'] = gp(pawn(K), 'RagIndex')
    await until(lambda: gsv('TimeLeft') <= 20, 60); word = 'BULLS' if 'board' in nm else 'LAST RAG'
    R['last20_client'] = await until(lambda: word in state(C)['AlertText'], 6); await asyncio.sleep(.2); await snap(nm + '_last20', C); await snap(nm + '_last20_host', S)
    await until(lambda: gsv('TimeLeft') <= 9, 30); await snap(nm + '_late', C)
    log[nm + '_over'] = await until(lambda: gp(gs(C), 'Phase') == 2, 25); await asyncio.sleep(3); stop.append(1)
    full_ = lambda w: sorted((gp(p, 'BallIndex'), gp(p, 'Points'), gp(p, 'Placement'), str(gp(p, 'ResultText')), gp(p, 'MatchPoints')) for p in gp(gs(w), 'player_array'))
    R['final_host'], R['final_client'] = full_(S), full_(C); R['scores_apart_longest_s'] = max(apart or [0]); R['seen'] = seen; await snap(nm)
    log[nm] = [gp(p, 'MatchPoints') for p in gs().get_editor_property('player_array')]
'''


def off(THREE):                                                 # the games are on for good since 24 December 2026
    import mcp
    print('left on:', mcp.py("import unreal as u\nr = {}\nfor g in %r:\n    d = u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + g)\n    d.set_editor_property('Enabled', True)\n    r[g] = d.get_editor_property('Enabled')\nr" % (THREE,)))


def main():
    test, games = sys.argv[1], [a for a in sys.argv[2:] if a[0].isupper()]
    extra = [a for a in sys.argv[2:] if not a[0].isupper()]
    lag = next((a for a in extra if a.isdigit()), '')
    game, trip = games[0], test in ('showdown', 'board')
    src = (HERE / 'party_shots.py').read_text('utf-8') + pc.COMMON + ec.COMMON + '\nTWO, BUSY, JAR, GAMEMAP = %r, %r, 4, %r\n' % ('two' in extra, 'busy' in extra, game)
    if trip:
        src += ON % ([g for g in games if g in THREE],)
        if 'ZombieTag' in games:
            src += ZOMBIE + "\n"
            src = src.replace("'client_window_height', 675", "'client_window_height', 750")
        if 'RedRagRodeo' in games:
            src = src.replace("for w in worlds()), 40)\n    S = srv()", "for w in worlds()), 150)\n    S = srv()").replace("'Transition' not in srv().get_name(), 30)", "'Transition' not in srv().get_name(), 90)")   # a map change on a busy computer
            src += RODEO + "\n"
            src = src.replace("'client_window_width', 1200", "'client_window_width', 960").replace("'client_window_height', 675", "'client_window_height', 540")
        if test == 'board':
            src += ec.HOOK['board']
        else:
            a, b = games
            src += pc.HOOK['showdown'].replace("'MoleInOne', 'ShadeParade'", repr(a) + ', ' + repr(b)).replace("'ShadeParade' if 'Mole' in first else 'MoleInOne'", '%r if %r in first else %r' % (b, a, a))
    elif test == 'rags':
        src += COMMON.split('_start = start_pie')[0] + RAGS
    elif test == 'quit':
        src += '\n_shoot = snap\n' + QUIT
    elif test == 'leave':
        src += COMMON.split('_start = start_pie')[0] + LEAVE
    else:
        src += COMMON + PLAY
    tag = 'n_' + test + lag + ''.join('_' + e for e in extra if not e.isdigit())
    try:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'hook.py'
            p.write_text(src, 'utf-8')
            cmd = [sys.executable, str(HERE.parents[1] / 'mp_test/hud_shots.py'), game, '--tag', tag, '--at', '1' if test != 'play' else '', '--hook', str(p), '--players', '3' if test == 'quit' else '2']
            cmd += (['--lag', lag] if lag else []) + (['--results'] if test == 'play' else []) + (['--mode', 'showdown'] if trip else [])
            subprocess.run(cmd)
    finally:
        if trip:
            sys.path.insert(0, str(HERE.parents[1] / 'board'))
            off([g for g in games if g in THREE])


if __name__ == '__main__':
    main()
