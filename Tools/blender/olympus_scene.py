"""Review render: the Olympus pieces laid out as the Lightning Rod map will use them (no FBX, nothing imported).

    blender --background --python Tools/blender/olympus_scene.py

Writes Imports/Previews/olympus/_scene_*.png. The map builder (Tools/lightning_rod_build.py) started from this layout and has since moved on: its arches stand
on the parapet behind each ramp, not over the ramp feet.
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import bpy
from mathutils import Vector
import kit_lib as K
import props_palette as P
import olympus as O
import storm as S

OUT = os.path.join(K.ROOT, "Imports", "Previews", "olympus")
K.reset_scene()
EXTRA = dict(S.EXTRA_COLOURS, **O.EXTRA_COLOURS)
PROTO = {}


def material(path):
    """Principled material from the kit colour spec: (colour, variation, glow, roughness[, glow colour])."""
    mat = bpy.data.materials.get("pv_" + path)
    if mat:
        return mat
    name = path.rsplit("/", 1)[-1].replace("MI_Kit_", "")
    spec = EXTRA.get(name) or P.PALETTE.get(name)
    col = tuple(spec[0]) if spec else P.preview_colour(path, EXTRA)
    mat = bpy.data.materials.new("pv_" + path)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = spec[3] if spec else 0.9
    glow = spec[2] if spec else 0.0
    if glow > 0:
        bsdf.inputs["Emission Color"].default_value = (*(spec[4] if len(spec) > 4 else col), 1.0)
        bsdf.inputs["Emission Strength"].default_value = glow
    return mat


def proto(mod, name):
    if name not in PROTO:
        a = next(x for x in mod.ASSETS if x.name == name)
        objs = a.build()
        for o in objs:
            if o.name.startswith("UCX_"):
                bpy.data.objects.remove(o)
                continue
            for i, m in enumerate(o.data.materials):
                o.data.materials[i] = material(a.slots.get(m.name, m.name))
            o.hide_render = True
            PROTO[name] = o
    return PROTO[name]


def put(name, loc, yaw=0.0, scale=1.0, mod=O):
    src = proto(mod, name)
    ob = bpy.data.objects.new(name + "_i", src.data)
    bpy.context.collection.objects.link(ob)
    ob.location, ob.rotation_euler, ob.scale = loc, (0, 0, math.radians(yaw)), (scale,) * 3
    return ob


def polar(r, deg, z=0.0):
    return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)), z)


# ---- the arena (LAYOUT: copy these numbers into the map builder, x100 for cm, yaw sign flips with FBX Y) ----
put("SM_Olympus_Base", (0, 0, 0))
put("SM_Olympus_Meander", (0, 0, 0))
put("SM_Olympus_Terrace", (0, 0, 0))
put("SM_Olympus_Dome", (0, 0, 3.0))
for i in range(4):
    a = 90 * i
    put("SM_Olympus_Ramp", polar(21.0, a), yaw=a - 90)
    put("SM_Olympus_Arch", polar(21.9, a), yaw=a - 90)
    put("SM_Olympus_Step", polar(14.7, a + 45), yaw=a + 45)
for i in range(36):                                   # parapet: columns on the tall blocks, braziers between
    a = (i + 0.5) * 10
    if i % 3 == 0:
        broken = i in (9, 21, 30)
        put("SM_Olympus_ColumnBroken" if broken else "SM_Olympus_Column", polar(26.35, a, 1.09), yaw=a)
    elif i % 3 == 2 and (i // 3) % 2 == 0:
        put("SM_Olympus_Brazier", polar(26.3, a, 0.5), yaw=a)
# ---- cloud collar, cloud sea, horizon ----
import random
rnd = random.Random(7)
for i in range(16):
    a = i * 22.5 + rnd.uniform(-6, 6)
    put("SM_Olympus_CloudBank" + "AB"[i % 2], polar(rnd.uniform(31, 36), a, rnd.uniform(-9.0, -6.0)),
        yaw=a + 90 + rnd.uniform(-25, 25), scale=rnd.uniform(0.9, 1.25))
for i in range(26):
    a = i * 360 / 26 + rnd.uniform(-8, 8)
    put("SM_Olympus_CloudBankB", polar(rnd.uniform(50, 95), a, rnd.uniform(-24, -15)), yaw=rnd.uniform(0, 360),
        scale=rnd.uniform(1.8, 2.8))
for i in range(9):
    a = i * 40 + rnd.uniform(-10, 10)
    put("SM_Olympus_CloudTower", polar(rnd.uniform(150, 190), a, rnd.uniform(-45, -30)), yaw=rnd.uniform(0, 360),
        scale=rnd.uniform(0.9, 1.4))
for a, r, z, temple in ((35, 62, 4, True), (160, 70, 9, True), (255, 58, -2, False), (300, 80, 12, True)):
    c = polar(r, a, z)
    put("SM_Olympus_Islet", c, yaw=a)
    if temple:
        put("SM_Olympus_Temple", (c[0], c[1], z + 0.3), yaw=a + 90)
    for k in range(3):
        put("SM_Olympus_Cypress", (c[0] + 5.5 * math.cos(k * 2.1 + a), c[1] + 5.5 * math.sin(k * 2.1 + a), z + 0.1))
put("SM_Storm_Thunderhead", (0, 0, 35.0), mod=S).visible_shadow = False

# ---- render (Cycles on the CPU: real light, so white clouds and glowing flames read) ----
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 40
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("sky")
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.35, 0.42, 0.9, 1.0)
bg.inputs["Strength"].default_value = 0.9
sc.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.color, sun.data.angle = 3.2, (1.0, 0.86, 0.66), math.radians(2)
sun.rotation_euler = (math.radians(52), 0, math.radians(-125))
sc.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
cam.data.clip_end = 2000
sc.camera = cam


def shot(name, eye, target, lens=28):
    cam.data.lens = lens
    cam.location = eye
    cam.rotation_euler = (Vector(eye) - Vector(target)).to_track_quat("Z", "Y").to_euler()
    sc.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)


shot("_scene_wide.png", (-52, -44, 34), (0, 0, 1))
shot("_scene_close.png", (-27, -24, 13), (0, 0, 3))
shot("_scene_player.png", (-23.0, -10.5, 3.4), (0, 0, 4.5), lens=22)
shot("_scene_top.png", (0, -0.1, 75), (0, 0, 0), lens=30)
print("SCENE_DONE")
