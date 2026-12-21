"""Up and Away. Run with Python for geometry checks, call build() inside UE on the prepared map."""
from collections import Counter
from math import cos, sin, radians, pi, degrees, atan2, hypot, dist
import random

ROOT='/Game/BallMania/'
MG=ROOT+'Minigames/'
UA=MG+'UpAndAway/'
MAP=UA+'UpAndAway'
KIT=ROOT+'Art/Stylised/Kit/'
PROPS=ROOT+'Art/Stylised/Props/props_'
TAG='UA_Generated_v1'
FLOOR=2000
# Top radius, horizontal run, approach angles, polygon sides, radius of supporting floor
TIERS=((1700,400,(60,180,300),48,2200),(1000,560,(0,120,240),32,1700),(400,480,(90,270),20,1000))
STEPS=((1880,(30,150,270)),(1180,(60,180,300)))
PADS=((1990,0),(1350,94),(750,225),(0,0))
STARTS=tuple(15+30*i for i in range(12))

def xy(r,a):
    return r*cos(radians(a)),r*sin(radians(a))

def require(ok, detail):
    if not ok: raise RuntimeError(str(detail))

def validate():
    for r,run,angles,n,support in TIERS:
        require(degrees(atan2(300,run))<55,'slope')
        require(hypot(r+run,222)+60 < support*.994,'approach')
        require(hypot(r-90,200)<r*cos(pi/n),'crest')
    for radius in (1800,2000):
        for a in STARTS:
            p=xy(radius,a)
            require(min(dist(p,xy(STEPS[0][0],t)) for t in STEPS[0][1])>300,p)
            require(min(abs(xy(radius,a-t)[1]) for t in TIERS[0][2])>265,p)
            require(dist(p,xy(*PADS[0]))>300,p)
    for i,(radius,a) in enumerate(PADS[:3]):
        r,_,ramps,_,support=TIERS[i]
        require(r+190<radius<support-180,'pad')
        for t in ramps:
            x,y=xy(radius,a-t)
            require(x<r-200 or abs(y)>385,'basket on ramp')
        if i<2:
            require(all(dist(xy(radius,a),xy(STEPS[i][0],t))>400 for t in STEPS[i][1]),'basket on step')
    require(700**2/(2*980)+45<300,'jump')
    return '8 walkable ramps with connected crests, 24 spawn positions, 4 pads'

def plan():
    items=[]
    rng=random.Random(5905)
    def add(name,x,y,z=0,yaw=0,scale=1,group='Fair',**opts):
        if name.startswith('/'): path=name
        elif '_' in name: path=PROPS+name.split('_')[0].lower()+'/SM_'+name
        else: path=KIT+'SM_Balloon_'+name
        items.append((path,(x,y,FLOOR+z),yaw,(scale,)*3 if isinstance(scale,(float,int)) else scale,group,opts))
    add('Meadow',0,0,group='Hill',solid=True)
    for i,(r,run,angles,_,_) in enumerate(TIERS):
        add(('Tier1','Tier2','Summit')[i],0,0,300*i,group='Hill',solid=True)
        for a in angles:
            add(('RampFoot','Ramp','RampTop')[i],*xy(r+run,a),300*i,a+90,1,'Walks',solid=True)
    for i,(r,angles) in enumerate(STEPS):
        for a in angles: add('Step',*xy(r,a),300*i,a,group='Walks',solid=True)
    for r,n,tag in [(2200,36,'NoExtension'),(2600,42,'Extension')]:
        half=180/n
        chord=2*r*sin(pi/n)
        for i in range(n):
            a=i*360/n
            add('FencePost',*xy(r,a),0,a,group='Fence',tag=tag)
            add('Carnival_Bunting',*xy(r,a),140,a+90+half,(chord/400,1,1),'Fence',tag=tag)
            add('/Engine/BasicShapes/Cube',*xy(r*cos(pi/n)+20,a+half),385,a+half,
                (.4,(chord+12)/100,8.3),'Limits',tag=tag+'Wall',wall=True)
    add('Surround',0,0,group='Sky')
    add('/Engine/BasicShapes/Plane',0,0,-18,0,(650,650,1),'Sky',mat='PropGrass',no_shadow=True)
    add('/Engine/BasicShapes/Sphere',0,0,-100,0,830,'Sky',mat=UA+'M_UA_Sky',no_shadow=True)
    for i in range(4):
        for label,scale in [('Near',.81),('Far',.72)]:
            add('Vista_HillRing_'+label,0,0,-50,90*i,(scale,scale,scale*.53),'Sky')
    for i in range(10):
        a=i*360/10
        add('Vista_CloudPuff_'+('A' if i%2 else 'B'),*xy(rng.uniform(8800,16000),a),rng.uniform(1840,2800),a,rng.uniform(1.1,1.9),'Sky',no_shadow=True)
        add('Carnival_Tent_Striped',*xy(rng.uniform(3400,4150),a),-7,a+180,rng.uniform(.52,.84),
            slot=('Stripe','BalloonCream'))
        if i%2: add('Carnival_GameStall',*xy(3180,a+12),-7,a+192,.68)
    for i in range(44):
        a=360*i/44
        radius=rng.uniform(4750,7800)
        k=min(1,max(0,(radius-4600)/2800))
        # The ground uses the same two waves, with up to 32 cm of vertex jitter.
        ground=-20+k*(124+105*sin(radians(a*7)+radius/1400)+60*cos(radians(a*4)-radius/800))
        add(rng.choice(('Broadleaf_Round_A','Broadleaf_Round_C','Broadleaf_Round_B','Conifer_Pine_B')),
            *xy(radius,a),ground,a,rng.uniform(.75,2.15),'Grove')
        add('Shrub_Bush_A',*xy(rng.uniform(2860,3120),a),-10,a,rng.uniform(.6,1.25),'Grove')
    return items

