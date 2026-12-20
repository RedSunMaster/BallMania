"""Shared helpers for the Ball Mania kit (Blender 5.x, run headless).

Conventions (see docs/art-kit.md):
  * 1 Blender unit = 1 metre, imports as 100 UE cm. Never rescale on import.
  * Pivot = the point the piece is placed by (platforms: centre of the walking surface, z = 0).
  * Flat shading everywhere (faceted look). Material slots are named for the JOB, not the colour.
  * Collision is one or more UCX_<name>_NN convex boxes, never the visual mesh.
"""
import bpy, bmesh, math, random, os
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FBX_DIR = os.path.join(ROOT, "Imports", "Meshes", "Kit")
BLEND_DIR = os.path.join(ROOT, "Imports", "Blender")


class Asset:
    """One exported mesh. `slots` maps slot name -> UE material path (assigned on import)."""
    def __init__(self, name, build, slots):
        self.name, self.build, self.slots = name, build, slots


class Mesh:
    """bmesh wrapper that keeps a list of material slot names and a seeded RNG."""
    def __init__(self, name, slots, seed=0):
        self.name, self.slots, self.bm = name, list(slots), bmesh.new()
        self.one_sided_faces = []
        self.rnd = random.Random(seed)

    def one_sided(self, points, slot, normal):
        """A lone flat face (a decal or panel) that must be seen from the `normal` side."""
        f = self.face([self.bm.verts.new(p) for p in points], slot)
        self.one_sided_faces.append((f, Vector(normal)))
        return f

    def face(self, verts, slot):
        f = self.bm.faces.new(verts)
        f.material_index = self.slots.index(slot)
        return f

    def finish(self, triangulate=False, recalc=True):
        """triangulate=True splits n-gons (needed when a big top face is bent into a concave shape).
        recalc=False keeps the winding the faces were made with (open sheets such as terrain, where the
        recalculation can turn the whole sheet upside down)."""
        if triangulate:
            bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 4],
                                  quad_method="BEAUTY", ngon_method="EAR_CLIP")
        if recalc:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        # a lone face has no inside, so recalculating can turn it either way: put these back
        self.bm.normal_update()
        for f, want in self.one_sided_faces:
            if f.normal.dot(want) < 0:
                f.normal_flip()
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for p in me.polygons:
            p.use_smooth = False
        for s in self.slots:
            me.materials.append(bpy.data.materials.get(s) or bpy.data.materials.new(s))
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(ob)
        return ob


class Outline:
    """A rounded rectangle sampled every ~`step` metres so rings can be lofted and edited per point.

    Every ring made from one Outline has the same point count, so rings connect one to one.
    `edge_ids[i]` is 0..3 (the straight side a point sits on, 0 = +Y side, going counter-clockwise) or -1 on a corner.
    """
    def __init__(self, w, d, r=0.5, seg=3, step=0.35):
        self.w, self.d, self.r, self.seg = w, d, r, seg
        self.n_edge = [max(0, round((w - 2 * r) / step) - 1), max(0, round((d - 2 * r) / step) - 1)] * 2
        self.edge_ids = []
        for k in range(4):
            self.edge_ids += [-1] * (seg + 1) + [k] * self.n_edge[k]

    def ring(self, inset=0.0, z=0.0, rnd=None, jitter=0.0, zjitter=0.0):
        hw, hd = self.w / 2 - inset, self.d / 2 - inset
        r = max(0.05, self.r - inset * 0.5)
        corners = [(hw - r, hd - r, 0), (-hw + r, hd - r, 90), (-hw + r, -hd + r, 180), (hw - r, -hd + r, 270)]
        arcs = [[Vector((cx + r * math.cos(math.radians(a0 + 90 * i / self.seg)),
                         cy + r * math.sin(math.radians(a0 + 90 * i / self.seg))))
                 for i in range(self.seg + 1)] for cx, cy, a0 in corners]
        pts = []
        for k in range(4):
            pts += arcs[k]
            a, b = arcs[k][-1], arcs[(k + 1) % 4][0]
            n = self.n_edge[k]
            pts += [a.lerp(b, (i + 1) / (n + 1)) for i in range(n)]
        out = []
        for p in pts:
            jx = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
            jy = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
            jz = rnd.uniform(-zjitter, zjitter) if rnd and zjitter else 0.0
            out.append((p.x + jx, p.y + jy, z + jz))
        return out

    def count(self):
        return len(self.edge_ids)


