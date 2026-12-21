# Verify standings on two machines, adding split seats after travel for 12.
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
settings=u.get_default_object(u.LevelEditorPlaySettings)
dims={k:gp(settings,k) for k in ('new_window_width','new_window_height','client_window_width','client_window_height')}
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())+'JarReview/'
report=[]
async def check_table(width, count):
    for k in dims:
        settings.set_editor_property(k,width if k.endswith('width') else width*9//16-2)
    assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    await start_board_pie(min(5,count),1,0,6)
    try:
        g=gm()
        g.set_editor_property('RollWait',90.)
        g.set_editor_property('bMinigames',False)
        await roll_for_order()
        g.call_method('ClearTurnTimers')
        seats=[w for w in worlds() if w!=srv()][1:]
        for i in range(count-5):
            u.GameplayStatics.create_player(seats[i%3],-1,True)
            await asyncio.sleep(.4)
        for _ in range(60):
            if len(gsv('Order'))==count: break
            await asyncio.sleep(.15)
        assert len(gsv('Order'))==count
        g.call_method('ClearTurnTimers')
        spaces=list(gp(g,'SpaceList'))
        for i,ps in enumerate(gsv('Order')):
            g.call_method('DevPurse',(ps,20+i,0 if i<2 else i//2))
            g.call_method('DevPlace',(ps,spaces[46] if ps==gsv('TurnPlayer') else spaces[0]))
        g.call_method('DevJar',(spaces[22],))
        g.call_method('UpdateRanks')
        g.call_method('AskFork',(spaces[46],))
        # Let the DevJar reveal finish so the fork and its prompt are visible.
        await asyncio.sleep(3.4)
        other=next(w for w in worlds() if w!=srv() and not u.GameplayStatics.get_player_controller(w,1))
        for world,tag in [(srv(),'host'),(other,'client')]:
            hud=gp(u.GameplayStatics.get_player_controller(world,0),'BoardHUD')
            rows=gp(hud,'JarRows')
            for i,ps in enumerate(gp(gs(world),'Order')):
                row=rows.get_child_at(i)
                assert int(str(gp(row,'Balance').get_text()))==20+i
                assert int(str(gp(row,'Total').get_text()))==gp(ps,'Jars')
                assert gp(ps,'Standing')==count-i
                assert abs(gp(ps,'RowY')-(66 if count>4 else 79)*(count-i-1))<1
            report.append(await shot(world,'table_%d_%d_%s'%(count,width,tag),width))
    finally:
        stop_pie()
        for k,v in dims.items(): settings.set_editor_property(k,v)
        for _ in range(120):
            await asyncio.sleep(.1)
            if not worlds():break

for width in (1280,1920):
    for count in (2,4,12):
        await check_table(width,count)
report
