"""Run in the Unreal editor with execute_python outside PIE. Call await render_cards(),
then previews() from catalogue.py to import. No map saves. Uses temporary staging.
render_cards(['ButtonIt']) renders only those. ButtonIt, RedRagRodeo, RockPaperStampede, GateCrashers, PolarShuffle and HeyPresto (23 December 2026) are made this way too.
"""
import asyncio, math, os, unreal as u
root=u.SystemLibrary.get_project_directory()
base='/Game/BallMania/'
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
V=u.Vector
def prop(obj,**values):
    for key,value in values.items(): obj.set_editor_property(key,value)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
names='LightningRod HighAndDry Sumo CookieCrumble HotCookie PinsVsBalls ZombieTag ButtonIt RedRagRodeo RockPaperStampede GateCrashers PolarShuffle HeyPresto DucksInARow Shunt CrateExpectations'.split()
def definition(key): return u.load_asset(base+'Minigames/Definitions/DA_MG_'+key)
def loadmap(key):
 path=definition(key).get_editor_property('MapPath')
 assert L.load_level(path)
def xyz(v):return tuple(round(getattr(v,k)) for k in 'xyz')
shots={
'LightningRod':((-3150,-1150,3450),(0,0,2370),71),
'HighAndDry':((-2150,-1890,3240),(210,0,2300),67),
'Sumo':((-1350,-815,2870),(0,0,2160),72),
'CookieCrumble':((-2150,850,3510),(0,0,1920),70),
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
    def piece(key,loc,scale,yaw=0,pitch=0,roll=0,paint=None):
        c=mesh(key,loc,scale)
        c.get_owner().set_actor_rotation(u.Rotator(roll=roll,pitch=pitch,yaw=yaw),False)
        for i,m in enumerate(paint or []):
            if m: c.set_material(i,m if isinstance(m,u.MaterialInterface) else u.load_asset(kit.replace('SM_','MI_Kit_')+m))
        return c
    def around(c,part,scale,yaw,key,**k):                        # a part of a Blueprint, placed as its actor would be turned and scaled
        o=u.MathLibrary.greater_greater_vector_rotator(V(*part)*scale,u.Rotator(yaw=yaw))
        return piece(key,(c[0]+o.x,c[1]+o.y,c[2]+o.z),scale,yaw,**k)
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
        # the rule in one picture (hills map): the highest ball is struck on the summit, the one just below is safe
        ball(0,450,2600,115)
        mesh('Storm_Bolt',(0,450,2905),13)
        ball(-235,115,2480,115,1)
        ball(-560,760,2392,115,2)
    if name=='Sumo':
        ball(-260,190,2000,165)
        ball(190,-220,2000,155,1)
    if name=='HotCookie':
        mesh('Bomb',(0,0,2210),9)
        ball(-610,48,2000,125,2)
        ball(230,-600,2000,120,1)
    if name=='CookieCrumble':
        mesh('Pickup_Cookie',(0,0,645),16)
    if name=='ZombieTag':
        ball(-610,50,2000,112,1)
        ball(-230,235,2000,130,3)
        a=spawn(u.PointLight,(-620,150,2570))
        c=a.light_component
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_light_color(u.LinearColor(.21,1,.55,1))
        c.set_intensity(45000)
    if name=='ButtonIt':
        # a red yarn ball about to flatten a ball that runs for it; the one that rammed it cheers behind, and a button shows what comes next
        wool=piece('Sewing_Yarn',(60,60,2230),1.15,yaw=25,roll=20)
        red=(1,.03,.05)
        for i,(m,k) in enumerate((('MI_BI_Wool',1),('MI_BI_Strand',.6))):
            mat=wool.create_dynamic_material_instance(i,u.load_asset(base+'Minigames/ButtonIt/'+m))
            mat.set_vector_parameter_value('Color',u.LinearColor(*[v*k for v in red],1))
            mat.set_vector_parameter_value('EmissiveColor',u.LinearColor(*[v*k for v in red],1))
            mat.set_scalar_parameter_value('EmissiveStrength',.5)
        ball(-300,-165,2000,88,1)
        ball(250,430,2000,88,0)
        piece('Sewing_Button',(-330,330,2006),3.2)
    if name=='RedRagRodeo':
        at,size,yaw=(20,235,2000+75*2.1),2.1,-98
        for part,key in (((0,0,0),'RodeoEnv_BullBody'),((102,0,45),'Rodeo_BullHead'),((-112,0,53),'Rodeo_BullTail')):
            around(at,part,size,yaw,key,pitch=-14 if 'Head' in key else 0)
        for part,pitch in (((-70,-32,4),-35),((-70,32,4),-20),((75,38,4),40),((75,-38,4),25)):
            around(at,part,size,yaw,'Rodeo_BullLeg',pitch=pitch)
        ball(-60,-330,2000,92,1)
        piece('Rodeo_RagPennant',(-60,-330,2000+92+58*92/25.),92/25.,yaw=90)
    if name=='PolarShuffle':
        # the slide: one ball on its way to a rival's stone, a rival at rest on the 3 beyond it
        ball(1990,-20,2000,66,0)
        stone=piece('Fjord_Stone',(2380,95,2000),1.5)
        cap=stone.create_dynamic_material_instance(stone.get_material_index('Cap'),u.load_asset(kit.replace('SM_','MI_Kit_')+'MilkWhite'))
        cap.set_vector_parameter_value('Color',u.LinearColor(*colours[1],1))
        ball(2860,330,2000,66,2)
    if name=='HeyPresto':
        # the lights have stopped: one ball is set, two fight over the other light
        hp=base+'Minigames/HeyPresto/'
        def light(x,y,ring,kind,col):                            # the game's own live spotlight, fed as BP_HP_Stage feeds it: ring, radius, kind, colour, mine
            c=mesh('',(x,y,2003),1)
            c.set_static_mesh(u.load_asset(hp+'SM_HP_Card'))
            c.set_material(0,u.load_asset(hp+'M_HP_Spot'))
            d=u.CustomPrimitiveData()
            d.set_editor_property('data',[float(v) for v in (ring,150,kind,*col,0)])
            c.set_editor_property('custom_primitive_data',d)     # the float setters are for play only
            for on in (False,True): c.set_visibility(on)         # sends it to the renderer
            c.get_owner().set_actor_scale3d(V(4,4,1))
        light(-330,-300,1,4,colours[0][:3])
        light(270,-270,.6,3,colours[1][:3])
        ball(-330,-300,2000,72,0)
        ball(235,-290,2000,72,1)
        ball(405,-215,2030,72,2)
    if name=='DucksInARow':
        # two lines: blue crosses at the back, red comes from the front with its own ducks, about to cut. Both balls keep inside the middle, as the briefing trims the sides
        def duck(x,y,yaw,col=None):
            c=piece('Bath_Duck',(x,y,2000),1,yaw)
            if col:
                mat=c.create_dynamic_material_instance(c.get_material_index('Tint'),u.load_asset(base+'Minigames/DucksInARow/MI_DR_Tint'))
                mat.set_vector_parameter_value('Color',u.LinearColor(*col,1))
            else: c.set_material(c.get_material_index('Tint'),u.load_asset(kit.replace('SM_','MI_Kit_')+'BathDuck'))
        ball(-40,420,2000,50,1)
        for i in range(5): duck(55+65*i,420+30*math.sin(i/1.6),180+12*math.cos(i/1.6),colours[1])
        ball(310,150,2000,50,0)
        for i in range(3): duck(310+.2*(92+65*i),150-.98*(92+65*i),102,colours[0])
        for x,y,yaw in ((60,120,200),(-70,560,150),(400,560,-30),(170,590,60)): duck(x,y,yaw)
    if name=='Shunt':
        # orange hits the wagon at the end of a run-up, blue comes the other way for the lever
        x,z=60,2002
        for key,up,over in (('Rail_Wagon',0,'RailOrange'),('Rail_WagonArrows',0,'RailOrange'),('Rail_LeverPad',217,None),('Rail_Lever',219,None)):
            c=piece(key,(x,0,z+up),1)
            if over: c.set_material(c.get_material_index('Chevron'),u.load_asset(kit.replace('SM_','MI_Kit_')+over))
        for bx,by,i,ring,paint in ((-350,30,2,'Team_Ring','RailOrange'),(-450,330,0,'Team_Ring','RailOrange'),(410,230,1,'Team_Spikes','RailBlue')):
            ball(bx,by,2000,50,i)
            c=piece(ring,(bx,by,2004),1.9)
            c.set_material(c.get_material_index('Fill'),u.load_asset(kit.replace('SM_','MI_Kit_')+paint))
    if name=='CrateExpectations':
        # stairs of crates in a flooding dock: blue holds a gold lid, red is on the way to shove it off, and the crane is bringing the next one. +X is on the left
        paint=lambda c,slot,m: c.set_material(c.get_material_index(slot),u.load_asset(kit.replace('SM_','MI_Kit_')+m))
        def crate(x,y,z,kind='Wood'):
            c=piece('Dock_Crate',(x,y,z),1)
            c.get_owner().set_actor_scale3d(V(1.154,1.154,1.231))
            for slot,dark in (('Wood',''),('Frame','Dark')): paint(c,slot,'DryDockCrate'+kind+dark)
        def lid(x,y,z,n):
            piece('DryDock_Lid',(x,y,z),1)
            piece('DryDock_LidNumber%d'%n,(x,y,z),1)
        for x,y,pile in ((300,0,['Wood']),(150,0,['Brick','Wood']),(0,0,['Wood','Teal','Wood']),(-150,0,['Teal','Wood','Brick','Wood']),(300,150,['Teal','Wood']),(150,150,['Wood','Brick']),(-300,0,['Wood','Teal'])):
            for i,kind in enumerate(pile): crate(x,y,2000+160*i,kind)
            piece('DryDock_FoamCell',(x,y,2071),1)
        piece('DryDock_Water',(0,0,2070),1)
        lid(-150,0,2640,4)
        fill=piece('DryDock_LidFill',(-150,0,2640),1)
        fill.get_owner().set_actor_scale3d(V(.72,.72,1))
        mat=fill.create_dynamic_material_instance(0,fill.get_material(0))
        for p in ('Color','EmissiveColor'): mat.set_vector_parameter_value(p,u.LinearColor(*colours[1],1))
        piece('DryDock_DropMarker',(300,150,2322),1)
        piece('DryDock_LidNumber3',(300,150,2316),1).get_owner().set_actor_scale3d(V(.72,.72,1))
        crate(300,150,2510,'Wood')
        lid(300,150,2670,3)
        piece('DryDock_Hook',(300,150,2828),1)
        c=piece('DryDock_Cable',(300,150,4828),1)
        c.get_owner().set_actor_scale3d(V(1.6,1.6,20))
        ball(-190,45,2648,38,1)
        ball(0,-10,2540,42,0)
    if name=='GateCrashers':
        # one gate on its way down the bridge, cut and rimmed as the game does it: yellow holes to roll through, blue ones to jump through
        import sys,importlib
        if root+'Tools' not in sys.path: sys.path.insert(0,root+'Tools')
        G=importlib.reload(importlib.import_module('gate_crashers_shapes'))
        x,size=150,52
        holes=(('Arch',-273,0),('Star',-92,250),('House',106,0),('Circle',265,254))
        wall=piece('GC_ShapeWall',(x,0,2000),1)
        for slot in range(3):
            mat=wall.create_dynamic_material_instance(slot,wall.get_material(slot))
            for i,(shape,y,z) in enumerate(holes): mat.set_vector_parameter_value('Hole%d'%i,u.LinearColor(y,z,1000*G.NAMES.index(shape)+size,1))
        for shape,y,z in holes: piece('GC_Rim_'+shape,(x,y,2000+z),1).get_owner().set_actor_scale3d(V(1,size/100,size/100))
        ball(x-10,-92,2250-34,34,2)
        ball(-20,-273,2000,44,1)
        ball(-70,160,2000,48,0)
    if name=='RockPaperStampede':
        # rock beats scissors: orange chases purple
        for x,y,kind,col in ((185,470,'Rock',(1,.5,.1)),(-215,520,'Scissors',(.6,.3,.9))):
            hop=2000+125+(35 if kind=='Rock' else 12)
            c=mesh('',(x,y,hop),125/50)
            mat=c.create_dynamic_material_instance(0,u.load_asset(base+'Art/Stylised/M_Ball'))
            mat.set_vector_parameter_value('Color',u.LinearColor(*col,1))
            mat.set_vector_parameter_value('Secondary',u.LinearColor(1,1,1,1))
            cap=piece('Stampede_Cap'+kind,(x,y,hop),125/25,yaw=90)
            for a in (c.get_owner(),cap.get_owner()): a.add_actor_world_rotation(u.Rotator(pitch=16),False,False)   # both lean into the run, to the left
shots.update(CrateExpectations=((-230,-1420,3330),(60,60,2470),52),Shunt=((-330,1330,2600),(20,-60,2160),60),DucksInARow=((170,-540,2420),(170,255,2015),54),HeyPresto=((-150,-1900,2860),(20,-470,2060),48),PolarShuffle=((1470,-330,2400),(2330,70,2040),58),GateCrashers=((-960,-150,2380),(150,0,2190),56),ButtonIt=((-1250,-260,2620),(0,40,2170),58),RedRagRodeo=((-1200,-10,2430),(0,20,2195),58),RockPaperStampede=((-20,1420,2700),(0,480,2125),58))
# in the editor both sizes of an arena show at once, with the props the game moves; a card shows the small arena without them
def unseen(name):
    if name not in ('ButtonIt','RedRagRodeo','RockPaperStampede','GateCrashers','PolarShuffle','HeyPresto','DucksInARow','Shunt','CrateExpectations'): return []
    return [a for a in actors.get_all_level_actors() if a.actor_has_tag('Extension') or a.actor_has_tag('ExtensionWall') or a.actor_has_tag('NoExtensionWall')
            or a.get_class().get_name() in ('BP_RRR_Bull_C','BP_RRR_Rag_C','BP_HP_Stage_C','BP_GC_Frame_C','BP_DR_Tub_C','BP_CE_Dock_C') or a.get_actor_label()=='SM_Rodeo_Post' or 'SM_Stampede_Case' in a.get_actor_label()]
shots.update(CookieCrumble=((-1820,790,1960),(0,0,440),71),PinsVsBalls=((-490,-570,2430),(1750,58,2130),62),ZombieTag=((-1880,920,2610),(-320,180,2190),69),HotCookie=((-2350,-1280,3130),(0,0,2230),65),LightningRod=((-1750,-250,2960),(0,400,2720),66))
# words on the finished picture, in the game's font: name -> ((place, text), ...)
numbers={}
def write_numbers(world,rt,name,loc,rot,fov,width):
    if name not in numbers: return
    f,r,z=u.MathLibrary.get_forward_vector(rot),u.MathLibrary.get_right_vector(rot),u.MathLibrary.get_up_vector(rot)
    canvas,size,context=u.RenderingLibrary.begin_draw_canvas_to_render_target(world,rt)
    # a throwaway copy of the font at a large size: canvas text is drawn at the font's own size and stretched
    sticker,font=u.load_asset(base+'UI/Style/F_Sticker'),u.new_object(u.Font)
    for p in ('font_cache_type','composite_font'): font.set_editor_property(p,sticker.get_editor_property(p))
    font.set_editor_property('legacy_font_size',int(width*.07))
    k=width/2/math.tan(math.radians(fov/2))
    for at,text in numbers[name]:
        d=V(*at)-loc
        x,y=width/2+k*d.dot(r)/d.dot(f),width*9/32-k*d.dot(z)/d.dot(f)
        scale=width*.1/max(canvas.clipped_text_size(font,text,u.Vector2D(1,1)).y,1)
        def put(dx,dy,colour): canvas.draw_text(font,text,u.Vector2D(x+dx,y+dy),u.Vector2D(scale,scale),colour,0,u.LinearColor(0,0,0,0),u.Vector2D(0,0),True,True,False,u.LinearColor(0,0,0,0))
        o=width*.006
        for i in range(24): put(o*math.cos(i*math.pi/12),o*math.sin(i*math.pi/12)+o*.35,u.LinearColor(.02,.008,.06,1))
        put(0,0,u.LinearColor(1,1,1,1))
    u.RenderingLibrary.end_draw_canvas_to_render_target(world,context)
async def capture(name,width=480,wait=.5):
 loadmap(name)
 hide=unseen(name)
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
    for a in hide: c.hide_actor_components(a)
    if name=='HeyPresto':                                        # a capture leaves out what is drawn after depth of field: the line, the rings, the footlights
        c.set_editor_property('show_flag_settings',[u.EngineShowFlagsSetting(show_flag_name=k,enabled=True) for k in ('SeparateTranslucency','DepthOfField')])
    await asyncio.sleep(wait)
    if name in ('DucksInARow','Shunt','CrateExpectations'):                          # came out plain white or black without being asked for: draw it by hand until the exposure settles
        prop(c,capture_every_frame=False,always_persist_rendering_state=True)
        for i in range(12):
            c.capture_scene()
            await asyncio.sleep(.1)
    if name in numbers:
        c.set_editor_property('capture_every_frame',False)
        c.capture_scene()
        write_numbers(world,rt,name,loc,rot,fov,width)
    folder=root+'Saved/Cards/' if width<1000 else root+'Imports/UI/Catalogue/'
    os.makedirs(folder,exist_ok=True)
    u.RenderingLibrary.export_render_target(world,rt,folder,'T_Card_'+name+'.png')
 finally:
    actors.destroy_actor(cam)
    for a in items: actors.destroy_actor(a)

async def render_cards(only=None):
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    original=editor.get_editor_world().get_path_name().split('.')[0]
    try:
        for name in only or names: await capture(name,1920,1.5)
    finally:
        L.load_level(original)
