"""Import the key and button icons made by `prompt_icons.py`.

Run in the editor's Python (it uses `unreal`). Imports every PNG under
`Imports/UI/Prompts/<Device>/` to `/Game/BallMania/UI/Prompts/<Device>/`,
replacing what is there, sets them up as UI textures and saves them.
"""
import os

import unreal

SOURCE = os.path.join(unreal.Paths.project_dir(), "Imports", "UI", "Prompts")
DEST = "/Game/BallMania/UI/Prompts"


def import_all():
    tasks = []
    for device in sorted(os.listdir(SOURCE)):
        folder = os.path.join(SOURCE, device)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if not name.lower().endswith(".png"):
                continue
            task = unreal.AssetImportTask()
            task.filename = os.path.join(folder, name).replace("\\", "/")
            task.destination_path = DEST + "/" + device
            task.destination_name = os.path.splitext(name)[0]
            task.automated = True
            task.replace_existing = True
            task.save = False
            tasks.append(task)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
    done = 0
    for task in tasks:
        path = task.destination_path + "/" + task.destination_name
        texture = unreal.load_asset(path)
        if texture is None:
            unreal.log_warning("prompt icon not imported: " + path)
            continue
        texture.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        texture.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        # the icons are drawn at about a third of their size, so they need mips
        texture.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
        texture.set_editor_property("never_stream", True)
        texture.set_editor_property("srgb", True)
        unreal.EditorAssetLibrary.save_asset(path, only_if_is_dirty=False)
        done += 1
    return "%d of %d icons imported to %s" % (done, len(tasks), DEST)


RESULT = import_all()
