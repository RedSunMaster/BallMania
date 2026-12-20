"""Critter pack: rigid-part animals and creatures (general purpose).

Used for Light Sleeper (the sleeping dragon), Red Rag Rodeo (mechanical bull), Mole in One (mole and its hill),
Hey Presto (magician's rabbit), Glow Net (fireflies), Spooky Hollow and farm scenes (crow) and the harvest fair
(sheep). Toy-like chunky faceted bodies with big readable shapes. There are no skeletal rigs: every moving part is
its own mesh with its origin ON ITS JOINT, so a Blueprint rotates it. Front faces +X. Eyes are faceted domes with
black pupils.

Dragon (one shared scale; every socket below is in the BODY's space, metres, body origin on the ground):
  * SM_Critter_Dragon_Body  5.6 x 2.8 x 2.8  sleeping torso lying on its belly, gentle S in plan, back spikes,
                            yellow belly plates down the lower flanks, rises from a low tail end to a big back and
                            drops to a low neck at +X. Climbable from the tail. Origin: base centre on the ground.
                            Collision: 3 hulls (rear, middle, front; spikes are left out so balls roll over them).
  * SM_Critter_Dragon_Head  2.5 x 1.1 x 1.5  horned head with brow ridges and nostrils, upper jaw only, facing +X.
                            Origin: neck joint (back of the skull). Socket: HEAD_SOCKET (2.75, 0.35, 0.75), no turn.
                            Collision: 1 hull.
  * SM_Critter_Dragon_Jaw   1.4 x 0.7 x 0.55  lower jaw with teeth and a red mouth, facing +X. Origin: hinge.
                            Socket (in the HEAD's space): JAW_HINGE (0.15, 0, -0.12). Shut it is tucked under the
                            snout with two fangs showing; pitch the front DOWN about its Y (~25 degrees, Blender +Y)
                            for a roar. No collision.
  * SM_Critter_Dragon_Eye   0.36 x 0.36 x 0.36  eyeball looking +X with a black slit pupil. Origin: eye centre.
                            Sockets (in the HEAD's space): EYE_SOCKETS (0.7, +-0.38, 0.3), turned +-EYE_YAW
                            degrees about Z so it looks out and forward. No collision.
  * SM_Critter_Dragon_Lid   0.22 x 0.4 x 0.4  eyelid shell, authored CLOSED over the front of the eye.
                            Origin: eye centre (place it with the eye, same turn). Pitch its front UP about its Y
                            (~75 degrees, Blender -Y) to open, ~35 for a sleepy half-open eye. No collision.
  * SM_Critter_Dragon_Wing  3.0 x 1.1 x 2.0  half-folded bat wing (+Y side), finger spars and orange membrane
                            swept back along -X, its top leaning out WING_LEAN degrees. Origin: shoulder joint.
                            Sockets: WING_SOCKETS (0.7, 0.42, 1.88) and (0.7, -0.58, 1.88) with scale Y -1 (mirror)
                            for the -Y side. Flap by rolling about X. No collision.
  * SM_Critter_Dragon_Tail  4.7 x 3.3 x 1.2  segmented tail curling to +Y with spikes and a flat arrow tip, lying
                            on the ground. Origin: tail root on the ground. Socket: TAIL_SOCKET (-2.7, 0.3, 0),
                            facing -X (no turn). Sweep it about Z. Collision: 3 hulls.
  * SM_Critter_Dragon_Leg   1.25 x 0.6 x 1.45  clawed leg, paw forward on the ground. Origin: hip joint; the paw is
                            1.2 m below it. Sockets: LEG_SOCKETS front (1.45, +-0.95, 1.2) scale 1, back
                            (-1.4, +-1.0, 1.38) scale 1.15. Collision: 1 hull.

Rodeo bull (Red Rag Rodeo):
  * SM_Critter_Bull_Base    1.75 x 1.75 x 0.7  padded octagonal pedestal with a steel drum. Origin: ground centre.
                            The body goes on at BULL_PIVOT (0, 0, 0.7). Collision: 1 hull.
  * SM_Critter_Bull_Body    2.25 x 1.0 x 1.25  mechanical bull body with a shoulder hump on a steel collar, red saddle with a grab
                            handle, stubby legs with black hooves, rope tail. Origin: belly pivot on top of the drum
                            (the collar runs up from it). Head socket: BULL_NECK (1.0, 0, 0.78). Collision: 2 hulls.
  * SM_Critter_Bull_Head    1.2 x 1.45 x 0.95  wide white horns, pink muzzle, brass nose ring, angry brows, facing
                            +X. Origin: neck joint. Collision: 1 hull.

Small creatures (origin at the centre of the foot, z = 0 on the ground, unless noted):
  * SM_Critter_Mole         0.65 x 0.75 x 0.65  dusky plum-brown mole (PropCritterMoleFur) popping up in black sunglasses, big pink digging
                            paws raised. Origin: ground line (base centre). Collision: 1 hull.
  * SM_Critter_Mole_Hill    1.3 x 1.3 x 0.2   ring of dug earth round a black hole 0.6 m across, for the mole
                            to pop out of. Origin: ground centre. No collision (low enough to roll over).
  * SM_Critter_Rabbit       0.42 x 0.28 x 0.67  white rabbit sitting up, long pink-lined ears. Collision: 1 hull.
  * SM_Critter_Crow         0.48 x 0.17 x 0.33  perched crow, chunky orange beak, yellow eyes. Origin: feet.
                            No collision.
  * SM_Critter_Sheep        1.15 x 0.72 x 0.8   sheep of clustered wool blobs on stubby black legs. Collision:
                            1 hull.
  * SM_Critter_Firefly      0.17 x 0.17 x 0.1  firefly with a glowing green tail and two wings. Origin: centre.
                            No collision.
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from graveyard import limb
from magma import blob

# TUNE: dragon sockets (body space unless noted)
HEAD_SOCKET = (2.75, 0.35, 0.75)
JAW_HINGE = (0.15, 0.0, -0.12)          # head space
EYE_SOCKETS = [(0.7, 0.38, 0.3), (0.7, -0.38, 0.3)]   # head space
EYE_YAW = 55.0                          # degrees each eye turns out from +X
WING_SOCKETS = [(0.7, 0.42, 1.88), (0.7, -0.58, 1.88)]
TAIL_SOCKET = (-2.7, 0.3, 0.0)
LEG_SOCKETS = [((1.45, 0.95, 1.2), 1.0), ((1.45, -0.95, 1.2), 1.0),
               ((-1.4, 1.0, 1.38), 1.15), ((-1.4, -1.0, 1.38), 1.15)]
WING_LEAN = 20.0                        # degrees the folded wing's top leans out from upright
EYE_R = 0.18                            # dragon eyeball radius
# TUNE: dragon body spine (x, y, half width, height)
SPINE = [(-2.75, 0.3, 0.52, 0.95), (-2.05, 0.3, 0.95, 1.55), (-1.05, 0.0, 1.3, 2.05), (0.1, -0.15, 1.35, 2.15),
         (1.15, 0.0, 1.15, 1.85), (2.05, 0.35, 0.72, 1.4), (2.8, 0.35, 0.44, 1.1)]
# TUNE: tail spine in tail space (x, y, half width, height), root first
TAIL = [(0.25, 0.0, 0.52, 0.95), (-0.6, 0.0, 0.48, 0.85), (-1.45, 0.15, 0.42, 0.72), (-2.25, 0.45, 0.35, 0.6),
        (-2.95, 0.9, 0.28, 0.48), (-3.5, 1.45, 0.22, 0.38), (-3.85, 2.0, 0.16, 0.3)]
# TUNE: bull
BULL_PIVOT = (0.0, 0.0, 0.7)
BULL_NECK = (1.0, 0.0, 0.78)

# TUNE: extra colours (a dusky plum-brown mole, light enough that black shades read on it)
EXTRA_COLOURS = {"PropCritterMoleFur": ((0.3, 0.2, 0.2), 0.14, 0.0, 1.0)}

NO_COLLISION = ["SM_Critter_Dragon_Jaw", "SM_Critter_Dragon_Eye", "SM_Critter_Dragon_Lid", "SM_Critter_Dragon_Wing",
                "SM_Critter_Mole_Hill", "SM_Critter_Crow", "SM_Critter_Firefly"]


# ---- helpers -------------------------------------------------------------------------------------------------------
def _rot(rot):
    rx, ry, rz = rot
    return (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
            @ Matrix.Rotation(math.radians(rx), 3, "X"))


def ell(m, c, r, slot, seg=8, rings=5, rot=(0, 0, 0), jit=0.0, pick=None, twist=0.0):
    """Faceted ellipsoid (low UV sphere). r = radii (x, y, z) before `rot` (degrees, X then Y then Z).
    pick(d) -> slot chooses a slot per face from the face's direction d on the unit sphere (before rotation)."""
    R, c = _rot(rot), Vector(c)
    unit = []

    def vert(u):
        k = 1 + (m.rnd.uniform(-jit, jit) if jit else 0.0)
        unit.append(u)
        return m.bm.verts.new(c + R @ Vector((u.x * r[0] * k, u.y * r[1] * k, u.z * r[2] * k)))

    bot, top = vert(Vector((0, 0, -1))), vert(Vector((0, 0, 1)))
    dirs = {bot: Vector((0, 0, -1)), top: Vector((0, 0, 1))}
    lat = []
    for j in range(1, rings):
        t = math.pi * j / rings - math.pi / 2
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg + math.radians(twist) * j
            u = Vector((math.cos(t) * math.cos(a), math.cos(t) * math.sin(a), math.sin(t)))
            v = vert(u)
            dirs[v] = u
            ring.append(v)
        lat.append(ring)

    def f(vs):
        d = sum((dirs[v] for v in vs), Vector()).normalized()
        m.face(vs, pick(d) if pick else slot)

    for i in range(seg):
        j = (i + 1) % seg
        f([bot, lat[0][j], lat[0][i]])
        f([top, lat[-1][i], lat[-1][j]])
        for k in range(len(lat) - 1):
            f([lat[k][i], lat[k][j], lat[k + 1][j], lat[k + 1][i]])


