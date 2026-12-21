# Prompt icon review captures (21 December 2026). exec(..., globals()) in execute_python content.
# PIE in a floating 1920x1080 window so captures are at full HD UI scale. Restore the play settings after.
import unreal as u, asyncio, base64, os

SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'PromptReview/'
PS = u.get_default_object(u.LevelEditorPlaySettings)


def worlds():
    return list(u.EditorLevelLibrary.get_pie_worlds(False))


async def start_hd(w=1920, h=1080):
    PS.set_editor_property('play_number_of_clients', 1)
    PS.set_editor_property('play_net_mode', u.PlayNetMode.PIE_STANDALONE)
    PS.set_editor_property('new_window_width', w)
    PS.set_editor_property('new_window_height', h)
    await call_tool('EditorToolset.EditorAppToolset.StartPIE', options={'playMode': 'PlayMode_InEditorFloating', 'warmupSeconds': 1.5})


def restore_settings():
    PS.set_editor_property('play_number_of_clients', 2)
    PS.set_editor_property('play_net_mode', u.PlayNetMode.PIE_LISTEN_SERVER)
    PS.set_editor_property('new_window_width', 1434)
    PS.set_editor_property('new_window_height', 1358)


async def shot(name, world=None):
    w = world or worlds()[0]
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1920)
    os.makedirs(SHOTS, exist_ok=True)
    open(SHOTS + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))
    return SHOTS + name + '.png'


def pc(w=None):
    return u.GameplayStatics.get_player_controller(w or worlds()[0], 0)


def set_device(device, w=None):
    """device: 'keyboard', 'xbox' or 'playstation'. Sets the controller's bUsingGamepad / PadGlyphs."""
    c = pc(w)
    c.call_method('DevSetDevice', (device,)) if False else None
    try:
        c.set_editor_property('bUsingGamepad', device != 'keyboard')
        c.set_editor_property('PadGlyphs', 1 if device == 'playstation' else 0)
        return 'set'
    except Exception as e:
        return 'ERR ' + str(e)[:120]


async def press(k):
    try:
        return await call_tool('WidgetExecutor.WidgetExecutorSubsystem.PressKey', request={'key': k})
    except Exception as e:
        return 'EXC ' + str(e)[:120]
