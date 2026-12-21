# python Tools/mp_test/run.py Tools/mp_test/board_race_default.py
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
    menu=gp(pc,'HostMenu')
    menu.call_method('ChooseMode',(3,))
    menu.call_method('EnterRules')
    await asyncio.sleep(.4)
    assert gp(gi,'BoardRounds')==9
    await shot(srv(),'race_default',1280)
    menu.call_method('ChooseMode',(4,))
    assert gp(gi,'BoardRounds')==12
    menu.call_method('ChooseMode',(3,))
    pc.call_method('ToggleHostMenu')
    gm().call_method('StartMatch')
    await until(lambda: len(worlds()) == 2 and all('Board_MagmaFoundry' in w.get_name() for w in worlds()))
    await asyncio.sleep(3)
    g = gm()
    if gsv('Phase') == 0:
        g.call_method('StartMatch')
        g.call_method('StartRound')
    await until(lambda: gsv('Stage') == 1)
    assert (gsv('Mode'),gsv('MaxRounds'))==(0,9)
    await asyncio.sleep(.5)
    await shot(next(w for w in worlds() if w!=srv()),'race_nine_client',1280)
finally:
    stop_pie()
'OK'
