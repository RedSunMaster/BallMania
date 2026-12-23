# The shared ball effects in the other games: boost, jump and roll once per map, runtime errors, then confetti and cost.
# python Tools/mp_test/run.py Tools/mp_test/ball_fx_games.py
import time
OUT = 'G:/Documents/Projects/BallMania/Saved/BallFX/shots/'; LOG = 'G:/Documents/Projects/BallMania/Saved/Logs/BallMania.log'
G = '/Game/BallMania/'
MAPS = [G + 'Minigames/HotCookie/HotCookie', G + 'Minigames/ZombieTag/ZombieTag', G + 'Minigames/MoleInOne/MoleInOne', G + 'Minigames/ShadeParade/ShadeParade', G + 'Maps/CookieCumble/CookieCrumble', G + 'Maps/Sumo/Sumo',
        G + 'Minigames/HighAndDry/HighAndDry', G + 'Minigames/Meltdown/Meltdown', G + 'Minigames/UpAndAway/UpAndAway', G + 'Minigames/RockPaperStampede/RockPaperStampede']
ONLY = None      # a list of map names to run just those
if ONLY: MAPS = [m for m in MAPS if m.rsplit('/', 1)[1] in ONLY]
res = {}
edw = lambda: u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_path_name().split('.')[0]


async def vp(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


async def ms(secs, each=None):
    n = 0; t0 = time.monotonic()
    while time.monotonic() - t0 < secs:
        if each: each()
        n += 1; await asyncio.sleep(0)
    return round(secs*1000/n, 2)
for m in MAPS:
    name = m.rsplit('/', 1)[1]
    if not u.EditorAssetLibrary.does_asset_exist(m): res[name] = 'no such map'; continue
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'unsaved map open'
    if edw() != m: L.load_level(m)
    size0 = os.path.getsize(LOG); out = res[name] = {}
    try:
        await start_pie(3 if name == 'UpAndAway' else 2, timeout=30); S = srv(); C = next(w for w in worlds() if w != S)
        if gp(gs(), 'LobbyOpen') is True: gm().call_method('StartMatch')
        await asyncio.sleep(0.4)
        if gsv('Phase') != 1: gm().call_method('StartRound')
        await asyncio.sleep(1.0)
        h = mypawn(S); f = u.GameplayStatics.get_player_controller(S, 0).get_control_rotation(); f = u.Rotator(0, 0, f.yaw).get_forward_vector() if hasattr(f, 'get_forward_vector') else h.get_actor_forward_vector()
        h.launch_character(f*900, True, False); h.call_method('PlayBoostFX'); t0 = time.monotonic()
        while time.monotonic() - t0 < 0.22: h.add_movement_input(f, 1.0); await asyncio.sleep(0)
        await vp(S, 'game_' + name); h.jump(); await asyncio.sleep(1.0)
        pools = [next((a for a in u.GameplayStatics.get_all_actors_of_class(w, u.Actor) if 'BP_BallFX' in a.get_class().get_name()), None) for w in (S, C)]
        out['ball'] = h.get_class().get_name(); out['puffs_host_client'] = [gp(p, 'Next') if p else None for p in pools]
        if name == 'Sumo':
            pool, l = pools[0], h.get_actor_location(); balls = [b for w in (S, C) for b in chars(w, 'Ball')]
            out['ms_idle'] = await ms(3)

            def load():
                # about 12 boosting balls' worth of puffs, plus streaks on every ball
                for k in range(3): pool.call_method('Puff', (V(l.x + (k*97 + load.n*31) % 400 - 200, l.y + (k*61 + load.n*53) % 400 - 200, l.z - 23), V(0, 0, 30), 15.0, 0.4))
                load.n += 1
                for b in balls: b.call_method('PlayBoostFX')
            load.n = 0
            out['ms_busy'] = await ms(3, load)
            pc = u.GameplayStatics.get_player_controller(S, 0); pc.call_method('ThrowConfetti'); a = gp(pc, 'Confetti').get_actor_location()
            await asyncio.sleep(0.5); out['confetti'] = r1(a)
            r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.Capture', world={'refPath': S.get_path_name()}, mode='Lit', options={'width': 1280, 'height': 720},
                                camera={'location': dict(x=a.x - 620.0, y=a.y, z=a.z + 200.0), 'rotation': dict(pitch=0.0, yaw=0.0, roll=0.0), 'fOV': 65.0})
            open(OUT + 'confetti.png', 'wb').write(base64.b64decode(r['image']['data']))
    except Exception as e: out['fail'] = repr(e)[:300]
    finally:
        stop_pie(2); await asyncio.sleep(0.6)
        with open(LOG, errors='replace') as fh:
            fh.seek(size0); out['errs'] = sorted({l.split('Error:')[-1].strip()[:200] for l in fh if 'Runtime Error' in l})[:4]
res