def hullp(m, pts, slot, pick=None):
    """Convex hull of points; pick(d) -> slot by the face's direction from the hull centre."""
    vs = [m.bm.verts.new(p) for p in pts]
    ret = bmesh.ops.convex_hull(m.bm, input=vs)
    junk = list({v for v in ret["geom_interior"] + ret["geom_unused"] if isinstance(v, bmesh.types.BMVert)})
    if junk:
        bmesh.ops.delete(m.bm, geom=junk, context="VERTS")
    faces = [f for f in ret["geom"] if isinstance(f, bmesh.types.BMFace) and f.is_valid]
    cen = sum((Vector(p) for p in pts), Vector()) / len(pts)
    for f in faces:
        d = (f.calc_center_median() - cen).normalized()
        f.material_index = m.slots.index(pick(d) if pick else slot)
    return faces


def cone(m, base, tip, r, slot, n=4, turn=45.0, r2=None):
    """Pyramid / cone from a base centre to a tip (spikes, horns, claws, teeth). r2 squashes the base sideways."""
    base, tip = Vector(base), Vector(tip)
    d = (tip - base).normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u)
    rb = r2 if r2 is not None else r
    ring = add_ring(m, [base + u * (r * math.cos(math.radians(turn + 360 * i / n)))
                        + v * (rb * math.sin(math.radians(turn + 360 * i / n))) for i in range(n)])
    apex = m.bm.verts.new(tip)
    cap(m, ring, slot, up=False)
    for i in range(n):
        m.face([ring[i], ring[(i + 1) % n], apex], slot)


def slab(m, pts, normal, thick, slot):
    """Thin closed plate from a convex 3D polygon, thickened both ways along `normal`."""
    nrm = Vector(normal).normalized() * (thick / 2)
    a = add_ring(m, [Vector(p) - nrm for p in pts])
    b = add_ring(m, [Vector(p) + nrm for p in pts])
    m.face(a, slot)
    m.face(b[::-1], slot)
    bridge(m, a, b, slot)


def eye(m, c, r, yaw, slot, pupil=None, pitch=0.0, pr=0.5):
    """Faceted eye dome looking along +X turned by yaw/pitch, with an optional dark pupil dome on its front."""
    ell(m, c, (r * 0.7, r, r), slot, seg=8, rings=4, rot=(0, -pitch, yaw))
    if pupil:
        d = _rot((0, -pitch, yaw)) @ Vector((1, 0, 0))
        ell(m, Vector(c) + d * r * 0.52, (r * 0.28, r * pr, r * pr), pupil, seg=6, rings=3, rot=(0, -pitch, yaw))


def sweep(m, spine, profile, band, jit=0.0, end_slots=("Scale", "Scale")):
    """Loft a cross-section along a spine in the XY plane. spine = [(x, y, half width, height)];
    profile = [(u, v)] unit section (u across, v up, 0..1); band(k) -> slot for the band starting at profile point k.
    Returns the rings."""
    rings = []
    n = len(spine)
    for i, (x, y, w, h) in enumerate(spine):
        a, b = spine[max(i - 1, 0)], spine[min(i + 1, n - 1)]
        t = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        lat = Vector((-t.y, t.x, 0))
        pts = []
        for u, v in profile:
            j = (lambda: m.rnd.uniform(-jit, jit)) if jit else (lambda: 0.0)
            pts.append(Vector((x, y, 0)) + lat * (u * w + j()) + Vector((t.x * j(), t.y * j(), max(0.0, v * h + j() if v > 0 else 0.0))))
        rings.append(add_ring(m, pts))
    cap(m, rings[0], end_slots[0], up=False)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(len(profile)):
            kk = (k + 1) % len(profile)
            m.face((r0[k], r0[kk], r1[kk], r1[k]), band(k))
    cap(m, rings[-1], end_slots[1])
    return rings


