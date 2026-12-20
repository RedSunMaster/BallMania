"""Arena pack: sports arena dressing, winner podiums and play-space markers (general purpose).

Used for the winner podium after every minigame, stadium-themed games, free-play showdowns, arena rims and the
spawn / goal dressing of new minigames. Clean gameplay geometry: calm floor tones, one hazard colour (PropOrange)
kept for warnings, everything low and bevelled so balls deflect cleanly. Front faces +X (the arena side of rims).

  * SM_Arena_Podium_Set     2.1 x 6.1 x 1.5  1-2-3 winners podium, blocks along Y: 1st in the middle (1.5 m),
                                             2nd at -Y (1.1 m, the viewer's left), 3rd at +Y (0.8 m). Raised
                                             numerals on the +X faces. Origin at the foot of the 1st block's centre.
                                             Collision: 3 hulls (one per block).
  * SM_Arena_Bleachers      3.9 x 4.0 x 3.0  4-row bleacher section along Y, 5 seats a row facing +X, rails at the
                                             ends. Origin at the middle of the front foot (the rows go back to -X).
                                             Collision: 4 hulls (one per tier, solid to the ground).
  * SM_Arena_Scoreboard     0.8 x 6.2 x 6.4  board on two legs, glowing 7-segment "00 - 00" on a black panel facing
                                             +X in a blue bezel; ribs and a blue service hatch on the back. Origin at
                                             the centre of the foot. Collision: 3 hulls (legs, board; open under it).
  * SM_Arena_Cone           0.5 x 0.5 x 0.75 traffic cone, white band, black square base. Origin at the foot.
                                             Collision: 1 hull.
  * SM_Arena_Rim_Straight   0.6 x 4.0 x 0.7  4 m padded rim along Y: white plinth, two blue cushions, white cap
                                             rail. Origin at the middle of the inner (+X) face, ground level; the
                                             rim runs back to x = -0.6 and ends flush at y = +-2 so runs tile.
                                             Collision: box.
  * SM_Arena_Rim_Curve      1.2 x 6.6 x 0.7  the same rim on 45 degrees of a ring with an 8 m inner radius.
                                             Origin at the RING CENTRE; the arc runs from 157.5 to 202.5 degrees
                                             (centred on -X), inner face towards the centre, so a straight at
                                             (-8, 0, 0) unrotated sits on its middle. 8 copies at 45 degree steps
                                             make a ring. Collision: 3 hulls.
  * SM_Arena_Rim_End        0.7 x 0.7 x 0.7  rounded end cap for a rim run: a quarter turn from the inner face to the
                                             back. Origin at the joint on the inner face; it extends to +Y (rotate
                                             180 degrees about Z for the other end). Collision: 1 hull.
  * SM_Arena_StartGate      1.0 x 8.2 x 4.7  start gate: two striped pillars with black bar slots, a beam with a red
                                             banner and chequered strip on both faces, three start-light pods on top. Origin at
                                             the centre of the foot. Collision: 3 hulls (pillars, beam).
  * SM_Arena_StartGate_Bar  0.2 x 6.7 x 0.2  the drop bar, red and white. Origin at its centre. Rest it at
                                             (0, 0, 0.45) in the gate's space (closed) and raise it to z = 3.0 (open)
                                             along the slots. Collision: box.
  * SM_Arena_Goal           2.1 x 5.2 x 2.4  football-style goal: white posts and crossbar on the goal line, a
                                             frame and a lattice net back to x = -2. Origin at the middle of the
                                             goal line, ground level; the mouth faces +X. Collision: 4 hulls (two
                                             sides, back, roof), the mouth is open.
  * SM_Arena_Target         0.9 x 1.8 x 2.3  bullseye board (stepped rings) facing +X, tilted back, on a wooden
                                             A-frame with block feet. Origin at the foot. Collision: box.
  * SM_Arena_FloorPad       4.0 x 4.0 x 0.03 team pad with a painted circle and corner ticks (spawn or zone).
                                             A thin bevelled mat (PAD_T = 2.5 cm, paint 6 mm proud), lying ON the
                                             floor: origin at the centre of the foot. No collision (balls roll on the
                                             floor and sink 3 cm into it, unnoticed).
  * SM_Arena_Barrier        0.6 x 2.2 x 1.05 water-filled barrier along Y, red with a white band, end lugs and
                                             two forklift slots through the foot (too low for a ball).
                                             Origin at the foot. Collision: box.
  * SM_Arena_CornerFlag     0.6 x 0.15 x 1.6 corner flag on a springy pole, the flag flying to +X. Origin at the
                                             foot of the pole. No collision.
  * SM_Arena_Trophy         0.7 x 1.0 x 1.4  big gold cup with handles on a black plinth, plate on the +X face.
                                             Origin at the foot. Collision: 2 hulls (plinth, cup).
  * SM_Arena_Ramp_Small     2.0 x 2.0 x 0.6  kicker ramp rising 0.6 m over 2 m along +X, curved deck with orange
                                             edge stripes and chevrons. Origin at the middle of the low (foot) edge.
                                             Collision: 3 hulls.
  * SM_Arena_Spotlight      1.3 x 2.1 x 12   floodlight tower, four lamp heads facing +X tilted down. Origin at the
                                             foot. Collision: box (plinth and mast).
"""
import math
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from dock import loft, beam
from magma import hull, blob
from graveyard import limb

# TUNE
PODIUM_BLOCK_W = 2.0                 # each podium block along Y, m
PODIUM_DEPTH = 2.0                   # podium depth along X, m
PODIUM_H = {1: 1.5, 2: 1.1, 3: 0.8}  # block heights
RIM_D = 0.6                          # rim depth (inner face to back)
RIM_H = 0.7                          # rim height
RIM_LEN = 4.0                        # straight rim length (grid)
RING_R = 8.0                         # inner radius of the curved rim
CUSHION_GAP = 0.025                  # half gap between rim cushions
RAMP_LEN, RAMP_RISE, RAMP_W = 2.0, 0.6, 2.0
RAMP_LIP = 0.05                      # deck height at the foot edge (a ball rolls over it)
GATE_HALF = 3.7                      # start gate pillar centres at y = +-GATE_HALF
GATE_H = 4.0
GOAL_HW, GOAL_H, GOAL_D = 2.5, 2.3, 2.0
NET_STEP = 0.36                      # spacing of the goal net lattice
SPOT_H = 12.0
PAD_T = 0.025                        # floor pad thickness (no collision, so keep it thin: a ball sinks this much)
BARRIER_SLOT = (0.36, 0.17)          # forklift slot width and height in the barrier foot

NO_COLLISION = ["SM_Arena_FloorPad", "SM_Arena_CornerFlag"]


# ---- helpers -------------------------------------------------------------------------------------------------------
def _mark(m):
    return set(m.bm.verts)


def _place(m, mark, centre=(0, 0, 0), rz=0.0, ry=0.0, rx=0.0, pivot=(0, 0, 0)):
    """Rotate (degrees, X then Y then Z) about `pivot` and move by `centre` every vertex added since `mark`."""
    R = (Matrix.Rotation(math.radians(rz), 3, "Z") @ Matrix.Rotation(math.radians(ry), 3, "Y")
         @ Matrix.Rotation(math.radians(rx), 3, "X"))
    c, p = Vector(centre), Vector(pivot)
    for v in [v for v in m.bm.verts if v not in mark]:
        v.co = R @ (v.co - p) + p + c


