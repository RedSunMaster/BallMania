"""Call build() in the saved PolarShuffle map. Python CLI validates the layout only."""
from pathlib import Path
import json

ROOT='/Game/BallMania/'
MG=ROOT+'Minigames/'
PS=MG+'PolarShuffle/'
KIT=ROOT+'Art/Stylised/Kit/SM_Fjord_'
MAP=PS+'PolarShuffle'
TAG='PSh_Generated'
CUBE='/Engine/BasicShapes/Cube'
PINE=ROOT+'Art/Stylised/Props/props_frost/SM_Frost_SnowPine'

def plan():
    rows=[]
    def add(key,x=0,y=0,z=0,yaw=0,scale=(1,1,1),tags=(),solid=False):
        rows.append((key if key.startswith('/') else KIT+key,(x,y,2000+z),yaw,scale,tags,solid))
    add('Snow',solid=True)
    add('Ice',solid=True)
    add('Sea',z=-300)
    add(CUBE,-2250,0,200,0,(1,46,4),('BackWall',),True)
    for side in (-1,1):
        add('Strip',0,2200*side,0,0,(1,side,1),('Extension',),True)
        for half,tag in ((1600,'NoExtension'),(2200,'Extension')):
            add(CUBE,700,side*(half+50),200,0,(58,1,4),(tag+'Wall',),True)
            for x in range(-2000,3600,400):
                add('Bank',x,side*(half+75),yaw=180 if side>0 else 0,tags=(tag,))
            for x in (100,1500,2950):
                add('FlagPole',x,side*(half+65),tags=(tag,))
                add('Pennant',x,side*(half+65),390,90,tags=(tag,'PSh_Flag'))
        for i in range(6):
            if i%2==(side>0): add('Berg',900+i*1100,side*(3150+330*(i%3)),-330,67*i+31*side,(.8+.12*(i%3),.9,.4+.13*(i%4)))
            add('Chunk',-1500+i*830,side*(2650+(i*317)%700),-300,53*i,(1.3+.2*(i%3),1.2,.7))
        for x in (-1800,4100):
            add('Cliff',x,side*5700,-380,-90*side,(1,1 if x<0 else -1,1))
        # each spot has 1.1 m of the cliff's own snowy shore all round it (ray-checked by blender/scene.py)
        spots=((-3847,4361),(-3552,4476),(-3064,4835),(-2025,4849),(-2012,4182),(-1690,4080),(-989,4605),(-321,4769),(193,4726),(665,4720)) if side>0 else (
            (-4005,-4379),(-3593,-4559),(-2778,-4831),(-2416,-4591),(-1900,-4772),(-1701,-4474),(-1580,-4084),(-132,-4471),(205,-4449),(575,-4589))
        for i,(x,y) in enumerate(spots):
            s=1.35+.27*((i*5)%4)
            add(PINE,x,y,8,47*i,(s,s,s))
    for width,tag in ((1,'PSh_Narrow'),(1.375,'PSh_Wide')):
        add('Floe',3200,0,scale=(1,width,1),tags=(tag,'PSh_Base'),solid=True)
        add('Floe',3200,0,2.4,scale=(1,width,.01),tags=(tag,'PSh_Flash'))
        for key in ('BandsLong','BandsShort','Floe'):
            add(key,3200 if key=='Floe' else 0,scale=(1,width,1),tags=(tag,'PSh_'+key))
    for side in (-1,1):
        for i in range(9):
            add('Chunk',3850+i*345,side*(940+(i*641)%2460),-300,39*i,(1.25,.95,.68))
    add('Snow',-2200,0,-9,scale=(1.16,2.6,3.4))
    for i in range(16):
        add(PINE,-3180-(i*263)%560,-3000+400*i+(i*149)%230,-10,41*i,(1.3+.24*((i*3)%4),)*3)
    add('Cliff',-5100,0,-400)
    for i in range(8):
        add('Chunk',3400,(i-3.5)*400,-40,i*47,tags=('PSh_Chunk',))
    return rows

def starts(wide):
    return [(-1800,(i-5.5)*(360 if wide else 260),2092) for i in range(12)]

