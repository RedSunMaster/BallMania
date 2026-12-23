"""Whole-set mock-up of Hey Presto from the game's own camera, next to the concept (no engine).
    blender --background --python Tools/blender/preview_presto.py -- [game] [concept] [wings] [top] [house] [--fast]
Writes Saved/new_games/hey-presto/environment/mock_<view>.png, using layout.json and Tools/hey_presto_set.py."""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "assets"), os.path.dirname(HERE)]
import bpy
from mathutils import Vector, Matrix
import kit_lib as K, props_palette as P
import presto_stage, presto_house, props_gear
import hey_presto_set as S
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FAST, SOLID = "--fast" in argv, "--solid" in argv
views = [a for a in argv if not a.startswith("--")] or ["game", "concept"]
LAY, OUT = presto_stage.LAY, os.path.join(K.ROOT, "Saved", "new_games", "hey-presto", "environment")
COL = {**props_gear.EXTRA_COLOURS, **presto_stage.EXTRA_COLOURS, **presto_house.EXTRA_COLOURS}
BUILD = {a.name: a for m in (presto_stage, presto_house, props_gear) for a in m.ASSETS}


def material(path):
    name = path.rsplit("_", 1)[-1]
    m = bpy.data.materials.get("pv_" + name)
    if m:
        return m
    m = bpy.data.materials.new("pv_" + name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    spec = COL.get(name) or P.PALETTE.get(name) or ((*P.preview_colour(path),), 0, 0, 1)
    b.inputs["Base Color"].default_value = (*spec[0], 1)
    b.inputs["Roughness"].default_value = max(.55, spec[3])
    b.inputs["Specular IOR Level"].default_value = .25
    if spec[2]:
        b.inputs["Emission Color"].default_value = (*(spec[4] if len(spec) > 4 else spec[0]), 1)
        b.inputs["Emission Strength"].default_value = spec[2]
    m.use_backface_culling = True
    if name == "LampGlow":          # stands in for M_HP_LampGlow: additive, fading with distance and to the sides
        t, l = m.node_tree, m.node_tree.links
        c, x, e, tr, mix = (t.nodes.new("ShaderNode" + k) for k in ("TexCoord", "SeparateXYZ", "Emission", "BsdfTransparent", "AddShader"))
        l.new(c.outputs["Object"], x.inputs[0])
        def f(op, a, b):
            n = t.nodes.new("ShaderNodeMath")
            n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    l.new(v, n.inputs[i])
            return n.outputs[0]
        far = f("DIVIDE", f("MULTIPLY", x.outputs[1], -1), 1.9)
        half = f("ADD", f("MULTIPLY", far, .59), .16)
        side = f("SUBTRACT", 1, f("DIVIDE", f("ABSOLUTE", x.outputs[0], 0), half))
        fade = f("MULTIPLY", f("POWER", f("SUBTRACT", 1, far), 2), f("MINIMUM", f("MULTIPLY", side, 2), 1))
        l.new(f("MULTIPLY", fade, 1.6), e.inputs["Strength"])
        e.inputs["Color"].default_value = (1, .62, .22, 1)
        l.new(e.outputs[0], mix.inputs[0])
        l.new(tr.outputs[0], mix.inputs[1])
        l.new(mix.outputs[0], t.nodes["Material Output"].inputs[0])
        m.surface_render_method = "BLENDED"
    return m


def rot(p):        # Unreal rotator to Blender, through the y flip
    y, pi, r = (math.radians(p[k]) for k in ("yaw", "pitch", "roll"))
    M = Matrix.Rotation(-y, 4, "Z") @ Matrix.Rotation(-pi, 4, "Y") @ Matrix.Rotation(r, 4, "X")
    return M


def scene(wings):
    K.reset_scene()
    meshes = {}
    for p in S.placements(LAY, wings):
        if wings and p["tag"] == "NoExtension":
            continue
        a = BUILD[p["mesh"]]
        if a.name not in meshes:
            objs = [o for o in a.build()]
            for o in objs[1:]:
                bpy.data.objects.remove(o)
            o = objs[0]
            for i, m in enumerate(o.data.materials):
                o.data.materials[i] = material(a.slots[m.name])
            meshes[a.name] = o.data
            bpy.data.objects.remove(o)
        data = meshes[a.name]
        if p["mats"]:
            key = a.name + "+"
            if key not in meshes:
                meshes[key] = data.copy()
                names = list(a.slots)
                for slot, c in p["mats"].items():
                    meshes[key].materials[names.index(slot)] = material("/MI_Kit_" + c)
            data = meshes[key]
        o = bpy.data.objects.new(p["mesh"], data)
        bpy.context.collection.objects.link(o)
        s = p["scale"] if isinstance(p["scale"], (tuple, list)) else (p["scale"],) * 3
        o.matrix_world = Matrix.Translation((p["x"] / 100, -p["y"] / 100, p["z"] / 100)) @ rot(p) @ Matrix.Diagonal((*s, 1))
    print("TRIS", sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in bpy.data.objects if o.type == "MESH"),
          "unique", {n: sum(len(f.vertices) - 2 for f in d.polygons) for n, d in meshes.items()})