def poly_ring(n, rx, ry, z, rot=0.0, rnd=None, jitter=0.0):
    """n-gon ring (columns, posts). rot in degrees, e.g. 22.5 puts an octagon's flat side facing +X."""
    out = []
    for i in range(n):
        a = math.radians(rot + 360.0 * i / n)
        jx = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
        jy = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
        out.append((rx * math.cos(a) + jx, ry * math.sin(a) + jy, z))
    return out


def section_ring(a, b, c, y, scale=1.0):
    """Chamfered-rectangle cross-section for bars lofted along Y: half-width a (x), half-height b (z), chamfer c."""
    a, b, c = a * scale, b * scale, c * scale
    return [(a, y, b - c), (a - c, y, b), (-(a - c), y, b), (-a, y, b - c),
            (-a, y, -(b - c)), (-(a - c), y, -b), (a - c, y, -b), (a, y, -(b - c))]


def add_ring(m, pts):
    return [m.bm.verts.new(p) for p in pts]


def bridge(m, a, b, slot):
    """Close the band between two rings of equal length."""
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        m.face((a[i], a[j], b[j], b[i]), slot)


def chamfer_box(m, centre, size, chamfer, slot, side_slot=None, top_slot=None, jitter=0.0):
    """Add a chamfered box to the mesh. `slot` is the default material; side_slot / top_slot override the
    faces pointing along X/Y and up respectively (z-down faces use `slot`). Returns the faces."""
    old = set(m.bm.faces)
    ret = bmesh.ops.create_cube(m.bm, size=1.0)
    verts = ret["verts"]
    bmesh.ops.scale(m.bm, vec=size, verts=verts)
    bmesh.ops.translate(m.bm, vec=centre, verts=verts)
    edges = list({e for v in verts for e in v.link_edges})
    bmesh.ops.bevel(m.bm, geom=edges, offset=chamfer, segments=1, affect="EDGES")
    faces = [f for f in m.bm.faces if f not in old]     # the bevel rebuilds the six big faces too
    m.bm.normal_update()
    for f in faces:
        n = f.normal
        sl = slot
        if top_slot and n.z > 0.7:
            sl = top_slot
        elif side_slot and (abs(n.x) > 0.7 or abs(n.y) > 0.7):
            sl = side_slot
        f.material_index = m.slots.index(sl)
    if jitter:
        for v in {v for f in faces for v in f.verts}:
            v.co += Vector((m.rnd.uniform(-jitter, jitter), m.rnd.uniform(-jitter, jitter), m.rnd.uniform(-jitter, jitter)))
    return faces


def coarse_indices(n, k):
    """Every k-th outline point: a low-poly version of a ring (big flat facets)."""
    return list(range(0, n, k))


def bridge_fan(m, fine, coarse, idx, slot):
    """Join a fine ring to a coarser ring made from `fine`'s points at `idx` (one n-gon per coarse edge)."""
    n, c = len(fine), len(idx)
    for j in range(c):
        a, b = idx[j], (idx[(j + 1) % c] if j + 1 < c else n)
        face = [fine[i % n] for i in range(a, b + 1)] + [coarse[(j + 1) % c], coarse[j]]
        m.face(face, slot)


def cap(m, ring, slot, up=True, fill=False):
    """Close a ring. fill=True triangulates with a constrained fill (needed when the ring is bent into a
    concave shape: Blender's ear clipping flips triangles there); the default is one n-gon."""
    if not fill:
        m.face(ring[::-1] if up else ring, slot)
        return
    bm, edges = m.bm, []
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        edges.append(bm.edges.get((a, b)) or bm.edges.new((a, b)))
    out = bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True, use_dissolve=False)
    for f in out["geom"]:
        if isinstance(f, bmesh.types.BMFace):
            f.material_index = m.slots.index(slot)


