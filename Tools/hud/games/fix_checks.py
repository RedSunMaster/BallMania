"""Play checks for branches that must end (Tools/branch_ends.py), host and one client at natural speed. Editor open and not playing, UE_MCP_URL set.

    python Tools/hud/games/fix_checks.py full LightningRod        a whole round, its results, the next round, then the lobby: both music tracks' real
    python Tools/hud/games/fix_checks.py full HighAndDry          volume twice a second (au.DumpActiveSounds). High and Dry: one ball dry, one swept, every wave
                                                                  add a file tag and Server to hear the host's machine instead of the client's
    python Tools/hud/games/fix_checks.py early HighAndDry fix rise     (or hold, drain) a round ended in mid wave: nobody swept, paid or washed by a pass after the end
    python Tools/hud/games/fix_checks.py marks RockPaperStampede  the target marks alone, 45 s
    python Tools/hud/games/fix_checks.py full RockPaperStampede   a whole round, with the marks and arrows checked for a rival on and off screen
"""
import subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = r'''
import ctypes
from ctypes import wintypes
def mc(w): return u.GameplayStatics.get_player_controller(w, 0)
def phase(w): return gp(gs(w), 'Phase')
def points(w): return [gp(p, 'Points') for p in sorted(gs(w).get_editor_property('player_array'), key=lambda p: gp(p, 'BallIndex'))]
def who(w): return gp(gp(mypawn(w), 'player_state'), 'BallIndex')
NAMES_ = {}
async def sample():
    t0 = time.monotonic()
    while worlds():
        try:
            a = srv(); b = next((w for w in worlds() if w != a), a)
            for n, w in (('host', a), ('client', b)):
                for k in ('MainAudio', 'IntenseAudio'):
                    c = gp(mc(w), k)
                    if c and c != 'ERR': NAMES_[c.get_name() + '|' + str(c.get_editor_property('sound').get_name())] = n + ' ' + k[:-5]
            u.log('MUSIC|%.2f|%s|%s|%s|%s' % (time.monotonic() - t0, a.get_name(), phase(a), phase(b), gp(gs(b), 'TimeLeft')))
            u.SystemLibrary.execute_console_command(a, 'au.DumpActiveSounds')
        except Exception as e:
            u.log('MUSIC|skip ' + str(e)[:80])
        await asyncio.sleep(.5)
def music():
    """One row each half second: seconds, map, phase on host and client, time left, then every music track's volume."""
    with open(LOG, encoding='utf-8', errors='replace') as f:
        f.seek(LOG0); text = f.read()
    rows, cur, snd = [], None, None
    for l in text.splitlines():
        m = re.search(r'MUSIC\|([\d.]+)\|(\w+)\|(\w+)\|(\w+)\|(\S+)', l)
        if m: cur = [float(m[1]), m[2], m[3], m[4], m[5], {}]; rows.append(cur); continue
        m = re.search(r'LogAudio: Display: (\S+) \([\d.e+-]+\) - (.*)$', l)
        if m: snd = (m[1], m[2].strip()); continue
        m = re.search(r'LogAudio: Display:    .* - ([\d.e+-]+)$', l)
        if m and cur and snd:
            n = next((v for k, v in NAMES_.items() if k.split('|')[0] in snd[1] and k.split('|')[1] == snd[0]), None)
            if n: cur[5][n] = float(m[1])
            elif re.search('music|song|theme|Loop', snd[0], re.I): cur[5]['? ' + snd[0] + ' ' + snd[1][-30:]] = float(m[1])
    return rows
def put2(w, pos):                                                # that machine's ball, on the server and at home
    i = who(w); b = next(p.get_owner().get_controlled_pawn() for p in gs(S).get_editor_property('player_array') if gp(p, 'BallIndex') == i)
    for x in {b, mypawn(w)}:
        x.character_movement.stop_movement_immediately(); x.set_actor_location(pos, False, True)
def top():                                                       # above the best perch of this wave
    if gsv('WaveIndex') == 4: return V(600, 0, 2490)
    s = [a for a in u.GameplayStatics.get_all_actors_with_tag(S, 'Site') if gp(a, 'Chosen')]
    s.sort(key=lambda a: not a.actor_has_tag('Castle'))
    return s[0].get_actor_location() + V(0, 0, 330 if s[0].actor_has_tag('Castle') else 180)
def clock(): return u.GameplayStatics.get_time_seconds(S)
async def again():                                               # testing holds the countdown (the dev menu's HOLD THE START): let it go
    await until(lambda: phase(S) == 0, 120); await asyncio.sleep(3)
    if phase(S) == 0: gm().call_method('StartRound')
    return await until(lambda: phase(S) == 1 and phase(C) == 1, 40)
def front(word):                                                 # that window in front: the sound report is about the one in front
    U, hit, rest = ctypes.windll.user32, [], []
    def each(h, _):
        n = ctypes.create_unicode_buffer(300); U.GetWindowTextW(h, n, 300)
        pid = wintypes.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if pid.value == os.getpid() and U.IsWindowVisible(h) and n.value: (hit if word in n.value else rest).append((h, n.value))
        return True
    U.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)(each), 0)
    if hit: U.SetForegroundWindow(hit[0][0])
    return [x[1] for x in hit] or ['not found among'] + [x[1] for x in rest]
async def after(tag):
    """Results, the next round by itself, then the lobby."""
    log['results_at_host_client'] = await until(lambda: phase(S) == 2 and phase(C) == 2, 5)
    for i, p in enumerate(pcs()): pass
    await snap('results', C)
    log['points_end'] = points(S), points(C)
    log['next_round'] = await again()
    await asyncio.sleep(6)
    u.SystemLibrary.execute_console_command(srv(), 'servertravel /Game/BallMania/Lobby/Lobby')
    log['lobby'] = await until(lambda: len(worlds()) == 2 and all('Lobby' in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()), 40)
    await asyncio.sleep(5)
async def waves():
    for n in range(1, 5):
        await until(lambda: gsv('WaveIndex') == n and gsv('WavePhase') == 1, 25)
        dry, wet = (S, C) if n % 2 else (C, S)
        was = points(S); d, w = who(dry), who(wet)
        put2(wet, V(0, 900, 2060)); put2(dry, top())
        swept = await until(lambda: gp(mypawn(wet), 'Swept') is True, 12)
        sw = gsv('WavePhase'), round(clock() - gsv('WaveAt'), 2)
        ok = await until(lambda: gsv('WavePhase') == 4, 8)
        await asyncio.sleep(.7)
        log['wave%d' % n] = dict(dry=d, wet=w, swept_on_own_screen=swept, at=sw, dry_swept=gp(mypawn(dry), 'Swept'), banked=ok, before=was, host=points(S), client=points(C))
        if n in (2, 4): await snap('wave%d' % n, C)
async def rounds_early():
    out = {}
    for n, case in enumerate(CASES):
        for i, c in enumerate(pcs()):                           # different scores: no dice
            gp(gm(), 'Score').call_method('AddScore', (c, 10 * i + 10))
        if n: await again()
        g = gs(S); hold, rise = gp(gm(), 'HoldSeconds'), gp(gm(), 'RiseSeconds')
        await until(lambda: gsv('WavePhase') == 1, 25)
        put2(C, V(0, 900, 2060) if case == 'drain' else top())
        rel = lambda: clock() - gsv('WaveAt')
        lo = {'rise': -.4, 'hold': hold - .09, 'drain': hold + .4}[case]
        while rel() < lo or (case == 'hold' and gsv('WavePhase') != 3): 
            put2(S, V(0, -900, 2700)); case == 'rise' and put2(C, V(0, 900, 2700))      # out of reach until the end
            await asyncio.sleep(0)
        was = points(S), gp(mypawn(C), 'Swept'), gsv('WavePhase'), round(rel(), 3), gp(gm(), 'Banked'); water = gsv('WaterZ')
        gm().call_method('FinishMinigame')
        if case == 'rise': put2(C, V(0, 900, 2060))
        await asyncio.sleep(.45)
        out[case] = dict(points_swept_phase_time_banked_at_the_end=was, points_then=(points(S), points(C)), swept_then=[gp(mypawn(w), 'Swept') for w in (S, C)],
                         hidden=[gp(mypawn(w), 'bHidden') for w in (S, C)], wave_phase=gsv('WavePhase'), banked=gp(gm(), 'Banked'), water=(round(water, 2), round(gsv('WaterZ'), 2), 'untouched' if gsv('WaterZ') == water else 'A PASS RAN'),
                         timer=u.SystemLibrary.is_timer_active(gm(), 'WaveTick') if hasattr(u.SystemLibrary, 'is_timer_active') else u.SystemLibrary.k2_is_timer_active(gm(), 'WaveTick'), phase=phase(S))
        await asyncio.sleep(2)
        out[case]['points_after_2s'] = points(S), points(C)
    return out
async def marks():
    seen = {'on': [], 'off': [], 'wrong': []}
    hud = lambda: next((x for x in u.WidgetLibrary.get_all_widgets_of_class(C, u.UserWidget, False) if x.get_class().get_name() == 'WBP_RPS_HUD_C'), None)
    vis = lambda i: i.get_visibility() != u.SlateVisibility.COLLAPSED
    shot = set()
    while phase(C) == 1:
        try:
            me, h, pc = mypawn(C), hud(), mc(C)
            sz = u.WidgetLayoutLibrary.get_viewport_size(C); k = u.WidgetLayoutLibrary.get_viewport_scale(C)
            t = gs(C).get_server_world_time_seconds()
            balls = [b for b in u.GameplayStatics.get_all_actors_of_class(C, u.Character) if 'RPS_Ball' in b.get_class().get_name()]
            want = {'green': 0, 'red': 0}; off = {'green': 0, 'red': 0}; edge = False
            for b in balls:
                if b == me or gp(b, 'Kind') == gp(me, 'Kind') or gp(b, 'ShieldUntil') > t or me.get_distance_to(b) > 2500: continue
                col = 'green' if gp(b, 'Kind') == (gp(me, 'Kind') + 2) % 3 else 'red'
                p = pc.project_world_location_to_screen(b.get_actor_location(), True)
                if not p: off[col] += 1; continue
                x, y = p.x / sz.x, p.y / sz.y
                if -.02 < x < 1.02 and -.02 < y < 1.02 and not (.27 < x < .95 and .24 < y < .82): edge = True    # near the HUD's own bands: skip
                if .27 <= x <= .95 and .24 <= y <= .82: want[col] += 1
                elif not edge: off[col] += 1
            got = {'green': 0, 'red': 0}
            for i in range(12):
                m = gp(h, 'Mark%d' % i)
                if vis(m):
                    c = m.get_editor_property('color_and_opacity')
                    if c.g > .9 and c.r < .1: got['green'] += 1
                    elif c.r > .9 and c.g < .1: got['red'] += 1
            arrows = {'green': vis(gp(h, 'GreenArrow')), 'red': vis(gp(h, 'RedArrow'))}
            if not edge:
                for col in ('green', 'red'):
                    if want[col] or off[col]:
                        ok = got[col] == want[col] and arrows[col] == (off[col] > 0)
                        kind = 'on' if want[col] and not off[col] else 'off' if off[col] and not want[col] else 'both'
                        seen.setdefault(kind + '_' + col, [0, 0])[0 if ok else 1] += 1
                        if not ok and len(seen['wrong']) < 8: seen['wrong'].append((round(t, 1), col, 'want', want[col], off[col], 'got', got[col], arrows[col]))
                        if ok and kind + col not in shot and kind != 'both': shot.add(kind + col); await snap('mark_%s_%s' % (kind, col), C)
        except Exception as e:
            log['marks_error'] = str(e)[:200]
        await asyncio.sleep(.2)
    seen.pop('on'); seen.pop('off'); return seen
async def turn():
    try: await turning()
    except Exception: log['turn_stopped'] = traceback.format_exc()[-600:]
async def turning():                                                # the rival by turns: prey ahead, prey behind, hunter ahead, hunter behind; then a real catch, so somebody scores
    k = 0; home = mypawn(C).get_actor_location(); home = V(0, 0, home.z + 20)
    sb = lambda w: next(p.get_owner().get_controlled_pawn() for p in gs(S).get_editor_property('player_array') if gp(p, 'BallIndex') == who(w))
    while worlds() and phase(C) == 1:
        step = k % 5; k += 1; me, him = sb(C), sb(S); yaw = mc(C).get_control_rotation().yaw
        fwd = u.MathLibrary.get_forward_vector(u.Rotator(pitch=0, yaw=yaw, roll=0))
        gm().call_method('ChangeType', (him, (gp(me, 'Kind') + (2 if step in (0, 1, 4) else 1)) % 3, .01, 'YOU ARE '))
        put2(C, home)
        put2(S, home + fwd * (230 if step in (0, 2) else -900 if step in (1, 3) else 120))
        if step == 4:
            for _ in range(4): kick(C, ['W'], .3); await asyncio.sleep(.3)
        await asyncio.sleep(2.5)
async def hook():
    log.clear()
    t = asyncio.ensure_future(sample())
    try:
        if MODE_ == 'marks':                                    # the marks alone, then stop
            gp(gm(), 'Score').call_method('AddScore', (pcs()[0], 1)); m = asyncio.ensure_future(turn())
            k = asyncio.ensure_future(marks()); await asyncio.sleep(45); log['points'] = points(S), points(C); gm().call_method('FinishMinigame'); log['marks'] = await k; m.cancel(); return log
        if MODE_ == 'early': t.cancel(); log['cases'] = await rounds_early(); return log
        t0 = time.monotonic()
        if EAR: log['in_front'] = front(EAR)
        if GAME == 'HighAndDry': await waves()
        if GAME == 'RockPaperStampede':
            m = asyncio.ensure_future(turn()); k = asyncio.ensure_future(marks())
            while phase(S) == 1 and gsv('TimeLeft') > 3: await asyncio.sleep(.1)
            log['points_played'] = points(S), points(C)
            if len(set(points(S))) < 2: gp(gm(), 'Score').call_method('AddScore', (pcs()[0], 1))        # a tie waits for the dice
            log['marks'] = await k; m.cancel()
        if GAME == 'LightningRod':
            pay, hi, at = [], [], 0
            for x in range(-2000, 2001, 200):                   # the two highest places, 8 m apart: a ball on each
                for y in range(-2000, 2001, 200):
                    r = u.SystemLibrary.line_trace_single(S, V(x, y, 6000), V(x, y, 0), u.TraceTypeQuery.ECC_VISIBILITY if hasattr(u.TraceTypeQuery, 'ECC_VISIBILITY') else u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], u.DrawDebugTrace.NONE, True)
                    if r: hi.append((r.to_tuple()[4].z, r.to_tuple()[4]))
            hi.sort(key=lambda q: -q[0]); p1 = hi[0][1]; p2 = next(q[1] for q in hi if (q[1] - p1).length() > 800)
            log['peaks'] = r1(p1), r1(p2)
            while phase(S) == 1:
                if time.monotonic() - at > 1.5:
                    at = time.monotonic(); put2(C, p1 + V(0, 0, 60)); put2(S, p2 + V(0, 0, 60))
                p = points(S)
                if not pay or pay[-1][1] != p: pay.append((gsv('TimeLeft'), p, points(C)))
                await asyncio.sleep(.1)
            log['pays'] = pay
        await until(lambda: phase(S) == 2, 90)
        log['round_seconds'] = round(time.monotonic() - t0, 1)
        if len(set(points(S))) < 2: log['tie'] = True
        await after('')
    except Exception: log['stopped'] = traceback.format_exc()[-900:]
    finally:
        t.cancel()
    if MODE_ == 'full': log['music'] = music()
    return log
log = {}
CASES = EAR.split(',')
'''


def main():
    mode, game, tag = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'fix'
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'hook.py'
        p.write_text("MODE_, EAR = %r, %r\n" % (mode, sys.argv[4] if len(sys.argv) > 4 else "") + COMMON, 'utf-8')
        cmd = [sys.executable, str(HERE.parents[1] / 'mp_test/hud_shots.py'), game, '--tag', tag, '--at', '', '--hook', str(p), '--players', '2']
        sys.exit(subprocess.run(cmd).returncode)


if __name__ == '__main__':
    main()
