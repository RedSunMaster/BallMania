"""Hats with moving parts for customisation. 1 unit = 1 m, worn exactly like hats.py: origin at the ball's centre, +X forward.

  * SM_Hat_<Name>             the still body of the hat
  * SM_HatPart_<Hat>_<Part>   a moving piece. Its origin is its own pivot; PARTS says where that pivot sits on the hat.
  * MOTION                    how BP_BallWear drives each piece (Saved/Customise2/CONTRACT.md). Axes and signs are Blender's:
                              right-handed, in the ball's space. Export to Unreal mirrors Y: a pivot or a slide's axis becomes
                              (x, -y, z), a turn's axis (-x, y, -z). A POP must never go below 0: the parts rest on something.

Every hat hides one small joke: the cat is lying on a fish, the halo's owner has horns, the UFO's driver is a learner, and so on.
SM_Hat_PropellerBody is hats.py's propeller hat with the blades taken off so they can spin; it replaces that hat's mesh in the menu.
"""
import math
import bmesh
from mathutils import Vector, Matrix, Quaternion
from kit_lib import *
from hats import lathe, dome, blob, tube, plate, ring_pts, mi, TINT, BASE_Z, BASE_R


# ---------------------------------------------------------------- helpers

def pose(loc=(0, 0, 0), rx=0.0, ry=0.0, rz=0.0):
    """Move after turning about X, then Y, then Z (degrees)."""
    r = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
    return Matrix.Translation(Vector(loc)) @ r(rz, "Z") @ r(ry, "Y") @ r(rx, "X")


def mark(m):
    """Call before making a piece that move() will turn on its own. A vertex layer, because bevels reuse freed vertex indexes."""
    done = m.bm.verts.layers.int.get("done") or m.bm.verts.layers.int.new("done")
    for v in m.bm.verts:
        v[done] = 1


def move(m, mat, whole=False):
    """Transform everything made since the last mark(), or the whole mesh."""
    done = m.bm.verts.layers.int.get("done")
    bmesh.ops.transform(m.bm, matrix=mat, verts=[v for v in m.bm.verts if whole or not v[done]])


def bar(m, centre, size, slot):
    """A plain box (chamfer_box costs four times the triangles)."""
    (x, y, z), (a, b, c) = centre, (v / 2 for v in size)
    lo, hi = (add_ring(m, [(x + a, y + b, z + k), (x - a, y + b, z + k), (x - a, y - b, z + k), (x + a, y - b, z + k)]) for k in (-c, c))
    cap(m, lo, slot, up=False)
    bridge(m, lo, hi, slot)
    cap(m, hi, slot)


def snake(m, path, radii, bands, n=8, sq=1.0, ref=(0, 0, 1)):
    """tube() with a slot for each segment (tabby stripes, a spring). sq squashes the section's height."""
    loops = []
    for i, p in enumerate(path):
        d = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        side = d.cross(Vector(ref))                          # ref: any direction the path never runs along
        side = (side if side.length > 1e-4 else Vector((0, 1, 0))).normalized()
        up = side.cross(d)
        loops.append(add_ring(m, [tuple(Vector(p) + (side * math.cos(2 * math.pi * k / n) + up * sq * math.sin(2 * math.pi * k / n))
                                        * radii[i]) for k in range(n)]))
    cap(m, loops[0], bands[0], up=False)
    for a, b, s in zip(loops, loops[1:], bands):
        bridge(m, a, b, s)
    cap(m, loops[-1], bands[-1])


def ear(m, path, widths, thick, slot, inner, side=(0, 1, 0)):
    """A flat tapering leaf along a path, with `inner` colour on its front (side x path direction)."""
    side, loops = Vector(side).normalized(), []
    for i, p in enumerate(path):
        d = (Vector(path[min(i + 1, len(path) - 1)]) - Vector(path[max(i - 1, 0)])).normalized()
        f, w = side.cross(d).normalized(), widths[i]
        t = min(thick, w)
        loops.append(add_ring(m, [tuple(Vector(p) + side * w * a + f * t * b) for a, b in
                                  ((1, 0), (.72, .9), (.5, .35), (-.5, .35), (-.72, .9), (-1, 0), (-.55, -1), (.55, -1))]))
    cap(m, loops[0], slot, up=False)
    for i, (a, b) in enumerate(zip(loops, loops[1:])):
        for k in range(8):
            j = (k + 1) % 8
            m.face((a[k], a[j], b[j], b[k]), inner if k in (1, 2, 3) and 0 < i < len(path) - 2 else slot)
    cap(m, loops[-1], slot)


def hairband(m, slot, end, reach=62, w=0.026, x=0.0):
    """A band over the top of the ball from side to side, with a rounded end at each side."""
    loops = []
    for k in range(11):
        a = math.radians(-reach + 2 * reach * k / 10)
        y, z = math.sin(a), math.cos(a)
        loops.append(add_ring(m, [(x + dx, r * y, r * z) for dx, r in ((-w, .245), (-w, .264), (0, .272), (w, .264), (w, .245))]))
    cap(m, loops[0], slot, up=False)
    for a, b in zip(loops, loops[1:]):
        bridge(m, a, b, slot)
    cap(m, loops[-1], slot)
    for s in (1, -1):
        a = math.radians(s * reach)
        blob(m, (x, .258 * math.sin(a), .258 * math.cos(a)), (.032, .02, .032), end, subdiv=1)


