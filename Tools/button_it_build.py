"""Build only the Button It map. Run build() inside Unreal with that map open.
The props and where they stand are in button_it_layout.py: run that file on its own to check a change."""
import importlib, math, sys
import unreal as u
TOOLS=u.Paths.convert_relative_path_to_full(u.Paths.project_dir())+'Tools'
if TOOLS not in sys.path: sys.path.insert(0,TOOLS)
import button_it_layout as layout
importlib.reload(layout)

MAP='/Game/BallMania/Minigames/ButtonIt/ButtonIt'
KIT='/Game/BallMania/Art/Stylised/Kit/'
CORE='/Game/BallMania/Minigames/Core/'
FLOOR=2000
V=u.Vector

def polar(r,angle,z=0):
    a=math.radians(angle)
    return V(r*math.cos(a),r*math.sin(a),FLOOR+z)

def build():
    editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    if editor.get_editor_world().get_path_name().split('.')[0]!=MAP or u.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError('Open ButtonIt outside play first')
    assets={n:u.load_asset(KIT+'SM_SewEnv_'+n) for n in 'Court CourtLarge Rim RimLarge BoxWall'.split()}
    assets['Scissors']=u.load_asset(KIT+'SM_Sewing_Scissors')
    assets.update({row[1]:u.load_asset(KIT+row[1]) for row in layout.ROWS})
    paints={n:u.load_asset(KIT+'MI_Kit_'+n) for n in {m for row in layout.ROWS for m in row[5].values()}|{'SewEnvFabricTeal'}}
    assets['Wall']=u.load_asset('/Engine/BasicShapes/Cube')
    assert all(assets.values()) and all(paints.values())
    marker=u.load_asset(CORE+'BP_MinigameSpawn').generated_class()
    extension=u.load_asset(CORE+'BP_ArenaExtension').generated_class()
    for a in actors.get_all_level_actors():
        label=a.get_actor_label()
        if label not in ('DirectionalLight','FillLight','SkyLight') and (str(a.get_folder_path()).split('/')[0] in ('Sewing','Environment') or
            label in ('ArenaFloor','SM_MilkSheet','FallZone','BP_FallZone') or
            label.startswith('BlockingVolume') or a.get_class()==marker):
            actors.destroy_actor(a)
        elif label in ('DirectionalLight','FillLight','SkyLight'):
            component=a.get_component_by_class(u.LightComponentBase)
            if label=='DirectionalLight':
                a.set_actor_rotation(u.Rotator(0,-52,116),False)
                component.set_intensity(3.2)
                component.set_light_color(u.LinearColor(1,.88,.74,1))
            else:
                if label=='FillLight':
                    a.set_actor_rotation(u.Rotator(0,-35,296),False)
                    component.set_cast_shadows(False)
                component.set_intensity(1.9 if label=='FillLight' else 2.8)
                component.set_light_color(u.LinearColor(.89,.81,.78,1))

    def spawn(cls,label,pos,yaw=0,tags=(),folder='Props'):
        a=actors.spawn_actor_from_class(cls,pos,u.Rotator(0,0,yaw))
        a.set_actor_label('BI_'+label)
        a.set_folder_path('Sewing/'+folder)
        a.set_editor_property('tags',[u.Name(t) for t in tags])
        return a

    def mesh(kind,label,pos,yaw=0,tags=(),solid=False):
        a=spawn(u.StaticMeshActor,label,pos,yaw,tags,'Court' if solid else 'Props')
        c=a.static_mesh_component
        c.set_static_mesh(assets[kind])
        # the rim must stop the play camera, or it swings out among the reels
        if not solid:
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,u.CollisionResponseType.ECR_IGNORE)
            c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        if kind in ('Wall','BoxWall'): c.set_editor_property('cast_shadow',False)
        return a

    spawn(extension,'Extension',polar(0,0),folder='Court').set_editor_property('MinPlayers',9)
    # opens the round window over the local ball when a yarn is in the way (Tools/see_through.py)
    spawn(u.load_asset('/Game/BallMania/Effects/SeeThrough/BP_SeeThroughView').generated_class(),'SeeThroughView',polar(0,0),folder='Court')
    for suffix,r,ring,tag in [('',1800,1300,'NoExtension'),('Large',2400,1800,'Extension')]:
        for name in ('Court','Rim'):
            mesh(name+suffix,name+suffix,polar(0,0),0,[tag],True)
        for i in range(24):
            deg=i*15
            wall=mesh('Wall',f'{tag}Wall{i:02}',polar(r+30,deg,400),deg,[tag+'Wall'],True)
            wall.set_actor_hidden_in_game(True)
            wall.set_actor_scale3d(V(.6,(2*r*math.tan(math.pi/24)+60)/100,8))
            c=wall.static_mesh_component
            c.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
            c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
        for i in range(12):
            spawn(marker,f'{tag}Start{i:02}',polar(ring,30*i,92),30*i+180,
                  [tag,f'BI_{tag}_{i:02}'],'Spawns')
    for i in range(12):
        mesh('BoxWall',f'Quilt{i}',polar(4000,30*i),30*i)
    c=mesh('Scissors','Scissors',polar(3190,260),350).static_mesh_component
    c.set_material(c.get_material_index('Handle'),paints['SewEnvFabricTeal'])
    # The room, the lid and one set of props per court size. BP_ArenaExtension shows the set for the player count.
    for label,name,pos,(pitch,yaw,roll),s,mats,folder,shadow,arena in layout.ROWS:
        a=spawn(u.StaticMeshActor,'Env_'+label,V(pos[0],pos[1],FLOOR+pos[2]),0,[t for t in ('BI_Env',arena) if t],'Env/'+folder)
        a.set_actor_rotation(u.Rotator(roll,pitch,yaw),False)
        a.set_actor_scale3d(V(s,s,s))
        c=a.static_mesh_component
        c.set_static_mesh(assets[name])
        c.set_editor_property('use_default_collision',False)
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        c.set_editor_property('cast_shadow',shadow)
        for slot,paint in mats.items(): c.set_material(c.get_material_index(slot),paints[paint])
    next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='SkyLight').get_component_by_class(u.SkyLightComponent).recapture_sky()
    u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
