"""Cottage pack: village houses as a modular kit plus whole houses built from the same parts in code.

General purpose (back gardens, harvest fair, railway village, castle town, boards, lobby dressing). Front faces +X.
Grid: 2 m wall modules on a 1 m grid, 3 m storey. Walls taper back a little toward the top, trims are chunky
chamfered boards, windows are a little uneven (seeded), roofs are rows of thick shingle courses.
Roof and plaster slots swap for themes (red / blue / teal / slate / thatch roofs, cream or white plaster).

Wall modules (run along Y, 2 m long; pivot at the base, centre of the OUTER face, x = 0; the wall goes back to x = -0.3;
UCX box of the slab):
  * SM_Cottage_Wall_Plain    2 x 0.3 x 3   plaster with timber corner posts, a top beam and a seeded patch
                                            of exposed stones (Patch slot; houses map it onto Stone)
  * SM_Cottage_Wall_Window   2 x 0.5 x 3   chunky white-framed window (glass set back), shutters
  * SM_Cottage_Wall_Door     2 x 0.4 x 3   oversized round-top plank door in a timber arch, keystone, knob
  * SM_Cottage_Wall_Brick    2 x 0.35 x 3  brick face over mortar, stone coping (tiles: half bricks at the ends)
  * SM_Cottage_Wall_Timber   2 x 0.3 x 3   timber-framed plaster (posts, rail, braces): the townhouse upper floor
  * SM_Cottage_Plinth        2.2 x 0.5 x 0.5  stone base course laid in front of the foot of any wall module
                                            (same pivot as the walls; it reaches 0.16 m out in front). UCX box.
Roof (ridge along Y):
  * SM_Cottage_Roof_Gable    5.5 x 2.1 x 2.9  2 m length of 45 degree roof for a 4 m deep house. Pivot: centre, z = 0 at
                                            the wall-top line (where the roof underside crosses the wall faces at
                                            x = +-2), so put it on a 3 m wall at z = 3; the eaves hang 0.55 m lower.
                                            Tiles along Y. One UCX hull (triangular prism).
  * SM_Cottage_Roof_End      4 x 0.4 x 2    gable-end triangle with a round attic window, same pivot rule as the
                                            walls (base centre of the outer face), sits on a wall at z = 3. UCX hull.
  * SM_Cottage_Chimney       1.0 x 0.9 x 2.7  leaning stone stack, cap slab, clay pots. Pivot at the base centre. UCX box.
  * SM_Cottage_Dormer        1.7 x 1.7 x 1.7  dormer window for a 45 degree roof. Pivot: front-bottom centre, ON the
                                            roof plane (the body runs back up the slope toward -X). UCX hull.
  * SM_Cottage_Porch         1.95 x 2.55 x 2.9  lean-to canopy on two posts standing on a 0.18 m stone deck with a
                                            0.09 m front step. Pivot: base, wall-side centre (x = 0 is the wall
                                            face, it reaches out to +X). 4 UCX hulls (deck + step, 2 posts, canopy).
  * SM_Cottage_WindowBox     0.32 x 1 x 0.5  flower box. Pivot: back face, bottom centre. No collision.
Whole houses (pivot at the base centre, door on +X):
  * SM_Cottage_House_A       5.9 x 7.4 x 5.9  one-storey cottage, 6 x 4 m, red roof, door, two windows, dormer,
                                            chimney, window boxes. UCX hulls: walls + roof.
  * SM_Cottage_House_B       6.5 x 6 x 9.9  crooked two-storey townhouse, timber-framed upper floor jettied out and
                                            twisted, gable to the street, blue roof, porch. UCX hulls: 2 storeys + roof + the
                                            porch (deck, 2 posts, canopy).
  * SM_Cottage_House_C       5.9 x 8.7 x 6.5  fat rounded thatched cottage, 6.6 x 4.4 m, chimney. UCX hulls: walls + thatch.
  * SM_Cottage_Shed          3.0 x 2.8 x 2.6  plank garden shed, lean-to slate roof, half-open door. UCX box.
"""
import math
from contextlib import contextmanager
from mathutils import Vector, Matrix
from kit_lib import *
from props_palette import mi
from magma import hull, blob
from graveyard import limb

# TUNE
STOREY = 3.0          # wall height, m
MOD = 2.0             # wall module length, m
THICK = 0.3           # wall thickness, m
TAPER = 0.012         # outer faces lean back this much per metre of height
SLOPE = 1.0           # roof rise per metre (1.0 = 45 degrees)
EAVE = 0.55           # roof overhang past the wall faces, measured flat, m
COURSE = 0.62         # shingle course depth along the slope, m
BUTT = 0.13           # shingle course thickness at its lower edge, m
TRIM_W = 0.13         # corner post width, m
DOOR_W, DOOR_SPRING = 1.2, 1.62    # round-top door width and the height where its arch starts
WIN_W, WIN_H, WIN_SILL = 0.78, 1.05, 0.95
PORCH_DECK = 0.18    # porch deck height (front step is half that): ball-climbable
PATCH_STONES = (3, 4) # exposed stones where the plaster has fallen off a plain wall (min, max)


# ---- small helpers -------------------------------------------------------------------------------------------------
class Slots(list):
    """Slot list that lets builders use part names (Knob, Box, Post) a house maps onto its own fewer slots."""
    def __init__(self, items, alias=None):
        super().__init__(items)
        self.alias = alias or {}

    def index(self, s, *a):
        while s in self.alias:
            s = self.alias[s]
        return list.index(self, s)


def mesh(name, slots, seed, alias=None):
    m = Mesh(name, slots, seed)
    m.slots = Slots(m.slots, alias)
    return m


@contextmanager
def xf(m, loc=(0, 0, 0), yaw=0.0, rx=0.0, ry=0.0, about=(0, 0, 0)):
    """Everything built inside the block is rotated about `about` (X, then Y, then yaw) and moved by `loc`."""
    before = set(m.bm.verts)
    yield
    new = [v for v in m.bm.verts if v not in before]
    ab = Vector(about)
    mat = (Matrix.Translation(Vector(loc) + ab) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
           @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Rotation(math.radians(rx), 4, "X")
           @ Matrix.Translation(-ab))
    for v in new:
        v.co = mat @ v.co


def fx(z):
    """Outer wall face x at height z (the taper)."""
    return -TAPER * z


FACES6 = ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))


def box(m, x0, x1, y0, y1, z0, z1, slot, jit=0.0, lean=False):
    r = m.rnd
    vs = []
    for z in (z0, z1):
        for y in (y0, y1):
            for x in (x0, x1):
                j = (lambda: r.uniform(-jit, jit)) if jit else (lambda: 0.0)
                vs.append(m.bm.verts.new((x + (fx(z) if lean else 0.0) + j(), y + j(), z + j())))
    for f in FACES6:
        m.face([vs[i] for i in f], slot)