# ---------------------------------------------------------------- sleepy cat: a tabby on a cushion, chin on its fish

def build_cat():
    m = Mesh("SM_Hat_SleepyCat", ["Tint", "Fur", "Stripe", "Cream", "Fish"], seed=21)
    n = 16
    sq = lambda a: 1 / (abs(math.cos(a)) ** 3.5 + abs(math.sin(a)) ** 3.5) ** (1 / 3.5)        # a cushion's rounded square
    loops = [add_ring(m, ring_pts(n, 0, z, rfn=lambda i, a, r=r: r * sq(a), zfn=lambda i, a, d=d: -d * (sq(a) - 1)))
             for r, z, d in ((.116, .198, .02), (.156, .227, .10), (.120, .262, .02))]
    cap(m, loops[0], "Tint", up=False)
    bridge(m, loops[0], loops[1], "Tint")
    bridge(m, loops[1], loops[2], "Tint")
    cap(m, loops[2], "Tint")
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        r = .158 * sq(a)
        blob(m, (r * math.cos(a), r * math.sin(a), .208), (.021, .021, .021), "Cream")
    move(m, pose(rz=9), whole=True)
    # the body curls from the neck (front, +Y side) round the back to the rump; thin segments are the stripes
    path, radii, bands = [], [], []
    angs = [38, 62, 88, 100, 126, 138, 164, 176, 204, 216, 240, 262]
    size = [.045, .058, .066, .068, .072, .073, .075, .075, .074, .072, .064, .040]
    for k, (a, r) in enumerate(zip(angs, size)):
        t = math.radians(a)
        path.append((-.018 + .068 * math.cos(t), .068 * math.sin(t), .315))
        radii.append(r)
        bands.append("Stripe" if k in (2, 4, 6, 8) else "Fur")
    snake(m, path, radii, bands[:-1], n=8, sq=.98)
    blob(m, (.045, -.060, .288), (.046, .024, .022), "Fur", rot_z=25)                         # a hind foot, toes to the front
    blob(m, (.084, -.040, .284), (.018, .022, .018), "Cream", rot_z=25)
    # the fish it is guarding: only the tail shows until the head goes up
    mark(m)
    blob(m, (0, 0, 0), (.046, .021, .013), "Fish", subdiv=1)
    plate(m, [(-.036, 0), (-.074, .026), (-.064, 0), (-.074, -.026)][::-1], -.005, .005, "Fish")
    blob(m, (.024, .008, .010), (.005, .005, .004), "Stripe", subdiv=1)
    move(m, pose((.112, -.012, .272), rz=128))
    return [m.finish()]


CAT_NECK, CAT_TAIL = (.062, .040, .318), (-.050, -.082, .315)


def build_cat_head():
    m = Mesh("SM_HatPart_SleepyCat_Head", ["Fur", "Stripe", "Cream", "Nose", "Ink"], seed=22)
    blob(m, (.055, 0, 0), (.056, .070, .050), "Fur", subdiv=2)
    for s in (1, -1):
        tube(m, [(.045, s * .040, .026), (.042, s * .050, .058), (.040, s * .056, .088)], [.034, .022, .002], "Fur", n=4)
        blob(m, (.060, s * .049, .054), (.008, .012, .017), "Nose", rot_y=-12)
        blob(m, (.104, s * .017, -.016), (.018, .021, .015), "Cream")
        # shut eyes: a smile-shaped lash each
        tube(m, [(.100, s * .024, .011), (.106, s * .034, .003), (.092, s * .048, .010)], [.005, .006, .0045], "Ink", n=3)
    blob(m, (.119, 0, -.005), (.008, .011, .007), "Nose")
    for y, l in ((0, .030), (.018, .021), (-.018, .021)):                                    # the tabby's M on its brow
        blob(m, (.062, y, .047 - abs(y) * .25), (l, .0055, .006), "Stripe", rot_y=22)
    move(m, pose(rz=-10, rx=6) @ Matrix.Scale(1.1, 4), whole=True)
    return [m.finish()]


def build_cat_tail():
    m = Mesh("SM_HatPart_SleepyCat_Tail", ["Fur", "Stripe", "Cream"], seed=23)
    path = [(.02, .01, -.005), (-.045, -.030, .004), (-.100, -.050, -.018), (-.120, -.056, -.034), (-.152, -.062, -.072),
            (-.163, -.064, -.090), (-.180, -.061, -.120), (-.206, -.055, -.141), (-.234, -.047, -.146), (-.258, -.040, -.128), (-.272, -.035, -.074)]
    snake(m, path, [.026, .026, .025, .025, .026, .026, .026, .026, .024, .019, .003],
          ["Fur", "Fur", "Stripe", "Fur", "Stripe", "Fur", "Stripe", "Cream", "Cream", "Cream"], n=6, ref=(-.35, 1, 0))
    return [m.finish()]


