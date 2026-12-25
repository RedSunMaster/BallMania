# The customise menu by its own keys, and every choice on the ball: python Tools/mp_test/run.py Tools/mp_test/customise_menu.py
# Play the Lobby first (start_pie); PART picks what to do, so each call stays short:
#   keys    all six tabs forwards and back on the host: right list, right number of tiles, last row reachable, DONE reachable,
#           what is equipped is what is saved, and the client sees it after closing
#   load    the look that was saved is the look a fresh read of the settings file gives
#   tour    one picture of the ball for every choice of TABS in Saved/Customise2/shots
# Equipping writes the player's Saved/SaveGames/Settings.sav: run() below keeps a copy first and `restore` puts it back.
import shutil, json, time
PART, TABS, FROM, COUNT = 'keys', (2,), 0, 99
SAV = 'G:/Documents/Projects/BallMania/Saved/SaveGames/Settings.sav'
KEEP = 'G:/Documents/Projects/BallMania/Saved/Customise2/test/Settings_before.sav'
OUT = 'G:/Documents/Projects/BallMania/Saved/Customise2/shots/'
LIST = ('Colours', 'PatternNames', 'HatNames', 'FaceNames', 'ExtraNames', 'TrailNames')
MINE = ('Colour', 'Pattern', 'HatIndex', 'FaceIndex', 'ExtraIndex', 'TrailIndex')
NEXT, PREV, ENTER, DOWN, UP, RIGHT, BACK, PAD_A = 0, 2, 15, 10, 9, 8, 18, 17
D = u.load_asset('/Game/BallMania/Customise/DA_Looks')


def pc(w): return u.GameplayStatics.get_player_controller(w, 0)


async def open_menu(w):
    c = pc(w)
    if not u.SystemLibrary.is_valid(gp(c, 'Customise')):
        c.call_method('OpenCustomise')
        await asyncio.sleep(2.5)
    return gp(c, 'Customise')


async def press(m, *keys):
    for k in keys:
        m.call_method('PressKey', (k, False))
        await asyncio.sleep(0.06)


async def shoot(w, name, res=1280):
    r = await call_tool('SceneCaptureToolset.SceneCaptureToolset.CaptureGameViewport', world={'refPath': w.get_path_name()}, maxResolution=res)
    open(OUT + name + '.png', 'wb').write(base64.b64decode(r['image']['data']))


def saved():
    s = u.GameplayStatics.load_game_from_slot('Settings', 0)
    return [gp(s, k) for k in ('LookColour', 'LookPattern', 'LookHat', 'LookFace', 'LookExtra', 'LookTrail')]


async def keys():
    out, host = {}, srv()
    m = await open_menu(host)
    for tab in range(6):
        assert gp(m, 'Tab') == tab, (tab, gp(m, 'Tab'))
        n = len(D.get_editor_property(LIST[tab]))
        await asyncio.sleep(0.15)
        shown = [t for t in gp(m, 'Tiles') if t.get_visibility() == u.SlateVisibility.VISIBLE]
        assert gp(m, 'Count') == n == len(shown), (LIST[tab], n, gp(m, 'Count'), len(shown))
        await press(m, *[DOWN] * (n // 4 + 2))
        assert gp(m, 'bOnDone'), 'DONE not reached on tab %d' % tab
        await press(m, UP)
        row = gp(m, 'Sel') // 4
        assert not gp(m, 'bOnDone') and row == (n - 1) // 4, ('last row', tab, gp(m, 'Sel'), n)
        if tab:
            await press(m, *[RIGHT] * 3)
            await press(m, ENTER if tab % 2 else PAD_A)
            assert gp(m, MINE[tab]) == gp(m, 'Sel'), ('not equipped', tab)
        await asyncio.sleep(0.6)
        await shoot(host, 'menu_tab%d' % tab)
        out[LIST[tab]] = (n, gp(m, 'Sel'), str(m.call_method('ItemLabel')))
        await press(m, NEXT)
    assert gp(m, 'Tab') == 0, 'tabs do not go round'
    await press(m, PREV); assert gp(m, 'Tab') == 5, 'back from the first tab'
    # COLOUR: any colour nobody else shows can be main; one that is taken becomes the trim and the next pick is the main colour again
    await press(m, NEXT)
    seat = lambda: gp(pc(host).get_editor_property('player_state'), 'BallIndex')
    was, n = seat(), len(D.get_editor_property('Colours'))
    taken = [gp(p, 'LookMain') for p in gs(host).get_editor_property('player_array') if p != pc(host).get_editor_property('player_state')]
    assert [i for i in range(n) if not m.call_method('CanBeMain', (i,))] == sorted(taken), ('taken', taken)
    free = next(i for i in (29, 23, 33) if i not in taken and i != gp(m, 'Colour'))
    if taken:
        main = gp(m, 'Colour')
        m.call_method('Equip', (taken[0],)); assert (gp(m, 'Colour'), gp(m, 'Secondary')) == (main, taken[0]), 'a taken colour'
        assert 'TAKEN' not in str(m.call_method('ItemLabel')), 'it is the trim now'
    m.call_method('Equip', (free,)); assert gp(m, 'Colour') == free, 'a new colour as main'
    await asyncio.sleep(.4); await shoot(host, 'menu_new_main')
    want = [gp(m, k) for k in MINE]
    await press(m, NEXT, NEXT); m.call_method('SetSel', (6,)); await asyncio.sleep(.3)       # trying on another hat, not equipped
    assert saved() == want, ('saved', saved(), want)
    stage = gp(m, 'Stage')
    await press(m, BACK)
    await asyncio.sleep(.1)
    assert gp(stage, 'Hat').get_editor_property('static_mesh') == D.get_editor_property('Hats')[want[2]], 'sinks in a hat that is not equipped'
    await asyncio.sleep(3)
    me = pc(host).get_editor_property('player_state').get_player_name()
    for w in worlds():
        ps = next(p for p in gs(w).get_editor_property('player_array') if p.get_player_name() == me)
        got = [gp(ps, k) for k in ('LookMain', 'LookPattern', 'LookHat', 'LookFace', 'LookExtra', 'LookTrail')]
        assert got == want, ('machine', w.get_name(), got, want)
        await shoot(w, 'after_%s' % ('host' if w == host else 'client'))
    assert seat() == was, 'the seat changed with the colour'
    return dict(ok=out, look=want)


async def tour():
    """The cursor goes over every choice, so the ball tries it on. Nothing is equipped or saved."""
    w = srv()
    m, t0, done = await open_menu(w), time.time(), []
    for tab in TABS:
        m.call_method('SetTab', (tab,))
        for i in range(FROM, min(FROM + COUNT, len(D.get_editor_property(LIST[tab])))):
            m.call_method('SetSel', (i,))
            await asyncio.sleep(0.9 if tab == 5 else 0.25)
            await shoot(w, 'try_%d_%02d' % (tab, i), 2200)
            done.append(i)
            if time.time() - t0 > 50: return dict(tab=tab, next=i + 1)
    return dict(done=len(done))


async def run():
    if PART == 'restore':
        shutil.copy2(KEEP, SAV); return 'settings file put back'
    if PART == 'load': return dict(file=saved())
    if PART == 'keys' and not os.path.exists(KEEP): shutil.copy2(SAV, KEEP)
    return await (keys() if PART == 'keys' else tour())


json.dumps(await run(), default=str)
