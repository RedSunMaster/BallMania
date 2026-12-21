# python Tools/mp_test/run.py Tools/mp_test/board_most_jars.py
# Run from the lobby. Exercise the actual menu, server travel and end-of-round
# checks, skipping the intervening rolls and minigames.
assert not worlds()
assert u.EditorLevelLibrary.get_editor_world().get_name() == 'Lobby'


async def press(name):
    await call_tool('WidgetExecutor.WidgetExecutorSubsystem.PressKey', request={'key': name})
    await asyncio.sleep(.12)


async def until(predicate, seconds=40):
    for _ in range(seconds * 10):
        if predicate():
            return
        await asyncio.sleep(.1)
    raise AssertionError('Timed out waiting for ' + str(predicate))


try:
    assert await start_pie(2)
    await asyncio.sleep(.8)
    pc = u.GameplayStatics.get_player_controller(srv(), 0)
    gi = u.GameplayStatics.get_game_instance(srv())
    pc.call_method('ToggleHostMenu')
    await asyncio.sleep(.5)
    gp(pc, 'HostMenu').call_method('ChooseMode', (4,))
    await asyncio.sleep(.2)
    for button in ['Gamepad_DPad_Right', 'Gamepad_DPad_Right', 'Gamepad_FaceButton_Bottom']:
        await press(button)
    assert gp(gi, 'BoardRounds') == 0
    for button in ['Down', 'Right', 'Right', 'Right', 'Enter', 'Up', 'Right', 'Enter']:
        await press(button)
        assert gp(gi, 'BoardRounds') or gp(gi, 'BoardJarTarget')
    assert gp(gi, 'BoardJarTarget') == 0 and gp(gi, 'BoardRounds') == 12
    assert 'THE CRATER' in gsv('Summary') and 'MOST COOKIE JARS' in gsv('Summary')
    pc.call_method('ToggleHostMenu')
    gm().call_method('StartMatch')
    await until(lambda: len(worlds()) == 2 and all('Board_MagmaLoop' in w.get_name() for w in worlds()))
    await asyncio.sleep(3)
    g = gm()
    if gsv('Phase') == 0:
        g.call_method('StartMatch')
        g.call_method('StartRound')
    await roll_for_order()
    assert (gsv('Mode'), gsv('JarTarget'), gsv('MaxRounds')) == (1, 0, 12)
    g.set_editor_property('bMinigames', False)
    a = gsv('TurnPlayer')
    b = next(t for t in gsv('player_array') if t != a)
    g.call_method('DevPurse', (a, 15, 3))
    g.call_method('DevPurse', (b, 99, 3))
    g.call_method('OpenJar')
    assert gp(a,'Jars')==3 and gsv('CookieUntil')>0
    await until(lambda: gsv('CookieUntil')==0)
    assert gp(a, 'Jars') == 4 and gsv('Stage') != 6
    for expected in range(2, 13):
        g.call_method('EndBoardRound')
        assert gsv('BoardRound') == expected and gsv('Phase') == 1
    g.call_method('EndBoardRound')
    await until(lambda: gsv('Phase') == 2)
    assert (gp(a, 'Placement'), gp(b, 'Placement')) == (1, 2)
    await asyncio.sleep(2.5)
    await shot(next(w for w in worlds() if w != srv()),'most_jars_final',1280)
    result = [gp(a, 'ResultText'), gp(b, 'ResultText')]
finally:
    stop_pie()
result
