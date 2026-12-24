# Test the client-initiated tour, effect dice and landing feedback in both modes.
MODE = 0
log = []
async def until(test, timeout=40):
    for _ in range(int(timeout*20)):
        if test():
            return
        await asyncio.sleep(.05)
    raise AssertionError((log[-2:],gsv('Stage'),gsv('MovesLeft')))

async def captures(tag):
    for i,w in enumerate([srv(),client]):
        await shot(w,'spaces%d_%s_%s'%(MODE,tag,('host','client')[i]),1280)

settings=u.get_default_object(u.LevelEditorPlaySettings)
dims={n:gp(settings,n) for n in ('new_window_width','new_window_height','client_window_width','client_window_height')}
for n in dims:
    settings.set_editor_property(n,1280 if n.endswith('width') else 720)
await start_board_pie(2,MODE)
try:
    client=next(w for w in worlds() if w!=srv())
    g=gm()
    g.set_editor_property('bMinigames',False)
    g.set_editor_property('RollWait',45.)
    g.set_editor_property('ForkWait',.4)
    g.set_editor_property('JarWait',.5)
    await until(lambda:gsv('Stage')==12)
    await until(lambda:gsv('IntroEnd')>0 and gs().get_server_world_time_seconds()>=gsv('IntroEnd'),30)   # no tour during the fly-through
    await asyncio.sleep(.6)
    await key(client,['Q'])
    await until(lambda:gsv('TourSpot') is not None,3)
    for index in ([1,2,3,4,5,6,7,8,9,11] if MODE else range(1,11)):       # no mine cart on the loop
        await until(lambda:gp(g,'TourIndex')==index,6)
        await asyncio.sleep(1.7)
        log.append((index,gsv('EventText')))
        await captures('tour%02d'%index)
    await key(client,['Q'])
    await roll_for_order()
    await asyncio.sleep(.8)
    await captures('start')
    spaces=list(gp(g,'SpaceList'))
    dice=[[a for a in u.GameplayStatics.get_all_actors_of_class(w,u.Actor) if 'BoardDie' in a.get_class().get_name()] for w in (srv(),client)]
    for kind in [1,3,2,9,10,4,7,8,5,0]:
        await until(lambda:gsv('Stage')==1)
        player=gsv('TurnPlayer')
        sp=next(s for s in spaces if gp(s,'Kind')==kind and (kind!=2 or gp(s,'Index')>4))
        g.call_method('DevPlace',(player,sp))
        await asyncio.sleep(1.5)
        g.call_method('Land')
        last=None
        while gsv('Stage') not in (0,1):
            stage=gsv('Stage')
            snap=(stage,gsv('Dice') if stage==8 else None,gsv('PickResult') if stage==7 else None)
            if snap!=last:
                last=snap
                await asyncio.sleep(.25)
                log.append((kind,snap,gsv('MovesLeft'),[[gp(a,'Shown') for a in pair] for pair in dice]))
                if kind in (1,2,3,9,10,5,0) and not MODE:     # with cookie jars a boost can chain onto a die space
                    assert not any(gp(a,'Shown') for pair in dice for a in pair),log[-1]
                if stage==8 and snap[1]:
                    assert snap[1]==gp(g,'Amount')==gp(gs(client),'Dice')
                await captures('k%d_s%d_%s'%(kind,stage,snap[1] or snap[2] or 0))
            await asyncio.sleep(.06)
finally:
    stop_pie()
    for n,v in dims.items(): settings.set_editor_property(n,v)
log
