"""Builds kit meshes headless and exports FBX + manifest.

    blender --background --python Tools/blender/build_kit.py -- [asset_module ...]

No module names = build every module in Tools/blender/assets. Writes Imports/Meshes/Kit/<name>.fbx,
Imports/Blender/Kit_<module>.blend and Imports/Meshes/Kit/manifest.json (name -> UE material slots).
"""
import sys, os, json, importlib, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import bpy
import kit_lib as K

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
mods = args or sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(HERE, "assets", "*.py")))
manifest_path = os.path.join(K.FBX_DIR, "manifest.json")
manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}

props_path = os.path.join(K.FBX_DIR, "props_materials.json")
props = json.load(open(props_path)) if os.path.exists(props_path) else {"colours": {}, "packs": {}}

for mod_name in mods:
    mod = importlib.import_module(mod_name)
    K.reset_scene()
    no_col = set(getattr(mod, "NO_COLLISION", []))
    for i, a in enumerate(mod.ASSETS):
        objs = a.build()
        K.export_fbx(a.name, objs)
        manifest[a.name] = {"fbx": a.name + ".fbx", "slots": a.slots, "module": mod_name}
        if mod_name.startswith("props_"):
            manifest[a.name]["collision"] = a.name not in no_col
        for o in objs:               # lay assets side by side in the saved .blend for review
            o.location.x += i * 12
    if mod_name.startswith("props_"):
        # colours the general prop packs need (Tools/props_import.py turns them into MI_Kit_* instances)
        import props_palette
        props["colours"].update(props_palette.PALETTE)
        props["colours"].update(getattr(mod, "EXTRA_COLOURS", {}))
        props["packs"][mod_name] = [a.name for a in mod.ASSETS]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K.BLEND_DIR, "Kit_%s.blend" % mod_name))
    print("built", mod_name)
json.dump(manifest, open(manifest_path, "w"), indent=2)
json.dump(props, open(props_path, "w"), indent=2)
