"""The Crate Expectations dry dock without the engine, laid out by Tools/crate_expectations_layout.py.
    blender --background --python Tools/blender/preview_drydock.py -- [fixed] [close] [crane] [show] [hide]
fixed: the fixed 60 degree camera, both docks. close: the closer one that leans toward your ball. crane: the crane posed over several cells
with checks that the parts meet. show: the concept's view. hide: what each camera hides or leaves out. PNGs go to
Saved/new_games/2026-12-25/crate/art/. Colours are the material instances' own; the light is a stand-in."""
import json
import math
import os
import random
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets"), os.path.dirname(HERE)]
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import kit_lib as K  # noqa: E402
import props_palette as P  # noqa: E402
import crate_expectations_layout as L  # noqa: E402
import drydock as DD, dock, props_gear, props_harbour, props_vista, props_works  # noqa: E402,E401

OUT = os.path.join(K.ROOT, "Saved", "new_games", "2026-12-25", "crate", "art")
BUILD = {a.name: a for m in (DD, dock, props_gear, props_harbour, props_vista, props_works) for a in m.ASSETS}
SPEC = {**P.PALETTE, **getattr(props_harbour, "EXTRA_COLOURS", {}), **getattr(props_vista, "EXTRA_COLOURS", {}), **DD.EXTRA_COLOURS,
        "Sail": ((.9, .8, .6),), "DuelRed": ((.8, .07, .06),), "Rope": ((.694, .515, .223),)}
MESH = {}
BALLS = [(.75, .02, .02), (.02, .12, .75), (.95, .6, .02), (.04, .45, .08), (.5, .05, .65), (.95, .28, .02)]


def material(path, colour=None):
    name = path.rsplit("MI_Kit_", 1)[-1]
    key = "pv_" + name + (str(colour) if colour else "")
    m = bpy.data.materials.get(key)
    if not m:
        spec = SPEC.get(name) or (P.EXISTING.get(name, (.5, .5, .5)),)
        c, glow = colour or spec[0], spec[2] if len(spec) > 2 else 0
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Roughness"].default_value = spec[3] if len(spec) > 3 else 1
        b.inputs["Specular IOR Level"].default_value = .15
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = glow
    return m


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


def put(name, x, y, z=0, yaw=0, scale=1, over=None, colour=None):
    d = mesh(name)
    if over or colour:
        d = d.copy()
        for i, s in enumerate(BUILD[name].slots):
            if over and s in over:
                d.materials[i] = material(over[s])
            if colour and s in ("Ring", "Fill"):
                d.materials[i] = material("Tint", colour)
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
    o.matrix_world = Matrix.Translation((x / 100, -y / 100, z / 100)) @ Matrix.Rotation(math.radians(-yaw), 4, "Z") @ Matrix.Diagonal((*s, 1))
    return o


def stay(a, b, x):
    a, b = (Vector(((p[0] + x) / 100, -p[1] / 100, p[2] / 100)) for p in (a, b))
    o = put("SM_DryDock_Cable", 0, 0)
    o.matrix_world = Matrix.Translation(a) @ (a - b).to_track_quat("Z", "X").to_matrix().to_4x4() @ Matrix.Diagonal((1.6, 1.6, (a - b).length, 1))
    return o


def crane(x, y, crate_z=L.CARRY_Z, level=None, overhead=False):
    out = [put(*r) for r in L.crane(x, y, crate_z, overhead)] + ([] if overhead else [stay(a, b, x) for a, b in L.STAYS])
    if level:
        crate(x, y, crate_z, level)
        lid(x, y, crate_z + L.LEVEL, level)
    return out


def crate(x, y, z, level):
    i, j = round(x / L.CELL + 4.5), round(y / L.CELL + 4.5)
    put("SM_Dock_Crate", x, y, z, 0, (1.154, 1.154, 1.231), L.crate_paint(i, j, level))


def lid(x, y, z, points, double=False, held=None, part=1.0):
    put("SM_DryDock_Lid", x, y, z)
    if held is not None:
        put("SM_DryDock_LidFill", x, y, z, 0, (part, part, 1), colour=BALLS[held])
    put("SM_DryDock_LidNumber%d" % points, x + (30 if double else 0), y, z)      # the reader's left is +X
    if double:
        put("SM_DryDock_LidX2", x, y, z)


