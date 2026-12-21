"""Cuts every Cookie Crumble floor piece into 3-5 real chunks along jagged fracture lines.

    "G:/Programs/Blender/blender.exe" --background --python Tools/blender/cookie_split.py [-- SM_PieceS_00 ...]

Reads  Imports/Meshes/PiecesSource/SM_Piece[S|L]_NN.fbx  (the pieces as exported from the editor; they were made
       there with Geometry Script, so there is no Blender source for them).
Writes Imports/Meshes/PiecesSplit/SM_Piece[S|L]_NN_Split.fbx, manifest.json and preview.blend.
Import with Tools/cookie_split_import.py.

Each output is ONE mesh, the same outline and slots as the original (Top, Dough, Chip), but its body is cut into
chunks that only touch. The cut faces are closed with biscuit, so when M_CookiePiece moves the chunks apart
(world position offset, a rigid move per chunk) the seams open as real gaps with solid sides.

The material can't know which chunk a vertex is in, so every vertex carries it in the mesh's three UV channels.
These hold numbers, not texture coordinates; nothing is mapped with them, and the mesh has no other UVs:

    UV0  chunk pivot (x, y) in Unreal cm / 128, in the mesh's own space
    UV1  unit direction from the fracture hub to the chunk (x, y), Unreal axes
    UV2  u = (chunk index + 0.5) / 8  (0 means "not a split mesh"),  v = 1 on a cut face, else 0

Unreal's FBX import flips V (v -> 1 - v) and mirrors Y, so V is written as 1 - value and Y is negated here.
cookie_split_import.py reads a mesh back in the editor and checks both.
"""
import bpy, bmesh, math, os, random, sys, json
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "Imports", "Meshes", "PiecesSource")
OUT = os.path.join(ROOT, "Imports", "Meshes", "PiecesSplit")

# TUNE (metres)
STEP = 0.16            # length of one zig of a fracture line
JAG = 0.045            # how far a zig strays sideways
ANGLE_JITTER = 0.30    # share of an even wedge each fracture line may swing by
HUB_JITTER = 0.10      # hub offset from the centre, as a share of the piece's half width
PIVOT_SCALE = 1.28     # metres per UV unit (128 cm)


def islands(bm):
    seen, out = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        stack, comp = [v], []
        seen.add(v)
        while stack:
            x = stack.pop()
            comp.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o not in seen:
                    seen.add(o)
                    stack.append(o)
        out.append(comp)
    return out


def in_poly(p, poly):
    x, y, inside = p[0], p[1], False
    for i in range(len(poly)):
        a, b = poly[i], poly[i - 1]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]:
            inside = not inside
    return inside


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length


