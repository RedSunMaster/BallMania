"""Freight pack: railway and night train (general purpose).

Used for the Midnight Freight board (night train) and Shunt! (railway yard); it adds rolling stock, a station and
bridges to props_works (which has the rails, buffer stop, signal, open wagon and water tower). Toy proportions:
fat buffers, big wheels, bold bands of colour. Lamps and windows are on PropWindowLit / PropGlowWarm so they glow
at night. Front faces +X. Track runs along X.

Track and rolling stock rules (match props_works):
  * 1.5 m gauge, rails at y = +-0.75. Track origin is on the RAIL-TOP line (SM_Works_Rail_* hang 0.35 m below it).
  * Rolling stock origin is at rail-top level under the vehicle's centre: drop it on a SM_Works_Rail_* origin.
    Wheel flanges dip 5 cm below it, inside the rails.
  * Buffer centres at z 1.08 (same as SM_Works_Wagon_Open), buffer faces at x = +-L/2, so vehicles couple when
    their origins are (L1 + L2) / 2 apart.

Rolling stock (buffer-to-buffer length L):
  * SM_Freight_Loco        7.0 x 2.6 x 4.0   black steam loco, red wheels and buffer beams, brass dome and bands,
                                             tall chimney, cab (glowing firebox), cowcatcher and headlamp at +X.
                                             L = 7.0. Collision: 3 hulls (chassis, boiler, cab).
  * SM_Freight_Tender      4.2 x 2.7 x 3.3   coal tender, heaped coal, big red wheels with brass hubs on inside
                                             frames, brass leaf springs and number plates, glowing tail lamp.
                                             L = 4.2 (couple behind the loco, origins 5.6 m apart). Collision: 1 box.
  * SM_Freight_Carriage    9.0 x 3.0 x 3.6   teal coach, a row of lit windows each side, brass bands, curved roof
                                             with a flat walkable top (z 3.55), open end balconies (floor z 1.3,
                                             railings, gangway gap). L = 9.0. Collision: 3 hulls (underframe +
                                             balcony floors, body, roof).
  * SM_Freight_Boxcar      8.0 x 2.9 x 3.7   rusty box van, sliding door ajar on -Y (closed on +Y), roof walkway
                                             (top z 3.62) for rooftop running, end ladders. L = 8.0. Collision: 1 box.
  * SM_Freight_Flatcar     8.0 x 2.7 x 2.9   low wooden deck (top z 1.3) with two chained pale pine crates. L = 8.0.
                                             Collision: 3 hulls (deck, two crates).
Track side:
  * SM_Freight_Embankment  8.0 x 7.0 x 1.5   earth bank with a ballast top bed, tiles along X (ends at x = +-4).
                                             Origin on the RAIL-TOP line: the bed is at z -0.35, so a SM_Works_Rail_*
                                             at the same origin sits on it. Toe at z -1.85. Collision: 1 hull.
  * SM_Freight_Trestle     8.0 x 4.5 x 6.0   timber trestle carrying one track (rails and sleepers included), tiles
                                             along X, bents every 4 m. Origin on the RAIL-TOP line at the centre; the
                                             legs reach z -6.0. Collision: deck box only (top at sleeper top -0.12,
                                             like SM_Works_Rail_*); legs none.
  * SM_Freight_TunnelPortal 8.3 x 12.6 x 7.6 brick tunnel mouth facing +X (face at x 1.3) with stone arch ring and
                                             keystone, pilasters, and two brick wing walls with stone copings that
                                             flare out to (2.7, +-5.7) and slope down to the ground. Set in a faceted
                                             grass hill whose back slope runs to x -5.2, so it also stands alone.
                                             Bore 3.6 m wide, crown 4.7 m over the rail top; the bore runs back to
                                             x -1.5 and ends in a black card that does NOT collide, so a train can
                                             drive into the dark (the hill behind the card is visual only in the
                                             bore's width). Origin on the rail-top line at the centre of the portal
                                             wall's foot (base at z -0.35). Collision: 5 hulls (two sides with the
                                             back slope, top, two wing walls).
  * SM_Freight_LevelCrossing 7.5 x 5.7 x 3.5 boarded road crossing over one track (lay it on SM_Works_Rail_*: the
                                             boards fill between and beside the rails up to the rail top), road
                                             ramps down to the ground on both sides, two cross-buck signs with twin
                                             lamps, two barrier pedestals. Origin on the rail-top line at the centre.
                                             Collision: 3 hulls (deck, two ramps).
  * SM_Freight_LevelCrossing_Arm 5.6 x 0.3 x 0.5  (extra) striped barrier arm for the pedestals, closed (level).
                                             Origin at the HINGE; the arm reaches along -X. Place at (2.9, 2.0, 1.05)
                                             and (-2.9, -2.0, 1.05) turned 180 degrees about Z in the crossing's space.
                                             Raise by pitching the far end up about the local Y axis.
                                             Collision: 1 hull.
Station:
  * SM_Freight_Platform    8.0 x 4.2 x 1.0   brick platform, slab top at z 1.0, yellow safety line along the track
                                             edge at -Y (coping face at y -2.05), staggered uneven slabs, a back
                                             kerb, piers and a stone plinth on both faces, dark vents on the track
                                             face. Tiles along X (joints at x = +-4).
                                             Origin at the centre of the base. With its base on the ground next to
                                             SM_Works_Rail_* (rail top 0.35 above ground) put the track centre 1.6 m
                                             out from the edge (y -3.65): the coach floor is then a 0.65 m step up.
                                             Collision: 1 box.
  * SM_Freight_Platform_Canopy 8.0 x 4.2 x 4.1  two teal cast-iron columns (x = +-2, y 0.9) with brackets, a pitched
                                             slate canopy with white fretted valances front and back, a hanging
                                             lantern at x 0 and one on each column. Origin at the centre of the base: place on top of the
                                             platform (z 1.0 in its space). Tiles along X. Collision: roof hull and
                                             two column boxes.
  * SM_Freight_StationHouse 5.0 x 8.0 x 6.4  brick station with white quoins, slate roof, a front gable with a big
                                             clock, a blank name board over the door (for a decal), lit ticket window
                                             and waiting-room windows, two benches. Front faces +X (toward the
                                             platform). Origin at the centre of the foot. Collision: 2 hulls (body,
                                             roof); benches none.
  * SM_Freight_SignalBox   3.6 x 4.3 x 6.2   brick base, wooden lever room with lit windows all round, hipped slate
                                             roof, outside wooden stair on +Y climbing toward -X to a landing and door.
                                             Origin at the centre of the foot. Collision: 3 hulls (building, roof,
                                             stair ramp).
  * SM_Freight_BrakeLever  0.8 x 0.5 x 0.8   ground lever frame (the Shunt! brake): base plate, two notched quadrant
                                             cheeks, pivot boss. The lever itself is SM_Freight_BrakeLever_Arm so it can
                                             swing. Origin at the centre of the foot; LEVER AXIS at (0, 0, 0.3) along Y.
                                             Collision: 1 hull.
  * SM_Freight_BrakeLever_Arm 0.5 x 0.2 x 1.5  (extra) red throw lever with brass grip and catch handle, leaning 12
                                             degrees toward -X ("off"). Origin ON THE AXIS: place at (0, 0, 0.3) in the
                                             frame's space and pitch about local Y to throw it (about 24 degrees from
                                             back to forward). Collision: 1 hull.
"""
import math
from mathutils import Vector
from kit_lib import *
from props_palette import mi
from magma import hull, blob, prism, ccw, obox, arc_band
from dock import loft, beam
from props_works import box, bar, sweep, lathe, stripes, bolt, even, _mark, _place, GAUGE

# TUNE
BUF_Z = 1.08            # buffer centre height above the rail top (matches SM_Works_Wagon_Open)
FLOOR = 1.3             # coach / wagon floor top above the rail top
BALLAST_BOT = -0.35     # ground below the rail-top line (props_works)
SLEEPER_TOP = -0.12     # sleeper top below the rail-top line (props_works)
PLAT_H = 1.0            # platform top above its base
BOGIE_R = 0.4           # bogie wheel radius
DRIVER_R = 0.6          # loco driving wheel radius
TUNNEL_HALF = 1.8       # bore half width
TUNNEL_SPRING = 2.9     # bore springing height above the rail top (crown = spring + half width)
TRESTLE_DEPTH = 6.0     # trestle legs reach this far below the rail top
WING_X, WING_Y = 2.7, 5.7  # tunnel wing wall outer end (x, |y|)
WING_TOP = 4.6          # tunnel wing wall top where it meets the pilaster

NO_COLLISION = []


# ---- helpers -------------------------------------------------------------------------------------------------------
def remap(m, mark, fn):
    """Apply fn(Vector) -> tuple to every vertex added since `mark`."""
    for v in m.bm.verts:
        if v not in mark:
            v.co = Vector(fn(v.co))


def prism_x(m, pts_yz, x0, x1, slot, side=None):
    """Extrude a (y, z) outline along X."""
    mk = _mark(m)
    prism(m, ccw(pts_yz), x0, x1, slot, side)
    remap(m, mk, lambda p: (p.z, p.x, p.y))


def prism_y(m, pts_xz, y0, y1, slot, side=None):
    """Extrude an (x, z) outline along Y."""
    mk = _mark(m)
    prism(m, ccw(pts_xz), y0, y1, slot, side)
    remap(m, mk, lambda p: (p.x, p.z, p.y))


def shrink(pts, k):
    """Scale points toward their centroid (collision a little inside the visual)."""
    c = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    return [tuple(c[i] + (p[i] - c[i]) * k for i in range(3)) for p in pts]


