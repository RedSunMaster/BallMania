"""Renders a menu icon for everything worn on a ball, sitting on a ball, for the customise menu.

    blender --background --python Tools/blender/hat_icons.py [-- hats hats_fun hats_fun2 hats_moving hats_moving2 face_extras]

No module names = all of them. Writes Imports/UI/Hats/T_Hat_<Name>.png and Imports/UI/Extras/T_Extra_<Name>.png
(256 x 256, transparent background). A module's PARTS (see wear_preview.py) are drawn in place on their hat. Workbench renderer, so it runs
headless without a GPU context. Slot colours approximate the kit materials; "Tint" uses a neutral lilac because
in game it becomes the player's secondary colour. The ball is drawn plain white so the hat reads.
Import with Tools/customise_import.py.
"""
import sys, os, math, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import bpy
from mathutils import Vector
import kit_lib as K
from wear_preview import build                                  # real kit colours

SIZE = 256

def setup_scene():
    K.reset_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.object_outline_color = (0.17, 0.1, 0.25)
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.show_specular_highlight = False
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    sc.camera = cam
    return cam


def frame(cam, objs, yaw=-35, pitch=18, fit=False):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    # three-quarter view from the front-left and a little above (hat forward is +X)
    yaw, pitch, dist = math.radians(yaw), math.radians(pitch), 5.0
    d = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
    cam.location = (c[0] + d[0] * dist, c[1] + d[1] * dist, c[2] + d[2] * dist)
    cam.rotation_euler = (math.pi / 2 - pitch, 0, math.pi / 2 + yaw)
    cam.data.ortho_scale = size * 1.2
    if fit:
        bpy.context.view_layer.update()
        seen = [cam.matrix_world.inverted() @ p for p in pts]
        x, y = [[min(q[i] for q in seen), max(q[i] for q in seen)] for i in (0, 1)]
        cam.location = cam.matrix_world @ Vector(((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, 0))
        cam.data.ortho_scale = max(x[1] - x[0], y[1] - y[0]) * 1.08


def ball():
    import bmesh
    me = bpy.data.meshes.new("ball")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.25)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("ball", me)
    bpy.context.collection.objects.link(ob)
    mat = bpy.data.materials.new("ico_ball")
    mat.diffuse_color = (0.9, 0.9, 0.92, 1.0)
    me.materials.append(mat)
    return ob


def main():
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["hats", "hats_fun", "hats_fun2", "hats_moving", "hats_moving2", "face_extras"]
    for mod in map(importlib.import_module, names):
        by, parts = {a.name: a for a in mod.ASSETS}, getattr(mod, "PARTS", {})
        pieces = {p[0] for v in parts.values() for p in v}
        for name in by:
            kind = name.split("_")[1]
            if kind not in ("Hat", "Extra") or name in pieces:
                continue
            cam = setup_scene()
            objs = build(by[name])
            for part, pivot, _ in parts.get(name, []):
                for o in build(by[part]):
                    o.location = pivot
                    objs.append(o)
            b = ball()
            bpy.context.view_layer.update()
            frame(cam, objs + [b])
            if kind == "Extra":                             # nearly from the front, where glasses and noses show, sized by what the camera sees
                frame(cam, objs + [b], yaw=-14, pitch=8, fit=True)
            folder = os.path.join(K.ROOT, "Imports", "UI", kind + "s")
            os.makedirs(folder, exist_ok=True)
            bpy.context.scene.render.filepath = os.path.join(folder, name.replace("SM_", "T_", 1) + ".png")
            bpy.ops.render.render(write_still=True)
            print("icon", name)


if __name__ == "__main__":
    main()