# ---------------------------------------------------------------- bunny ears: one has given up; a carrot behind the other

EAR_L, EAR_R = (0, -.072, .258), (0, .078, .256)


def build_bunny():
    m = Mesh("SM_Hat_BunnyEars", ["Tint", "Fur", "Carrot", "Leaf"], seed=24)
    hairband(m, "Tint", "Tint", reach=64, w=.030)
    for _, y, z in (EAR_L, EAR_R):
        blob(m, (0, y, z + .006), (.040, .046, .026), "Fur", subdiv=2)
    # the carrot sits where a clerk keeps a pencil
    path = [(-.085, .196, .262), (-.074, .195, .256), (-.020, .190, .238), (.045, .182, .216), (.118, .170, .190)]
    tube(m, path, [.014, .027, .025, .018, .003], "Carrot", n=7)
    for k, (dy, dz) in enumerate(((.028, .030), (-.008, .052), (.030, -.006))):
        tube(m, [(-.082, .196, .260), (-.115, .196 + dy * .6, .270 + dz * .6), (-.150, .196 + dy, .272 + dz)], [.006, .013, .002], "Leaf", n=4)
    return [m.finish()]


def build_ear_up():
    m = Mesh("SM_HatPart_BunnyEars_Up", ["Fur", "Inner"], seed=25)
    ear(m, [(0, .004, -.01), (0, -.004, .05), (-.004, -.016, .12), (-.010, -.030, .19), (-.014, -.041, .245), (-.014, -.048, .283)],
        [.024, .042, .056, .053, .035, .005], .020, "Fur", "Inner", side=(0, 1, .18))
    return [m.finish()]


def build_ear_bent():
    m = Mesh("SM_HatPart_BunnyEars_Bent", ["Fur", "Inner"], seed=26)
    ear(m, [(0, -.004, -.01), (0, .004, .05), (-.004, .016, .115), (.010, .032, .165), (.050, .054, .172), (.092, .074, .135),
            (.112, .086, .086), (.116, .090, .055)],
        [.024, .042, .055, .055, .055, .052, .034, .005], .020, "Fur", "Inner", side=(-.30, 1, -.12))
    return [m.finish()]


# ---------------------------------------------------------------- halo: a costume one, on a wire, on somebody with horns

HALO = (-.052, 0, .262)


def build_halo():
    m = Mesh("SM_Hat_Halo", ["Tint", "Horn", "Metal"], seed=27)
    hairband(m, "Tint", "Tint", reach=58, w=.034)
    lathe(m, [(.017, .235, "Metal"), (.017, .290, "Metal")], n=6, dx=HALO[0])                 # the socket the wire slides in
    for s, h in ((1, 1.0), (-1, .82)):
        path = [(.016, s * .098, .222), (.018, s * .120, .222 + .040 * h), (.022, s * .130, .222 + .076 * h), (.030, s * .124, .222 + .106 * h),
                (.040, s * .106, .222 + .134 * h)]
        snake(m, path, [.034, .030, .022, .013, .002], ["Horn"] * 4, n=6, ref=(1, 0, 0))
    return [m.finish()]


def build_halo_ring():
    m = Mesh("SM_HatPart_Halo_Ring", ["Gold", "Wire", "Tape"], seed=28)
    n, k, R, r = 18, 6, .125, .0175
    loops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        loops.append(add_ring(m, [((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))
                                  for b in (2 * math.pi * j / k for j in range(k))]))
    for i in range(n):
        bridge(m, loops[i], loops[(i + 1) % n], "Gold")
    tilt = pose((.052, 0, .180), rx=13, ry=9)
    move(m, tilt, whole=True)
    end = tilt @ Vector((-R, 0, 0))
    bend = [(0, 0, -.030), (0, 0, .035), (-.020, .012, .075), (-.055, -.012, .105), (-.078, 0, .150), tuple(end)]
    tube(m, bend, [.0065] * 6, "Wire", n=5)
    blob(m, tuple(end), (.016, .024, .024), "Tape", subdiv=1)
    return [m.finish()]


# ---------------------------------------------------------------- UFO: abducting the ball, driven by a learner

UFO_AT, UFO_TILT = (0, 0, .362), dict(rx=-9, ry=-5)
UFO = pose(UFO_AT, **UFO_TILT)
UFO_UP = tuple(round(v, 4) for v in UFO.to_3x3() @ Vector((0, 0, 1)))
ALIEN = tuple(round(v, 4) for v in UFO @ Vector((.006, 0, .035)))