def build():
    import unreal as u
    editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    world=editor.get_editor_world()
    if u.EditorLevelLibrary.get_pie_worlds(False) or world.get_path_name()!=MAP+'.PolarShuffle':
        raise RuntimeError('Open PolarShuffle with PIE stopped')
    if any(p.get_name()==MAP for p in u.EditorLoadingAndSavingUtils.get_dirty_map_packages()):
        raise RuntimeError('Unsaved map changes')
    rows=plan()
    assert u.load_asset(PS+"M_PSh_Sky")
    assets={path:u.load_asset(path) for path,*_ in rows}
    for path,obj in assets.items():
        if not obj: raise RuntimeError(path)
    marker,extension,sheet=[u.load_asset(path).generated_class() for path in
        (MG+'Core/BP_MinigameSpawn',MG+'Core/BP_ArenaExtension',PS+'BP_PSh_Sheet')]
    def spawn(cls,label,pos,yaw=0,tags=()):
        a=actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(yaw=yaw))
        a.set_actor_label(label)
        a.set_folder_path('PolarShuffle/'+(tags[0] if tags else 'Scenery'))
        a.set_editor_property('tags',[TAG,*tags])
        return a
    with u.ScopedEditorTransaction('Rebuild Polar Shuffle'):
        for a in actors.get_all_level_actors():
            if a.actor_has_tag(TAG) and str(a.get_folder_path()).startswith('PolarShuffle/'):
                if not actors.destroy_actor(a): raise RuntimeError(a.get_name())
            elif isinstance(a,u.PlayerStart):
                a.set_actor_location(u.Vector(-2050,0,2092),False,True)
                a.set_actor_rotation(u.Rotator(),False)
            elif isinstance(a,u.DirectionalLight):
                a.set_actor_rotation(u.Rotator(pitch=-38,yaw=128 if a.get_actor_label()=="FillLight" else -68),False)
                light=a.get_component_by_class(u.DirectionalLightComponent)
                light.set_intensity(1.9 if a.get_actor_label()=='FillLight' else 4.2)
                if a.get_actor_label()=='FillLight': light.set_cast_shadows(False)
            elif a.get_actor_label()=='SkySphere':
                a.static_mesh_component.set_material(0,u.load_asset(PS+'M_PSh_Sky'))
            elif isinstance(a,u.SkyLight):
                sky=a.get_component_by_class(u.SkyLightComponent)
                sky.set_editor_property('real_time_capture',False)
                sky.set_intensity(1.65)
        for path,pos,yaw,scale,tags,solid in rows:
            a=spawn(u.StaticMeshActor,path.split('/')[-1],pos,yaw,tags)
            c=a.static_mesh_component
            if 'PSh_Base' not in tags and any(t.startswith('PSh_') for t in tags): c.set_mobility(u.ComponentMobility.MOVABLE)
            c.set_static_mesh(assets[path])
            a.set_actor_scale3d(u.Vector(*scale))
            c.set_editor_property('use_default_collision',False)
            c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
            if 'PSh_Base' in tags:
                a.set_actor_hidden_in_game(True)
                c.set_editor_property('cast_shadow',False)
            if path==CUBE:
                a.set_actor_hidden_in_game(True)
                c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
                c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,u.CollisionResponseType.ECR_IGNORE)
            if path==CUBE or 'Bands' in path or 'Sea' in path: c.set_editor_property('cast_shadow',False)
            if 'PSh_Flash' in tags:
                c.set_material(0,u.load_asset(ROOT+'Art/Stylised/Kit/MI_Kit_CandyRed'))
                c.set_editor_property('cast_shadow',False)
                a.set_actor_hidden_in_game(True)
            if 'PSh_BandsShort' in tags or 'PSh_Chunk' in tags or 'PSh_Wide' in tags: a.set_actor_hidden_in_game(True)
            if 'PSh_Wide' in tags: a.set_actor_enable_collision(False)
        for i,pos in enumerate(starts(False)):
            marker_actor=spawn(marker,'Start %02d'%i,pos,tags=('PSh_Start',))
            marker_actor.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        spawn(extension,'Wide sheet',(0,0,2000)).set_editor_property('MinPlayers',7)
        spawn(sheet,'Fjord clock',(0,0,2000))
    import importlib, polar_shuffle_scenery
    importlib.reload(polar_shuffle_scenery).dress(save=False)      # its own actors, tagged PShE_Env
    return u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()

if __name__=='__main__' and 'unreal' not in __import__('sys').modules:
    root=Path(__file__).resolve().parents[1]
    kit=root/'Imports/Meshes/Kit'
    manifest=json.loads((kit/'manifest.json').read_text())
    for path,*_ in plan():
        if path.startswith(KIT):
            item=manifest[path.split('/')[-1]]
            assert item['module']=='fjord' and (kit/item['fbx']).exists()
        elif path!=CUBE: assert (root/'Content'/(path[6:]+'.uasset')).exists()
    for wide in (False,True):
        ys=[p[1] for p in starts(wide)]
        assert min(b-a for a,b in zip(ys,ys[1:]))>=260 and max(ys)+92<(2200 if wide else 1600)
    print(len(plan()),'meshes, both spawn layouts checked')

def gallery():
    """Refresh only Gallery/Fjord, leaving all other KitGallery groups intact."""
    import unreal as u
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    assert world.get_path_name()==ROOT+'Art/Stylised/Kit/KitGallery.KitGallery'
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    sub=u.get_editor_subsystem(u.EditorActorSubsystem)
    items=[('Snow',0,0,0,1),('Ice',0,0,0,1),('BandsLong',0,0,0,1),('Floe',3200,0,0,1),
           ('Strip',0,2200,0,1),('Bank',500,-1680,0,1),('FlagPole',500,-1690,0,1),
           ('Pennant',500,-1690,390,1),('Cliff',-3600,0,-300,.65),('Chunk',3680,800,-90,1),
           ('Sea',500,0,-300,.27),('Berg',2800,-2040,-320,.7),('BandsShort',0,2440,0,.33)]
    meshes={key:u.load_asset(KIT+key) for key,*_ in items}
    assert all(meshes.values())
    for a in sub.get_all_level_actors():
        if str(a.get_folder_path())=='Gallery/Fjord' and a.actor_has_tag(TAG): assert sub.destroy_actor(a)
    for key,x,y,z,size in items:
        a=sub.spawn_actor_from_class(u.StaticMeshActor,u.Vector(184000+x,6500+y,1500+z))
        a.static_mesh_component.set_static_mesh(meshes[key])
        a.set_actor_scale3d(u.Vector(size,size,size))
        a.set_folder_path('Gallery/Fjord')
        a.set_editor_property('tags',[TAG])
        a.set_actor_label('Fjord_'+key)
    return u.EditorLoadingAndSavingUtils.save_packages([world.get_outer()],False)



