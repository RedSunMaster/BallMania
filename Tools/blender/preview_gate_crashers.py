"""Gate Crashers without the engine: the rims, sample gates from the game's own camera, and the bridge seen from above.
    blender --background --python Tools/blender/preview_gate_crashers.py -- [shapes] [gates] [map] [ground]
shapes, gates and map write PNGs to Saved/playtest25/gate-crashers/preview. ground measures the land under every tree and
building and writes the heights into GROUND in Tools/gate_crashers_layout.py: run it after moving a piece or changing the land.
Colours are the material instances' own; the light is a stand-in."""
import importlib
import math
import os
import random
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets"), os.path.dirname(HERE)]
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import kit_lib as K  # noqa: E402
import props_palette as P  # noqa: E402
import castle, gate_crashers_env, gate_crashers_shapes_kit as SK, props_castle  # noqa: E402,E401
import gate_crashers_shapes as G  # noqa: E402
import gate_crashers_layout as L  # noqa: E402
OUT = os.path.join(K.ROOT, "Saved", "playtest25", "gate-crashers", "preview")
BUILD = {a.name: a for m in (castle, gate_crashers_env, SK, props_castle) for a in m.ASSETS}
COLOUR = dict(Timber=(.332, .147, .063), Iron=(.147, .178, .254), Trim=(.85, .105, .018), RimFloor=(1, .62, .03), RimAir=(.02, .5, 1),
              CastleStone=(.47, .36, .24), CastleStoneDark=(.27, .2, .135), CastleRoof=(.2, .28, .45), CastleTrim=(.85, .105, .018), CastleMoat=(.08, .32, .3),
              CastleGravel=(.62, .51, .37), CastleCourt=(.62, .52, .385), CastleStonePale=(.64, .55, .42), CastleStoneFar=(.54, .46, .365), CastleGrass=(.13, .235, .06), CastleGrassDark=(.075, .15, .045))
GLOW = dict(RimFloor=.8, RimAir=.9, CastleCourt=.25, CastleStonePale=.3)


def material(path):
    name = path.rsplit("_", 1)[-1]
    m = bpy.data.materials.get("pv_" + name)
    if not m:
        m = bpy.data.materials.new("pv_" + name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        c = COLOUR.get(name) or (P.PALETTE[name][0] if name in P.PALETTE else tuple(P.preview_colour(path))[:3])
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value = 1
        b.inputs["Specular IOR Level"].default_value = .1
        if name in GLOW:
            b.inputs["Emission Color"].default_value = (*c, 1)
            b.inputs["Emission Strength"].default_value = GLOW[name]
    return m


MESH = {}


def mesh(name):
    if name not in MESH:
        a = BUILD[name]
        objs = a.build()
        for o in objs[1:]:
            bpy.data.objects.remove(o)
        d = objs[0].data
        for i, m in enumerate(d.materials):
            d.materials[i] = material(a.slots[m.name])
        MESH[name] = d
        bpy.data.objects.remove(objs[0])
    return MESH[name]


def put(name, x, y, z=0, yaw=0, scale=(1, 1, 1), over=None):
    """Unreal centimetres and yaw, y the other way in Blender."""
    d = mesh(name)
    if over:
        d = d.copy()
        for i, s in enumerate(BUILD[name].slots):
            if s in over:
                d.materials[i] = material("MI_Kit_" + over[s])
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
    o.matrix_world = Matrix.Translation((x / 100, -y / 100, z / 100)) @ Matrix.Rotation(math.radians(-yaw), 4, "Z") @ Matrix.Diagonal((*s, 1))
    return o


def bridge(wide):
    half = 600 if wide else 400
    for x in range(-1000, 1200, 400):
        put("SM_GC_BridgeDeck", x, 0, scale=(1, 2 * half / 1200, 1))
        for s in (-1, 1):
            put("SM_GC_Parapet", x, s * (half - 20))
    for e in (-1, 1):
        put("SM_GC_Gatehouse" if e > 0 else "SM_GC_Barbican", e * L.END, 0)
        for s in (-1, 1):
            put("SM_GC_Tower", e * (L.END + 180), s * 1100, -500, over=dict(Red="DuelBlue") if e > 0 else None)
    for r in L.rows():
        if r["mesh"] not in BUILD:
            continue
        if r["tags"] and r["tags"][0] != ("Extension" if wide else "NoExtension"):
            continue
        o = put(r["mesh"], r["x"], r["y"], r["z"], r["yaw"], r["scale"], r["over"])
        if r["end"]:
            a, b = Vector((r["x"], -r["y"], r["z"])) / 100, Vector((r["end"][0], -r["end"][1], r["end"][2])) / 100
            o.matrix_world = Matrix.Translation(a) @ (a - b).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, (a - b).length / 9.75, 1))


def gate(x, wide, holes):
    w = put("SM_GC_ShapeWallWide" if wide else "SM_GC_ShapeWall", x, 0)
    w.data = w.data.copy()
    for s, y, z, size in holes:                               # what the material's mask does in the engine
        name = G.NAMES[s]
        pts = [(y - a * size * 1.05, z + (b * 1.05 if b or s >= G.FLOORS else -.2) * size) for a, b in G.OUTLINES[name]]
        cut = bpy.data.meshes.new("cut")
        n = len(pts)
        v = [(x / 100 + dx, -a / 100, b / 100) for dx in (-1, 1) for a, b in pts]
        cut.from_pydata(v, [], [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)])
        o = bpy.data.objects.new("cut", cut)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.update()
        b = w.modifiers.new("c", "BOOLEAN")
        b.operation, b.object, b.solver, b.use_self = "DIFFERENCE", o, "EXACT", True
        bpy.context.view_layer.objects.active = w
        bpy.ops.object.modifier_apply(modifier="c")
        bpy.data.objects.remove(o)
        put("SM_GC_Rim_" + name, x, y, z, scale=(1, size / 100, size / 100))


