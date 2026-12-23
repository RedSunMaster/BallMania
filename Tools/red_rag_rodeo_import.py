"""In the editor, outside play: await import_rodeo() for the game's pieces, sounds and icons, or await import_env() for the
scenery (Tools/blender/assets/rodeo_env.py) and its sky. Then build the map with Tools/red_rag_rodeo_build.py."""
from pathlib import Path
import unreal as u

project=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))


async def import_rodeo():
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    kit={'call_tool':call_tool}
    exec((project/'Tools/kit_import.py').read_text(encoding='utf8'),kit)
    names=kit['module_meshes']('rodeo')
    assert len(names)==17 and all(n.startswith('SM_Rodeo_') for n in names)
    assert len(kit['module_data']('rodeo')['NO_COLLISION'])==14
    result=await kit['import_kit']('rodeo')
    sources=list((project/'Imports/Audio/Final').glob('S_Rodeo_*.wav'))
    sources.extend((project/'Imports/Audio/Final').glob('S_Music_Rodeo*.wav'))
    assert len(sources)==10
    sources.extend(project/'Imports/UI'/n for n in ('T_MG_RedRagRodeo.png','T_UI_LockGlyph.png'))
    for src in sources:
        sound=src.suffix=='.wav'
        dest='/Game/BallMania/'+('Audio' if sound else 'Minigames/RedRagRodeo')
        path=dest+'/'+src.stem
        if not u.EditorAssetLibrary.does_asset_exist(path):
            task=u.AssetImportTask()
            for k,v in dict(automated=True,filename=str(src),destination_path=dest,save=False).items():
                task.set_editor_property(k,v)
            u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        asset=u.load_asset(path)
        assert asset,path
        if sound:
            music=src.stem.startswith('S_Music')
            asset.set_editor_property('looping',music or src.stem.endswith(('Crowd','Hooves')))
            if music:
                cls=u.load_asset('/Game/BallMania/Audio/SCL_Music')
                assert cls
                asset.set_editor_property('sound_class_object',cls)
        else:
            asset.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
            asset.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI)
        u.EditorAssetLibrary.save_loaded_asset(asset,False)
    return result


async def import_env():
    """The 13 scenery meshes, their materials and the sky. Only the floor and the bale collide."""
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    kit={'call_tool':call_tool}
    exec((project/'Tools/kit_import.py').read_text(encoding='utf8'),kit)
    done=await kit['import_kit']('rodeo_env')
    assert len(done)==13,done
    tools=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    for name in done:
        mesh=u.load_asset('/Game/BallMania/Art/Stylised/Kit/'+name)
        hulls=tools.get_convex_collision_count(mesh)+tools.get_simple_collision_count(mesh)
        assert (hulls>0)==(name in ('SM_RodeoEnv_Floor','SM_RodeoEnv_Bale')),(name,hulls)
    sky_material()
    return done


def sky_material():
    """Peach horizon into clear blue: Mole in One's sky graph with this game's two colours. Made once."""
    folder='/Game/BallMania/Minigames/RedRagRodeo'
    if u.EditorAssetLibrary.does_asset_exist(folder+'/M_RRR_Sky'):
        return u.load_asset(folder+'/M_RRR_Sky')
    m=u.AssetToolsHelpers.get_asset_tools().create_asset('M_RRR_Sky',folder,u.Material,u.MaterialFactoryNew())
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided',True)
    lib=u.MaterialEditingLibrary
    def node(cls,x,y,**props):
        n=lib.create_material_expression(m,cls,x,y)
        for k,v in props.items(): n.set_editor_property(k,v)
        return n
    cam=node(u.MaterialExpressionCameraVectorWS,-1200,300)
    z=node(u.MaterialExpressionComponentMask,-1000,300,r=False,g=False,b=True,a=False)
    steep=node(u.MaterialExpressionMultiply,-800,300,const_b=-2.4)
    low=node(u.MaterialExpressionAdd,-600,300,const_b=-.06)
    sat=node(u.MaterialExpressionSaturate,-410,300)
    mix=node(u.MaterialExpressionLinearInterpolate,-250,0)
    a=node(u.MaterialExpressionVectorParameter,-600,-200,parameter_name='Horizon',default_value=u.LinearColor(1,.72,.46,1))
    b=node(u.MaterialExpressionVectorParameter,-600,40,parameter_name='Zenith',default_value=u.LinearColor(.16,.42,.85,1))
    for src,dst,pin in ((cam,z,''),(z,steep,'A'),(steep,low,'A'),(low,sat,''),(sat,mix,'Alpha'),(a,mix,'A'),(b,mix,'B')):
        assert lib.connect_material_expressions(src,'',dst,pin),pin
    assert lib.connect_material_property(mix,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    lib.recompile_material(m)
    u.EditorAssetLibrary.save_loaded_asset(m,False)
    return m


def env_gallery(x=246000.,y=6200.,z=1500.):
    """Rebuild only Gallery/RodeoEnv with a clean KitGallery open. The desert behind the floor is at a tenth of its size."""
    kit='/Game/BallMania/Art/Stylised/Kit/'
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='KitGallery'
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    folder='Gallery/RodeoEnv'
    old=[]
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path())==folder: old.append(a)
        elif isinstance(a,u.StaticMeshActor):
            o,e=a.get_actor_bounds(False)
            if e.x<100000 and abs(o.x-x)<2500+e.x and abs(o.y-(y-3800))<6300+e.y: raise RuntimeError('Gallery bay occupied by '+a.get_actor_label())
    for a in old: actors.destroy_actor(a)
    def place(path,dx=0,dy=0,dz=0,yaw=0,scale=1.,brown=False):
        a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x+dx,y+dy,z+dz),u.Rotator(yaw=yaw))
        a.set_actor_scale3d(u.Vector(scale,scale,scale))
        a.set_folder_path(folder)
        a.set_actor_label('RodeoEnv_'+path.split('_')[-1])
        c=a.static_mesh_component
        c.set_static_mesh(u.load_asset(kit+'SM_'+path))
        if brown: c.set_material(c.static_mesh.get_material_index('Hide'),u.load_asset(kit+'MI_Kit_RodeoEnvHide'))
    for piece in (('Floor',),('Desert',0,-4600,0,0,.1),('Cliff',0,-7400,0,90),('RanchArch',0,-1300,0,90),('Bale',-500,300),('HayScatter',-500,300),
                  ('Wheel',-900,300,0,90),('Bunting',-1400,-600,0,-90),('FansA',1200,-500,0,90),('FansB',1200,-900,60,90),('Valance',1200,-1100,420,90)):
        place('RodeoEnv_'+piece[0],*piece[1:])
    for i,body in enumerate(('BullBody','BullBodyStar')):
        dx,dy=150+i*600,500
        place('RodeoEnv_'+body,dx,dy,75)
        place('Rodeo_BullHead',dx+102,dy,120)
        place('Rodeo_BullTail',dx-112,dy,128,brown=True)
        for lx,ly in ((75,38),(-70,32)):
            for side in (-1,1): place('Rodeo_BullLeg',dx+lx,dy+side*ly,79,brown=lx<0)
    return u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