def ball(x, y, z, i):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=.25, location=(x / 100, -y / 100, (z + 25) / 100), rotation=(.6, .3 + i, i))
    o = bpy.context.object
    for f in o.data.polygons:
        f.use_smooth = True
    o.data.materials.append(material("Ball", BALLS[i]))
    o.data.materials.append(material("BallWhite", (.85, .85, .82)))
    for f in o.data.polygons:
        f.material_index = int((math.atan2(f.center.y, f.center.x) + math.pi) / (math.pi / 3)) % 2
    return o


def scene(small=False, water=142, target=None, tide=True, lids=(), overhead=False):
    K.reset_scene()
    MESH.clear()
    for m, x, y, z, yaw, sc, tag, over in L.rows():
        if tag == ("Large" if small else "Small") or (tag == "Tide" and not tide):
            continue
        put(m, x, y, z, yaw, sc, over)
    stacks = L.MOCK_SMALL if small else L.MOCK_LARGE
    for (i, j), h in stacks.items():
        x, y = L.cell(i, j)
        for k in range(1, h + 1):
            crate(x, y, (k - 1) * L.LEVEL, k)
        if tide and h * L.LEVEL > water:
            put("SM_DryDock_FoamCell", x, y, water, 90 * ((i + j) % 4))
    if tide:
        put("SM_DryDock_Water", 0, 0, water)
        put("SM_DryDock_Water", 0, -2000, water)
        for y in range(-550, 750, 400):
            put("SM_DryDock_FoamEdge", -750, y, water)
        for x in range(-550, 750, 400):
            put("SM_DryDock_FoamEdge", x, 750, water, -90)
        for y in range(-1150, -2700, -400):
            put("SM_DryDock_FoamEdge", -750, y, water)
            put("SM_DryDock_FoamEdge", 750, y, water, 180)
    if target:
        x, y = L.cell(*target)
        h = stacks[target] * L.LEVEL
        put("SM_DryDock_DropMarker", x, y, h + 1.5)
        put("SM_DryDock_LidNumber%d" % (stacks[target] + 1), x, y, h + 1.5 - 6, 0, (.72, .72, 1))
        crane(x, y, max(L.CARRY_Z, h + 30), stacks[target] + 1, overhead)
    for c, double, held, part in lids:
        lid(*L.cell(*c), stacks[c] * L.LEVEL, stacks[c], double, held, part)
    return stacks


def balls(cells, stacks, you=0, lids=()):
    for n, (i, j) in enumerate(cells):
        x, y = L.cell(i, j)
        z = stacks[(i, j)] * L.LEVEL + (L.LID + 2 if (i, j) in [k[0] for k in lids] else 1.4)
        ball(x, y, z, n)
        if n == you:
            put("SM_Marker_YouRing", x, y, z + 1.5, colour=BALLS[n])
            put("SM_Marker_YouArrow", x, y, z + 25 + 45, 0, 1.6, colour=BALLS[n])


def light():
    def sun(name, energy, colour, toward, shadow=True):
        s = bpy.data.lights.new(name, "SUN")
        s.energy, s.color, s.angle, s.use_shadow = energy, colour, .02, shadow
        o = bpy.data.objects.new(name, s)
        bpy.context.collection.objects.link(o)
        o.rotation_euler = Vector((toward[0], -toward[1], toward[2])).to_track_quat("-Z", "Y").to_euler()
    sun("sun", 3.5, (1, .86, .66), (-.5, .42, -.76))                # light travels toward -X, +Y: in over the camera's left shoulder
    sun("fill", .7, (.6, .75, 1), (.7, .3, -.5), False)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.6, .7, .8, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .55


