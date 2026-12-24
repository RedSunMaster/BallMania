"""Preview sheet of things worn on a ball (hats, moving hats, face extras). Writes only the sheet you name: no FBX, no manifest.

    blender --background --python Tools/blender/wear_preview.py -- <module> <out.png> [--only Name,Name] [--with SM_Hat_Cap] [--phase 0.25]

<module> is a file in Tools/blender/assets with ASSETS (kit_lib.Asset). Each asset gets a row of four views on a 0.25 m ball
drawn in a mid blue: three-quarter front, front, side, and from behind and above (how players see their own ball).
A module may define PARTS = {asset name: [(part asset name, pivot (x, y, z), rotation (rx, ry, rz) in degrees at --phase 1)]}
so a hat that is made of a body and a moving part is shown together; --phase scales the rotation, to check the part in motion.
--with adds a second asset from assets/hats.py, to check that an extra fits under a hat.
Rendered with Workbench, so it needs no GPU context.
"""
import sys, os, math, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import bpy, bmesh
from mathutils import Euler, Vector
import kit_lib as K

SIZE = 256
VIEWS = [(-35, 18), (0, 8), (-90, 8), (180, 32)]          # yaw and pitch of the camera; forward is +X
GUESS = {                                                  # rough colours for kit materials
    "Lilac": (.72, .55, .95), "Cream": (.98, .92, .78), "Sun": (1, .78, .15), "BombIron": (.16, .15, .2), "Gold": (1, .72, .12),
    "MilkWhite": (.98, .98, .96), "CandyRed": (.92, .18, .2), "Silver": (.75, .78, .84), "Cocoa": (.5, .3, .18), "Frosting": (1, .62, .78),
    "Mint": (.45, .85, .6), "DockWoodLight": (.82, .62, .4), "Blueberry": (.3, .42, .9), "Chocolate": (.32, .19, .12), "Peach": (1, .7, .5),
}
WORDS = [("Black", (.12, .12, .15)), ("Ink", (.13, .1, .2)), ("White", (.96, .96, .95)), ("Red", (.88, .2, .2)), ("Blue", (.25, .45, .9)),
         ("Green", (.3, .7, .35)), ("Leaf", (.35, .7, .3)), ("Grass", (.45, .75, .3)), ("Yellow", (1, .82, .2)), ("Orange", (1, .55, .15)),
         ("Pink", (1, .5, .7)), ("Purple", (.55, .35, .8)), ("Teal", (.15, .65, .65)), ("Wood", (.6, .4, .25)), ("Brass", (.85, .65, .3)),
         ("Metal", (.6, .63, .7)), ("Stone", (.6, .58, .56)), ("Rope", (.8, .68, .45)), ("Straw", (.92, .8, .45)), ("Glass", (.6, .85, .95)),
         ("Clay", (.75, .45, .32)), ("Sand", (.92, .82, .58)), ("Pumpkin", (.95, .5, .1)), ("Snow", (.95, .97, 1)), ("Ice", (.7, .9, 1))]


REAL = os.path.join(K.ROOT, "Saved", "Customise2", "kit_colours.json")      # linear colours read from the material instances
REAL = json.load(open(REAL)) if os.path.exists(REAL) else {}


def colour(path):
    n = path.rsplit("MI_Kit_", 1)[-1].split(".")[0]
    if n in GUESS:
        return GUESS[n]
    if any(REAL.get(n, ())):
        return [v ** (1 / 2.2) for v in REAL[n]]
    return next((c for w, c in WORDS if w in n), (.8, .8, .8))


def mat(name, c):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*[v ** 2.2 for v in c], 1)
    return m


def build(asset):
    objs = [o for o in asset.build() if not o.name.startswith("UCX")]
    for o in objs:
        for i, s in enumerate(o.data.materials):
            o.data.materials[i] = mat("p_" + asset.slots[s.name.split(".")[0]].rsplit("/", 1)[-1], colour(asset.slots[s.name.split(".")[0]]))
    return objs


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = {a[i][2:]: a[i + 1] for i in range(2, len(a) - 1, 2)}
    mod, out = importlib.import_module(a[0]), os.path.abspath(a[1])
    by = {x.name: x for x in mod.ASSETS}
    parts = getattr(mod, "PARTS", {})
    pieces = {p[0] for v in parts.values() for p in v}
    names = [n for n in by if n not in pieces and "Station" not in n and (not opt.get("only") or any(w in n for w in opt["only"].split(",")))]
    K.reset_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = SIZE * len(VIEWS), SIZE * len(names)
    sc.render.image_settings.file_format = "PNG"
    sh = sc.display.shading
    sh.light, sh.color_type, sh.show_object_outline, sh.show_cavity = "STUDIO", "MATERIAL", True, True
    sh.object_outline_color, sh.show_specular_highlight = (.17, .1, .25), False
    sh.background_type, sh.background_color = "VIEWPORT", (.82, .86, .9)
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera, cam.data.type = cam, "ORTHO"
    cell, rows = 1.0, len(names)                           # every view is a turned copy in one grid, so it is a single render
    cam.data.sensor_fit, cam.data.ortho_scale = "HORIZONTAL" if len(VIEWS) >= rows else "VERTICAL", cell * max(len(VIEWS), rows)
    cam.location, cam.rotation_euler = (cell * (len(VIEWS) - 1) / 2, -20, -cell * (rows - 1) / 2), (math.pi / 2, 0, 0)
    phase = float(opt.get("phase", 0))
    for r, n in enumerate(names):
        objs = build(by[n])
        for pn, pivot, rot in parts.get(n, []):
            for o in build(by[pn]):
                o.location, o.rotation_euler = Vector(pivot), Euler([math.radians(v * phase) for v in rot])
                objs.append(o)
        if opt.get("with"):
            import hats
            objs += build(next(x for x in hats.ASSETS if x.name == opt["with"]))
        me = bpy.data.meshes.new("ball"); bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=.25); bm.to_mesh(me); bm.free()
        me.materials.append(mat("p_ball", (.36, .62, .95)))
        b = bpy.data.objects.new("ball", me); sc.collection.objects.link(b); objs.append(b)
        bpy.context.view_layer.update()
        for c, (yaw, pitch) in enumerate(VIEWS):
            # turn the piece so the camera's fixed look along +Y sees it from this yaw and pitch
            turn = Euler((math.radians(pitch), 0, 0)).to_matrix().to_4x4() @ Euler((0, 0, math.radians(-90 - yaw))).to_matrix().to_4x4()
            for o in objs:
                d = bpy.data.objects.new("v", o.data)
                d.matrix_world = turn @ o.matrix_world
                d.matrix_world.translation += Vector((c * cell, 0, -r * cell - .08))
                sc.collection.objects.link(d)
        for o in objs:
            o.hide_render = True
        tris = sum(len(p.vertices) - 2 for o in objs[:-1] for p in o.data.polygons)
        print("row %d %s  %d triangles" % (r, n, tris))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("sheet", out)


if __name__ == "__main__":
    main()
