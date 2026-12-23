"""Offline plan or call build() in the prepared, saved Rodeo map."""
import math
import random
from collections import Counter

ROOT='/Game/BallMania/'
MG=ROOT+'Minigames/'
RR=MG+'RedRagRodeo/'
MAP=RR+'RedRagRodeo'
KIT=ROOT+'Art/Stylised/Kit/'
PROPS=ROOT+'Art/Stylised/Props/props_'
ENV=KIT+'SM_RodeoEnv_'      # Tools/blender/assets/rodeo_env.py
TAG='RRR_Generated_v1'
# Spectator colours. A fixed seed keeps the crowd the same on every rebuild.
FAN_COLOURS=[(.9,.08,.12),(.05,.35,.95),(1,.68,.03),(.1,.65,.25),(.95,.25,.6),(.45,.15,.8),(1,.35,.05),(.05,.7,.75)]
FLOOR=2000
STANDS=range(130,231,25)
RINGS=[(1400,'NoExtension',4,800),(1800,'Extension',6,1100)]    # fence radius, tag, bales, their distance out
# Recolours by material slot. Red stays off the scenery: only the rag and the bull's lane are red.
TIMBER=dict(Wood='RodeoEnvFence',WoodDark='RodeoEnvFenceDark')
ROCK=dict(Rock='RodeoEnvRock',Strata='RodeoEnvRockPale',Band='RodeoEnvRockPale',Top='RodeoEnvSand')
STONE=dict(Stone='RodeoEnvRock',Top='RodeoEnvRockPale')
SCRUB=dict(Blade='RodeoEnvScrub',Tip='RodeoEnvScrubTip')
CLOUD=dict(Cloud='RodeoEnvCloud',Shade='RodeoEnvCloud')


def xy(r,a):
    t=math.radians(a)
    return r*math.cos(t),r*math.sin(t)


STARTS=[xy(1200,a) for a in range(15,360,30)]


def scenery(add):
    """The dressing of 23 December 2026. None of it collides or is taller than the fence next to it."""
    def at(path,r,a,z=0,turn=180,scale=1,group='Western',**opts):
        add(path,*xy(r,a),z,a+turn,scale,group,**opts)
    add(ENV+'Desert',0,0,group='Vista',no_shadow=True)
    for k,a in enumerate(STANDS):       # seats left empty at 1.65 m either side are for the hopping spectators
        for row in range(4):
            at(ENV+'Fans'+'AB'[(k+row)%2],2100+100*row,a,60*(row+1),group='Stands',no_shadow=True)
        at(ENV+'Valance',2009,a,477,group='Stands')
    for a in (90,270): at(ENV+'RanchArch',2340,a)
    for r,tag,_,_ in RINGS:
        for a in (37,142,217,322):
            at(ENV+'Wheel',r+28,a,tag=tag,pitch=-9)
        for a in (22,68,157,202,248,338):
            add(PROPS+'farm/SM_Farm_Barrel',*xy(r+62,a),yaw=a*3,scale=1.15,group='Western',tag=tag)
            add(PROPS+'farm/SM_Farm_Barrel',*xy(r+74,a+4200/r),yaw=a*5,group='Western',tag=tag)
    rnd=random.Random(12)
    def clear(a,r):
        """Away from the gates and pens, the landmarks, and the stands beyond the large fence."""
        near=lambda rr,aa,d: math.dist(xy(r,a),xy(rr,aa))<d
        return (abs(math.sin(math.radians(a-90)))*r>330 and not (r>1950 and 116<a<244) and not near(3250,0,620)
                and not near(3950,296,560) and not near(3750,43,330) and not near(2650,338,230) and not near(2700,14,230)
                and not any(near(2210,b,130) or near(2130,b+4,80) or near(2050,b-5,80) for b in (25,75,113,245,315,346)))
    for tag,lo,hi,n in (('NoExtension',1450,1760,34),(None,1870,2700,60),(None,2700,4300,50)):
        i=0
        while i<n:
            a,r=rnd.uniform(0,360),rnd.uniform(lo,hi)
            if not clear(a,r): continue
            opts={'tag':tag} if tag else {}
            if i%4==3:
                add(PROPS+'stone/SM_Stone_Boulder_'+rnd.choice(('S_A','S_B','M_A')),*xy(r,a),-4,rnd.uniform(0,360),
                    rnd.uniform(.6,.95) if tag else rnd.uniform(.7,1.5),'Scrub',mats=STONE,**opts)
            else:
                add(PROPS+'flora/SM_Flora_Tuft_'+rnd.choice(('A','B','Tall')),*xy(r,a),-1,rnd.uniform(0,360),
                    rnd.uniform(1.5,2.4),'Scrub',mats=SCRUB,no_shadow=True,**opts)
            i+=1
    at(PROPS+'works/SM_Works_WaterTower',3750,43,scale=1.15,mats=dict(Roof='RodeoRoof'))
    at(PROPS+'farm/SM_Farm_Cart',2650,338,turn=250,scale=1.2)
    at(PROPS+'desert/SM_Desert_HitchRail',2700,14,scale=1.2)
    for a,r,s in ((20,10200,1.),(52,9600,.85),(112,10400,1.),(150,9800,.9),(205,10300,1.),(262,9800,.85),(322,10200,1.)):
        at(ENV+'Cliff',r,a,250,180+(a*7%31-15),s,'Vista',no_shadow=True)
    for a,r,s in ((33,8300,2.1),(77,9000,2.5),(131,8800,2.4),(178,9200,2.6),(228,8600,2.2),(285,9000,2.6),(346,8500,2.2)):
        at(PROPS+'crag/SM_Crag_Mesa_A',r,a,60,a*2.3,(s,s,s*.95),'Vista',mats=ROCK,no_shadow=True)
    for a,r,s in ((24,6900,1.4),(66,7300,1.6),(104,7000,1.4),(108,7300,1.1),(196,7200,1.5),(247,6900,1.4),(300,7300,1.6),(304,7000,1.1)):
        at(PROPS+'desert/SM_Desert_Mesa',r,a,10,a*1.7,(s,s,s*1.6),'Vista',mats=ROCK,no_shadow=True)