def cblock(m, x0, x1, y0, y1, z0, z1, slot, ch=0.05, jit=0.0):
    """Block with its top edges chamfered (stones, caps, sills): 18 triangles."""
    r = m.rnd

    def j():
        return r.uniform(-jit, jit) if jit else 0.0
    bot = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    mid = [(x + j(), y + j(), z1 - ch) for x, y, _ in bot]
    top = [(x0 + ch, y0 + ch, z1 + j()), (x1 - ch, y0 + ch, z1 + j()), (x1 - ch, y1 - ch, z1 + j()),
           (x0 + ch, y1 - ch, z1 + j())]
    top = [(t[0] + (mm[0] - b[0]), t[1] + (mm[1] - b[1]), t[2]) for t, mm, b in zip(top, mid, bot)]
    rb, rm, rt = add_ring(m, bot), add_ring(m, mid), add_ring(m, top)
    cap(m, rb, slot, up=False)
    bridge(m, rb, rm, slot)
    bridge(m, rm, rt, slot)
    cap(m, rt, slot)


def board(m, a, b, w, d, slot, n=(1, 0, 0), c=0.035, back=0.02):
    """Trim board from a to b lying on a face whose outward normal is n: w wide across, d proud, front edges chamfered."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    s = Vector(n).cross(u).normalized()
    nn = u.cross(s).normalized()
    if nn.dot(Vector(n)) < 0:
        nn = -nn
    c = min(c, w / 3, d / 2)
    if w < 0.115 or d < 0.045:                     # thin boards: no chamfer (saves 8 triangles each)
        prof = [(-w / 2, -back), (w / 2, -back), (w / 2, d), (-w / 2, d)]
    else:
        prof = [(-w / 2, -back), (w / 2, -back), (w / 2, d - c), (w / 2 - c, d), (-w / 2 + c, d), (-w / 2, d - c)]
    rings = [add_ring(m, [p + s * ps + nn * pn for ps, pn in prof]) for p in (a, b)]
    cap(m, rings[0], slot, up=False)
    bridge(m, rings[0], rings[1], slot)
    cap(m, rings[1], slot)


def yz_prism(m, prof, x0, x1, slot, lean=True, fill=True):
    """A (y, z) outline pushed through from x0 to x1 (wall-plane shapes)."""
    rings = [add_ring(m, [(x + (fx(z) if lean else 0.0), y, z) for y, z in prof]) for x in (x0, x1)]
    bridge(m, rings[0], rings[1], slot)
    cap(m, rings[0], slot, up=False, fill=fill)
    cap(m, rings[1], slot, fill=fill)


def xz_prism(m, prof, y0, y1, slot, fill=False):
    """An (x, z) outline pushed along Y (roof sections)."""
    rings = [add_ring(m, [(x, y, z) for x, z in prof]) for y in (y0, y1)]
    bridge(m, rings[0], rings[1], slot)
    cap(m, rings[0], slot, up=False, fill=fill)
    cap(m, rings[1], slot, fill=fill)


# ---- walls ---------------------------------------------------------------------------------------------------------
def wall_body(m, L, H, hole=None, T=THICK):
    """Plaster slab with an optional opening: ("rect", y0, y1, z0, z1) or ("arch", y0, y1, spring)."""
    y0, y1 = -L / 2, L / 2
    if hole is None:
        box(m, -T, 0, y0, y1, 0, H, "Wall", lean=True)
        return
    a, b = hole[1], hole[2]
    box(m, -T, 0, y0, a, 0, H, "Wall", lean=True)
    box(m, -T, 0, b, y1, 0, H, "Wall", lean=True)
    if hole[0] == "rect":
        z0, z1 = hole[3], hole[4]
        if z0 > 0:
            box(m, -T, 0, a, b, 0, z0, "Wall", lean=True)
        box(m, -T, 0, a, b, z1, H, "Wall", lean=True)
    else:
        zs, r, yc = hole[3], (b - a) / 2, (a + b) / 2
        prof = [(b, zs), (b, H), (a, H), (a, zs)]
        prof += [(yc + r * math.cos(math.radians(ang)), zs + r * math.sin(math.radians(ang))) for ang in (150, 120, 90, 60, 30)]
        yz_prism(m, prof, -T, 0, "Wall")


def wall_trim(m, L, H, posts=True):
    if posts:
        for sy in (-1, 1):
            y = sy * (L / 2 - TRIM_W / 2)
            board(m, (fx(0), y, 0.0), (fx(H - 0.2), y, H - 0.2), TRIM_W, 0.06, "Trim")
    board(m, (fx(H - 0.11), -L / 2, H - 0.11), (fx(H - 0.11), L / 2, H - 0.11), 0.22, 0.08, "Trim")


def shutter(m, y_in, wd, z0, z1, side):
    y_out = y_in + side * wd
    ya, yb = min(y_in, y_out), max(y_in, y_out)
    with xf(m, rx=m.rnd.uniform(-2.5, 2.5), about=(0, (ya + yb) / 2, (z0 + z1) / 2)):
        box(m, -0.02, 0.05, ya, yb, z0, z1, "Shutter", lean=True)
        for z in (z0 + 0.2, z1 - 0.2):
            board(m, (fx(z) + 0.05, ya + 0.03, z), (fx(z) + 0.05, yb - 0.03, z), 0.1, 0.03, "Shutter")
        za, zb = z0 + 0.25, z1 - 0.25
        board(m, (fx(za) + 0.05, y_in + side * 0.06, za), (fx(zb) + 0.05, y_out - side * 0.06, zb), 0.08, 0.03, "Shutter")


def window(m, yc, zb, w, h, tilt=0.0, shutters=False, lean=True, glass_x=(-0.2, -0.13), mull_x=-0.13):
    """Window furniture around an opening (yc, zb, w, h): glass, chunky frame, sill, cross bars, optional shutters."""
    L = fx if lean else (lambda z: 0.0)
    f = 0.13
    zt = zb + h
    with xf(m, rx=tilt, about=(0, yc, zb + h / 2)):
        box(m, glass_x[0], glass_x[1], yc - w / 2 - 0.03, yc + w / 2 + 0.03, zb - 0.03, zt + 0.03, "Glass", lean=lean)
        for sy in (-1, 1):
            y = yc + sy * (w / 2 + f / 2 - 0.03)
            board(m, (L(zb), y, zb - 0.02), (L(zt), y, zt + 0.02), f, 0.08, "Frame")
        board(m, (L(zt), yc - w / 2 - f - 0.06, zt + 0.08), (L(zt), yc + w / 2 + f + 0.06, zt + 0.08), 0.2, 0.11, "Frame")
        cblock(m, L(zb) - 0.04, L(zb) + 0.15, yc - w / 2 - f - 0.05, yc + w / 2 + f + 0.05, zb - 0.11, zb + 0.01,
               "Frame", ch=0.04)
        board(m, (mull_x + L(zb), yc, zb), (mull_x + L(zt), yc, zt), 0.06, 0.05, "Frame")
        zm = zb + h * 0.58
        board(m, (mull_x + L(zm), yc - w / 2, zm), (mull_x + L(zm), yc + w / 2, zm), 0.06, 0.05, "Frame")
    if shutters:
        for sy in (-1, 1):
            shutter(m, yc + sy * (w / 2 + f + 0.03), 0.34, zb - 0.03, zt + 0.03, sy)


def windowbox(m, w=1.0):
    """Flower box, back face at x = 0, bottom at z = 0, along Y."""
    r = m.rnd
    for sy in (-1, 1):                                                       # brackets
        y = sy * (w / 2 - 0.14)
        xz_prism(m, [(0.0, 0.0), (0.0, 0.12), (0.2, 0.12)], y - 0.03, y + 0.03, "Box")
    xz_prism(m, [(0.0, 0.1), (0.25, 0.1), (0.31, 0.32), (0.0, 0.32)], -w / 2, w / 2, "Box")
    board(m, (0.31, -w / 2 - 0.02, 0.3), (0.31, w / 2 + 0.02, 0.3), 0.07, 0.03, "Box")
    n = 3
    for k in range(n):
        y = -w / 2 + 0.2 + k * (w - 0.4) / (n - 1)
        hull(m, blob(r, (0.15, y, 0.33), (0.17, w / 5, 0.15), n=14, rough=0.12, zmin=0.27), "Leaf")
    for k in range(5):
        y = -w / 2 + 0.13 + (w - 0.26) * (k + r.uniform(-0.2, 0.2)) / 4
        fx_, fz = r.uniform(0.12, 0.24), r.uniform(0.41, 0.45)
        hull(m, [(fx_ + 0.08 * math.cos(a * math.pi / 3), y + 0.08 * math.sin(a * math.pi / 3), fz + (0.025 if a % 2 else 0.0))
                 for a in range(6)] + [(fx_, y, fz + 0.07), (fx_, y, fz - 0.06)], "Flower")


def plaster_patch(m, L, H):
    """A few exposed stones where the plaster has fallen away (seeded spot), slightly proud of the face."""
    r = m.rnd
    yc = r.uniform(-L / 2 + 0.65, L / 2 - 0.75)
    zc = r.choice((r.uniform(0.55, 0.9), r.uniform(1.9, 2.3)))
    n = r.randint(*PATCH_STONES)
    for k in range(n):                                   # two staggered courses of chunky stones
        row, col = k % 2, k // 2
        w, h = r.uniform(0.34, 0.46), r.uniform(0.2, 0.26)
        y = yc + (col - 0.5) * 0.46 + (0.23 if row else 0.0) + r.uniform(-0.04, 0.04)
        z = zc + row * 0.25 + r.uniform(-0.03, 0.03)
        with xf(m, rx=r.uniform(-7, 7), about=(0, y, z)):
            cblock(m, fx(z) - 0.05, fx(z) + r.uniform(0.035, 0.055), y - w / 2, y + w / 2, z - h / 2, z + h / 2,
                   "Patch", ch=0.035, jit=0.01)


def wall_plain(m, L=MOD, H=STOREY, patch=False):
    wall_body(m, L, H)
    wall_trim(m, L, H)
    if patch:
        plaster_patch(m, L, H)


def wall_patched(m, L, H):
    wall_plain(m, L, H, patch=True)


def wall_timber(m, L=MOD, H=STOREY):
    wall_body(m, L, H)
    wall_trim(m, L, H)
    board(m, (fx(0), 0, 0.0), (fx(H - 0.2), 0, H - 0.2), 0.15, 0.06, "Trim")
    zr = H * 0.36
    board(m, (fx(zr), -L / 2, zr), (fx(zr), L / 2, zr), 0.14, 0.055, "Trim")
    for sy in (-1, 1):
        a = (fx(zr + 0.05), sy * (L / 2 - TRIM_W), zr + 0.05)
        b = (fx(H - 0.25), sy * 0.08, H - 0.25)
        board(m, a, b, 0.12, 0.05, "Trim")
        board(m, (fx(0.1), sy * (L / 2 - TRIM_W), 0.1), (fx(zr - 0.05), sy * 0.08, zr - 0.05), 0.11, 0.05, "Trim")


def wall_window(m, L=MOD, H=STOREY, shutters=True, flowers=False, w=WIN_W, h=WIN_H, sill=WIN_SILL):
    r = m.rnd
    yc = r.uniform(-0.06, 0.06)
    h = h + r.uniform(-0.05, 0.05)
    zb = sill + r.uniform(-0.04, 0.04)
    wall_body(m, L, H, ("rect", yc - w / 2, yc + w / 2, zb, zb + h))
    wall_trim(m, L, H)
    window(m, yc, zb, w, h, tilt=r.uniform(-2.0, 2.0), shutters=shutters)
    if flowers:
        with xf(m, loc=(fx(zb) - 0.02, yc, zb - 0.47)):
            windowbox(m, w + 0.3)


def door(m, yc, w, zs, H):
    """Round-top plank door in an opening ("arch", yc-w/2, yc+w/2, zs), with timber arch frame, keystone and knob."""
    r = w / 2
    # planks, alternate depth so the seams read
    n = 4
    for k in range(n):
        ya, yb = yc - r + w * k / n, yc - r + w * (k + 1) / n
        top = []
        for y in (yb, (ya + yb) / 2, ya):
            dy = max(-r, min(r, y - yc))
            top.append((y, zs + math.sqrt(max(0.0, r * r - dy * dy))))
        prof = [(ya, 0.0), (yb, 0.0)] + top
        xf_ = -0.1 if k % 2 == 0 else -0.125
        yz_prism(m, prof, -0.2, xf_, "Door", fill=False)
    for z in (0.45, 1.35):                                                    # cross straps
        board(m, (fx(z) - 0.11, yc - r + 0.06, z), (fx(z) - 0.11, yc + r - 0.06, z), 0.12, 0.04, "Trim")
    kx, ky, kz = fx(1.0) - 0.08, yc + r * 0.62, 1.0
    hull(m, blob(m.rnd, (kx, ky, kz), (0.08, 0.07, 0.07), n=8, rough=0.05), "Knob")
    # arch frame: inverted U outline, proud of the wall
    r0, r1 = r - 0.03, r + 0.15
    outer = [(yc + r1, 0.0), (yc + r1, zs)]
    outer += [(yc + r1 * math.cos(math.radians(a)), zs + r1 * math.sin(math.radians(a))) for a in (30, 60, 90, 120, 150)]
    outer += [(yc - r1, zs), (yc - r1, 0.0)]
    inner = [(yc - r0, 0.0), (yc - r0, zs)]
    inner += [(yc + r0 * math.cos(math.radians(a)), zs + r0 * math.sin(math.radians(a))) for a in (150, 120, 90, 60, 30)]
    inner += [(yc + r0, zs), (yc + r0, 0.0)]
    yz_prism(m, outer + inner, -0.03, 0.075, "Trim")
    zk = zs + r1
    cblock(m, fx(zk) - 0.03, fx(zk) + 0.12, yc - 0.14, yc + 0.14, zk - 0.26, zk + 0.06, "Trim", ch=0.04)


def wall_door(m, L=MOD, H=STOREY, w=DOOR_W, zs=DOOR_SPRING):
    wall_body(m, L, H, ("arch", -w / 2, w / 2, zs))
    wall_trim(m, L, H)
    door(m, 0.0, w, zs, H)


def wall_brick(m, L=MOD, H=STOREY):
    r = m.rnd
    box(m, -THICK, -0.04, -L / 2, L / 2, 0, H, "Mortar", lean=True)
    rows, pitch, gap = 11, 0.5, 0.03
    rh = (H - 0.24) / rows
    for i in range(rows):
        z0, z1 = i * rh + gap / 2, (i + 1) * rh - gap / 2
        off = 0.0 if i % 2 == 0 else pitch / 2
        edges = [-L / 2 - off + k * pitch for k in range(int(L / pitch) + 3)]
        for a, b in zip(edges, edges[1:]):
            a, b = max(a, -L / 2), min(b, L / 2)
            if b - a < 0.05:
                continue
            ya = a + (gap / 2 if a > -L / 2 + 1e-6 else 0.0)
            yb = b - (gap / 2 if b < L / 2 - 1e-6 else 0.0)
            box(m, -0.06, r.uniform(0.0, 0.03), ya, yb, z0, z1, "Wall", jit=0.007, lean=True)
    cblock(m, fx(H) - THICK - 0.02, fx(H) + 0.07, -L / 2, L / 2, H - 0.24, H, "Mortar", ch=0.05)


def plinth(m, L=2.2, h=0.5):
    r = m.rnd
    y, i = -L / 2, r.randrange(3)
    while y < L / 2 - 0.01:
        ln = min(r.uniform(0.6, 0.9), L / 2 - y)
        if L / 2 - (y + ln) < 0.35:
            ln = L / 2 - y
        slot = "StoneDark" if i % 3 == 1 else "Stone"
        i += 1
        cblock(m, -0.32, r.uniform(0.12, 0.17), y, y + ln, 0.0, h - r.uniform(0.0, 0.06), slot, ch=0.06, jit=0.012)
        y += ln


# ---- roofs ---------------------------------------------------------------------------------------------------------
def slope(m, E, R, y0, y1, slot="Roof", rows=None, seg=1.7, th=0.08, butt=BUTT, thin=0.035, ends_jit=0.0, ext=0.08):
    """One roof plane: underlay slab plus overlapping shingle courses, from eave E up to R ((x, z) underside points)."""
    r = m.rnd
    E, R = Vector(E), Vector(R)
    D = R - E
    nrm = Vector((D.y, -D.x)).normalized()
    if nrm.y < 0:
        nrm = -nrm
    Rx = R + D.normalized() * ext
    xz_prism(m, [tuple(E), tuple(Rx), tuple(Rx + nrm * th), tuple(E + nrm * th)], y0, y1, slot)
    E2 = E + nrm * th
    D2 = Rx - E
    n = rows or max(2, round(D.length / COURSE))
    for i in range(n):
        t0 = i / n - (0.03 if i == 0 else 0.0)
        t1 = min((i + 1) / n + 0.05, 1.0)
        cuts = [y0 - r.uniform(0, ends_jit)]
        y = y0
        while True:
            y += seg * r.uniform(0.6, 1.2)
            if y >= y1 - 0.35:
                break
            cuts.append(y)
        cuts.append(y1 + r.uniform(0, ends_jit))
        for a, b in zip(cuts, cuts[1:]):
            tj = t0 + r.uniform(-0.015, 0.015)
            bt = butt * r.uniform(0.8, 1.2)
            p0 = E2 + D2 * tj
            p3 = E2 + D2 * t1
            xz_prism(m, [tuple(p0), tuple(p3), tuple(p3 + nrm * thin), tuple(p0 + nrm * bt)], a, b, slot)
    return nrm


def roof_gable(m, W, length, s=SLOPE, ov=EAVE, rows=None, seg=1.7, barge=False, ends_jit=0.0,
               slot="Roof", ridge_slot="Ridge"):
    """Gable roof, ridge along Y. z = 0 where the underside crosses the wall faces at x = +-W/2."""
    hw = W / 2
    Xe, rise = hw + ov, s * hw
    y0, y1 = -length / 2, length / 2
    for sx in (1, -1):
        slope(m, (sx * Xe, -s * ov), (0.0, rise), y0, y1, slot, rows=rows, seg=seg, ends_jit=ends_jit)
    k = math.sqrt(1 + s * s)
    top = rise + (0.08 + BUTT * 0.6) * k
    a = 0.26
    xz_prism(m, [(0.0, rise - 0.05), (a, top - a * s), (a * 0.55, top + 0.14), (-a * 0.55, top + 0.14), (-a, top - a * s)],
             y0 - 0.05, y1 + 0.05, ridge_slot)
    if barge:
        nrm_off = 0.13
        for sy in (-1, 1):
            yb = sy * (length / 2 + ends_jit)
            for sx in (1, -1):
                n2 = Vector((sx * s, 1)).normalized() * nrm_off
                a3 = (sx * (Xe + 0.03) + n2.x, yb, -s * ov + n2.y)
                b3 = (n2.x * 0.0, yb, rise + n2.y * k)
                board(m, a3, b3, 0.36, 0.07, ridge_slot, n=(0, sy, 0))
    return top


def roof_hull_pts(W, length, s=SLOPE, ov=EAVE, inset=0.04):
    hw = W / 2
    Xe, rise = hw + ov - inset, s * hw
    top = rise + 0.12
    pts = []
    for y in (-length / 2 + inset, length / 2 - inset):
        pts += [(Xe, y, -s * ov + 0.05), (-Xe, y, -s * ov + 0.05), (0.0, y, top)]
    return pts


def round_window(m, yc, zc, rad, frame="Trim", bars="Trim"):
    n = 8
    yz_prism(m, [(yc + rad * math.cos(2 * math.pi * i / n + math.pi / 8), zc + rad * math.sin(2 * math.pi * i / n + math.pi / 8))
                 for i in range(n)], -0.08, 0.015, "Glass")
    rings = []
    for rr, x in ((rad + 0.13, -0.03), (rad + 0.13, 0.08), (rad - 0.02, 0.08), (rad - 0.02, -0.03)):
        rings.append(add_ring(m, [(x + fx(zc + rr * math.sin(2 * math.pi * i / n + math.pi / 8)),
                                   yc + rr * math.cos(2 * math.pi * i / n + math.pi / 8),
                                   zc + rr * math.sin(2 * math.pi * i / n + math.pi / 8)) for i in range(n)]))
    for i in range(3):                                   # the 4th band (back face) is buried in the wall
        bridge(m, rings[i], rings[i + 1], frame)
    board(m, (fx(zc - rad), yc, zc - rad), (fx(zc + rad), yc, zc + rad), 0.06, 0.04, bars)
    board(m, (fx(zc), yc - rad, zc), (fx(zc), yc + rad, zc), 0.06, 0.04, bars)


def gable(m, W, rise, rad=0.3):
    yz_prism(m, [(-W / 2, 0.0), (W / 2, 0.0), (0.0, rise)], -THICK, 0.0, "Wall")
    board(m, (fx(0.1), -W / 2 + 0.05, 0.1), (fx(0.1), W / 2 - 0.05, 0.1), 0.2, 0.08, "Trim")
    if rad:
        round_window(m, 0.0, rise * 0.42, rad)


def gable_hull_pts(W, rise):
    return [(x, y, z) for x in (-THICK + 0.02, -0.02) for y, z in ((-W / 2 + 0.05, 0.02), (W / 2 - 0.05, 0.02), (0, rise - 0.05))]


def chimney(m, h=2.5, pot_sides=6):
    r = m.rnd
    n = max(3, round((h - 0.3) / 0.55))
    ch = (h - 0.3) / n
    lean = r.uniform(0.03, 0.05)
    for i in range(n):
        dx = lean * i
        hw = 0.36 + r.uniform(-0.02, 0.02)
        with xf(m, yaw=r.uniform(-4, 4), about=(dx, 0, 0)):
            cblock(m, dx - hw, dx + hw, -hw, hw, i * ch, (i + 1) * ch + 0.02, "Stone", ch=0.05, jit=0.015)
    dx = lean * n
    cblock(m, dx - 0.46, dx + 0.46, -0.46, 0.46, h - 0.3, h - 0.14, "Cap", ch=0.05, jit=0.01)
    for py in (-0.17, 0.17):
        from dock import loft
        loft(m, pot_sides, [(0.15, h - 0.15, "Pot"), (0.12, h + 0.1, "Pot"), (0.16, h + 0.17, "Pot")],
             centre=(dx + r.uniform(-0.03, 0.03), py), turn=30)


def dormer(m, s=SLOPE, hf=0.8, hw=0.55):
    """Dormer on a roof plane z = -s*x (rising toward -X); origin at the front-bottom centre."""
    xb = -(hf + 0.06) / s
    xz_prism(m, [(0.0, -0.06), (0.0, hf), (xb, hf)], -hw, hw, "Wall")
    sd = 0.9
    rr = hw * sd
    x_back = -(hf + rr + 0.1) / s
    yz_prism(m, [(-hw, hf), (hw, hf), (0.0, hf + rr)], x_back, 0.0, "Wall", lean=False)
    length = 0.22 - x_back
    with xf(m, loc=((0.22 + x_back) / 2, 0, hf), yaw=90):
        roof_gable(m, 2 * hw, length, s=sd, ov=0.15, rows=2, seg=5.0, slot="Roof", ridge_slot="Roof")
    window(m, 0.0, 0.14, 0.5, 0.48, tilt=m.rnd.uniform(-1.5, 1.5), lean=False, glass_x=(-0.06, 0.015), mull_x=0.015)
    for sy in (-1, 1):
        board(m, (0.0, sy * (hw - 0.05), 0.0), (0.0, sy * (hw - 0.05), hf), 0.1, 0.05, "Frame")
    return [(0.02, y, z) for y in (-hw, hw) for z in (0.0, hf + rr)] + [(x_back, y, hf + rr) for y in (-hw, hw)] + \
           [(xb, y, hf) for y in (-hw, hw)]


def porch(m, wide=2.3, out=1.45):
    """Lean-to porch: ledger on the wall at x = 0, two posts at x = out."""
    r = m.rnd
    zl, zf = 2.78, 2.42
    hw = wide / 2
    dk = PORCH_DECK
    # stone deck under the whole canopy (posts stand on it), plus a lower front step: each rise < 0.2 m
    cblock(m, -0.05, out + 0.2, -hw + 0.02, hw - 0.02, 0.0, dk, "Step", ch=0.05, jit=0.01)
    cblock(m, out + 0.12, out + 0.5, -0.62 + r.uniform(-0.05, 0.05), 0.62 + r.uniform(-0.05, 0.05), 0.0, dk * 0.5,
           "Step", ch=0.04, jit=0.012)
    posts = []
    for sy in (-1, 1):
        y = sy * (hw - 0.14)
        cblock(m, out - 0.13, out + 0.13, y - 0.13, y + 0.13, dk - 0.02, dk + 0.12, "Step", ch=0.035, jit=0.008)
        box(m, out - 0.08, out + 0.08, y - 0.08, y + 0.08, dk + 0.1, zf - 0.08, "Post", jit=0.012)
        board(m, (out - 0.05, y - sy * 0.06, zf - 0.55), (out - 0.6, y - sy * 0.06, zf - 0.08), 0.09, 0.09, "Post",
              n=(0, -sy, 0), back=0.045)
        posts.append([(out + a, y + b, z) for a in (-0.07, 0.07) for b in (-0.07, 0.07) for z in (0.1, zf - 0.1)])
    box(m, out - 0.1, out + 0.1, -hw, hw, zf - 0.2, zf, "Post", jit=0.01)
    box(m, -0.02, 0.14, -hw, hw, zl - 0.16, zl + 0.0, "Post", jit=0.01)
    E, Rr = (out + 0.32, zf - (zl - zf) / out * 0.32), (0.0, zl)
    slope(m, E, Rr, -hw - 0.12, hw + 0.12, "Roof", rows=3, seg=0.9, ext=0.02)
    step = [(a, b, z) for a in (-0.03, out + 0.18) for b in (-hw + 0.04, hw - 0.04) for z in (0.0, dk - 0.01)]
    step += [(out + 0.48, b, z) for b in (-0.55, 0.55) for z in (0.0, dk * 0.5 - 0.01)]
    canopy = [(x, y, z) for x, z in ((0.0, zl - 0.15), (0.0, zl + 0.2), (E[0], E[1]), (E[0], E[1] + 0.2))
              for y in (-hw - 0.1, hw + 0.1)]
    return [step] + posts + [canopy]


# ---- builders: modules ---------------------------------------------------------------------------------------------
def _wall_col(name, depth=THICK):
    return collision_box(name, (depth - 0.02, MOD - 0.02, STOREY - 0.02), (-depth / 2, 0, STOREY / 2))


def build_wall_plain():
    m = mesh("SM_Cottage_Wall_Plain", ["Wall", "Trim", "Patch"], seed=3)
    wall_plain(m, patch=True)
    return [m.finish(), _wall_col("SM_Cottage_Wall_Plain")]


def build_wall_window():
    m = mesh("SM_Cottage_Wall_Window", ["Wall", "Trim", "Frame", "Glass", "Shutter"], seed=5)
    wall_window(m)
    return [m.finish(), _wall_col("SM_Cottage_Wall_Window")]


def build_wall_door():
    m = mesh("SM_Cottage_Wall_Door", ["Wall", "Trim", "Door", "Knob"], seed=7)
    wall_door(m)
    return [m.finish(), _wall_col("SM_Cottage_Wall_Door")]


def build_wall_brick():
    m = mesh("SM_Cottage_Wall_Brick", ["Wall", "Mortar"], seed=9)
    wall_brick(m)
    return [m.finish(), _wall_col("SM_Cottage_Wall_Brick")]


def build_wall_timber():
    m = mesh("SM_Cottage_Wall_Timber", ["Wall", "Trim"], seed=11)
    wall_timber(m)
    return [m.finish(), _wall_col("SM_Cottage_Wall_Timber")]


def build_plinth():
    m = mesh("SM_Cottage_Plinth", ["Stone", "StoneDark"], seed=13)
    plinth(m)
    return [m.finish(), collision_box("SM_Cottage_Plinth", (0.46, 2.18, 0.46), (-0.09, 0, 0.23))]


def build_roof_gable():
    m = mesh("SM_Cottage_Roof_Gable", ["Roof", "Ridge"], seed=15)
    roof_gable(m, 2 * MOD, MOD, seg=1.2)
    return [m.finish()] + collision_hulls("SM_Cottage_Roof_Gable", [roof_hull_pts(2 * MOD, MOD)])


def build_roof_end():
    m = mesh("SM_Cottage_Roof_End", ["Wall", "Trim", "Glass"], seed=17)
    gable(m, 2 * MOD, SLOPE * MOD)
    return [m.finish()] + collision_hulls("SM_Cottage_Roof_End", [gable_hull_pts(2 * MOD, SLOPE * MOD)])


def build_chimney():
    m = mesh("SM_Cottage_Chimney", ["Stone", "Cap", "Pot"], seed=19)
    chimney(m, 2.5)
    return [m.finish(), collision_box("SM_Cottage_Chimney", (0.7, 0.7, 2.3), (0.05, 0, 1.15))]


def build_dormer():
    m = mesh("SM_Cottage_Dormer", ["Wall", "Roof", "Glass", "Frame"], seed=21)
    pts = dormer(m)
    return [m.finish()] + collision_hulls("SM_Cottage_Dormer", [pts])


def build_porch():
    m = mesh("SM_Cottage_Porch", ["Post", "Roof", "Step"], seed=23)
    hulls = porch(m)
    return [m.finish()] + collision_hulls("SM_Cottage_Porch", hulls)


def build_windowbox():
    m = mesh("SM_Cottage_WindowBox", ["Box", "Leaf", "Flower"], seed=25)
    windowbox(m, 1.0)
    return [m.finish()]


# ---- builders: whole houses ----------------------------------------------------------------------------------------
HOUSE_ALIAS = {"Knob": "Frame", "Box": "Trim", "Post": "Trim", "Step": "Stone", "Cap": "StoneDark", "Mortar": "Stone",
               "Patch": "Stone"}


def ring_walls(m, D, W, L, front, back, side_r, side_l, H=STOREY, base=0.0, plinths="fbrl"):
    """Walls round a D (x) by W (y) footprint. Each list holds builder callables, one per module, ordered along +Y
    (front, back) or +X (sides). `plinths` names the sides (front, back, right +Y, left -Y) that get a stone plinth."""
    spots = []
    nf = len(front)
    for i, fn in enumerate(front):
        spots.append((fn, (D / 2, -W / 2 + L * (i + 0.5), base), 0, "f"))
    for i, fn in enumerate(back):
        spots.append((fn, (-D / 2, W / 2 - L * (i + 0.5), base), 180, "b"))
    for i, fn in enumerate(side_r):
        spots.append((fn, (D / 2 - L * (i + 0.5), W / 2, base), 90, "r"))
    for i, fn in enumerate(side_l):
        spots.append((fn, (-D / 2 + L * (i + 0.5), -W / 2, base), -90, "l"))
    for fn, loc, yaw, side in spots:
        with xf(m, loc=loc, yaw=yaw):
            fn(m, L, H)
            if side in plinths and fn is not wall_door_h and fn is not wall_door_c:
                plinth(m, L + 0.2)


def wall_door_h(m, L, H):
    wall_door(m, L, H)


def wall_door_c(m, L, H):
    wall_door(m, L, H, w=1.12, zs=1.5)


def win_s(m, L, H):
    wall_window(m, L, H, shutters=True)


def win_sf(m, L, H):
    wall_window(m, L, H, shutters=True, flowers=True)


def win_f(m, L, H):
    wall_window(m, L, H, shutters=False, flowers=True, sill=0.9, h=1.0)


def win_n(m, L, H):
    wall_window(m, L, H, shutters=False, sill=0.9, h=1.0)


def build_house_a():
    m = mesh("SM_Cottage_House_A", ["Wall", "Trim", "Frame", "Roof", "Door", "Glass", "Shutter", "Stone", "StoneDark",
                                    "Leaf", "Flower"], seed=101, alias=dict(HOUSE_ALIAS, Ridge="Trim", Pot="Roof"))
    D, W, L = 4.0, 6.0, MOD
    ring_walls(m, D, W, L, [win_sf, wall_door_h, win_sf], [wall_patched, win_n, wall_plain],
               [wall_plain, wall_patched], [wall_plain, wall_plain])
    for sy in (-1, 1):
        with xf(m, loc=(0, sy * (W / 2 + fx(STOREY)), STOREY), yaw=90 * sy):
            gable(m, D, SLOPE * D / 2)
    length = W + 0.9
    with xf(m, loc=(0, 0, STOREY), yaw=2.5):
        roof_gable(m, D, length, seg=2.6, barge=True, ends_jit=0.06)
        with xf(m, loc=(1.7, 0.0, SLOPE * (D / 2 - 1.7))):
            dormer(m)
    with xf(m, loc=(-0.75, 2.2, STOREY + SLOPE * (D / 2 - 0.75) - 0.5)):
        chimney(m, 2.0)
    walls = [(x, y, z) for x in (-D / 2 + 0.03, D / 2 - 0.03) for y in (-W / 2 + 0.03, W / 2 - 0.03) for z in (0.0, STOREY)]
    roof = roof_hull_pts(D, length)
    return [m.finish()] + collision_hulls("SM_Cottage_House_A", [walls, roof])


def build_house_b():
    m = mesh("SM_Cottage_House_B", ["Wall", "Trim", "Roof", "Door", "Glass", "Shutter", "Stone", "StoneDark",
                                    "Leaf", "Flower"], seed=202, alias=dict(HOUSE_ALIAS, Frame="Trim", Ridge="Trim",
                                                                             Pot="StoneDark"))
    H2 = 2.8
    ring_walls(m, 4.0, 4.0, 2.0, [wall_door_h, win_s], [wall_plain, wall_plain], [wall_plain, wall_plain],
               [wall_plain, wall_plain], plinths="frl")
    with xf(m, loc=(2.0, -1.0, 0.0)):
        porch_hulls = [[(x + 2.0, y - 1.0, z) for x, y, z in h] for h in porch(m, wide=1.9, out=1.3)]
    z1 = STOREY + 0.04
    up_lo, up_hi = (-2.0, -2.0), (2.4, 2.2)                  # upper storey footprint (x, y): jettied to +X and +Y
    cx, cy = (up_lo[0] + up_hi[0]) / 2, (up_lo[1] + up_hi[1]) / 2
    D2, W2 = up_hi[0] - up_lo[0], up_hi[1] - up_lo[1]
    with xf(m, yaw=2.0, rx=-1.8, about=(0, 0, STOREY)):
        box(m, up_lo[0] - 0.05, up_hi[0] + 0.05, up_lo[1] - 0.05, up_hi[1] + 0.05, STOREY - 0.14, z1, "Trim", jit=0.01)
        y = -1.85
        while y < 2.1:                                       # joist ends under the jetty
            box(m, 1.85, 2.52, y - 0.07, y + 0.07, STOREY - 0.3, STOREY - 0.12, "Trim", jit=0.012)
            y += 0.9
        with xf(m, loc=(cx, cy, 0)):
            ring_walls(m, D2, W2, W2 / 2, [win_n, win_f], [wall_plain, wall_plain], [wall_timber, win_n],
                       [wall_timber, wall_timber], H=H2, base=z1, plinths="")
            rise = 1.4 * W2 / 2
            with xf(m, loc=(D2 / 2 + fx(H2), 0, z1 + H2)):
                gable(m, W2, rise, rad=0.4)
            with xf(m, loc=(-D2 / 2 - fx(H2), 0, z1 + H2), yaw=180):
                gable(m, W2, rise, rad=0.26)
            with xf(m, loc=(0, 0, z1 + H2), yaw=90 + 2.0):
                roof_gable(m, W2, D2 + 0.8, s=1.4, ov=0.45, rows=4, seg=2.8, barge=True, ends_jit=0.05)
            with xf(m, loc=(-0.9, -0.55, z1 + H2 + 1.4 * (W2 / 2 - 0.55) - 0.5)):
                chimney(m, 2.2, pot_sides=4)
    ground = [(x, y, z) for x in (-1.97, 1.97) for y in (-1.97, 1.97) for z in (0.0, STOREY)]
    upper = [(x, y, z) for x in (up_lo[0] + 0.03, up_hi[0] - 0.03) for y in (up_lo[1] + 0.03, up_hi[1] - 0.03)
             for z in (STOREY - 0.1, z1 + H2)]
    roof = [(cx - y, cy + x, z + z1 + H2) for x, y, z in roof_hull_pts(W2, D2 + 0.8, s=1.4, ov=0.45)]
    return [m.finish()] + collision_hulls("SM_Cottage_House_B", [ground, upper, roof] + porch_hulls)


def thatch(m, W, length, ov=0.75, ov_end=1.05, drop=0.4, rise=2.25, nst=9, narc=8, p=2.6, pe=3.5):
    """Fat rounded thatch, lofted from cross-sections along Y and closed to a point at each hipped end, with a
    scalloped ridge cap. z = 0 at the wall tops. Returns hull points for collision."""
    r = m.rnd
    A, Ye = W / 2 + ov, length / 2 + ov_end

    def shape(y):
        q = min(abs(y) / Ye, 0.995)
        return A * (1 - q ** pe) ** (1 / pe), rise * (1 - q ** 2.2) ** (1 / 2.2)

    def surf(y, t, off=0.0):
        a, h = shape(y)
        b = h + drop
        c, sn = math.cos(t), math.sin(t)
        X = math.copysign(abs(c) ** (2 / p), c)
        Z = abs(sn) ** (2 / p)
        x, z = a * X, b * Z
        nx = math.copysign(abs(X) ** (p - 1), X) / a
        nz = abs(Z) ** (p - 1) / b
        nl = math.hypot(nx, nz) or 1.0
        return (x + off * nx / nl, y, z - drop + off * nz / nl)

    rings, pts = [], []
    for j in range(nst):
        y = -Ye * 0.93 + 2 * Ye * 0.93 * j / (nst - 1)
        ring = []
        for k in range(narc + 1):
            t = math.pi * k / narc
            jj = r.uniform(-0.05, 0.05) if 0 < k < narc else 0.0
            x, yy, z = surf(y, t, jj)
            ring.append((x, yy + r.uniform(-0.03, 0.03), z))
        a, _ = shape(y)
        ring += [(-a * 0.9, y, -drop - 0.2), (a * 0.9, y, -drop - 0.2)]
        rings.append(add_ring(m, ring))
        pts += ring
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Roof")
    for ring, sy in ((rings[0], -1), (rings[-1], 1)):                       # hipped ends close to a point
        tip = m.bm.verts.new((0.0, sy * Ye, -drop + 0.05))
        pts.append(tuple(tip.co))
        for i in range(len(ring)):
            m.face([ring[i], ring[(i + 1) % len(ring)], tip], "Roof")
    # ridge cap: a thinner second layer over the crown with a scalloped lower edge
    caps = []
    nr = 11
    for j in range(nr):
        y = -Ye * 0.6 + 1.2 * Ye * j / (nr - 1)
        lo = 0.78 if j % 2 == 0 else 0.98
        ts = [lo + (math.pi - 2 * lo) * i / 4 for i in range(5)]
        outer = [surf(y, t, 0.1) for t in ts]
        inner = [surf(y, t, -0.08) for t in reversed(ts)]
        caps.append(add_ring(m, outer + inner))
    cap(m, caps[0], "Ridge", up=False)
    for a, b in zip(caps, caps[1:]):
        bridge(m, a, b, "Ridge")
    cap(m, caps[-1], "Ridge")
    rp = [surf(y, math.pi / 2, 0.12) for y in (-Ye * 0.66, -Ye * 0.33, 0.0, Ye * 0.33, Ye * 0.66)]
    limb(m, rp, [0.1, 0.2, 0.22, 0.2, 0.1], "Ridge", n=6)
    return pts


def build_house_c():
    m = mesh("SM_Cottage_House_C", ["Wall", "Trim", "Frame", "Roof", "Ridge", "Door", "Glass", "Shutter", "Stone",
                                    "StoneDark", "Leaf", "Flower"], seed=303, alias=dict(HOUSE_ALIAS, Pot="StoneDark"))
    D, W, L = 4.4, 6.6, 2.2
    ring_walls(m, D, W, L, [win_sf, wall_door_c, win_sf], [wall_plain, win_n, wall_patched],
               [wall_patched, win_s], [wall_plain, wall_plain])
    with xf(m, loc=(0, 0, STOREY)):
        pts = thatch(m, D, W)
    with xf(m, loc=(-0.6, 2.2, STOREY + 1.5)):
        chimney(m, 1.8)
    walls = [(x, y, z) for x in (-D / 2 + 0.03, D / 2 - 0.03) for y in (-W / 2 + 0.03, W / 2 - 0.03) for z in (0.0, STOREY)]
    pts = [(x, y, z + STOREY) for x, y, z in pts]
    return [m.finish()] + collision_hulls("SM_Cottage_House_C", [walls, pts])


def build_shed():
    m = mesh("SM_Cottage_Shed", ["Wall", "Roof", "Door", "Glass"], seed=404)
    r = m.rnd
    hx, hy = 0.9, 1.1
    zb, zf = 2.05, 2.45                                     # roof underside at the back and front wall

    def ztop(x):
        return zb + (zf - zb) * (x + hx) / (2 * hx)
    pw = 0.24

    def planks(x0, x1, y0, y1, along_y, skip=None):
        n = max(1, round(((y1 - y0) if along_y else (x1 - x0)) / pw))
        for i in range(n):
            if along_y:
                a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
                if skip and a < skip[1] and b > skip[0]:
                    zt = ztop(x1)
                    box(m, x0, x1 + r.uniform(0, 0.02), a + 0.008, b - 0.008, skip[2], zt + r.uniform(-0.02, 0.03), "Wall",
                        jit=0.006)
                    continue
                zt = ztop((x0 + x1) / 2)
                box(m, x0 - r.uniform(0, 0.02), x1 + r.uniform(0, 0.02), a + 0.008, b - 0.008, 0.0,
                    zt + r.uniform(-0.03, 0.03), "Wall", jit=0.006)
            else:
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                zt = ztop((a + b) / 2)
                box(m, a + 0.008, b - 0.008, y0 - r.uniform(0, 0.02), y1 + r.uniform(0, 0.02), 0.0,
                    zt + r.uniform(-0.03, 0.03), "Wall", jit=0.006)
    dy0, dy1, dh = -0.5, 0.36, 1.9
    planks(hx - 0.07, hx, -hy, hy, True, skip=(dy0, dy1, dh))      # front, with the doorway
    planks(-hx, -hx + 0.07, -hy, hy, True)                         # back
    planks(-hx + 0.07, hx - 0.07, hy - 0.07, hy, False)            # sides
    planks(-hx + 0.07, hx - 0.07, -hy, -hy + 0.07, False)
    box(m, -hx + 0.07, hx - 0.07, -hy + 0.07, hy - 0.07, 0.0, 0.06, "Door")            # floor seen through the door
    for x in (-hx, hx):                                     # corner posts and rails
        for y in (-hy, hy):
            box(m, x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.0, ztop(x) + 0.02, "Door", jit=0.008)
    board(m, (hx, dy0 - 0.05, dh + 0.06), (hx, dy1 + 0.05, dh + 0.06), 0.14, 0.05, "Door")
    for y in (dy0 - 0.06, dy1 + 0.06):
        board(m, (hx, y, 0.0), (hx, y, dh + 0.1), 0.1, 0.05, "Door")
    # half-open door: planks, two battens and a brace, hinged on the -Y jamb
    with xf(m, loc=(hx + 0.04, dy0, 0.0), yaw=-58):
        wd = dy1 - dy0
        for i in range(4):
            box(m, -0.02, 0.03, wd * i / 4 + 0.006, wd * (i + 1) / 4 - 0.006, 0.04, dh - 0.03 - r.uniform(0, 0.03), "Door",
                jit=0.005)
        for z in (0.3, dh - 0.3):
            box(m, 0.03, 0.07, 0.04, wd - 0.04, z - 0.06, z + 0.06, "Door", jit=0.005)
        board(m, (0.05, 0.08, 0.38), (0.05, wd - 0.08, dh - 0.38), 0.1, 0.03, "Door")
    # window on the +Y side
    wx, wz = 0.05, 1.35
    box(m, wx - 0.3, wx + 0.3, hy - 0.01, hy + 0.04, wz - 0.25, wz + 0.25, "Glass")
    for z in (wz - 0.28, wz + 0.28):
        board(m, (wx - 0.38, hy + 0.02, z), (wx + 0.38, hy + 0.02, z), 0.1, 0.06, "Door", n=(0, 1, 0))
    for x in (wx - 0.33, wx + 0.33, wx):
        board(m, (x, hy + 0.02, wz - 0.25), (x, hy + 0.02, wz + 0.25), 0.1 if x != wx else 0.05, 0.06 if x != wx else 0.04,
              "Door", n=(0, 1, 0))
    # lean-to slate roof, high at the front
    slope(m, (-hx - 0.3, zb - 0.3 * (zf - zb) / (2 * hx)), (hx + 0.25, zf + 0.25 * (zf - zb) / (2 * hx)),
          -hy - 0.25, hy + 0.25, "Roof", rows=4, seg=0.9, butt=0.09, ext=0.0, ends_jit=0.04)
    board(m, (hx + 0.27, -hy - 0.27, zf + 0.06), (hx + 0.27, hy + 0.27, zf + 0.06), 0.2, 0.05, "Door")
    return [m.finish(), collision_box("SM_Cottage_Shed", (2 * hx - 0.04, 2 * hy - 0.04, zf), (0, 0, zf / 2))]


# ---- assets --------------------------------------------------------------------------------------------------------
P = mi
ASSETS = [
    Asset("SM_Cottage_Wall_Plain", build_wall_plain, {"Wall": P("PropPlaster"), "Trim": P("PropWoodMid"),
                                                      "Patch": P("PropStoneLight")}),
    Asset("SM_Cottage_Wall_Window", build_wall_window, {"Wall": P("PropPlaster"), "Trim": P("PropWoodMid"),
                                                        "Frame": P("PropTrimWhite"), "Glass": P("PropWindow"),
                                                        "Shutter": P("PropRoofTeal")}),
    Asset("SM_Cottage_Wall_Door", build_wall_door, {"Wall": P("PropPlaster"), "Trim": P("PropWoodMid"),
                                                    "Door": P("PropDoor"), "Knob": P("PropBrass")}),
    Asset("SM_Cottage_Wall_Brick", build_wall_brick, {"Wall": P("PropBrick"), "Mortar": P("PropStoneLight")}),
    Asset("SM_Cottage_Wall_Timber", build_wall_timber, {"Wall": P("PropPlasterWhite"), "Trim": P("PropWoodDark")}),
    Asset("SM_Cottage_Plinth", build_plinth, {"Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid")}),
    Asset("SM_Cottage_Roof_Gable", build_roof_gable, {"Roof": P("PropRoofRed"), "Ridge": P("PropWoodDark")}),
    Asset("SM_Cottage_Roof_End", build_roof_end, {"Wall": P("PropPlaster"), "Trim": P("PropWoodMid"),
                                                  "Glass": P("PropWindow")}),
    Asset("SM_Cottage_Chimney", build_chimney, {"Stone": P("PropStoneLight"), "Cap": P("PropStoneMid"),
                                                "Pot": P("PropClay")}),
    Asset("SM_Cottage_Dormer", build_dormer, {"Wall": P("PropPlaster"), "Roof": P("PropRoofRed"),
                                              "Glass": P("PropWindow"), "Frame": P("PropTrimWhite")}),
    Asset("SM_Cottage_Porch", build_porch, {"Post": P("PropWoodLight"), "Roof": P("PropRoofRed"),
                                            "Step": P("PropStoneLight")}),
    Asset("SM_Cottage_WindowBox", build_windowbox, {"Box": P("PropWoodMid"), "Leaf": P("PropLeafMid"),
                                                    "Flower": P("PropFlowerRed")}),
    Asset("SM_Cottage_House_A", build_house_a, {
        "Wall": P("PropPlaster"), "Trim": P("PropWoodMid"), "Frame": P("PropTrimWhite"), "Roof": P("PropRoofRed"),
        "Door": P("PropDoor"), "Glass": P("PropWindow"), "Shutter": P("PropRoofTeal"), "Stone": P("PropStoneLight"),
        "StoneDark": P("PropStoneMid"), "Leaf": P("PropLeafMid"), "Flower": P("PropFlowerRed")}),
    Asset("SM_Cottage_House_B", build_house_b, {
        "Wall": P("PropPlasterWhite"), "Trim": P("PropWoodDark"), "Roof": P("PropRoofBlue"), "Door": P("PropDoor"),
        "Glass": P("PropWindow"), "Shutter": P("PropRed"), "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"),
        "Leaf": P("PropLeafMid"), "Flower": P("PropFlowerYellow")}),
    Asset("SM_Cottage_House_C", build_house_c, {
        "Wall": P("PropPlaster"), "Trim": P("PropWoodMid"), "Frame": P("PropTrimWhite"), "Roof": P("PropThatch"),
        "Ridge": P("PropSandDark"), "Door": P("PropDoor"), "Glass": P("PropWindow"), "Shutter": P("PropRoofTeal"),
        "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"), "Leaf": P("PropLeafMid"),
        "Flower": P("PropFlowerPurple")}),
    Asset("SM_Cottage_Shed", build_shed, {"Wall": P("PropWoodLight"), "Roof": P("PropRoofSlate"), "Door": P("PropWoodDark"),
                                          "Glass": P("PropWindow")}),
]

NO_COLLISION = ["SM_Cottage_WindowBox"]
