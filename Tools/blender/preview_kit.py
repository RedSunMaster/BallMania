"""Build one asset module, export its FBX files (no manifest write, so packs can build in parallel), and render
review images plus stats. Use this while making a pack; run build_kit.py at the end to update the manifest.

    blender --background --python Tools/blender/preview_kit.py -- <module> [--only SM_Name,SM_Other] [--no-fbx]

Writes:
  Imports/Previews/<module>/<SM_Name>.png   512x512, 3/4 view from the front-left (+X is forward, -Y left),
                                           with a 0.5 m player ball (pink) beside it for scale
  Imports/Previews/<module>/<SM_Name>_back.png   3/4 view from behind-right
  Imports/Previews/<module>/_lineup.png     every asset in a row-wrapped grid, 1600x900
  Imports/Previews/<module>/stats.json      triangles, size (m), bounds min/max, slots used, collision pieces
Workbench renderer (no GPU context needed). Colours come from props_palette (and the module's EXTRA_COLOURS).
"""
import sys, os, math, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import bpy, bmesh
from mathutils import Vector
import kit_lib as K
import props_palette as P

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    raise SystemExit("usage: preview_kit.py -- <module> [--only a,b] [--no-fbx]")
MOD = argv[0]
ONLY = None
if "--only" in argv:
    ONLY = set(argv[argv.index("--only") + 1].split(","))
FBX = "--no-fbx" not in argv
OUT = os.path.join(K.ROOT, "Imports", "Previews", MOD)
os.makedirs(OUT, exist_ok=True)

mod = importlib.import_module(MOD)
EXTRA = getattr(mod, "EXTRA_COLOURS", {})


def srgb(c):
    return tuple(pow(max(0.0, v), 1 / 2.2) for v in c)


def setup(res_x, res_y):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_object_outline = True
    sh.object_outline_color = (0.1, 0.07, 0.12)
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    sh.show_specular_highlight = False
    sh.show_backface_culling = True      # flipped normals show as holes
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.62, 0.74, 0.86)
    sc.view_settings.view_transform = "Standard"
    if not sc.camera:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
        cam.data.type = "ORTHO"
        cam.data.clip_end = 5000
        sc.camera = cam
    return sc.camera


def paint(objs, slots):
    for o in objs:
        if o.name.startswith("UCX_"):
            o.hide_render = True
            continue
        for i, m in enumerate(o.data.materials):
            if m is None:
                continue
            path = slots.get(m.name, m.name)
            mat = bpy.data.materials.get("pv_" + path) or bpy.data.materials.new("pv_" + path)
            mat.diffuse_color = (*P.preview_colour(path, EXTRA), 1.0)
            o.data.materials[i] = mat


def ball(at):
    me = bpy.data.meshes.new("pv_ball")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.25)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("pv_ball", me)
    bpy.context.collection.objects.link(ob)
    mat = bpy.data.materials.get("pv_ballmat") or bpy.data.materials.new("pv_ballmat")
    mat.diffuse_color = (1.0, 0.25, 0.55, 1.0)
    me.materials.append(mat)
    ob.location = at
    return ob


def bounds(objs):
    pts = [o.matrix_world @ v.co for o in objs if not o.name.startswith("UCX_") for v in o.data.vertices]
    if not pts:
        return Vector((0, 0, 0)), Vector((0, 0, 0))
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def aim(cam, lo, hi, yaw_deg, pitch_deg, aspect=1.0):
    c = (lo + hi) / 2
    size = max((hi - lo).length, 0.5)
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    d = Vector((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))
    cam.location = c + d * (size * 3 + 10)
    cam.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    cam.data.ortho_scale = size * 1.08 * max(1.0, aspect)


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def tris(objs):
    n = 0
    for o in objs:
        if o.name.startswith("UCX_"):
            continue
        for p in o.data.polygons:
            n += len(p.vertices) - 2
    return n


stats = {}
lineup = []
for a in mod.ASSETS:
    if ONLY and a.name not in ONLY:
        continue
    K.reset_scene()
    objs = a.build()
    if FBX:
        K.export_fbx(a.name, objs)
    vis = [o for o in objs if not o.name.startswith("UCX_")]
    lo, hi = bounds(objs)
    used = sorted({o.data.materials[p.material_index].name for o in vis for p in o.data.polygons
                   if o.data.materials and o.data.materials[p.material_index]})
    missing = [s for s in used if s not in a.slots]
    stats[a.name] = {
        "tris": tris(objs), "size_m": [round(v, 2) for v in (hi - lo)],
        "min": [round(v, 2) for v in lo], "max": [round(v, 2) for v in hi],
        "slots_used": used, "slots_without_material": missing,
        "collision_pieces": len([o for o in objs if o.name.startswith("UCX_")]),
        "objects": [o.name for o in objs],
    }
    paint(objs, a.slots)
    cam = setup(512, 512)
    b = ball((lo.x - 0.45, (lo.y + hi.y) / 2, lo.z + 0.25 if lo.z > -50 else 0.25))
    l2, h2 = bounds(vis + [b])
    aim(cam, l2, h2, -35, 24)
    render(os.path.join(OUT, a.name + ".png"))
    aim(cam, l2, h2, 145, 30)
    render(os.path.join(OUT, a.name + "_back.png"))
    print("preview", a.name, stats[a.name]["tris"], "tris", stats[a.name]["size_m"])

# lineup: rebuild everything side by side along X, wrapped into rows
if not ONLY:
    K.reset_scene()
    x = y = row_d = 0.0
    row_w = 0.0
    built = []
    sizes = []
    for a in mod.ASSETS:
        objs = a.build()
        paint(objs, a.slots)
        lo, hi = bounds(objs)
        sizes.append((objs, lo, hi))
    total_w = sum((hi.x - lo.x) + 1.0 for _, lo, hi in sizes)
    wrap = max(12.0, math.sqrt(max(total_w, 1) * 6))
    for objs, lo, hi in sizes:
        w, d = hi.x - lo.x, hi.y - lo.y
        if x > 0 and x + w > wrap:
            x, y, row_d = 0.0, y + row_d + 1.5, 0.0
        for o in objs:
            o.location.x += x - lo.x
            o.location.y += y - lo.y
            o.location.z += -lo.z
        x += w + 1.0
        row_d = max(row_d, d)
        built += objs
    bpy.context.view_layer.update()
    cam = setup(1600, 900)
    lo, hi = bounds(built)
    aim(cam, lo, hi, -60, 40, aspect=1.25)
    render(os.path.join(OUT, "_lineup.png"))

old = {}
sp = os.path.join(OUT, "stats.json")
if ONLY and os.path.exists(sp):
    old = json.load(open(sp))
old.update(stats)
json.dump(old, open(sp, "w"), indent=2)
print("PREVIEW_DONE", MOD, len(stats), "assets ->", OUT)
