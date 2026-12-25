"""Ducks in a Row without the engine: pieces, the duck in all twelve ball colours, and the whole room with balls and ducks in it.
    blender --background --python Tools/blender/preview_ducks.py -- [piece:Name[,Name]] [colours] [play] [overview] ... [--fast]
Writes PNGs to Saved/new_games/2026-12-25/ducks/art. Colours are the materials' own; the light is a stand-in for the engine's."""
import importlib
import math
import os
import random
import struct
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets"), os.path.dirname(HERE)]
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import kit_lib as K  # noqa: E402
import props_palette as P  # noqa: E402
import bathtub as B  # noqa: E402
import ducks_layout as L  # noqa: E402
OUT = os.path.join(K.ROOT, "Saved", "new_games", "2026-12-25", "ducks", "art")
# BP_Character.BallColours, read from the asset on 25 December 2026
BALLS = [("blue", (.03, .18, .75)), ("red", (.75, .04, .03)), ("green", (.06, .45, .05)), ("yellow", (.95, .55, 0)), ("purple", (.35, .05, .55)),
         ("teal", (0, .45, .55)), ("pink", (.9, .12, .35)), ("orange", (.95, .2, 0)), ("lime", (.25, .55, 0)), ("navy", (.04, .04, .2)),
         ("brown", (.25, .09, .03)), ("black", (.05, .05, .05))]
# kit instances this set borrows, read from their assets the same day
OWN = {"Enamel": (.85, .8, .66), "Tile": (.624, .791, .745), "TileAlt": (.397, .651, .591), "Grout": (.292, .451, .413), "Sponge": (.78, .5, .24),
       "China": (.922, .896, .839), "ChinaBlue": (.076, .238, .584), "Silver": (.546, .591, .672), "Iron": (.147, .178, .254), "Brass": (.687, .376, .042),
       "Cream": (1, .72, .38), "Glass": (.521, .761, .855), "Worktop": (.485, .223, .078), "Curtain": (.871, .462, .068)}
METAL = {"BathChrome": (.75, .32), "Silver": (.9, .3), "Brass": (.6, .35), "PropMetal": (.6, .4)}
FAST = "--fast" in sys.argv
BUILD = {a.name: a for a in B.ASSETS}
EXTRA = dict(B.EXTRA_COLOURS)
for borrowed in ("kitchen", "props_harbour", "props_beach", "bazaar"):
    borrowed = importlib.import_module(borrowed)
    BUILD.update({a.name: a for a in borrowed.ASSETS if a.name in L.BORROWED})
    EXTRA.update(getattr(borrowed, "EXTRA_COLOURS", {}))


def kit_colour(name):
    """A shared kit instance's own Color, read from its file."""
    path = os.path.join(K.ROOT, "Content", "BallMania", "Art", "Stylised", "Kit", "MI_Kit_%s.uasset" % name)
    if os.path.exists(path):
        b = open(path, "rb").read()
        for i in range(len(b) - 16):
            if b[i + 12:i + 16] == b"\0\0\x80\x3f":
                v = struct.unpack_from("<4f", b, i)
                if any(v[:3]) and all(q == 0 or 1e-4 < q <= 1.5 for q in v[:3]):
                    return v[:3]


def material(name, colour=None, rough=None, glow=0):
    m = bpy.data.materials.get("pv_" + name)
    if m:
        return m
    spec = (colour, 0, 0, 1) if colour else EXTRA.get(name) or P.PALETTE.get(name) or (OWN.get(name) or kit_colour(name) or P.preview_colour("MI_Kit_" + name), 0, 0, 1)
    c, glow, rough = colour or spec[0], glow or spec[2], rough or spec[3]
    m = bpy.data.materials.new("pv_" + name)
    m.use_nodes = True
    t, link = m.node_tree.nodes, m.node_tree.links
    b = t["Principled BSDF"]
    # M_Kit_Master: 0.82 on downward faces to 1.12 on upward ones
    g, x, r, mul = t.new("ShaderNodeNewGeometry"), t.new("ShaderNodeSeparateXYZ"), t.new("ShaderNodeMapRange"), t.new("ShaderNodeVectorMath")
    r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = -1, 1, .82, 1.12
    mul.operation, mul.inputs[0].default_value = "SCALE", c
    link.new(g.outputs["Normal"], x.inputs[0]), link.new(x.outputs[2], r.inputs[0])
    link.new(r.outputs[0], mul.inputs["Scale"]), link.new(mul.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = max(.3, rough)
    b.inputs["Specular IOR Level"].default_value = .25
    if name in METAL:
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = METAL[name]
    if glow:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*c, 1), glow
    m.use_backface_culling = True
    return m


