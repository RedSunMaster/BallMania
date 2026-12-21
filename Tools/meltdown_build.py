"""Meltdown. Run with ordinary Python for the plan and painted edge audit.
In Unreal call build() only on the saved, prepared Meltdown level outside PIE.
"""
import ast
import math
from collections import Counter
from pathlib import Path
import random

ROOT = '/Game/BallMania/'
MG = ROOT+'Minigames/'
MD = MG+'Meltdown/'
MAP = MD+'Meltdown'
KIT = ROOT+'Art/Stylised/Kit/'
TAG = 'MD_Generated_v1'
FLOOR = 2000
CHIMNEY = (2850, 45)
GEARS = (10, 100, 190, 280)
TRIM = ('SM_Foundry_Apron', 'SM_Foundry_TapPool', 'SM_Foundry_DriveBase', 'SM_Foundry_Trunnion')
SHAFT_TOP = -120*math.tan(math.radians(20))


def polar(radius, angle, height=0):
    a = math.radians(angle)
    return radius*math.cos(a), radius*math.sin(a), FLOOR+height


STARTS = [polar(1700, i*30, 92) for i in range(12)]


def foundry_grid():
    """Extract the pure grid generator without importing Blender or guessing a regular polygon.
    Each outward unit normal and apothem describes one half-plane after FBX Y inversion.
    """
    src = Path(__file__).parent/'blender/assets/foundry.py'
    tree = ast.parse(src.read_text(encoding='utf8'))
    start,end = [next(n.lineno for n in tree.body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id",None)==key) for key in ("FLOOR_R","GRID_SEED")]
    tree.body = [n for n in tree.body if (isinstance(n, ast.Assign) and start <= n.lineno <= end)
                 or (isinstance(n, ast.FunctionDef) and n.name in ('polar','floor_grid','crack_w','zone'))]
    env = dict(math=math, random=random)
    exec(compile(tree,str(src),'exec'),env)
    rings,rows = env['floor_grid']()
    return rings, rows, tuple(env[n]*100 for n in ('LIP_R','LIP_WIDE_R','MID_R'))


def painted_edges():
    rings,rows,radii=foundry_grid()
    result = {}
    for r in radii:
        k = next(i for i,row in enumerate(rows) if row['kind']=='crack' and row['r'][0]*100==r)
        pts = [(100*x,-100*y) for x,y in rings[k]]
        edges = []
        for (x,y),(xx,yy) in zip(pts,pts[1:]+pts[:1]):
            nx,ny = (yy-y)*-1,xx-x
            length = math.hypot(nx,ny)
            nx,ny = nx/length,ny/length
            d = nx*x+ny*y
            assert .98*r < d <= r and max(nx*a+ny*b-d for a,b in pts)<1e-5
            edges.append((nx,ny,d))
        result[r] = edges
    return result


def plan():
    rng = random.Random(507)
    items = []
    def add(name, pos, yaw=0, scale=1, group='Works', **opts):
        path = name if name.startswith('/') else KIT+'SM_'+name
        if name in ('Foundry_Floor','Foundry_Collar'):
            opts['slot']=('Lip', MD+'MI_MD_'+('Lip' if name.endswith('Floor') else 'Collar'))
        if name in ('Foundry_Apron','Foundry_TapPool','Magma_Crucible'):
            opts['slot']=('Lava', MD+'MI_MD_Metal')
            opts['second']=('LavaHot' if name=='Magma_Crucible' else 'Heat', MD+'MI_MD_Stream')
        if name=='Magma_Smelter': opts['slot']=('Glow',MD+'MI_MD_Stream')
        if isinstance(scale,(int,float)):
            scale = (scale,)*3
        items.append((path,pos,yaw,scale,group,opts))
    for key,dz in [('Floor',0),('Collar',0),('Shaft',SHAFT_TOP),('TapPool',SHAFT_TOP-600)]:
        add('Foundry_'+key,polar(0,0,dz),group='Arena',solid=True)
    for angle in range(0,360,30):
        add(MD+'SM_MD_Wall',polar(0,0),angle,group='Arena',solid=True)
    # The detailed wall blocks at its mesh. Extend only above the cap to contain launches.
    for a in range(0,360,15):
        add('/Engine/BasicShapes/Cube',polar(2050,a,300),a,(1,5.55,2),group='Limits',wall=True)
    add('Foundry_Chimney',polar(*CHIMNEY),225)
    add('Foundry_Apron',polar(0,0),group='Shelf')
    for a in GEARS:
        add('Foundry_DriveBase',polar(2890,a),a+90)
    # The apron carries the machinery. Break up the ragged outer edge with boulders.
    for i in range(60):
        a = i*6
        add('Magma_Rock_A',polar(3970+rng.uniform(-115,105),a,-650),a+rng.uniform(-135,135),
            (rng.uniform(2.3,3.9),rng.uniform(2.9,4.2),rng.uniform(3.6,5.8)),'Caldera')
        if i%5==0:
            add('Magma_Rock_C',polar(3520,a+3,-23),a+49,1.45,'Caldera')
            add('Magma_Rock_A',polar(3440,a+6,-18),a+66,1.1,'Caldera')
        if i%5==1:
            add('Magma_Columns',polar(3460,a,-38),a,(1.07,1.12,rng.uniform(.73,1.36)),'Caldera')
        if i%4==2:
            radius = 3000 if abs((a+17+45)%90-45)<11 else 2750
            add('Magma_Pebbles',polar(radius,a+2,0),a,1.25,'Shelf')
            add('Magma_Grass',polar(radius+20,a,-3),a,1.16,'Shelf',slot=('Grass','MagmaEmber'),second=('GrassTip','MagmaLava'))
    for i,a in enumerate((-9,52,98,142,208,244,294)):
        puff=ROOT+'Art/Stylised/Props/props_vista/SM_Vista_CloudPuff_'+'AB'[i%2]
        add(puff,polar(7950,a,1530+180*(i%3)),a+180,1.48+.46*(i%2),'Horizon',no_shadow=True)
    for a in range(0,360,90):
        add('Magma_Gantry',polar(2950,a-17),a+163,1.13)
        add('Magma_Crucible',polar(2950,a-17,480*1.13),a+163,1.13)
        add('Foundry_Trunnion',polar(2950,a-17,480*1.13),a+163,1.13)
        add('Magma_Brazier',polar(2710,a+4),a+184,1.22)
        iron = dict(slot=('Gold','MagmaIron')) if a%180==0 else {}
        add('Magma_Ingots',polar(2800,a+29),a+197,1.36,**iron)
        add('Magma_MineCart',polar(3030,a+23,-1.31),a+24,1.11)
        if a in (0,90,180):
            angle=(-3 if a==0 else a+45)
            add('Magma_Smelter',polar(3120,angle,-1),angle+180,1.02 if a==0 else .76)
        add('Magma_Brazier',polar(2750,a+56),a+236,1.4)
    add('/Engine/BasicShapes/Sphere',polar(0,0),scale=400,group='Horizon',mat=MD+'M_MD_Sky',no_shadow=True)
    return items


def validate():
    items=plan()
    assert len(STARTS)==12 and min(math.dist(a,b) for a in STARTS for b in STARTS if a!=b)>800
    assert all(abs(math.hypot(x,y)-1700)<.01 and z==2092 for x,y,z in STARTS)
    assert sum(bool(row[-1].get('solid')) for row in items)==16
    assert [sum(row[0]==KIT+n for row in items) for n in TRIM]==[1,1,len(GEARS),4]
    assert sum(bool(row[-1].get('wall')) for row in items)==24
    assert all(len(p)==72 for p in painted_edges().values())
    return Counter(row[4] for row in items)


def require(ok, detail):
    if not ok:
        raise RuntimeError(str(detail))


def owned(actors,level):
    old=[]
    ids=[]
    for a in actors:
        if not a.actor_has_tag(TAG): continue
        folder=str(a.get_folder_path())
        group=folder.split('/')[-1]
        require(a.get_outer()==level and folder=='Meltdown/'+group and a.actor_has_tag('MD_'+group),folder)
        row,=[str(t) for t in a.get_editor_property('tags') if str(t).startswith('MD_Row_')]
        ids.append(row)
        old.append(a)
    require(sorted(ids)==sorted('MD_Row_'+str(i) for i in range(len(ids))), 'Incomplete or duplicate generation')
    return old


def build():
    import unreal as u
    editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    world=editor.get_editor_world()
    def guard():
        require(not u.EditorLevelLibrary.get_pie_worlds(False),'PIE running')
        require(world and editor.get_editor_world()==world and world.get_path_name()==MAP+'.Meltdown','Wrong world')
        levels=list(u.EditorLevelUtils.get_levels(world))
        require(len(levels)==1 and levels[0].get_name()=='PersistentLevel' and levels[0].get_outer()==world,'Single persistent level required')
        return levels[0]
    guard()
    validate()
    require(not any(p.get_name()==MAP for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()),'Unsaved Meltdown edits')
    items=plan()
    def material(name):
        return name if name.startswith('/') else KIT+'MI_Kit_'+name
    cache={}
    def load(path):
        if path not in cache:
            cache[path]=u.load_asset(path)
            require(cache[path],path)
        return cache[path]
    for path,_,_,_,_,opts in items:
        sm=load(path)
        require(isinstance(sm,u.StaticMesh), path)
        if opts.get('solid'):
            require(sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE, path)
        if 'mat' in opts: load(material(opts['mat']))
        for key in ('slot','second'):
            if key not in opts: continue
            slot,col=opts[key]
            require(sm.get_material_index(slot)>=0, slot)
            load(material(col))
    marker,swirl,gear,gm=[load(p).generated_class() for p in (MG+'Core/BP_MinigameSpawn',MD+'BP_MD_Swirl',MD+'BP_MD_Gears',MD+'BP_MG_Meltdown_GM')]
    require(all((marker,swirl,gear,gm)),'Missing classes')
    require(world.get_world_settings().get_editor_property('default_game_mode')==gm,'Wrong mode')
    level=guard()
    old=owned(actors.get_all_level_actors(),level)
    staged=[]
    def spawn(cls,label,pos,yaw,group):
        a=actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(yaw=yaw))
        require(a,label)
        staged.append(a)
        require(a.get_outer()==level,label)
        a.set_actor_label(label)
        a.set_folder_path('Meltdown/'+group)
        a.set_editor_property('tags',[TAG,'MD_'+group,'MD_Row_'+str(len(staged)-1)])
        return a
    # One undo entry for the entire level mutation. Never auto-undo a shared editor.
    transaction = "Meltdown replace generated arena"
    try:
        with u.ScopedEditorTransaction(transaction):
            # Let __exit__ complete normally even on a partial removal. Cancelling
            # an Unreal transaction can discard its undo record without rolling back.
            failure=None
            try:
                level.modify()
                for a in old:
                    a.modify()
                for path,pos,yaw,scale,group,opts in items:
                    a=spawn(u.StaticMeshActor,path.split('/')[-1],pos,yaw,group)
                    if opts.get("pitch"): a.set_actor_rotation(u.Rotator(pitch=opts["pitch"]),False)
                    a.set_actor_scale3d(u.Vector(*scale))
                    wall=opts.get('wall')
                    if wall: a.set_actor_hidden_in_game(True)
                    c=a.static_mesh_component
                    sm=load(path)
                    c.set_static_mesh(sm)
                    if 'mat' in opts: c.set_material(0,load(material(opts['mat'])))
                    for key in ('slot','second'):
                        if key not in opts: continue
                        slot,col=opts[key]
                        c.set_material(sm.get_material_index(slot),load(material(col)))
                    c.set_editor_property('use_default_collision',False)
                    c.set_editor_property('cast_shadow',not (wall or opts.get('no_shadow',False)))
                    c.set_collision_profile_name('BlockAll' if wall or opts.get('solid') else 'NoCollision')
                    if wall:
                        c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
                        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
                    c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,u.CollisionResponseType.ECR_IGNORE)
                for i,pos in enumerate(STARTS):
                    spawn(marker,'MD start %02d'%i,pos,i*30+180,'Starts')
                spawn(u.PlayerStart,'MD Entry',polar(1540,15,92),195,'Starts')
                reactor=spawn(swirl,'Tap hole and current',polar(0,0),0,'Current')
                reactor.set_editor_property('tags',list(reactor.get_editor_property('tags'))+['LipWide'])
                for a in GEARS:
                    spawn(gear,'Drive assembly',polar(2890,a,262),a+90,'Machinery')
                sun=spawn(u.DirectionalLight,'Furnace key',polar(0,0,1600),0,'Lighting')
                sun.set_actor_rotation(u.Rotator(pitch=-42,yaw=-34),False)
                light=sun.get_component_by_class(u.DirectionalLightComponent)
                light.set_mobility(u.ComponentMobility.MOVABLE)
                light.set_editor_property('forward_shading_priority',1)
                light.set_intensity(2.15)
                light.set_light_color(u.LinearColor(1,.72,.48,1))
                sky=spawn(u.SkyLight,'Smoke bounce',polar(0,0,1300),0,'Lighting').get_component_by_class(u.SkyLightComponent)
                sky.set_mobility(u.ComponentMobility.MOVABLE)
                sky.set_editor_property('real_time_capture',False)
                sky.set_intensity(.88)
                sky.recapture_sky()
                for yaw in (56,146,236,326):
                    source=spawn(u.DirectionalLight,'Basalt fill',polar(0,0,1200),0,'Lighting')
                    source.set_actor_rotation(u.Rotator(pitch=-18,yaw=yaw),False)
                    fill=source.get_component_by_class(u.DirectionalLightComponent)
                    fill.set_mobility(u.ComponentMobility.MOVABLE)
                    fill.set_editor_property('cast_shadows',False)
                    fill.set_light_color(u.LinearColor(.62,.7,1,1))
                    fill.set_intensity(1.17)
                for a in [-1]+list(range(0,360,45)):
                    pos=polar(0,0,-90) if a==-1 else polar(2420,a-15,310)
                    lamp=spawn(u.PointLight,'Molten bounce',pos,0,'Lighting').get_component_by_class(u.PointLightComponent)
                    lamp.set_mobility(u.ComponentMobility.MOVABLE)
                    lamp.set_editor_property('cast_shadows',False)
                    lamp.set_editor_property('use_inverse_squared_falloff',False)
                    lamp.set_editor_property('attenuation_radius',770 if a==-1 else 1110)
                    lamp.set_light_color(u.LinearColor(1,.225,.045,1))
                    lamp.set_intensity(4.6 if a==-1 else 3.4)
                require(len(staged)==len(items)+33,len(staged))
                guard()
                require(len(owned(staged,level))==len(staged),'Staging failed')
                if old:
                    require(actors.destroy_actors(old),'Could not remove prior generation')
                guard()
                current=owned(actors.get_all_level_actors(),level)
                require(set(current)==set(staged),'Incomplete generation')
            except Exception as problem:
                failure=problem
        if failure is not None:
            raise failure
        guard()
        package=world.get_outer()
        require(package.get_name()==MAP,'Unexpected map package')
        require(u.EditorLoadingAndSavingUtils.save_packages([package],False),'Map save failed')
    except Exception as error:
        raise RuntimeError(
            "Meltdown rebuild interrupted. Do not save. Verify the world is Meltdown, PIE is stopped "
            "and the top undo entry is 'Meltdown replace generated arena'. Undo that entry once, "
            "then run verify_map.py. If unavailable, reopen the prior clean Meltdown level only "
            "after checking no other edits would be lost. Never use Save All.") from error
    return str(Counter(row[4] for row in items))


if __name__=='__main__':
    print(validate())