def build_ufo():
    m = Mesh("SM_Hat_Ufo", ["Hull", "Tint", "Glass", "Dark", "White", "Red"], seed=29)
    lathe(m, [(.060, -.042, "Dark"), (.074, -.036, "Hull"), (.196, -.010, "Hull"), (.190, .016, "Tint"),              # the rim is under the lights
              (.112, .042, "Hull"), (.092, .050, "Dark")], n=12)
    # the canopy is folded back: the back half of a dome (kit glass is opaque, so a closed one would hide the driver)
    outer, inner = [], []
    for z, r in ((.044, .092), (.085, .090), (.122, .070), (.146, .036)):
        for ring, rr in ((outer, r), (inner, r - .010)):
            ring.append([m.bm.verts.new((rr * math.cos(a), rr * math.sin(a), z - (0 if ring is outer else .006)))
                         for a in (math.radians(84 + 192 * k / 8) for k in range(9))])
    for i in range(3):
        for k in range(8):
            m.face((outer[i][k], outer[i][k + 1], outer[i + 1][k + 1], outer[i + 1][k]), "Glass")
            m.face((inner[i][k + 1], inner[i][k], inner[i + 1][k], inner[i + 1][k + 1]), "Glass")
        for k in (0, 8):
            m.face((outer[i][k], outer[i + 1][k], inner[i + 1][k], inner[i][k]), "White")
    for k in range(8):
        m.face((outer[3][k], outer[3][k + 1], inner[3][k + 1], inner[3][k]), "White")
    # an L plate propped up at the back
    mark(m)
    bar(m, (0, 0, 0), (.010, .082, .082), "White")
    bar(m, (-.005, .014, .002), (.006, .016, .054), "Red")
    bar(m, (-.005, -.003, -.017), (.006, .036, .016), "Red")
    move(m, pose((-.150, 0, .062), ry=32))
    move(m, UFO, whole=True)
    # the beam: pale light from a small lamp in the hull, spreading onto the ball. Its foot lies on the ball, so the hem is clean
    lamp, foot, n = UFO @ Vector((0, 0, -.034)), Vector((0, 0, .186)), 12
    r0, r1, loops = .054, .176, []
    cuts = [(0, "Glass"), (.30, "Tint"), (.37, "Glass"), (.66, "Tint"), (.73, "Glass"), (1, "Glass")]
    for t, _ in cuts:
        c, r = foot.lerp(lamp, t), r1 + (r0 - r1) * t
        loops.append(add_ring(m, [(c.x + x, c.y + y, z) for x, y, z in ring_pts(n, r, c.z)]))
    for lo, hi, (_, slot) in zip(loops, loops[1:], cuts):
        bridge(m, lo, hi, slot)
    return [m.finish()]


def build_ufo_lights():
    m = Mesh("SM_HatPart_Ufo_Lights", ["Dark", "Yellow", "Red"], seed=30)
    # tucked well under the hull, or a gap opens between the two twelve-sided rims as it turns
    lathe(m, [(.180, -.010, "Dark"), (.219, -.007, "Dark"), (.219, .009, "Dark"), (.180, .014, "Dark")], n=12, close_bottom=False, close_top=False)
    for k in range(8):
        a = 2 * math.pi * (k + .5) / 8
        blob(m, (.217 * math.cos(a), .217 * math.sin(a), .001), (.019, .019, .017), "Red" if k % 2 else "Yellow", rot_z=math.degrees(a))
    move(m, pose(**UFO_TILT), whole=True)
    return [m.finish()]


def build_alien():
    m = Mesh("SM_HatPart_Ufo_Alien", ["Skin", "Ink", "Yellow"], seed=31)
    blob(m, (0, 0, .062), (.046, .056, .046), "Skin", subdiv=2)
    blob(m, (0, 0, .015), (.026, .030, .034), "Skin")
    for s in (1, -1):
        blob(m, (.034, s * .024, .062), (.015, .015, .023), "Ink", rot_z=s * 26)
        tube(m, [(0, s * .018, .098), (.004, s * .030, .117 + .004 * s), (.012, s * .044, .129 + .005 * s)], [.006, .005, .004], "Skin", n=3)
        blob(m, (.012, s * .045, .131 + .005 * s), (.012, .012, .012), "Yellow")
        blob(m, (.082, s * .046, .018), (.014, .012, .012), "Skin")                           # hands on the dashboard
    move(m, pose(**UFO_TILT), whole=True)
    return [m.finish()]


# ---------------------------------------------------------------- jack in the box: at rest he is already peeking

BOX_H, BOX_W = .150, .092
BOX = pose((-.010, 0, .202), rx=5, ry=-3, rz=-16)
BOX_UP = tuple(round(v, 4) for v in BOX.to_3x3() @ Vector((0, 0, 1)))
BOX_Y = tuple(round(v, 4) for v in BOX.to_3x3() @ Vector((0, 1, 0)))
JACK_AT = tuple(round(v, 4) for v in BOX @ Vector((0, 0, BOX_H)))
LID_AT = tuple(round(v, 4) for v in BOX @ Vector((-BOX_W, 0, BOX_H)))
BOX_TURN = BOX.to_3x3().to_4x4()