def camera(eye, look, fov, size=(1920, 1080)):
    c = bpy.data.cameras.new("cam")
    c.clip_end = 3000
    o = bpy.data.objects.new("cam", c)
    bpy.context.collection.objects.link(o)
    e, t = (Vector((p[0] / 100, -p[1] / 100, p[2] / 100)) for p in (eye, look))
    o.location, o.rotation_euler = e, (t - e).to_track_quat("-Z", "Y").to_euler()
    c.lens_unit, c.angle = "FOV", math.radians(fov)
    bpy.context.scene.camera = o
    bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = size
    return o


def shoot(name, eye, look, fov, size=(1920, 1080)):
    camera(eye, look, fov, size)
    r = bpy.context.scene.render
    r.engine, r.image_settings.file_format = "BLENDER_EEVEE", "PNG"
    bpy.context.scene.view_settings.view_transform = "Standard"
    r.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", r.filepath)


BALL_LARGE = [(5, 4), (4, 3), (4, 7), (1, 4), (8, 6), (9, 0)]       # (4, 3) sits behind the tall near stack
BALL_SMALL = [(5, 5), (4, 4), (7, 7), (2, 5), (3, 8), (6, 5)]


def play(small, close=(), name=""):
    """One late-round moment. close: the cell of your own ball, for the closer camera."""
    lids = [((5, 5), False, 0, .6), ((8, 7), True, None, 1), ((5, 8), False, None, 1)] if small else [((5, 3), False, None, 1), ((8, 6), False, 4, .6), ((1, 7), True, None, 1)]
    st = scene(small, target=(7, 3) if small else (8, 5), lids=lids, overhead=True)
    cells = BALL_SMALL if small else BALL_LARGE
    you = cells.index(close) if close else 0
    balls(cells, st, you, lids)
    light()
    eye, aim = L.close_camera(*L.cell(*close), st[close] * L.LEVEL) if close else (L.CAMERA, L.AIM)
    shoot(name, eye, aim, L.FOV)


def show():
    lids = [((5, 3), False, None, 1), ((8, 6), False, 4, .6)]
    st = scene(False, target=(5, 4), lids=lids)
    balls([(3, 2), (7, 3), (6, 4), (1, 4), (8, 6), (2, 7)], st, you=9, lids=lids)
    light()
    shoot("show_concept", (-620, -1650, 1900), (170, 420, 1060), 86, (1344, 756))
    shoot("show_crane", (-1300, -2300, 2300), (150, 900, 1500), 62, (1344, 756))


