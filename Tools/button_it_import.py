"""Editor MCP Python, outside play. exec this file, then await import_sewing() for the yarn, reels, sounds and icons,
or await import_env() for the scenery (Tools/blender/assets/sewing_env.py)."""
from pathlib import Path
import json
import unreal as u

SOURCE=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Imports'
KIT='/Game/BallMania/Art/Stylised/Kit'
BASE='/Game/BallMania/'
def media():
    tools=u.AssetToolsHelpers.get_asset_tools()
    for path in [*sorted((SOURCE/'Audio/Final').glob('S_*Sewing*.wav')),
                 SOURCE/'UI/T_Icon_ButtonIt.png',SOURCE/'UI/T_UI_YarnGlyph.png']:
        ui=path.suffix=='.png'
        dest=BASE+('UI' if ui else 'Audio')
        task=u.AssetImportTask()
        for k,v in dict(filename=str(path),destination_path=dest,automated=True,replace_existing=True,save=False).items():
            task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
        asset=u.load_asset(dest+'/'+path.stem)
        if ui:
            asset.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
            asset.set_editor_property('lod_group',u.TextureGroup.TEXTUREGROUP_UI)
            asset.set_editor_property('never_stream',True)
        else:
            music=path.stem.startswith('S_Music_')
            asset.set_editor_property('looping',music or path.stem=='S_Sewing_Rumble')
            asset.set_editor_property('sound_class_object',u.load_asset(BASE+'Audio/SCL_'+('Music' if music else 'Effects')))
        u.EditorAssetLibrary.save_loaded_asset(asset)

async def import_sewing():
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    ns={'call_tool':call_tool}
    exec((SOURCE.parent/'Tools/kit_import.py').read_text(encoding='utf-8-sig'),ns)
    done=await ns['import_kit']('sewing_box')
    assert len(done)==12,done
    manifest=json.loads((SOURCE/'Meshes/Kit/manifest.json').read_text())
    for name in done:
        mesh=u.load_asset(KIT+'/'+name)
        for slot in manifest[name]['slots']:
            assert mesh.get_material_index(slot)>=0,(name,slot)
    media()

def sewing_gallery(x=218000.,y=6200.,z=1500.):
    """Rebuild only Gallery/Sewing with a clean KitGallery open."""
    from math import cos,sin,tau
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='KitGallery'
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    folder='Gallery/Sewing'
    kit='/Game/BallMania/Art/Stylised/Kit/'
    old=[]
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path())==folder: old.append(a)
        elif (a.get_actor_location()-u.Vector(x,y,z)).length()<3500: raise RuntimeError('Gallery bay occupied')
    for a in old: actors.destroy_actor(a)
    def place(name,dx=0,dy=0,dz=0,yaw=0,**mats):
        a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x+dx,y+dy,z+dz),u.Rotator(0,0,yaw))
        a.set_folder_path(folder)
        a.set_actor_label('Sewing_'+name)
        c=a.static_mesh_component
        c.set_static_mesh(u.load_asset(kit+'SM_Sewing_'+name))
        for job,mat in mats.items():
            c.set_material(c.get_material_index(job),u.load_asset(kit+'MI_Kit_'+mat))
        return a
    place('CourtLarge')
    place('RimLarge')
    place('Yarn',-600,450,200)
    place('Yarn',0,450,200,Yarn='CandyRed',Strand='SewingCushion')
    place('Yarn',600,450,200,Yarn='SewingGold',Strand='SewingTape')
    place('Spool',-1150,-530)
    place('Thimble',-750,-550)
    place('Pincushion',0,-600)
    for i in range(5): place('Pin',180*cos(tau*i/5),-600+180*sin(tau*i/5),285)
    place('Scissors',1300,0,0,-90)
    place('BoxWall',0,-2600,0,-90)
    place('Button',-105,900,Tint='ChinaBlue',Trim='Mint')
    place('Button',105,900,Tint='CandyRed',Trim='SewingTape')
    u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()

async def import_env():
    """The 14 scenery meshes. Only the courts and rims keep collision."""
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    ns={'call_tool':call_tool}
    exec((SOURCE.parent/'Tools/kit_import.py').read_text(encoding='utf-8-sig'),ns)
    done=await ns['import_kit']('sewing_env')
    assert len(done)==14,done
    manifest=json.loads((SOURCE/'Meshes/Kit/manifest.json').read_text())
    tools=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    for name in done:
        mesh=u.load_asset(KIT+'/'+name)
        assert mesh.get_num_sections(0)==len(manifest[name]['slots']),name
        for slot in manifest[name]['slots']:
            assert mesh.get_material_index(slot)>=0,(name,slot)
        hulls=tools.get_convex_collision_count(mesh)+tools.get_simple_collision_count(mesh)
        assert (hulls>0)==('Court' in name or 'Rim' in name),(name,hulls)

def env_gallery(x=226000.,y=6200.,z=1500.,room_y=-16000.,room_z=5000.):
    """Rebuild only Gallery/SewingEnv with a clean KitGallery open: pieces on the large court, and the room with the box in it behind."""
    assert not u.EditorLevelLibrary.get_pie_worlds(False)
    assert u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name()=='KitGallery'
    assert not u.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    folder='Gallery/SewingEnv'
    old=[]
    for a in actors.get_all_level_actors():
        if str(a.get_folder_path())==folder: old.append(a)
        elif isinstance(a,u.StaticMeshActor):
            o,e=a.get_actor_bounds(False)
            if e.x>100000: continue
            for cy,cz,r in ((y,z,3500),(room_y,room_z,9100)):
                if abs(o.x-x)<r+e.x and abs(o.y-cy)<r+e.y and abs(o.z-cz)<r+e.z: raise RuntimeError('Gallery bay occupied by '+a.get_actor_label())
    for a in old: actors.destroy_actor(a)
    def place(name,dx=0,dy=0,dz=0,yaw=0,cy=y,cz=z):
        a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x+dx,cy+dy,cz+dz),u.Rotator(0,0,yaw))
        a.set_folder_path(folder)
        a.set_actor_label('SewingEnv_'+name)
        a.static_mesh_component.set_static_mesh(u.load_asset(KIT+'/SM_SewEnv_'+name))
    for piece in (('CourtLarge',),('RimLarge',),('FabricStack',-1100,-700),('FabricRolls',1100,-700),('TapeCoil',-300,-900),
                  ('ButtonTin',-900,300),('BigButton',-200,300),('Needle',700,400,0,20),('BoxWall',0,-2800,0,-90)): place(*piece)
    for name,yaw in (('Room',296),('BoxFloor',0),('Court',0),('Rim',0)): place(name,yaw=yaw,cy=room_y,cz=room_z)
    place('Lid',-970,3890,1240,104,cy=room_y,cz=room_z)
    return u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
