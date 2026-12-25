"""Ducks in a Row: bring the bath meshes and their materials into the editor. Editor MCP Python, not playing.
    exec(open("G:/Documents/Projects/BallMania/Tools/ducks_import.py", encoding="utf-8").read())
    print(check_names())                 # changes nothing: what would be made, and any name that is already somebody else's
    print(await import_bath())           # all 27 meshes and 26 colours; safe to rerun
    print(await import_bath(["SM_Bath_Duck"]))      # some meshes only
Everything comes from Tools/blender/assets/bathtub.py (colours, collision list) and Imports/Meshes/Kit/manifest.json (slots), through
Tools/kit_import.py, which turns Nanite off, keeps the flat normals and saves each asset by name.
Everything made here gets the metadata tag BathSet. A name that exists without the tag stops the import before anything is touched."""
import json
import unreal

HOME = "G:/Documents/Projects/BallMania/"
FOLDER = "/Game/BallMania/Art/Stylised/Kit"
MODULE, TAG = "bathtub", "BathSet"


def _kit():
    ns = {"__name__": "kit_import"}
    if "call_tool" in globals():
        ns["call_tool"] = globals()["call_tool"]
    exec(compile(open(HOME + "Tools/kit_import.py", encoding="utf-8-sig").read(), "kit_import.py", "exec"), ns)
    return ns


def _names(kit):
    manifest = json.load(open(HOME + "Imports/Meshes/Kit/manifest.json"))
    return {n: e for n, e in manifest.items() if e.get("module") == MODULE}, ["MI_Kit_" + n for n in kit["module_data"](MODULE)["EXTRA_COLOURS"]]


def check_names():
    lib, kit = unreal.EditorAssetLibrary, _kit()
    meshes, colours = _names(kit)
    new, ours, taken = [], [], []
    for name in colours + list(meshes):
        path = "%s/%s" % (FOLDER, name)
        if not lib.does_asset_exist(path):
            new.append(name)
        else:
            (ours if lib.get_metadata_tag(unreal.load_asset(path), TAG) else taken).append(name)
    borrowed = {m for e in meshes.values() for m in e["slots"].values() if m.rsplit("/", 1)[-1] not in colours}
    missing = sorted(m for m in borrowed if not lib.does_asset_exist(m))
    return dict(new=new, ours=ours, taken=taken, missing=missing)


def _tag(names):
    lib = unreal.EditorAssetLibrary
    for name in names:
        asset = unreal.load_asset("%s/%s" % (FOLDER, name))
        lib.set_metadata_tag(asset, TAG, "1")
        if not lib.save_loaded_asset(asset, False):
            raise RuntimeError("%s was not saved: is another editor holding it?" % name)


async def import_bath(only=None):
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop Play first")
    found = check_names()
    if found["taken"] or found["missing"]:
        raise RuntimeError("Nothing imported. Names already in use: %s. Shared materials not found: %s" % (found["taken"], found["missing"]))
    kit = _kit()
    meshes, colours = _names(kit)
    if only and set(only) - set(meshes):
        raise RuntimeError("Not in the manifest: %s" % sorted(set(only) - set(meshes)))
    # tagged as each one lands, so a run that stops half way can be run again
    for name in colours:
        if name in found["new"]:
            kit["_instance"](name[len("MI_Kit_"):])
            _tag([name])
    kit["make_materials"](MODULE)
    kit["make_materials"] = lambda module: None           # once is enough: import_kit would do it again for every mesh
    done, tools = [], unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    bare = set(kit["module_data"](MODULE)["NO_COLLISION"])
    for name in only or list(meshes):
        try:
            await kit["import_kit"](MODULE, names=[name])
        finally:
            if unreal.EditorAssetLibrary.does_asset_exist("%s/%s" % (FOLDER, name)):
                _tag([name])
        mesh = unreal.load_asset("%s/%s" % (FOLDER, name))
        for slot, path in meshes[name]["slots"].items():
            i = mesh.get_material_index(slot)
            if i < 0 or mesh.get_material(i) != unreal.load_asset(path):
                raise RuntimeError("%s: slot %s did not get %s" % (name, slot, path))
        hulls = tools.get_convex_collision_count(mesh) + tools.get_simple_collision_count(mesh)
        want = 0 if name in bare else 12 if name == "SM_Bath_Float" else 1
        if hulls != want or tools.get_nanite_settings(mesh).enabled:
            raise RuntimeError("%s: %d collision pieces, expected %d; Nanite %s" % (name, hulls, want, tools.get_nanite_settings(mesh).enabled))
        box = mesh.get_bounding_box()
        size = box.max - box.min
        done.append("%s %d x %d x %d" % (name, round(size.x), round(size.y), round(size.z)))
    return done