MESH = {}


def mesh(name, over=None):
    key = name + str(sorted((over or {}).items()))
    if key not in MESH:
        a = BUILD[name]
        objs = a.build()
        d = objs[0].data
        for o in objs:
            bpy.data.objects.remove(o)
        for i, m in enumerate(d.materials):
            job = m.name.split(".")[0]
            d.materials[i] = material((over or {}).get(job) or a.slots[job].rsplit("MI_Kit_", 1)[-1])
        MESH[key] = d
    return MESH[key]


def put(name, x, y, z=0, yaw=0, scale=1, over=None, pitch=0, roll=0):
    """Unreal centimetres and rotator, y the other way in Blender."""
    o = bpy.data.objects.new(name, mesh(name, over))
    bpy.context.collection.objects.link(o)
    s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
    o.matrix_world = (Matrix.Translation((x / 100, -y / 100, z / 100)) @ Matrix.Rotation(math.radians(-yaw), 4, "Z") @
                      Matrix.Rotation(math.radians(-pitch), 4, "Y") @ Matrix.Rotation(math.radians(roll), 4, "X") @ Matrix.Diagonal((*s, 1)))
    return o


def tint(i):
    n = "ball_" + BALLS[i][0]
    material(n, BALLS[i][1], .85)
    return {"Tint": n}


def ball(x, y, i, z=25, turn=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.25, location=(x / 100, -y / 100, z / 100), rotation=(.5, .35, turn))
    o = bpy.context.object
    o.data.materials.append(material("ball_" + BALLS[i][0], BALLS[i][1], .6))
    o.data.materials.append(material("ball_white", (.85, .85, .82), .6))
    for f in o.data.polygons:
        f.material_index = int((math.atan2(f.center.y, f.center.x) + math.pi) / (math.pi / 3)) % 2
        f.use_smooth = True
    return o


def sun(at, colour, energy, angle=1.5):
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.color, l.angle = energy, colour, math.radians(angle)
    o = bpy.data.objects.new("sun", l)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = Vector(at).to_track_quat("Z", "Y").to_euler()
    return l


def light(with_sun=True):
    if with_sun:
        sun((-.35, .6, .85), (1, .9, .74), 2.2)
    sky = L.LIGHTS["sky"]
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*sky["colour"], 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = sky["blender"]


def shoot(name, eye, look, fov=90, size=(1600, 900), ortho=0):
    """Unreal centimetres."""
    c = bpy.data.cameras.new("cam")
    c.clip_end = 3000
    o = bpy.data.objects.new("cam", c)
    bpy.context.collection.objects.link(o)
    e, t = (Vector((p[0] / 100, -p[1] / 100, p[2] / 100)) for p in (eye, look))
    o.location, o.rotation_euler = e, (t - e).to_track_quat("-Z", "Y").to_euler()
    c.lens_unit, c.angle = "FOV", math.radians(fov)
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho / 100
    sc = bpy.context.scene
    r = sc.render
    r.engine, r.resolution_x, r.resolution_y, r.resolution_percentage = "BLENDER_EEVEE", size[0], size[1], 100
    sc.eevee.taa_render_samples = 16 if FAST else 64
    r.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.camera = o
    r.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", r.filepath)


def clean():
    K.reset_scene()
    MESH.clear()


def slab(slot="BathWater", half=60):
    bpy.ops.mesh.primitive_plane_add(size=half * 2)
    bpy.context.object.data.materials.append(material(slot, None if slot in B.EXTRA_COLOURS else (.25, .62, .62), .5))


