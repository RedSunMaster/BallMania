# The HUD frame in Lightning Rod, one capture per kind of UI, from a client window at 1920x1080 into
# Saved/HUD/lightning-rod (22 December 2026). N = windows (2 or 6); SUFFIX goes on the names. Any other game: hud_shots.py
# python Tools/mp_test/run.py Tools/mp_test/lightning_hud_shots.py
import math, time
N = globals().get('N') or 2
SUFFIX = '' if N == 2 else '_%dp' % N
LAG = globals().get('LAG') or 0
PREFIX = globals().get('PREFIX') or 'v3_'   # the round of captures: v2 is the ring, place pill and strike meter, v3 sizes from content
OUT = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'HUD/lightning-rod/'
os.makedirs(OUT, exist_ok=True)
assert not worlds(), 'Another PIE session is running'
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unsaved editor map'
st = u.get_default_object(u.LevelEditorPlaySettings)
keep = {k: st.get_editor_property(k) for k in ('client_window_width', 'client_window_height')}
res, done = {}, set()


async def snap(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1920)
    open(OUT + PREFIX + name + SUFFIX + '.png', 'wb').write(base64.b64decode(r['image']['data']))
    done.add(name)


def frame(w):
    return next((x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if 'HudFrame' in x.get_class().get_name()), None)


async def once(name, cond, w):
    if name not in done and cond:
        await snap(w, name)
        return True


