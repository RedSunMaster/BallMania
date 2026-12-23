"""The game's own wand, sounds and icons (no kit material but the wand's): await import_stage() in the editor. The theatre is imported separately by
Tools/hey_presto_set_import.py. The other magic_stage meshes were for the first 36 m stage and aren't used."""
from pathlib import Path
import unreal as u

async def import_stage():
    root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
    # only the wand and the one new material it needs: import_kit would make every material of the unused first stage
    kit={'call_tool':call_tool,'__name__':'kit_import'}
    exec((root/'Tools/kit_import.py').read_text(encoding='utf8'),kit)
    whole=kit['module_data']
    def wand_only(module):
        d=whole(module)
        d['EXTRA_COLOURS']={k:v for k,v in d['EXTRA_COLOURS'].items() if k=='StageWand'}
        return d
    kit['module_data']=wand_only
    await kit['import_kit']('magic_stage',names=['SM_Stage_Wand'])
    tasks=[]
    for folder,names,dest in [
        ('Audio/Final',['S_Stage_'+s+'.wav' for s in ('Hum','Drum','Presto','Trombone','Applause')]
                       +['S_Music_Stage.wav','S_Music_StageIntense.wav'],'Audio'),
        ('UI',['T_UI_WandGlyph.png','T_UI_HeyPresto.png'],'Minigames/HeyPresto')]:
        for name in names:
            task=u.AssetImportTask()
            task.filename=str(root/'Imports'/folder/name)
            task.destination_path='/Game/BallMania/'+dest
            task.automated=True
            task.replace_existing=True
            task.save=True
            tasks.append(task)
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    for t in tasks:
        assert t.imported_object_paths,t.filename
        if 'Music_Stage' in t.filename or 'Stage_Hum' in t.filename:
            sound=u.load_asset(t.imported_object_paths[0])
            sound.set_editor_property('looping',True)
            if 'Music_Stage' in t.filename:
                sound.set_editor_property('sound_class_object',u.load_asset('/Game/BallMania/Audio/SCL_Music'))
            u.EditorAssetLibrary.save_loaded_asset(sound)