def plan():
    items=[]
    def add(name,x,y,z=0,yaw=0,scale=1,group='Arena',**opts):
        path=name if name.startswith('/') else KIT+'SM_Rodeo_'+name
        items.append((path,(x,y,FLOOR+z),yaw,(scale,)*3 if isinstance(scale,(int,float)) else scale,group,opts))
    add(ENV+'Floor',0,0,solid=True)
    add('/Engine/BasicShapes/Plane',0,0,-5,scale=(500,500,1),mat='RodeoEnvSand',group='Vista')
    add('/Engine/BasicShapes/Sphere',0,0,-100,scale=800,mat=RR+'M_RRR_Sky',group='Vista',no_shadow=True)
    for r,tag,count,d in RINGS:
        span=2*r*math.tan(math.pi/24)
        for a in range(0,360,15):
            x,y=xy(r,a)
            dx,dy=xy(span/2,a-90)
            add('Gate' if a%180==90 else 'Fence',x+dx,y+dy,yaw=a,scale=(1,span/400,1),group='Rails',tag=tag,moves='RRR_Gate' if a%180==90 else None,mats=TIMBER)
            if a%180!=90:
                add(ENV+'Bunting',x+dx,y+dy,yaw=a,scale=(1,span/400,1),group='Rails',tag=tag,no_shadow=True)
            add('/Engine/BasicShapes/Cube',*xy(r-12,a),400,a,(.2,(span+8)/100,8),'Walls',wall=True,tag=tag+'Wall')
        for i in range(count):
            b=(i+.5)*360/count
            add(ENV+'Bale',*xy(d,b),solid=True,tag=tag,group='Hay')
            # Not group Hay: the bull takes everything tagged RRR_Hay for a bale
            add(ENV+'HayScatter',*xy(d,b),yaw=180*(i%2),tag=tag,group='Straw',no_shadow=True)
    for x in (-400,0,400):
        add('Post',x,0,tag='Extension' if x else 'NoExtension',moves='RRR_Post',mats=TIMBER)  # no collision: it hid charges and sinks once its rag is taken
    for s in (-1,1):
        for x in (-240,240):
            add('Fence',x,1800*s,yaw=-90+90*s,group='Pens',mats=TIMBER)
        add('Fence',240,2200*s,yaw=90,scale=(1,1.2,1),group='Pens',mats=TIMBER)
    for a in STANDS: add('Stand',*xy(2050,a),yaw=a+180,group='Stands',mats=TIMBER)
    for a in range(0,360,18): add('Cactus',*xy(2850+9*a%850,a),yaw=a,group='Vista')
    def west(name,r,a,z=0,scale=1):
        add(PROPS+'desert/SM_Desert_'+name,*xy(r,a),z,a+180,scale,'Western')
    west('Saloon_Front',3250,0,scale=1.65)
    west('Saloon_Front',3950,296,scale=1.25)
    for a in (25,75,113,245,315,346):
        west('Wanted_Board',2210,a)
        add(PROPS+'farm/SM_Farm_Barrel',*xy(2130,a+4),yaw=a,group='Western')
        west('Tumbleweed',2050,a-5,43)
    for k,a in enumerate(range(5,360,13)):
        west('Cactus_'+('CBA'[k%3]),2500+(a*13)%1200,a)
    for i,a in enumerate(range(0,360,40)):
        add(PROPS+'vista/SM_Vista_CloudPuff_'+('AB'[i%2]),*xy(8800,a),1200+i%3*420,a,1.65,'Vista',no_shadow=True,mats=CLOUD)
    scenery(add)
    return items


