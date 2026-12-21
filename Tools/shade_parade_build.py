"""Shade Parade. Run directly for offline geometry checks. In UE, open the prepared
ShadeParade level with PIE stopped and call build(). Template cleanup is separate.
"""
import math
from collections import Counter

ROOT = '/Game/BallMania/'
MG = ROOT+'Minigames/'
SP = MG+'ShadeParade/'
MAP = SP+'ShadeParade'
KIT = ROOT+'Art/Stylised/Kit/'
PROPS = ROOT+'Art/Stylised/Props/props_'
TAG = 'SP_Generated_v1'
FLOOR = 2000
# Half extents, quarter-lap phase, direction. X right, Y down on plan.
LOOPS = ((1600,1600,0,1), (1000,1600,3,-1), (1600,1000,2,1), (800,800,1,-1))
MASTS = [(x*r,y*r) for r in (1600,800) for x in (-1,1) for y in (-1,1)]
STARTS = [(1900*math.cos(math.radians(a)),1900*math.sin(math.radians(a))) for quadrant in range(4) for a in (90*quadrant+18,90*quadrant+45,90*quadrant+72)]
LAYOUTS = ((),(3,),(0,3),(0,1,2),(0,1,2,3))
ARC = 300*math.pi


def centre(i, seconds, speed=420):
    """Arc-length parameterisation shared with GS.bp, including the intro."""
    hx,hy,phase,direction = LOOPS[i]
    sx,sy = hx-600,hy-600
    q = sx+sy+ARC
    d = (seconds*speed+phase*q)%(4*q)
    u = q-abs(d%(2*q)-q)
    angle = min(math.pi/2,max(0,(u-sx)/600))
    x = min(sx,u)+600*math.sin(angle)
    y = sy+600*math.cos(angle)-max(0,u-sx-ARC)
    return (direction*x if d<2*q else -direction*x, -y if d<q or d>=3*q else y)


HEIGHTS=(870,1240,1610,1980)

def cables(layer=None):
    for i,(hx,hy,_,_) in enumerate(LOOPS):
        sx,sy = hx-600,hy-600
        if layer is not None and layer!=i: continue
        for sign in (-1,1):
            yield (-sx,sign*hy),(sx,sign*hy)
            yield (sign*hx,-sy),(sign*hx,sy)
        for x,y in ((1,1),(1,-1),(-1,1),(-1,-1)):
            # Tie the turn to the nearest pulley. B and C meet A on their long sides.
            r = 800 if i==3 else 1600
            yield (x*r,y*r),(x*(sx+600/math.sqrt(2)),y*(sy+600/math.sqrt(2)))


def cable_turns(layer=None):
    for i,(hx,hy,_,_) in enumerate(LOOPS):
        if layer is not None and layer!=i: continue
        for n,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            yield (x*(hx-600),y*(hy-600)),90*n


def validate():
    require(len(STARTS)==12 and len(set(MASTS))==8, 'Failed: len(STARTS)==12 and len(set(MASTS))==8')
    for p in STARTS:
        require(min(math.dist(p,m) for m in MASTS)>150, 'Failed: min(math.dist(p,m) for m in MASTS)>150')
        for t in (-.25,0,.25,.31):
            if min(math.dist(p,centre(i,t)) for i in range(4))<=450:
                raise ValueError(('Unsafe GO or first payment',p,t))
    for i,(hx,hy,_,_) in enumerate(LOOPS):
        period = 4*(hx+hy-1200+ARC)/420
        prev = centre(i,0)
        for j in range(1,4001):
            p = centre(i,j*period/4000)
            require(max(map(abs,p))<=1600.001, 'Failed: max(map(abs,p))<=1600.001')
            require(min(math.dist(p,m) for m in MASTS)>125, 'Failed: min(math.dist(p,m) for m in MASTS)>125')
            require(abs(math.dist(p,prev)-420*period/4000)<.001, 'Failed: abs(math.dist(p,prev)-420*period/4000)<.001')
            prev=p
        require(math.dist(centre(i,0),prev)<.001, 'Failed: math.dist(centre(i,0),prev)<.001')
    require(all(math.dist(a,b)>1 for a,b in cables()), 'Failed: all(math.dist(a,b)>1 for a,b in cables())')
    # Each tangent point must sit on a straight, including the four shared runs.
    for (x,y),yaw in cable_turns():
        for angle in (yaw,yaw+90):
            p=(x+600*math.cos(math.radians(angle)),y+600*math.sin(math.radians(angle)))
            require(any(abs(math.dist(p,a)+math.dist(p,b)-math.dist(a,b))<.001 for a,b in cables()), 'Failed: any(abs(math.dist(p,a)+math.dist(p,b)-math.dist(a,b))<.001 for a,b in cables()),p')
    return '12 legal starts, 8 planters, 4 continuous loops, 16 cable turns, %d spans'%len(list(cables()))