def spine_at(spine, s):
    """Interpolate (x, y, w, h) at fractional index s."""
    i = min(int(s), len(spine) - 2)
    f = s - i
    return tuple(spine[i][k] * (1 - f) + spine[i + 1][k] * f for k in range(4))


def spine_dir(spine, s):
    i = min(int(s), len(spine) - 2)
    d = Vector((spine[i + 1][0] - spine[i][0], spine[i + 1][1] - spine[i][1], 0))
    return d.normalized()


def section_pts(spine, i, scale=0.92):
    """Collision points of one spine section (a slightly shrunk octagon)."""
    x, y, w, h = spine[i]
    d = spine_dir(spine, min(i, len(spine) - 2))
    lat = Vector((-d.y, d.x, 0))
    out = []
    for u, v in ((0.55, 0.0), (1.0, 0.32), (0.85, 0.7), (0.35, 0.95), (-0.35, 0.95), (-0.85, 0.7), (-1.0, 0.32),
                 (-0.55, 0.0)):
        p = Vector((x, y, 0)) + lat * (u * w * scale) + Vector((0, 0, v * h * scale))
        out.append(tuple(p))
    return out


# dragon cross-section (u across, v up): flat belly on the ground, ridge on top
BODY_PROFILE = [(0.55, 0.0), (1.0, 0.38), (0.9, 0.68), (0.52, 0.9), (0.0, 1.0), (-0.52, 0.9), (-0.9, 0.68),
                (-1.0, 0.38), (-0.55, 0.0)]


def body_band(k):
    # band 0 runs (0.55,0)->(1.0,0.3): lower flank, belly plates; band 7 is its mirror; band 8 the underside
    return "Belly" if k in (0, 7, 8) else "Scale"


# ---- dragon ---------------------------------------------------------------------------------------------------------
def build_dragon_body():
    m = Mesh("SM_Critter_Dragon_Body", ["Scale", "Belly", "Spike"], seed=11)
    # densify the spine a little (half steps) so the hump reads round but the facets stay big
    fine = []
    for i in range(len(SPINE) - 1):
        fine.append(SPINE[i])
        fine.append(spine_at(SPINE, i + 0.5))
    fine.append(SPINE[-1])
    sweep(m, fine, BODY_PROFILE, body_band, jit=0.035)
    # back spikes along the ridge, tallest over the hump
    s = 0.6
    while s < len(SPINE) - 1.3:
        x, y, w, h = spine_at(SPINE, s)
        d = spine_dir(SPINE, s)
        size = 0.22 + 0.12 * (h - 0.9)
        base = Vector((x, y, h - 0.06))
        cone(m, base - d * size * 0.2, base + Vector((0, 0, size * 1.9)) - d * size * 0.9, size, "Spike", n=4,
             turn=0, r2=size * 0.45)
        s += 0.5
    # collision: rear, middle and front hulls from the spine sections
    cols = collision_hulls("SM_Critter_Dragon_Body", [
        section_pts(SPINE, 0) + section_pts(SPINE, 1) + section_pts(SPINE, 2),
        section_pts(SPINE, 2) + section_pts(SPINE, 3) + section_pts(SPINE, 4),
        section_pts(SPINE, 4) + section_pts(SPINE, 5) + section_pts(SPINE, 6)])
    return [m.finish()] + cols


def build_dragon_head():
    m = Mesh("SM_Critter_Dragon_Head", ["Scale", "Horn", "Nostril"], seed=12)
    # neck collar: keeps the joint covered while the head turns
    ell(m, (-0.05, 0, 0.05), (0.45, 0.5, 0.5), "Scale", seg=8, rings=4)
    # cranium
    ell(m, (0.3, 0, 0.22), (0.5, 0.42, 0.42), "Scale", seg=8, rings=4, jit=0.03)
    # snout: tapered chunky block, wide at the cheeks, flat top
    front = 1.7
    pts = []
    for x, hw, z0, z1 in ((0.5, 0.36, -0.12, 0.32), (1.2, 0.31, -0.12, 0.22), (front, 0.26, -0.1, 0.16)):
        pts += [(x, hw, z0), (x, -hw, z0), (x, hw * 0.75, z1), (x, -hw * 0.75, z1), (x, hw * 1.06, (z0 + z1) / 2),
                (x, -hw * 1.06, (z0 + z1) / 2)]
    pts += [(front + 0.08, 0.14, 0.02), (front + 0.08, -0.14, 0.02)]
    hullp(m, pts, "Scale")
    # nostril bumps and holes on top of the snout tip
    for sy in (1, -1):
        ell(m, (1.56, sy * 0.13, 0.18), (0.13, 0.1, 0.08), "Scale", seg=6, rings=3)
        ell(m, (1.63, sy * 0.14, 0.235), (0.055, 0.04, 0.03), "Nostril", seg=6, rings=3)
    ex, ey, ez = EYE_SOCKETS[0]
    for sy in (1, -1):
        # heavy brow ridge overhanging the eye (the eye pokes out from under it)
        hullp(m, [(ex - 0.2, sy * 0.18, ez + 0.24), (ex + 0.2, sy * 0.18, ez + 0.13), (ex - 0.2, sy * (ey + 0.08), ez + 0.17),
                  (ex + 0.16, sy * (ey + 0.06), ez + 0.08), (ex - 0.18, sy * 0.28, ez + 0.06),
                  (ex + 0.2, sy * 0.28, ez + 0.02), (ex - 0.3, sy * 0.3, ez + 0.2)], "Scale")
        # cheek frill sweeping back
        cone(m, (0.12, sy * 0.36, 0.0), (-0.28, sy * 0.56, 0.04), 0.08, "Horn", n=4)
    # horns: thick, sweeping back and up
    for sy in (1, -1):
        limb(m, [(0.22, sy * 0.22, 0.5), (-0.08, sy * 0.33, 0.68), (-0.4, sy * 0.42, 0.82), (-0.68, sy * 0.45, 1.05)],
             [0.15, 0.12, 0.08, 0.02], "Horn", n=6)
    # small crest spikes down the back of the skull
    for x, z, s in ((0.05, 0.6, 0.1), (-0.22, 0.48, 0.09)):
        cone(m, (x, 0, z), (x - 0.18, 0, z + 0.2), s, "Horn", n=4, r2=s * 0.5, turn=0)
    col = collision_hulls("SM_Critter_Dragon_Head", [
        [(-0.3, y, z) for y in (-0.4, 0.4) for z in (-0.3, 0.4)] + [(front, y, z) for y in (-0.25, 0.25)
                                                                  for z in (-0.1, 0.18)]
        + [(0.4, y, z) for y in (-0.42, 0.42) for z in (-0.15, 0.5)]])
    return [m.finish()] + col


