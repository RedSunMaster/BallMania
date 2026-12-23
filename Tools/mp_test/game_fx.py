# Each minigame's own effects, triggered on purpose and photographed as a sequence in slow motion.
# Set GAMES (names below) in front, or leave it for all:  python Tools/mp_test/run.py Tools/mp_test/game_fx.py
# Frames go to Saved/GameFX/shots/<TAG>/<game>_<step>.png. Shots are what the host's player sees unless a camera is given.
import time, math
TAG = globals().get('FX_TAG', 'before'); GAMES = globals().get('FX_GAMES', None)
OUT = 'G:/Documents/Projects/BallMania/Saved/GameFX/shots/%s/' % TAG; LOG = 'G:/Documents/Projects/BallMania/Saved/Logs/BallMania.log'
os.makedirs(OUT, exist_ok=True)
G = '/Game/BallMania/'; GS_ = u.GameplayStatics
res = {}


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


async def cam(w, name, at, off, fov=60.0):
    p = at + off; d = at - p
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world={'refPath': w.get_path_name()}, mode='Lit', options={'width': 1280, 'height': 720},
                        camera={'location': dict(x=p.x, y=p.y, z=p.z), 'rotation': dict(pitch=math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))), yaw=math.degrees(math.atan2(d.y, d.x)), roll=0.0), 'fOV': fov})
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


def slow(k):
    for w in worlds(): GS_.set_global_time_dilation(w, k)


def now(w=None): return GS_.get_time_seconds(w or srv())


async def at_times(times, shoot, t0=None):
    """Call shoot(label) at these game times after t0, slowed so each frame is close to its time."""
    t0 = now() if t0 is None else t0; got = []
    for t in times:
        lim = time.monotonic() + 20
        while now() - t0 < t and time.monotonic() < lim: await asyncio.sleep(0)
        got.append(round(now() - t0, 2)); await shoot('%03d' % round(t*100))
    return got


async def until(test, secs):
    lim = time.monotonic() + secs
    while time.monotonic() < lim:
        if test(): return True
        await asyncio.sleep(0.02)
    return False


def acts(w, name): return [a for a in GS_.get_all_actors_of_class(w, u.Actor) if a.get_class().get_name() == name + '_C']


async def hot(S, C, out):
    hotball = lambda: next((b for b in chars(S, 'HotCookie_Ball') if gp(b, 'Hot')), None)
    out['hot'] = await until(hotball, 8); b = hotball()
    await until(lambda: gp(b, 'Beat') != gp(b, 'SeenBeat'), 0.1); await vp(S, 'hot_tick'); await cam(S, 'hot_close', b.get_actor_location(), V(-210, 120, 90))
    await until(lambda: gp(b, 'Panic') is True, 15); await cam(S, 'hot_panic', b.get_actor_location(), V(-210, 120, 90))
    ok = await until(lambda: acts(S, 'BP_BombBlast'), 12); slow(0.12); out['blast'] = ok
    if ok:
        a = acts(S, 'BP_BombBlast')[0]; l = a.get_actor_location(); out['at'] = r1(l)
        t0 = now() - gp(a, 'Age')
        out['t'] = await at_times((0.05, 0.16, 0.3, 0.5, 0.8, 1.2), lambda n: cam(S, 'hot_blast_' + n, l, V(-900, 250, 420)), t0)
    slow(1); await until(lambda: hotball(), 8)
    ok = await until(lambda: gsv('bFinale') is True and acts(S, 'BP_BombBlast'), 25); out['finale'] = ok
    if ok:
        slow(0.3); out['tf'] = await at_times((0.1, 0.4, 0.9, 1.5, 2.1), lambda n: vp(S, 'hot_finale_' + n))


async def cookie(S, C, out):
    h = mypawn(S); l = h.get_actor_location()
    fl = sorted([a for a in acts(S, 'BP_BreakawayFloor') if a.get_actor_location().z < l.z], key=lambda a: (a.get_actor_location() - l).length())
    a = next(x for x in fl if (x.get_actor_location() - l).length() > 230); at = a.get_actor_location(); out['step'] = gp(a, 'crumbleStepTime')
    a.call_method('StartCrumbling'); t0 = now(); slow(0.35); st = out['step'] or 0.4
    out['t'] = await at_times([0.1, st*1.1, st*2.1, st*3.1, st*3.6, st*4.6], lambda n: cam(S, 'cookie_break_' + n, at, V(-420, 160, 300)), t0)
    slow(1); b = mypawn(C); sb = GS_.get_player_controller(S, 1).get_controlled_pawn()
    gm().call_method('StartFinale', (sb,)); await until(lambda: acts(S, 'BP_MilkSplash'), 4); out['splash'] = len(acts(S, 'BP_MilkSplash')); slow(0.4)
    out['ts'] = await at_times((0.05, 0.3, 0.7, 1.2, 1.9), lambda n: vp(S, 'cookie_splash_' + n))


