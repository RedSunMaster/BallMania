"""Town pack: village town-centre buildings (shops, tavern, clock tower, terraces, market hall, chapel, bandstand,
gate arch, statue). General purpose: back-garden backdrops, harvest fair, railway town, coast village, station town,
board-game towns, street minigames. Front faces +X. Built from the SAME helpers as props_cottage (walls, windows,
doors, plinths, shingle roofs, gables, chimneys), so plaster, timber, plinth heights and roof courses match the
SM_Cottage_* pieces and they mix in one street. Ground storey 3 m, upper storeys 2.6 to 2.8 m. Upper floors are
jettied and twisted a little (like SM_Cottage_House_B). Arcades and archways leave well over 1 m for a ball.

  * SM_Town_Shop_Bakery    6.2 x 6.3 x 8.6   two-storey bakery 4 x 4.4 m, timber-framed jettied upper floor, gable to
                                            the street, open bay window of loaves, red/white striped awning, blank
                                            hanging sign board (decal). Pivot: base centre. 4 UCX hulls (ground, upper,
                                            roof, bay); awning and sign have none.
  * SM_Town_Shop_General   6.2 x 5.5 x 7.7   general store: brick front with a stepped parapet hiding a low slate roof,
                                            teal shopfront (fascia board for a decal, display windows, glazed door),
                                            plaster sides, crates of apples and barrels on a 0.15 m stone step.
                                            Pivot: base centre. 5 UCX hulls (body, roof, crates, barrels, step).
  * SM_Town_Tavern         7.5 x 7.0 x 11.8 three-storey jettied tavern (each floor overhangs the one below at front
                                            and sides by 0.55 m / 0.25 m), warm lit windows, door lanterns, brass-framed
                                            swinging pub sign on an iron bracket. Pivot: base centre.
                                            4 UCX hulls (3 storeys, roof).
  * SM_Town_ClockTower     4.2 x 4.2 x 15.5 stone town-square tower: plinth, quoined shaft with an arched door,
                                            four clock faces (10:10), open belfry with a brass bell, flared teal spire.
                                            Pivot: base centre. 2 UCX hulls (shaft, spire).
  * SM_Town_Terrace_A      6.1 x 3.0 x 9.0   narrow terraced townhouse in plaster, slate roof, sash windows, panelled
                                            blue door up a two-step stoop (0.18 m steps). Party walls flush at
                                            y = +-1.5 (roof cut flush; only the ridge cap runs 5 cm past each
                                            joint and overlaps its neighbour's): place copies every 3 m along Y.
                                            Pivot: base centre of the 4.8 m deep body (front face at x = +2.4).
                                            2 UCX hulls (body, roof).
  * SM_Town_Terrace_B      6.1 x 3.0 x 9.3   same footprint in brick with a white band course, dormer, red roof, green
                                            door. Mixes with A in one row. 2 UCX hulls (body, roof).
  * SM_Town_Corner_House   7.1 x 7.0 x 8.3   L-shaped two-storey house that turns a street corner: fronts on +X and +Y,
                                            arms 4.8 m deep (terrace depth) and 6.3 m long, cross-gabled red roof
                                            (the +Y arm's ridge dies into the +X arm's roof). Pivot: base at the
                                            INNER (yard) corner; the outer corner is at (4.8, 4.8), party walls at
                                            y = -1.5 and x = -1.5. A terrace centred at (2.4, -3.0) yaw 0 continues the
                                            +X front; one centred at (-3.0, 2.4) yaw 90 continues the +Y front.
                                            3 UCX hulls (arm 1, arm 2, roof).
  * SM_Town_MarketHall     7.1 x 9.8 x 10.8  upper hall on a warm stone arcade (two arches each long side, one each
                                            end, 3.1 m crowns, 2.5 to 3 m clear between pillars), timber-framed hall,
                                            red roof, ridge lantern with a vane. Pivot: base centre. 8 UCX hulls
                                            (6 pillars, upper hall, roof) so the arcade stays open.
  * SM_Town_Chapel         9.2 x 6.4 x 12.5 small stone chapel, nave along X, arched door and rose window on +X,
                                            lit arched side windows between buttresses, slate roof, white belfry
                                            with louvres and a slate spire on the front of the ridge.
                                            Pivot: base centre of the nave. 4 UCX hulls (nave, roof, steeple, step).
  * SM_Town_Bandstand      5.3 x 5.3 x 5.7   octagonal bandstand: 0.2 m step ring round a 0.4 m deck (ball-climbable
                                            from any side), thin white posts, yellow fascia with scalloped valance,
                                            concave roof in teal and white panels, finial. Pivot: base centre.
                                            10 UCX hulls (deck, roof, one thin box per post).
  * SM_Town_Archway        4.6 x 6.5 x 9.2   stone gate arch with a timber-framed room on top, gables to the street.
                                            Opening runs along X: 2.8 m wide, 3.4 m crown. Plinth course and impost
                                            band wrap both legs. Pivot: base centre.
                                            3 UCX hulls (two legs, top).
  * SM_Town_Statue         2.3 x 2.3 x 3.9   two-step stone plinth and pedestal with a plaque, bronze ball
                                            (PropTownBronze) in a big tipped black top hat and bow tie. Pivot: base centre. 1 UCX hull.
"""
import math
from mathutils import Vector
from kit_lib import *
from props_palette import mi
from magma import hull, blob
from dock import loft, beam
from props_cottage import (mesh, xf, fx, box, cblock, board, yz_prism, xz_prism, wall_body, wall_trim, window,
                           wall_window, wall_timber, door, plinth, roof_gable, roof_hull_pts, gable, round_window,
                           chimney, dormer, STOREY, THICK, SLOPE)

# TUNE
UPPER = 2.8            # upper storey height, m
JETTY = 0.3            # how far an upper floor overhangs the one below, m
TWIST = 1.6            # degrees an upper floor is twisted on its floor (hand-built look)
TER_D, TER_W = 4.8, 3.0  # terrace body depth (x) and width (y, the tiling step)
TER_SLOPE = 0.85       # terrace / corner house roof pitch (rise per metre)
STOOP = 0.18           # height of each stoop step (two steps)
AWN_Z, AWN_OUT = 2.72, 1.55   # bakery awning height at the wall and reach
ARCADE_TOP = 3.4       # market hall: top of the stone arcade
BAND_DECK = 0.4        # bandstand deck height (under the 0.45 m step limit), step ring at half


# ---- helpers ---------------------------------------------------------------------------------------------------------
def holes_wall(m, L, z0w, z1w, holes, T=THICK, slot="Wall", lean=True):
    """Wall slab from z0w to z1w along Y (outer face x = 0) with openings that do not overlap in Y:
    ("rect", y0, y1, z0, z1) or ("arch", y0, y1, spring, z0)."""
    ys = -L / 2
    for h in sorted(holes, key=lambda h: h[1]):
        a, b = h[1], h[2]
        if a > ys + 1e-4:
            box(m, -T, 0, ys, a, z0w, z1w, slot, lean=lean)
        if h[0] == "rect":
            z0, z1 = h[3], h[4]
            if z0 > z0w + 1e-4:
                box(m, -T, 0, a, b, z0w, z0, slot, lean=lean)
            if z1 < z1w - 1e-4:
                box(m, -T, 0, a, b, z1, z1w, slot, lean=lean)
        else:
            zs, z0 = h[3], h[4]
            if z0 > z0w + 1e-4:
                box(m, -T, 0, a, b, z0w, z0, slot, lean=lean)
            r, yc = (b - a) / 2, (a + b) / 2
            prof = [(b, zs), (b, z1w), (a, z1w), (a, zs)]
            prof += [(yc + r * math.cos(math.radians(g)), zs + r * math.sin(math.radians(g))) for g in (150, 120, 90, 60, 30)]
            yz_prism(m, prof, -T, 0, slot, lean=lean)
        ys = b
    if ys < L / 2 - 1e-4:
        box(m, -T, 0, ys, L / 2, z0w, z1w, slot, lean=lean)