def build_dragon_jaw():
    m = Mesh("SM_Critter_Dragon_Jaw", ["Scale", "Belly", "Teeth", "Mouth"], seed=13)
    pts = []
    for x, hw, z0 in ((-0.08, 0.36, -0.22), (0.6, 0.34, -0.3), (1.25, 0.25, -0.2)):
        pts += [(x, hw, 0.0), (x, -hw, 0.0), (x, hw * 0.8, z0), (x, -hw * 0.8, z0), (x, hw, z0 * 0.4),
                (x, -hw, z0 * 0.4)]
    pts += [(1.34, 0.12, -0.04), (1.34, -0.12, -0.04)]
    hullp(m, pts, "Scale", pick=lambda d: "Belly" if d.z < -0.55 else "Scale")
    # mouth floor following the jaw's taper, with a tongue bulging up the middle
    hullp(m, [(0.0, y, z) for y in (-0.27, 0.27) for z in (-0.03, 0.025)]
          + [(1.1, y, z) for y in (-0.17, 0.17) for z in (-0.03, 0.025)], "Mouth")
    ell(m, (0.62, 0, 0.02), (0.42, 0.16, 0.06), "Mouth", seg=6, rings=3)
    # chunky teeth up both sides, and two fangs outside the upper lip that show even when the mouth is shut
    for sy in (1, -1):
        for x in (0.3, 0.58, 0.84):
            hw = 0.34 - 0.08 * (x / 1.25) - 0.05
            cone(m, (x, sy * hw, -0.01), (x + 0.02, sy * (hw - 0.02), 0.12), 0.055, "Teeth", n=4)
        cone(m, (1.08, sy * 0.28, -0.02), (1.1, sy * 0.36, 0.25), 0.065, "Teeth", n=4)
    return [m.finish()]


def build_dragon_eye():
    m = Mesh("SM_Critter_Dragon_Eye", ["Eye", "Pupil"], seed=14)
    ell(m, (0, 0, 0), (EYE_R, EYE_R, EYE_R), "Eye", seg=8, rings=6)
    # slit pupil standing proud of the front
    hullp(m, [(EYE_R * 0.86, y, z) for y in (-0.025, 0.025) for z in (-0.11, 0.11)]
          + [(EYE_R * 1.03, y, z) for y in (-0.02, 0.02) for z in (-0.09, 0.09)]
          + [(EYE_R * 0.98, y, 0) for y in (-0.04, 0.04)], "Pupil")
    return [m.finish()]


def build_dragon_lid():
    m = Mesh("SM_Critter_Dragon_Lid", ["Lid"], seed=15)
    # hemisphere shell over +X (closed), thick enough to read; the open edge is a ring in the YZ plane
    seg, rings = 8, 3
    outer_r, inner_r = EYE_R * 1.2, EYE_R * 1.05
    shells = []
    for rad in (outer_r, inner_r):
        loops = []
        for j in range(rings + 1):
            t = (math.pi / 2) * j / rings            # 0 = rim, pi/2 = front pole
            loops.append([(rad * math.sin(t), rad * math.cos(t) * math.cos(2 * math.pi * i / seg + math.pi / 8),
                           rad * math.cos(t) * math.sin(2 * math.pi * i / seg + math.pi / 8)) for i in range(seg)])
        shells.append(loops)
    vs = [[add_ring(m, loop) for loop in sh[:-1]] + [[m.bm.verts.new((sh[-1][0][0], 0, 0))]]
          for sh in shells]
    for s in range(2):
        L = vs[s]
        for j in range(rings - 1):
            bridge(m, L[j], L[j + 1], "Lid")
        pole = L[-1][0]
        for i in range(seg):
            m.face([L[-2][i], L[-2][(i + 1) % seg], pole], "Lid")
    bridge(m, vs[0][0], vs[1][0], "Lid")      # the rim
    # a chunky ridge along the lid edge so the closed eye reads as a fold
    return [m.finish()]


def build_dragon_wing():
    m = Mesh("SM_Critter_Dragon_Wing", ["Spar", "Membrane"], seed=16)
    sh = Vector((0, 0, 0))
    elbow = Vector((-0.15, 0.2, 0.95))
    wrist = Vector((-0.75, 0.3, 1.75))
    tips = [Vector((-2.85, 0.32, 1.0)), Vector((-2.55, 0.3, 0.35)), Vector((-1.85, 0.25, -0.05))]
    root = Vector((-0.75, 0.12, -0.05))       # membrane trailing edge meets the body
    lean = Matrix.Rotation(math.radians(-WING_LEAN), 3, "X")     # tip the top out so a mirrored pair makes a V
    sh, elbow, wrist, root = (lean @ v for v in (sh, elbow, wrist, root))
    tips = [lean @ v for v in tips]
    limb(m, [sh, elbow], [0.17, 0.13], "Spar", n=6)
    limb(m, [elbow, wrist], [0.13, 0.1], "Spar", n=6)
    ell(m, elbow, (0.15, 0.15, 0.15), "Spar", seg=6, rings=4)
    ell(m, wrist, (0.13, 0.12, 0.12), "Spar", seg=6, rings=4)
    cone(m, wrist + Vector((0.02, 0, 0.05)), wrist + Vector((0.18, 0.02, 0.3)), 0.07, "Spar", n=4)   # thumb claw
    for t in tips:
        mid = wrist.lerp(t, 0.5) + Vector((0, 0.06, 0.08))
        limb(m, [wrist, mid, t], [0.085, 0.065, 0.03], "Spar", n=4)
    # membrane panels between spars, the trailing edge scalloped toward the wrist
    edge = tips + [root]
    for a, b in zip(edge, edge[1:]):
        mid = a.lerp(b, 0.5).lerp(wrist, 0.22)
        for tri in ((wrist, a, mid), (wrist, mid, b)):
            slab(m, [p + Vector((0, -0.02, 0)) for p in tri], (0, 1, 0), 0.05, "Membrane")
    # inner panel between the arm and the first finger
    slab(m, [elbow + Vector((0, -0.03, 0)), wrist + Vector((0, -0.02, 0)), root.lerp(wrist, 0.05)],
         (0, 1, 0), 0.05, "Membrane")
    slab(m, [sh + Vector((0.05, -0.02, 0.1)), elbow + Vector((0, -0.03, 0)), root], (0, 1, 0), 0.05, "Membrane")
    return [m.finish()]


TAIL_PROFILE = [(0.55, 0.0), (1.0, 0.32), (0.75, 0.75), (0.0, 1.0), (-0.75, 0.75), (-1.0, 0.32), (-0.55, 0.0)]


def tail_band(k):
    return "Belly" if k in (0, 5, 6) else "Scale"