def ducks():
    """The duck close up, and in lines at the play camera's distance."""
    clean()
    slab()
    for k, (yaw, i) in enumerate(((-60, 0), (30, 1), (150, 3), (200, 6))):
        put("SM_Bath_Duck", 0, (k - 1.5) * 70, 0, yaw, over=tint(i))
    ball(-10, 190, 0)
    light()
    shoot("draft_duck", (-330, 20, 170), (0, 20, 15), 50, (1400, 560))
    clean()
    slab()
    light()
    line(0, 0, 0, 8, i=0, bend=.1), line(-350, -260, 0, 6, i=3, bend=-.12), line(-300, 300, 0, 6, i=5, bend=.05)
    play("draft_play", 0, 0)
    d = mesh("SM_Bath_Duck")
    print("DUCK", sum(len(p.vertices) - 2 for p in d.polygons), "tris", [round(max(v.co[i] for v in d.vertices) - min(v.co[i] for v in d.vertices), 3) for i in range(3)])


def sheet(name, *names):
    """Pieces side by side, each with a ball beside it."""
    clean()
    slab("BathWater", 200)
    x, far = 0, 0
    for n in names:
        d = mesh("SM_Bath_" + n)
        lo, hi = ([f(v.co[i] for v in d.vertices) for i in range(3)] for f in (min, max))
        print("INFO", n, sum(len(p.vertices) - 2 for p in d.polygons), "tris", [round(b - a, 2) for a, b in zip(lo, hi)], "z", round(lo[2], 2), round(hi[2], 2))
        put("SM_Bath_" + n, 0, x - lo[1] * 100)
        ball(-100 * (hi[0] + .5), x + 30, 0)
        x += (hi[1] - lo[1]) * 100 + 90
        far = max(far, hi[2] * 100)
    front = -1 if name.startswith("back") else 1          # most of the room faces +X
    sun((.35 * front, .6, .85), (1, .9, .74), 2.2)
    light(False)
    d = x * .8 + far * .8
    shoot("draft_" + name, (front * d * .80, x * .30, d * .55), (0, x / 2 - 45, far * .35), 60, (1600, 760))


def line(x, y, yaw, n, i, bend=0.):
    """A ball and its ducks, laid back along a curve as the game does: 70 to the first duck, 65 between ducks."""
    ball(x, y, i, turn=x)
    a, px, py = math.radians(yaw), x, y
    for k in range(n):
        step = 70 if k == 0 else 65
        b = a + bend * step / 65 / 2
        px, py = px - step * math.cos(b), py - step * math.sin(b)
        a += bend * step / 65
        put("SM_Bath_Duck", px, py, 0, math.degrees(a), over=tint(i))


def play(name, x, y, yaw=0, arm=900, size=(1600, 900)):
    """The game's own camera behind a ball: arm 900, pitch -55, field of view 90."""
    p, a = math.radians(55), math.radians(yaw)
    shoot(name, (x - arm * math.cos(p) * math.cos(a), y - arm * math.cos(p) * math.sin(a), 25 + arm * math.sin(p)), (x, y, 25), 90, size)


def room():
    clean()
    for r in L.rows():
        put(r["mesh"], r["x"], r["y"], r["z"], r["yaw"], r["scale"], r["over"])
    for o in bpy.data.objects:                            # the walls let the window light in, in the mock-up and in the map
        if o.name.startswith(("SM_Bath_Wall", "SM_Kitchen")):
            o.visible_shadow = False
    q = L.LIGHTS
    x, y, z = q["sun"]["to"]
    sun((-x, y, -z), q["sun"]["colour"], q["sun"]["blender"])
    light(False)
    game()


def game():
    """Six balls leading 3 to 8 ducks, and a patch with loose ducklings in it."""
    line(60, 170, 20, 8, 0, .20), line(-700, -330, 200, 6, 1, .22), line(620, 110, -50, 5, 6, -.30)
    line(-230, -560, 10, 4, 2, .12), line(250, -330, -120, 7, 7, -.24), line(-420, 90, 150, 3, 3, .2)
    px, py = -930, 430
    put("SM_Bath_PatchRing", px, py)
    rnd = random.Random(4)
    for k in range(9):
        a, r = 2.4 * k, 380 * math.sqrt((k + .4) / 9)
        put("SM_Bath_Duck", px + r * math.cos(a), py + r * math.sin(a), 0, rnd.uniform(0, 360))
    for i in range(22):                                   # flecks drifting round the drain, as after the plug goes
        a, r = 2.4 * i, 130 + 15 * i
        put("SM_Bath_Fleck", r * math.cos(a), r * math.sin(a), .5, 40 * i, rnd.uniform(.7, 1.4))