def plan():
    """Produce plain data so the full level can be checked before any actors are deleted."""
    items=[]
    def add(name,x,y,z=0,yaw=0,scale=1,group='Market',**opts):
        if name.startswith('/'):
            path=name
        elif name.startswith(('Desert_', 'Beach_', 'Vista_', 'Gear_')):
            path=PROPS+name.split('_')[0].lower()+'/SM_'+name
        else:
            path=KIT+'SM_Bazaar_'+name
        items.append((path,(x,y,FLOOR+z),yaw,(scale,)*3 if isinstance(scale,(int,float)) else scale,group,opts))
    add('Floor',0,0,group='Arena',solid=True,slot=('Stone',SP+'MI_SP_Sandstone'))
    for x,y in MASTS:
        add('Planter',x,y,group='Arena',solid=True)
        add(SP+'SM_SP_Mast',x,y,yaw=math.degrees(math.atan2(y,x)),group='Arena',solid=True)
        add(SP+'SM_SP_PlanterPalm',x,y,yaw=math.degrees(math.atan2(y,x))+65,group='Arena',solid=True)
    for i,height in enumerate(HEIGHTS):
        for a,b in cables(i):
            yaw=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
            add('Cable',*a,height,yaw,(math.dist(a,b)/100,1,1),'Rigging',no_shadow=True)
        for xy,yaw in cable_turns(i):
            add('CableTurn',*xy,height,yaw,group='Rigging',no_shadow=True)
    for x,y in MASTS:
        top=HEIGHTS[3 if abs(x)==800 else 2]
        add('Cable',x,y,870,0,((top-870)/100,2,2),'Rigging',pitch=90,no_shadow=True)
    # Continuous sand under the bazaar, through both rings of dunes and past the mesas.
    add('/Engine/BasicShapes/Plane',0,0,-4,0,(520,520,1),'Horizon',mat='PropSand',no_shadow=True)
    add('/Engine/BasicShapes/Sphere',0,0,-100,0,800,'Horizon',mat=SP+'M_SP_Sky',no_shadow=True)
    for side in range(4):
        yaw=side*90
        def edge(name,d,s,z=0,turn=0,scale=1,**opts):
            x,y=((d,s),(-s,d),(-d,-s),(s,-d))[side]
            add(name,x,y,z,yaw+180+turn,scale,**opts)
        edge('/Engine/BasicShapes/Cube',2240,0,300,scale=(.8,46,6),group='Limits',wall=True)
        # Run from -2220 to +2200. Each return fills the preceding corner.
        for j in range(11):
            edge('Curb',2210,-2220+(j+.5)*4420/11,scale=(1,4420/4400,1),group='Curb',solid=True)
        for j in range(-7,8):
            if abs(j)==6: continue
            edge('Arcade',3000,j*400,-5)
        for end in (-2600,-2200,2200,2600,3000):
            edge('ArcadePier',3000,end,-5)
        for k,s in enumerate((-1350,1250)):
            tone=('PropRed','PropPurple')[(side+k)%2]
            edge('Desert_Stall',2660,s,-4,scale=1.18,slot=('Cloth',tone))
            edge('Desert_Rug_Flat',2345,s,-3,scale=(.9,1.12,1))
            edge('Desert_Pot_A',2430,s+272,-4,turn=31*k,scale=1.2)
            edge('Desert_Pot_B',2375,s+220,-4,turn=35)
            edge('Desert_Rug_Rolled',2530,s-311,-4,turn=-14)
        for j,s in enumerate((-2350,90,2350)):
            edge('Beach_Palm_'+'ABC'[(side+j)%3],3380,s,-7,turn=41*side+j*64,scale=1.32+j*.08)
            edge('Desert_Cactus_C',2460,s-85,-5,turn=87*j,scale=1.45)
            edge('Gear_Crate_A',2690,s+160,-4,turn=11*j,scale=1.18)
            edge('Gear_Barrel',2630,s+280,-4,turn=23*j)
            edge('Gear_Sack',2520,s+150,-4,turn=-24)
        for j in (-1,1):
            edge('Desert_Mesa',8900,5100*j,-230,turn=23*side,scale=(5,6,3.3),group='Horizon')
        for j in range(7):
            edge('Desert_Dune_A',5300+230*(j%2),(j-3)*1820,-100,turn=40*j,scale=(4,4,2+.6*(j%3)),group='Horizon')
        for j in range(4):
            edge('Vista_CloudPuff_'+'AB'[j%2],11100,(j-2)*5100,1800+(7*j+side)%5*405,turn=93*j,scale=1.65,group='Horizon',no_shadow=True)
    return items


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
        require(folder=='ShadeParade/'+group and a.actor_has_tag('SP_'+group),folder)
        groups[group]+=1
        ids.extend(str(t) for t in a.get_editor_property('tags') if str(t).startswith('SP_Row_'))
        old.append(a)
    if ids:
        require(len(old)==378,'Incomplete generation or duplicated tagged actor')
        require(sorted(ids)==sorted('SP_Row_'+str(i) for i in range(len(old))),'Duplicate or missing generated IDs')
    elif old:
        require(groups==Counter(Market=172,Horizon=54,Rigging=44,Curb=44,Arena=25,Limits=4,Starts=13,
                                Loops=4,Storm=1,Lighting=2),'Unexpected legacy actor counts, refusing migration')
    return old