def validate():
    bales=[p[:2] for _,p,_,_,g,_ in plan() if g=='Hay']
    clearance=min(math.dist(p,q) for p in STARTS for q in bales)
    assert clearance>math.hypot(80,50)+25
    assert min(math.dist(p,q) for p in STARTS for q in STARTS if p!=q)>600
    assert min(math.dist(p,(0,y)) for p in STARTS for y in (-1200,1200))>200
    assert 600**2/(2*980)>100 and 600*1.12<600*3*.7
    return round(clearance,1)


def require(ok, detail):
    if not ok:
        raise RuntimeError(str(detail))


def owned(actors,level):
    old=[]
    ids=[]
    groups=Counter()
    for a in actors:
        if not a.actor_has_tag(TAG): continue
        require(a.get_outer()==level,'Tagged object in another level')
        folder=str(a.get_folder_path())
        group=folder.split('/')[-1]
        require(folder=='RedRagRodeo/'+group and a.actor_has_tag('RRR_'+group),folder)
        groups[group]+=1
        ids.extend(str(t) for t in a.get_editor_property('tags') if str(t).startswith('RRR_Row_'))
        old.append(a)
    if ids:
        require(sorted(ids)==sorted('RRR_Row_'+str(i) for i in range(len(old))),'Duplicate or missing generated IDs')
    elif old: raise RuntimeError('Unknown generation')
    return old


