# Run via mp_test/run.py from a clean Lobby. MODE 0 checks the race.
import math,json
MODE = 1
PREFIX='puck'+str(MODE)
config=u.get_default_object(u.LevelEditorPlaySettings)
dims={k:gp(config,k) for k in ('client_window_width','client_window_height')}
assert not worlds() and not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
config.set_editor_property('client_window_width',1280)
config.set_editor_property('client_window_height',718)
samples=[]
meshes={}
def vec(v):return [v.x,v.y,v.z]
def getpucks(w):
    result=[]
    for a in u.GameplayStatics.get_all_actors_of_class(w,u.Actor):
        if 'BoardSpace' not in a.get_class().get_name():continue
        c=gp(a,'Mesh')
        if not c.static_mesh:continue
        m=c.static_mesh
        name=m.get_name().split('_')[-1]
        if name not in ['Blue','Loss','Red','Yellow','Cyan','Brown']:continue
        if name not in meshes:
            tops=[]
            for k in range(m.get_num_sections(0)):
                v,f,n,*_=u.ProceduralMeshLibrary.get_section_from_static_mesh(m,0,k)
                tops.extend([vec(pt) for pt,norm in zip(v,n) if 29<pt.z<30 and norm.z>.9 and pt.x<0])
            meshes[name]=tops
        result.append((a,c,name))
    return result
def sample(label):
    for w,tag,targets in machines:
        cam=u.GameplayStatics.get_player_camera_manager(w,0)
        r=cam.get_camera_rotation()
        values=[]
        for a,c,name in targets:
            rot=c.get_world_rotation()
            values.append([a.get_actor_label(),name,vec(c.get_world_location()),vec(c.get_world_scale()),rot.yaw,rot.pitch,rot.roll])
        samples.append([label,tag,vec(cam.get_camera_location()),r.yaw,r.pitch,r.roll,values])
try:
    await start_board_pie(2,MODE,3,6)
    g=gm()
    g.set_editor_property('bMinigames',False)
    g.set_editor_property('RollWait',180.)
    await roll_for_order()
    g.call_method('ClearTurnTimers')
    player=gsv('TurnPlayer')
    client=next(w for w in worlds() if w!=srv())
    machines=[(w,t,getpucks(w)) for w,t in ((srv(),'host'),(client,'client'))]
    spaces=list(gp(g,'SpaceList'))
    if MODE:
        byid={gp(a,'Index'):a for a in spaces}
        route=[byid[i] for i in [0,4,7,10,14,16,19,21,24,27,31,32,34,36,37,40,42,46,48,50,54,59,64,68,74,81,87]]
    else:
        lane=sorted([a for a in spaces if 'Main_' in a.get_actor_label()],key=lambda a:a.get_actor_label())
        route=lane[::2]+[a for a in spaces if 'Short_' in a.get_actor_label()][::2]
    assert len(route)>=20,len(route)
    await asyncio.sleep(2)
    for sp in route:
        g.call_method('DevPlace',(player,sp))
        await asyncio.sleep(1.05)
        label=sp.get_actor_label()
        sample(label)
        if (MODE and gp(sp,'Index') in (32,46,7,54)) or (not MODE and route.index(sp) in (2,7,12,18)):
            await shot(client,PREFIX+'_'+label,1280)
    start=byid[32] if MODE else lane[0]
    g.call_method('DevPlace',(player,start))
    await asyncio.sleep(1.1)
    g.call_method('Forward',('',1,''))
    g.call_method('BeginMove')
    for i in range(24):
        await asyncio.sleep(.05)
        if gsv('Stage')!=3:break
        sample('move'+str(i))
        if i==2:await shot(client,PREFIX+'_move',1280)
    with open(SHOTS+PREFIX+'.json','w') as fp:json.dump([meshes,samples],fp)
    result=(len(route),len(samples),[(t,len(a)) for w,t,a in machines],{k:len(v) for k,v in meshes.items()})
finally:
    if worlds():stop_pie()
    for k,v in dims.items():config.set_editor_property(k,v)
result
