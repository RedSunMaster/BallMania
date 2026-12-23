# The briefing and the countdown's how-to card in every enabled minigame, in the client window at 1920x1080 (and what the
# host sees), into Saved/HelpText. Set GAMES to a list of names to do some of them.
# python Tools/mp_test/run.py Tools/mp_test/help_text_shots.py
GAMES = globals().get('GAMES') or ['CookieCrumble', 'Sumo', 'HotCookie', 'ZombieTag', 'LightningRod', 'HighAndDry',
                                  'RockPaperStampede', 'MoleInOne', 'ShadeParade', 'Meltdown', 'UpAndAway']
OUT = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()) + 'HelpText/'
os.makedirs(OUT, exist_ok=True)
assert not worlds(), 'Another PIE session is running'
assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'Unsaved editor map'
st = u.get_default_object(u.LevelEditorPlaySettings)
keep = {k: st.get_editor_property(k) for k in ('client_window_width', 'client_window_height')}


async def snap(w, name):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=1920)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


res = {}
try:
    st.set_editor_property('client_window_width', 1920)
    st.set_editor_property('client_window_height', 1080)
    for g in GAMES:
        path = u.load_asset('/Game/BallMania/Minigames/Definitions/DA_MG_' + g).get_editor_property('MapPath')
        L.load_level(path)
        assert u.EditorLevelLibrary.get_editor_world().get_path_name().startswith(path), path
        ok = await start_pie(3 if g == 'UpAndAway' else 2)
        await asyncio.sleep(2.5)
        host, client = srv(), next(w for w in worlds() if not u.GameplayStatics.get_game_mode(w))
        await snap(client, 'briefing_' + g)
        await snap(host, 'host_' + g)
        pc = [u.GameplayStatics.get_player_controller(w, 0) for w in (host, client)]
        res[g] = dict(ok=ok, time=gsv('TimeLeft'), jump=[gp(p, 'bCanJump') for p in pc], boost=[gp(p, 'bCanBoost') for p in pc])
        gm().call_method('StartMatch')
        await asyncio.sleep(1.5)
        client = next(w for w in worlds() if not u.GameplayStatics.get_game_mode(w))
        await snap(client, 'countdown_' + g)
        res[g]['after'] = (gsv('Phase'), gsv('LobbyOpen'))
        stop_pie(2)
        for _ in range(60):
            await asyncio.sleep(0.25)
            if not worlds():
                break
finally:
    if worlds():
        stop_pie(2)
    for k, v in keep.items():
        st.set_editor_property(k, v)
res
