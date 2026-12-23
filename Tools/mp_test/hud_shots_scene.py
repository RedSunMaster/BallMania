# The part of hud_shots.py that runs in the editor. Not run by itself.
import ctypes
import math, re, time, traceback
ROOT = u.Paths.convert_relative_path_to_full(u.Paths.project_dir())
OUT = ROOT + 'Saved/HUD/games/%s/' % GAME          # never project_saved_dir(): a second editor has its own
os.makedirs(OUT, exist_ok=True)
assert not worlds(), 'Another PIE session is running'
assert KEEP or not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unsaved editor map'
LOG = max((os.path.join(d, f) for d in [u.Paths.convert_relative_path_to_full(u.Paths.project_log_dir())] for f in os.listdir(d)
           if re.match(r'BallMania(_\d+)?\.log$', f)), key=os.path.getmtime)
LOG0 = os.path.getsize(LOG)
res = {'game': GAME, 'files': []}
S = C = None
OTHERS = []


def frame(w=None):
    w = w or C
    return next((x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if gp(x, 'SeenPhase') != 'ERR' and gp(x, 'PlacePill') != 'ERR'), None)


def state(w=None):
    """What the frame shows on one machine: every named part that is visible, and the words in it."""
    f = frame(w)
    if not f:
        return None
    seen = {}
    for n in ('TitleBox ZoneScores ZoneTop TitlePill ClockPill MeterPill AlertText PlacePill WinPill ZoneFeed ZoneControls BoostGroup ZoneStatus '
              'ZoneRole ZoneSpectate DraftGroup YouMarker ValueText').split():
        p = gp(f, n)
        if p != 'ERR' and p and p.get_visibility() != u.SlateVisibility.COLLAPSED:
            seen[n] = 1
    for n in 'ScoreTitle ClockText AlertText PlaceText StatusText RoleTitle RoleText'.split():
        p = gp(f, n)
        if p != 'ERR' and p:
            seen[n] = str(p.get_text())
    seen['feed'] = list(gp(f, 'FText'))
    seen['rows'] = list(zip(gp(f, 'SBalls'), gp(f, 'SPts')))
    return seen


def call(w, event, *args):
    return frame(w).call_method(event, args)


async def snap(name, w=None):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': (w or C).get_path_name()}, maxResolution=1920)
    path = OUT + TAG + name + '.png'
    open(path, 'wb').write(base64.b64decode(r['image']['data']))
    res['files'].append(path)
    return path


async def until(fn, secs=10):
    t = time.monotonic()
    while time.monotonic() - t < secs:
        try:
            if fn():
                return True
        except Exception:
            pass
        await asyncio.sleep(0.05)
    return False


def pcs():
    """The host's copies of every player's controller, in player order."""
    return [p.get_owner() for p in gs(S).get_editor_property('player_array')]


def out(i):
    """Knock player i (0 is the host) out through the game mode, as a fall would."""
    gm().call_method('EliminatePlayer', (pcs()[i],))


async def hook():
    pass


#HOOK#


async def there(part, n):
    """Travel is done: every window is on the map and has its ball."""
    return await until(lambda: len(worlds()) == n and all(part in w.get_name() for w in worlds()) and all(mypawn(w) for w in worlds()), 40)

_st = u.get_default_object(u.LevelEditorPlaySettings)
_keep = {k: _st.get_editor_property(k) for k in ('client_window_width', 'client_window_height', 'play_number_of_clients')}
try:
    # Windows cuts a window down to the desktop, and the capture then comes out stretched: ask for the biggest 16:9 that
    # fits. The HUD scales with the window, so the layout is the one at 1920 x 1080
    _m = ctypes.windll.user32.GetSystemMetrics
    _fit = min(1.0, (_m(0) - 16) / 1920.0, (_m(1) - 80) / 1080.0)
    _st.set_editor_property('client_window_width', int(1920 * _fit))
    _st.set_editor_property('client_window_height', int(1080 * _fit))
    _map = str(u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + GAME).get_editor_property('MapPath')) if GAME != 'Template' else '/Game/BallMania/Minigames/Template/Template'
    _name = _map.split('/')[-1]
    if MODE == 'showdown':
        L.load_level('/Game/BallMania/Lobby/Lobby')
        await start_pie(N, timeout=40)
        await asyncio.sleep(1)
        u.GameplayStatics.get_game_instance(srv()).call_method('BeginMatch', (1, 2))
        u.SystemLibrary.execute_console_command(srv(), 'servertravel ' + _map)
        res['travelled'] = await there(_name, N)
    else:
        L.load_level(_map)
        assert u.EditorLevelLibrary.get_editor_world().get_name() == _name, 'The map did not open: ' + _map
        res['started'] = await start_pie(N, timeout=40)
    await asyncio.sleep(1.5)
    S = srv()
    _w = [w for w in worlds() if w != S]
    C, OTHERS = (_w[0] if _w else S), _w[1:]
    if LAG:
        set_lag(LAG, False)
    if gsv('LobbyOpen'):
        gm().call_method('StartMatch')
    await asyncio.sleep(1.0)
    await snap('0_countdown')
    res['countdown'] = state()
    _v = u.WidgetLayoutLibrary.get_viewport_size(C)
    res['window'] = '%d x %d%s' % (_v.x, _v.y, '' if abs(_v.x / _v.y - 16 / 9.0) < 0.03 else ' NOT 16:9, the captures are distorted')
    if gsv('Phase') != 1:
        gm().call_method('StartRound')
    res['in_play'] = await until(lambda: gp(gs(C), 'Phase') == 1, 15)
    _t0 = time.monotonic()
    for _i, _a in enumerate(AT):
        while time.monotonic() - _t0 < _a and gp(gs(C), 'Phase') == 1:
            await asyncio.sleep(0.03)
        await snap('%d_play_%gs' % (_i + 1, _a))
        res['play_%gs' % _a] = state()
    res['hook'] = await hook()
    if RESULTS:
        if gsv('Phase') == 1:
            gm().call_method('FinishMinigame')
        await until(lambda: gp(gs(C), 'Phase') == 2, 10)
        await asyncio.sleep(2.5)
        await snap('9_results')
        res['results'] = state()
except Exception as e:
    res['ERROR'] = traceback.format_exc()[-1500:]
finally:
    if worlds():
        stop_pie(2)
    for k, v in _keep.items():
        _st.set_editor_property(k, v)
await asyncio.sleep(1.0)
with open(LOG, encoding='utf-8', errors='replace') as f:
    f.seek(LOG0)
    _bad = [l.strip()[-330:] for l in f if 'Blueprint Runtime Error' in l or 'LogPython: Error' in l or 'Script Msg' in l and 'Error' in l]
_n = {}
for l in _bad:
    l = re.sub(r'^.*?(LogScript|PIE|LogBlueprint)', r'\1', l)
    _n[l] = _n.get(l, 0) + 1
res['blueprint_errors'] = _n or 'none'
res