def balls():
    """Beach-ball coloured test balls, with a red and a brown one on the runners."""
    rows = [(0, -430, "red"), (30, -250, "brown"), (930, -330, "red"), (400, -500, "blue"), (-420, -480, "green"), (350, 250, "yellow"),
            (-330, 300, "brown"), (-800, -200, "pink"), (820, -40, "orange"), (0, 350, "blue"), (-150, 500, "black"), (150, 30, "purple")]
    col = dict(red=(.75, .02, .02), brown=(.16, .06, .02), blue=(.03, .13, .6), green=(.05, .45, .06), yellow=(.9, .55, .02), pink=(.9, .16, .45),
               orange=(.95, .2, .01), black=(.02, .02, .02), purple=(.25, .03, .5))
    for x, y, c in rows:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.25, location=(x / 100, -y / 100, .25), rotation=(.5, .3, x))
        o = bpy.context.object
        for n, v in ((c, col[c]), (c, col[c]) if SOLID else ("white", (.8, .8, .78))):
            m = bpy.data.materials.get("ball_" + n) or bpy.data.materials.new("ball_" + n)
            m.use_nodes = True
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*v, 1)
            o.data.materials.append(m)
        for f in o.data.polygons:
            a = math.atan2(f.center.y, f.center.x)
            f.material_index = int((a + math.pi) / (math.pi / 2)) % 2 ^ (f.center.z > 0)


def lights(wings):
    import hey_presto_lights as L
    for d in L.lights(LAY, wings):
        kind = {"spot": "SPOT", "point": "POINT", "rect": "AREA"}[d["kind"]]
        l = bpy.data.lights.new(d["name"], kind)
        l.color, l.energy = d["colour"], d["mock_watts"]
        o = bpy.data.objects.new(d["name"], l)
        bpy.context.collection.objects.link(o)
        o.location = (d["at"][0] / 100, -d["at"][1] / 100, d["at"][2] / 100)
        if "to" in d:
            t = Vector((d["to"][0] / 100, -d["to"][1] / 100, d["to"][2] / 100))
            o.rotation_euler = (t - o.location).to_track_quat("-Z", "Y").to_euler()
        if kind == "SPOT":
            l.spot_size, l.spot_blend = math.radians(2 * d["outer"]), 1 - d["inner"] / d["outer"]
            l.shadow_soft_size = .15
        l.use_shadow = d.get("shadow", False)
    for q in LAY["spotlights"]["loops"]:        # stand-ins for the game's own moving spotlights, for the comparison only
        a = math.radians(q["phase_deg"])
        x, y = (q["cx"] + q["rx"] * math.cos(a)) / 100, (q["cy"] + q["ry"] * math.sin(a)) / 100
        l = bpy.data.lights.new("mark", "SPOT")
        l.color, l.energy, l.spot_size, l.spot_blend, l.use_shadow = (1, .74, .3), 1500, 2 * math.atan(1.2 / 9), .08, False
        o = bpy.data.objects.new("mark", l)
        bpy.context.collection.objects.link(o)
        o.location = (x, -y, 9)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*L.AMBIENT, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = L.AMBIENT_MOCK


CAMS = {"game": LAY["camera"]["normal"], "concept": LAY["camera"]["concept_angle"], "wings": LAY["camera"]["wings"],
        "top": dict(location=[0, -300, 3400], look_at=[0, -200, 0], fov=60), "house": dict(location=[1500, 300, 1500], look_at=[-300, -2200, 0], fov=80),
        "close": dict(location=[250, -1350, 520], look_at=[420, 150, 60], fov=60), "props": dict(location=[300, -700, 420], look_at=[1150, 100, 80], fov=60),
        "props2": dict(location=[-300, -700, 420], look_at=[-1100, 300, 80], fov=60)}
state = None
for v in views:
    wings = v == "wings"
    if state != wings:
        scene(wings), balls(), lights(wings)
        state = wings
    sc = bpy.context.scene
    c = CAMS[v]
    cam = bpy.data.objects.new("cam_" + v, bpy.data.cameras.new(v))
    sc.collection.objects.link(cam)
    e, t = (Vector((q[0] / 100, -q[1] / 100, q[2] / 100)) for q in (c["location"], c["look_at"]))
    cam.location, cam.rotation_euler = e, (t - e).to_track_quat("-Z", "Y").to_euler()
    if v == "top":
        cam.rotation_euler = (0, 0, math.pi)
    cam.data.angle, cam.data.clip_end = math.radians(c["fov"]), 500
    sc.camera = cam
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16 if FAST else 64
    sc.render.resolution_x, sc.render.resolution_y = 1344, 756
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = os.path.join(OUT, "mock_%s%s.png" % (v, "_solid" if SOLID else ""))
    bpy.ops.render.render(write_still=True)
    d = (e - Vector((0, 0, .25))).length
    print("VIEW", v, "ball px at 1080p, middle: %.1f" % (.5 * 960 / math.tan(math.radians(c["fov"]) / 2) / d))