try:
    st.set_editor_property('client_window_width', 1920)
    st.set_editor_property('client_window_height', 1080)
    L.load_level('/Game/BallMania/Minigames/LightningRod/LightningRod')
    res['start'] = await start_pie(N, timeout=60)
    await asyncio.sleep(2)
    S = srv()
    W = [w for w in worlds() if w != S]
    C = W[0]
    if LAG:
        set_lag(LAG, False)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(0.9)
    await snap(C, '01_title')
    if gsv('Phase') != 1:
        gm().call_method('StartRound')
    t0 = time.monotonic()
    live = None
    boosted = 0
    seen = {}
    while time.monotonic() - t0 < 95:
        t = time.monotonic() - t0
        f, g = frame(C), gs(C)
        if not f or not g:
            await asyncio.sleep(0.05)
            continue
        ph = gp(g, 'Phase')
        if ph == 1 and live is None:
            live = t
        if live is not None and ph != 1:
            break
        if live is None:
            await asyncio.sleep(0.02)
            continue
        age = t - live
        # who stands where: the client takes a strike on the dome, then the host does while the client watches from the
        # terrace under it. Both copies are moved, so the client's own position is not corrected back
        early = 'struck' in seen
        others = [x for x in worlds() if x not in (S, C)]
        for i, w in enumerate(worlds()):
            p = mypawn(w)
            if not p or age < 2.2:
                continue
            on_top = (w == C and not early) or (w == S and early)
            spot = ((120, 0) if w == C else (430, 0)) if on_top else ((1050, 0) if w == C else (1050 + 90 * i, 700 + 150 * i) if w == S else (-1150, -600 + 300 * others.index(w)))
            want = gp(p, 'player_state').get_player_name()
            l = p.get_actor_location()
            if math.hypot(l.x - spot[0], l.y - spot[1]) > 260 and t > seen.get('m%d' % i, 0):
                seen['m%d' % i] = t + 1.2
                z = 3050 if on_top else 2650
                for ww in worlds():
                    for q in chars(ww, 'BP_LR_Ball'):
                        if pname(q) == want:
                            q.set_actor_location(u.Vector(spot[0], spot[1], z), False, True)
        c = mypawn(C)
        if early and c:
            u.GameplayStatics.get_player_controller(C, 0).set_control_rotation(u.Rotator(pitch=-6, yaw=180, roll=0))
        shown, charge, storm = gp(f, 'AlertShown') or '', gp(g, 'LocalCharge'), gp(g, 'StormPhase')
        if shown and shown not in seen.setdefault('alerts', []):
            seen['alerts'].append(shown)
        s0 = gp(f, 'StatusShown') or ''
        if s0.split(' ')[0] not in seen.setdefault('status', []):
            seen['status'].append(s0.split(' ')[0])
        if shown.startswith('STRUCK') and 'struck_at' not in seen:
            seen['struck_at'] = t
        if t - seen.get('struck_at', t) > 3:
            seen['struck'] = 1
        if 'struck_at' in seen and t - seen['struck_at'] < 3:
            seen.setdefault('marker', []).append((round(t - seen['struck_at'], 2), gp(f, 'MarkerOn'), round(gp(f, 'MarkerUntil') - gp(f, 'Now'), 2),
                                                  gp(f, 'BallSeen'), round(gp(f, 'MarkerAt').x), round(gp(f, 'MarkerAt').y), round(gp(f, 'MarkerLift')), round(f.get_editor_property('YouMarker').get_render_opacity(), 1), str(f.get_editor_property('YouMarker').get_visibility())[-14:]))
        m = f.get_editor_property('Meter')
        urge, flash, locked = gp(m, 'Urge'), gp(m, 'Flash'), gp(m, 'Locked')
        ring = gp(f.get_editor_property('BoostRing'), 'Fraction')
        many = gp(m, 'SeenCount') >= 2
        await once('02_play_start', age > 1.0, C)
        await once('03_boost_ready', age > 2.6 and ring >= 1, C)
        if not boosted and '03_boost_ready' in done:
            boosted = t
            res['boost_key'] = str(await key(C, ['LeftShift'], 0.1))[:60]
        await once('04_boost_recharging', 0.35 < ring < 0.8, C)
        await once('05_rest_prompts_faded', age > 9 and not shown and 0.1 < charge < 0.7 and gp(f, 'ValueAge') > 0.8, C)
        await once('06_meter_early', 0.08 < charge < 0.35 and age > 5, C)
        await once('07_meter_near_full', age > 5 and urge > 0.75 and not locked and charge < 1, C)
        await once('10_meter_strike', age > 5 and flash > 0.6 and not shown.startswith('STRUCK'), C)
        await once('11_meter_drain', age > 5 and charge < 0.05 and 0.3 < gp(m, 'Shown') < 0.9, C)
        await once('13_strike_warning', 'ROD' in shown and charge > 0.4, C)
        if many:
            await once('14_two_strikes', 0.4 < charge < 0.8, C)
            await once('15_two_strikes_pulsing', urge > 0.8 and charge < 1, C)
        await once('08_struck_stunned', shown.startswith('STRUCK') and s0.startswith('STUN') and gp(f, 'MarkerOn') and t - seen['struck_at'] > 0.25, C)
        balls = [p for p in (gp(g, 'StrikeBalls') or [])]
        since = g.get_server_world_time_seconds() - gp(g, 'StrikeAt')
        mine = any(b == c for b in balls)
        await once('09_zap_other_and_feed', balls and not mine and 0.1 < since < 0.7 and gp(g, 'StormPhase') in (0, 3, 4), C)
        if age > 8 and '16_scoreboard_12' not in done:
            f.call_method('DevFill', (12,))
            await asyncio.sleep(0.6)
            await snap(C, '16_scoreboard_12')
            f.call_method('DevFill', (0,))
        # nothing in the frame has a fixed size: pad icons, four and seven bolts, three digits and long names all have to fit
        if age > 40 and '19_gamepad' not in done and not shown:
            res['pad_key'] = str(await key(C, ['Gamepad_LeftX'], 0.1))[:60]
            await asyncio.sleep(0.3)
            await snap(C, '19_gamepad')
            for n, k in ((2, '20_two_bolts'), (4, '21_four_bolts'), (7, '22_seven_bolts')):
                f.call_method('DevStress', (n, 0, 0.0))
                await asyncio.sleep(0.12)
                await snap(C, k)
            f.call_method('DevStress', (0, 100, 0.0))
            await asyncio.sleep(0.5)
            await snap(C, '23_three_digits')
            f.call_method('DevStress', (0, 100, 1.5))
            rows = f.get_editor_property('Rows')
            col = u.LinearColor(0.1, 0.6, 0.6, 1)
            for i, words in enumerate(('BARTHOLOMEW THE GREAT', 'XXWWMMSUPERLONGSTEAMNAMEWWMMXX92')):
                rows.get_child_at(i).call_method('Fill', (i + 1, 1 - i, col, words, 128 - 31 * i, i == 0, False))
            f.call_method('PushFeed', ('BARTHOLOMEW THE GREAT STRUCK  -14', col))
            f.call_method('PushFeed', ('TEAL STRUCK  -1', col))
            f.call_method('PushAlert', ('A VERY LONG WARNING THAT HAS TO WRAP ONTO TWO LINES', gp(f, 'Pink'), 9, 1.5))
            await asyncio.sleep(0.2)
            await snap(C, '24_long_names')
            f.call_method('DevStress', (0, 0, 0.0))
            await key(C, ['LeftShift'], 0.1)
        if age > 36 and '17_host' not in done:
            await snap(S, '17_host')
        await asyncio.sleep(0.02)
    res['scores'] = {w.get_name(): [gp(frame(w), k) for k in ('MyBall', 'MyPts', 'MyPos', 'PlaceShown')] if frame(w) else None for w in worlds()}
    res['points'] = pts()
    await asyncio.sleep(2.5)
    await snap(C, '18_results')
    seen['marker'] = seen.get('marker', [])[::6]
    res['seen'] = seen
    res['done'] = sorted(done)
    res['frame_status'] = gp(frame(C), 'StatusShown') if frame(C) else None
finally:
    if worlds():
        stop_pie(2)
    for k, v in keep.items():
        st.set_editor_property(k, v)
res