def ball(x, y, z=27, c=(.03, .13, .6)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=.25, location=(x / 100, -y / 100, z / 100), rotation=(.5, .3, x))
    o = bpy.context.object
    for n, v in ((str(c), c), ("white", (.85, .85, .82))):
        m = bpy.data.materials.get("ball" + n) or bpy.data.materials.new("ball" + n)
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*v, 1)
        o.data.materials.append(m)
    for f in o.data.polygons:
        f.material_index = int((math.atan2(f.center.y, f.center.x) + math.pi) / (math.pi / 3)) % 2


def light():
    s = bpy.data.lights.new("sun", "SUN")
    s.energy, s.color, s.angle = 3.4, (1, .9, .72), .02
    o = bpy.data.objects.new("sun", s)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = Vector((math.cos(math.radians(82)) * .69, -math.sin(math.radians(82)) * .69, -.72)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .68, .9, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .75


def shoot(name, eye, look, fov=80, size=(1600, 900), ortho=0):
    c = bpy.data.cameras.new("cam")
    c.clip_end = 3000
    o = bpy.data.objects.new("cam", c)
    bpy.context.collection.objects.link(o)
    e, t = (Vector((p[0] / 100, -p[1] / 100, p[2] / 100)) for p in (eye, look))
    o.location, o.rotation_euler = e, (t - e).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho / 100
    c.lens_unit, c.angle = "FOV", math.radians(fov)
    r = bpy.context.scene.render
    r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage = "BLENDER_EEVEE", size[0], size[1], 100
    r.image_settings.file_format = "PNG"
    bpy.context.scene.view_settings.view_transform = "Standard"
    bpy.context.scene.camera = o
    r.filepath = os.path.join(OUT, name + ".png")
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print("WROTE", r.filepath)


def clean():
    K.reset_scene()
    MESH.clear()


def shapes():
    """All eleven rims in a stretch of wall, each with the ball it has to let through: the first gates' size and the last ones'."""
    for name, first, count, step in (("shapes_floor", 0, G.FLOORS, 225), ("shapes_air", G.FLOORS, len(G.AIR), 200)):
        for size in (52, 34):
            clean()
            put("SM_GC_BridgeDeck", 0, 0, scale=(3, 1.2, 1))
            z = 0 if first == 0 else 275 - (size - 15)
            holes = [(first + i, (i - (count - 1) / 2) * step, z, size) for i in range(count)]
            gate(0, True, holes)
            for i, y, up, s in holes:
                ball(-45, y, up or 27, (.03, .13, .6) if first == 0 else (.7, .03, .03))
            light()
            shoot("%s_%d" % (name, size), (-1500, 0, 330), (0, 0, 200), 45, (1600, 640))


def gates():
    """The first, a middle and the last gate, seen by a player in the middle of the bridge as the gate comes."""
    for name, g, wide, seed, x in (("gate_first", 1, False, 3, 620), ("gate_middle", 6, False, 5, 560), ("gate_last", 12, False, 9, 520), ("gate_first_wide", 1, True, 2, 620), ("gate_middle_wide", 7, True, 4, 560)):
        clean()
        bridge(wide)
        holes, _ = G.lay(random.Random(seed), g, wide)
        gate(x, wide, holes)
        ball(0, 0)
        for i, (y, c) in enumerate(((-150, (.7, .03, .03)), (190, (.05, .4, .07)))):
            ball(60 - 90 * i, y, 27, c)
        light()
        shoot(name, (-880 * math.cos(math.radians(10)), 0, 27 + 40 + 880 * math.sin(math.radians(10))), (0, 0, 67), 80)


def shape_map():
    for wide in (False, True):
        clean()
        bridge(wide)
        light()
        tag = "wide" if wide else "narrow"
        shoot("map_above_" + tag, (0, 0, 9000), (.001, 0, 0), ortho=6600)
        shoot("map_side_" + tag, (0, 5200, 1500), (0, 0, 0), 50)
        shoot("map_castle_" + tag, (-300, 0, 260), (1200, 0, 260), 80)
        shoot("map_barbican_" + tag, (300, 0, 260), (-1200, 0, 260), 80)
    shoot("map_ends", (-3000, 2300, 1700), (0, 0, 0), 60)


def ground():
    clean()
    o = BUILD["SM_GCE_Land"].build()[0]
    tree = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
    asked = {}

    class Ask(dict):
        def get(self, key, z=None):
            x, y = map(float, key.split(","))
            if abs(x) < L.MOAT and abs(y) < 2000:            # in the water: its own height
                return z
            hit = tree.ray_cast(Vector((x / 100, -y / 100, 50)), Vector((0, 0, -1)))[0]
            assert hit, ("no ground under", key)
            asked[key] = round(hit.z * 100)
            return asked[key]
    L.GROUND = Ask()
    L.rows()
    text, line = "GROUND = {\n", "   "
    for k, v in asked.items():
        bit = ' "%s": %d,' % (k, v)
        if len(line) + len(bit) > 150:
            text, line = text + line + "\n", "   "
        line += bit
    path = os.path.join(K.ROOT, "Tools", "gate_crashers_layout.py")
    s = open(path, encoding="utf8").read()
    s2 = re.sub(r"GROUND = \{\n.*?\n\}\n", lambda m: text + line + "\n}\n", s, count=1, flags=re.S)
    open(path, "w", encoding="utf8", newline="\n").write(s2)
    print("GROUND", len(asked), "heights", min(asked.values()), "to", max(asked.values()))


for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["shapes", "gates", "map"]):
    dict(shapes=shapes, gates=gates, map=shape_map, ground=ground)[a]()