def rbox(m, centre, size, slot, rz=0.0, ry=0.0, rx=0.0, chamfer=0.0, jitter=0.0, top_slot=None, side_slot=None):
    """Box (chamfered if chamfer > 0) rotated about its centre."""
    mark = _mark(m)
    if chamfer > 0:
        chamfer_box(m, (0, 0, 0), size, chamfer, slot, side_slot=side_slot, top_slot=top_slot, jitter=jitter)
    else:
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        j = lambda: m.rnd.uniform(-jitter, jitter) if jitter else 0.0
        v = [m.bm.verts.new((sx * hx + j(), sy * hy + j(), sz * hz + j()))
             for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        for k, f in enumerate(((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))):
            m.face([v[i] for i in f], (top_slot or slot) if k == 1 else (side_slot or slot) if k > 1 else slot)
    _place(m, mark, centre, rz, ry, rx)


def bar(m, a, b, w, h, slot, up=(0, 0, 1)):
    """Square-section bar from a to b (w across, h along `up`)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    xd = d.normalized()
    up = Vector(up)
    if abs(up.normalized().dot(xd)) > 0.99:          # vertical bar with the default up: pick a side axis
        up = Vector((1, 0, 0))
    yd = up.cross(xd).normalized()
    zd = xd.cross(yd)
    c = (a + b) / 2
    hx, hy, hz = d.length / 2, w / 2, h / 2
    v = [m.bm.verts.new(c + xd * (sx * hx) + yd * (sy * hy) + zd * (sz * hz))
         for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        m.face([v[i] for i in f], slot)


def sheet(m, outline, axis_a, axis_b, normal, origin, thick, slot, edge_slot=None):
    """Extrude a 2D outline (in the plane of axis_a, axis_b) `thick` along `normal`, centred on origin."""
    A, B, N, O = Vector(axis_a), Vector(axis_b), Vector(normal), Vector(origin)
    rings = [add_ring(m, [O + A * u + B * v + N * s for u, v in outline]) for s in (-thick / 2, thick / 2)]
    cap(m, rings[0], slot, up=False, fill=True)
    bridge(m, rings[0], rings[1], edge_slot or slot)
    cap(m, rings[1], slot, fill=True)


def rrect(hx, hy, r, z, seg=2, cx=0.0, cy=0.0, rnd=None, jit=0.0):
    """Rounded rectangle ring (4 * (seg + 1) points, counter-clockwise)."""
    r = min(r, hx - 0.001, hy - 0.001)
    out = []
    for qx, qy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90.0 * i / seg)
            jx = rnd.uniform(-jit, jit) if rnd and jit else 0.0
            jy = rnd.uniform(-jit, jit) if rnd and jit else 0.0
            out.append((cx + qx + r * math.cos(a) + jx, cy + qy + r * math.sin(a) + jy, z))
    return out


def stack(m, rings, slots, top_slot=None, bot_slot=None):
    """Loft equal-length rings bottom up; slots[i] is the band from ring i to i + 1."""
    loops = [add_ring(m, r) for r in rings]
    cap(m, loops[0], bot_slot or slots[0], up=False)
    for i in range(len(loops) - 1):
        bridge(m, loops[i], loops[i + 1], slots[i])
    cap(m, loops[-1], top_slot or slots[-1])
    return loops


def sweep(m, profile, frames, slot, cap_slot=None, edge_slots=None):
    """Sweep a closed (d, z) profile along frames [(P, o)]: vertex = P + o * d + z up. edge_slots[i] overrides the
    band made by profile edge i -> i + 1."""
    rings = [add_ring(m, [Vector(P) + Vector(o) * d + Vector((0, 0, z)) for d, z in profile]) for P, o in frames]
    n = len(profile)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face((a[i], a[j], b[j], b[i]), (edge_slots or {}).get(i, slot))
    cap(m, rings[0], cap_slot or slot, fill=True)
    cap(m, rings[-1], cap_slot or slot, up=False, fill=True)
    return rings


def disc_x(m, y, z, r, x0, x1, slot, n=16, ch=0.03, rot=0.0):
    """Round plate facing +X (centre (y, z)), from x0 back to x1 front, front edge chamfered."""
    def ring(x, rr):
        return [(x, y + rr * math.cos(math.radians(rot + 360.0 * i / n)), z + rr * math.sin(math.radians(rot + 360.0 * i / n)))
                for i in range(n)]
    loops = [add_ring(m, ring(x0, r)), add_ring(m, ring(x1 - ch, r)), add_ring(m, ring(x1, r - ch))]
    cap(m, loops[0], slot, up=False)
    bridge(m, loops[0], loops[1], slot)
    bridge(m, loops[1], loops[2], slot)
    cap(m, loops[2], slot)


def annulus(m, r0, r1, z0, z1, slot, n=32, cx=0.0, cy=0.0):
    """Flat ring (washer) between radii r0 < r1."""
    def ring(r, z):
        return add_ring(m, [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z)
                            for i in range(n)])
    ib, ob, it, ot = ring(r0, z0), ring(r1, z0), ring(r0, z1), ring(r1, z1)
    bridge(m, ib, it, slot)
    bridge(m, ob, ot, slot)
    bridge(m, it, ot, slot)
    bridge(m, ib, ob, slot)


# numerals in a 0.6 x 1.0 box (u right, v up), counter-clockwise
DIGITS = {
    1: [(0.08, 0.0), (0.55, 0.0), (0.55, 0.19), (0.41, 0.19), (0.41, 1.0), (0.24, 1.0), (0.04, 0.83), (0.12, 0.7),
        (0.23, 0.78), (0.23, 0.19), (0.08, 0.19)],
    2: [(0.0, 0.0), (0.6, 0.0), (0.6, 0.2), (0.21, 0.2), (0.21, 0.4), (0.52, 0.4), (0.6, 0.48), (0.6, 0.92),
        (0.52, 1.0), (0.0, 1.0), (0.0, 0.8), (0.39, 0.8), (0.39, 0.6), (0.08, 0.6), (0.0, 0.52)],
    3: [(0.0, 0.0), (0.52, 0.0), (0.6, 0.08), (0.6, 0.92), (0.52, 1.0), (0.0, 1.0), (0.0, 0.8), (0.39, 0.8),
        (0.39, 0.6), (0.1, 0.6), (0.1, 0.41), (0.39, 0.41), (0.39, 0.2), (0.0, 0.2)],
}


def numeral(m, d, x, yc, zc, height, thick, slot):
    """Raised numeral on a +X face: centred on (yc, zc), back face sunk 1 cm into the surface at x."""
    s = height
    pts = [(yc + (u - 0.3) * s, zc + (v - 0.5) * s) for u, v in DIGITS[d]]
    sheet(m, pts, (0, 1, 0), (0, 0, 1), (1, 0, 0), (x + thick / 2 - 0.01, 0, 0), thick, slot)


SEGS = {0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg",
        9: "abcdfg"}


def seven_seg(m, d, x, yc, zc, h, slot, t=0.1, depth=0.05):
    """7-segment digit facing +X (height h, width 0.55 h), segments as chamfer-free boxes on the panel at x."""
    w = 0.55 * h
    hw, hh = w / 2, h / 2
    g = 0.03                                    # small gap between segments, so each reads as a lamp bar
    pos = {"a": (0, hh - t / 2, w - 2 * t - 2 * g, t), "d": (0, -hh + t / 2, w - 2 * t - 2 * g, t),
           "g": (0, 0, w - 2 * t - 2 * g, t),
           "b": (hw - t / 2, hh / 2, t, hh - 2 * g), "c": (hw - t / 2, -hh / 2, t, hh - 2 * g),
           "f": (-hw + t / 2, hh / 2, t, hh - 2 * g), "e": (-hw + t / 2, -hh / 2, t, hh - 2 * g)}
    for s in SEGS[d]:
        dy, dz, sy, sz = pos[s]
        rbox(m, (x + depth / 2 - 0.01, yc + dy, zc + dz), (depth, sy, sz), slot)


def box_pts(lo, hi):
    return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]


# ---- podium --------------------------------------------------------------------------------------------------------
def build_podium():
    m = Mesh("SM_Arena_Podium_Set", ["Block", "First", "Second", "Third", "Number"], seed=3)
    hx, hy = PODIUM_DEPTH / 2, PODIUM_BLOCK_W / 2 - 0.02
    cols = []
    for place, y, slot in ((1, 0.0, "First"), (2, -PODIUM_BLOCK_W, "Second"), (3, PODIUM_BLOCK_W, "Third")):
        h = PODIUM_H[place]
        band = 0.16
        rings = [rrect(hx + 0.04, hy + 0.04, 0.14, 0.0, cx=0, cy=y, rnd=m.rnd, jit=0.008),
                 rrect(hx + 0.04, hy + 0.04, 0.14, 0.1, cx=0, cy=y),                         # kick strip
                 rrect(hx, hy, 0.12, 0.13, cx=0, cy=y),
                 rrect(hx - 0.03, hy - 0.03, 0.12, h - band, cx=0, cy=y, rnd=m.rnd, jit=0.008),
                 rrect(hx - 0.01, hy - 0.01, 0.12, h - band + 0.02, cx=0, cy=y),               # top lip
                 rrect(hx - 0.01, hy - 0.01, 0.12, h - 0.05, cx=0, cy=y),
                 rrect(hx - 0.07, hy - 0.07, 0.08, h, cx=0, cy=y, rnd=m.rnd, jit=0.01)]
        stack(m, rings, [slot, slot, "Block", slot, slot, slot], top_slot=slot)
        nh = min(0.78, (h - band - 0.13) * 0.86)
        zc = 0.13 + (h - band - 0.13) / 2
        x_face = hx - 0.03 * (zc / h)
        numeral(m, place, x_face, y, zc, nh, 0.09, "Number")
        cols.append(box_pts((-hx + 0.03, y - hy + 0.03, 0.0), (hx - 0.03, y + hy - 0.03, h - 0.02)))
    return [m.finish(triangulate=True)] + collision_hulls("SM_Arena_Podium_Set", cols)


# ---- bleachers -----------------------------------------------------------------------------------------------------
def build_bleachers():
    m = Mesh("SM_Arena_Bleachers", ["Seat", "Frame", "Step"], seed=5)
    rows, depth, rise, z0, hw = 4, 0.95, 0.5, 0.35, 2.0
    prof = [(0.0, 0.0)]
    for i in range(rows):
        prof += [(-i * depth, z0 + i * rise), (-(i + 1) * depth, z0 + i * rise)]
    prof += [(-rows * depth, 0.0)]
    prof = ccw_xz(prof)
    old = set(m.bm.faces)
    sheet(m, prof, (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, 0, 0), 2 * hw - 0.1, "Frame", edge_slot="Step")
    m.bm.normal_update()
    for f in m.bm.faces:
        if f not in old and abs(f.calc_center_median().x + rows * depth) < 0.01:
            f.material_index = m.slots.index("Frame")          # the back is cladding, not a step
    for y in (-1.2, 0.0, 1.2):                                  # back ribs
        rbox(m, (-rows * depth - 0.04, y, (z0 + (rows - 1) * rise) / 2), (0.1, 0.16, z0 + (rows - 1) * rise), "Frame")
    # front kick strip and end plates (a slightly bigger stepped outline, inset front) in the frame colour
    for side in (-1, 1):
        plate = [(x + (0.04 if x == 0 else -0.04 if x == -rows * depth else 0.0), z + (0.06 if z > 0 else 0)) for x, z in prof]
        sheet(m, ccw_xz(plate), (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, side * (hw - 0.04), 0), 0.08, "Frame")
    # seats: an L profile (pan and back) on a pedestal
    seat = [(-0.5, 0.34), (0.0, 0.36), (0.03, 0.44), (-0.34, 0.46), (-0.42, 0.86), (-0.54, 0.87), (-0.54, 0.4)]
    n = 5
    pitch = (2 * hw - 0.3) / n
    for i in range(rows):
        xf, zf = -i * depth - 0.18, z0 + i * rise
        for k in range(n):
            y = -hw + 0.15 + pitch * (k + 0.5)
            sheet(m, [(xf + x, zf + z) for x, z in seat], (1, 0, 0), (0, 0, 1), (0, 1, 0), (0, y, 0), pitch - 0.1,
                  "Seat")
            rbox(m, (xf - 0.25, y, zf + 0.18), (0.2, 0.22, 0.36), "Frame")
    # end rails: posts and a sloped hand rail
    for side in (-1, 1):
        y = side * (hw - 0.04)
        pts = []
        for i in range(rows):
            x = -i * depth - depth * 0.5
            zf = z0 + i * rise
            beam(m, (x, y, zf), (x, y, zf + 0.95), 0.04, "Frame")
            pts.append((x, y, zf + 0.95))
        beam(m, (pts[0][0] + 0.4, y, pts[0][2] - 0.2), (pts[-1][0] - 0.35, y, pts[-1][2] + 0.17), 0.05, "Frame")
    # back rail
    xb = -rows * depth + 0.08
    ztop = z0 + (rows - 1) * rise
    for y in (-hw + 0.1, 0.0, hw - 0.1):
        beam(m, (xb, y, ztop), (xb, y, ztop + 1.0), 0.04, "Frame")
    beam(m, (xb, -hw + 0.06, ztop + 1.0), (xb, hw - 0.06, ztop + 1.0), 0.05, "Frame")
    hulls = []
    for i in range(rows):
        hulls.append(box_pts((-(i + 1) * depth + 0.02, -hw + 0.02, 0.0), (-i * depth - 0.02, hw - 0.02, z0 + i * rise + 0.4)))
    return [m.finish(triangulate=True)] + collision_hulls("SM_Arena_Bleachers", hulls)


def ccw_xz(pts):
    area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if area > 0 else pts[::-1]


# ---- scoreboard ----------------------------------------------------------------------------------------------------
def build_scoreboard():
    m = Mesh("SM_Arena_Scoreboard", ["Frame", "Panel", "Digits", "Trim"], seed=7)
    zb0, zb1, hw = 2.8, 6.1, 3.1
    for y in (-2.0, 2.0):
        stack(m, [rrect(0.32, 0.32, 0.06, 0.0, cx=0, cy=y, seg=1), rrect(0.3, 0.3, 0.06, 0.25, cx=0, cy=y, seg=1),
                  rrect(0.2, 0.2, 0.05, 0.32, cx=0, cy=y, seg=1), rrect(0.15, 0.15, 0.04, zb0 + 0.2, cx=0, cy=y, seg=1)],
              ["Frame"] * 3)
        bar(m, (-0.1, y, 1.4), (-0.25, y * 0.25, zb0 + 0.05), 0.12, 0.12, "Frame", up=(1, 0, 0))
    # board body and bezel
    rbox(m, (-0.08, 0, (zb0 + zb1) / 2), (0.5, 2 * hw, zb1 - zb0), "Frame", chamfer=0.08)
    t = 0.24
    for lo, hi in (((0.12, -hw, zb1 - t), (0.32, hw, zb1)), ((0.12, -hw, zb0), (0.32, hw, zb0 + t)),
                   ((0.12, -hw, zb0 + t), (0.32, -hw + t, zb1 - t)), ((0.12, hw - t, zb0 + t), (0.32, hw, zb1 - t))):
        c = [(a + b) / 2 for a, b in zip(lo, hi)]
        rbox(m, c, [b - a for a, b in zip(lo, hi)], "Trim", chamfer=0.04)
    rbox(m, (0.15, 0, (zb0 + zb1) / 2), (0.06, 2 * (hw - t) + 0.02, zb1 - zb0 - 2 * t + 0.02), "Panel")
    # header cap
    rbox(m, (-0.08, 0, zb1 + 0.12), (0.62, 2 * hw - 0.6, 0.26), "Trim", chamfer=0.07)
    # back: a service hatch, stiffener ribs and a trim band, so the board isn't a blank slab from behind
    xb = -0.33
    for z in (zb0 + 0.5, zb1 - 0.5):
        rbox(m, (xb - 0.04, 0, z), (0.1, 2 * hw - 0.5, 0.14), "Frame", chamfer=0.03)
    for y in (-2.0, 2.0):
        rbox(m, (xb - 0.05, y, (zb0 + zb1) / 2), (0.12, 0.16, zb1 - zb0 - 0.3), "Frame", chamfer=0.03)
    rbox(m, (xb - 0.03, 0, (zb0 + zb1) / 2), (0.08, 1.6, 1.2), "Trim", chamfer=0.04)              # service hatch
    rbox(m, (xb - 0.11, 0.55, (zb0 + zb1) / 2), (0.06, 0.1, 0.3), "Frame", chamfer=0.015)          # hatch handle
    # digits: 00 - 00 and a strip of lamps above
    x = 0.18
    zc = (zb0 + zb1) / 2 - 0.15
    for y in (-2.0, -1.0, 1.0, 2.0):
        seven_seg(m, 0, x, y, zc, 1.5, "Digits", t=0.22)
    rbox(m, (x + 0.015, 0, zc), (0.05, 0.4, 0.14), "Digits")
    for k in range(7):
        rbox(m, (x + 0.015, -2.1 + 0.7 * k, zb1 - t - 0.25), (0.05, 0.3, 0.12), "Digits")
    hulls = [box_pts((-0.28, y - 0.28, 0.0), (0.28, y + 0.28, zb0)) for y in (-2.0, 2.0)]
    hulls.append(box_pts((-0.3, -hw + 0.03, zb0), (0.3, hw - 0.03, zb1 + 0.2)))
    return [m.finish(triangulate=True)] + collision_hulls("SM_Arena_Scoreboard", hulls)


# ---- cone ----------------------------------------------------------------------------------------------------------
def build_cone():
    m = Mesh("SM_Arena_Cone", ["Cone", "Band", "Base"], seed=9)
    stack(m, [rrect(0.25, 0.25, 0.07, 0.0, seg=1), rrect(0.25, 0.25, 0.07, 0.035, seg=1),
              rrect(0.22, 0.22, 0.06, 0.06, seg=1)], ["Base", "Base"])
    r = lambda z: 0.2 - 0.155 * (z - 0.05) / 0.7
    loft(m, 8, [(0.2, 0.05, "Cone"), (r(0.3), 0.3, "Band"), (r(0.46), 0.46, "Cone"), (r(0.72), 0.72, "Cone"),
                (0.03, 0.75, "Cone")], turn=22.5)
    pts = [(0.24 * math.cos(math.radians(45 * i)), 0.24 * math.sin(math.radians(45 * i)), 0.0) for i in range(8)]
    pts += [(0.04 * math.cos(math.radians(90 * i)), 0.04 * math.sin(math.radians(90 * i)), 0.74) for i in range(4)]
    return [m.finish()] + collision_hulls("SM_Arena_Cone", [pts])


# ---- rim -----------------------------------------------------------------------------------------------------------
# profiles in (d, z): d = distance behind the inner face (to the back), counter-clockwise when d is "left"
PLINTH = [(-0.02, 0.0), (RIM_D, 0.0), (RIM_D, 0.12), (-0.02, 0.12)]
CUSHION = [(0.0, 0.1), (0.5, 0.1), (0.5, 0.6), (0.14, 0.6), (0.0, 0.46), (-0.04, 0.3), (0.0, 0.14)]
RAIL = [(0.1, 0.56), (RIM_D, 0.56), (RIM_D, 0.66), (RIM_D - 0.03, RIM_H), (0.16, RIM_H), (0.1, 0.65)]


def rim_frames_line(y0, y1, n=1):
    return [((0.0, y0 + (y1 - y0) * i / n, 0.0), (-1.0, 0.0, 0.0)) for i in range(n + 1)]


def rim_frames_arc(a0, a1, n, r=RING_R):
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        o = (math.cos(a), math.sin(a), 0.0)
        out.append(((r * o[0], r * o[1], 0.0), o))
    return out


def rim_body(m, cushion_frames, full_frames):
    sweep(m, PLINTH, full_frames, "Trim")
    sweep(m, RAIL, full_frames, "Trim")
    for fr in cushion_frames:
        sweep(m, CUSHION, fr, "Pad")


def build_rim_straight():
    m = Mesh("SM_Arena_Rim_Straight", ["Pad", "Trim"], seed=11)
    h = RIM_LEN / 2
    g = CUSHION_GAP
    rim_body(m, [rim_frames_line(-h + g, -g), rim_frames_line(g, h - g)], rim_frames_line(-h, h))
    return [m.finish()] + [collision_box("SM_Arena_Rim_Straight", (RIM_D - 0.02, RIM_LEN, RIM_H - 0.02),
                                         (-RIM_D / 2, 0.0, (RIM_H - 0.02) / 2))]


def build_rim_curve():
    m = Mesh("SM_Arena_Rim_Curve", ["Pad", "Trim"], seed=13)
    a0, a1 = 157.5, 202.5
    span = (a1 - a0) / 3
    gap = math.degrees(CUSHION_GAP / RING_R)
    cushions = [rim_frames_arc(a0 + span * k + gap, a0 + span * (k + 1) - gap, 3) for k in range(3)]
    rim_body(m, cushions, rim_frames_arc(a0, a1, 9))
    hulls = []
    for k in range(3):
        pts = []
        for P, o in rim_frames_arc(a0 + span * k, a0 + span * (k + 1), 3):
            for d in (0.01, RIM_D - 0.01):
                for z in (0.0, RIM_H - 0.02):
                    pts.append((P[0] + o[0] * d, P[1] + o[1] * d, z))
        hulls.append(pts)
    return [m.finish()] + collision_hulls("SM_Arena_Rim_Curve", hulls)


def build_rim_end():
    m = Mesh("SM_Arena_Rim_End", ["Pad", "Trim"], seed=17)
    ax = RIM_D + 0.02             # vertical axis just behind the back face
    frames = []
    n = 4
    for i in range(n + 1):
        t = math.radians(90.0 * i / n)
        u = (math.cos(t), math.sin(t), 0.0)          # from the axis towards the inner face, turning to +Y
        frames.append(((-ax + ax * u[0], ax * u[1], 0.0), (-u[0], -u[1], 0.0)))
    sweep(m, PLINTH, frames, "Trim")
    sweep(m, RAIL, frames, "Trim")
    g = math.radians(math.degrees(CUSHION_GAP / ax))
    cf = []
    for i in range(n + 1):
        t = g + (math.radians(90.0) - g) * i / n
        u = (math.cos(t), math.sin(t), 0.0)
        cf.append(((-ax + ax * u[0], ax * u[1], 0.0), (-u[0], -u[1], 0.0)))
    sweep(m, CUSHION, cf, "Pad")
    pts = []
    for i in range(n + 1):
        t = math.radians(90.0 * i / n)
        for rr in (ax - 0.01, 0.03):
            for z in (0.0, RIM_H - 0.02):
                pts.append((-ax + rr * math.cos(t), rr * math.sin(t), z))
    return [m.finish()] + collision_hulls("SM_Arena_Rim_End", [pts])


# ---- start gate ----------------------------------------------------------------------------------------------------
def build_start_gate():
    m = Mesh("SM_Arena_StartGate", ["Frame", "Bar", "Light", "Stripe", "Check"], seed=19)
    pw, pd = 0.55, 0.75
    zb0, zb1 = GATE_H - 0.85, GATE_H
    for side in (-1, 1):
        y = side * GATE_HALF
        rings = [rrect(pd / 2 + 0.08, pw / 2 + 0.08, 0.08, 0.0, cy=y, seg=1),
                 rrect(pd / 2 + 0.08, pw / 2 + 0.08, 0.08, 0.2, cy=y, seg=1),
                 rrect(pd / 2, pw / 2, 0.07, 0.26, cy=y, seg=1),
                 rrect(pd / 2, pw / 2, 0.07, 0.7, cy=y, seg=1),
                 rrect(pd / 2, pw / 2, 0.07, 0.95, cy=y, seg=1),
                 rrect(pd / 2, pw / 2, 0.07, 1.4, cy=y, seg=1),
                 rrect(pd / 2, pw / 2, 0.07, 1.65, cy=y, seg=1),
                 rrect(pd / 2 - 0.03, pw / 2 - 0.03, 0.07, zb0, cy=y, seg=1)]
        stack(m, rings, ["Frame", "Frame", "Frame", "Stripe", "Frame", "Stripe", "Frame"])
        # bar slot on the inner face (a dark channel the drop bar rides in)
        yi = y - side * (pw / 2)
        rbox(m, (0.0, yi, 1.75), (0.3, 0.08, 3.0), "Check", chamfer=0.02)
        # ball finial lamp on top of each pillar
    # beam with a red banner and a chequered strip
    rbox(m, (0.0, 0.0, (zb0 + zb1) / 2), (pd + 0.1, 2 * GATE_HALF + pw + 0.2, zb1 - zb0), "Frame", chamfer=0.08)
    n, sq = 22, (2 * GATE_HALF - 0.7) / 22
    y0 = -GATE_HALF + 0.35
    for side in (1, -1):                       # the same banner front and back (balls race through both ways)
        bx = side * (pd / 2 + 0.05 + 0.04)
        rbox(m, (bx, 0.0, (zb0 + zb1) / 2 + 0.12), (0.1, 2 * GATE_HALF - 0.7, 0.42), "Bar", chamfer=0.03)
        for r in range(2):                     # chequer: two rows of squares
            for k in range(n):
                slot = "Stripe" if (k + r) % 2 == 0 else "Check"
                rbox(m, (bx - side * 0.005, y0 + sq * (k + 0.5), zb0 + 0.09 + r * sq * 0.6), (0.09, sq, sq * 0.6), slot)
    # three start-light pods on top
    for y in (-0.9, 0.0, 0.9):
        loft(m, 8, [(0.32, zb1 - 0.02, "Frame"), (0.34, zb1 + 0.1, "Frame"), (0.34, zb1 + 0.55, "Frame"),
                    (0.26, zb1 + 0.64, "Frame")], centre=(0.0, y), turn=22.5)
        disc_x(m, y, zb1 + 0.33, 0.24, 0.2, 0.4, "Light", n=10, ch=0.05)
        rbox(m, (0.38, y, zb1 + 0.6), (0.24, 0.56, 0.05), "Frame", ry=-12)      # visor
    hulls = [box_pts((-pd / 2 - 0.05, s * GATE_HALF - pw / 2 - 0.05, 0.0), (pd / 2 + 0.05, s * GATE_HALF + pw / 2 + 0.05, zb0))
             for s in (-1, 1)]
    hulls.append(box_pts((-pd / 2, -GATE_HALF - pw / 2, zb0), (pd / 2 + 0.1, GATE_HALF + pw / 2, zb1)))
    return [m.finish(triangulate=True)] + collision_hulls("SM_Arena_StartGate", hulls)


def build_start_gate_bar():
    m = Mesh("SM_Arena_StartGate_Bar", ["Bar", "Stripe"], seed=23)
    L = 2 * GATE_HALF - 0.55 - 0.12
    n = 9
    seg = L / n
    for k in range(n):
        y = -L / 2 + seg * (k + 0.5)
        rbox(m, (0, y, 0), (0.18, seg - 0.005, 0.18), "Bar" if k % 2 == 0 else "Stripe", chamfer=0.035)
    return [m.finish()] + [collision_box("SM_Arena_StartGate_Bar", (0.17, L, 0.17), (0, 0, 0))]


# ---- goal ----------------------------------------------------------------------------------------------------------
def build_goal():
    m = Mesh("SM_Arena_Goal", ["Post", "Net"], seed=29)
    hw, h, d = GOAL_HW, GOAL_H, GOAL_D
    roof = 0.9                       # roof runs back to x = -roof, then the net slopes to the ground at x = -d
    p = 0.15
    # front posts and crossbar
    for s in (-1, 1):
        rbox(m, (0, s * hw, (h + p / 2) / 2), (p, p, h + p / 2), "Post", chamfer=0.035)
    rbox(m, (0, 0, h), (p, 2 * hw - p + 0.002, p), "Post", chamfer=0.035)
    # back frame
    t = 0.08
    for s in (-1, 1):
        y = s * hw
        bar(m, (0, y, h), (-roof, y, h), t, t, "Post")
        bar(m, (-roof, y, h), (-d + 0.03, y, 0.07), t, t, "Post", up=(0, 1, 0))
        bar(m, (0, y, 0.04), (-d, y, 0.04), t, t, "Post")
    bar(m, (-roof, -hw, h), (-roof, hw, h), t, t, "Post")
    bar(m, (-d, -hw, 0.04), (-d, hw, 0.04), t, t, "Post")
    # net lattice
    n_t = 0.035
    slope = lambda z: -d + (d - roof) * z / h            # x of the back net at height z
    ny = int(round(2 * hw / NET_STEP))
    for k in range(1, ny):
        y = -hw + k * NET_STEP
        bar(m, (-0.05, y, h), (-roof, y, h), n_t, n_t, "Net")
        bar(m, (-roof, y, h), (-d + 0.03, y, 0.07), n_t, n_t, "Net", up=(0, 1, 0))
    for z in [h * f / 6 for f in range(1, 6)]:
        bar(m, (slope(z), -hw, z), (slope(z), hw, z), n_t, n_t, "Net")
    for x in (-0.3, -0.6):
        bar(m, (x, -hw, h), (x, hw, h), n_t, n_t, "Net")
    for s in (-1, 1):
        y = s * hw
        for x in [-NET_STEP * k for k in range(1, int(d / NET_STEP))]:
            ztop = h if x >= -roof else h * (x + d) / (d - roof)
            bar(m, (x, y, 0.06), (x, y, ztop), n_t, n_t, "Net")
        for z in [h * f / 6 for f in range(1, 6)]:
            bar(m, (-0.05, y, z), (slope(z), y, z), n_t, n_t, "Net")
    hulls = []
    for s in (-1, 1):
        y = s * hw
        hulls.append([(x, y + dy, z) for dy in (-0.05, 0.05) for x, z in ((0.07, 0), (0.07, h + 0.07), (-roof, h + 0.04),
                                                                            (-d, 0))])
    hulls.append([(x, y, z) for y in (-hw, hw) for x, z in ((-roof - 0.06, h), (-roof + 0.06, h), (-d - 0.06, 0),
                                                            (-d + 0.06, 0))])
    hulls.append(box_pts((-roof, -hw, h - 0.05), (0.07, hw, h + 0.07)))
    return [m.finish()] + collision_hulls("SM_Arena_Goal", hulls)


# ---- target --------------------------------------------------------------------------------------------------------
def build_target():
    m = Mesh("SM_Arena_Target", ["RingA", "RingB", "Centre", "Stand"], seed=31)
    zc, tilt = 1.45, 10.0
    mark = _mark(m)
    disc_x(m, 0, 0, 0.92, -0.07, 0.05, "RingA", n=16, ch=0.04, rot=11.25)
    disc_x(m, 0, 0, 0.7, 0.0, 0.09, "RingB", n=16, ch=0.03, rot=11.25)
    disc_x(m, 0, 0, 0.48, 0.05, 0.13, "RingA", n=16, ch=0.03, rot=11.25)
    disc_x(m, 0, 0, 0.25, 0.09, 0.18, "Centre", n=12, ch=0.03, rot=15)
    _place(m, mark, (0, 0, zc), ry=-tilt)
    # A-frame stand: two front legs, a back strut, a cross brace
    for s in (-1, 1):
        bar(m, (0.18, s * 0.6, 0.1), (-0.1, s * 0.42, zc + 0.3), 0.11, 0.11, "Stand", up=(1, 0, 0))
        rbox(m, (0.17, s * 0.6, 0.04), (0.2, 0.17, 0.08), "Stand", chamfer=0.02)         # foot on the ground
    bar(m, (-0.5, 0, 0.1), (-0.15, 0, zc + 0.15), 0.1, 0.1, "Stand", up=(0, 1, 0))
    rbox(m, (-0.49, 0, 0.04), (0.2, 0.16, 0.08), "Stand", chamfer=0.02)
    bar(m, (0.1, -0.56, 0.42), (0.1, 0.56, 0.42), 0.09, 0.09, "Stand")
    bar(m, (-0.13, -0.5, zc - 0.55), (-0.13, 0.5, zc - 0.55), 0.09, 0.09, "Stand")
    return [m.finish()] + [collision_box("SM_Arena_Target", (0.5, 1.8, 2.3), (-0.12, 0, 1.15))]


# ---- floor pad -----------------------------------------------------------------------------------------------------
def build_floor_pad():
    m = Mesh("SM_Arena_FloorPad", ["Pad", "Circle"], seed=37)
    t0, t1 = PAD_T, PAD_T + 0.006                 # pad top, paint top
    stack(m, [rrect(2.0, 2.0, 0.3, 0.0), rrect(2.0, 2.0, 0.3, t0 * 0.4), rrect(1.97, 1.97, 0.27, t0)], ["Pad", "Pad"])
    annulus(m, 1.1, 1.32, t0 - 0.005, t1, "Circle", n=32)
    annulus(m, 0.0001, 0.16, t0 - 0.005, t1, "Circle", n=12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * 1.62, sy * 1.62
            L = [(0, 0), (0.42, 0), (0.42, 0.14), (0.14, 0.14), (0.14, 0.42), (0, 0.42)]
            pts = [(cx - sx * u, cy - sy * v) for u, v in L]
            pts = ccw_xz(pts)
            bot = add_ring(m, [(x, y, t0 - 0.005) for x, y in pts])
            top = add_ring(m, [(x, y, t1) for x, y in pts])
            bridge(m, bot, top, "Circle")
            cap(m, top, "Circle", fill=True)
            cap(m, bot, "Circle", up=False, fill=True)
    return [m.finish(triangulate=True)]


# ---- barrier -------------------------------------------------------------------------------------------------------
def build_barrier():
    m = Mesh("SM_Arena_Barrier", ["Body", "Stripe"], seed=41)
    hy = 1.0
    lv = [(0.3, 0.0), (0.3, 0.1), (0.27, 0.2), (0.2, 0.55), (0.185, 0.72), (0.13, 0.94), (0.08, 1.0)]   # TUNE (half depth, z)
    sw, sh = BARRIER_SLOT
    half = lambda z: next(a0 + (a1 - a0) * (z - z0) / (z1 - z0) for (a0, z0), (a1, z1) in zip(lv, lv[1:]) if z <= z1)
    # upper body from the top of the forklift slots
    up = [(half(sh), sh)] + [p for p in lv if p[1] > sh]
    rings = [rrect(hx, hy - (0.04 if z >= 0.94 else 0.0), min(0.1, hx - 0.01), z, seg=1) for hx, z in up]
    stack(m, rings, ["Body", "Body", "Stripe", "Body", "Body"], top_slot="Body")
    # three feet with two through slots between them (forklift slots: the classic water-barrier read)
    yc = hy * 0.55
    for y0, y1 in ((-hy, -yc - sw / 2), (-yc + sw / 2, yc - sw / 2), (yc + sw / 2, hy)):
        fr = [rrect(hx, (y1 - y0) / 2, min(0.1, (y1 - y0) / 2 - 0.01), z, seg=1, cy=(y0 + y1) / 2)
              for hx, z in ((0.3, 0.0), (0.3, 0.1), (half(sh + 0.02), sh + 0.02))]
        stack(m, fr, ["Body", "Body"])
    # interlock lugs on the ends and a fill cap on top
    for s, zs in ((-1, (0.12, 0.62)), (1, (0.37, 0.87))):        # male / female knuckles, so two barriers link
        for z in zs:
            loft(m, 8, [(0.075, z, "Body"), (0.075, z + 0.2, "Body")], centre=(0.0, s * (hy + 0.02)), turn=22.5)
    loft(m, 8, [(0.07, 0.98, "Stripe"), (0.07, 1.03, "Stripe"), (0.05, 1.05, "Stripe")], centre=(0.0, 0.45))
    return [m.finish()] + [collision_box("SM_Arena_Barrier", (0.56, 2.0, 0.98), (0, 0, 0.49))]


# ---- corner flag ---------------------------------------------------------------------------------------------------
def build_corner_flag():
    m = Mesh("SM_Arena_CornerFlag", ["Pole", "Flag"], seed=43)
    loft(m, 8, [(0.07, 0.0, "Pole"), (0.07, 0.04, "Pole"), (0.045, 0.06, "Pole")], turn=22.5)
    # spring: a short fat coil-like section, then the pole with a little lean
    limb(m, [(0, 0, 0.04), (0, 0, 0.12), (0.0, 0, 0.2)], [0.035, 0.04, 0.03], "Pole", n=6)
    limb(m, [(0, 0, 0.18), (0.01, 0, 0.8), (0.03, 0, 1.55)], [0.03, 0.027, 0.024], "Pole", n=6)
    hull(m, blob(m.rnd, (0.03, 0, 1.57), (0.035, 0.035, 0.035), n=8, rough=0.03), "Pole")
    # flag: a waving slab
    cols = 5
    fl, fz0, fz1, t = 0.52, 1.08, 1.5, 0.014
    def pt(i, z, side):
        u = i / (cols - 1)
        x = 0.03 + fl * u
        y = 0.05 * math.sin(u * 3.0) + side * t
        zz = z - 0.05 * u * u
        return (x, y, zz)
    front = [[m.bm.verts.new(pt(i, z, 1)) for z in (fz0, fz1)] for i in range(cols)]
    back = [[m.bm.verts.new(pt(i, z, -1)) for z in (fz0, fz1)] for i in range(cols)]
    for i in range(cols - 1):
        m.face((front[i][0], front[i + 1][0], front[i + 1][1], front[i][1]), "Flag")
        m.face((back[i][1], back[i + 1][1], back[i + 1][0], back[i][0]), "Flag")
        m.face((front[i][1], front[i + 1][1], back[i + 1][1], back[i][1]), "Flag")
        m.face((back[i][0], back[i + 1][0], front[i + 1][0], front[i][0]), "Flag")
    for i in (0, cols - 1):
        m.face((front[i][0], front[i][1], back[i][1], back[i][0]), "Flag")
    return [m.finish()]


# ---- trophy --------------------------------------------------------------------------------------------------------
def build_trophy():
    m = Mesh("SM_Arena_Trophy", ["Cup", "Plinth", "Plate"], seed=47)
    stack(m, [rrect(0.33, 0.33, 0.05, 0.0, seg=1), rrect(0.33, 0.33, 0.05, 0.06, seg=1),
              rrect(0.29, 0.29, 0.05, 0.09, seg=1), rrect(0.27, 0.27, 0.05, 0.36, seg=1),
              rrect(0.23, 0.23, 0.05, 0.4, seg=1)], ["Plinth"] * 4)
    rbox(m, (0.28, 0, 0.22), (0.04, 0.3, 0.13), "Plate", ry=-4, chamfer=0.012)
    loft(m, 10, [(0.2, 0.4, "Cup"), (0.2, 0.45, "Cup"), (0.08, 0.53, "Cup"), (0.06, 0.66, "Cup"), (0.11, 0.7, "Cup"),
                 (0.11, 0.74, "Cup"), (0.065, 0.78, "Cup"), (0.11, 0.84, "Cup"), (0.26, 0.96, "Cup"),
                 (0.31, 1.14, "Cup"), (0.33, 1.3, "Cup"), (0.36, 1.33, "Cup"), (0.33, 1.37, "Cup"),
                 (0.24, 1.32, "Cup")], turn=18)
    for s in (-1, 1):
        limb(m, [(0, s * 0.28, 1.24), (0, s * 0.45, 1.24), (0, s * 0.47, 1.08), (0, s * 0.36, 0.96),
                 (0, s * 0.25, 0.94)], [0.04, 0.045, 0.045, 0.04, 0.035], "Cup", n=6)
    cup = [(0.33 * math.cos(math.radians(36 * i)), 0.33 * math.sin(math.radians(36 * i)), z) for i in range(10)
           for z in (0.85, 1.36)]
    cup += [(0.12 * math.cos(math.radians(90 * i)), 0.12 * math.sin(math.radians(90 * i)), 0.4) for i in range(4)]
    return [m.finish()] + collision_hulls("SM_Arena_Trophy",
                                          [box_pts((-0.31, -0.31, 0.0), (0.31, 0.31, 0.4)), cup])


# ---- ramp ----------------------------------------------------------------------------------------------------------
def ramp_z(x):
    return RAMP_LIP + (RAMP_RISE - RAMP_LIP) * (x / RAMP_LEN) ** 1.7


def build_ramp():
    m = Mesh("SM_Arena_Ramp_Small", ["Deck", "Side", "Stripe"], seed=53)
    hw = RAMP_W / 2
    xs = [RAMP_LEN * i / 6 for i in range(7)]
    sec = [(-hw, -0.04, "Side"), (-hw + 0.05, 0.0, "Stripe"), (-hw + 0.22, 0.0, "Deck"), (hw - 0.22, 0.0, "Stripe"),
           (hw - 0.05, 0.0, "Side"), (hw, -0.04, None)]
    rows = [[m.bm.verts.new((x, y, max(0.0, ramp_z(x) + dz))) for y, dz, _ in sec] for x in xs]
    for i in range(len(xs) - 1):
        for k in range(len(sec) - 1):
            m.face((rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]), sec[k][2])
    # bottom corners and the side / back / front faces
    b0 = [m.bm.verts.new((x, -hw, 0.0)) for x in xs]
    b1 = [m.bm.verts.new((x, hw, 0.0)) for x in xs]
    side0 = [b0[i] for i in range(len(xs))] + [rows[i][0] for i in reversed(range(len(xs)))]
    side1 = [b1[i] for i in reversed(range(len(xs)))] + [rows[i][-1] for i in range(len(xs))]
    m.face(side0, "Side")
    m.face(side1, "Side")
    back = [b1[-1], b0[-1]] + [rows[-1][k] for k in range(len(sec))]
    m.face(back, "Side")
    front = [b0[0], b1[0]] + [rows[0][k] for k in reversed(range(len(sec)))]
    m.face(front, "Side")
    m.face([b0[i] for i in range(len(xs))] + [b1[i] for i in reversed(range(len(xs)))], "Side")
    # chevrons (pointing up the ramp, +X) as thin plates on the deck
    for xc in (0.7, 1.3):
        for s in (-1, 1):
            a = (xc - 0.18, s * 0.55)
            b = (xc + 0.12, 0.0)
            pts = [(a[0], a[1]), (b[0], b[1]), (b[0] - 0.2, 0.0), (a[0] - 0.2, a[1])]
            pts = ccw_xz(pts)
            bot = add_ring(m, [(x, y, ramp_z(x) - 0.01) for x, y in pts])
            top = add_ring(m, [(x, y, ramp_z(x) + 0.008) for x, y in pts])
            bridge(m, bot, top, "Stripe")
            cap(m, top, "Stripe")
            cap(m, bot, "Stripe", up=False)
    hulls = []
    for xa, xb in ((0.0, 0.8), (0.8, 1.45), (1.45, RAMP_LEN)):
        pts = []
        for x in (xa, (xa + xb) / 2, xb):
            for y in (-hw + 0.02, hw - 0.02):
                pts += [(x, y, 0.0), (x, y, ramp_z(x) - 0.005)]
        hulls.append(pts)
    return [m.finish(triangulate=True)] + collision_hulls("SM_Arena_Ramp_Small", hulls)


# ---- spotlight tower -----------------------------------------------------------------------------------------------
def build_spotlight():
    m = Mesh("SM_Arena_Spotlight", ["Mast", "Head", "Lamp"], seed=59)
    stack(m, [rrect(0.5, 0.5, 0.08, 0.0, seg=1), rrect(0.5, 0.5, 0.08, 0.3, seg=1), rrect(0.38, 0.38, 0.06, 0.42, seg=1)],
          ["Mast", "Mast"])
    zt = SPOT_H - 1.55
    loft(m, 6, [(0.24, 0.4, "Mast"), (0.14, zt, "Mast")], turn=30)
    for z in (0.9, 4.0, 7.2):
        r = 0.24 - 0.1 * (z - 0.4) / (zt - 0.4)
        loft(m, 6, [(r + 0.05, z, "Mast"), (r + 0.05, z + 0.14, "Mast")], turn=30)
    # head frame: a lattice rectangle on top of the mast
    fz0, fz1, fy = zt - 0.1, SPOT_H - 0.08, 1.05
    t = 0.1
    loft(m, 6, [(0.2, zt - 0.2, "Head"), (0.2, zt - 0.05, "Head")], turn=30)
    rbox(m, (0, 0, fz0), (0.22, 2 * fy, 0.16), "Head", chamfer=0.03)
    rbox(m, (0, 0, fz1), (0.22, 2 * fy, 0.16), "Head", chamfer=0.03)
    for y in (-fy + 0.06, 0.0, fy - 0.06):
        bar(m, (0, y, fz0), (0, y, fz1), t, t, "Head")
    rbox(m, (-0.3, 0, (fz0 + fz1) / 2), (0.35, 0.7, 0.6), "Head", chamfer=0.05)          # ballast box at the back
    # four lamp heads
    for y in (-0.5, 0.5):
        for z in (fz0 + 0.4, fz1 - 0.4):
            mark = _mark(m)
            # lamp can along +X (built along z, turned), glowing front, visor on top; then tipped down
            stack(m, [rrect(0.3, 0.42, 0.1, 0.0, seg=1), rrect(0.32, 0.44, 0.1, 0.52, seg=1),
                      rrect(0.29, 0.41, 0.09, 0.58, seg=1)], ["Head", "Lamp"], top_slot="Lamp")
            _place(m, mark, (0.12, 0, 0), ry=90)
            rbox(m, (0.6, 0, 0.33), (0.32, 0.92, 0.05), "Head")
            _place(m, mark, (0.0, y, z), ry=18)
    return [m.finish()] + [collision_box("SM_Arena_Spotlight", (0.6, 0.6, SPOT_H - 1.7), (0, 0, (SPOT_H - 1.7) / 2))]


ASSETS = [
    Asset("SM_Arena_Podium_Set", build_podium,
          {"Block": mi("PropWhite"), "First": mi("PropYellow"), "Second": mi("PropMetal"), "Third": mi("PropRust"),
           "Number": mi("PropBlack")}),
    Asset("SM_Arena_Bleachers", build_bleachers,
          {"Seat": mi("PropBlue"), "Frame": mi("PropMetal"), "Step": mi("PropMetalDark")}),
    Asset("SM_Arena_Scoreboard", build_scoreboard,
          {"Frame": mi("PropMetalDark"), "Panel": mi("PropBlack"), "Digits": mi("PropGlowWarm"),
           "Trim": mi("PropBlue")}),
    Asset("SM_Arena_Cone", build_cone, {"Cone": mi("PropOrange"), "Band": mi("PropWhite"), "Base": mi("PropBlack")}),
    Asset("SM_Arena_Rim_Straight", build_rim_straight, {"Pad": mi("PropBlue"), "Trim": mi("PropWhite")}),
    Asset("SM_Arena_Rim_Curve", build_rim_curve, {"Pad": mi("PropBlue"), "Trim": mi("PropWhite")}),
    Asset("SM_Arena_Rim_End", build_rim_end, {"Pad": mi("PropBlue"), "Trim": mi("PropWhite")}),
    Asset("SM_Arena_StartGate", build_start_gate,
          {"Frame": mi("PropMetal"), "Bar": mi("PropRed"), "Light": mi("PropGlowGreen"), "Stripe": mi("PropWhite"),
           "Check": mi("PropBlack")}),
    Asset("SM_Arena_StartGate_Bar", build_start_gate_bar, {"Bar": mi("PropRed"), "Stripe": mi("PropWhite")}),
    Asset("SM_Arena_Goal", build_goal, {"Post": mi("PropWhite"), "Net": mi("PropCanvas")}),
    Asset("SM_Arena_Target", build_target,
          {"RingA": mi("PropRed"), "RingB": mi("PropWhite"), "Centre": mi("PropYellow"), "Stand": mi("PropWoodMid")}),
    Asset("SM_Arena_FloorPad", build_floor_pad, {"Pad": mi("PropGreen"), "Circle": mi("PropWhite")}),
    Asset("SM_Arena_Barrier", build_barrier, {"Body": mi("PropRed"), "Stripe": mi("PropWhite")}),
    Asset("SM_Arena_CornerFlag", build_corner_flag, {"Pole": mi("PropWhite"), "Flag": mi("PropYellow")}),
    Asset("SM_Arena_Trophy", build_trophy, {"Cup": mi("PropBrass"), "Plinth": mi("PropBlack"), "Plate": mi("PropMetal")}),
    Asset("SM_Arena_Ramp_Small", build_ramp, {"Deck": mi("PropYellow"), "Side": mi("PropBlack"), "Stripe": mi("PropOrange")}),
    Asset("SM_Arena_Spotlight", build_spotlight,
          {"Mast": mi("PropMetal"), "Head": mi("PropMetalDark"), "Lamp": mi("PropGlowWarm")}),
]