def build_dragon_tail():
    m = Mesh("SM_Critter_Dragon_Tail", ["Scale", "Belly", "Spike"], seed=17)
    # segments: each spine step gets a full ring and a pinched groove ring between, so the tail reads as plates
    seg = []
    for i in range(len(TAIL) - 1):
        seg.append(TAIL[i])
        x, y, w, h = spine_at(TAIL, i + 0.5)
        seg.append((x, y, w * 0.86, h * 0.86))
    seg.append(TAIL[-1])
    sweep(m, seg, TAIL_PROFILE, tail_band, jit=0.02)
    # one spike per plate
    for i in range(len(TAIL) - 1):
        x, y, w, h = TAIL[i]
        d = spine_dir(TAIL, i)
        size = 0.1 + 0.12 * h
        base = Vector((x, y, h - 0.05))
        # spines point back along the tail (-direction of travel from the root is +d here)
        cone(m, base, base + Vector((0, 0, size * 1.6)) + d * size * 0.9, size, "Spike", n=4, turn=0, r2=size * 0.45)
    # flat arrow tip
    x, y, w, h = TAIL[-1]
    d = spine_dir(TAIL, len(TAIL) - 2)
    lat = Vector((-d.y, d.x, 0))
    c = Vector((x, y, 0.0))
    tip = [c - d * 0.05, c + d * 0.25 + lat * 0.42, c + d * 0.95, c + d * 0.25 - lat * 0.42]
    lo = add_ring(m, [p + Vector((0, 0, 0.02)) for p in tip])
    hi = add_ring(m, [p + Vector((0, 0, 0.22 if k in (0, 2) else 0.14)) for k, p in enumerate(tip)])
    m.face(lo, "Spike")
    m.face(hi[::-1], "Spike")
    bridge(m, lo, hi, "Spike")
    ridge = c + d * 0.3 + Vector((0, 0, 0.3))
    hullp(m, [tuple(p + Vector((0, 0, 0.14))) for p in tip] + [tuple(ridge)], "Spike")
    cols = collision_hulls("SM_Critter_Dragon_Tail", [
        section_pts(TAIL, 0) + section_pts(TAIL, 2),
        section_pts(TAIL, 2) + section_pts(TAIL, 4),
        section_pts(TAIL, 4) + section_pts(TAIL, 6)])
    return [m.finish()] + cols


def build_dragon_leg():
    m = Mesh("SM_Critter_Dragon_Leg", ["Scale", "Claw"], seed=18)
    ell(m, (0.02, 0.0, -0.22), (0.44, 0.26, 0.46), "Scale", seg=7, rings=4, jit=0.03, rot=(0, 15, 0))   # haunch
    limb(m, [(0.05, 0, -0.4), (0.14, 0, -0.75), (0.24, 0, -1.0)], [0.26, 0.21, 0.2], "Scale", n=6)  # thick foreleg
    ell(m, (0.32, 0, -1.07), (0.34, 0.3, 0.14), "Scale", seg=7, rings=4)               # broad paw
    for k, sy in enumerate((-0.17, 0.0, 0.17)):
        x0 = 0.52 + (0.05 if k == 1 else 0.0)
        ell(m, (x0, sy, -1.08), (0.1, 0.08, 0.08), "Scale", seg=6, rings=3)           # toe
        cone(m, (x0 + 0.06, sy, -1.08), (x0 + 0.3, sy * 1.1, -1.18), 0.065, "Claw", n=4)
    col = collision_hulls("SM_Critter_Dragon_Leg", [
        [(x, y, z) for x in (-0.3, 0.3) for y in (-0.25, 0.25) for z in (0.15, -0.4)]
        + [(x, y, -1.18) for x in (0.05, 0.65) for y in (-0.22, 0.22)]])
    return [m.finish()] + col


# ---- rodeo bull -----------------------------------------------------------------------------------------------------
def tube_x(m, levels, slot_fn, n=8, rot=22.5, zoff=None):
    """Body lofted along X: levels = [(x, ry, rz, cz)]; slot_fn(band index, ring index) -> slot."""
    rings = []
    for x, ry, rz, cz in levels:
        rings.append(add_ring(m, [(x, ry * math.cos(math.radians(rot + 360 * i / n)),
                                   cz + rz * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]))
    cap(m, rings[0], slot_fn(0, 0), up=False)
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            m.face((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]), slot_fn(i, j))
    cap(m, rings[-1], slot_fn(0, len(rings) - 1))
    return rings


def build_bull_base():
    m = Mesh("SM_Critter_Bull_Base", ["Drum", "Pad", "Bolt"], seed=21)
    for r0, r1, z0, z1, slot in ((0.95, 0.92, 0.0, 0.12, "Pad"), (0.92, 0.8, 0.12, 0.24, "Pad")):
        loops = [add_ring(m, poly_ring(8, r, r, z, rot=22.5)) for r, z in ((r0, z0), (r1, z1))]
        cap(m, loops[0], slot, up=False)
        bridge(m, loops[0], loops[1], slot)
        cap(m, loops[1], slot)
    # steel drum with a flared top plate
    for r0, r1, z0, z1 in ((0.38, 0.34, 0.24, 0.6), (0.42, 0.42, 0.6, 0.7)):
        loops = [add_ring(m, poly_ring(8, r, r, z, rot=22.5)) for r, z in ((r0, z0), (r1, z1))]
        cap(m, loops[0], "Drum", up=False)
        bridge(m, loops[0], loops[1], "Drum")
        cap(m, loops[1], "Drum")
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        chamfer_box(m, (0.37 * math.cos(a), 0.37 * math.sin(a), 0.32), (0.07, 0.07, 0.07), 0.015, "Bolt")
    col = collision_hulls("SM_Critter_Bull_Base", [poly_ring(8, 0.92, 0.92, 0.0, rot=22.5)
                                                   + poly_ring(8, 0.78, 0.78, 0.24, rot=22.5)
                                                   + poly_ring(8, 0.38, 0.38, 0.68, rot=22.5)])
    return [m.finish()] + col