def build():
    import unreal as u
    editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    world=editor.get_editor_world()
    def guard():
        require(not u.EditorLevelLibrary.get_pie_worlds(False),'PIE running')
        require(world and editor.get_editor_world()==world and world.get_path_name()==MAP+'.ShadeParade','Wrong world')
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
        if opts.get('solid'):
            require(sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')==u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE, path)
        if 'mat' in opts: load(material(opts['mat']))
        if 'slot' in opts:
            slot,col=opts['slot']
            require(sm.get_material_index(slot)>=0, slot)
            load(material(col))
    marker,shade,devil,gm=[load(p).generated_class() for p in (MG+'Core/BP_MinigameSpawn',SP+'BP_SP_Parasol',SP+'BP_SP_Devil',SP+'BP_MG_ShadeParade_GM')]
    require(all((marker,shade,devil,gm)), 'Failed: all((marker,shade,devil,gm))')
    shadow=load(SP+'MI_SP_CanopyShadow')
    require(isinstance(shadow,u.MaterialInstanceConstant),'Missing canopy shadow')
    u.get_default_object(shade).get_editor_property('LoopIndex')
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
        a.set_folder_path('ShadeParade/'+group)
        a.set_editor_property('tags',[TAG,'SP_'+group,'SP_Row_'+str(len(staged)-1)])
        return a
    try:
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
        for i,xy in enumerate(STARTS):
            spawn(marker,'Shade start %02d'%i,(*xy,FLOOR+92),0,'Starts')
        for i in range(4):
            a=spawn(shade,'Parasol '+'ABCD'[i],(*centre(i,0),FLOOR),0,'Loops')
            a.set_editor_property('LoopIndex',i)
            canopy=a.get_editor_property('Canopy')
            canopy.set_relative_location(u.Vector(0,0,HEIGHTS[i]),False,True)
            canopy.set_editor_property('cast_shadow',False)
            paint=a.get_editor_property('Paint')
            paint.set_editor_property('cast_shadow',False)
            for slot in range(paint.get_num_materials()):
                paint.set_material(slot,shadow)
            for layer in ('Lines','Eye'):
                a.get_editor_property(layer).set_visibility(False)
        spawn(devil,'Dust devil',(0,0,FLOOR),0,'Storm')
        spawn(u.PlayerStart,'SP Entry',(0,0,FLOOR+92),0,'Starts')
        sun=spawn(u.DirectionalLight,'Noon',(0,0,FLOOR+1500),0,'Lighting')
        sun.set_actor_rotation(u.Rotator(0,-68,-34),False)
        light=sun.get_component_by_class(u.DirectionalLightComponent)
        light.set_mobility(u.ComponentMobility.MOVABLE)
        light.set_editor_property('forward_shading_priority',1)
        light.set_intensity(3.5)
        light.set_light_color(u.LinearColor(1,.89,.74,1))
        sky=spawn(u.SkyLight,'Desert sky',(0,0,FLOOR+1300),0,'Lighting').get_component_by_class(u.SkyLightComponent)
        sky.set_mobility(u.ComponentMobility.MOVABLE)
        sky.set_editor_property('real_time_capture',False)
        sky.set_intensity(1.35)
        sky.recapture_sky()
        for n,yaw in enumerate((146,56,-124)):
            source=spawn(u.DirectionalLight,'Sand bounce '+str(n),(0,0,FLOOR+1200),0,'Lighting')
            source.set_actor_rotation(u.Rotator(pitch=-23,yaw=yaw),False)
            fill=source.get_component_by_class(u.DirectionalLightComponent)
            fill.set_mobility(u.ComponentMobility.MOVABLE)
            fill.set_editor_property('cast_shadows',False)
            fill.set_light_color(u.LinearColor(1,.77,.53,1))
            fill.set_intensity(1.15 if n==0 else .7)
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