def crane_check():
    """Pose the crane over cells at every edge and look for parts that miss, sink into each other or hit a five-high stack."""
    report = []
    K.reset_scene()
    MESH.clear()
    for (i, j) in ((0, 0), (9, 0), (0, 9), (9, 9), (5, 4)):
        x, y = L.cell(i, j)
        o = crane(x, y)
        bpy.context.view_layer.update()
        def box(ob):
            v = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
            return [min(p[k] for p in v) * 100 for k in range(3)], [max(p[k] for p in v) * 100 for k in range(3)]
        legA, legB, girder, trolley, cable, hook = o[:6]
        b = {n: box(ob) for n, ob in zip(("legA", "legB", "girder", "trolley", "cable", "hook"), o)}
        girder_rail = L.BEAM_UNDER + 8
        wheels = L.TROLLEY_Z + 70                                  # wheel bottoms: TROLLEY_DROP + .08
        r = dict(cell=(i, j), wheels_on_rail=round(b["legA"][0][2] - L.RAIL_TOP, 2), legs_meet=round(b["legB"][0][0] - b["legA"][1][0], 2),
                 trolley_on_girder=round(wheels - girder_rail, 2), cable_to_drum=round(b["cable"][1][2] - (L.TROLLEY_Z + 14), 2),
                 cable_to_hook=round(b["cable"][0][2] - b["hook"][1][2], 2), cable_length=round(b["cable"][1][2] - b["cable"][0][2], 1),
                 crate_over_five_stack=L.CARRY_Z - 5 * L.LEVEL - L.LID, claws_over_five_stack=round(b["hook"][0][2] - 5 * L.LEVEL - L.LID, 1),
                 trolley_inside_girder=[round(-b["trolley"][1][1] - (-b["girder"][1][1]), 1), round(-b["girder"][0][1] + b["trolley"][0][1], 1)],
                 bogie_on_rails=round(1400 - max(abs(b["legA"][0][0]), abs(b["legB"][1][0])), 1))
        tie = [ob for ob in (legA,)]
        dg = bpy.context.evaluated_depsgraph_get()                  # does the girder really rest on the tie?
        tree = BVHTree.FromPolygons([tie[0].matrix_world @ v.co for v in legA.data.vertices], [p.vertices for p in legA.data.polygons])
        hit = [tree.ray_cast(Vector((x / 100 - .5, -(L.GANTRY_Y + s * 177) / 100, L.BEAM_UNDER / 100 + .3)), Vector((0, 0, -1)))[0] for s in (-1, 1)]
        r["girder_above_ties"] = [round(L.BEAM_UNDER - h.z * 100, 2) if h else None for h in hit]
        a = tree.overlap(BVHTree.FromPolygons([girder.matrix_world @ v.co for v in girder.data.vertices], [p.vertices for p in girder.data.polygons]))
        r["leg_girder_faces_crossing"] = len(a)
        t = BVHTree.FromPolygons([trolley.matrix_world @ v.co for v in trolley.data.vertices], [p.vertices for p in trolley.data.polygons])
        r["leg_trolley_faces_crossing"] = len(tree.overlap(t))
        report.append(r)
        for ob in o:
            bpy.data.objects.remove(ob)
    json.dump(report, open(os.path.join(OUT, "crane_check.json"), "w"), indent=1)
    for r in report:
        print("CRANE", r)
    for n, (i, j) in enumerate(((0, 0), (9, 9), (5, 4), (0, 9))):
        scene(False, tide=False)
        x, y = L.cell(i, j)
        crane(x, y, L.CARRY_Z if n != 2 else 645, 5)
        light()
        shoot("crane_pose%d" % (n + 1), (2300, -1700, 2350), (0, 450, 1350), 60, (960, 720))