def build_bull_body():
    m = Mesh("SM_Critter_Bull_Body", ["Hide", "Saddle", "Hoof", "Drum"], seed=22)
    # steel collar from the pivot up into the belly
    loops = [add_ring(m, poly_ring(8, r, r, z, rot=22.5)) for r, z in ((0.3, 0.0), (0.26, 0.3))]
    cap(m, loops[0], "Drum", up=False)
    bridge(m, loops[0], loops[1], "Drum")
    cap(m, loops[1], "Drum")
    # barrel body, a hump over the shoulders
    lv = [(-1.02, 0.22, 0.2, 0.62), (-0.92, 0.38, 0.32, 0.6), (-0.5, 0.46, 0.36, 0.58), (0.2, 0.47, 0.38, 0.6),
          (0.7, 0.5, 0.45, 0.68), (1.02, 0.36, 0.34, 0.74)]
    tube_x(m, lv, lambda i, j: "Hide", n=8)
    # muscled shoulder hump rising behind the neck, the bull's tell-tale silhouette
    hullp(m, [(x, y, z) for x in (0.45, 0.98) for y in (-0.4, 0.4) for z in (0.8, 0.95)]
          + [(0.6, y, 1.2) for y in (-0.2, 0.2)] + [(0.82, y, 1.16) for y in (-0.24, 0.24)]
          + [(0.98, y, 1.02) for y in (-0.26, 0.26)], "Hide")
    # stubby legs and hooves, splayed a little
    for sx, sy in ((0.62, 1), (0.62, -1), (-0.62, 1), (-0.62, -1)):
        limb(m, [(sx, sy * 0.28, 0.45), (sx + 0.06, sy * 0.36, 0.2)], [0.15, 0.13], "Hide", n=6)
        loops = [add_ring(m, poly_ring(6, r, r, z)) for r, z in ((0.15, 0.06), (0.15, 0.2))]
        for L in loops:
            for v in L:
                v.co.x += sx + 0.06
                v.co.y += sy * 0.36
        cap(m, loops[0], "Hoof", up=False)
        bridge(m, loops[0], loops[1], "Hoof")
        cap(m, loops[1], "Hoof")
    # saddle: padded seat with raised pommel and cantle, flaps down the sides
    pts = []
    for x, hw, z in ((-0.55, 0.36, 0.95), (-0.35, 0.4, 0.98), (0.1, 0.4, 0.98), (0.3, 0.36, 1.0)):
        pts += [(x, hw, z - 0.12), (x, -hw, z - 0.12), (x, hw * 0.8, z), (x, -hw * 0.8, z)]
    hullp(m, pts, "Saddle")
    hullp(m, [(-0.55, y, z) for y in (-0.3, 0.3) for z in (0.95, 1.1)] + [(-0.47, y, 0.95) for y in (-0.3, 0.3)],
          "Saddle")
    for sy in (1, -1):
        hullp(m, [(x, sy * y, z) for x in (-0.35, 0.1) for y in (0.42, 0.48) for z in (0.55, 0.9)], "Saddle")
    # grab handle: a steel hoop sticking up at the front of the saddle
    limb(m, [(0.28, -0.12, 0.98), (0.32, -0.12, 1.15), (0.36, 0.0, 1.2), (0.32, 0.12, 1.15), (0.28, 0.12, 0.98)],
         [0.04] * 5, "Drum", n=5)
    # rope tail with a black tuft
    limb(m, [(-1.0, 0, 0.72), (-1.12, 0, 0.6), (-1.16, 0.03, 0.35)], [0.045, 0.04, 0.035], "Hide", n=5)
    ell(m, (-1.16, 0.03, 0.27), (0.08, 0.08, 0.12), "Hoof", seg=6, rings=3)
    col = collision_hulls("SM_Critter_Bull_Body", [
        [(x, y, z) for x in (-1.0, 0.0) for y in (-0.42, 0.42) for z in (0.3, 0.92)],
        [(x, y, z) for x in (0.0, 1.0) for y in (-0.44, 0.44) for z in (0.3, 1.1)]])
    return [m.finish()] + col