def build_box():
    m = Mesh("SM_Hat_JackInBox", ["Tint", "Trim", "Dark", "Metal", "Red", "White"], seed=32)
    sq = lambda w, z: add_ring(m, [(w, w, z), (-w, w, z), (-w, -w, z), (w, -w, z)])
    w, h = BOX_W, BOX_H
    a, b, c, d = sq(w - .006, 0), sq(w - .006, h - .01), sq(w - .016, h - .01), sq(w - .016, .09)          # d: a floor above the ball, just under the popped spring
    cap(m, a, "Tint", up=False)
    bridge(m, a, b, "Tint")
    bridge(m, b, c, "Trim")
    bridge(m, c, d, "Dark")
    cap(m, d, "Dark")
    for s in (1, -1):
        for t in (1, -1):
            bar(m, (s * (w - .006), t * (w - .006), h / 2), (.022, .022, h + .006), "Trim")
        bar(m, (s * (w - .006), 0, h - .006), (.017, 2 * w - .02, .018), "Trim")             # no bottom rails: they would be inside the ball
        bar(m, (0, s * (w - .006), h - .006), (2 * w - .02, .017, .018), "Trim")
    for k in range(4):                                                                       # a star on each side
        mark(m)
        pts = [((.040 if i % 2 == 0 else .018) * math.sin(-math.pi * i / 5), (.040 if i % 2 == 0 else .018) * math.cos(math.pi * i / 5))
               for i in range(10)]
        rim, tip = add_ring(m, [(w - .007, y, z) for y, z in pts]), m.bm.verts.new((w + .003, 0, 0))
        for i in range(10):
            m.face((rim[i], rim[(i + 1) % 10], tip), "Trim")
        move(m, pose((0, 0, h / 2), rz=90 * k))
    tube(m, [(-.01, w - .01, .075), (-.01, w + .030, .075)], [.010, .009], "Metal", n=6)      # the crank, on the +Y side
    tube(m, [(-.01, w + .028, .068), (.012, w + .032, .125)], [.008, .008], "Metal", n=5)
    tube(m, [(.012, w + .026, .122), (.012, w + .066, .122)], [.013, .015], "Red", n=6)
    # his hands stay on the edge when the head flies up: the sleeves run down into the dark
    for s in (1, -1):
        blob(m, (.091, s * .044, h + .002), (.019, .024, .016), "White")
        tube(m, [(.080, s * .044, h + .001), (.066, s * .043, h - .012), (.055, s * .040, h - .064)], [.010, .014, .014], "Red", n=5)
    move(m, BOX, whole=True)
    return [m.finish()]


def build_box_lid():
    m = Mesh("SM_HatPart_JackInBox_Lid", ["Tint", "Trim"], seed=33)
    w = BOX_W
    chamfer_box(m, (w, 0, .010), (2 * w + .008, 2 * w + .008, .020), .005, "Trim")
    chamfer_box(m, (w, 0, .018), (2 * w - .030, 2 * w - .030, .014), .004, "Tint")
    blob(m, (2 * w + .004, 0, .010), (.010, .016, .010), "Trim")
    move(m, BOX_TURN @ pose(ry=-52), whole=True)
    return [m.finish()]


def build_jack():
    m = Mesh("SM_HatPart_JackInBox_Jack", ["Skin", "Ink", "Red", "Hat", "Metal", "White"], seed=34)
    blob(m, (0, 0, .014), (.050, .054, .050), "Skin", subdiv=2)
    for s in (1, -1):
        blob(m, (.036, s * .021, .030), (.015, .016, .020), "White", subdiv=1)
        blob(m, (.048, s * .019, .030), (.007, .008, .011), "Ink")
        blob(m, (-.004, s * .054, .022), (.026, .024, .028), "Red")
    blob(m, (.053, 0, .010), (.014, .014, .014), "Red")
    tube(m, [(.043, -.022, -.008), (.048, 0, -.017), (.043, .022, -.008)], [.004, .006, .004], "Ink", n=4)
    tube(m, [(-.006, 0, .054), (-.012, .004, .076), (-.016, .010, .098)], [.028, .016, .003], "Hat", n=7)
    lathe(m, [(.030, -.036, "White"), (.052, -.042, "White"), (.034, -.052, "White")], n=12,
          zfn=lambda i, a: .006 * (-1) ** i)                                                  # ruff
    turns, k = 3, 7
    path = [(.026 * math.cos(2 * math.pi * i / k), .026 * math.sin(2 * math.pi * i / k), -.046 - .110 * i / (turns * k)) for i in range(turns * k + 1)]
    snake(m, path, [.0055] * len(path), ["Metal"] * (len(path) - 1), n=3)
    move(m, BOX_TURN, whole=True)
    return [m.finish()]


# ---------------------------------------------------------------- fez: a camel train walks round it, and one camel is lost

CAMEL = [(.06, 0), (.14, 0), (.19, .36), (.50, .36), (.53, 0), (.61, 0), (.66, .40), (.76, .44), (.84, .62), (.98, .58), (1.0, .68), (.88, .80),
         (.77, .78), (.68, .58), (.60, .58), (.52, .82), (.42, .60), (.32, .82), (.21, .60), (.08, .54), (.03, .34)]
FEZ_LO, FEZ_HI = (.152, .188), (.106, .365)
FEZ = pose((0, 0, .02), rx=11, ry=-4) @ pose((0, 0, -.02))
TASSEL = tuple(round(v, 4) for v in FEZ @ Vector((-.082, -.136, .376)))