def collision_box(name, size, centre):
    """UCX box. size = (x, y, z) metres, centre = (x, y, z)."""
    me = bpy.data.meshes.new("UCX_%s_01" % name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.translate(bm, vec=centre, verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("UCX_%s_01" % name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def collision_hulls(name, point_sets):
    """One UCX convex hull per list of (x, y, z) points (curved or sloped pieces need several / non-box shapes)."""
    out = []
    for i, pts in enumerate(point_sets):
        nm = "UCX_%s_%02d" % (name, i + 1)
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in pts]
        bmesh.ops.convex_hull(bm, input=vs)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(ob)
        out.append(ob)
    return out


class PolyOutline:
    """Any simple polygon (counter-clockwise, metres, travel along +Y) with rounded corners, same interface as Outline.

    Convex corners get radius `r`, concave (reflex) ones `rc`; both change with inset like Outline does. Every ring has the
    same point count, so rings loft one to one. Edges count as straight sides for drips (edge_ids = edge index, -1 on corners)."""
    def __init__(self, verts, r=0.5, rc=1.2, seg=4, step=0.35):
        self.v = [Vector(p) for p in verts]
        n = len(self.v)
        self.r, self.rc, self.seg = r, rc, seg
        self.d = [(self.v[(i + 1) % n] - self.v[i]).normalized() for i in range(n)]
        self.nrm = [Vector((-d.y, d.x)) for d in self.d]
        self.tau = [math.atan2(self.d[i - 1].x * self.d[i].y - self.d[i - 1].y * self.d[i].x, self.d[i - 1].dot(self.d[i]))
                    for i in range(n)]
        corners = self._corners(0.0)
        self.n_edge = []
        for k in range(n):
            length = (corners[(k + 1) % n][0] - corners[k][-1]).length
            self.n_edge.append(max(0, round(length / step) - 1))
        self.edge_ids = []
        for k in range(n):
            self.edge_ids += [-1] * (seg + 1) + [k] * self.n_edge[k]

    def _corners(self, inset):
        n, out = len(self.v), []
        for i in range(n):
            n1, n2 = self.nrm[i - 1], self.nrm[i]
            w = self.v[i] + inset * (n1 + n2) / (1.0 + n1.dot(n2))
            tau = self.tau[i]
            convex = tau > 0
            rr = max(0.05, self.r - 0.5 * inset) if convex else self.rc + 0.5 * inset
            t = rr * math.tan(abs(tau) / 2.0)
            a = w - self.d[i - 1] * t
            c = a + n1 * rr if convex else a - n1 * rr
            a0 = math.atan2(a.y - c.y, a.x - c.x)
            out.append([Vector((c.x + rr * math.cos(a0 + tau * j / self.seg), c.y + rr * math.sin(a0 + tau * j / self.seg)))
                        for j in range(self.seg + 1)])
        return out

    def ring(self, inset=0.0, z=0.0, rnd=None, jitter=0.0, zjitter=0.0):
        n, corners, pts = len(self.v), self._corners(inset), []
        for k in range(n):
            pts += corners[k]
            a, b = corners[k][-1], corners[(k + 1) % n][0]
            m = self.n_edge[k]
            pts += [a.lerp(b, (i + 1) / (m + 1)) for i in range(m)]
        out = []
        for p in pts:
            jx = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
            jy = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
            jz = rnd.uniform(-zjitter, zjitter) if rnd and zjitter else 0.0
            out.append((p.x + jx, p.y + jy, z + jz))
        return out

    def count(self):
        return len(self.edge_ids)


class Disc:
    """Round footprint with the same interface as Outline (ring / count / edge_ids), for discs and round pads."""
    def __init__(self, radius, step=0.35):
        self.r = radius
        self.n = max(12, int(round(2 * math.pi * radius / step / 3.0)) * 3)   # multiple of 3 for the coarse body
        self.edge_ids = [0] * self.n

    def ring(self, inset=0.0, z=0.0, rnd=None, jitter=0.0, zjitter=0.0):
        r = self.r - inset
        out = []
        for i in range(self.n):
            a = 2 * math.pi * i / self.n
            jx = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
            jy = rnd.uniform(-jitter, jitter) if rnd and jitter else 0.0
            jz = rnd.uniform(-zjitter, zjitter) if rnd and zjitter else 0.0
            out.append((r * math.cos(a) + jx, r * math.sin(a) + jy, z + jz))
        return out

    def count(self):
        return self.n


def export_fbx(name, objs):
    os.makedirs(FBX_DIR, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(FBX_DIR, name + ".fbx"), use_selection=True,
                             object_types={"MESH"}, mesh_smooth_type="FACE", add_leaf_bones=False,
                             apply_scale_options="FBX_SCALE_UNITS")


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