async def shade(S, C, out):
    ok = await until(lambda: any(gp(d, 'StartTime') > 0 and gp(d, 'DrawClock') - gp(d, 'StartTime') > 1.0 for d in acts(S, 'BP_SP_Devil')), 50); out['devil'] = ok
    if ok:
        d = next(d for d in acts(S, 'BP_SP_Devil') if gp(d, 'StartTime') > 0 and gp(d, 'DrawClock') - gp(d, 'StartTime') > 1.0)
        await vp(S, 'shade_view'); await cam(S, 'shade_devil', d.get_actor_location() + V(0, 0, 120), V(-900, 0, 420)); await asyncio.sleep(0.3); await cam(S, 'shade_devil2', d.get_actor_location() + V(0, 0, 120), V(-600, 300, 200))
    h = mypawn(S)
    try: h.set_editor_property('bDizzy', True)
    except Exception: pass
    gsx = gs(); out['vars'] = [n for n in ('DizzyUntil', 'Dizzy', 'bDizzy') if gp(h, n) != 'ERR']


async def mole(S, C, out):
    m = next((x for x in acts(S, 'BP_MO_Mole') if gp(x, 'Stage') in (2, 3)), acts(S, 'BP_MO_Mole')[0]); at = m.get_actor_location(); h = mypawn(S)
    f = (at - h.get_actor_location()); out['stage'] = gp(m, 'Stage')
    await cam(S, 'mole_cup', at, V(-420, 160, 260)); slow(0.15); t0 = now(); h.call_method('SinkFX', (5, 0, 0, at))
    out['t'] = await at_times((0.03, 0.12, 0.25, 0.45, 0.75), lambda n: cam(S, 'mole_sink_' + n, at, V(-420, 160, 260)), t0)
    slow(1); ok = await until(lambda: any(gp(x, 'Stage') == 5 for x in acts(S, 'BP_MO_Mole')), 22)
    if ok:
        x = next(x for x in acts(S, 'BP_MO_Mole') if gp(x, 'Stage') == 5); await asyncio.sleep(0.4); await cam(S, 'mole_dig', x.get_actor_location(), V(-420, 160, 260))


async def melt(S, C, out):
    h = mypawn(S); g = gs(); c = gp(g, 'HoleCentre'); l = h.get_actor_location(); d = V(l.x - c.x, l.y - c.y, 0); d = d*(1/max(d.length(), 1))
    await vp(S, 'melt_view'); await cam(S, 'melt_over', V(c.x, c.y, l.z), V(-1100, 0, 900))
    h.set_actor_location(V(c.x + d.x*330, c.y + d.y*330, l.z), False, True); await asyncio.sleep(0.15); await cam(S, 'melt_heat', h.get_actor_location(), V(d.x*300, d.y*300, 160)); await vp(S, 'melt_near')
    out['sunk'] = await until(lambda: gp(h, 'bSinking') is True, 8); slow(0.3)
    out['t'] = await at_times((0.02, 0.2, 0.5, 0.9), lambda n: cam(S, 'melt_sink_' + n, V(c.x, c.y, l.z), V(-700, 0, 450)))
    slow(1); out['ember'] = await until(lambda: acts(S, 'BP_MD_Ember'), 5)
    for i in range(3):
        e = acts(S, 'BP_MD_Ember')
        if e: await cam(S, 'melt_ember_%d' % i, e[0].get_actor_location(), V(-500, 0, 150)); await asyncio.sleep(0.25)


async def zombie(S, C, out):
    await vp(S, 'zombie_view'); h = mypawn(S); at = h.get_actor_location(); await cam(S, 'zombie_human', at, V(-260, 120, 150))
    z = GS_.get_player_controller(S, 1).get_controlled_pawn(); z = next((b for b in chars(S, 'ZT_Ball') if gp(b, 'bZombie') is not True), h); at = z.get_actor_location(); gm().call_method('Infect', (z,)); slow(0.3)
    out['t'] = await at_times((0.05, 0.25, 0.6), lambda n: cam(S, 'zombie_turn_' + n, at, V(-260, 120, 150))); await vp(S, 'zombie_turned')


async def rps(S, C, out):
    await vp(S, 'rps_view'); out['ev'] = [n for n in ('Kind', 'TypeIndex', 'Hidden', 'Fade') if gp(mypawn(S), n) != 'ERR']


