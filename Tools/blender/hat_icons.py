"""Renders a menu icon for every hat in assets/hats.py, sitting on a ball, for the customise menu.

    blender --background --python Tools/blender/hat_icons.py [-- --ball R,G,B --tint R,G,B]

Writes Imports/UI/Hats/T_Hat_<Name>.png (256 x 256, transparent background). Workbench renderer, so it runs
headless without a GPU context. Slot colours approximate the kit materials; "Tint" uses a neutral lilac because
in game it becomes the player's secondary colour. The ball is drawn plain white so the hat reads.
Import with Tools/customise_import.py.
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import bpy
import kit_lib as K
import hats

OUT = os.path.join(K.ROOT, "Imports", "UI", "Hats")
SIZE = 256

# sRGB-ish colours per material instance name (kept close to the kit instances)
COLOURS = {
    "Lilac": (0.72, 0.55, 0.95), "Cream": (0.98, 0.92, 0.78), "Sun": (1.0, 0.78, 0.15), "BombIron": (0.16, 0.15, 0.2),
    "Gold": (1.0, 0.72, 0.12), "MilkWhite": (0.98, 0.98, 0.96), "CandyRed": (0.92, 0.18, 0.2),
    "Silver": (0.75, 0.78, 0.84), "Cocoa": (0.5, 0.3, 0.18), "Frosting": (1.0, 0.62, 0.78), "Mint": (0.45, 0.85, 0.6),
    "DockWoodLight": (0.82, 0.62, 0.4), "Blueberry": (0.3, 0.42, 0.9),
}


def mat_for(path):
    name = path.rsplit("MI_Kit_", 1)[-1].split(".")[0]
    mat = bpy.data.materials.get("ico_" + name) or bpy.data.materials.new("ico_" + name)
    c = COLOURS.get(name, (0.8, 0.8, 0.8))
    mat.diffuse_color = (*[pow(v, 2.2) for v in c], 1.0)
    return mat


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


def frame(cam, objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    size = max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
    # three-quarter view from the front-left and a little above (hat forward is +X)
    yaw, pitch, dist = math.radians(-35), math.radians(18), 5.0
    d = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
    cam.location = (c[0] + d[0] * dist, c[1] + d[1] * dist, c[2] + d[2] * dist)
    cam.rotation_euler = (math.pi / 2 - pitch, 0, math.pi / 2 + yaw)
    cam.data.ortho_scale = size * 1.2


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
    os.makedirs(OUT, exist_ok=True)
    for name, fn, slot_names, over in hats.HATS:
        cam = setup_scene()
        asset = next(a for a in hats.ASSETS if a.name == "SM_Hat_" + name)
        objs = asset.build()
        for o in objs:
            for i, slot in enumerate(o.data.materials):
                o.data.materials[i] = mat_for(asset.slots[slot.name])
        b = ball()
        frame(cam, objs + [b])
        bpy.context.scene.render.filepath = os.path.join(OUT, "T_Hat_%s.png" % name)
        bpy.ops.render.render(write_still=True)
        print("icon", name)


main()
