# Capture the real client viewport on a 25 Hz timeline. t.OverrideFPS sets
# game-time delta independently of readback/PNG encoding cost.
import json
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
settings=u.get_default_object(u.LevelEditorPlaySettings)
dims={k:gp(settings,k) for k in ('client_window_width','client_window_height')}
settings.set_editor_property('client_window_width',960)
settings.set_editor_property('client_window_height',538)
SHOTS = u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir())+'JarReview/frames/'
old=u.SystemLibrary.get_console_variable_float_value('t.OverrideFPS')
await start_board_pie(2,1,0,6)
try:
    host=srv()
    c=next(w for w in worlds() if w!=host)
    g=gm()
    g.set_editor_property('RollWait',60.)
    await roll_for_order()
    g.call_method('ClearTurnTimers')
    p=gsv('TurnPlayer')
    other=next(a for a in gsv('Order') if a!=p)
    for player,hat,pattern,trim in [(p,4,7,3),(other,10,3,6)]:
        pc=next(ctrl for ctrl in u.GameplayStatics.get_all_actors_of_class(host,u.PlayerController) if gp(ctrl,'player_state')==player)
        pc.call_method('Server_SetLook',(gp(player,'BallIndex'),trim,pattern,hat,0,0,0))
    space=gp(g,'SpaceList')[4]
    g.call_method('DevJar',(space,))
    g.call_method('DevPlace',(p,space))
    g.call_method('DevPurse',(p,27,2))
    g.call_method('DevPurse',(other,32,2))
    g.call_method('UpdateRanks')
    g.call_method('AskJar',(p,))
    await asyncio.sleep(2.8)
    u.SystemLibrary.execute_console_command(host,'t.OverrideFPS 100')
    await asyncio.sleep(.12)
    now=lambda:u.GameplayStatics.get_time_seconds(host)
    start=now()
    times=[]
    for frame in range(130):
        while now()-start < frame*.04-.002:
            await asyncio.sleep(.001)
        if frame==41:
            g.call_method('RequestJar',(p,1))
        times.append(round(now()-start,5))
        await shot(c,'%04d'%frame,960)
    with open(SHOTS+'times.json','w') as f:json.dump(times,f)
    assert all(abs(t-i*.04)<.0001 for i,t in enumerate(times)),times
    assert gp(p,'Jars')==3
    result=(times[:12],times[-5:],max(abs(t-i*.04) for i,t in enumerate(times)),gp(p,'Jars'))
finally:
    u.SystemLibrary.execute_console_command(host,'t.OverrideFPS '+str(old))
    stop_pie()
    for k,v in dims.items(): settings.set_editor_property(k,v)
result