def mock(*views):
    room()
    print("TRIS", sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
    for v in views or ("overview", "play"):
        if v == "overview":                               # the concept's angle
            shoot("mock_overview", (-1900, 420, 1130), (420, -60, 30), 74, (1344, 756))
        elif v == "high":
            shoot("mock_high", (-2600, 1700, 2000), (100, -50, -100), 80, (1600, 900))
        elif v == "play":
            play("mock_play", 60, 170, 0)
        elif v == "edge":                                 # a ball against the side, the camera looking out of the tub
            for x, y, i in ((1570, -60, 1), (420, -970, 4), (-300, 970, 5), (900, 965, 9)):
                ball(x, y, i)
            line(1330, -120, 200, 3, 8, .1)
            play("mock_edge_end", 1560, -60, 0), play("mock_edge_window", 420, -970, -90), play("mock_edge_far", -300, 970, 90)
            play("mock_edge_in", 900, 965, -90)           # and looking in over the rim, the worst case for hiding a ball
        elif v == "top":
            shoot("mock_top", (0, 0, 9000), (.01, 0, 0), ortho=8400)
        elif v == "intro":
            shoot("mock_intro", (-1500, -1400, 2200), (0, 0, 0), 90)


def sight():
    """Balls all round the edge, seen from 12 sides at both camera lengths: is anything in the way of the ball's middle or top?"""
    from mathutils.bvhtree import BVHTree
    trees = []
    clean()
    for r in L.rows():
        if not r["mesh"].endswith(("_Water", "_Chain", "_Garden")):
            trees.append((r["mesh"], r["x"], r["y"], put(r["mesh"], r["x"], r["y"], r["z"], r["yaw"], r["scale"], r["over"])))
    bpy.context.view_layer.update()
    trees = [(n, x, y, BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])) for n, x, y, o in trees]
    seen, hidden = 0, {}
    for x, y, out in L.tub_line():
        a = math.radians(out)
        x, y = x - 27 * math.cos(a), y - 27 * math.sin(a)
        for arm in (900, 1080):
            for yaw in range(0, 360, 30):
                p, b = math.radians(55), math.radians(yaw)
                eye = Vector((x - arm * math.cos(p) * math.cos(b), -(y - arm * math.cos(p) * math.sin(b)), 25 + arm * math.sin(p))) / 100
                for z in (25, 48):
                    ball_at = Vector((x, -y, z)) / 100
                    seen += 1
                    for n, mx, my, t in trees:
                        hit = t.ray_cast(eye, (ball_at - eye).normalized(), (ball_at - eye).length - .02)
                        if hit[0]:
                            hidden.setdefault((n, mx, my), []).append((round(x), round(y), yaw, z))
    print("INFO sight lines", seen, "blocked", sum(map(len, hidden.values())), {k: v[:2] for k, v in hidden.items()})


def colours():
    """Every ball colour with its ducks, going away and coming back: close, and at the size the play camera shows them."""
    for name, dist in (("close", 0), ("play", 1)):
        clean()
        slab()
        for i in range(12):
            y = (i - 5.5) * 78
            ball(75, y, i, turn=.4)
            for x, yaw in ((5, 0), (-60, 25), (-125, 180), (-190, 205)):
                put("SM_Bath_Duck", x, y, 0, yaw, over=tint(i))
        q = L.LIGHTS["sun"]
        x, y, z = q["to"]
        sun((-x, y, -z), q["colour"], q["blender"])
        light(False)
        if dist:
            play("draft_colours_play", -60, 0)
        else:
            shoot("draft_colours_close", (-60 - 480, 0, 685), (-60, 0, 10), 62, (1600, 700))


def main():
    for a in [v for v in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) if v != "--fast"]:
        name, _, rest = a.partition(":")
        globals()[name](*rest.split(",")) if rest else globals()[name]()


main()
