# Deterministic client frames around collection, including the sorting transition.
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
settings=u.get_default_object(u.LevelEditorPlaySettings)
dims={k:gp(settings,k) for k in ('client_window_width','client_window_height')}
settings.set_editor_property('client_window_width',1280)
settings.set_editor_property('client_window_height',718)
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())+'JarReview/'
await start_board_pie(2,1,0,6)
try:
    g=gm()
    g.set_editor_property('RollWait',60.)
    await roll_for_order()
    g.call_method('ClearTurnTimers')
    p=gsv('TurnPlayer')
    c=next(w for w in worlds() if w!=srv())
    space=gp(g,'SpaceList')[4]
    g.call_method('DevJar',(space,))
    g.call_method('DevPlace',(p,space))
    g.call_method('DevPurse',(p,15,0))
    g.call_method('DevPurse',(next(a for a in gsv('Order') if a!=p),28,0))
    g.call_method('UpdateRanks')
    g.call_method('AskJar',(p,))
    await asyncio.sleep(3)
    await shot(c,'after',1280)
    g.call_method('RequestJar',(p,1))
    row=gp(gp(u.GameplayStatics.get_player_controller(c,0),'BoardHUD'),'JarRows').get_child_at(list(gsv('Order')).index(p))
    result=[]
    host=srv()
    start=u.GameplayStatics.get_time_seconds(host)
    for age,label in [(.31,'early'),(1.10,'peak'),(1.30,'burst'),(1.57,'spray'),(2.04,'hang'),(3.15,'dive'),(3.39,'catch'),(4.0,'sorted'),(5.1,'after_wide')]:
        while u.GameplayStatics.get_time_seconds(host)-start<age:
            await asyncio.sleep(.005)
        result.append((label,str(gp(row,'Total').get_text()),gp(p,'Jars'),gp(p,'RowY')))
        if label in ('early','peak','spray','hang','dive'):
            for peer in (host,c):
                assert gp(gp(gs(peer),'Jar'),'Filling').is_visible()==(label in ('early','peak')),label
        await shot(c,label,1280)
    assert [r[1] for r in result]==['0']*6+['1']*3,result
    assert result[0][3]>46 and result[-1][3]<1,result
finally:
    stop_pie()
    for k,v in dims.items(): settings.set_editor_property(k,v)
result
