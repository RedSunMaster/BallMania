# Reconnect an observer while the active player buys. The new local jar must
# settle cleanly even when map loading takes longer than the remaining flight.
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
await start_board_pie(3,1,0,6)
try:
    g=gm()
    g.set_editor_property('RollWait',60.)
    await roll_for_order()
    g.call_method('ClearTurnTimers')
    p=gsv('TurnPlayer')
    h=srv()
    leaver=next(w for w in worlds() if w!=h and gp(gp(u.GameplayStatics.get_player_controller(w,0),'player_state'),'BallIndex')!=gp(p,'BallIndex'))
    other=next(w for w in worlds() if w not in (h,leaver))
    u.SystemLibrary.execute_console_command(leaver,'disconnect')
    await asyncio.sleep(2)
    assert len(gsv('Order'))==2
    returning=next(w for w in worlds() if w not in (h,other))
    space=gp(g,'SpaceList')[4]
    g.call_method('DevJar',(space,))
    g.call_method('DevPlace',(p,space))
    g.call_method('DevPurse',(p,15,0))
    g.call_method('DevPurse',(next(a for a in gsv('Order') if a!=p),28,0))
    g.call_method('UpdateRanks')
    g.call_method('AskJar',(p,))
    await asyncio.sleep(2.8)
    assert gp(p,'Standing')==2
    g.call_method('RequestJar',(p,1))
    await asyncio.sleep(.32)
    assert gp(p,'Jars')==0 and gp(gsv('Jar'),'InFlight')
    u.SystemLibrary.execute_console_command(returning,'open 127.0.0.1:17777')
    for _ in range(250):
        await asyncio.sleep(.05)
        if len(gsv('Order'))==3: break
    assert len(gsv('Order'))==3
    remaining=gsv('CookieUntil')
    await asyncio.sleep(3.6)
    assert gp(p,'Standing')==1 and gp(p,'Jars')==1
    result=[]
    for w in worlds():
        jar=gp(gs(w),'Jar')
        assert not gp(jar,'InFlight') and not gp(jar,'Cookie').is_visible()
        winner=next(a for a in gp(gs(w),'Order') if gp(a,'BallIndex')==gp(p,'BallIndex'))
        assert abs(gp(winner,'RowY'))<1
        result.append((w.get_name(),gp(winner,'Jars'),gp(winner,'RowY'),remaining))
finally:
    stop_pie()
result