def mesh_obj(name, bm, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def split_piece(name, attempt=0):
    """One try at cutting a piece. Raises RuntimeError when a cut comes out wrong; main() then tries new lines."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, name + ".fbx"))
    src = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    mats = list(src.data.materials)
    rnd = random.Random("%s/%d" % (name, attempt))

    full = bmesh.new()
    full.from_mesh(src.data)
    full.transform(src.matrix_world)                       # to metres
    bmesh.ops.remove_doubles(full, verts=full.verts, dist=1e-6)
    comps = sorted(islands(full), key=len, reverse=True)
    body_verts = set(comps[0])
    chips = comps[1:]

    xs = [v.co.x for v in body_verts]
    ys = [v.co.y for v in body_verts]
    top = [f for f in full.faces if f.material_index == 0]
    area = sum(f.calc_area() for f in top)
    cen = sum((f.calc_center_median() * f.calc_area() for f in top), Vector()) / area
    half = 0.25 * ((max(xs) - min(xs)) + (max(ys) - min(ys)))
    hub = Vector((cen.x + rnd.uniform(-1, 1) * HUB_JITTER * half, cen.y + rnd.uniform(-1, 1) * HUB_JITTER * half))

    n = 3 if area < 1.15 else 4
    if rnd.random() < 0.35:
        n += 1
    reach = 2.0 * max(max(xs) - min(xs), max(ys) - min(ys))
    a0 = rnd.uniform(0, math.tau)
    rays = []
    for k in range(n):
        a = a0 + math.tau * (k + rnd.uniform(-ANGLE_JITTER, ANGLE_JITTER)) / n
        d, perp = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        pts, r, sign = [hub.copy()], 0.0, rnd.choice((-1, 1))
        while r < reach:
            r += STEP * rnd.uniform(0.7, 1.3)
            sign = -sign
            pts.append(hub + d * r + perp * (sign * JAG * rnd.uniform(0.4, 1.0) * min(1.0, r / 0.25)))
        rays.append(pts)

    # body alone, as the thing to cut
    body_bm = full.copy()
    body_bm.verts.ensure_lookup_table()
    keep = {v.index for v in body_verts}
    bmesh.ops.delete(body_bm, geom=[v for v in body_bm.verts if v.index not in keep], context="VERTS")
    body = mesh_obj("body", body_bm, mats)

    body_volume = body_bm.calc_volume()
    volume = 0.0
    out = bmesh.new()
    uv1, uv2, uv3 = (out.loops.layers.uv.new(nm) for nm in ("ChunkPivot", "ChunkDir", "ChunkId"))
    polys, info = [], []
    for k in range(n):
        poly = [hub] + rays[k][1:] + list(reversed(rays[(k + 1) % n][1:]))
        polys.append(poly)
        cbm = bmesh.new()
        face = cbm.faces.new([cbm.verts.new((p.x, p.y, -1.0)) for p in poly])
        ext = bmesh.ops.extrude_face_region(cbm, geom=[face])
        bmesh.ops.translate(cbm, vec=(0, 0, 2.0), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(cbm, faces=cbm.faces)
        cutter = mesh_obj("cutter%d" % k, cbm, [])

        chunk = body.copy()
        chunk.data = body.data.copy()
        bpy.context.scene.collection.objects.link(chunk)
        mod = chunk.modifiers.new("cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "INTERSECT", "EXACT", cutter
        bpy.context.view_layer.objects.active = chunk
        bpy.ops.object.modifier_apply(modifier=mod.name)

        bm = bmesh.new()
        bm.from_mesh(chunk.data)
        if not bm.faces:
            raise RuntimeError("%s: wedge %d is empty" % (name, k))
        volume += bm.calc_volume()
        if any(not e.is_manifold for e in bm.edges):
            raise RuntimeError("%s: wedge %d is not closed" % (name, k))
        pv = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
        pivot = Vector((pv.x, pv.y))
        direction = (pivot - hub).normalized()
        segs = [(r[i], r[i + 1]) for r in (rays[k], rays[(k + 1) % n]) for i in range(len(r) - 1)]
        cuts = 0
        for f in bm.faces:
            f.smooth = False
            c = f.calc_center_median()
            c2 = Vector((c.x, c.y))
            cut = abs(f.normal.z) < 1e-3 and any(seg_dist(c2, a, b) < 1e-4 for a, b in segs)
            if cut:
                f.material_index = 1
                cuts += 1
            f.tag = cut
        info.append({"pivot_cm": [round(pivot.x * 100, 2), round(-pivot.y * 100, 2)], "cut_faces": cuts,
                     "verts": len(bm.verts)})
        append(out, bm, (uv1, uv2, uv3), pivot, direction, k)
        bm.free()

    if abs(volume - body_volume) > 0.002 * body_volume:
        raise RuntimeError("%s: chunks hold %.5f of a %.5f body" % (name, volume, body_volume))
    if min(p["cut_faces"] for p in info) < 2:
        raise RuntimeError("%s: a chunk has no cut faces" % name)

    # each chip rides on the chunk under its centre
    for comp in chips:
        c = sum((v.co for v in comp), Vector()) / len(comp)
        k = next((i for i, p in enumerate(polys) if in_poly(c, p)), 0)
        cb = full.copy()
        cb.verts.ensure_lookup_table()
        keep = {v.index for v in comp}
        bmesh.ops.delete(cb, geom=[v for v in cb.verts if v.index not in keep], context="VERTS")
        for f in cb.faces:
            f.tag = False
        pivot = Vector([x / 100 for x in info[k]["pivot_cm"]])
        pivot.y = -pivot.y
        append(out, cb, (uv1, uv2, uv3), pivot, (pivot - hub).normalized(), k)
        cb.free()

    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o)
    ob = mesh_obj(name + "_Split", out, mats)
    tris = sum(len(f.verts) - 2 for f in out.faces)
    return ob, {"chunks": n, "tris": tris, "hub_cm": [round(hub.x * 100, 2), round(-hub.y * 100, 2)], "parts": info}


def append(out, bm, layers, pivot, direction, k):
    """Copies bm's faces into out and writes the chunk numbers into the three data UV channels."""
    uv1, uv2, uv3 = layers
    vmap = {v: out.verts.new(v.co) for v in bm.verts}
    for f in bm.faces:
        nf = out.faces.new([vmap[v] for v in f.verts])
        nf.material_index, nf.smooth = f.material_index, False
        for loop in nf.loops:
            # Unreal: y mirrored, v flipped on import (see the module note)
            loop[uv1].uv = (pivot.x / PIVOT_SCALE, 1.0 - (-pivot.y / PIVOT_SCALE))
            loop[uv2].uv = (direction.x, 1.0 - (-direction.y))
            loop[uv3].uv = ((k + 0.5) / 8.0, 1.0 - (1.0 if f.tag else 0.0))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = args or sorted(os.path.splitext(f)[0] for f in os.listdir(SRC) if f.endswith(".fbx"))
    os.makedirs(OUT, exist_ok=True)
    mpath = os.path.join(OUT, "manifest.json")
    manifest = json.load(open(mpath)) if os.path.exists(mpath) else {}
    for name in names:
        for attempt in range(12):
            try:
                ob, meta = split_piece(name, attempt)
                break
            except RuntimeError as e:
                print("RETRY", e)
        else:
            raise RuntimeError("%s: no clean cut in 12 tries" % name)
        meta["attempt"] = attempt
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + "_Split.fbx"), use_selection=True,
                                 object_types={"MESH"}, mesh_smooth_type="FACE", add_leaf_bones=False,
                                 apply_scale_options="FBX_SCALE_UNITS")
        manifest[name] = meta
        print("SPLIT", name, meta["chunks"], "chunks", meta["tris"], "tris",
              "cut faces", [p["cut_faces"] for p in meta["parts"]])
    json.dump(manifest, open(mpath, "w"), indent=1)


main()
