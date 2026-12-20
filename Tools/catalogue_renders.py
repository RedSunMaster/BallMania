"""Run in the Unreal editor with execute_python outside PIE. Call await render_cards(),
then previews() from catalogue.py to import. No map saves. Uses temporary staging.
"""
import asyncio, os, unreal as u
root=u.SystemLibrary.get_project_directory()
base='/Game/BallMania/'
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
V=u.Vector
def prop(obj,**values):
    for key,value in values.items(): obj.set_editor_property(key,value)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
names='LightningRod HighAndDry Sumo Race CookieCrumble CookieRun HotCookie PinsVsBalls ZombieTag'.split()
def definition(key): return u.load_asset(base+'Minigames/Definitions/DA_MG_'+key)
def loadmap(key):
 path=definition(key).get_editor_property('MapPath')
 if key=='Race': path=base+'Minigames/Race/Courses/Race_Blueberry'
 assert L.load_level(path)
def xyz(v):return tuple(round(getattr(v,k)) for k in 'xyz')
shots={
'LightningRod':((-3150,-1150,3450),(0,0,2370),71),
'HighAndDry':((-2150,-1890,3240),(210,0,2300),67),
'Sumo':((-1350,-815,2870),(0,0,2160),72),
'Race':((-1930,-830,3240),(1200,250,2380),63),
'CookieCrumble':((-2150,850,3510),(0,0,1920),70),
'CookieRun':((-1560,660,3120),(0,0,2020),72),
'HotCookie':((-2480,-1520,3370),(0,0,2060),74),
'PinsVsBalls':((-1440,-340,2330),(1320,100,2020),66),
'ZombieTag':((-2270,1260,3080),(0,0,2110),73)}
kit=base+'Art/Stylised/Kit/SM_'
colours=[(1,.045,.08),(.01,.44,1),(1,.59,.01),(.04,.95,.48)]
def stage(name,items):
    def spawn(cls,loc):
        a=actors.spawn_actor_from_class(cls,V(*loc),u.Rotator(),transient=True)
        items.append(a)
        return a
    def mesh(key,loc,scale):
        a=spawn(u.StaticMeshActor,loc)
        c=a.static_mesh_component
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_static_mesh(u.load_asset(kit+key if key else '/Engine/BasicShapes/Sphere'))
        a.set_actor_scale3d(V(scale,scale,scale))
        return c
    def ball(x,y,z,r,i=0):
        c=mesh('',(x,y,z+r),r/50)
        mat=c.create_dynamic_material_instance(0,u.load_asset(base+'Art/Stylised/M_Ball'))
        mat.set_vector_parameter_value('Color',u.LinearColor(*colours[i],1))
        mat.set_vector_parameter_value('Secondary',u.LinearColor(1,1,1,1))
        mesh('Hat_'+['Crown','TopHat','Chef','Viking'][i],(x,y,z+r),r/25)
    if name=='HighAndDry':
        ball(-670,-420,2000,105,1)
        ball(565,0,2630,96)
    if name=='PinsVsBalls':
        for row in range(4):
            for j in range(row+1):
                mesh('Bowling_Pin',(2100+row*205,(j-row*.5)*230,2176),2)
        mesh('Bowling_Ball',(580,-100,2150),3)
    if name=='LightningRod':
        mesh('Storm_Bolt',(0,0,2640),13)
        ball(-1020,-920,2260,135,1)
        ball(-1020,740,2320,130)
    if name=='Sumo':
        ball(-260,190,2000,165)
        ball(190,-220,2000,155,1)
    if name=='HotCookie':
        mesh('Bomb',(0,0,2210),9)
        ball(-610,48,2000,125,2)
        ball(230,-600,2000,120,1)
    if name=='Race':
        ball(-510,-205,2400,112)
        ball(-300,175,2400,100,1)
    if name=='CookieCrumble':
        mesh('Pickup_Cookie',(0,0,645),16)
    if name=='CookieRun':
        for x,y in [(-700,-330),(-700,80),(-580,460)]:
            mesh('Pickup_Cookie',(x,y,2090),4.8)
    if name=='ZombieTag':
        ball(-610,50,2000,112,1)
        ball(-230,235,2000,130,3)
        a=spawn(u.PointLight,(-620,150,2570))
        c=a.light_component
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_light_color(u.LinearColor(.21,1,.55,1))
        c.set_intensity(45000)
shots.update(CookieCrumble=((-1820,790,1960),(0,0,440),71),PinsVsBalls=((-490,-570,2430),(1750,58,2130),62),ZombieTag=((-1880,920,2610),(-320,180,2190),69),HotCookie=((-2350,-1280,3130),(0,0,2230),65),LightningRod=((-3440,-1150,3370),(0,0,2510),70))
async def capture(name,width=480,wait=.5):
 loadmap(name)
 world=editor.get_editor_world()
 pos,target,fov=shots[name]
 loc=V(*pos)
 rot=u.MathLibrary.find_look_at_rotation(loc,V(*target))
 editor.set_level_viewport_camera_info(loc,rot)
 cam=actors.spawn_actor_from_class(u.SceneCapture2D,loc,rot,transient=True)
 items=[]
 try:
    stage(name,items)
    rt=u.RenderingLibrary.create_render_target2d(world,width,width*9//16,u.TextureRenderTargetFormat.RTF_RGBA8)
    prop(rt,target_gamma=2.2)
    c=cam.get_component_by_class(u.SceneCaptureComponent2D)
    prop(c,texture_target=rt,capture_source=u.SceneCaptureSource.SCS_FINAL_COLOR_LDR,fov_angle=float(fov),capture_every_frame=True)
    await asyncio.sleep(wait)
    folder=root+'Saved/Cards/' if width<1000 else root+'Imports/UI/Catalogue/'
    os.makedirs(folder,exist_ok=True)
    u.RenderingLibrary.export_render_target(world,rt,folder,'T_Card_'+name+'.png')
 finally:
    actors.destroy_actor(cam)
    for a in items: actors.destroy_actor(a)

async def render_cards():
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    original=editor.get_editor_world().get_path_name().split('.')[0]
    try:
        for name in names: await capture(name,1920,1.5)
    finally:
        L.load_level(original)