def corners(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


def rwheel(m, x, y, r, slot, n=8, hub=None):
    """Railway wheel on the rail at (x, y): flange on the inside (toward y = 0), dipping 5 cm below the rail top."""
    sy = 1 if y > 0 else -1
    w = 0.13
    lathe(m, (x, y, r), (0, sy, 0), [(-w / 2 - 0.035, r + 0.05, slot), (-w / 2, r + 0.05, slot), (-w / 2, r, slot),
                                     (w / 2, r, slot), (w / 2 + 0.03, r * 0.78, slot)], n)
    if hub:
        lathe(m, (x, y, r), (0, sy, 0), [(w / 2, r * 0.3, hub), (w / 2 + 0.08, r * 0.24, hub)], 6, turn=30)


def wheelset(m, x, r, slot, axle, n=8, hub=None):
    for y in (-GAUGE, GAUGE):
        rwheel(m, x, y, r, slot, n, hub)
    bar(m, (x, -0.66, r), (x, 0.66, r), 0.09, axle)


def bogie(m, x, wslot, fslot, r=BOGIE_R, n=8):
    for dx in (-0.85, 0.85):
        wheelset(m, x + dx, r, wslot, fslot, n)
    for sy in (-1, 1):
        box(m, (x, sy * 0.97, r + 0.08), (2.3, 0.1, 0.3), fslot)                      # side frame
        for dx in (-0.85, 0.85):
            box(m, (x + dx, sy * 1.0, r), (0.28, 0.16, 0.26), fslot)                  # axle box
        box(m, (x, sy * 1.0, r + 0.3), (0.5, 0.16, 0.18), fslot)                      # spring
    box(m, (x, 0, r + 0.36), (0.5, 2.0, 0.2), fslot)                                  # bolster


def buffers(m, xe, beam_slot, buf_slot, n=8, width=2.5):
    """Headstock beam and two buffers whose faces sit on x = xe (xe > 0 at the +X end)."""
    sx = 1 if xe > 0 else -1
    box(m, (xe - sx * 0.45, 0, BUF_Z), (0.16, width, 0.34), beam_slot)
    for y in (-0.8, 0.8):
        lathe(m, (xe - sx * 0.37, y, BUF_Z), (sx, 0, 0), [(0.0, 0.08, buf_slot), (0.2, 0.08, buf_slot),
                                                         (0.2, 0.17, buf_slot), (0.34, 0.17, buf_slot),
                                                         (0.37, 0.14, buf_slot)], n, turn=22.5)
    box(m, (xe - sx * 0.25, 0, BUF_Z - 0.05), (0.3, 0.12, 0.12), buf_slot)            # coupling hook


def roof_arch(m, x0, x1, half, z0, rise, slot, thick=0.1, flat=0.55):
    """Curved coach roof along X: flat walkable strip of half width `flat` on top."""
    top = z0 + thick + rise
    prof = [(-half, z0), (-half, z0 + thick), (-half * 0.78, z0 + thick + rise * 0.6), (-flat, top), (flat, top),
            (half * 0.78, z0 + thick + rise * 0.6), (half, z0 + thick), (half, z0)]
    sweep(m, [[(x, y, z) for y, z in prof] for x in (x0, x1)], slot, fill=True)
    return top


def chain(m, pts, link, slot, w=0.085):
    """Chain along a polyline: flat links alternating flat / on edge."""
    pts = [Vector(p) for p in pts]
    k = 0
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length
        d = (b - a) / L
        n = max(1, round(L / link))
        side = d.cross(Vector((0, 0, 1))) if abs(d.z) < 0.95 else Vector((1, 0, 0))
        side.normalize()
        up = side.cross(d)
        for i in range(n):
            c = a + d * ((i + 0.5) * L / n)
            obox(m, c, d, side if k % 2 else up, (L / n * 1.2, w, 0.035), slot)
            k += 1


def bench(m, centre, rz, seat, leg):
    """Platform bench, 1.5 m long, seat top 0.45 m; built facing +X then turned by rz degrees."""
    mk = _mark(m)
    box(m, (0, 0, 0.43), (0.45, 1.5, 0.07), seat)
    obox(m, (-0.24, 0, 0.75), (0, 1, 0), (0.95, 0, 0.3), (1.5, 0.06, 0.36), seat)
    for y in (-0.6, 0.6):
        box(m, (0.15, y, 0.2), (0.06, 0.07, 0.4), leg)
        bar(m, (-0.18, y, 0.0), (-0.28, y, 0.95), 0.07, leg)
        box(m, (0.0, y, 0.37), (0.42, 0.07, 0.05), leg)
    _place(m, mk, centre, rz=rz)


# ---- rolling stock -------------------------------------------------------------------------------------------------
def build_loco():
    m = Mesh("SM_Freight_Loco", ["Body", "Trim", "Brass", "Wheel", "Chassis", "Lamp"], seed=501)
    R = DRIVER_R
    drivers = (-1.75, -0.5, 0.75)
    for x in drivers:
        wheelset(m, x, R, "Wheel", "Chassis", n=10, hub="Brass")
    wheelset(m, 2.4, 0.36, "Wheel", "Chassis", n=8)                                   # pony truck
    for sy in (-1, 1):
        box(m, (-0.1, sy * 0.5, 0.85), (6.4, 0.1, 0.8), "Chassis")                    # inner frames
        y = sy * 0.97
        bar(m, (drivers[0] - 0.08, y, R - 0.18), (drivers[-1] + 0.08, y, R - 0.18), 0.07, "Brass", h=0.13)
        bar(m, (drivers[-1], sy * 1.04, R - 0.18), (2.05, sy * 1.04, 0.95), 0.07, "Chassis", h=0.12)  # con rod
        # cylinder under the running board, brass end rings
        lathe(m, (1.85, sy * 1.0, 0.95), (1, 0, 0), [(0.0, 0.24, "Brass"), (0.06, 0.29, "Chassis"),
                                                     (0.84, 0.29, "Brass"), (0.9, 0.24, "Brass")], 8, turn=22.5)
    # running board (footplate) with red valance, splashers over the drivers
    box(m, (-0.05, 0, 1.3), (6.7, 2.6, 0.1), "Body")
    for sy in (-1, 1):
        box(m, (-0.05, sy * 1.28, 1.22), (6.7, 0.06, 0.1), "Trim")
    # boiler with brass bands, smokebox, door
    lathe(m, (-1.0, 0, 2.12), (1, 0, 0), [(0.0, 0.78, "Body"), (0.95, 0.78, "Brass"), (1.07, 0.8, "Body"),
                                          (2.25, 0.8, "Brass"), (2.37, 0.78, "Body"), (3.5, 0.78, "Body")], 10,
          cap_a="Body")
    lathe(m, (2.45, 0, 2.12), (1, 0, 0), [(0.0, 0.86, "Chassis"), (0.75, 0.86, "Chassis"), (0.75, 0.62, "Chassis"),
                                          (0.81, 0.55, "Chassis"), (0.85, 0.3, "Brass"), (0.87, 0.0, "Brass")], 10,
          cap_b="Brass")
    box(m, (2.85, 0, 1.55), (0.7, 1.3, 0.5), "Chassis")                               # saddle
    for sy in (-1, 1):
        bar(m, (-0.95, sy * 0.86, 2.42), (2.4, sy * 0.86, 2.42), 0.045, "Brass")       # handrail
    # chimney, dome, sand box, whistle
    loft(m, 8, [(0.3, 2.7, "Body"), (0.25, 3.42, "Trim"), (0.27, 3.54, "Body"), (0.43, 3.84, "Trim"),
                (0.41, 3.98, "Chassis")], centre=(2.58, 0), turn=22.5)
    loft(m, 8, [(0.44, 2.7, "Brass"), (0.42, 3.05, "Brass"), (0.3, 3.3, "Brass"), (0.1, 3.38, "Brass")],
         centre=(1.05, 0), turn=22.5)
    loft(m, 8, [(0.32, 2.7, "Body"), (0.3, 3.0, "Trim"), (0.24, 3.08, "Body"), (0.08, 3.16, "Body")],
         centre=(-0.2, 0), turn=22.5)
    # headlamp on the smokebox front
    chamfer_box(m, (3.12, 0, 3.2), (0.5, 0.56, 0.5), 0.04, "Body")
    obox(m, (3.17, 0, 3.5), (1, 0, 0.12), (0, 1, 0), (0.66, 0.64, 0.08), "Trim")
    lathe(m, (3.37, 0, 3.18), (1, 0, 0), [(0.0, 0.25, "Brass"), (0.06, 0.25, "Brass"), (0.06, 0.19, "Lamp"),
                                          (0.1, 0.16, "Lamp")], 8, cap_b="Lamp", turn=22.5)
    # cab: front sheet with round windows, side panels, pillars, curved roof, firebox glow
    box(m, (-1.0, 0, 2.35), (0.1, 2.5, 2.0), "Body")
    for y in (-0.72, 0.72):
        lathe(m, (-0.95, y, 2.85), (1, 0, 0), [(0.0, 0.2, "Brass"), (0.05, 0.2, "Brass"), (0.05, 0.14, "Lamp")], 8)
    for sy in (-1, 1):
        box(m, (-2.15, sy * 1.24, 1.83), (2.4, 0.1, 0.96), "Body")
        box(m, (-2.15, sy * 1.3, 2.24), (2.4, 0.03, 0.08), "Trim")                    # red lining
        box(m, (-1.12, sy * 1.24, 2.82), (0.24, 0.1, 1.04), "Body")
        box(m, (-3.2, sy * 1.24, 2.82), (0.2, 0.1, 1.04), "Body")
        box(m, (-2.15, sy * 1.24, 2.33), (2.3, 0.14, 0.06), "Trim")                   # window sill
    roof_arch(m, -3.45, -0.8, 1.4, 3.32, 0.2, "Body", thick=0.08, flat=0.4)
    box(m, (-1.08, 0, 1.75), (0.05, 0.5, 0.36), "Lamp")                               # firebox door glow
    box(m, (-3.28, 0, 1.62), (0.06, 2.3, 0.55), "Body")                               # low rear sheet
    # buffer beams, cowcatcher
    buffers(m, 3.5, "Trim", "Chassis")
    buffers(m, -3.5, "Trim", "Chassis")
    hull(m, [(2.88, sy * 1.05, z) for sy in (-1, 1) for z in (0.1, 0.9)] +
         [(3.44, sy * 0.14, 0.1) for sy in (-1, 1)] + [(3.18, sy * 0.2, 0.9) for sy in (-1, 1)], "Trim")
    for k in range(2):                                                                # dark slats on the plough
        z = 0.32 + 0.3 * k
        t = (z - 0.1) / 0.8
        xt, yt = 3.44 + (3.18 - 3.44) * t, 0.14 + 0.06 * t
        for sy in (-1, 1):
            bar(m, (xt + 0.03, sy * yt, z), (2.91 + 0.03, sy * 1.03, z), 0.05, "Chassis")
    cols = collision_hulls("SM_Freight_Loco", [
        corners(-3.45, 3.45, -1.25, 1.25, 0.2, 1.35),
        corners(-0.95, 3.25, -0.8, 0.8, 1.35, 2.95),
        corners(-3.4, -0.85, -1.3, 1.3, 1.35, 3.55)])
    return [m.finish()] + cols


def build_tender():
    m = Mesh("SM_Freight_Tender", ["Body", "Trim", "Coal", "Chassis", "Brass", "Lamp"], seed=502)
    for x in (-1.05, 1.05):                                                           # big red wheels, brass hubs
        wheelset(m, x, 0.5, "Trim", "Chassis", n=10, hub="Brass")
    for sy in (-1, 1):                                                                # solebar over the wheels;
        box(m, (0, sy * 1.02, 1.13), (3.7, 0.12, 0.2), "Chassis")                     # inside frames so the
        box(m, (0, sy * 0.52, 0.9), (3.0, 0.1, 0.36), "Chassis")                      # wheel faces show
        for x in (-1.05, 1.05):
            box(m, (x, sy * 0.52, 0.5), (0.3, 0.14, 0.26), "Chassis")                 # axle box
            box(m, (x, sy * 1.02, 0.98), (0.7, 0.1, 0.07), "Brass")                   # leaf spring over wheel
            for dx in (-0.25, 0.25):
                bar(m, (x + dx, sy * 1.02, 1.04), (x + dx * 1.3, sy * 1.02, 0.92), 0.06, "Chassis")
    buffers(m, 2.1, "Trim", "Chassis")
    buffers(m, -2.1, "Trim", "Chassis")
    chamfer_box(m, (0, 0, 1.93), (3.7, 2.5, 1.26), 0.06, "Body", jitter=0.01)
    chamfer_box(m, (0, 0, 2.06), (3.76, 2.56, 0.1), 0.02, "Trim")                     # red band
    chamfer_box(m, (0, 0, 1.5), (3.76, 2.56, 0.08), 0.02, "Trim")
    rim = []                                                                          # flared, open coal rail
    for z, hx, hy in ((2.55, 1.85, 1.25), (2.85, 1.93, 1.33), (2.85, 1.79, 1.19), (2.6, 1.73, 1.13)):
        rim.append([(sx * hx, sy * hy, z) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    sweep(m, rim, "Body", caps=False)
    hull(m, blob(m.rnd, (0.05, 0, 2.72), (1.72, 1.12, 0.5), n=20, rough=0.14, zmin=2.6), "Coal")
    for i in range(3):
        c = (m.rnd.uniform(-1.0, 1.0), m.rnd.uniform(-0.6, 0.6), 3.05 + m.rnd.uniform(0, 0.08))
        hull(m, blob(m.rnd, c, (0.22, 0.18, 0.15), n=8, rough=0.25), "Coal")
    box(m, (1.7, 0.75, 2.75), (0.35, 0.6, 0.35), "Chassis")                           # tool box at the front
    for sy in (-1, 1):                                                                # brass number plates
        chamfer_box(m, (0, sy * 1.29, 1.78), (0.9, 0.04, 0.34), 0.03, "Brass")
    lathe(m, (-1.86, 0.85, 2.3), (-1, 0, 0), [(0.0, 0.13, "Trim"), (0.1, 0.13, "Trim"),
                                               (0.12, 0.1, "Trim")], 8, turn=22.5)   # tail lamp
    lathe(m, (-1.97, 0.85, 2.3), (-1, 0, 0), [(0.0, 0.09, "Lamp"), (0.02, 0.05, "Lamp")], 8, turn=22.5)
    for y in (-0.35, 0.35):                                                           # ladder at the back
        bar(m, (-1.88, y, 1.3), (-1.88, y, 2.78), 0.05, "Chassis")
    for k in range(4):
        bar(m, (-1.9, -0.35, 1.5 + 0.34 * k), (-1.9, 0.35, 1.5 + 0.34 * k), 0.04, "Chassis")
    col = collision_box("SM_Freight_Tender", (4.1, 2.6, 2.7), (0, 0, 1.55))
    return [m.finish(), col]


def build_carriage():
    m = Mesh("SM_Freight_Carriage", ["Body", "Trim", "Window", "Roof", "Chassis"], seed=503)
    for x in (-3.0, 3.0):
        bogie(m, x, "Chassis", "Chassis")
    for sy in (-1, 1):
        box(m, (0, sy * 1.15, 1.08), (8.4, 0.14, 0.26), "Chassis")
    buffers(m, 4.5, "Chassis", "Chassis", width=2.3)
    buffers(m, -4.5, "Chassis", "Chassis", width=2.3)
    box(m, (0, 0, 1.25), (8.7, 2.75, 0.1), "Chassis")                                 # floor + balconies
    chamfer_box(m, (0, 0, 2.175), (7.1, 2.7, 1.75), 0.05, "Body", jitter=0.008)
    for sy in (-1, 1):
        y = sy * 1.36
        box(m, (0, y, 1.92), (7.14, 0.05, 0.08), "Trim")                              # waist band
        box(m, (0, y, 2.88), (7.14, 0.05, 0.08), "Trim")                              # cant rail
        for k in range(6):
            x = -2.75 + k * 1.1
            box(m, (x, y, 2.4), (0.78, 0.04, 0.68), "Window")
    for sx in (-1, 1):                                                                # end walls: door with window
        x = sx * 3.56
        box(m, (x, 0, 2.05), (0.04, 0.85, 1.5), "Trim")
        box(m, (x + sx * 0.01, 0, 2.45), (0.04, 0.5, 0.5), "Window")
        for y in (-0.85, 0.85):
            box(m, (x + sx * 0.01, y, 2.4), (0.04, 0.45, 0.6), "Window")
        # balcony: corner posts to the roof, side and end railings (gap in the middle for the gangway)
        xb = sx * 4.28
        for sy in (-1, 1):
            bar(m, (xb, sy * 1.3, 1.3), (xb, sy * 1.3, 3.07), 0.07, "Trim")
            bar(m, (sx * 3.6, sy * 1.3, 2.25), (xb, sy * 1.3, 2.25), 0.05, "Trim")
            bar(m, (sx * 3.6, sy * 1.3, 1.78), (xb, sy * 1.3, 1.78), 0.04, "Trim")
            bar(m, (xb, sy * 1.3, 2.25), (xb, sy * 0.45, 2.25), 0.05, "Trim")
            bar(m, (xb, sy * 0.45, 1.3), (xb, sy * 0.45, 2.25), 0.05, "Trim")
            bar(m, (xb, sy * 1.3, 1.78), (xb, sy * 0.45, 1.78), 0.04, "Trim")
            for z in (0.95, 0.6):                                                     # steps down at the sides
                box(m, (sx * 3.95, sy * 1.42, z), (0.5, 0.26, 0.05), "Chassis")
            bar(m, (sx * 3.72, sy * 1.42, 0.55), (sx * 3.72, sy * 1.42, 1.22), 0.04, "Chassis")
            bar(m, (sx * 4.18, sy * 1.42, 0.55), (sx * 4.18, sy * 1.42, 1.22), 0.04, "Chassis")
    roof_arch(m, -4.38, 4.38, 1.5, 3.05, 0.38, "Roof", thick=0.12, flat=0.6)
    for sx in (-1, 1):
        loft(m, 6, [(0.1, 3.4, "Roof"), (0.1, 3.68, "Roof"), (0.06, 3.72, "Roof")], centre=(sx * 2.0, 0))
    cols = collision_hulls("SM_Freight_Carriage", [
        corners(-4.45, 4.45, -1.38, 1.38, 0.25, FLOOR),
        corners(-3.55, 3.55, -1.36, 1.36, FLOOR, 3.05),
        corners(-4.38, 4.38, -1.5, 1.5, 3.05, 3.15) + corners(-4.38, 4.38, -0.6, 0.6, 3.55, 3.55)])
    return [m.finish()] + cols


def build_boxcar():
    m = Mesh("SM_Freight_Boxcar", ["Body", "Door", "Roof", "Chassis"], seed=504)
    for x in (-2.7, 2.7):
        bogie(m, x, "Chassis", "Chassis")
    for sy in (-1, 1):
        box(m, (0, sy * 1.15, 1.08), (7.4, 0.14, 0.26), "Chassis")
    buffers(m, 4.0, "Chassis", "Roof")
    buffers(m, -4.0, "Chassis", "Roof")
    chamfer_box(m, (0, 0, 2.35), (7.4, 2.7, 2.1), 0.05, "Body", jitter=0.01)
    for sy in (-1, 1):
        y = sy * 1.37
        box(m, (0, y, 1.36), (7.44, 0.06, 0.14), "Chassis")                           # bottom sill
        for k in range(9):
            x = -3.5 + k * 0.875
            if abs(x) < 1.3:
                continue
            box(m, (x, y, 2.35), (0.1, 0.06, 2.0), "Chassis")                         # ribs
        # door rails and door: -Y slid open 0.9 m (dark gap), +Y closed
        box(m, (0.3, sy * 1.4, 3.27), (3.2, 0.08, 0.08), "Chassis")
        box(m, (0.3, sy * 1.4, 1.42), (3.2, 0.08, 0.06), "Chassis")
        shift = 0.9 if sy < 0 else 0.0
        if sy < 0:
            box(m, (-0.47, y - 0.005, 2.3), (0.9, 0.04, 1.8), "Chassis")
        dx = shift
        box(m, (dx, sy * 1.44, 2.32), (1.85, 0.06, 1.85), "Door")
        for z in (1.55, 3.08):
            box(m, (dx, sy * 1.48, z), (1.9, 0.04, 0.1), "Chassis")
        obox(m, (dx, sy * 1.48, 2.32), (0.85, 0, 0.82), (0, 1, 0), (2.25, 0.04, 0.1), "Chassis")
        box(m, (dx + 0.82, sy * 1.5, 2.2), (0.08, 0.06, 0.35), "Roof")               # handle
    for sx in (-1, 1):                                                                # end ladders
        x = sx * 3.72
        for y in (0.65, 1.15):
            bar(m, (x, y, 1.4), (x, y, 3.45), 0.05, "Chassis")
        for k in range(6):
            bar(m, (x, 0.65, 1.6 + 0.35 * k), (x, 1.15, 1.6 + 0.35 * k), 0.04, "Chassis")
    loft(m, 8, [(0.04, 3.0, "Chassis"), (0.04, 3.55, "Chassis")], centre=(-3.78, -0.6))   # brake wheel
    lathe(m, (-3.78, -0.6, 3.55), (0, 0, 1), [(0.0, 0.25, "Chassis"), (0.04, 0.25, "Chassis")], 8)
    top = roof_arch(m, -3.8, 3.8, 1.42, 3.4, 0.08, "Roof", thick=0.08, flat=0.5)
    box(m, (0, 0, top + 0.03), (7.9, 0.6, 0.06), "Door")                              # walkway
    for x in range(-3, 4):
        box(m, (x * 1.1, 0, top + 0.07), (0.07, 0.62, 0.03), "Chassis")
    col = collision_box("SM_Freight_Boxcar", (8.0, 2.84, 3.42), (0, 0, 0.2 + 3.42 / 2))
    return [m.finish(), col]


def build_flatcar():
    m = Mesh("SM_Freight_Flatcar", ["Deck", "Crate", "Chain", "Chassis"], seed=505)
    for x in (-2.7, 2.7):
        bogie(m, x, "Chassis", "Chassis")
    for sy in (-1, 1):
        box(m, (0, sy * 1.2, 1.05), (7.5, 0.18, 0.32), "Chassis")
        for k in range(6):
            box(m, (-3.1 + k * 1.24, sy * 1.3, 1.05), (0.14, 0.1, 0.3), "Chassis")   # stake pockets
    buffers(m, 4.0, "Chassis", "Chain")
    buffers(m, -4.0, "Chassis", "Chain")
    for k in range(7):                                                                # deck planks
        y = -1.12 + k * 0.373
        box(m, (0, y, 1.25), (7.7, 0.35, 0.1), "Deck", jitter=0.012)
    crates = []
    for cx, w, d, h, rz in ((-1.9, 1.7, 1.9, 1.45, 0.0), (1.8, 1.45, 1.6, 1.1, 9.0)):
        mk = _mark(m)
        chamfer_box(m, (0, 0, h / 2), (w, d, h), 0.06, "Crate", jitter=0.01)
        for z in (0.1, h - 0.1):                                                      # battens round the crate
            box(m, (0, 0, z), (w + 0.04, d + 0.04, 0.14), "Deck")
        for sx in (-1, 1):
            obox(m, (sx * (w / 2 + 0.02), 0, h / 2), (0, d - 0.15, h - 0.25), (1, 0, 0),
                 (math.hypot(d - 0.15, h - 0.25), 0.04, 0.14), "Deck")
        chain(m, [(0, -d / 2 - 0.35, -0.02), (0, -d / 2 - 0.03, h + 0.02), (0, d / 2 + 0.03, h + 0.02),
                  (0, d / 2 + 0.35, -0.02)], 0.2, "Chain")
        _place(m, mk, (cx, 0, FLOOR), rz=rz)
        ca, sa = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        crates.append([(cx + x * ca - y * sa, x * sa + y * ca, z) for x in (-w / 2, w / 2) for y in (-d / 2, d / 2)
                       for z in (FLOOR, FLOOR + h)])
    cols = collision_hulls("SM_Freight_Flatcar", [corners(-4.0, 4.0, -1.32, 1.32, 0.3, FLOOR)] + crates)
    return [m.finish()] + cols


# ---- track side ----------------------------------------------------------------------------------------------------
def build_embankment():
    m = Mesh("SM_Freight_Embankment", ["Grass", "Dirt", "Ballast"], seed=506)
    B, T = BALLAST_BOT, BALLAST_BOT - 1.5
    # cross-section (y, z, slot of the edge to the next point), -Y to +Y over the top
    sec = [(-3.5, T, "Dirt"), (-3.1, T + 0.14, "Grass"), (-2.7, -1.45, "Grass"), (-2.3, -1.08, "Grass"),
           (-1.95, -0.72, "Grass"), (-1.65, -0.42, "Ballast"), (-1.4, B, "Ballast"), (1.4, B, "Ballast"),
           (1.65, -0.42, "Grass"), (1.95, -0.72, "Grass"), (2.3, -1.08, "Grass"), (2.7, -1.45, "Grass"),
           (3.1, T + 0.14, "Dirt"), (3.5, T, "Dirt")]
    xs = [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0]
    rings = []
    for i, x in enumerate(xs):
        inner = 0 < i < len(xs) - 1
        ring = []
        for j, (y, z, _) in enumerate(sec):
            dy = dz = dx = 0.0
            if inner and j not in (0, 6, 7, 13):
                small = j in (5, 8)
                dy = m.rnd.uniform(-0.05, 0.05) if small else m.rnd.uniform(-0.14, 0.14)
                dz = m.rnd.uniform(-0.03, 0.03) if small else m.rnd.uniform(-0.13, 0.13)
                dx = m.rnd.uniform(-0.3, 0.3)
            ring.append(m.bm.verts.new((x + dx, y + dy, z + dz)))
        rings.append(ring)
    n = len(sec)
    for a, b in zip(rings, rings[1:]):
        for j in range(n - 1):
            m.face((a[j], a[j + 1], b[j + 1], b[j]), sec[j][2])
        m.face((a[n - 1], a[0], b[0], b[n - 1]), "Dirt")                             # underside
    m.face(rings[0][::-1], "Dirt")
    m.face(rings[-1], "Dirt")
    for k in range(4):                                                                # a few stones in the grass
        x = -3.0 + k * 2.0 + m.rnd.uniform(-0.4, 0.4)
        y = (1 if k % 2 else -1) * m.rnd.uniform(2.3, 2.8)
        z = T + (3.5 - abs(y)) / 2.1 * 1.3 - 0.05
        hull(m, blob(m.rnd, (x, y, z), (0.28, 0.22, 0.16), n=8, rough=0.2), "Dirt")
    for k in range(6):                                                                # ballast spill on the shoulders
        x = -3.4 + k * 1.35
        y = (1 if k % 2 else -1) * 1.62
        hull(m, blob(m.rnd, (x, y, B - 0.1), (0.25, 0.14, 0.07), n=7, rough=0.2), "Ballast")
    col = collision_hulls("SM_Freight_Embankment", [
        [(x, y, z) for x in (-4.0, 4.0) for y, z in ((-3.5, T), (3.5, T), (-1.4, B), (1.4, B))]])
    return [m.finish()] + col


def build_trestle():
    m = Mesh("SM_Freight_Trestle", ["Timber", "Bolt", "Sleeper", "Rail"], seed=507)
    D = -TRESTLE_DEPTH
    for y in (-GAUGE, GAUGE):                                                         # rails
        box(m, (0, y, -0.06), (8.0, 0.12, 0.12), "Rail")
        box(m, (0, y, -0.105), (8.0, 0.2, 0.03), "Rail")
    for k in range(14):                                                               # sleepers
        x = -4.0 + (k + 0.5) * 8.0 / 14
        box(m, (x + m.rnd.uniform(-0.03, 0.03), m.rnd.uniform(-0.04, 0.04), -0.19), (0.26, 2.9, 0.14), "Sleeper",
            jitter=0.01)
    for sy in (-1, 1):
        box(m, (0, sy * 1.32, -0.06), (8.0, 0.2, 0.18), "Timber")                     # guard timbers
        box(m, (0, sy * 0.62, -0.5), (8.0, 0.32, 0.5), "Timber")                      # stringers
    for xb in (-2.0, 2.0):
        box(m, (xb, 0, -0.9), (0.38, 3.4, 0.3), "Timber")                             # cap
        box(m, (xb, 0, D + 0.15), (0.38, 4.5, 0.3), "Timber")                         # sill
        posts = [((-0.55, -1.05), (-0.55, -1.05)), ((0.55, 1.05), (0.55, 1.05)),
                 ((-1.45, -1.45), (-1.45, -2.05)), ((1.45, 1.45), (1.45, 2.05))]
        for (yt, _), (_, yb) in posts:
            bar(m, (xb, yt, -1.05), (xb, yb, D + 0.3), 0.28, "Timber")
        zg = (D - 1.05) / 2
        for sy in (-1, 1):                                                            # cross braces, girt
            yo = sy * (1.45 + 0.6 * (zg + 1.05) / (D + 0.3 + 1.05))
            bar(m, (xb + 0.17, sy * 0.5, -1.2), (xb + 0.17, yo * 1.0, zg), 0.1, "Timber", h=0.22, up=(1, 0, 0))
            bar(m, (xb + 0.17, sy * 0.5, D + 0.4), (xb + 0.17, yo * 1.0, zg), 0.1, "Timber", h=0.22, up=(1, 0, 0))
        bar(m, (xb - 0.17, -1.9, zg), (xb - 0.17, 1.9, zg), 0.12, "Timber", h=0.24, up=(1, 0, 0))
        for y in (-1.45, -0.55, 0.55, 1.45):
            bolt(m, (xb + 0.19, y, -0.9), (1, 0, 0), 0.06, 0.05, "Bolt")
        for y in (-1.6, 1.6):
            bolt(m, (xb + 0.19, y, zg), (1, 0, 0), 0.06, 0.05, "Bolt")
            bolt(m, (xb - 0.29, y * 1.15, zg), (-1, 0, 0), 0.06, 0.05, "Bolt")
    for sy in (-1, 1):                                                                # longitudinal girts
        box(m, (0, sy * 0.55, (D - 1.05) / 2), (8.0, 0.2, 0.24), "Timber")
        bar(m, (-1.85, sy * 0.72, -1.2), (1.85, sy * 0.72, (D - 1.05) / 2 + 0.1), 0.08, "Timber", h=0.2)
    col = collision_box("SM_Freight_Trestle", (8.0, 2.9, 0.6), (0, 0, SLEEPER_TOP - 0.3))
    return [m.finish(), col]


def build_tunnel_portal():
    m = Mesh("SM_Freight_TunnelPortal", ["Brick", "Stone", "Bore", "Grass"], seed=508)
    B, H, S = BALLAST_BOT, TUNNEL_HALF, TUNNEL_SPRING
    TOP = 6.2
    arch = [(H * math.cos(math.radians(a)), S + H * math.sin(math.radians(a))) for a in range(180, -1, -20)]
    wall = [(-4.0, B), (-H, B)] + arch + [(H, B), (4.0, B), (4.0, TOP), (-4.0, TOP)]
    prism_x(m, wall, 0.4, 1.3, "Brick")
    # stone arch ring with keystone, imposts, pilasters, coping
    n = 9
    for i in range(n):
        a0 = math.radians(180 - 180 * i / n + 1.2)
        a1 = math.radians(180 - 180 * (i + 1) / n - 1.2)
        key = i == n // 2
        r1 = H + (0.85 if key else 0.6)
        x1 = 1.5 if key else 1.42
        pts = []
        for a in (a0, a1):
            for r in (H - 0.02, r1):
                for x in (1.2, x1):
                    pts.append((x, r * math.cos(a), S + r * math.sin(a)))
        hull(m, pts, "Stone")
    for sy in (-1, 1):
        box(m, (1.36, sy * (H + 0.3), S - 0.12), (0.2, 0.7, 0.26), "Stone")          # impost
        box(m, (1.38, sy * 3.75, (B + TOP) / 2), (0.24, 0.6, TOP - B), "Stone", jitter=0.02)   # pilaster
        box(m, (1.36, sy * 3.75, B + 0.25), (0.34, 0.74, 0.5), "Stone")
    box(m, (0.9, 0, TOP + 0.15), (1.25, 8.3, 0.3), "Stone", jitter=0.02)
    # dark bore: inward-facing lining back to x -1.5 and a black end card (no collision)
    prof = [(-H, B)] + arch + [(H, B)]
    for (y0, z0), (y1, z1) in zip(prof, prof[1:]):
        mid = Vector((0, (y0 + y1) / 2, (z0 + z1) / 2))
        inward = Vector((0, -mid.y, S - mid.z if mid.z > S else 0.0))
        if inward.length < 1e-4:
            inward = Vector((0, -math.copysign(1, mid.y), 0))
        m.one_sided([(0.4, y0, z0), (0.4, y1, z1), (-1.5, y1, z1), (-1.5, y0, z0)], "Bore", inward)
    m.one_sided([(-1.5, y, z) for y, z in prof], "Bore", (1, 0, 0))
    m.one_sided([(-1.5, -H, B), (-1.5, H, B), (0.4, H, B), (0.4, -H, B)], "Bore", (0, 0, 1))   # floor under track
    # wing walls flaring out from the pilasters, sloping down to the ground, with stone copings
    wings = []
    for sy in (-1, 1):
        a0, a1 = Vector((0.95, sy * 4.05, 0)), Vector((WING_X, sy * WING_Y, 0))
        d = (a1 - a0).normalized()
        n = Vector((-d.y, d.x, 0)) * 0.3
        ztop = (WING_TOP, 1.15)
        pts = [(p.x + q.x, p.y + q.y, z) for p, zt in ((a0, ztop[0]), (a1, ztop[1])) for q in (n, -n)
               for z in (B, zt)]
        hull(m, pts, "Brick")
        wings.append(pts)
        cap_pts = []
        for p, zt in ((a0 - d * 0.05, ztop[0]), (a1 + d * 0.12, ztop[1])):
            for q in (n * 1.3, -n * 1.3):
                for dz in (-0.05, 0.2):
                    cap_pts.append((p.x + q.x, p.y + q.y, zt + dz))
        hull(m, cap_pts, "Stone")
        box(m, (a1.x + d.x * 0.05, a1.y + d.y * 0.05, B + 0.3), (0.75, 0.75, 0.6), "Stone", jitter=0.02)   # end pier
    # grass hill: a cap over the wall, banks behind the wings, and a back slope that closes the bore from behind
    r = m.rnd
    hull(m, [(x, y, 4.85) for x in (-1.6, 0.42) for y in (-4.25, -2.6, -1.0, 1.0, 2.6, 4.25)] +
         [(-1.55, r.uniform(-3.8, 3.8), r.uniform(6.6, 7.3)) for _ in range(5)] +
         [(0.35, y, z) for y, z in ((-3.6, 6.65), (-1.0, 7.0), (1.2, 6.9), (3.6, 6.6))], "Grass")
    for sy in (-1, 1):
        hull(m, [(x, sy * y, z) for x in (-1.6, 0.42) for y, z in ((2.0, B), (4.2, B), (2.0, 5.0), (4.2, 5.6))] +
             [(-0.6, sy * 4.4, 2.0), (0.3, sy * 4.35, 0.6)], "Grass")
        hull(m, [(0.85, sy * 4.2, B), (0.85, sy * 4.2, WING_TOP - 0.25), (WING_X - 0.1, sy * (WING_Y + 0.15), B),
                 (WING_X - 0.15, sy * (WING_Y + 0.1), 0.95), (0.9, sy * 6.3, B), (-1.6, sy * 6.2, B),
                 (-1.6, sy * 4.5, 5.7), (-0.4, sy * 5.5, r.uniform(3.8, 4.3)), (1.2, sy * 5.8, r.uniform(1.6, 2.0))],
             "Grass")
    back = [(-1.55, y, z) for y, z in ((-4.5, B), (4.5, B), (-4.45, 5.5), (4.45, 5.5), (-2.4, 6.9), (2.4, 6.9),
                                       (0.0, 7.15))]
    back += [(-3.1 + r.uniform(-0.2, 0.2), sy * y, z + r.uniform(-0.25, 0.25))
             for sy in (-1, 1) for y, z in ((6.0, B), (5.0, 3.4), (2.2, 5.2))]
    back += [(-3.1, 0.0, 5.5), (-5.2, -3.6, B), (-5.2, 3.6, B), (-5.0, -1.8, 1.9), (-5.0, 1.9, 2.1)]
    hull(m, back, "Grass")
    cols = collision_hulls("SM_Freight_TunnelPortal", [
        corners(-1.5, 1.45, -4.2, -H - 0.05, B, TOP + 0.3) + [(-4.6, -4.4, B), (-3.2, -4.2, 3.2)],
        corners(-1.5, 1.45, H + 0.05, 4.2, B, TOP + 0.3) + [(-4.6, 4.4, B), (-3.2, 4.2, 3.2)],
        corners(-1.5, 1.45, -4.2, 4.2, S + H + 0.05, TOP + 0.6) + [(-3.0, -3.0, 5.0), (-3.0, 3.0, 5.0)],
        shrink(wings[0], 0.92), shrink(wings[1], 0.92)])
    return [m.finish()] + cols


def build_level_crossing():
    m = Mesh("SM_Freight_LevelCrossing", ["Deck", "Road", "SignWhite", "SignRed", "Post", "Lamp"], seed=509)
    X = 2.5
    # boards from the sleeper tops to the rail top: between the rails and outside them (flangeways left open)
    for y0, y1, n in ((-0.62, 0.62, 3), (0.86, 1.5, 2), (-1.5, -0.86, 2)):
        for k in range(n):
            a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
            box(m, (0, (a + b) / 2, -0.065), (2 * X, b - a - 0.03, 0.11), "Deck", jitter=0.008)
    for sx in (-1, 1):
        box(m, (sx * (X + 0.1), 0, -0.07), (0.2, 3.0, 0.14), "Post")                  # end timbers
    # road ramps down to the ground on both sides
    for sy in (-1, 1):
        prism_x(m, [(sy * 1.5, BALLAST_BOT), (sy * 2.7, BALLAST_BOT), (sy * 2.7, BALLAST_BOT + 0.04),
                    (sy * 1.5, 0.0)], -X, X, "Road")
        box(m, (0, sy * 1.52, -0.18), (2 * X, 0.08, 0.36), "Post")                   # kerb timber
    # cross-buck signs with twin lamps, at diagonal corners facing the road
    for sx, sy in ((1, 1), (-1, -1)):
        mk = _mark(m)
        bar(m, (0, 0, BALLAST_BOT), (0, 0, 2.85), 0.13, "Post")
        box(m, (0, 0, BALLAST_BOT + 0.15), (0.35, 0.35, 0.3), "Post")
        for ang in (35, -35):
            d = Vector((math.cos(math.radians(ang)), 0, math.sin(math.radians(ang))))
            stripes(m, Vector((0, 0.1, 2.5)) - d * 0.85, Vector((0, 0.1, 2.5)) + d * 0.85, (0, 1, 0), 0.28, 0.05,
                    [0, 0.14, 0.86, 1.0], ["SignRed", "SignWhite", "SignRed"])
        box(m, (0, 0.1, 1.65), (1.3, 0.08, 0.14), "Post")
        for x in (-0.55, 0.55):
            lathe(m, (x, 0.1, 1.65), (0, 1, 0), [(0.0, 0.3, "Post"), (0.05, 0.3, "Post"), (0.05, 0.19, "Lamp"),
                                                 (0.13, 0.16, "Lamp")], 8, cap_b="Lamp")
            obox(m, (x, 0.25, 1.9), (1, 0, 0), (0, 1, -0.4), (0.4, 0.26, 0.04), "Post")  # hood
        _place(m, mk, (sx * (X + 0.4), sy * 2.45, 0), rz=0 if sy > 0 else 180)
    # barrier pedestals (arms are SM_Freight_LevelCrossing_Arm)
    for sx, sy in ((1, 1), (-1, -1)):
        x, y = sx * 2.9, sy * 2.0
        chamfer_box(m, (x, y, (BALLAST_BOT + 1.0) / 2), (0.26, 0.26, 1.0 - BALLAST_BOT), 0.03, "Post")
        box(m, (x, y, BALLAST_BOT + 0.15), (0.5, 0.5, 0.3), "Post")
        box(m, (x, y, 0.5), (0.3, 0.3, 0.2), "SignRed")
        box(m, (x, y, 0.7), (0.3, 0.3, 0.2), "SignWhite")
        box(m, (x, y, 1.05), (0.34, 0.5, 0.36), "Post")
        lathe(m, (x, y, 1.05), (0, 1, 0), [(-0.3, 0.1, "SignWhite"), (0.3, 0.1, "SignWhite")], 8)   # hinge pin
    cols = collision_hulls("SM_Freight_LevelCrossing", [
        corners(-X, X, -1.5, 1.5, BALLAST_BOT, -0.01)] +
        [[(x, sy * y, z) for x in (-X, X) for y, z in ((1.5, BALLAST_BOT), (2.7, BALLAST_BOT), (1.5, -0.01))]
         for sy in (-1, 1)])
    return [m.finish()] + cols


def build_crossing_arm():
    m = Mesh("SM_Freight_LevelCrossing_Arm", ["ArmRed", "ArmWhite", "Post"], seed=510)
    stripes(m, (0.05, 0, 0), (-5.3, 0, 0), (0, 0, 1), 0.12, 0.16, even(9), ["ArmRed", "ArmWhite"], slant=0.18)
    box(m, (0.3, 0, 0), (0.5, 0.18, 0.28), "Post")                                    # counterweight
    lathe(m, (0, 0, 0), (0, 1, 0), [(-0.14, 0.12, "Post"), (0.14, 0.12, "Post")], 8)  # hinge
    box(m, (-5.25, 0, -0.18), (0.08, 0.08, 0.3), "ArmRed")                            # drop tip
    lathe(m, (-2.6, 0, -0.1), (0, 0, -1), [(0.0, 0.05, "ArmRed"), (0.06, 0.07, "ArmRed")], 6)  # lamp boss
    col = collision_hulls("SM_Freight_LevelCrossing_Arm", [corners(-5.3, 0.55, -0.09, 0.09, -0.1, 0.1)])
    return [m.finish()] + col


# ---- station -------------------------------------------------------------------------------------------------------
def build_platform():
    m = Mesh("SM_Freight_Platform", ["Slab", "Edge", "Wall", "Vent"], seed=511)
    H, r = PLAT_H, m.rnd
    chamfer_box(m, (0, 0.1, (H - 0.12) / 2), (8.0, 3.8, H - 0.12), 0.03, "Wall")
    for sy, y in ((-1, -1.85), (1, 2.0)):                                             # stone plinth, both faces
        box(m, (0, y + sy * 0.03, 0.09), (8.0, 0.1, 0.18), "Slab", jitter=0.01)
    for k in range(4):                                                                # piers on both faces,
        x = -3.0 + 2.0 * k                                                            # capped in stone
        box(m, (x, -1.85, (H - 0.2) / 2), (0.36, 0.12, H - 0.2), "Wall", jitter=0.01)
        box(m, (x, 2.02, (H - 0.12) / 2), (0.36, 0.12, H - 0.12), "Wall", jitter=0.01)
        box(m, (x, 2.03, H - 0.2), (0.44, 0.16, 0.08), "Slab", jitter=0.01)
    for x in (-2.0, 0.0, 2.0):                                                        # dark arched vents
        prism_y(m, [(x - 0.22, 0.22), (x + 0.22, 0.22), (x + 0.22, 0.42), (x, 0.55), (x - 0.22, 0.42)],
                -1.83, -1.79, "Vent")
    box(m, (0, -1.8, H - 0.07), (8.0, 0.5, 0.14), "Slab", jitter=0.008)               # coping (overhangs)
    box(m, (0, -1.68, H + 0.004), (8.0, 0.16, 0.02), "Edge")                          # yellow line
    box(m, (0, 2.04, H - 0.05), (8.0, 0.16, 0.1), "Slab", jitter=0.008)               # back kerb
    xs = [-4.0, -2.55 + r.uniform(-0.1, 0.1), -0.9 + r.uniform(-0.15, 0.15), 0.75 + r.uniform(-0.1, 0.1),
          2.4 + r.uniform(-0.1, 0.1), 4.0]                                            # staggered, uneven slabs
    for j, (y0, y1) in enumerate(((-1.53, 0.2), (0.22, 1.96))):
        cuts = xs if j == 0 else [-4.0] + [x + (0.8 if x < 3.2 else -0.8) for x in xs[1:-1]] + [4.0]
        cuts = sorted(cuts)
        for x0, x1 in zip(cuts, cuts[1:]):
            chamfer_box(m, ((x0 + x1) / 2, (y0 + y1) / 2, H - 0.06 + r.uniform(-0.012, 0.01)),
                        (x1 - x0 - 0.035, y1 - y0 - 0.035, 0.12), 0.03, "Slab", jitter=0.012)
    col = collision_box("SM_Freight_Platform", (8.0, 4.0, H), (0, 0, H / 2))
    return [m.finish(), col]


def build_canopy():
    m = Mesh("SM_Freight_Platform_Canopy", ["Iron", "Roof", "Valance", "Lamp"], seed=512)
    YC = 0.9
    for x in (-2.0, 2.0):
        loft(m, 8, [(0.22, 0.0, "Iron"), (0.2, 0.3, "Iron"), (0.12, 0.4, "Iron"), (0.11, 3.05, "Iron"),
                    (0.2, 3.2, "Iron"), (0.2, 3.32, "Iron")], centre=(x, YC), turn=22.5)
        for y1, z1 in ((-1.4, 3.5), (1.9, 3.62)):                                     # brackets
            bar(m, (x, YC + (0.1 if y1 > YC else -0.1), 2.5), (x, y1 + (YC - y1) * 0.25, z1), 0.08, "Iron", h=0.12)
        for dx in (-1.0, 1.0):
            bar(m, (x + dx * 0.1, YC, 2.6), (x + dx, YC, 3.38), 0.08, "Iron", h=0.12)
    box(m, (0, YC, 3.42), (8.0, 0.22, 0.2), "Iron")                                   # girder
    for y in (-1.2, 1.7):
        box(m, (0, y, 3.55 if y < 0 else 3.68), (8.0, 0.12, 0.12), "Iron")
    roof = [(-2.05, 3.42), (YC, 3.92), (2.05, 3.7), (2.05, 3.82), (YC, 4.06), (-2.05, 3.56)]
    prism_x(m, roof, -4.0, 4.0, "Roof")
    # fretted valances (pointed teeth) along both eaves
    for y, ztop in ((-2.07, 3.46), (2.07, 3.74)):
        n = 20
        p = 8.0 / n
        pts = [(4.0, ztop), (-4.0, ztop)]
        for k in range(n):
            x = -4.0 + k * p
            pts += [(x, ztop - 0.3), (x + p / 2, ztop - 0.46)]
        pts.append((4.0, ztop - 0.3))
        prism_y(m, pts, y - 0.025, y + 0.025, "Valance")
    for x in (-2.0, 2.0):                                                             # column lanterns (track side)
        bar(m, (x, YC - 0.1, 2.45), (x, YC - 0.45, 2.45), 0.05, "Iron")
        loft(m, 4, [(0.06, 2.05, "Iron"), (0.13, 2.1, "Lamp"), (0.15, 2.35, "Iron"), (0.18, 2.4, "Iron"),
                    (0.03, 2.52, "Iron")], centre=(x, YC - 0.5), turn=45)
    # hanging lantern at x 0
    bar(m, (0, YC, 3.32), (0, YC, 2.95), 0.04, "Iron")
    loft(m, 4, [(0.08, 2.45, "Iron"), (0.17, 2.52, "Lamp"), (0.2, 2.82, "Iron"), (0.24, 2.88, "Iron"),
                (0.04, 3.0, "Iron")], centre=(0, YC), turn=45)
    cols = collision_hulls("SM_Freight_Platform_Canopy", [
        [(x, y, z) for x in (-4.0, 4.0) for y, z in roof],
        corners(-2.14, -1.86, YC - 0.14, YC + 0.14, 0.0, 3.3),
        corners(1.86, 2.14, YC - 0.14, YC + 0.14, 0.0, 3.3)])
    return [m.finish()] + cols


def window(m, x, y, z, w, h, face, slots=("Window", "Trim")):
    """Lit window on a wall facing +-X (face = 'x+' etc.) with a white sill and lintel."""
    gl, tr = slots
    if face[0] == "x":
        s = 1 if face[1] == "+" else -1
        box(m, (x, y, z), (0.06, w, h), gl)
        box(m, (x + s * 0.05, y, z - h / 2 - 0.06), (0.14, w + 0.2, 0.1), tr)
        box(m, (x + s * 0.02, y, z + h / 2 + 0.08), (0.08, w + 0.2, 0.16), tr)
        box(m, (x + s * 0.035, y, z), (0.04, 0.06, h), tr)
    else:
        s = 1 if face[1] == "+" else -1
        box(m, (x, y, z), (w, 0.06, h), gl)
        box(m, (x, y + s * 0.05, z - h / 2 - 0.06), (w + 0.2, 0.14, 0.1), tr)
        box(m, (x, y + s * 0.02, z + h / 2 + 0.08), (w + 0.2, 0.08, 0.16), tr)
        box(m, (x, y + s * 0.035, z), (0.06, 0.04, h), tr)


def build_station():
    m = Mesh("SM_Freight_StationHouse", ["Wall", "Trim", "Roof", "Window", "Clock", "Door", "Bench", "Iron"], seed=513)
    D, W = 2.2, 3.5
    chamfer_box(m, (0.05, 0, 0.15), (2 * D + 0.3, 2 * W + 0.2, 0.3), 0.03, "Trim")      # plinth
    chamfer_box(m, (0, 0, 2.05), (2 * D, 2 * W, 3.5), 0.03, "Wall")
    box(m, (2.35, 0, 2.05), (0.3, 2.6, 3.5), "Wall")                                   # front bay
    chamfer_box(m, (0, 0, 3.85), (2 * D + 0.16, 2 * W + 0.16, 0.16), 0.02, "Trim")    # cornice
    box(m, (2.36, 0, 3.85), (0.4, 2.76, 0.16), "Trim")
    # quoins
    for cx, cy in ((D, W), (D, -W), (-D, W), (-D, -W), (2.5, 1.3), (2.5, -1.3)):
        for k in range(5):
            z = 0.6 + 0.66 * k
            big = k % 2 == 0
            box(m, (cx, cy, z), (0.36 if big else 0.24, 0.24 if big else 0.36, 0.3), "Trim")
    # roofs: main ridge along Y with brick gables, front cross gable with the clock
    prism_y(m, [(-2.6, 3.72), (0.0, 5.45), (2.6, 3.72), (2.6, 3.9), (0.0, 5.63), (-2.6, 3.9)], -3.78, 3.78, "Roof")
    prism_y(m, [(-D, 3.8), (D, 3.8), (0.0, 5.3)], -3.5, 3.5, "Wall")
    prism_x(m, [(-1.3, 3.8), (1.3, 3.8), (0.0, 5.3)], 1.2, 2.5, "Wall")
    prism_x(m, [(-1.58, 3.66), (0.0, 5.45), (1.58, 3.66), (1.58, 3.84), (0.0, 5.63), (-1.58, 3.84)], 0.05, 2.78,
            "Roof")
    for sy in (-1, 1):                                                                 # chimneys
        box(m, (-0.7, sy * 2.4, 5.45), (0.55, 0.7, 1.5), "Wall", jitter=0.015)
        box(m, (-0.7, sy * 2.4, 6.25), (0.7, 0.85, 0.12), "Trim")
        loft(m, 6, [(0.1, 6.3, "Roof"), (0.1, 6.45, "Roof")], centre=(-0.7, sy * 2.4 + 0.15))
    # clock in the front gable
    lathe(m, (2.5, 0, 4.4), (1, 0, 0), [(0.0, 0.46, "Trim"), (0.07, 0.46, "Trim"), (0.07, 0.38, "Clock"),
                                        (0.09, 0.36, "Clock")], 12, cap_b="Clock")
    obox(m, (2.6, 0.06, 4.52), (0, 0.4, 1.0), (1, 0, 0), (0.28, 0.02, 0.05), "Iron")  # hour hand (about 1)
    obox(m, (2.6, -0.1, 4.5), (0, -0.55, 0.7), (1, 0, 0), (0.34, 0.02, 0.04), "Iron")  # minute hand (about 11)
    for a in range(0, 360, 90):
        box(m, (2.595, 0.3 * math.cos(math.radians(a)), 4.4 + 0.3 * math.sin(math.radians(a))),
            (0.01, 0.05, 0.05), "Iron")
    # door, fanlight, blank name board
    box(m, (2.52, 0, 1.35), (0.06, 1.0, 2.1), "Door")
    box(m, (2.55, 0, 2.55), (0.06, 1.0, 0.24), "Window")
    for y in (-0.58, 0.58):
        box(m, (2.54, y, 1.5), (0.08, 0.14, 2.5), "Trim")
    box(m, (2.54, 0, 2.75), (0.08, 1.3, 0.14), "Trim")
    box(m, (2.55, 0, 3.27), (0.06, 2.3, 0.62), "Roof")
    box(m, (2.58, 0, 3.27), (0.04, 2.1, 0.46), "Trim")
    # ticket window (-Y) with counter and hood, waiting room window (+Y) with a bench
    window(m, D + 0.01, -2.4, 1.75, 1.1, 1.0, "x+")
    box(m, (D + 0.2, -2.4, 1.2), (0.4, 1.3, 0.08), "Trim")
    obox(m, (D + 0.28, -2.4, 2.55), (0.9, 0, -0.45), (0, 1, 0), (0.6, 1.5, 0.06), "Roof")
    window(m, D + 0.01, 2.4, 1.9, 1.1, 1.3, "x+")
    bench(m, (D + 0.4, 2.4, 0.3), 0, "Bench", "Iron")
    for y in (-1.8, 1.8):
        window(m, -D - 0.01, y, 1.9, 0.9, 1.3, "x-")
    for sy in (-1, 1):
        window(m, 0.6, sy * (W + 0.01), 1.9, 0.9, 1.3, "y+" if sy > 0 else "y-")
    bench(m, (-0.9, -W - 0.4, 0.3), -90, "Bench", "Iron")
    cols = collision_hulls("SM_Freight_StationHouse", [
        corners(-D - 0.05, 2.5, -W - 0.05, W + 0.05, 0.0, 3.9),
        [(x, y, z) for y in (-3.78, 3.78) for x, z in ((-2.6, 3.72), (2.6, 3.72), (0.0, 5.63))]])
    return [m.finish()] + cols


def build_signal_box():
    m = Mesh("SM_Freight_SignalBox", ["Base", "Cabin", "Roof", "Window", "Frame", "Door"], seed=514)
    Y0, Y1 = -2.0, 1.0
    yc = (Y0 + Y1) / 2
    chamfer_box(m, (0, yc, 1.375), (2.8, 2.8, 2.75), 0.03, "Base", jitter=0.01)
    for y in (yc - 0.8, yc, yc + 0.8):                                                 # locking room windows
        box(m, (1.4, y, 1.35), (0.06, 0.42, 0.7), "Window")
        box(m, (1.43, y, 1.78), (0.06, 0.55, 0.12), "Frame")
    chamfer_box(m, (0, yc, 2.8), (3.12, 3.12, 0.14), 0.02, "Frame")
    chamfer_box(m, (0, yc, 3.2), (3.0, 3.0, 0.7), 0.02, "Cabin")
    box(m, (0, yc, 4.15), (2.92, 2.92, 1.2), "Window")
    chamfer_box(m, (0, yc, 4.9), (3.06, 3.06, 0.3), 0.02, "Cabin")
    for k in range(6):                                                                 # glazing bars all round
        t = -1.45 + k * 0.58
        for sx in (-1, 1):
            box(m, (sx * 1.47, yc + t, 4.15), (0.05, 0.07, 1.2), "Frame")
            box(m, (t, yc + sx * 1.47, 4.15), (0.07, 0.05, 1.2), "Frame")
    for sx in (-1, 1):
        box(m, (sx * 1.47, yc, 4.15), (0.05, 2.94, 0.05), "Frame")
        box(m, (0, yc + sx * 1.47, 4.15), (2.94, 0.05, 0.05), "Frame")
    box(m, (1.54, yc, 3.2), (0.04, 1.8, 0.4), "Frame")                                # blank name board
    box(m, (-1.0, Y1 + 0.03, 3.65), (0.75, 0.06, 1.75), "Door")
    # hipped roof and finial
    hull(m, [(sx * 1.78, yc + sy * 1.78, z) for sx in (-1, 1) for sy in (-1, 1) for z in (5.0, 5.1)] +
         [(0, yc, 6.0)], "Roof")
    loft(m, 4, [(0.06, 5.9, "Frame"), (0.06, 6.15, "Frame"), (0.01, 6.2, "Frame")], centre=(0, yc), turn=45)
    bar(m, (-0.6, yc - 0.7, 5.2), (-0.6, yc - 0.7, 5.95), 0.14, "Base")               # stove pipe
    # outside stair on +Y: bottom at +X, landing at the door (x -0.9 .. -1.5)
    n, rise = 8, 2.75 / 8
    for y in (Y1 + 0.06, Y1 + 0.94):
        bar(m, (1.6, y, 0.13), (-0.85, y, 2.7), 0.08, "Cabin", h=0.26)
    for i in range(n):
        x = 1.35 - 0.3 * i
        box(m, (x, Y1 + 0.5, rise * (i + 1) - 0.03), (0.3, 0.86, 0.06), "Cabin")
    box(m, (-1.2, Y1 + 0.5, 2.7), (0.66, 1.0, 0.1), "Cabin")
    for x in (-0.9, -1.48):
        bar(m, (x, Y1 + 0.95, 0.0), (x, Y1 + 0.95, 2.65), 0.1, "Cabin")
    yr = Y1 + 0.98
    bar(m, (1.55, yr, 0.95), (-0.85, yr, 3.7), 0.05, "Frame")
    bar(m, (-0.85, yr, 3.7), (-1.5, yr, 3.7), 0.05, "Frame")
    for i in (0, 3, 6):
        x = 1.5 - 0.3 * i
        bar(m, (x, yr, rise * (i + 1)), (x, yr, rise * (i + 1) + 0.95), 0.05, "Frame")
    bar(m, (-1.5, yr, 2.75), (-1.5, yr, 3.7), 0.05, "Frame")
    cols = collision_hulls("SM_Freight_SignalBox", [
        corners(-1.5, 1.5, Y0, Y1, 0.0, 5.05),
        [(sx * 1.75, yc + sy * 1.75, 5.0) for sx in (-1, 1) for sy in (-1, 1)] + [(0, yc, 5.95)],
        [(x, y, z) for y in (Y1, Y1 + 1.0) for x, z in ((1.65, 0.0), (-1.5, 0.0), (-1.5, 2.75), (-0.85, 2.75))]])
    return [m.finish()] + cols


# ---- brake lever ---------------------------------------------------------------------------------------------------
AXIS_Z = 0.3


def build_brake_lever():
    m = Mesh("SM_Freight_BrakeLever", ["Frame", "Lever", "Handle"], seed=515)
    chamfer_box(m, (0, 0, 0.06), (0.8, 0.5, 0.12), 0.02, "Frame", jitter=0.008)
    hull(m, corners(-0.22, 0.22, -0.16, 0.16, 0.1, 0.12) + corners(-0.1, 0.1, -0.12, 0.12, 0.24, 0.26), "Frame")
    for y in (-0.075, 0.075):                                                          # quadrant cheeks
        prism_y(m, arc_band(0, AXIS_Z, 0.38, 0.48, 35, 145, 8), y - 0.025, y + 0.025, "Frame")
        for a in (35, 145):                                                             # spokes to the pivot
            r = math.radians(a)
            bar(m, (0, y, AXIS_Z), (0.42 * math.cos(r), y, AXIS_Z + 0.42 * math.sin(r)), 0.06, "Frame", h=0.05)
        for a in (62, 90, 118):                                                         # notches along the rim
            r = math.radians(a)
            obox(m, (0.5 * math.cos(r), y, AXIS_Z + 0.5 * math.sin(r)), (-math.sin(r), 0, math.cos(r)), (0, 1, 0),
                 (0.05, 0.05, 0.05), "Frame")
    lathe(m, (0, 0, AXIS_Z), (0, 1, 0), [(-0.16, 0.07, "Handle"), (0.16, 0.07, "Handle")], 8)   # pivot pin
    for x in (-0.3, 0.3):
        bolt(m, (x, 0.17, 0.12), (0, 0, 1), 0.04, 0.03, "Handle")
        bolt(m, (x, -0.17, 0.12), (0, 0, 1), 0.04, 0.03, "Handle")
    box(m, (0.3, 0, 0.16), (0.14, 0.3, 0.08), "Lever")                                 # red "ON" stop
    col = collision_hulls("SM_Freight_BrakeLever", [corners(-0.4, 0.4, -0.25, 0.25, 0.0, 0.12) +
                                                    [(sx * 0.4, sy * 0.11, AXIS_Z + 0.4) for sx in (-1, 1)
                                                     for sy in (-1, 1)]])
    return [m.finish()] + col


def build_brake_lever_arm():
    m = Mesh("SM_Freight_BrakeLever_Arm", ["Lever", "Handle", "Frame"], seed=516)
    mk = _mark(m)
    bar(m, (0, 0, -0.12), (0, 0, 1.1), 0.1, "Lever", h=0.06, up=(0, 1, 0))
    loft(m, 4, [(0.06, 1.08, "Lever"), (0.06, 1.12, "Handle")], turn=45)
    lathe(m, (0, 0, 1.1), (0, 0, 1), [(0.0, 0.065, "Handle"), (0.04, 0.085, "Handle"), (0.18, 0.085, "Handle"),
                                     (0.24, 0.06, "Handle"), (0.26, 0.0, "Handle")], 8)
    bar(m, (0.07, 0, 0.25), (0.07, 0, 0.95), 0.03, "Frame")                            # catch rod
    obox(m, (0.12, 0, 0.98), (0.6, 0, 1), (0, 1, 0), (0.18, 0.05, 0.05), "Handle")     # catch handle
    box(m, (0.06, 0, 0.27), (0.08, 0.06, 0.08), "Frame")
    box(m, (0, 0, -0.1), (0.16, 0.12, 0.08), "Lever")                                   # tail
    _place(m, mk, (0, 0, 0), ry=-12)
    col = collision_hulls("SM_Freight_BrakeLever_Arm", [
        [(x * math.cos(math.radians(-12)) + z * math.sin(math.radians(-12)), y,
          -x * math.sin(math.radians(-12)) + z * math.cos(math.radians(-12)))
         for x in (-0.07, 0.1) for y in (-0.09, 0.09) for z in (-0.12, 1.36)]])
    return [m.finish()] + col


ASSETS = [
    Asset("SM_Freight_Loco", build_loco, {"Body": mi("PropBlack"), "Trim": mi("PropRed"), "Brass": mi("PropBrass"),
                                          "Wheel": mi("PropRed"), "Chassis": mi("PropMetalDark"),
                                          "Lamp": mi("PropGlowWarm")}),
    Asset("SM_Freight_Tender", build_tender, {"Body": mi("PropBlack"), "Trim": mi("PropRed"),
                                              "Coal": mi("PropStoneDark"), "Chassis": mi("PropMetalDark"),
                                              "Brass": mi("PropBrass"), "Lamp": mi("PropGlowWarm")}),
    Asset("SM_Freight_Carriage", build_carriage, {"Body": mi("PropTeal"), "Trim": mi("PropBrass"),
                                                  "Window": mi("PropWindowLit"), "Roof": mi("PropMetalDark"),
                                                  "Chassis": mi("PropMetalDark")}),
    Asset("SM_Freight_Boxcar", build_boxcar, {"Body": mi("PropRust"), "Door": mi("PropWoodMid"),
                                              "Roof": mi("PropMetal"), "Chassis": mi("PropMetalDark")}),
    Asset("SM_Freight_Flatcar", build_flatcar, {"Deck": mi("PropWoodMid"), "Crate": mi("PropSand"),
                                                "Chain": mi("PropMetal"), "Chassis": mi("PropMetalDark")}),
    Asset("SM_Freight_Embankment", build_embankment, {"Grass": mi("PropGrass"), "Dirt": mi("PropDirt"),
                                                      "Ballast": mi("PropStoneMid")}),
    Asset("SM_Freight_Trestle", build_trestle, {"Timber": mi("PropWoodMid"), "Bolt": mi("PropMetalDark"),
                                                "Sleeper": mi("PropWoodDark"), "Rail": mi("PropMetal")}),
    Asset("SM_Freight_TunnelPortal", build_tunnel_portal, {"Brick": mi("PropBrick"), "Stone": mi("PropStoneLight"),
                                                           "Bore": mi("PropBlack"), "Grass": mi("PropGrass")}),
    Asset("SM_Freight_LevelCrossing", build_level_crossing, {"Deck": mi("PropWoodMid"), "Road": mi("PropCobble"),
                                                             "SignWhite": mi("PropWhite"), "SignRed": mi("PropRed"),
                                                             "Post": mi("PropMetalDark"),
                                                             "Lamp": mi("PropGlowWarm")}),
    Asset("SM_Freight_LevelCrossing_Arm", build_crossing_arm, {"ArmRed": mi("PropRed"), "ArmWhite": mi("PropWhite"),
                                                               "Post": mi("PropMetalDark")}),
    Asset("SM_Freight_Platform", build_platform, {"Slab": mi("PropStoneLight"), "Edge": mi("PropYellow"),
                                                  "Wall": mi("PropBrick"), "Vent": mi("PropMetalDark")}),
    Asset("SM_Freight_Platform_Canopy", build_canopy, {"Iron": mi("PropRoofTeal"), "Roof": mi("PropRoofSlate"),
                                                       "Valance": mi("PropTrimWhite"), "Lamp": mi("PropGlowWarm")}),
    Asset("SM_Freight_StationHouse", build_station, {"Wall": mi("PropBrick"), "Trim": mi("PropTrimWhite"),
                                                     "Roof": mi("PropRoofSlate"), "Window": mi("PropWindowLit"),
                                                     "Clock": mi("PropWhite"), "Door": mi("PropRoofTeal"),
                                                     "Bench": mi("PropWoodMid"), "Iron": mi("PropBlack")}),
    Asset("SM_Freight_SignalBox", build_signal_box, {"Base": mi("PropBrick"), "Cabin": mi("PropWoodLight"),
                                                     "Roof": mi("PropRoofSlate"), "Window": mi("PropWindowLit"),
                                                     "Frame": mi("PropTrimWhite"), "Door": mi("PropDoor")}),
    Asset("SM_Freight_BrakeLever", build_brake_lever, {"Frame": mi("PropMetalDark"), "Lever": mi("PropRed"),
                                                       "Handle": mi("PropBrass")}),
    Asset("SM_Freight_BrakeLever_Arm", build_brake_lever_arm, {"Lever": mi("PropRed"), "Handle": mi("PropBrass"),
                                                               "Frame": mi("PropMetalDark")}),
]