def hide():
    """The two cameras compared: ball sizes, tops hidden behind towers or the hanging crate, and how much of the dock is out of view."""
    res = []

    def solid(boxes):
        verts, faces = [], []
        for x0, x1, y0, y1, z0, z1 in boxes:
            b = len(verts)
            verts += [Vector(v) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
            faces += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7), (b, b + 1, b + 2, b + 3)]
        return BVHTree.FromPolygons(verts, faces)

    class View:
        def __init__(self, eye, aim):
            self.e, self.f = Vector(eye), (Vector(aim) - Vector(eye)).normalized()
            self.r = self.f.cross(Vector((0, 0, 1))).normalized()
            self.u, self.t = self.r.cross(self.f), math.tan(math.radians(L.FOV / 2))

        def at(self, c, pad=0):                                     # inside the picture, with pad cm to spare?
            d = c - self.e
            w = d.dot(self.f) * self.t
            return abs(d.dot(self.r)) + pad <= w and abs(d.dot(self.u)) + pad <= w * 9 / 16

        def size(self, c):
            return 50 / ((c - self.e).dot(self.f) * 2 * self.t) * 1920

        def seen(self, c, tree):
            d = (c - self.e).normalized()
            right = d.cross(Vector((0, 0, 1))).normalized()
            up = right.cross(d)
            rays = [c + right * u * 6 + up * v * 6 - d * 26 - self.e for u in range(-4, 5) for v in range(-4, 5) if u * u + v * v <= 16]
            return sum(tree.ray_cast(self.e, r.normalized(), r.length)[0] is None for r in rays) / len(rays)

    for small in (False, True):
        st, lo, hi = (L.MOCK_SMALL, 1, 8) if small else (L.MOCK_LARGE, 0, 9)
        towers = solid([(x - 75, x + 75, y - 75, y + 75, 0, h * L.LEVEL) for (i, j), h in st.items() for x, y in [L.cell(i, j)]])
        every = [Vector((*L.cell(i, j), h * L.LEVEL + 26)) for (i, j), h in st.items()]
        half = 600 if small else 750
        floor = [Vector((-half + half * a / 20, -half + half * b / 20, 0)) for a in range(41) for b in range(41)]
        places = [("fixed", None)] + [("close, own ball " + n, c) for n, c in (("in the middle", (5, 4)), ("in a near corner", (hi, lo)), ("in a far corner", (lo, hi)))]
        for name, own in places:
            z = st.get(own, 1) * L.LEVEL if own else 0
            v = View(*(L.close_camera(*L.cell(*own), z) if own else (L.CAMERA, L.AIM)))
            part = [v.seen(c, towers) for c in every]
            inside = [v.at(c, 25) for c in every]
            px = [v.size(c) for c, k in zip(every, inside) if k]
            blocked = []
            for i in range(lo, hi + 1):                              # the hanging crate, over every cell in turn
                for j in range(lo, hi + 1):
                    x, y = L.cell(i, j)
                    t = solid([(x - 76, x + 76, y - 76, y + 76, L.CARRY_Z, L.CARRY_Z + 168)])
                    blocked.append(sum(k and v.seen(c, t) < .5 for c, k in zip(every, inside)))
            r = dict(dock="8x8" if small else "10x10", camera=name, tops=len(every), ball_px=[round(min(px)), round(max(px))], hidden=sum(k and p < .5 for p, k in zip(part, inside)), wholly_hidden=sum(k and p == 0 for p, k in zip(part, inside)),
                     tops_out_of_view=sum(not k for k in inside), floor_out_of_view_percent=round(100 * sum(not v.at(c) for c in floor) / len(floor)), behind_hanging_crate_average=round(sum(blocked) / len(blocked), 1))
            if own:
                r["own_ball_px"] = round(v.size(Vector((*L.cell(*own), z + 26))))
            res.append(r)
            print("VIEW", r)
        n, out, hid, fl, own_px = (hi - lo + 1) ** 2, 0, 0, 0, []       # the close camera averaged over your ball standing on every cell
        for i in range(lo, hi + 1):
            for j in range(lo, hi + 1):
                x, y = L.cell(i, j)
                z = st.get((i, j), 1) * L.LEVEL
                v = View(*L.close_camera(x, y, z))
                own_px.append(v.size(Vector((x, y, z + 26))))
                inside = [v.at(c, 25) for c in every]
                out += inside.count(False)
                hid += sum(k and v.seen(c, towers) < .5 for c, k in zip(every, inside))
                fl += sum(not v.at(c) for c in floor) / len(floor)
        r = dict(dock="8x8" if small else "10x10", camera="close, average of every place", tops=len(every), tops_out_of_view=round(out / n, 1), hidden=round(hid / n, 1), floor_out_of_view_percent=round(100 * fl / n),
                 own_ball_px=[round(min(own_px)), round(sum(own_px) / n), round(max(own_px))])
        fx = View(L.CAMERA, L.AIM)
        f = [fx.size(Vector((*L.cell(i, j), st.get((i, j), 1) * L.LEVEL + 26))) for i in range(lo, hi + 1) for j in range(lo, hi + 1)]
        r["own_ball_px_fixed"] = [round(min(f)), round(sum(f) / n), round(max(f))]
        res.append(r)
        print("VIEW", r)
        lost = []
        for i in range(lo, hi + 1):                                  # is your own ball always in the picture, wherever it stands or jumps?
            for j in range(lo, hi + 1):
                for z in range(0, 801, 160):
                    x, y = L.cell(i, j)
                    v = View(*L.close_camera(x, y, z))
                    lost += [(i, j, z, up) for up in (0, 250) if not v.at(Vector((x, y, z + 26 + up)), 30)]
        print("OWN BALL out of the close camera", "8x8" if small else "10x10", len(lost), lost[:12])
    json.dump(res, open(os.path.join(OUT, "cameras.json"), "w"), indent=1)


JOBS = dict(fixed=lambda: (play(False, name="fixed_10x10"), play(True, name="fixed_8x8")), crane=crane_check, show=show, hide=hide,
            close=lambda: (play(False, (5, 4), "close_middle"), play(False, (9, 0), "close_near_corner"), play(True, (5, 5), "close_8x8")))
if __name__ == "__main__":
    for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(JOBS)):
        JOBS[a]()
