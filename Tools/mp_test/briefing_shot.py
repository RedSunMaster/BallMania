# Capture the pre-minigame briefing on the open minigame map at 1920x1080: host in the editor viewport plus one
# client in its own 1920x1080 window, which is the one captured.
# python Tools/mp_test/run.py Tools/mp_test/briefing_shot.py   (BRIEF_OUT may be set by a wrapper)
OUT = globals().get('BRIEF_OUT', 'G:/Documents/Projects/BallMania/Saved/Followup/briefing/')
os.makedirs(OUT, exist_ok=True)
st = u.get_default_object(u.LevelEditorPlaySettings)
keep = {k: st.get_editor_property(k) for k in ('client_window_width', 'client_window_height')}
name = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()
try:
    st.set_editor_property('client_window_width', 1920); st.set_editor_property('client_window_height', 1080)
    await start_pie(2, timeout=15)
    await asyncio.sleep(2.5)
    w = next(x for x in worlds() if not u.GameplayStatics.get_game_mode(x))
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1920)
    p = OUT + 'briefing_%s.png' % name
    open(p, 'wb').write(base64.b64decode(r['image']['data']))
    res = p
finally:
    stop_pie(2)
    for k, v in keep.items(): st.set_editor_property(k, v)
res