def arch_pts(yc, r, zs, a0=0, a1=180, n=6):
    return [(yc + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), zs + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def arch_frame(m, yc, w, z0, zs, slot, fw=0.14, x0=-0.03, x1=0.08, n=5):
    """Inverted-U frame round an arched opening (outer face of a wall at x = 0)."""
    r0, r1 = w / 2 - 0.02, w / 2 + fw
    outer = [(yc + r1, z0)] + arch_pts(yc, r1, zs, 0, 180, n) + [(yc - r1, z0)]
    inner = [(yc - r0, z0)] + arch_pts(yc, r0, zs, 180, 0, n) + [(yc + r0, z0)]
    yz_prism(m, outer + inner, x0, x1, slot)


def arch_glass(m, yc, w, z0, zs, slot, x0=-0.2, x1=-0.12, n=5):
    r = w / 2
    prof = [(yc - r, z0), (yc + r, z0)] + arch_pts(yc, r, zs, 0, 180, n)[:-1] + [(yc - r, zs)]
    yz_prism(m, prof, x0, x1, slot)


def run(m, loc, yaw, length, fns, H, base=0.0, plinths=False):
    """A straight wall run: modules (callables fn(m, L, H)) placed along the wall's local Y, outer face local x = 0."""
    L = length / len(fns)
    with xf(m, loc=loc, yaw=yaw):
        for i, fn in enumerate(fns):
            with xf(m, loc=(0, -length / 2 + L * (i + 0.5), base)):
                fn(m, L, H)
                if plinths and not getattr(fn, "noplinth", False):
                    plinth(m, L + 0.2)


def walls4(m, D, W, front, back, right, left, H, base=0.0, plinths="", cx=0.0, cy=0.0):
    """Walls round a D (x) by W (y) box centred on (cx, cy); each side has its own module list (and module length)."""
    sides = (("f", front, (cx + D / 2, cy), 0, W), ("b", back, (cx - D / 2, cy), 180, W),
             ("r", right, (cx, cy + W / 2), 90, D), ("l", left, (cx, cy - W / 2), -90, D))
    for key, fns, (x, y), yaw, length in sides:
        if fns:
            run(m, (x, y, 0), yaw, length, fns, H, base, key in plinths)


def plain(m, L, H):
    wall_body(m, L, H)
    wall_trim(m, L, H)


def bare(m, L, H):
    wall_body(m, L, H)


def timber(m, L, H):
    wall_timber(m, L, H)


def win(**kw):
    def fn(m, L, H):
        wall_window(m, L, H, **kw)
    return fn


def box_pts(x0, x1, y0, y1, z0, z1, inset=0.03):
    return [(x, y, z) for x in (x0 + inset, x1 - inset) for y in (y0 + inset, y1 - inset) for z in (z0, z1)]


def yaw_pts(pts, yaw, loc=(0, 0, 0)):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return [(loc[0] + x * c - y * s, loc[1] + x * s + y * c, loc[2] + z) for x, y, z in pts]


def tri_wall(m, W, rise, slot, T=THICK):
    """Plain gable triangle in any slot (outer face x = 0, base z = 0)."""
    yz_prism(m, [(-W / 2, 0.0), (W / 2, 0.0), (0.0, rise)], -T, 0.0, slot)


def jetty_floor(m, x0, x1, y0, y1, z, joists_front=True):
    """Floor beam frame of a jettied storey plus joist ends poking out under the front."""
    box(m, x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z - 0.16, z + 0.04, "Timber", jit=0.01)
    if joists_front:
        y = y0 + 0.2
        while y < y1 - 0.1:
            box(m, x1 - 0.55, x1 + 0.12, y - 0.07, y + 0.07, z - 0.32, z - 0.14, "Timber", jit=0.012)
            y += 1.1


def town_door(m, yc, w, zs, z0=0.0, panels=True):
    """Panelled town door with an arched fanlight, white arch frame, brass knob. Opening ("arch", ..., zs, z0)."""
    r = w / 2
    box(m, -0.2, -0.12, yc - r, yc + r, z0, zs, "Door", lean=True)
    arch_glass(m, yc, w, zs - 0.02, zs, "Glass", x0=-0.2, x1=-0.13)
    board(m, (fx(zs) - 0.12, yc - r, zs), (fx(zs) - 0.12, yc + r, zs), 0.1, 0.05, "Frame")
    if panels:
        for (za, zb) in ((z0 + 0.15, z0 + 0.7), (z0 + 0.85, zs - 0.15)):
            for sy in (-1, 1):
                y = yc + sy * r * 0.48
                box(m, -0.12, -0.08, y - r * 0.32, y + r * 0.32, za, zb, "Door", lean=True)
    hull(m, blob(m.rnd, (fx(z0 + 1.0) - 0.07, yc + r * 0.6, z0 + 1.0), (0.06, 0.06, 0.06), n=8, rough=0.05), "Knob")
    arch_frame(m, yc, w, z0, zs, "Frame")
    zk = zs + r + 0.14
    cblock(m, fx(zk) - 0.03, fx(zk) + 0.12, yc - 0.13, yc + 0.13, zk - 0.24, zk + 0.06, "Frame", ch=0.04)


def stoop(m, yc, w, n=2, rise=STOOP, run_=0.3):
    for i in range(n):
        cblock(m, -0.05, run_ * (n - i) + 0.05, yc - w / 2 - 0.05 * (n - i), yc + w / 2 + 0.05 * (n - i),
               0.0, rise * (i + 1), "Stone", ch=0.04, jit=0.01)


def quoins(m, y, z0, z1, side, slot, size=0.34, course=0.32):
    """Alternating corner stones up the edge y of a wall face (side = +1/-1: which way the face runs from y)."""
    z, k = z0, 0
    while z < z1 - 0.15:
        h = min(course, z1 - z)
        ln = size if k % 2 == 0 else size * 0.6
        ya, yb = sorted((y, y - side * ln))
        cblock(m, fx(z) - 0.04, fx(z) + 0.05, ya - 0.02, yb + 0.02, z + 0.02, z + h - 0.02, slot, ch=0.035, jit=0.008)
        z += h
        k += 1


def brick_bits(m, y0, y1, z0, z1, n, slot="Wall"):
    """A few proud bricks scattered on a brick slab so it reads as brick from the camera without 600 tris a wall."""
    r = m.rnd
    for _ in range(n):
        y, z = r.uniform(y0 + 0.2, y1 - 0.2), r.uniform(z0 + 0.15, z1 - 0.15)
        for k in range(r.randint(1, 3)):
            yy = y + (k - 1) * 0.27 + (0.13 if k % 2 else 0.0)
            zz = z + (k % 2) * 0.12
            if y0 < yy - 0.12 and yy + 0.12 < y1:
                cblock(m, fx(zz) - 0.03, fx(zz) + 0.035, yy - 0.12, yy + 0.12, zz - 0.05, zz + 0.05, slot, ch=0.02)


# ---- bakery ----------------------------------------------------------------------------------------------------------
def loaves(m, x0, x1, y0, y1, z):
    """A shelf of loaves: round cobs, long loaves and a baguette, faceted lumps."""
    r = m.rnd
    y = y0 + 0.16
    k = 0
    while y < y1 - 0.14:
        kind = k % 3
        x = r.uniform(x0 + 0.12, x1 - 0.14)
        if kind == 0:      # round cob
            rr = r.uniform(0.16, 0.19)
            hull(m, blob(r, (x, y, z + rr * 0.55), (rr, rr, rr * 0.75), n=11, rough=0.06, zmin=z), "Bread")
            y += rr * 2 + 0.01
        elif kind == 1:    # long loaf across the shelf (along x)
            hull(m, blob(r, (x, y, z + 0.1), (0.24, 0.12, 0.12), n=11, rough=0.06, zmin=z), "Bread")
            y += 0.25
        else:              # tin loaf: chunky block with a domed top
            cblock(m, x - 0.15, x + 0.15, y - 0.12, y + 0.12, z, z + 0.2, "Bread", ch=0.07, jit=0.012)
            y += 0.27
        k += 1


def bakery_front(m, L, H):
    ya, yb = -1.85, -0.25            # bay opening
    zb0, zb1 = 0.55, 2.1
    dy, dw, dzs = 1.15, 1.05, 1.45    # door centre, width, spring
    holes_wall(m, L, 0, H, [("rect", ya, yb, zb0, zb1), ("arch", dy - dw / 2, dy + dw / 2, dzs, 0.0)])
    wall_trim(m, L, H)
    door(m, dy, dw, dzs, H)
    # bay: canted box with an open display front (glass would hide the bread), loaves on two shelves
    out, cant = 0.65, 0.32
    foot = [(-0.05, ya - 0.05), (out, ya + cant), (out, yb - cant), (-0.05, yb + 0.05)]
    rings = lambda z, grow=0.0: [(x + (grow if x > 0 else 0), y + (grow if y > (ya + yb) / 2 else -grow), z) for x, y in foot]
    for z0, z1, slot, g in ((0.0, zb0 - 0.06, "Timber", 0.0), (zb0 - 0.06, zb0, "Frame", 0.05),
                            (zb1, zb1 + 0.16, "Timber", 0.04)):
        a, b = add_ring(m, rings(z0, g)), add_ring(m, rings(z1, g))
        bridge(m, a, b, slot)
        cap(m, a, slot, up=False)
        cap(m, b, slot)
    box(m, -0.3, -0.24, ya, yb, zb0, zb1, "Timber", lean=False)                      # dark back of the display
    hull(m, [(x, y, zb1 + 0.16) for x, y in [(-0.02, ya - 0.1), (out + 0.1, ya + cant), (out + 0.1, yb - cant),
                                              (-0.02, yb + 0.1)]] + [(-0.02, ya - 0.1, zb1 + 0.42),
                                                                     (-0.02, yb + 0.1, zb1 + 0.42)], "Roof")
    for x, y in foot[1:3]:
        board(m, (x, y, zb0), (x, y, zb1), 0.09, 0.07, "Frame")
    for y in (ya, yb):
        board(m, (0.0, y, zb0), (0.0, y, zb1), 0.1, 0.06, "Frame")
    zs = zb0 + 0.68
    cblock(m, -0.26, out - 0.08, ya + 0.08, yb - 0.08, zs - 0.04, zs, "Frame", ch=0.015)  # middle shelf
    loaves(m, -0.24, out - 0.05, ya + 0.08, yb - 0.08, zb0)
    loaves(m, -0.24, out - 0.15, ya + 0.15, yb - 0.15, zs)
    # striped awning over bay and door, scalloped valance, two iron stays
    n = 8
    y0, y1 = -L / 2 + 0.05, L / 2 - 0.05
    zt, zf = AWN_Z, AWN_Z - 0.38
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        sl = "Awning" if i % 2 == 0 else "Stripe"
        xz_prism(m, [(0.02, zt), (AWN_OUT, zf), (AWN_OUT, zf + 0.06), (0.02, zt + 0.06)], a, b, sl)
        mid = (a + b) / 2
        yz_prism(m, [(a, zf + 0.04), (a, zf - 0.17), (mid, zf - 0.27), (b, zf - 0.17), (b, zf + 0.04)],
                 AWN_OUT - 0.03, AWN_OUT + 0.03, sl, lean=False, fill=False)
    for y in (y0 + 0.1, y1 - 0.1):
        beam(m, (0.02, y, zf - 0.6), (AWN_OUT - 0.1, y, zf + 0.02), 0.025, "Iron", n=4)


def build_bakery():
    m = mesh("SM_Town_Shop_Bakery", ["Wall", "Timber", "Frame", "Window", "Roof", "Door", "Awning", "Stripe", "Bread",
                                     "Stone", "StoneDark", "Sign", "Iron"], seed=501,
             alias={"Trim": "Timber", "Glass": "Window", "Ridge": "Timber", "Knob": "Iron", "Shutter": "Awning",
                    "Pot": "Roof", "Cap": "StoneDark", "Patch": "Stone"})
    D, W = 4.0, 4.4
    walls4(m, D, W, [bakery_front], [plain], [plain], [win(shutters=False)], STOREY, plinths="brl")
    z1 = STOREY + 0.04
    x0, x1, y0, y1 = -D / 2, D / 2 + JETTY, -W / 2 - 0.15, W / 2 + 0.15
    D1, W1, cx = x1 - x0, y1 - y0, (x0 + x1) / 2
    s = 0.85
    rise = s * W1 / 2
    with xf(m, yaw=TWIST, rx=-1.2, about=(0, 0, STOREY)):
        jetty_floor(m, x0, x1, y0, y1, z1)
        walls4(m, D1, W1, [win(shutters=True), win(shutters=True)], [plain], [timber], [timber], UPPER, base=z1, cx=cx)
        zt = z1 + UPPER
        with xf(m, loc=(x1 + fx(UPPER), 0, zt)):
            gable(m, W1, rise, rad=0.36)
        with xf(m, loc=(x0 - fx(UPPER), 0, zt), yaw=180):
            gable(m, W1, rise, rad=0)
        length = D1 + 0.8
        with xf(m, loc=(cx, 0, zt), yaw=90):
            roof_gable(m, W1, length, s=s, ov=0.5, seg=2.4, barge=True, ends_jit=0.05)
        yc = -1.2
        with xf(m, loc=(x0 + 0.9, yc, zt + s * (W1 / 2 - abs(yc)) - 0.45)):
            chimney(m, 2.0)
        # hanging sign: iron arm out from the upper front, blank board for a decal
        ys, za = W1 / 2 - 0.3, z1 + 1.75
        xw = x1 + fx(1.75)
        beam(m, (xw - 0.05, ys, za), (xw + 1.0, ys, za), 0.035, "Iron", n=4)
        beam(m, (xw - 0.05, ys, za - 0.45), (xw + 0.6, ys, za - 0.02), 0.025, "Iron", n=4)
        hull(m, blob(m.rnd, (xw + 1.0, ys, za), (0.05, 0.05, 0.05), n=6, rough=0.0), "Iron")
        for x in (xw + 0.3, xw + 0.85):
            beam(m, (x, ys, za), (x, ys, za - 0.2), 0.015, "Iron", n=4)
        cblock(m, xw + 0.18, xw + 0.97, ys - 0.045, ys + 0.045, za - 0.85, za - 0.2, "Sign", ch=0.03)
        for zz in (za - 0.88, za - 0.2):
            board(m, (xw + 0.15, ys, zz), (xw + 1.0, ys, zz), 0.06, 0.06, "Timber", n=(0, 0, 1), back=0.03)
    ground = box_pts(-D / 2, D / 2, -W / 2, W / 2, 0.0, STOREY)
    upper = yaw_pts(box_pts(x0, x1, y0, y1, STOREY - 0.15, z1 + UPPER), TWIST)
    roof = yaw_pts([(-y + cx, x, z + z1 + UPPER) for x, y, z in roof_hull_pts(W1, length, s=s, ov=0.5)], TWIST)
    # the canted bay stands on the ground: give it its own hull so a ball can't roll into the loaves
    bay = [(D / 2 + x, y, z) for x, y in ((-0.05, -1.88), (0.62, -1.55), (0.62, -0.55), (-0.05, -0.22))
           for z in (0.0, 2.4)]
    return [m.finish()] + collision_hulls("SM_Town_Shop_Bakery", [ground, upper, roof, bay])


# ---- general store ---------------------------------------------------------------------------------------------------
def crate(m, x, y, z, s=0.5, yaw=0.0, fruit=True):
    with xf(m, loc=(x, y, z), yaw=yaw):
        cblock(m, -s / 2, s / 2, -s / 2, s / 2, 0.0, s * 0.8, "Crate", ch=0.03, jit=0.01)
        for sy in (-1, 1):
            board(m, (s / 2, sy * (s / 2 - 0.04), 0.02), (s / 2, sy * (s / 2 - 0.04), s * 0.8 - 0.02), 0.07, 0.03, "Barrel")
        board(m, (s / 2, -s / 2, s * 0.4), (s / 2, s / 2, s * 0.4), 0.08, 0.03, "Barrel")
        if fruit:
            for k in range(3):
                hull(m, blob(m.rnd, ((k - 1) * s * 0.28, m.rnd.uniform(-0.08, 0.08), s * 0.8),
                             (s * 0.18, s * 0.3, 0.09), n=10, rough=0.15), "Fruit")


def barrel(m, x, y, z=0.0, h=0.75, r=0.27):
    loft(m, 8, [(r * 0.85, z, "Barrel"), (r, z + h * 0.3, "Barrel"), (r, z + h * 0.7, "Barrel"), (r * 0.85, z + h, "Barrel")],
         centre=(x, y), turn=22.5)
    for zz in (z + h * 0.18, z + h * 0.82):
        loft(m, 8, [(r * 0.96, zz - 0.04, "Band"), (r * 0.96, zz + 0.04, "Band")], centre=(x, y), turn=22.5)


def general_front(m, L, H):
    """Brick facade up to the parapet. H is the eaves height; the parapet rises above it."""
    hw = L / 2
    zf = 2.5                                    # top of the shopfront opening
    holes_wall(m, L, 0, zf, [("rect", -1.9, 1.9, 0.0, zf)], lean=False)
    zu = H
    holes_wall(m, L, zf, zu, [("rect", -1.45, -0.75, 3.55, 4.95), ("rect", 0.75, 1.45, 3.55, 4.95)], lean=False)
    para = [(-hw, zu), (hw, zu), (hw, zu + 0.65), (1.45, zu + 0.65), (1.45, zu + 1.0), (0.72, zu + 1.0),
            (0.72, zu + 1.45), (-0.72, zu + 1.45), (-0.72, zu + 1.0), (-1.45, zu + 1.0), (-1.45, zu + 0.65), (-hw, zu + 0.65)]
    yz_prism(m, para, -THICK, 0.0, "Wall", lean=False)
    # copings on every flat step of the parapet, cornice band under it, date plaque
    for a, b, z in ((-hw, -1.45, zu + 0.65), (1.45, hw, zu + 0.65), (-1.45, -0.72, zu + 1.0), (0.72, 1.45, zu + 1.0),
                    (-0.72, 0.72, zu + 1.45)):
        cblock(m, -THICK - 0.06, 0.09, a - 0.05, b + 0.05, z, z + 0.13, "Trim", ch=0.04)
    cblock(m, -0.02, 0.16, -hw - 0.04, hw + 0.04, zu - 0.2, zu, "Trim", ch=0.05)
    yz_prism(m, [(0.33 * math.cos(2 * math.pi * i / 10), zu + 0.98 + 0.33 * math.sin(2 * math.pi * i / 10)) for i in range(10)],
             -0.05, 0.06, "Sign", lean=False, fill=False)
    for sy in (-1, 1):
        quoins(m, sy * hw, zf + 0.6, zu - 0.2, sy, "Trim")
    brick_bits(m, -hw, hw, zf + 0.6, zu - 0.3, 5)
    brick_bits(m, -hw, hw, zu + 0.05, zu + 0.6, 2)
    # upper sash windows with white lintels
    for yc in (-1.1, 1.1):
        window(m, yc, 3.55, 0.7, 1.4, tilt=m.rnd.uniform(-1.5, 1.5), lean=False)
        cblock(m, -0.02, 0.1, yc - 0.55, yc + 0.55, 5.03, 5.25, "Trim", ch=0.03)
    # teal shopfront: pilasters, fascia (blank for a decal), cornice, stall risers, glass, glazed door
    for y in (-2.0, 2.0):
        cblock(m, -0.05, 0.12, y - 0.16, y + 0.16, 0.0, zf, "Sign", ch=0.03)
        cblock(m, -0.05, 0.18, y - 0.21, y + 0.21, zf - 0.02, zf + 0.6, "Sign", ch=0.04)
    cblock(m, -0.05, 0.14, -1.85, 1.85, zf - 0.02, zf + 0.55, "Sign", ch=0.04)
    cblock(m, -0.05, 0.24, -hw - 0.06, hw + 0.06, zf + 0.55, zf + 0.68, "Trim", ch=0.04)
    for sy in (-1, 1):
        ya, yb = sorted((sy * 0.6, sy * 1.9))
        box(m, -0.16, -0.02, ya, yb, 0.0, 0.55, "Sign", lean=False)
        cblock(m, -0.16, 0.02, ya - 0.02, yb + 0.02, 0.52, 0.6, "Trim", ch=0.02)
        box(m, -0.2, -0.12, ya, yb, 0.6, zf, "Window", lean=False)
        yc = (ya + yb) / 2
        board(m, (-0.12, yc, 0.6), (-0.12, yc, zf), 0.07, 0.05, "Sign")
        board(m, (-0.12, ya, 1.95), (-0.12, yb, 1.95), 0.06, 0.05, "Sign")
        board(m, (-0.1, sy * 0.58, 0.0), (-0.1, sy * 0.58, zf), 0.13, 0.08, "Sign")
    box(m, -0.3, -0.22, -0.55, 0.55, 0.0, 2.1, "Door", lean=False)
    box(m, -0.22, -0.18, -0.38, 0.38, 1.05, 1.9, "Window", lean=False)
    box(m, -0.3, -0.22, -0.55, 0.55, 2.1, zf, "Window", lean=False)
    board(m, (-0.2, -0.55, 2.12), (-0.2, 0.55, 2.12), 0.08, 0.05, "Sign")
    hull(m, blob(m.rnd, (-0.17, 0.38, 1.0), (0.05, 0.05, 0.05), n=8, rough=0.05), "Band")


def build_general():
    m = mesh("SM_Town_Shop_General", ["Wall", "Side", "Trim", "Roof", "Window", "Sign", "Door", "Stone", "Crate", "Barrel",
                                      "Band", "Fruit"], seed=502,
             alias={"Glass": "Window", "Frame": "Trim", "Ridge": "Trim", "Pot": "Roof", "Cap": "Trim",
                    "StoneDark": "Stone"})
    D, W = 4.4, 4.4
    HE = STOREY + UPPER                         # eaves height 5.8
    with xf(m, loc=(D / 2, 0, 0)):
        general_front(m, W, HE)
    # plaster sides and back (lean like the cottages), roof gable to the street hidden behind the parapet
    for sy in (-1, 1):
        with xf(m, loc=(0, sy * W / 2, 0), yaw=90 * sy):
            box(m, -THICK, 0, -D / 2, D / 2 - 0.05, 0, HE, "Side", lean=True)
            board(m, (fx(STOREY), -D / 2, STOREY), (fx(STOREY), D / 2 - 0.05, STOREY), 0.16, 0.06, "Trim")
            plinth(m, D)
        with xf(m, loc=(D / 2 - 0.25, sy * (W / 2 + 0.1), 0)):
            beam(m, (0, 0, 0.05), (0, 0, HE - 0.1), 0.05, "Band", n=6)
    with xf(m, loc=(-D / 2, 0, 0), yaw=180):
        holes_wall(m, W, 0, HE, [("rect", -0.4, 0.4, 3.75, 4.85)], slot="Side")
        window(m, 0.0, 3.75, 0.8, 1.1, tilt=1.0)
        plinth(m, W + 0.2)
    s = 0.5
    rise = s * W / 2
    with xf(m, loc=(-D / 2 - fx(HE), 0, HE), yaw=180):
        tri_wall(m, W, rise, "Side")
    length = D + 0.25
    with xf(m, loc=(-0.25 - 0.125, 0, HE), yaw=90):
        roof_gable(m, W, length, s=s, ov=0.35, seg=2.6, barge=False, ends_jit=0.0)
    with xf(m, loc=(-1.2, -1.0, HE + s * (W / 2 - 1.0) - 0.35)):
        chimney(m, 1.5)
    # step, crates of apples, barrels
    cblock(m, D / 2 - 0.05, D / 2 + 0.75, -W / 2 - 0.05, W / 2 + 0.05, 0.0, 0.15, "Stone", ch=0.04, jit=0.01)
    crate(m, D / 2 + 0.42, 1.45, 0.15, yaw=4)
    crate(m, D / 2 + 0.4, 1.4, 0.55, s=0.44, yaw=-9)
    crate(m, D / 2 + 0.98, 1.0, 0.0, s=0.42, yaw=15)
    barrel(m, D / 2 + 0.45, -1.55, 0.15)
    barrel(m, D / 2 + 0.42, -1.0, 0.15, h=0.6, r=0.23)
    body = box_pts(-D / 2, D / 2, -W / 2, W / 2, 0.0, HE + 0.6)
    roof = [(-y - 0.375, x, z + HE) for x, y, z in roof_hull_pts(W, length, s=s, ov=0.35)]
    crates = box_pts(D / 2 + 0.15, D / 2 + 1.2, 0.75, 1.72, 0.0, 0.95)
    barrels = box_pts(D / 2 + 0.17, D / 2 + 0.73, -1.85, -0.75, 0.0, 0.9)
    step = box_pts(D / 2, D / 2 + 0.73, -W / 2 - 0.03, W / 2 + 0.03, 0.0, 0.14, inset=0.0)
    return [m.finish()] + collision_hulls("SM_Town_Shop_General", [body, roof, crates, barrels, step])


# ---- tavern ----------------------------------------------------------------------------------------------------------
def tavern_front(m, L, H):
    dw, dzs = 1.15, 1.6
    holes = [("arch", -dw / 2, dw / 2, dzs, 0.0)]
    for yc in (-1.55, 1.55):
        holes.append(("rect", yc - 0.42, yc + 0.42, 0.85, 1.95))
    holes_wall(m, L, 0, H, holes)
    wall_trim(m, L, H)
    door(m, 0.0, dw, dzs, H)
    for yc in (-1.55, 1.55):
        window(m, yc, 0.85, 0.84, 1.1, tilt=m.rnd.uniform(-2, 2))
        plinth_seg = 1.3
        with xf(m, loc=(0, yc, 0)):
            plinth(m, plinth_seg)
    for yc in (-0.95, 0.95):     # lanterns either side of the door
        with xf(m, loc=(fx(2.1) + 0.05, yc, 2.1)):
            beam(m, (0, 0, 0), (0.22, 0, 0), 0.025, "Iron", n=4)
            loft(m, 4, [(0.1, -0.32, "Iron"), (0.12, -0.28, "Window"), (0.12, -0.05, "Iron"), (0.04, 0.05, "Iron")],
                 centre=(0.24, 0), turn=45)


def pub_sign(m, xw, ys, za):
    beam(m, (xw - 0.05, ys, za), (xw + 1.25, ys, za), 0.04, "Iron", n=4)
    beam(m, (xw - 0.05, ys, za - 0.55), (xw + 0.75, ys, za - 0.02), 0.03, "Iron", n=4)
    hull(m, blob(m.rnd, (xw + 1.25, ys, za), (0.06, 0.06, 0.06), n=6, rough=0.0), "Brass")
    with xf(m, rx=6, about=(xw + 0.7, ys, za)):
        for x in (xw + 0.32, xw + 1.08):
            beam(m, (x, ys, za), (x, ys, za - 0.18), 0.015, "Iron", n=4)
        cblock(m, xw + 0.2, xw + 1.2, ys - 0.05, ys + 0.05, za - 1.05, za - 0.18, "Sign", ch=0.03)
        for zz in (za - 1.08, za - 0.17):
            board(m, (xw + 0.16, ys, zz), (xw + 1.24, ys, zz), 0.07, 0.07, "Brass", n=(0, 0, 1), back=0.035)
        for x in (xw + 0.18, xw + 1.22):
            board(m, (x, ys, za - 1.08), (x, ys, za - 0.17), 0.07, 0.07, "Brass", n=(1, 0, 0), back=0.035)


def build_tavern():
    m = mesh("SM_Town_Tavern", ["Wall", "Timber", "Roof", "Window", "Door", "Stone", "StoneDark", "Sign", "Brass", "Iron"],
             seed=503, alias={"Trim": "Timber", "Frame": "Timber", "Glass": "Window", "Ridge": "Timber", "Knob": "Brass",
                              "Shutter": "Timber", "Pot": "StoneDark", "Cap": "StoneDark", "Patch": "Stone"})
    D, W = 4.8, 4.8
    walls4(m, D, W, [tavern_front], [bare], [plain], [win()], STOREY, plinths="rl")
    hulls = [box_pts(-D / 2, D / 2, -W / 2, W / 2, 0.0, STOREY)]
    # storey 1 and 2, each jettied JETTY+ forward and to both sides; nested so the twists add up
    x0, x1, y0, y1 = -D / 2, D / 2, -W / 2, W / 2
    zb = STOREY
    heights = (2.7, 2.5)
    twists = ((TWIST, -1.0), (-TWIST * 0.8, 1.2))
    s = 0.85
    yaw_total = 0.0
    stack = []
    for k, H in enumerate(heights):
        x1 += JETTY + 0.25
        y0 -= 0.25
        y1 += 0.25
        stack.append((x0, x1, y0, y1, zb, H))
        zb += H + 0.04
    def storey(k):
        x0, x1, y0, y1, zb, H = stack[k]
        D1, W1, cx = x1 - x0, y1 - y0, (x0 + x1) / 2
        z1 = zb + 0.04
        with xf(m, yaw=twists[k][0], rx=twists[k][1], about=(0, 0, zb)):
            jetty_floor(m, x0, x1, y0, y1, z1)
            if k == 0:
                walls4(m, D1, W1, [win(shutters=False), timber, win(shutters=False)], [bare], [timber],
                       [timber], H, base=z1, cx=cx)
                pub_sign(m, x1 + fx(1.9), y0 + 0.35, z1 + 1.9)
            else:
                walls4(m, D1, W1, [win(shutters=False), win(shutters=False)], [bare], [bare], [bare], H, base=z1,
                       cx=cx)
            if k + 1 < len(stack):
                storey(k + 1)
            else:
                zt = z1 + H
                rise = s * D1 / 2
                for sy in (-1, 1):
                    with xf(m, loc=(cx, sy * (W1 / 2 + fx(H)), zt), yaw=90 * sy):
                        gable(m, D1, rise, rad=0.32 if sy < 0 else 0)
                with xf(m, loc=(cx, (y0 + y1) / 2, zt)):
                    roof_gable(m, D1, W1 + 0.9, s=s, ov=0.5, seg=2.8, rows=5, barge=True, ends_jit=0.05)
                with xf(m, loc=(cx - 1.1, y1 - 1.0, zt + s * (D1 / 2 - 1.1) - 0.5)):
                    chimney(m, 2.3)
                stack.append(("roof", cx, (y0 + y1) / 2, zt, D1, W1 + 0.9))
    storey(0)
    tw = 0.0
    for k in range(len(heights)):
        x0, x1, y0, y1, zb, H = stack[k]
        tw += twists[k][0]
        hulls.append(yaw_pts(box_pts(x0, x1, y0, y1, zb - 0.1, zb + 0.08 + H), tw))
    _, cx, cy, zt, D1, ln = stack[-1]
    hulls.append(yaw_pts([(x + cx, y + cy, z + zt) for x, y, z in roof_hull_pts(D1, ln, s=s, ov=0.5)], tw))
    return [m.finish()] + collision_hulls("SM_Town_Tavern", hulls)


# ---- clock tower -----------------------------------------------------------------------------------------------------
def clock_face(m, rad=0.85):
    """Clock on a wall face (outer face x = 0, centre at the origin), reading 10:10."""
    n = 12
    disc = [(rad * math.cos(2 * math.pi * i / n), rad * math.sin(2 * math.pi * i / n)) for i in range(n)]
    yz_prism(m, disc, -0.05, 0.08, "Face", lean=False, fill=False)
    rings = []
    for rr, x in ((rad + 0.16, 0.0), (rad + 0.16, 0.14), (rad - 0.02, 0.14), (rad - 0.02, 0.08)):
        rings.append(add_ring(m, [(x, rr * math.cos(2 * math.pi * i / n), rr * math.sin(2 * math.pi * i / n))
                                  for i in range(n)]))
    for i in range(3):
        bridge(m, rings[i], rings[i + 1], "Trim")
    for i in range(4):                                     # quarter marks
        a = math.pi / 2 * i
        p = Vector((0.1, (rad - 0.14) * math.cos(a), (rad - 0.14) * math.sin(a)))
        cblock(m, p.x - 0.02, p.x + 0.02, p.y - 0.06, p.y + 0.06, p.z - 0.06, p.z + 0.06, "Hands", ch=0.0)
    for ang, ln, w in ((60, rad * 0.8, 0.07), (-60, rad * 0.52, 0.1)):    # minute at 2, hour at 10 (+Y is right)
        d = Vector((0, math.sin(math.radians(ang)), math.cos(math.radians(ang))))
        board(m, Vector((0.1, 0, 0)) - d * 0.1, Vector((0.1, 0, 0)) + d * ln, w, 0.04, "Hands", n=(1, 0, 0), back=0.0)
    loft(m, 6, [(0.08, 0.0, "Hands"), (0.08, 0.0, "Hands")], centre=(0, 0))


def build_clocktower():
    m = mesh("SM_Town_ClockTower", ["Stone", "Trim", "Face", "Hands", "Roof", "Bell", "Door", "Timber"], seed=504,
             alias={"Frame": "Trim", "Knob": "Bell", "Wall": "Stone", "Glass": "Hands"})
    r = m.rnd
    B, S = 4.2, 3.4                     # plinth and shaft width
    zp, zs, zc, zbf, zr = 0.6, 6.6, 8.9, 11.5, 11.75   # plinth top, shaft top, clock stage top, belfry top, roof eave
    for i, (w, z0, z1) in enumerate(((B, 0.0, 0.35), (B - 0.3, 0.35, zp))):
        cblock(m, -w / 2, w / 2, -w / 2, w / 2, z0, z1, "Trim", ch=0.06, jit=0.015)
    T = 0.45
    for k, yaw in enumerate((0, 90, 180, 270)):
        with xf(m, loc=(0, 0, 0), yaw=yaw):
            with xf(m, loc=(S / 2, 0, 0)):
                holes = [("arch", -0.6, 0.6, zp + 1.55, zp)] if k == 0 else []
                holes_wall(m, S, zp, zs, holes, T=T, slot="Stone")
                if k == 0:
                    with xf(m, loc=(0, 0, zp)):
                        door(m, 0.0, 1.2, 1.55, 3.0)
                # narrow arched slits, quoins on one edge of every face (the next face supplies the other)
                zz = 4.4 + (0.3 if k % 2 else 0.0)
                arch_glass(m, 0.0, 0.32, zz, zz + 0.65, "Hands", x0=-0.05, x1=0.02, n=4)
                arch_frame(m, 0.0, 0.32, zz, zz + 0.65, "Trim", fw=0.1, n=4)
                quoins(m, S / 2, zp, zs, 1, "Trim", size=0.62, course=0.53)
            # clock stage: wider band, a clock on every face
            with xf(m, loc=(S / 2 + 0.15, 0, (zs + zc) / 2 + 0.1)):
                clock_face(m, 0.82)
    # string course over the door splits the tall plain shaft into two stages
    zsc = zp + 1.55 + 0.75
    cblock(m, -S / 2 - 0.1, S / 2 + 0.1, -S / 2 - 0.1, S / 2 + 0.1, zsc, zsc + 0.2, "Trim", ch=0.05, jit=0.012)
    cblock(m, -S / 2 - 0.22, S / 2 + 0.22, -S / 2 - 0.22, S / 2 + 0.22, zs - 0.05, zs + 0.25, "Trim", ch=0.06, jit=0.01)
    cblock(m, -S / 2 - 0.15, S / 2 + 0.15, -S / 2 - 0.15, S / 2 + 0.15, zs + 0.25, zc, "Stone", ch=0.05, jit=0.02)
    cblock(m, -S / 2 - 0.3, S / 2 + 0.3, -S / 2 - 0.3, S / 2 + 0.3, zc, zc + 0.28, "Trim", ch=0.07, jit=0.01)
    # belfry: four corner piers, lintel ring, bell on a beam
    zb0 = zc + 0.28
    pw = 0.72
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (S / 2 - pw / 2), sy * (S / 2 - pw / 2)
            with xf(m, yaw=r.uniform(-2, 2), about=(x, y, 0)):
                cblock(m, x - pw / 2, x + pw / 2, y - pw / 2, y + pw / 2, zb0, zbf - 0.3, "Stone", ch=0.05, jit=0.015)
    for yaw in (0, 90, 180, 270):
        with xf(m, yaw=yaw):
            yz_prism(m, [(-S / 2 + pw, zbf - 0.3), (-S / 2 + pw, zbf - 0.7)] + arch_pts(0, S / 2 - pw, zbf - 0.7, 180, 0, 6)[1:-1]
                     + [(S / 2 - pw, zbf - 0.7), (S / 2 - pw, zbf - 0.3)], S / 2 - 0.4, S / 2, "Stone", lean=False)
    cblock(m, -S / 2 - 0.12, S / 2 + 0.12, -S / 2 - 0.12, S / 2 + 0.12, zbf - 0.32, zbf, "Trim", ch=0.05, jit=0.01)
    box(m, -S / 2 + 0.2, S / 2 - 0.2, -0.09, 0.09, zbf - 0.55, zbf - 0.35, "Timber")
    loft(m, 10, [(0.62, zb0 + 0.35, "Bell"), (0.58, zb0 + 0.5, "Bell"), (0.42, zb0 + 0.85, "Bell"), (0.36, zb0 + 1.25, "Bell"),
                 (0.22, zb0 + 1.42, "Bell"), (0.08, zbf - 0.55, "Bell")], centre=(0, 0))
    # flared spire
    h = r.uniform(-0.04, 0.04)
    k = math.sqrt(2)
    loft(m, 4, [((S / 2 + 0.38) * k, zr - 0.15, "Roof"), ((S / 2 + 0.38) * k, zr - 0.04, "Roof"),
                ((S / 2 + 0.02) * k, zr + 0.38, "Roof"), (0.95 * k, zr + 1.6, "Roof"), (0.06, zr + 3.0 + h, "Roof")],
         centre=(0, 0), turn=45)
    loft(m, 6, [(0.07, zr + 2.9, "Bell"), (0.07, zr + 3.15, "Bell")], centre=(0, 0))
    hull(m, blob(r, (0, 0, zr + 3.25), (0.15, 0.15, 0.15), n=10, rough=0.03), "Bell")
    loft(m, 4, [(0.04, zr + 3.35, "Bell"), (0.005, zr + 3.75, "Bell")], centre=(0, 0), turn=45)
    shaft = box_pts(-S / 2 - 0.05, S / 2 + 0.05, -S / 2 - 0.05, S / 2 + 0.05, 0.0, zbf, inset=-0.02)
    roof = [(x, y, zr - 0.2) for x in (-S / 2 - 0.4, S / 2 + 0.4) for y in (-S / 2 - 0.4, S / 2 + 0.4)] + [(0, 0, zr + 3.0)]
    return [m.finish()] + collision_hulls("SM_Town_ClockTower", [shaft, roof])


# ---- terraces --------------------------------------------------------------------------------------------------------
def terrace(m, brick, s, door_y, dormer_=False):
    """One terraced house, body D x W centred on the origin, front +X, party walls at y = +-W/2."""
    D, W = TER_D, TER_W
    H1, H2 = STOREY, UPPER
    HE = H1 + H2
    dw, dzs, dz0 = 0.98, 1.55 + 2 * STOOP, 2 * STOOP
    wy = -door_y
    with xf(m, loc=(D / 2, 0, 0)):
        holes_wall(m, W, 0, H1, [("arch", door_y - dw / 2, door_y + dw / 2, dzs, dz0), ("rect", wy - 0.38, wy + 0.38, 0.8, 2.25)])
        holes_wall(m, W, H1, HE, [("rect", -1.05, -0.4, H1 + 0.75, H1 + 2.05), ("rect", 0.4, 1.05, H1 + 0.75, H1 + 2.05)])
        town_door(m, door_y, dw, dzs, dz0)
        stoop(m, door_y, dw + 0.3)
        window(m, wy, 0.8, 0.76, 1.45, tilt=m.rnd.uniform(-1.5, 1.5))
        for yc in (-0.725, 0.725):
            window(m, yc, H1 + 0.75, 0.65, 1.3, tilt=m.rnd.uniform(-2, 2))
        if brick:
            for yc, zb, w, h in ((wy, 0.8, 0.76, 1.45), (-0.725, H1 + 0.75, 0.65, 1.3), (0.725, H1 + 0.75, 0.65, 1.3)):
                cblock(m, fx(zb + h) - 0.02, fx(zb + h) + 0.1, yc - w / 2 - 0.18, yc + w / 2 + 0.18, zb + h + 0.14,
                       zb + h + 0.36, "Trim", ch=0.03)
            cblock(m, fx(H1) - 0.02, fx(H1) + 0.1, -W / 2, W / 2, H1 - 0.12, H1 + 0.06, "Trim", ch=0.03)
            brick_bits(m, -W / 2, W / 2, 0.4, H1 - 0.3, 3)
            brick_bits(m, -W / 2, W / 2, H1 + 0.2, HE - 0.3, 3)
        else:
            board(m, (fx(H1), -W / 2, H1), (fx(H1), W / 2, H1), 0.16, 0.07, "Trim")
            for sy in (-1, 1):
                board(m, (fx(0), sy * (W / 2 - 0.07), 0), (fx(HE - 0.1), sy * (W / 2 - 0.07), HE - 0.1), 0.14, 0.05, "Trim")
        board(m, (fx(HE - 0.1), -W / 2, HE - 0.1), (fx(HE - 0.1), W / 2, HE - 0.1), 0.2, 0.08, "Trim")
        with xf(m, loc=(0, wy, 0)):
            plinth(m, 1.3)
    with xf(m, loc=(-D / 2, 0, 0), yaw=180):
        holes_wall(m, W, 0, H1, [("rect", -0.4, 0.4, 0.9, 2.1)])
        holes_wall(m, W, H1, HE, [("rect", -0.35, 0.35, H1 + 0.8, H1 + 1.9)])
        window(m, 0.0, 0.9, 0.8, 1.2, tilt=1.2)
        window(m, 0.0, H1 + 0.8, 0.7, 1.1, tilt=-1.5)
    for sy in (-1, 1):                                       # party walls (flush) and their gables
        with xf(m, loc=(0, sy * W / 2, 0), yaw=90 * sy):
            box(m, -THICK, 0, -D / 2 + 0.01, D / 2 - 0.01, 0, HE, "Wall", lean=False)
            with xf(m, loc=(0, 0, HE)):
                tri_wall(m, D, s * D / 2, "Wall")
    with xf(m, loc=(0, 0, HE)):
        roof_gable(m, D, W, s=s, ov=0.4, seg=1.6, barge=False, ends_jit=0.0)
        if dormer_:
            with xf(m, loc=(1.6, -0.3, s * (D / 2 - 1.6))):
                dormer(m, s=s)
    with xf(m, loc=(-0.25, W / 2 - 0.5, HE + s * (D / 2 - 0.25) - 0.4)):
        chimney(m, 1.6, pot_sides=4)
    body = box_pts(-D / 2, D / 2, -W / 2, W / 2, 0.0, HE)
    roof = [(x, y, z + HE) for x, y, z in roof_hull_pts(D, W, s=s, ov=0.4, inset=0.01)]
    return [body, roof]


def build_terrace_a():
    m = mesh("SM_Town_Terrace_A", ["Wall", "Trim", "Roof", "Window", "Door", "Stone", "StoneDark", "Knob"], seed=505,
             alias={"Frame": "Trim", "Glass": "Window", "Ridge": "Trim", "Pot": "Roof", "Cap": "StoneDark",
                    "Patch": "Stone"})
    hulls = terrace(m, False, TER_SLOPE, 0.62)
    return [m.finish()] + collision_hulls("SM_Town_Terrace_A", hulls)


def build_terrace_b():
    m = mesh("SM_Town_Terrace_B", ["Wall", "Trim", "Roof", "Window", "Door", "Stone", "StoneDark", "Knob"], seed=506,
             alias={"Frame": "Trim", "Glass": "Window", "Ridge": "Trim", "Pot": "StoneDark", "Cap": "StoneDark",
                    "Patch": "Stone"})
    hulls = terrace(m, True, 1.0, -0.62, dormer_=True)
    return [m.finish()] + collision_hulls("SM_Town_Terrace_B", hulls)


# ---- corner house ----------------------------------------------------------------------------------------------------
def door_mod(m, L, H):
    holes_wall(m, L, 0, H, [("arch", -0.55, 0.55, 1.62, 0.0)])
    wall_trim(m, L, H)
    door(m, 0.0, 1.1, 1.62, H)


door_mod.noplinth = True


def build_corner():
    m = mesh("SM_Town_Corner_House", ["Wall", "Timber", "Frame", "Roof", "Window", "Door", "Stone", "StoneDark", "Shutter",
                                      "Knob"], seed=507,
             alias={"Trim": "Timber", "Glass": "Window", "Ridge": "Timber", "Pot": "Roof", "Cap": "StoneDark",
                    "Patch": "Stone"})
    A = TER_D                      # arm depth
    E = 1.5                        # how far each arm runs past the inner corner
    O = A                          # outer corner at (O, O)
    Ln = A + E                     # street front length
    H1, H2 = STOREY, UPPER
    s = TER_SLOPE
    ws, wn = win(shutters=True), win(shutters=False)
    # ground floor: fronts (+X, +Y), party walls at y = -E and x = -E, yard walls at x = 0 / y = 0
    run(m, (O, (O - E) / 2, 0), 0, Ln, [wn, door_mod], H1, plinths=True)
    run(m, ((O - E) / 2, O, 0), 90, Ln, [wn, ws], H1, plinths=True)
    run(m, (A / 2, -E, 0), -90, A, [bare], H1 + H2)
    run(m, (-E, A / 2, 0), 180, A, [bare], H1 + H2)
    run(m, (0, -E / 2, 0), 180, E, [plain], H1)
    run(m, (-E / 2, 0, 0), -90, E, [wn], H1)
    with xf(m, yaw=TWIST * 0.6, rx=0.8, about=(O / 2, O / 2, H1)):
        box(m, -0.05, O + 0.05, -E, O + 0.05, H1 - 0.14, H1 + 0.04, "Timber", jit=0.01)
        box(m, -E, 0.0, -0.05, O + 0.05, H1 - 0.14, H1 + 0.04, "Timber", jit=0.01)
        z1 = H1 + 0.04
        run(m, (O, (O - E) / 2, 0), 0, Ln, [wn, timber, wn], H2, base=z1)
        run(m, ((O - E) / 2, O, 0), 90, Ln, [wn, wn], H2, base=z1)
        run(m, (0, -E / 2, 0), 180, E, [bare], H2, base=z1)
        run(m, (-E / 2, 0, 0), -90, E, [timber], H2, base=z1)
        zt = z1 + H2
        rise = s * A / 2
        # arm 1 roof: ridge along Y, gable to the +Y street; arm 2 roof: ridge along X, buried in arm 1's roof
        ov = 0.4
        l1 = Ln + ov
        with xf(m, loc=(A / 2, -E + l1 / 2, zt)):
            roof_gable(m, A, l1, s=s, ov=ov, seg=2.6, rows=5, barge=False)
        l2 = E + A / 2
        with xf(m, loc=(-E + l2 / 2, A / 2, zt), yaw=90):
            roof_gable(m, A, l2, s=s, ov=ov, seg=2.6, rows=5, barge=False)
        with xf(m, loc=(A / 2, O + fx(H2), zt), yaw=90):
            gable(m, A, rise, rad=0.34)
        with xf(m, loc=(A / 2, -E, zt), yaw=-90):
            tri_wall(m, A, rise, "Wall")
        with xf(m, loc=(-E, A / 2, zt), yaw=180):
            tri_wall(m, A, rise, "Wall")
        with xf(m, loc=(A / 2 - 1.0, -E + 0.6, zt + s * 1.0 - 0.4)):
            chimney(m, 1.8)
    tw = TWIST * 0.6
    arm1 = box_pts(0, O, -E, O, 0.0, z1 + H2)
    arm2 = box_pts(-E, 0.05, 0, O, 0.0, z1 + H2)  # overlaps arm 1 a little
    roof = [(x + A / 2, y - E + l1 / 2, z + zt) for x, y, z in roof_hull_pts(A, l1, s=s, ov=ov)]
    roof += [(-y - E + l2 / 2, x + A / 2, z + zt) for x, y, z in roof_hull_pts(A, l2, s=s, ov=ov)]
    roof = yaw_pts([(x - O / 2, y - O / 2, z) for x, y, z in roof], tw, (O / 2, O / 2, 0))
    return [m.finish()] + collision_hulls("SM_Town_Corner_House", [arm1, arm2, roof])


# ---- market hall -----------------------------------------------------------------------------------------------------
def arcade_side(m, L, spans, spring, top, T, pw):
    """Stone arcade wall along Y (outer face x = 0): pillars pw wide, `spans` round arches between them."""
    clear = (L - (spans + 1) * pw) / spans
    rr = clear / 2
    prof = [(-L / 2, top), (-L / 2, 0.0)]
    for i in range(spans):
        a = -L / 2 + pw + i * (clear + pw)
        b = a + clear
        prof += [(a, 0.0), (a, spring)] + arch_pts((a + b) / 2, rr, spring, 180, 0, 6)[1:-1] + [(b, spring), (b, 0.0)]
    prof += [(L / 2, 0.0), (L / 2, top)]
    yz_prism(m, prof[::-1], -T, 0.0, "Stone", lean=False)
    for i in range(spans):                                   # voussoir rings
        a = -L / 2 + pw + i * (clear + pw)
        arch_frame(m, a + clear / 2, clear, spring, spring, "Arch", fw=0.2, x0=-0.02, x1=0.07, n=6)
    for i in range(spans + 1):                               # bases and capitals
        y = -L / 2 + pw / 2 + i * (clear + pw)
        cblock(m, -0.05, 0.1, y - pw / 2 - 0.08, y + pw / 2 + 0.08, 0.0, 0.32, "Arch", ch=0.04, jit=0.01)
        cblock(m, -0.03, 0.1, y - pw / 2 - 0.06, y + pw / 2 + 0.06, spring - 0.18, spring, "Arch", ch=0.04, jit=0.01)
    return rr


def build_markethall():
    m = mesh("SM_Town_MarketHall", ["Stone", "Arch", "Wall", "Timber", "Roof", "Window", "Frame", "Vane"], seed=508,
             alias={"Trim": "Timber", "Glass": "Window", "Ridge": "Timber", "Shutter": "Timber", "Knob": "Vane"})
    D, W = 5.0, 8.0
    T, pw = 0.6, 0.65
    top = ARCADE_TOP
    sl, ss = 1.6, 1.85                  # spring of the long-side and end arches (crowns level)
    for yaw, L, spans, spring, off in ((0, W, 2, sl, D / 2), (180, W, 2, sl, D / 2), (90, D, 1, ss, W / 2),
                                       (-90, D, 1, ss, W / 2)):
        with xf(m, yaw=yaw):
            with xf(m, loc=(off, 0, 0)):
                arcade_side(m, L - (0 if spans == 2 else 2 * T - 0.02), spans, spring, top, T, pw)
    box(m, -D / 2 + T - 0.02, D / 2 - T + 0.02, -W / 2 + T - 0.02, W / 2 - T + 0.02, top - 0.25, top - 0.05, "Timber")
    for y in (-2.0, 0.0, 2.0):
        box(m, -D / 2 + T - 0.02, D / 2 - T + 0.02, y - 0.12, y + 0.12, top - 0.5, top - 0.25, "Timber", jit=0.01)
    cblock(m, -D / 2 - 0.1, D / 2 + 0.1, -W / 2 - 0.1, W / 2 + 0.1, top - 0.05, top + 0.12, "Arch", ch=0.05, jit=0.01)
    # timber-framed hall, jettied all round, slightly twisted
    z1 = top + 0.12
    J = 0.25
    D1, W1 = D + 2 * J, W + 2 * J
    H = 2.6
    with xf(m, yaw=-1.2, rx=0.6, about=(0, 0, z1)):
        jetty_floor(m, -D1 / 2, D1 / 2, -W1 / 2, W1 / 2, z1 + 0.12)
        z1 += 0.12
        walls4(m, D1, W1, [win(shutters=False), timber, win(shutters=False)], [timber, win(shutters=False), timber],
               [win(shutters=False)], [win(shutters=False)], H, base=z1)
        zt = z1 + H
        s = 0.75
        rise = s * D1 / 2
        for sy in (-1, 1):
            with xf(m, loc=(0, sy * (W1 / 2 + fx(H)), zt), yaw=90 * sy):
                gable(m, D1, rise, rad=0.36)
        ln = W1 + 0.9
        with xf(m, loc=(0, 0, zt)):
            roof_gable(m, D1, ln, s=s, ov=0.5, seg=3.0, rows=5, barge=True, ends_jit=0.05)
        # ridge lantern with a pyramid cap, ball finial and vane
        zr = zt + rise + 0.1
        cblock(m, -0.55, 0.55, -0.55, 0.55, zr - 0.4, zr + 0.25, "Timber", ch=0.04)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(m, sx * 0.42 - 0.07, sx * 0.42 + 0.07, sy * 0.42 - 0.07, sy * 0.42 + 0.07, zr + 0.25, zr + 0.95, "Frame")
        box(m, -0.36, 0.36, -0.36, 0.36, zr + 0.3, zr + 0.9, "Window")
        loft(m, 4, [(0.9, zr + 0.92, "Roof"), (0.9, zr + 1.04, "Roof"), (0.05, zr + 1.7, "Roof")], centre=(0, 0), turn=45)
        hull(m, blob(m.rnd, (0, 0, zr + 1.75), (0.1, 0.1, 0.1), n=8, rough=0.02), "Vane")
        beam(m, (0, 0, zr + 1.7), (0, 0, zr + 2.35), 0.025, "Vane", n=4)
        xz_prism(m, [(-0.45, zr + 2.15), (0.25, zr + 2.15), (0.45, zr + 2.22), (0.25, zr + 2.29), (-0.45, zr + 2.29),
                     (-0.35, zr + 2.22)], -0.02, 0.02, "Vane")
    hulls = []
    for sx in (-1, 1):
        xa, xb = (D / 2 - T, D / 2) if sx > 0 else (-D / 2, -D / 2 + T)
        for y in (-W / 2 + pw / 2, 0.0, W / 2 - pw / 2):
            hulls.append(box_pts(xa, xb, y - pw / 2 - (0.0 if y else 0.0), y + pw / 2, 0.0, 3.1))
    upper = yaw_pts(box_pts(-D1 / 2, D1 / 2, -W1 / 2, W1 / 2, 3.1, zt), -1.2)
    roof = yaw_pts([(x, y, z + zt) for x, y, z in roof_hull_pts(D1, ln, s=s, ov=0.5)], -1.2)
    return [m.finish()] + collision_hulls("SM_Town_MarketHall", hulls + [upper, roof])


# ---- chapel ----------------------------------------------------------------------------------------------------------
def buttress(m, x, y, sx, sy, h):
    """Stepped buttress against a wall; (sx, sy) points out of the wall."""
    pts = []
    for z, out in ((0.0, 0.55), (h * 0.5, 0.48), (h * 0.5, 0.34), (h, 0.2), (h + 0.25, 0.0)):
        for w in (-0.28, 0.28):
            px = x + sx * out + (w if sy else 0)
            py = y + sy * out + (w if sx else 0)
            pts.append((px, py, z))
    for w in (-0.28, 0.28):
        pts.append((x + (w if sy else 0), y + (w if sx else 0), 0.0))
        pts.append((x + (w if sy else 0), y + (w if sx else 0), h + 0.25))
    hull(m, pts, "Stone")


def build_chapel():
    m = mesh("SM_Town_Chapel", ["Stone", "StoneDark", "Roof", "Window", "Door", "Trim", "Timber"], seed=509,
             alias={"Wall": "Stone", "Frame": "Trim", "Glass": "Window", "Ridge": "Trim", "Knob": "Trim",
                    "Patch": "StoneDark"})
    D, W, H = 8.0, 5.0, 4.2
    T = 0.4
    # nave walls: three lit arched windows per side, arched door on +X
    wins = [(-2.5,), (0.0,), (2.5,)]
    for sy in (-1, 1):
        with xf(m, loc=(0, sy * W / 2, 0), yaw=90 * sy):
            ys = [w[0] * sy for w in wins]
            holes_wall(m, D, 0, H, [("arch", y - 0.36, y + 0.36, 2.55, 1.05) for y in ys], T=T)
            for y in ys:
                arch_glass(m, y, 0.72, 1.05, 2.55, "Window", x0=-0.3, x1=-0.22)
                arch_frame(m, y, 0.72, 1.05, 2.55, "Trim", fw=0.12)
                cblock(m, fx(1.0) - 0.05, fx(1.0) + 0.12, y - 0.5, y + 0.5, 0.92, 1.05, "Trim", ch=0.03)
            board(m, (fx(H - 0.12), -D / 2, H - 0.12), (fx(H - 0.12), D / 2, H - 0.12), 0.24, 0.1, "StoneDark")
        for x in (-1.25, 1.25):
            buttress(m, x, sy * W / 2, 0, sy, H * 0.6)
    for sx in (-1, 1):                                       # corner quoins on both faces of every corner
        for sy in (-1, 1):
            with xf(m, loc=(sx * D / 2, 0, 0), yaw=0 if sx > 0 else 180):
                quoins(m, sx * sy * W / 2, 0.0, H - 0.1, sx * sy, "StoneDark", size=0.55, course=0.6)
    with xf(m, loc=(D / 2, 0, 0)):
        holes_wall(m, W, 0, H, [("arch", -0.68, 0.68, 1.95, 0.0)], T=T)
        door(m, 0.0, 1.36, 1.95, H)
        arch_frame(m, 0.0, 1.36, 0.0, 1.95, "Trim", fw=0.2, x0=0.02, x1=0.14)
        with xf(m, loc=(0, 0, H)):
            gable(m, W, 1.3 * W / 2, rad=0)
            round_window(m, 0.0, 1.35, 0.55, frame="Trim", bars="Trim")
    with xf(m, loc=(-D / 2, 0, 0), yaw=180):
        holes_wall(m, W, 0, H, [], T=T)
        with xf(m, loc=(0, 0, H)):
            tri_wall(m, W, 1.3 * W / 2, "Stone")
            round_window(m, 0.0, 1.3, 0.38, frame="Trim", bars="Trim")
    cblock(m, D / 2 - 0.1, D / 2 + 0.75, -1.1, 1.1, 0.0, 0.16, "StoneDark", ch=0.04, jit=0.01)
    s = 1.3
    rise = s * W / 2
    with xf(m, loc=(0, 0, H), yaw=90):
        roof_gable(m, W, D + 0.7, s=s, ov=0.4, seg=2.8, rows=6, barge=True, ends_jit=0.04)
    # belfry on the front of the ridge: white boarded box, louvres, slate spire, ball finial
    bx, bw = D / 2 - 1.0, 0.75
    zb0 = H + rise - 0.9
    zb1 = H + rise + 1.4
    with xf(m, yaw=2.0, about=(bx, 0, 0)):
        box(m, bx - bw, bx + bw, -bw, bw, zb0, zb1, "Trim", jit=0.01)
        for yaw in (0, 90, 180, 270):
            with xf(m, loc=(bx, 0, 0), yaw=yaw):
                for i in range(3):
                    z = zb1 - 0.35 - i * 0.22
                    board(m, (bw + 0.02, -0.4, z), (bw + 0.02, 0.4, z), 0.14, 0.05, "Timber")
        cblock(m, bx - bw - 0.12, bx + bw + 0.12, -bw - 0.12, bw + 0.12, zb1, zb1 + 0.14, "Trim", ch=0.04)
        k = math.sqrt(2)
        loft(m, 8, [((bw + 0.1) * k * 0.93, zb1 + 0.12, "Roof"), (0.06, zb1 + 3.0, "Roof")], centre=(bx, 0), turn=22.5)
        hull(m, blob(m.rnd, (bx, 0, zb1 + 3.05), (0.13, 0.13, 0.13), n=10, rough=0.03), "Trim")
        beam(m, (bx, 0, zb1 + 3.1), (bx, 0, zb1 + 3.6), 0.03, "Trim", n=4)
    nave = box_pts(-D / 2, D / 2, -W / 2, W / 2, 0.0, H)
    roof = [(-y, x, z + H) for x, y, z in roof_hull_pts(W, D + 0.7, s=s, ov=0.4)]
    steeple = box_pts(bx - bw, bx + bw, -bw, bw, zb0, zb1) + [(bx, 0, zb1 + 3.0)]
    step = box_pts(D / 2, D / 2 + 0.75, -1.1, 1.1, 0.0, 0.16, inset=0.02)
    return [m.finish()] + collision_hulls("SM_Town_Chapel", [nave, roof, steeple, step])


# ---- bandstand -------------------------------------------------------------------------------------------------------
def build_bandstand():
    m = mesh("SM_Town_Bandstand", ["Deck", "Post", "Roof", "Trim"], seed=510)
    R = 2.45                 # deck circumradius (octagon)
    rot = 22.5
    k = 1 / math.cos(math.radians(22.5))
    zd = BAND_DECK
    zs = zd / 2
    loft(m, 8, [(R + 0.4, 0.0, "Post"), (R + 0.4, zs - 0.03, "Deck"), (R + 0.34, zs, "Deck")], turn=rot)
    loft(m, 8, [(R, zs - 0.05, "Post"), (R, zd - 0.06, "Trim"), (R + 0.06, zd - 0.06, "Trim"), (R + 0.06, zd, "Deck"),
                (R - 0.2, zd, "Deck")], turn=rot)
    ztop = 2.95
    posts = []
    for i in range(8):
        a = math.radians(rot + 45 * i)
        px, py = (R - 0.22) * math.cos(a), (R - 0.22) * math.sin(a)
        box(m, px - 0.09, px + 0.09, py - 0.09, py + 0.09, zd, zd + 0.1, "Trim")
        loft(m, 6, [(0.085, zd + 0.1, "Post"), (0.075, ztop, "Post")], centre=(px, py))
        # brackets towards the next posts, under the fascia
        for da in (-1, 1):
            b = math.radians(rot + 45 * i + da * 13)
            q = ((R - 0.18) * math.cos(b), (R - 0.18) * math.sin(b))
            board(m, (px, py, ztop - 0.45), (q[0], q[1], ztop - 0.05), 0.07, 0.07, "Post",
                  n=(math.cos(a), math.sin(a), 0), back=0.035)
    # fascia ring and scalloped valance on every side
    loft(m, 8, [(R + 0.05, ztop - 0.08, "Trim"), (R + 0.05, ztop + 0.22, "Trim")], turn=rot)
    for i in range(8):
        a0, a1 = math.radians(rot + 45 * i), math.radians(rot + 45 * (i + 1))
        p0 = Vector(((R + 0.07) * math.cos(a0), (R + 0.07) * math.sin(a0), 0))
        p1 = Vector(((R + 0.07) * math.cos(a1), (R + 0.07) * math.sin(a1), 0))
        nsc = 3
        for j in range(nsc):
            u0, u1 = p0.lerp(p1, (j + 0.04) / nsc), p0.lerp(p1, (j + 0.96) / nsc)
            mid = (u0 + u1) / 2
            nrm = Vector((mid.x, mid.y, 0)).normalized()
            pts = [u0 + Vector((0, 0, ztop)), u1 + Vector((0, 0, ztop)), u1 + Vector((0, 0, ztop - 0.12)),
                   mid + Vector((0, 0, ztop - 0.24)), u0 + Vector((0, 0, ztop - 0.12))]
            front = add_ring(m, [tuple(p + nrm * 0.03) for p in pts])
            back = add_ring(m, [tuple(p - nrm * 0.02) for p in pts])
            bridge(m, back, front, "Trim")
            cap(m, front, "Trim")
            cap(m, back, "Trim", up=False)
    # concave roof in alternating teal / white panels, eave lip
    z0 = ztop + 0.2
    prof = [(R + 0.32, z0 - 0.08), (R + 0.32, z0 + 0.02), (R - 0.25, z0 + 0.28), (1.35, z0 + 0.8), (0.66, z0 + 1.38),
            (0.13, z0 + 1.9)]
    rings = [add_ring(m, [(rr * math.cos(math.radians(rot + 45 * i)), rr * math.sin(math.radians(rot + 45 * i)), z)
                          for i in range(8)]) for rr, z in prof]
    cap(m, rings[0], "Roof", up=False)
    for j in range(len(rings) - 1):
        for i in range(8):
            sl = "Trim" if j == 0 else ("Roof" if i % 2 == 0 else "Post")
            m.face((rings[j][i], rings[j][(i + 1) % 8], rings[j + 1][(i + 1) % 8], rings[j + 1][i]), sl)
    cap(m, rings[-1], "Roof")
    loft(m, 8, [(0.14, z0 + 1.88, "Trim"), (0.16, z0 + 1.95, "Trim")], turn=rot)
    hull(m, blob(m.rnd, (0, 0, z0 + 2.08), (0.16, 0.16, 0.16), n=10, rough=0.03), "Trim")
    loft(m, 4, [(0.04, z0 + 2.2, "Trim"), (0.005, z0 + 2.55, "Trim")], turn=45)
    deck = [((R + 0.38) * math.cos(math.radians(rot + 45 * i)), (R + 0.38) * math.sin(math.radians(rot + 45 * i)), z)
            for i in range(8) for z in (0.0, zs - 0.02)]
    deck += [((R - 0.02) * math.cos(math.radians(rot + 45 * i)), (R - 0.02) * math.sin(math.radians(rot + 45 * i)), zd - 0.01)
             for i in range(8)]
    roof = [((R + 0.3) * math.cos(math.radians(rot + 45 * i)), (R + 0.5) * math.sin(math.radians(rot + 45 * i)), z0 - 0.05)
            for i in range(8)] + [(0, 0, z0 + 1.9)]
    # thin post hulls so balls on the deck bump the posts instead of rolling through them
    posts_c = [box_pts(px - 0.07, px + 0.07, py - 0.07, py + 0.07, zd - 0.05, ztop, inset=0.0)
               for px, py in [((R - 0.22) * math.cos(math.radians(rot + 45 * i)),
                               (R - 0.22) * math.sin(math.radians(rot + 45 * i))) for i in range(8)]]
    return [m.finish()] + collision_hulls("SM_Town_Bandstand", [deck, roof] + posts_c)


# ---- archway ---------------------------------------------------------------------------------------------------------
def build_archway():
    m = mesh("SM_Town_Archway", ["Stone", "Quoin", "Wall", "Timber", "Roof", "Window", "Frame"], seed=511,
             alias={"Trim": "Timber", "Glass": "Window", "Ridge": "Timber", "Shutter": "Timber", "Knob": "Timber"})
    X, Y = 3.0, 5.0                     # gatehouse depth (along the street, X) and width
    half, spring, top = 1.4, 2.0, 3.85
    prof = [(Y / 2, 0.0), (Y / 2, top), (-Y / 2, top), (-Y / 2, 0.0), (-half, 0.0), (-half, spring)]
    prof += arch_pts(0.0, half, spring, 180, 0, 7)[1:-1] + [(half, spring), (half, 0.0)]
    rings = [add_ring(m, [(x + 0.0, y, z) for y, z in prof]) for x in (-X / 2, X / 2)]
    bridge(m, rings[0], rings[1], "Stone")
    cap(m, rings[0], "Stone", up=False, fill=True)
    cap(m, rings[1], "Stone", fill=True)
    r = m.rnd
    for sx in (-1, 1):
        with xf(m, loc=(sx * X / 2, 0, 0), yaw=0 if sx > 0 else 180):
            # voussoirs: chunky wedge stones round the arch, keystone proud
            n = 7
            for i in range(n):
                a0, a1 = math.pi * i / n + 0.02, math.pi * (i + 1) / n - 0.02
                ri, ro = half, half + (0.42 if i % 2 == 0 else 0.34) + (0.12 if i == n // 2 else 0.0)
                pts = []
                for a in (a0, a1):
                    for rad in (ri, ro):
                        for x in (-0.02, 0.07 + (0.05 if i == n // 2 else 0.0)):
                            pts.append((x, rad * math.cos(a), spring + rad * math.sin(a)))
                hull(m, pts, "Quoin")
            for sy in (-1, 1):
                quoins(m, sy * Y / 2, 0.0, top, sy, "Quoin", size=0.45)
    # each leg: a proud plinth course and an impost band at the springing, wrapped round all four faces, so the big
    # dark stone faces get two strong horizontal lines (and the arch looks seated on something)
    for sy in (-1, 1):
        ya, yb = sorted((sy * (half - 0.06), sy * (Y / 2 + 0.07)))
        cblock(m, -X / 2 - 0.08, X / 2 + 0.08, ya, yb, 0.0, 0.42, "Stone", ch=0.06, jit=0.015)
        ya, yb = sorted((sy * (half - 0.08), sy * (Y / 2 + 0.1)))
        cblock(m, -X / 2 - 0.12, X / 2 + 0.12, ya, yb, spring - 0.24, spring, "Quoin", ch=0.05, jit=0.012)
    cblock(m, -X / 2 - 0.12, X / 2 + 0.12, -Y / 2 - 0.08, Y / 2 + 0.08, top - 0.05, top + 0.15, "Quoin", ch=0.05, jit=0.01)
    # room on top: timber-framed, jettied toward both streets, gables to the street
    z1 = top + 0.15
    D1, W1, H = X + 0.5, Y + 0.1, 2.3
    with xf(m, yaw=1.5, rx=-0.8, about=(0, 0, z1)):
        jetty_floor(m, -D1 / 2, D1 / 2, -W1 / 2, W1 / 2, z1 + 0.1, joists_front=True)
        z1 += 0.1
        walls4(m, D1, W1, [timber, win(shutters=True, w=0.8, h=0.95, sill=0.75), timber],
               [win(shutters=False, w=0.8, h=0.95, sill=0.75)], [plain], [plain], H, base=z1)
        zt = z1 + H
        s = 0.95
        rise = s * W1 / 2
        with xf(m, loc=(D1 / 2 + fx(H), 0, zt)):
            gable(m, W1, rise, rad=0.32)
        with xf(m, loc=(-D1 / 2 - fx(H), 0, zt), yaw=180):
            gable(m, W1, rise, rad=0.32)
        ln = D1 + 0.7
        with xf(m, loc=(0, 0, zt), yaw=90):
            roof_gable(m, W1, ln, s=s, ov=0.4, seg=2.2, rows=5, barge=True, ends_jit=0.04)
    legs = [box_pts(-X / 2, X / 2, half, Y / 2, 0.0, top), box_pts(-X / 2, X / 2, -Y / 2, -half, 0.0, top)]
    topp = box_pts(-D1 / 2, D1 / 2, -W1 / 2, W1 / 2, spring + half, zt) + [(x, 0, zt + rise) for x in (-D1 / 2, D1 / 2)]
    return [m.finish()] + collision_hulls("SM_Town_Archway", legs + [topp])


# ---- statue ----------------------------------------------------------------------------------------------------------
def build_statue():
    m = mesh("SM_Town_Statue", ["Plinth", "Statue", "Plaque"], seed=512)
    r = m.rnd
    cblock(m, -1.15, 1.15, -1.15, 1.15, 0.0, 0.28, "Plinth", ch=0.06, jit=0.015)
    cblock(m, -0.85, 0.85, -0.85, 0.85, 0.28, 0.56, "Plinth", ch=0.06, jit=0.015)
    loft(m, 4, [(0.66 * math.sqrt(2), 0.56, "Plinth"), (0.56 * math.sqrt(2), 0.7, "Plinth"), (0.5 * math.sqrt(2), 0.7, "Plinth"),
                (0.46 * math.sqrt(2), 1.75, "Plinth"), (0.56 * math.sqrt(2), 1.82, "Plinth"), (0.6 * math.sqrt(2), 1.95, "Plinth")],
         turn=45)
    cblock(m, 0.44, 0.5, -0.3, 0.3, 1.0, 1.45, "Plaque", ch=0.02)
    for z in (1.08, 1.37):
        board(m, (0.5, -0.24, z), (0.5, 0.24, z), 0.04, 0.012, "Statue", back=0.0)
    # bronze ball, faceted, in a top hat tipped to one side, with a bow tie
    zb = 1.95
    rb = 0.6
    lat = 7
    loft(m, 12, [(rb * math.sin(math.pi * i / lat) + (0.001 if i in (0, lat) else 0), zb + rb - 0.04 - rb * math.cos(math.pi * i / lat), "Statue")
                 for i in range(lat + 1)], turn=15)
    loft(m, 6, [(0.3, zb - 0.02, "Statue"), (0.3, zb + 0.12, "Statue")])
    # top hat: big and tipped well over so the silhouette reads as a hat at a distance, not a pot lid
    # painted black (Plaque slot) with a bronze band, so it reads against the bronze ball
    with xf(m, ry=-20, rx=12, about=(-0.06, 0, zb + 2 * rb - 0.08)):
        zh = zb + 2 * rb - 0.1
        loft(m, 10, [(0.3, zh - 0.06, "Plaque"), (0.56, zh, "Plaque"), (0.58, zh + 0.08, "Plaque"), (0.31, zh + 0.09, "Plaque"),
                     (0.3, zh + 0.2, "Statue"), (0.31, zh + 0.3, "Plaque"), (0.36, zh + 0.76, "Plaque"),
                     (0.34, zh + 0.82, "Plaque")], centre=(-0.06, 0))
    bx, bz = rb * 0.93, zb + rb * 0.55
    for sy in (-1, 1):
        hull(m, [(bx - 0.06, 0, bz), (bx + 0.06, 0, bz)] + [(bx + dx, sy * 0.24, bz + dz) for dx in (-0.06, 0.06)
                                                             for dz in (-0.11, 0.11)], "Plaque")
    hull(m, blob(r, (bx + 0.03, 0, bz), (0.06, 0.06, 0.06), n=8, rough=0.03), "Plaque")
    pts = box_pts(-1.15, 1.15, -1.15, 1.15, 0.0, 0.28, inset=0.05) + box_pts(-0.55, 0.55, -0.55, 0.55, 0.0, zb + 2 * rb + 0.4)
    return [m.finish()] + collision_hulls("SM_Town_Statue", [pts])


# ---- assets ----------------------------------------------------------------------------------------------------------
P = mi
ASSETS = [
    Asset("SM_Town_Shop_Bakery", build_bakery, {
        "Wall": P("PropPlaster"), "Timber": P("PropWoodDark"), "Frame": P("PropTrimWhite"), "Window": P("PropWindow"),
        "Roof": P("PropRoofRed"), "Door": P("PropDoor"), "Awning": P("PropRed"), "Stripe": P("PropWhite"),
        "Bread": P("PropSand"), "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"), "Sign": P("PropWoodLight"),
        "Iron": P("PropMetalDark")}),
    Asset("SM_Town_Shop_General", build_general, {
        "Wall": P("PropBrick"), "Side": P("PropPlaster"), "Trim": P("PropTrimWhite"), "Roof": P("PropRoofSlate"),
        "Window": P("PropWindow"), "Sign": P("PropRoofTeal"), "Door": P("PropDoor"), "Stone": P("PropStoneLight"),
        "Crate": P("PropWoodLight"), "Barrel": P("PropWoodMid"), "Band": P("PropMetalDark"), "Fruit": P("PropFlowerRed")}),
    Asset("SM_Town_Tavern", build_tavern, {
        "Wall": P("PropPlasterWhite"), "Timber": P("PropWoodDark"), "Roof": P("PropRoofBlue"), "Window": P("PropWindowLit"),
        "Door": P("PropDoor"), "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"), "Sign": P("PropWoodMid"),
        "Brass": P("PropBrass"), "Iron": P("PropMetalDark")}),
    Asset("SM_Town_ClockTower", build_clocktower, {
        "Stone": P("PropStoneLight"), "Trim": P("PropStoneMid"), "Face": P("PropWhite"), "Hands": P("PropBlack"),
        "Roof": P("PropRoofTeal"), "Bell": P("PropBrass"), "Door": P("PropDoor"), "Timber": P("PropWoodDark")}),
    Asset("SM_Town_Terrace_A", build_terrace_a, {
        "Wall": P("PropPlaster"), "Trim": P("PropTrimWhite"), "Roof": P("PropRoofSlate"), "Window": P("PropWindow"),
        "Door": P("PropRoofBlue"), "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"), "Knob": P("PropBrass")}),
    Asset("SM_Town_Terrace_B", build_terrace_b, {
        "Wall": P("PropBrick"), "Trim": P("PropTrimWhite"), "Roof": P("PropRoofRed"), "Window": P("PropWindow"),
        "Door": P("PropGreen"), "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"), "Knob": P("PropBrass")}),
    Asset("SM_Town_Corner_House", build_corner, {
        "Wall": P("PropPlaster"), "Timber": P("PropWoodDark"), "Frame": P("PropTrimWhite"), "Roof": P("PropRoofRed"),
        "Window": P("PropWindow"), "Door": P("PropDoor"), "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"),
        "Shutter": P("PropGreen"), "Knob": P("PropBrass")}),
    Asset("SM_Town_MarketHall", build_markethall, {
        "Stone": P("PropStoneWarm"), "Arch": P("PropStoneLight"), "Wall": P("PropPlaster"), "Timber": P("PropWoodDark"),
        "Roof": P("PropRoofRed"), "Window": P("PropWindow"), "Frame": P("PropTrimWhite"), "Vane": P("PropBrass")}),
    Asset("SM_Town_Chapel", build_chapel, {
        "Stone": P("PropStoneLight"), "StoneDark": P("PropStoneMid"), "Roof": P("PropRoofSlate"),
        "Window": P("PropWindowLit"), "Door": P("PropDoor"), "Trim": P("PropTrimWhite"), "Timber": P("PropWoodDark")}),
    Asset("SM_Town_Bandstand", build_bandstand, {
        "Deck": P("PropWoodLight"), "Post": P("PropTrimWhite"), "Roof": P("PropRoofTeal"), "Trim": P("PropYellow")}),
    Asset("SM_Town_Archway", build_archway, {
        "Stone": P("PropStoneMid"), "Quoin": P("PropStoneLight"), "Wall": P("PropPlaster"), "Timber": P("PropWoodDark"),
        "Roof": P("PropRoofRed"), "Window": P("PropWindow"), "Frame": P("PropTrimWhite")}),
    Asset("SM_Town_Statue", build_statue, {
        "Plinth": P("PropStoneLight"), "Statue": P("PropTownBronze"), "Plaque": P("PropMetalDark")}),
]

NO_COLLISION = []

EXTRA_COLOURS = {
    # weathered statue bronze: darker and browner than PropBrass so the statue doesn't read as a gold trophy
    "PropTownBronze": ((0.5, 0.29, 0.09), 0.12, 0.0, 0.5),
}