def build_bull_head():
    m = Mesh("SM_Critter_Bull_Head", ["Hide", "Horn", "Ring", "Nose", "Brow", "Eye", "Pupil"], seed=23)
    ell(m, (0.0, 0, 0.0), (0.3, 0.3, 0.32), "Hide", seg=8, rings=4)          # neck collar
    # skull: a chunky wedge, wide at the top
    hullp(m, [(0.05, y, z) for y in (-0.3, 0.3) for z in (-0.22, 0.3)]
          + [(0.5, y, z) for y in (-0.27, 0.27) for z in (-0.25, 0.25)]
          + [(0.3, y, 0.36) for y in (-0.2, 0.2)], "Hide")
    # big pink muzzle
    ell(m, (0.6, 0, -0.18), (0.22, 0.27, 0.2), "Nose", seg=8, rings=4)
    for sy in (1, -1):
        ell(m, (0.78, sy * 0.1, -0.12), (0.03, 0.05, 0.06), "Pupil", seg=6, rings=3)
    # brass nose ring hanging from the septum
    n = 8
    pts = [(0.8 + 0.1 * math.sin(2 * math.pi * i / n), 0.0, -0.26 + 0.1 * math.cos(2 * math.pi * i / n))
           for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        limb(m, [a, b], [0.022, 0.022], "Ring", n=4)
    # wide horns: out sideways, then up and forward
    for sy in (1, -1):
        limb(m, [(0.25, sy * 0.22, 0.22), (0.28, sy * 0.48, 0.24), (0.33, sy * 0.66, 0.38), (0.45, sy * 0.72, 0.56)],
             [0.11, 0.09, 0.06, 0.015], "Horn", n=6)
        # ears under the horns
        hullp(m, [(0.15, sy * 0.28, 0.05), (0.25, sy * 0.28, 0.1), (0.2, sy * 0.5, 0.0), (0.18, sy * 0.47, -0.06),
                  (0.2, sy * 0.3, 0.02)], "Hide")
        # eyes and angry brows slanting down toward the middle
        eye(m, (0.47, sy * 0.2, 0.1), 0.075, sy * 35, "Eye", "Pupil", pr=0.55)
        hullp(m, [(0.48, sy * 0.08, 0.2), (0.54, sy * 0.1, 0.2), (0.48, sy * 0.3, 0.3), (0.52, sy * 0.3, 0.3),
                  (0.46, sy * 0.08, 0.15), (0.46, sy * 0.3, 0.25)], "Brow")
    col = collision_hulls("SM_Critter_Bull_Head", [
        [(x, y, z) for x in (-0.2, 0.75) for y in (-0.32, 0.32) for z in (-0.35, 0.32)]])
    return [m.finish()] + col


# ---- small creatures ------------------------------------------------------------------------------------------------
def build_mole():
    m = Mesh("SM_Critter_Mole", ["Fur", "Nose", "Paw", "Shades", "Tooth"], seed=31)
    # body: a stout bullet rising out of the ground, domed head
    rings = []
    for r, z in ((0.25, 0.0), (0.26, 0.2), (0.24, 0.4), (0.2, 0.54), (0.12, 0.64)):
        rings.append(add_ring(m, poly_ring(8, r, r * 0.95, z, rot=22.5, rnd=m.rnd, jitter=0.01)))
    cap(m, rings[0], "Fur", up=False)
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Fur")
    cap(m, rings[-1], "Fur")
    # snout, big pink nose and two buck teeth
    limb(m, [(0.15, 0, 0.43), (0.3, 0, 0.4)], [0.11, 0.075], "Fur", n=6)
    ell(m, (0.33, 0, 0.405), (0.07, 0.085, 0.07), "Nose", seg=6, rings=4)
    for sy in (1, -1):
        chamfer_box(m, (0.27, sy * 0.022, 0.315), (0.02, 0.036, 0.06), 0.006, "Tooth")
    # sunglasses: two lenses and a bridge, arms back along the head
    for sy in (1, -1):
        hullp(m, [(0.215 + dx, sy * y, z) for dx in (0.0, 0.045) for y in (0.025, 0.19) for z in (0.47, 0.575)]
              + [(0.205, sy * 0.105, 0.425), (0.25, sy * 0.105, 0.425)], "Shades")
        hullp(m, [(x, sy * y, z) for x in (0.0, 0.22) for y in (0.18, 0.21) for z in (0.54, 0.57)], "Shades")
    chamfer_box(m, (0.245, 0, 0.54), (0.03, 0.08, 0.025), 0.005, "Shades")
    # big pink digging paws raised in front of the shoulders, palms forward, claws up
    for sy in (1, -1):
        limb(m, [(0.06, sy * 0.19, 0.25), (0.2, sy * 0.25, 0.3)], [0.085, 0.07], "Fur", n=6)
        ell(m, (0.24, sy * 0.27, 0.32), (0.05, 0.11, 0.12), "Paw", seg=7, rings=4, rot=(0, 0, sy * -20))
        for k in range(4):
            off = -0.075 + 0.05 * k
            base = Vector((0.25 + sy * off * 0.3, sy * 0.27 + off, 0.4 - abs(off) * 0.5))
            cone(m, base, base + Vector((0.03, off * 0.3, 0.09)), 0.024, "Paw", n=4)
    col = collision_hulls("SM_Critter_Mole", [poly_ring(8, 0.24, 0.24, 0.0) + poly_ring(8, 0.2, 0.2, 0.5)
                                              + [(0.0, 0.0, 0.64), (0.3, 0, 0.38)]])
    return [m.finish()] + col


def build_mole_hill():
    m = Mesh("SM_Critter_Mole_Hill", ["Dirt", "Hole"], seed=32)
    n = 10
    inner = add_ring(m, poly_ring(n, 0.33, 0.33, 0.1, rnd=m.rnd, jitter=0.02))
    crest = add_ring(m, [(x, y, z + m.rnd.uniform(0.04, 0.09)) for x, y, z in poly_ring(n, 0.42, 0.42, 0.1,
                                                                                         rot=18, rnd=m.rnd, jitter=0.03)])
    outer = add_ring(m, poly_ring(n, 0.62, 0.62, 0.0, rnd=m.rnd, jitter=0.05))
    hole = add_ring(m, poly_ring(n, 0.3, 0.3, 0.03))
    bridge(m, hole, inner, "Hole")
    bridge(m, inner, crest, "Dirt")
    bridge(m, crest, outer, "Dirt")
    cap(m, hole, "Hole")
    cap(m, outer, "Dirt", up=False)
    # loose clods
    for i in range(5):
        a = 2 * math.pi * i / 5 + m.rnd.uniform(-0.3, 0.3)
        r = m.rnd.uniform(0.5, 0.6)
        ell(m, (r * math.cos(a), r * math.sin(a), 0.03), (0.09, 0.075, 0.07), "Dirt", seg=5, rings=3,
            rot=(0, 0, m.rnd.uniform(0, 90)))
    return [m.finish(recalc=True)]


def build_rabbit():
    m = Mesh("SM_Critter_Rabbit", ["Fur", "Ear", "Eye"], seed=41)
    ell(m, (-0.03, 0, 0.14), (0.15, 0.14, 0.15), "Fur", seg=8, rings=4)            # haunches
    ell(m, (0.0, 0, 0.24), (0.11, 0.11, 0.14), "Fur", seg=8, rings=4)              # chest
    ell(m, (0.04, 0, 0.38), (0.11, 0.1, 0.1), "Fur", seg=8, rings=4)               # head
    ell(m, (0.12, 0, 0.36), (0.06, 0.07, 0.055), "Fur", seg=6, rings=4)            # muzzle
    ell(m, (0.175, 0, 0.375), (0.022, 0.03, 0.02), "Ear", seg=6, rings=3)          # nose
    ell(m, (-0.18, 0, 0.12), (0.05, 0.05, 0.05), "Fur", seg=6, rings=3)            # tail puff
    for sy in (1, -1):
        eye(m, (0.1, sy * 0.06, 0.41), 0.025, sy * 50, "Eye")
        # tall ears, slightly splayed and tipped back
        ell(m, (0.0, sy * 0.05, 0.53), (0.03, 0.045, 0.13), "Fur", seg=6, rings=4, rot=(sy * -12, -10, 0))
        ell(m, (0.02, sy * 0.054, 0.53), (0.015, 0.03, 0.105), "Ear", seg=6, rings=4, rot=(sy * -12, -10, 0))
        ell(m, (0.09, sy * 0.08, 0.04), (0.08, 0.04, 0.035), "Fur", seg=6, rings=3)   # hind feet
        ell(m, (0.09, sy * 0.05, 0.17), (0.035, 0.03, 0.06), "Fur", seg=6, rings=3, rot=(0, 25, 0))   # fore paws
    col = collision_hulls("SM_Critter_Rabbit", [
        [(x, y, z) for x in (-0.15, 0.16) for y in (-0.12, 0.12) for z in (0.0, 0.3)]
        + [(0.05, y, 0.45) for y in (-0.08, 0.08)]])
    return [m.finish()] + col


def build_crow():
    m = Mesh("SM_Critter_Crow", ["Body", "Beak", "Eye"], seed=51)
    ell(m, (-0.02, 0, 0.17), (0.12, 0.075, 0.09), "Body", seg=8, rings=4, rot=(0, -20, 0))   # body
    ell(m, (0.1, 0, 0.27), (0.065, 0.06, 0.06), "Body", seg=8, rings=4)                        # head
    # chunky beak
    cone(m, (0.14, 0, 0.265), (0.24, 0, 0.245), 0.035, "Beak", n=4, turn=0, r2=0.03)
    # tail fan
    hullp(m, [(-0.1, y, z) for y in (-0.03, 0.03) for z in (0.13, 0.17)]
          + [(-0.24, y, z) for y in (-0.055, 0.055) for z in (0.06, 0.09)], "Body")
    # folded wings, a hair proud of the body, tips over the tail
    for sy in (1, -1):
        hullp(m, [(0.05, sy * 0.06, 0.2), (0.03, sy * 0.075, 0.13), (-0.08, sy * 0.08, 0.2),
                  (-0.17, sy * 0.05, 0.11), (-0.04, sy * 0.04, 0.24), (-0.05, sy * 0.085, 0.16)], "Body")
        eye(m, (0.135, sy * 0.035, 0.29), 0.018, sy * 55, "Eye", "Body", pr=0.6)
        # legs and toes
        limb(m, [(0.0, sy * 0.03, 0.1), (0.01, sy * 0.03, 0.012)], [0.009, 0.008], "Beak", n=4)
        for k in (-1, 0, 1):
            cone(m, (0.01, sy * 0.03, 0.008), (0.055, sy * 0.03 + k * 0.025, 0.004), 0.008, "Beak", n=4)
        cone(m, (0.01, sy * 0.03, 0.008), (-0.035, sy * 0.03, 0.004), 0.008, "Beak", n=4)
    return [m.finish()]


def build_sheep():
    m = Mesh("SM_Critter_Sheep", ["Wool", "Face"], seed=61)
    rnd = m.rnd
    # stubby legs first (under the fleece)
    for sx, sy in ((0.24, 1), (0.24, -1), (-0.24, 1), (-0.24, -1)):
        limb(m, [(sx, sy * 0.15, 0.3), (sx, sy * 0.16, 0.0)], [0.06, 0.055], "Face", n=6)
    # fleece: a core with big round wool puffs round it and on top
    ell(m, (0.0, 0, 0.45), (0.42, 0.28, 0.22), "Wool", seg=8, rings=4)
    spots = [(0.27, 0.0, 0.47, 0.18), (-0.31, 0.0, 0.47, 0.18), (0.1, 0.2, 0.44, 0.17), (-0.14, 0.2, 0.44, 0.17),
             (0.1, -0.2, 0.44, 0.17), (-0.14, -0.2, 0.44, 0.17), (0.0, 0.0, 0.64, 0.18), (0.2, 0.09, 0.6, 0.14),
             (-0.21, -0.08, 0.6, 0.15), (-0.18, 0.12, 0.6, 0.13), (0.18, -0.12, 0.6, 0.13), (0.29, 0.14, 0.35, 0.12),
             (0.29, -0.14, 0.35, 0.12), (-0.31, 0.14, 0.35, 0.12), (-0.31, -0.14, 0.35, 0.12)]
    for i, (x, y, z, r) in enumerate(spots):
        ell(m, (x, y, z), (r, r * 0.95, r * 0.85), "Wool", seg=6, rings=4, jit=0.06, rot=(0, 0, 37 * i))
    # head: black face, ears, wool tuft, white eyes
    ell(m, (0.5, 0, 0.56), (0.15, 0.12, 0.14), "Face", seg=7, rings=4, rot=(0, 25, 0))
    ell(m, (0.6, 0, 0.5), (0.08, 0.08, 0.07), "Face", seg=6, rings=3)
    ell(m, (0.46, 0, 0.69), (0.09, 0.1, 0.07), "Wool", seg=6, rings=3, jit=0.08)
    for sy in (1, -1):
        ell(m, (0.44, sy * 0.15, 0.6), (0.04, 0.09, 0.03), "Face", seg=6, rings=3, rot=(sy * -20, 0, sy * 10))
        eye(m, (0.58, sy * 0.065, 0.6), 0.032, sy * 40, "Wool", "Face", pr=0.55)
    col = collision_hulls("SM_Critter_Sheep", [
        [(x, y, z) for x in (-0.46, 0.4) for y in (-0.28, 0.28) for z in (0.05, 0.7)] + [(0.62, 0, 0.55)]])
    return [m.finish()] + col


def build_firefly():
    m = Mesh("SM_Critter_Firefly", ["Body", "Tail", "Wing"], seed=71)
    ell(m, (0.02, 0, 0.0), (0.035, 0.025, 0.025), "Body", seg=6, rings=4)     # thorax
    ell(m, (0.055, 0, 0.005), (0.02, 0.02, 0.02), "Body", seg=6, rings=3)     # head
    ell(m, (-0.04, 0, -0.008), (0.05, 0.04, 0.036), "Tail", seg=7, rings=4, rot=(0, 12, 0))   # glowing abdomen
    for sy in (1, -1):
        eye(m, (0.065, sy * 0.012, 0.012), 0.007, sy * 60, "Wing")
        slab(m, [(0.025, sy * 0.014, 0.026), (0.0, sy * 0.07, 0.05), (-0.05, sy * 0.085, 0.052),
                 (-0.085, sy * 0.055, 0.04), (-0.03, sy * 0.016, 0.026)], (0, -0.35 * sy, 1), 0.008, "Wing")
        limb(m, [(0.07, sy * 0.008, 0.015), (0.085, sy * 0.025, 0.04), (0.08, sy * 0.04, 0.05)], [0.003, 0.003, 0.003],
             "Body", n=3)
    return [m.finish()]


P_DRAGON = {"Scale": mi("PropGreen"), "Belly": mi("PropYellow"), "Spike": mi("PropStoneLight")}

ASSETS = [
    Asset("SM_Critter_Dragon_Body", build_dragon_body, dict(P_DRAGON)),
    Asset("SM_Critter_Dragon_Head", build_dragon_head, {"Scale": mi("PropGreen"), "Horn": mi("PropStoneLight"),
                                                        "Nostril": mi("PropBlack")}),
    Asset("SM_Critter_Dragon_Jaw", build_dragon_jaw, {"Scale": mi("PropGreen"), "Belly": mi("PropYellow"),
                                                      "Teeth": mi("PropWhite"), "Mouth": mi("PropRed")}),
    Asset("SM_Critter_Dragon_Eye", build_dragon_eye, {"Eye": mi("PropYellow"), "Pupil": mi("PropBlack")}),
    Asset("SM_Critter_Dragon_Lid", build_dragon_lid, {"Lid": mi("PropGreen")}),
    Asset("SM_Critter_Dragon_Wing", build_dragon_wing, {"Spar": mi("PropGreen"), "Membrane": mi("PropOrange")}),
    Asset("SM_Critter_Dragon_Tail", build_dragon_tail, dict(P_DRAGON)),
    Asset("SM_Critter_Dragon_Leg", build_dragon_leg, {"Scale": mi("PropGreen"), "Claw": mi("PropWhite")}),
    Asset("SM_Critter_Bull_Base", build_bull_base, {"Drum": mi("PropMetalDark"), "Pad": mi("PropRed"),
                                                    "Bolt": mi("PropMetal")}),
    Asset("SM_Critter_Bull_Body", build_bull_body, {"Hide": mi("PropWoodMid"), "Saddle": mi("PropRed"),
                                                    "Hoof": mi("PropBlack"), "Drum": mi("PropMetalDark")}),
    Asset("SM_Critter_Bull_Head", build_bull_head, {"Hide": mi("PropWoodMid"), "Horn": mi("PropPlasterWhite"),
                                                    "Ring": mi("PropBrass"), "Nose": mi("PropPink"),
                                                    "Brow": mi("PropWoodDark"), "Eye": mi("PropWhite"),
                                                    "Pupil": mi("PropBlack")}),
    Asset("SM_Critter_Mole", build_mole, {"Fur": mi("PropCritterMoleFur"), "Nose": mi("PropPink"), "Paw": mi("PropPink"),
                                          "Shades": mi("PropBlack"), "Tooth": mi("PropWhite")}),
    Asset("SM_Critter_Mole_Hill", build_mole_hill, {"Dirt": mi("PropDirt"), "Hole": mi("PropBlack")}),
    Asset("SM_Critter_Rabbit", build_rabbit, {"Fur": mi("PropWhite"), "Ear": mi("PropPink"), "Eye": mi("PropBlack")}),
    Asset("SM_Critter_Crow", build_crow, {"Body": mi("PropBlack"), "Beak": mi("PropOrange"), "Eye": mi("PropYellow")}),
    Asset("SM_Critter_Sheep", build_sheep, {"Wool": mi("PropWhite"), "Face": mi("PropBlack")}),
    Asset("SM_Critter_Firefly", build_firefly, {"Body": mi("PropBlack"), "Tail": mi("PropGlowGreen"),
                                                "Wing": mi("PropWhite")}),
]
