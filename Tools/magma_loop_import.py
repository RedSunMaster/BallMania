"""Editor MCP Python: exec(open(...).read()); await import_loop(call_tool)."""

import sys

import unreal

sys.path.insert(0, "G:/Documents/Projects/BallMania/Tools")
import kit_import


async def import_loop(tool, only=None):
    names = kit_import.module_meshes("magma_loop")
    assert len(names) == 32 and all(n.startswith("SM_MagmaLoop_") for n in names)
    assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()
    kit_import.call_tool = tool
    done = []
    if only:
        assert set(only) <= set(names)
    for name in only or names:
        assert not unreal.EditorLevelLibrary.get_pie_worlds(False), "UE_busy"
        await kit_import.import_kit("magma_loop", names=[name])
        assert not unreal.EditorLevelLibrary.get_pie_worlds(False), "UE_busy"
        mesh = unreal.load_asset(kit_import.KIT + "/" + name)
        assert mesh and mesh.get_num_sections(0) > 0, name
        assert unreal.EditorAssetLibrary.save_loaded_asset(mesh, only_if_is_dirty=False), name
        done.append(name)
    return done