async def balloon(S, C, out):
    bs = acts(S, 'BP_UA_Basket'); lit = lambda: next((b for b in bs if any(c.get_name() == 'Flame' and c.is_visible() for c in b.get_components_by_class(u.StaticMeshComponent))), None)
    out['lit'] = bool(await until(lit, 25)); b = lit()
    if b:
        at = b.get_actor_location(); await cam(S, 'ua_flame', at + V(0, 0, 330), V(-420, 160, -60)); await vp(S, 'ua_view'); await cam(S, 'ua_wide', at + V(0, 0, 350), V(-1300, 400, 200))
        await until(lambda: gp(b, 'bLifted') is True, 8); await asyncio.sleep(0.6); await cam(S, 'ua_lift', b.get_actor_location() + V(0, 0, 250), V(-1100, 300, 100))
        await asyncio.sleep(3)
        for sb in acts(S, 'BP_UA_Sandbag'): out['bag'] = r1(sb.get_actor_location())


async def sumo(S, C, out):
    seg = acts(S, 'BP_SumoSegment'); h = mypawn(S).get_actor_location(); out['n'] = len(seg)
    s = max(seg, key=lambda a: a.get_actor_bounds(False)[0].length() if False else (a.get_actor_location() - V(0, 0, h.z)).length())
    ok = await until(lambda: any(gp(a, 'State') == 1 for a in seg), 30); out['warn'] = ok; hit = [a for a in seg if gp(a, 'State') == 1]
    if not hit: return
    at = hit[0].get_actor_bounds(False)[0]; o = at - V(0, 0, at.z); o = o*(1/max(o.length(), 1)); out['at'] = r1(at); out['ring'] = len(hit)
    off = V(o.x*1100, o.y*1100, 650)
    await cam(S, 'sumo_warn', at, off); await vp(S, 'sumo_warn_view'); await until(lambda: gp(hit[0], 'State') == 2, 12); slow(0.4)
    out['t'] = await at_times((0.4, 1.0, 1.4, 1.65, 1.9, 2.2), lambda n: cam(S, 'sumo_fall_' + n, V(at.x*1.3, at.y*1.3, 600), V(o.x*1300, o.y*1300, 700))); await vp(S, 'sumo_fall_view')


async def tide(S, C, out):
    g = gs(); h = mypawn(S)
    await until(lambda: gp(g, 'WavePhase') == 1, 25); await asyncio.sleep(0.8); await vp(S, 'tide_warn'); await until(lambda: gp(g, 'WavePhase') == 2, 12); slow(0.5); at = h.get_actor_location()
    t0 = now(); await vp(S, 'tide_rise0'); await cam(S, 'tide_crest', V(-1500, 0, 2000), V(1400, 500, 500))
    out['swept'] = await until(lambda: gp(h, 'Swept') is True, 8); at = h.get_actor_location(); out['at'] = r1(at)
    out['t'] = await at_times((0.02, 0.15, 0.4, 0.8), lambda n: cam(S, 'tide_swept_' + n, at, V(500, 250, 260))); await vp(S, 'tide_swept_view')
    slow(1); await until(lambda: gp(h, 'Swept') is False, 8); await asyncio.sleep(0.15); await vp(S, 'tide_back')


ALL = dict(hot=(G + 'Minigames/HotCookie/HotCookie', 3, hot), cookie=(G + 'Maps/CookieCumble/CookieCrumble', 2, cookie), shade=(G + 'Minigames/ShadeParade/ShadeParade', 2, shade),
           mole=(G + 'Minigames/MoleInOne/MoleInOne', 2, mole), melt=(G + 'Minigames/Meltdown/Meltdown', 2, melt), zombie=(G + 'Minigames/ZombieTag/ZombieTag', 2, zombie),
           rps=(G + 'Minigames/RockPaperStampede/RockPaperStampede', 2, rps), balloon=(G + 'Minigames/UpAndAway/UpAndAway', 3, balloon), sumo=(G + 'Maps/Sumo/Sumo', 2, sumo),
           tide=(G + 'Minigames/HighAndDry/HighAndDry', 2, tide))
assert not worlds(), 'PIE is running'
for k in GAMES or ALL:
    m, n, fn = ALL[k]; out = res[k] = {}
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'unsaved map open'
    if u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0] != m: L.load_level(m)
    size0 = os.path.getsize(LOG)
    try:
        await start_pie(n, timeout=30); S = srv(); C = next(w for w in worlds() if w != S)
        if gp(gs(), 'LobbyOpen') is True: gm().call_method('StartMatch')
        await asyncio.sleep(0.4)
        if gsv('Phase') != 1: gm().call_method('StartRound')
        await until(lambda: gsv('Phase') == 1, 12); await asyncio.sleep(0.8)
        await asyncio.wait_for(fn(S, C, out), 110)
    except Exception as e: out['fail'] = repr(e)[:400]
    finally:
        if worlds(): slow(1)
        stop_pie(2); await asyncio.sleep(0.8)
        with open(LOG, errors='replace') as fh:
            fh.seek(size0); out['errs'] = sorted({l.split('Error:')[-1].strip()[:200] for l in fh if 'Runtime Error' in l})[:4]
res
