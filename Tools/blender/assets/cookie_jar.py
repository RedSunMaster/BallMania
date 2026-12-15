"""Cookie jar: the landmark in the middle of Cookie Run. A wide, open jar with a big heap of cookies showing. No lid and
no decoration on the sides (both were tried and rejected): the cookies inside are what says "cookie jar".

  * SM_Jar_Body  4.7 m across, about 4.6 m tall with the heap. Origin = floor under the middle. Rim at z = 3.2.
Slots are named for the job. TUNE values at the top.
"""
import math
from mathutils import Vector
from kit_lib import *

K = "/Game/BallMania/Art/Stylised/Kit/"
BODY_SLOTS = {"Jar": K + "MI_Kit_Blueberry", "Trim": K + "MI_Kit_Cream", "Cookie": K + "MI_Kit_Cookie", "Chip": K + "MI_Kit_Chocolate"}

SIDES = 14          # TUNE: facets around the jar
RIM_Z = 3.2


def lathe(m, profile, slot_first, jitter=0.008):
    """profile = [(radius, z, slot of the band that ends at this ring)]. Returns the rings."""
    rings = [add_ring(m, poly_ring(SIDES, r, r, z, 0.0, m.rnd, jitter)) for r, z, _ in profile]
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], profile[k + 1][2] or slot_first)
    return rings


def cookie(m, centre, axis, radius, thick, chips, both=False, slot="Cookie"):
    """A chunky 10-sided cookie with chocolate chips on the face that points along `axis`."""
    axis = Vector(axis).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(axis)
    at = lambda x, y, z: Vector(centre) + rot @ Vector((x, y, z))
    wob = [m.rnd.uniform(0.92, 1.06) for _ in range(10)]
    rings = []
    for scale, z in ((0.86, -thick / 2), (1.0, -thick / 6), (1.0, thick / 6), (0.86, thick / 2)):
        rings.append(add_ring(m, [at(radius * scale * wob[i] * math.cos(2 * math.pi * i / 10),
                                     radius * scale * wob[i] * math.sin(2 * math.pi * i / 10), z) for i in range(10)]))
    cap(m, rings[0], slot, up=False)
    for k in range(3):
        bridge(m, rings[k], rings[k + 1], slot)
    cap(m, rings[-1], slot)
    for side in ((1, -1) if both else (1,)):
        for i in range(chips):
            a = 2 * math.pi * i / chips + m.rnd.uniform(-0.3, 0.3)
            d = radius * (0.0 if i == chips - 1 else m.rnd.uniform(0.42, 0.62))
            s = radius * m.rnd.uniform(0.20, 0.27)
            p = at(d * math.cos(a), d * math.sin(a), side * thick / 2)
            base = add_ring(m, [p + rot @ Vector((s * math.cos(a + j * math.pi / 2), s * math.sin(a + j * math.pi / 2), -0.01 * side)) for j in range(4)])
            top = m.bm.verts.new(p + axis * side * s * 1.15)
            m.face(base[::-1], "Chip")          # closed, so normals always point outwards
            for j in range(4):
                m.face((base[j], base[(j + 1) % 4], top), "Chip")


def build_body(name, seed):
    m = Mesh(name, ["Jar", "Trim", "Cookie", "Chip"], seed)
    prof = [(1.70, 0.00, None), (1.95, 0.12, "Trim"), (1.90, 0.34, "Trim"), (2.24, 0.80, "Jar"), (2.34, 1.42, "Jar"),
            (2.40, 1.50, "Trim"), (2.39, 1.86, "Trim"), (2.32, 1.94, "Trim"), (2.14, 2.50, "Jar"), (2.04, 2.82, "Jar"),
            (2.24, 2.90, "Trim"), (2.24, RIM_Z, "Trim"), (1.96, RIM_Z, "Trim"), (1.86, 2.60, "Jar")]
    rings = lathe(m, prof, "Jar")
    cap(m, rings[0], "Trim", up=False)
    cap(m, rings[-1], "Jar")
    # the heap: an outer ring of cookies leaning on the rim, a few stood above them and one on top, so every face shows
    for count, d, z, lean, turn, rad in ((7, 1.25, 3.20, 0.75, 0.0, 0.74), (4, 0.72, 3.85, 0.62, 0.45, 0.74), (1, 0.0, 4.40, 0.0, 0.0, 0.82)):
        for i in range(count):
            a = 2 * math.pi * i / count + turn
            tilt = (lean * math.cos(a), lean * math.sin(a), 1.0)
            cookie(m, (d * math.cos(a), d * math.sin(a), z), tilt, rad, 0.26, 5)
    # a plain mound underneath so there are no holes between them
    mound = [(1.86, 2.80), (1.25, 3.20), (0.60, 3.75), (0.15, 4.15)]
    rings = [add_ring(m, poly_ring(10, r, r, z, 0.0, m.rnd, 0.02)) for r, z in mound]
    cap(m, rings[0], "Cookie", up=False)
    for k in range(len(rings) - 1):
        bridge(m, rings[k], rings[k + 1], "Cookie")
    cap(m, rings[-1], "Cookie")
    ring = lambda r, z: [(r * math.cos(2 * math.pi * i / 10), r * math.sin(2 * math.pi * i / 10), z) for i in range(10)]
    hull = ring(1.9, 0.0) + ring(2.4, 1.6) + ring(2.24, RIM_Z) + ring(1.0, 4.2)
    return [m.finish()] + collision_hulls(name, [hull])


ASSETS = [
    Asset("SM_Jar_Body", lambda: build_body("SM_Jar_Body", 91), BODY_SLOTS),
]
