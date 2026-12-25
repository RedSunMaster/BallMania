# Capture the pre-minigame briefing on the open minigame map at 1920x1080: host in the editor viewport plus one
# client in its own 1920x1080 window, which is the one captured.
# python Tools/mp_test/run.py Tools/mp_test/briefing_shot.py   (BRIEF_OUT may be set by a wrapper)
# A wrapper that puts BRIEF_MODES = (1, 2, 3) on top gets Sumo's briefing once for each match type instead (the host's BeginMatch from the lobby, then the
# travel): a picture each, and what the mode pill says on both machines. 4 is a minigame of a real board match, whichever comes, and must be alone.
OUT = globals().get('BRIEF_OUT', 'G:/Documents/Projects/BallMania/Saved/Followup/briefing/')
MODES = globals().get('BRIEF_MODES', ())
os.makedirs(OUT, exist_ok=True)
st = u.get_default_object(u.LevelEditorPlaySettings)
keep = {k: st.get_editor_property(k) for k in ('client_window_width', 'client_window_height')}
name = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()


async def shot(name):
    w = next(x for x in worlds() if not u.GameplayStatics.get_game_mode(x))
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1920)
    p = OUT + 'briefing_%s.png' % name
    open(p, 'wb').write(base64.b64decode(r['image']['data']))
    return p


def pill(w):
    """The mode pill of the briefing that is on this machine's screen, and the match type it read."""
    b = [x for x in u.WidgetLibrary.get_all_widgets_of_class(w, u.UserWidget, False) if x.get_class().get_name() == 'WBP_Briefing_C' and x.get_world() == w]
    return [gp(gs(w), 'MatchType')] + [str(gp(x, 'ModeText').get_text()) for x in b if gp(x, 'ModeText').is_visible()][-1:]


async def arrived(old):
    for _ in range(600):
        if len(worlds()) == 2 and all(old not in w.get_name() and hasattr(gs(w), 'get_editor_property') and mypawn(w) for w in worlds()):
            break
        await asyncio.sleep(0.1)
    await asyncio.sleep(3)


async def modes():
    out = {}
    if MODES[0] == 4:
        await start_board_pie(2, 0, 0, 3)
        await asyncio.sleep(1)
        await roll_for_order()
        gm().call_method('ClearTurnTimers')
        gm().call_method('EndBoardRound')
        await arrived('Board_')
        return {4: [await shot('mode4')] + [pill(w) for w in worlds()]}
    await start_pie(2, timeout=40)
    await asyncio.sleep(1)
    for t in MODES:
        u.GameplayStatics.get_game_instance(srv()).call_method('BeginMatch', (t, 3))
        here = srv().get_name()
        to = str(u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + ('Sumo' if 'Sumo' not in here else 'MoleInOne')).get_editor_property('MapPath'))
        u.SystemLibrary.execute_console_command(srv(), 'servertravel ' + to)
        await arrived(here.split('_')[-1])
        out[t] = [await shot('mode%d' % t)] + [pill(w) for w in worlds()]
    return out


try:
    st.set_editor_property('client_window_width', 1920); st.set_editor_property('client_window_height', 1080)
    if MODES:
        res = await modes()
    else:
        await start_pie(2, timeout=15)
        await asyncio.sleep(2.5)
        res = await shot(name)
finally:
    stop_pie(2)
    for k, v in keep.items(): st.set_editor_property(k, v)
res
