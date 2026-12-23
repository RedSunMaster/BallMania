# The HUD frame leaves other games alone: High and Dry (score) and Sumo (elimination) keep the shared HUD, and Lightning
# Rod works in a showdown and as a board minigame. Host + clients, captures in Saved/HUD/regression (22 December 2026).
# python Tools/mp_test/run.py Tools/mp_test/hud_regression.py
import ctypes
OUT = u.Paths.convert_relative_path_to_full(u.Paths.project_dir()) + 'Saved/HUD/regression/'
os.makedirs(OUT, exist_ok=True)
CASES = globals().get('CASES') or ['HighAndDry', 'Sumo', 'showdown', 'board']
assert not worlds(), 'Another PIE session is running'
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unsaved editor map'
st = u.get_default_object(u.LevelEditorPlaySettings)
keep = {k: st.get_editor_property(k) for k in ('client_window_width', 'client_window_height')}
res = {}


async def snap(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1920)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


def client():
    return next(w for w in worlds() if not u.GameplayStatics.get_game_mode(w))


def huds(w):
    out = {}
    for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False):
        n = x.get_class().get_name()
        if n.startswith(('WBP_HudFrame', 'WBP_ScoreHUD', 'WBP_MinigameHUD')) and x.is_in_viewport():
            out[n] = out.get(n, 0) + 1
            for part in ('TitleBox', 'ClockPill', 'InfoPanel', 'BoardCard', 'BoostBar', 'BoostText', 'HowCard', 'PopText'):
                try:
                    if n.startswith('WBP_HudFrame'):
                        continue
                    if x.get_editor_property(part).is_visible():
                        out.setdefault('old', []).append(part)
                except Exception:
                    pass
    return out


async def play(name):
    """Release the ready check, then capture the countdown and five seconds of play."""
    await asyncio.sleep(2)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1.0)
    if gsv('Phase') == 0:
        await snap(client(), name + '_countdown')
        res[name + '_count'] = huds(client())
    for i in range(300):
        if gsv('Phase') == 1:
            break
        if i == 20:
            gm().call_method('StartRound')
        await asyncio.sleep(0.1)
    await asyncio.sleep(5)
    await snap(client(), name + '_play')
    res[name] = dict(type=gsv('MatchType'), hud=[huds(w) for w in worlds()], phase=gsv('Phase'))


async def finish(name):
    # different scores, or the results wait for tied players to throw their dice
    for c in gm().get_components_by_class(u.ActorComponent):
        if 'BP_MGModule_Score' in c.get_class().get_name():
            for i, pc in enumerate(u.GameplayStatics.get_all_actors_of_class(srv(), u.PlayerController)):
                c.call_method('AddScore', (pc, 100 * (i + 1)))
    await asyncio.sleep(0.3)
    gm().call_method('FinishMinigame')
    for _ in range(100):
        await asyncio.sleep(0.1)
        if gsv('Phase') == 2:
            break
    await asyncio.sleep(2.5)
    await snap(client(), name + '_results')
    res[name + '_results'] = (gsv('Phase'), huds(client()), [gp(p, 'MatchPoints') for p in gs().get_editor_property('player_array')])


async def end():
    if worlds():
        stop_pie(2)
        for _ in range(80):
            await asyncio.sleep(0.25)
            if not worlds():
                return


async def travelled(part, n):
    for _ in range(300):
        await asyncio.sleep(0.1)
        try:
            if len(worlds()) == n and all(part in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()):
                return True
        except Exception:
            pass
    return False


LR = '/Game/BallMania/Minigames/LightningRod/LightningRod'
try:
    # the biggest 16:9 that fits the desktop: a window Windows has cut down is captured stretched
    _m = ctypes.windll.user32.GetSystemMetrics
    _fit = min(1.0, (_m(0) - 16) / 1920.0, (_m(1) - 80) / 1080.0)
    st.set_editor_property('client_window_width', int(1920 * _fit))
    st.set_editor_property('client_window_height', int(1080 * _fit))
    for c in CASES:
        try:
            if c == 'showdown':
                L.load_level('/Game/BallMania/Lobby/Lobby')
                await start_pie(3)
                await asyncio.sleep(1)
                u.GameplayStatics.get_game_instance(srv()).call_method('BeginMatch', (1, 2))
                u.SystemLibrary.execute_console_command(srv(), 'servertravel ' + LR)
                res['showdown_travel'] = await travelled('LightningRod', 3)
                await play('showdown')
                await finish('showdown')
            elif c == 'board':
                await start_board_pie(3, mode=1, jars=3, rounds=2)
                await roll_for_order()
                # the board's own travel, with Lightning Rod as the pick: the real end of a round, then the map swapped
                gm().call_method('ClearTurnTimers')
                gm().call_method('EndBoardRound')
                for _ in range(300):
                    await asyncio.sleep(0.1)
                    try:
                        n = srv().get_name()
                    except StopIteration:
                        continue
                    if n != 'Transition' and 'Board_' not in n and all(n in w.get_name() for w in worlds()) and len(worlds()) == 3:
                        break
                res['board_first_pick'] = n
                if 'LightningRod' not in n:
                    await asyncio.sleep(2)
                    u.SystemLibrary.execute_console_command(srv(), 'servertravel ' + LR)
                    res['board_travel'] = await travelled('LightningRod', 3)
                await play('board')
                await finish('board')
                back = False
                for _ in range(500):
                    await asyncio.sleep(0.1)
                    try:
                        if 'Board_' in srv().get_name() and len(worlds()) == 3 and all('Board_' in w.get_name() for w in worlds()):
                            back = True
                            break
                    except StopIteration:
                        pass
                await asyncio.sleep(4)
                res['board_back'] = (back, [huds(w) for w in worlds()])
                await snap(client(), 'board_back')
            else:
                L.load_level(u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + c).get_editor_property('MapPath'))
                await start_pie(2)
                await play(c)
                await finish(c)
        except Exception as e:
            res[c + '_ERR'] = repr(e)[:400]
        await end()
        await asyncio.sleep(1)
finally:
    if worlds():
        stop_pie(2)
    for k, v in keep.items():
        st.set_editor_property(k, v)
res