def build_fez():
    m = Mesh("SM_Hat_Fez", ["Tint", "Gold"], seed=35)
    (r0, z0), (r1, z1) = FEZ_LO, FEZ_HI
    at = lambda z: r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    lathe(m, [(r0 + .006, z0, "Gold"), (at(z0 + .016) + .006, z0 + .016, "Gold"), (at(z0 + .017), z0 + .017, "Tint"), (r1, z1 - .006, "Tint"),
              (r1 - .008, z1, "Tint")], n=16)
    for k in range(6):
        size, turn = .072, 60 * k + 30                                                       # number 2 is going the wrong way
        ring = []
        for off in (-.002, .006):
            pts = []
            for u, v in CAMEL:
                z = .236 + v * size
                a = math.radians(turn) + (u - .5) * size / at(z) * (-1 if k == 2 else 1)
                pts.append(((at(z) + off) * math.cos(a), (at(z) + off) * math.sin(a), z))
            ring.append(add_ring(m, pts))
        bridge(m, ring[0], ring[1], "Gold")
        cap(m, ring[1], "Gold", fill=True)
    blob(m, (0, 0, z1 + .002), (.018, .018, .010), "Gold")
    tube(m, [(0, 0, z1 + .004), (-.035, -.058, z1 + .008), (-.068, -.113, z1 + .015), (-.085, -.141, z1 + .005)], [.007] * 4, "Gold", n=5)
    move(m, FEZ, whole=True)
    return [m.finish()]


def build_tassel():
    m = Mesh("SM_HatPart_Fez_Tassel", ["Gold"], seed=36)
    tube(m, [(0, 0, .006), (-.004, -.006, -.028), (-.006, -.010, -.060)], [.007, .007, .008], "Gold", n=5)
    mark(m)
    blob(m, (0, 0, 0), (.020, .020, .018), "Gold", subdiv=1)
    lathe(m, [(.011, -.010, "Gold"), (.024, -.032, "Gold"), (.031, -.094, "Gold")], n=10, zfn=lambda i, a: .007 * (-1) ** i)
    move(m, pose((-.006, -.010, -.064)))
    return [m.finish()]


# ---------------------------------------------------------------- jester: two bells, and a die where the third should be

POINTS = {"Left": (0, -.062, .262), "Right": (0, .062, .262), "Back": (-.066, 0, .258)}


def build_jester():
    m = Mesh("SM_Hat_Jester", ["Tint", "White", "Gold"], seed=37)
    dome(m, .158, BASE_Z - .012, .128, "Tint", n=16, steps=4)
    m.bm.normal_update()
    for f in m.bm.faces:                                                                     # half and half
        if f.calc_center_median().y > 0:
            f.material_index = m.slots.index("White")
    # a collar of points over the brow
    n = 20
    dag = lambda hi, lo: (lambda i, a: hi if i % 2 else lo)
    lo = add_ring(m, ring_pts(n, 0, 0, rfn=dag(.168, .192), zfn=dag(.200, .172)))
    mid = add_ring(m, ring_pts(n, 0, 0, rfn=dag(.172, .192), zfn=dag(.212, .184)))
    hi = add_ring(m, ring_pts(n, .154, .226))
    under = add_ring(m, ring_pts(n, .130, .200))
    bridge(m, under, lo, "Gold")
    bridge(m, lo, mid, "Gold")
    bridge(m, mid, hi, "Gold")
    bridge(m, hi, under, "Gold")
    return [m.finish()]


def bell(m, at):
    x, y, z = at
    blob(m, at, (.029, .029, .027), "Gold", subdiv=2)
    bar(m, (x, y, z - .020), (.010, .044, .016), "Dark")


def build_point_left():
    m = Mesh("SM_HatPart_Jester_Left", ["Tint", "Gold", "Dark"], seed=38)
    snake(m, [(0, .02, -.025), (0, -.022, .050), (0, -.080, .098), (0, -.142, .098), (0, -.186, .052), (0, -.204, .002)],
          [.082, .074, .060, .044, .028, .012], ["Tint"] * 5, n=8)
    bell(m, (0, -.208, -.020))
    return [m.finish()]