def owned(actors,level):
    old=[]
    ids=[]
    for a in actors:
        if not a.actor_has_tag(TAG): continue
        require(a.get_outer()==level,'Tagged object in another level')
        folder=str(a.get_folder_path())
        group=folder.split('/')[-1]
        require(folder=='UpAndAway/'+group and a.actor_has_tag('UA_'+group),folder)
        labels=[str(t) for t in a.get_editor_property('tags') if str(t).startswith('UA_Row_')]
        require(len(labels)==1,folder)
        ids.extend(labels)
        old.append(a)
    require(sorted(ids)==sorted('UA_Row_'+str(i) for i in range(len(old))),'Duplicate or missing generated ID')
    return old


EXPECTED=Counter(Fence=156,Grove=88,Limits=78,Sky=21,Fair=15,Walks=14,Hill=4,
                 Starts=14,Balloons=4,Lighting=5)


def generation(actors,level,*,allow_empty=False):
    group=owned(actors,level)
    if group or not allow_empty:
        counts=Counter(str(a.get_folder_path()).split('/')[-1] for a in group)
        require(counts==EXPECTED,('Unexpected generated groups',counts,EXPECTED))
    return group


def build(*,test_fault=None):
    from pathlib import Path
    import hashlib
    import unreal as u
    # Only an editor-created disposable duplicate can be used for fault injection.
    require(test_fault in (None,'stage','remove','save','verify'),test_fault)
    destination=MAP if test_fault is None else UA+'UA_RebuildTest'
    map_name=destination.rsplit('/',1)[1]
    editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    world=editor.get_editor_world()
    def guard():
        require(not u.EditorLevelLibrary.get_pie_worlds(False),'PIE running')
        require(world and editor.get_editor_world()==world and world.get_path_name()==destination+'.'+map_name,'Wrong world')
        levels=list(u.EditorLevelUtils.get_levels(world))
        require(len(levels)==1 and levels[0].get_name()=='PersistentLevel' and levels[0].get_outer()==world,'Single persistent level required')
        return levels[0]
    guard()
    validate()
    require(not any(p.get_name()==destination for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()),'Map must be clean')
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
        if 'slot' in opts:
            slot,col=opts['slot']
            require(sm.get_material_index(slot)>=0, slot)
            load(material(col))
    marker,basket,extension,gm=[load(p).generated_class() for p in
        (MG+'Core/BP_MinigameSpawn',UA+'BP_UA_Basket',MG+'Core/BP_ArenaExtension',UA+'BP_MG_UpAndAway_GM')]
    require(all((marker,basket,extension,gm)),'Blueprint dependencies')
    u.get_default_object(basket).get_editor_property('SlotId')
    u.get_default_object(extension).get_editor_property('MinPlayers')
    for size in range(1,4):
        sm=load(KIT+'SM_Balloon_Basket'+str(size))
        require(sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE,'basket collision')
    require(world.get_world_settings().get_editor_property('default_game_mode')==gm,'Wrong GM')
    envelope=load(KIT+'SM_Balloon_Envelope')
    slots=[envelope.get_material_index(k) for k in ('PanelA','PanelB')]
    require(min(slots)>=0,'Envelope slots')
    colours=[load(KIT+'MI_Kit_Balloon'+name) for name in ('Red','Blue','Mint','Gold','Cream')]
    level=guard()
    existing=actors.get_all_level_actors()
    old=generation(existing,level,allow_empty=True)
    keep={a.get_path_name() for a in existing if not a.actor_has_tag(TAG)}
    disk=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_content_dir()))/(destination[6:]+'.umap')
    def stamp():
        return hashlib.sha256(disk.read_bytes()).digest()
    saved=stamp()
    require(Counter(row[4] for row in items)+Counter(Starts=14,Balloons=4,Lighting=5)==EXPECTED,'Unexpected plan')
    staged=[]
    def spawn(cls,label,pos,yaw,group):
        a=actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(yaw=yaw))
        require(a,label)
        staged.append(a)
        if test_fault=='stage':raise RuntimeError('Injected staging failure')
        require(a.get_outer()==level,label)
        a.set_actor_label(label)
        a.set_folder_path('UpAndAway/'+group)
        a.set_editor_property('tags',[TAG,'UA_'+group,'UA_Row_'+str(len(staged)-1)])
        return a
    try:
        for path,pos,yaw,scale,group,opts in items:
            a=spawn(u.StaticMeshActor,path.split('/')[-1],pos,yaw,group)
            if opts.get("pitch"): a.set_actor_rotation(u.Rotator(pitch=opts["pitch"]),False)
            a.set_actor_scale3d(u.Vector(*scale))
            wall=opts.get('wall')
            if wall: a.set_actor_hidden_in_game(True)
            if 'tag' in opts:
                a.set_editor_property('tags',list(a.get_editor_property('tags'))+[opts['tag']])
            c=a.static_mesh_component
            sm=load(path)
            c.set_static_mesh(sm)
            if 'mat' in opts: c.set_material(0,load(material(opts['mat'])))
            if 'slot' in opts:
                slot,col=opts['slot']
                c.set_material(sm.get_material_index(slot),load(material(col)))
            c.set_editor_property('use_default_collision',False)
            c.set_editor_property('cast_shadow',not (wall or opts.get('no_shadow',False)))
            c.set_collision_profile_name('BlockAll' if wall or opts.get('solid') else 'NoCollision')
            if wall:
                c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
                c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,u.CollisionResponseType.ECR_IGNORE)
        for i,a in enumerate(STARTS):
            spawn(marker,'Hill start %02d'%i,(*xy(1800,a),FLOOR+92),a+180,'Starts')
        spawn(extension,'Fair gates',(0,0,FLOOR),0,'Starts').set_editor_property('MinPlayers',9)
        for i,(r,a) in enumerate(PADS):
            cart=spawn(basket,'Balloon %d'%(i+1),(*xy(r,a),FLOOR+300*i),0,'Balloons')
            cart.set_editor_property('SlotId',i+1)
            canopy=cart.get_editor_property('Envelope')
            # Show the large layout in the editor. Pose sets visibility and collision at runtime.
            seats=(3,2,2,1)[i]
            for component in ('Envelope','Cart%d'%seats,'Ropes%d'%seats):
                cart.get_editor_property(component).set_visibility(True)
            canopy.set_material(slots[0],colours[i])
            canopy.set_material(slots[1],colours[0 if i==3 else 4])
        spawn(u.PlayerStart,'UA Entry',(*xy(1800,15),FLOOR+92),0,'Starts')
        sun=spawn(u.DirectionalLight,'Noon',(0,0,FLOOR+1500),0,'Lighting')
        sun.set_actor_rotation(u.Rotator(0,-52,-34),False)
        light=sun.get_component_by_class(u.DirectionalLightComponent)
        light.set_mobility(u.ComponentMobility.MOVABLE)
        light.set_editor_property('forward_shading_priority',1)
        light.set_intensity(2.45)
        light.set_light_color(u.LinearColor(1,.89,.74,1))
        sky=spawn(u.SkyLight,'Fair sky',(0,0,FLOOR+1300),0,'Lighting').get_component_by_class(u.SkyLightComponent)
        sky.set_mobility(u.ComponentMobility.MOVABLE)
        sky.set_editor_property('real_time_capture',False)
        sky.set_intensity(.9)
        sky.recapture_sky()
        for n,yaw in enumerate((146,56,-124)):
            source=spawn(u.DirectionalLight,'Meadow bounce '+str(n),(0,0,FLOOR+1200),0,'Lighting')
            source.set_actor_rotation(u.Rotator(pitch=-23,yaw=yaw),False)
            fill=source.get_component_by_class(u.DirectionalLightComponent)
            fill.set_mobility(u.ComponentMobility.MOVABLE)
            fill.set_editor_property('cast_shadows',False)
            fill.set_light_color(u.LinearColor(1,.91,.80,1))
            fill.set_intensity(.74 if n==0 else .46)
        guard()
        generation(staged,level)
        if test_fault=='remove':
            require(old and actors.destroy_actors(old[:1]),'Missing test baseline')
            raise RuntimeError('Injected partial removal')
        if old:require(actors.destroy_actors(old),'Could not remove prior generation')
        guard()
        live=actors.get_all_level_actors()
        generation(live,level)
        require(keep.issubset({a.get_path_name() for a in live}),'Untagged actor disappeared')
        package=world.get_outer()
        require(package.get_name()==destination,'Unexpected map package')
        if test_fault=='save':raise RuntimeError('Injected save refusal')
        require(u.EditorLoadingAndSavingUtils.save_packages([package],False),'Map save failed')
    except Exception as failure:
        guard()
        require(stamp()==saved,('Package changed during failure. Inspect before reloading',disk,failure))
        restored=u.EditorLoadingAndSavingUtils.load_map(disk.as_posix())
        require(restored and restored.get_path_name()==destination+'.'+map_name,('Reload last good map without saving',disk))
        rows=actors.get_all_level_actors()
        level=list(u.EditorLevelUtils.get_levels(restored))[0]
        require(len(generation(rows,level,allow_empty=not old))==len(old),'Restored generation mismatch')
        require(keep.issubset({a.get_path_name() for a in rows}),'Restored sentinel missing')
        raise RuntimeError('Reloaded last good map after '+str(failure)) from failure
    return str(Counter(row[4] for row in items))


if __name__=='__main__':
    print(validate(),Counter(row[4] for row in plan()))