def build():
    import unreal as u
    editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    world=editor.get_editor_world()
    def guard():
        require(not u.EditorLevelLibrary.get_pie_worlds(False),'PIE running')
        require(world and editor.get_editor_world()==world and world.get_path_name()==MAP+'.RedRagRodeo','Wrong world')
        levels=list(u.EditorLevelUtils.get_levels(world))
        require(len(levels)==1 and levels[0].get_name()=='PersistentLevel' and levels[0].get_outer()==world,'Single persistent level required')
        return levels[0]
    guard()
    validate()
    require(not any(p.get_name()==MAP for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()), 'Failed: not any(p.get_name()==MAP for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages())')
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
        if 'mat' in opts: load(material(opts['mat']))
        for name in opts.get('mats',{}).values(): load(material(name))
    marker,extension,npc,gm=[load(p).generated_class() for p in (
        MG+'Core/BP_MinigameSpawn',MG+'Core/BP_ArenaExtension',MG+'PinsVsBalls/BP_PvB_NPC',RR+'BP_MG_RedRagRodeo_GM')]
    def tag(a,t):
        a.set_editor_property('tags',list(a.get_editor_property('tags'))+[t])
    require(editor.get_editor_world().get_world_settings().get_editor_property('default_game_mode')==gm, "Failed: editor.get_editor_world().get_world_settings().get_editor_property('default_game_mode')==gm")
    guard()
    level=guard()
    old=owned(actors.get_all_level_actors(),level)
    staged=[]
    def spawn(cls,label,pos,yaw,group):
        a=actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(yaw=yaw))
        require(a,label)
        staged.append(a)
        require(a.get_outer()==level,label)
        a.set_actor_label(label)
        a.set_folder_path('RedRagRodeo/'+group)
        a.set_editor_property('tags',[TAG,'RRR_'+group,'RRR_Row_'+str(len(staged)-1)])
        return a
    try:
        for path,pos,yaw,scale,group,opts in items:
            a=spawn(u.StaticMeshActor,path.split('/')[-1],pos,yaw,group)
            if opts.get("pitch"): a.set_actor_rotation(u.Rotator(pitch=opts["pitch"],yaw=yaw),False)
            a.set_actor_scale3d(u.Vector(*scale))
            if 'tag' in opts: tag(a,opts['tag'])
            wall=opts.get('wall')
            if wall: a.set_actor_hidden_in_game(True)
            c=a.static_mesh_component
            sm=load(path)
            c.set_static_mesh(sm)
            if opts.get('moves'):  # BP_RRR_Rag sinks the posts, BP_RRR_Bull swings the gates
                tag(a,opts['moves'])
                c.set_mobility(u.ComponentMobility.MOVABLE)
            if 'mat' in opts: c.set_material(0,load(material(opts['mat'])))
            for slot,name in opts.get('mats',{}).items():      # a recolour set may name slots this mesh lacks
                k=sm.get_material_index(slot)
                if k>=0: c.set_material(k,load(material(name)))
            c.set_editor_property('use_default_collision',False)
            c.set_editor_property('cast_shadow',not (wall or opts.get('no_shadow',False)))
            c.set_collision_profile_name('BlockAll' if wall or opts.get('solid') else 'NoCollision')
            if wall:
                c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
                c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,u.CollisionResponseType.ECR_IGNORE)
        for i,spot in enumerate(STARTS):
            spawn(marker,'Rodeo start %02d'%i,(*spot,FLOOR+92),0,'Starts')
        spawn(extension,'Seven player ring',(0,0,FLOOR),0,'Arena').set_editor_property('MinPlayers',7)
        for i,s in enumerate((-1,1)):
            bull=spawn(load(RR+'BP_RRR_Bull').generated_class(),'Bull '+str(i),(0,s*2000,FLOOR+75),-90*s,'Bulls')
            rag=spawn(load(RR+'BP_RRR_Rag').generated_class(),'Rag '+str(i),(400*s,0,FLOOR+100),0,'Prizes')
            for actor in (bull,rag):actor.set_editor_property('Index',i)
            bull.get_editor_property('Body').set_static_mesh(load(ENV+('BullBodyStar' if i else 'BullBody')))
            for name in ('BL','BR','Tail'):     # brown hindquarters
                c=bull.get_editor_property(name)
                c.set_material(c.static_mesh.get_material_index('Hide'),load(material('RodeoEnvHide')))
            if i:
                rag.get_editor_property('Cloth').set_static_mesh(load(KIT+'SM_Rodeo_RagPennant'))
            tag(spawn(u.TargetPoint,'Bull pen',(0,2000*s,FLOOR),-90*s,'Pens'),'BullStart')
        crowd=random.Random(9)
        for a in range(130,231,25):
            for i in range(6):
                x,y=xy(2100+100*(i//2),a)
                dx,dy=xy(165*(-1)**i,a+90)
                fan=spawn(npc,'Fan',(x+dx,y+dy,FLOOR+85+60*(i//2)),a+180,'Stands')
                fan.set_editor_property('Kind',1)
                fan.set_editor_property('Colour',u.LinearColor(*crowd.choice(FAN_COLOURS),1))
                fan.set_editor_property('Phase',crowd.uniform(0,6))
        spawn(u.PlayerStart,'RRR Entry',(0,0,FLOOR+92),0,'Starts')
        sun=spawn(u.DirectionalLight,'Noon',(0,0,FLOOR+1500),0,'Lighting')
        sun.set_actor_rotation(u.Rotator(0,-50,-34),False)
        light=sun.get_component_by_class(u.DirectionalLightComponent)
        light.set_mobility(u.ComponentMobility.MOVABLE)
        light.set_editor_property('forward_shading_priority',1)
        light.set_intensity(3.5)
        light.set_light_color(u.LinearColor(1,.78,.52,1))
        sky=spawn(u.SkyLight,'Desert sky',(0,0,FLOOR+1300),0,'Lighting').get_component_by_class(u.SkyLightComponent)
        sky.set_mobility(u.ComponentMobility.MOVABLE)
        sky.set_editor_property('real_time_capture',False)
        sky.set_intensity(.85)
        sky.recapture_sky()
        for n,yaw in enumerate((146,56,-124)):
            source=spawn(u.DirectionalLight,'Sand bounce '+str(n),(0,0,FLOOR+1200),0,'Lighting')
            source.set_actor_rotation(u.Rotator(pitch=-28,yaw=yaw),False)
            fill=source.get_component_by_class(u.DirectionalLightComponent)
            fill.set_mobility(u.ComponentMobility.MOVABLE)
            fill.set_editor_property('cast_shadows',False)
            fill.set_light_color(u.LinearColor(1,.77,.53,1))
            fill.set_intensity(.65 if n==0 else .36)
        guard()
        require(len(owned(staged,level))==len(staged),'Staging failed')
    except Exception:
        if staged:
            guard()
            require(actors.destroy_actors(staged),'Staging cleanup failed')
        raise
    if old: require(actors.destroy_actors(old),'Could not remove prior generation')
    guard()
    package=world.get_outer()
    require(package.get_name()==MAP,'Unexpected map package')
    require(u.EditorLoadingAndSavingUtils.save_packages([package],False),'Map save failed')
    return str(Counter(row[4] for row in items))


if __name__=='__main__':
    print(validate(),Counter(row[4] for row in plan()))