def build_point_right():
    m = Mesh("SM_HatPart_Jester_Right", ["White", "Dark"], seed=39)
    snake(m, [(0, -.02, -.025), (0, .014, .070), (.004, .052, .140), (.010, .108, .176), (.016, .160, .154), (.020, .186, .108)],
          [.082, .072, .058, .043, .028, .012], ["White"] * 5, n=8)
    mark(m)
    s = .026
    chamfer_box(m, (0, 0, 0), (2 * s, 2 * s, 2 * s), .006, "White")
    pips = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 5: [(-1, -1), (0, 0), (1, 1), (1, -1), (-1, 1)],
            6: [(-1, -1), (1, 1), (1, -1), (-1, 1), (0, 1), (0, -1)]}
    for number, face in ((5, pose()), (3, pose(rz=90)), (6, pose(rz=180)), (2, pose(rz=-90)), (1, pose(ry=90))):
        for u, v in pips[number]:
            q = [face @ Vector((s + .0012, u * .013 + .0052 * a, v * .013 + .0052 * b)) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            m.one_sided(q, "Dark", face @ Vector((1, 0, 0)))
    move(m, pose((.022, .192, .082), rx=14, ry=8, rz=-20))
    return [m.finish()]


def build_point_back():
    m = Mesh("SM_HatPart_Jester_Back", ["Tint", "White", "Gold", "Dark"], seed=40)
    snake(m, [(.02, 0, -.025), (-.018, .004, .046), (-.050, .008, .072), (-.082, .012, .084), (-.112, .016, .078), (-.140, .020, .058),
              (-.166, .022, .010), (-.172, .022, -.030)],
          [.080, .072, .064, .055, .046, .038, .024, .012], ["Tint", "White", "Tint", "White", "Tint", "White", "Tint"], n=8)
    bell(m, (-.174, .022, -.052))
    return [m.finish()]


# ---------------------------------------------------------------- the propeller hat again, in two pieces

PROP_AT = (0, 0, BASE_Z + .16)


def build_propeller_body():
    m = Mesh("SM_Hat_PropellerBody", ["Tint", "Cream", "Blade", "Stalk"], seed=8)
    dome(m, 0.155, BASE_Z - 0.025, 0.125, "Tint", n=16, steps=4)
    lathe(m, [(0.158, BASE_Z - 0.03, "Cream"), (0.16, BASE_Z - 0.005, "Cream")], n=16)
    m.bm.normal_update()
    for f in m.bm.faces:
        c = f.calc_center_median()
        if c.z > BASE_Z and f.material_index == m.slots.index("Tint"):
            if int(((math.atan2(c.y, c.x) + 2 * math.pi) % (2 * math.pi)) / (math.pi / 2)) % 2:
                f.material_index = m.slots.index("Cream")
    tube(m, [(0, 0, BASE_Z + 0.09), (0, 0, BASE_Z + 0.155)], [0.012, 0.01], "Stalk", n=6)
    return [m.finish()]


def build_propeller_blades():
    m = Mesh("SM_HatPart_Propeller_Blades", ["Blade", "Stalk"], seed=8)
    blob(m, (0, 0, 0), (0.018, 0.018, 0.014), "Stalk", subdiv=1)
    for s in (1, -1):
        blob(m, (s * 0.085, 0, 0.002), (0.08, 0.026, 0.007), "Blade", rot_y=s * 8, subdiv=1)
    return [m.finish()]


# ---------------------------------------------------------------- lists

SLOTS = {
    "Tint": TINT, "Fur": mi("PropWhite"), "Stripe": mi("PropRust"), "Cream": mi("Cream"), "Fish": mi("Silver"), "Nose": mi("Frosting"),
    "Ink": mi("PropBlack"), "Dark": mi("BombIron"), "Inner": mi("Frosting"), "Carrot": mi("PropOrange"), "Leaf": mi("PropGreen"),
    "Horn": mi("CandyRed"), "Metal": mi("Silver"), "Wire": mi("Silver"), "Tape": mi("PropWhite"), "Gold": mi("Gold"), "Hull": mi("Silver"),
    "Glass": mi("IceSheet"), "White": mi("PropWhite"), "Red": mi("CandyRed"), "Yellow": mi("Sun"), "Skin": mi("Cream"), "Trim": mi("Sun"),
    "Hat": mi("Sun"), "Blade": mi("CandyRed"), "Stalk": mi("Sun"),
}
GINGER, GREEN = {"Fur": mi("PropOrange")}, {"Skin": mi("PropGreen")}


def asset(name, build, names, **over):
    return Asset(name, build, {n: over.get(n, SLOTS[n]) for n in names.split()})


# order here = order in the customise menu; the parts are skipped there. The propeller body is not a new entry (see NAMES)
ASSETS = [
    asset("SM_Hat_SleepyCat", build_cat, "Tint Fur Stripe Cream Fish", **GINGER),
    asset("SM_Hat_BunnyEars", build_bunny, "Tint Fur Carrot Leaf"),
    asset("SM_Hat_Halo", build_halo, "Tint Horn Metal"),
    asset("SM_Hat_Ufo", build_ufo, "Hull Tint Glass Dark White Red"),
    asset("SM_Hat_JackInBox", build_box, "Tint Trim Dark Metal Red White"),
    asset("SM_Hat_Fez", build_fez, "Tint Gold"),
    asset("SM_Hat_Jester", build_jester, "Tint White Gold"),
    asset("SM_Hat_PropellerBody", build_propeller_body, "Tint Cream Blade Stalk"),
    asset("SM_HatPart_SleepyCat_Head", build_cat_head, "Fur Stripe Cream Nose Ink", **GINGER),
    asset("SM_HatPart_SleepyCat_Tail", build_cat_tail, "Fur Stripe Cream", **GINGER),
    asset("SM_HatPart_BunnyEars_Up", build_ear_up, "Fur Inner"),
    asset("SM_HatPart_BunnyEars_Bent", build_ear_bent, "Fur Inner"),
    asset("SM_HatPart_Halo_Ring", build_halo_ring, "Gold Wire Tape"),
    asset("SM_HatPart_Ufo_Lights", build_ufo_lights, "Dark Yellow Red"),
    asset("SM_HatPart_Ufo_Alien", build_alien, "Skin Ink Yellow", **GREEN),
    asset("SM_HatPart_JackInBox_Lid", build_box_lid, "Tint Trim"),
    asset("SM_HatPart_JackInBox_Jack", build_jack, "Skin Ink Red Hat Metal White"),
    asset("SM_HatPart_Fez_Tassel", build_tassel, "Gold"),
    asset("SM_HatPart_Jester_Left", build_point_left, "Tint Gold Dark"),
    asset("SM_HatPart_Jester_Right", build_point_right, "White Dark"),
    asset("SM_HatPart_Jester_Back", build_point_back, "Tint White Gold Dark"),
    asset("SM_HatPart_Propeller_Blades", build_propeller_blades, "Blade Stalk"),
]

NAMES = {
    "SM_Hat_SleepyCat": "SLEEPY CAT", "SM_Hat_BunnyEars": "BUNNY EARS", "SM_Hat_Halo": "HALO", "SM_Hat_Ufo": "UFO",
    "SM_Hat_JackInBox": "JACK-IN-BOX", "SM_Hat_Fez": "FEZ", "SM_Hat_Jester": "JESTER",
    "SM_Hat_PropellerBody": "PROPELLER",       # swaps the mesh of the propeller hat already in the menu; never append it
}

MOTION = {
    "SM_HatPart_SleepyCat_Head": dict(kind="POP", axis=(0, 1, 0), amount=-30, speed=1),
    "SM_HatPart_SleepyCat_Tail": dict(kind="SWAY", axis=(0, 0, 0), amount=14, speed=45),
    "SM_HatPart_BunnyEars_Up": dict(kind="SWAY", axis=(0, 0, 0), amount=20, speed=80),
    "SM_HatPart_BunnyEars_Bent": dict(kind="SWAY", axis=(0, 0, 0), amount=16, speed=55),
    "SM_HatPart_Halo_Ring": dict(kind="BOB", axis=(0, 0, 1), amount=.012, speed=.6),
    "SM_HatPart_Ufo_Lights": dict(kind="SPIN", axis=UFO_UP, amount=0, speed=70),
    "SM_HatPart_Ufo_Alien": dict(kind="SWAY", axis=(0, 0, 0), amount=9, speed=70),
    "SM_HatPart_JackInBox_Lid": dict(kind="POP", axis=BOX_Y, amount=-68, speed=1),
    "SM_HatPart_JackInBox_Jack": dict(kind="POP", axis=BOX_UP, amount=.10, speed=1, slide=True),
    "SM_HatPart_Fez_Tassel": dict(kind="SWAY", axis=(0, 0, 0), amount=17, speed=40),
    "SM_HatPart_Jester_Left": dict(kind="SWAY", axis=(0, 0, 0), amount=12, speed=60),
    "SM_HatPart_Jester_Right": dict(kind="SWAY", axis=(0, 0, 0), amount=12, speed=75),
    "SM_HatPart_Jester_Back": dict(kind="SWAY", axis=(0, 0, 0), amount=12, speed=50),
    "SM_HatPart_Propeller_Blades": dict(kind="SPIN", axis=(0, 0, 1), amount=0, speed=240),
}


def turn(part):
    """The preview's rotation at --phase 1, taken from MOTION: the far end of a swing, or 40 degrees of a spin. Slides show no turn."""
    d = MOTION[part]
    if d["kind"] == "SWAY":
        return (d["amount"] * .7, d["amount"] * .7, 0)
    if d["kind"] == "BOB" or d.get("slide"):
        return (0, 0, 0)
    q = Quaternion(Vector(d["axis"]), math.radians(40 if d["kind"] == "SPIN" else d["amount"]))
    return tuple(math.degrees(v) for v in q.to_euler())


PARTS = {hat: [(p, at, turn(p)) for p, at in parts] for hat, parts in {
    "SM_Hat_SleepyCat": [("SM_HatPart_SleepyCat_Head", CAT_NECK), ("SM_HatPart_SleepyCat_Tail", CAT_TAIL)],
    "SM_Hat_BunnyEars": [("SM_HatPart_BunnyEars_Up", EAR_L), ("SM_HatPart_BunnyEars_Bent", EAR_R)],
    "SM_Hat_Halo": [("SM_HatPart_Halo_Ring", HALO)],
    "SM_Hat_Ufo": [("SM_HatPart_Ufo_Lights", UFO_AT), ("SM_HatPart_Ufo_Alien", ALIEN)],
    "SM_Hat_JackInBox": [("SM_HatPart_JackInBox_Lid", LID_AT), ("SM_HatPart_JackInBox_Jack", JACK_AT)],
    "SM_Hat_Fez": [("SM_HatPart_Fez_Tassel", TASSEL)],
    "SM_Hat_Jester": [("SM_HatPart_Jester_%s" % k, at) for k, at in POINTS.items()],
    "SM_Hat_PropellerBody": [("SM_HatPart_Propeller_Blades", PROP_AT)],
}.items()}
