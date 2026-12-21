# Main menu hover/selection test (21 December 2026). Paste as execute_python content with the
# MainMenu map in PIE (one standalone player). See Saved/plans/main_menu_focus.md, section 5.
import unreal as u, asyncio, base64, os

SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'plans/'
ROWS = ['HostButton', 'SoloButton', 'JoinButton', 'OptionsRow', 'QuitButton']


def menu():
    cls = u.load_class(None, '/Game/BallMania/UI/WBP_MainMenu.WBP_MainMenu_C')
    return next(o for o in u.ObjectIterator(cls) if 'Default__' not in o.get_name())


def gp(o, n):
    for k in (n, n[1:] if n.startswith('b') else n):
        try:
            return o.get_editor_property(k)
        except Exception:
            pass
    return 'ERR'


def state():
    m = menu()
    lit = [n for n in ROWS if gp(gp(m, n), 'bFocused') is True]
    return {'FocusIdx': gp(m, 'FocusIdx'), 'bKeyNav': gp(m, 'bKeyNav'), 'LitRow': gp(m, 'LitRow'), 'rim': lit}


async def refs():
    r = await call_tool('WidgetFinder.WidgetFinderSubsystem.Query', request={'query': 'and(under(name(Rail)), type(SObjectWidget))'})
    return {x['name']: x for x in r['results']}


async def hover(ref):
    return await call_tool('WidgetExecutor.WidgetExecutorSubsystem.Hover', request={'ref': ref})


async def move(x, y):
    return await call_tool('WidgetExecutor.WidgetExecutorSubsystem.MouseMove', request={'screenPosition': {'x': x, 'y': y}})


async def key(k):
    r = await call_tool('WidgetExecutor.WidgetExecutorSubsystem.PressKey', request={'key': k})
    return r


async def frames(n=6):
    for _ in range(n):
        await asyncio.sleep(0.03)


async def shot(name):
    w = u.EditorLevelLibrary.get_pie_worlds(False)[0]
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1280)
    os.makedirs(SHOTS, exist_ok=True)
    open(SHOTS + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
    return SHOTS + name + '.png'
