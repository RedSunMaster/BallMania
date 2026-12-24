# Exercise the client tour request, the real sequence and opening rolls.
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
settings=u.get_default_object(u.LevelEditorPlaySettings)
dims={k:gp(settings,k) for k in ('new_window_width','new_window_height','client_window_width','client_window_height')}
for k in dims:
    settings.set_editor_property(k,1280 if k.endswith('width') else 720)
await start_board_pie(2,1,3,12)
log=[]
try:
    client=next(w for w in worlds() if w!=srv())
    async def until(test, seconds=12):
        for _ in range(seconds*20):
            if test(): return
            await asyncio.sleep(.05)
        raise AssertionError((log,gsv('Stage')))
    await until(lambda:gsv('Stage')==12)
    await until(lambda:gsv('IntroEnd')>0 and gs().get_server_world_time_seconds()>=gsv('IntroEnd'),30)   # no tour during the fly-through
    await asyncio.sleep(.6)
    await key(client,['Q'])
    for index in [1,2,3,4,5,6,7,8,9,11]:
        await until(lambda:gp(gm(),'TourIndex')==index)
        await asyncio.sleep(1.55)
        space=gsv('TourSpot')
        assert space and gp(space,'Kind') not in (6,11)
        log.append((index,gp(space,'Index'),gsv('EventText')))
        await shot(client,'crater_tour_%02d'%index,1280)
    assert '15' in gsv('EventText')
    await until(lambda:gsv('Stage')==13)
    await asyncio.sleep(.85)
    await shot(srv(),'crater_opening_host',1280)
    await shot(client,'crater_opening_client',1280)
    await roll_for_order()
    await asyncio.sleep(.55)
    await shot(client,'crater_opening_turn',1280)
finally:
    stop_pie()
    for k,v in dims.items(): settings.set_editor_property(k,v)
log
