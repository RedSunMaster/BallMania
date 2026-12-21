"""Meltdown scenery, in metres. Shares only the material instances with the board.

Apron goes at floor height. The four drain bays line up with the inward pours
at UE yaw -17 + 90k after FBX flips Y. TapPool sits on the shaft's bottom disc.
DriveBase is under the gear actor, local X along the line of gears.
"""
import math
from kit_lib import Asset, Mesh, add_ring, bridge, cap, chamfer_box
from foundry import blob, hull, mi, obox, polar
from dock import beam

LAVA = {"Lava": mi("MagmaLava"), "Heat": mi("MagmaLavaHot"), "Crust": mi("MagmaCrust")}
IRON = {"Iron": mi("MagmaIron"), "Band": mi("MagmaIronDark")}
APRON = {**LAVA, **IRON, "Basalt": mi("MagmaBasalt"), "Rock": mi("MagmaBasaltDark"),
         "Cut": mi("MagmaStoneDark")}


def shelf_edge(a):
    # A 4.6 m mouth narrows towards each spout, between the two front feet.
    gap = abs((a - 17 + 45) % 90 - 45)
    return 25.8 + 2.3 * max(0, 1 - max(0, gap - 1.5) / 3)


def lava(m, inner, outer, heat):
    for i in range(len(inner)):
        j = (i + 1) % len(inner)
        main = "Heat" if m.rnd.random() < heat else "Lava"
        other = main if m.rnd.random() < .65 else ("Heat" if main == "Lava" else "Lava")
        m.face([inner[i], outer[i], outer[j]], main)
        m.face([inner[i], outer[j], inner[j]], other)


def crust(m, centre, size):
    hull(m, blob(m.rnd, centre, (size, .76*size, .43*size), n=11), "Crust")


def build_apron():
    m = Mesh("SM_Foundry_Apron", APRON, seed=717)
    rand = m.rnd.uniform
    # Concentrate angular samples at the bays. Leave wide facets in the rock.
    angles = sorted(set(range(0, 360, 2)).union(*(range(a-5, a+6) for a in range(17, 360, 90))))
    def row(profile):
        return add_ring(m, [polar(r, a, z) for a in angles for r, z in [profile(a)]])
    start = row(lambda a: (20.32, -.02))
    last = start
    def course(profile, slot):
        nonlocal last
        ring = row(profile)
        bridge(m, last, ring, slot)
        last = ring
    course(lambda a: (22.04, -.02), "Rock")
    course(lambda a: (22.31, -.24), "Basalt")
    course(lambda a: (22.47, -1.15), "Cut")
    for t, heat in ((.2, .08), (.42, .35), (.68, .58), (.84, .25), (1, .06)):
        ring = row(lambda a: (22.47 + (shelf_edge(a) - .34 - 22.47)*t + rand(-.09,.09),
                              -1.15 + rand(-.07, .07)))
        lava(m, last, ring, heat)
        last = ring
    course(lambda a: (shelf_edge(a) - .23, -.22), "Cut")
    course(lambda a: (shelf_edge(a), 0), "Basalt")
    course(lambda a: (37 + rand(-.35, .35), 0), "Rock")
    course(lambda a: (rand(39, 41), rand(-1.6,-.4)), "Basalt")
    course(lambda a: (rand(40, 42), rand(-5,-2.3)), "Rock")
    course(lambda a: (rand(37, 40), rand(-8,-6)), "Cut")
    course(lambda a: (20.32, -5), "Rock")
    bridge(m, last, start, "Rock")
    for i in range(76):
        a = (i + rand(0, .8))*360/76
        r = 22.87 if i%3 else 25.09
        crust(m, polar(r, a, -1.13), rand(.31, .62))
    # Follow the batter of the outer basalt courses under the wall cap.
    for i in range(24):
        a = 3.75 + 15*i
        x, y, _ = polar(1, a)
        ends = []
        for r,z in ((21.44,-.04), (21.29,1.64)):
            ends.append(add_ring(m, [(x*(r+d)-y*w, y*(r+d)+x*w, z)
                                     for d,w in ((-.075,-.21),(.115,-.21),(.115,.21),(-.075,.21))]))
        cap(m, ends[0], "Band", up=False)
        bridge(m, *ends, "Band")
        cap(m, ends[1], "Band")
        for z in (.29, 1.34):
            obox(m, polar(21.57-.09*z, a, z), (x,y), (.09,.155,.155), "Iron")
    return [m.finish()]


def build_pool():
    m = Mesh("SM_Foundry_TapPool", LAVA, seed=719)
    # Match the 36-sided bore. Sink the skirt into the disc, keeping every
    # visible face clear of its plane, over 1.2 m below the safety cutoff.
    base = add_ring(m, [polar(1.8, a, -.04) for a in range(0,360,10)])
    cap(m, base, "Crust", up=False)
    centre = m.bm.verts.new((0,0,.071))
    last = None
    for r in (.39, .81, 1.14, 1.51, 1.8):
        ring = add_ring(m, [polar(r + (m.rnd.uniform(-.07,.07) if r < 1.8 else 0), a,
                                  m.rnd.uniform(.025, .095)) for a in range(0,360,10)])
        if last is None:
            for i in range(len(ring)):
                m.face([centre, ring[i-1], ring[i]], "Heat")
        else:
            lava(m, last, ring, .77 if r <= 1.14 else .22)
        last = ring
    bridge(m, last, base, "Crust")
    for i in range(15):
        a = 24*i + m.rnd.uniform(-5,5)
        crust(m, polar(m.rnd.uniform(1.26,1.46),a,.067), m.rnd.uniform(.17,.32))
    for a,r in ((35,.62),(149,.92),(202,.71),(297,.98)):
        crust(m, polar(r,a,.072), .16)
    return [m.finish()]


def build_trunnion():
    """Connect the existing chain blocks to the sides of the tilted pot."""
    m = Mesh("SM_Foundry_Trunnion", IRON)
    beam(m,(0,-2.18,0),(0,2.18,0),.18,"Iron",10)
    for s in (-1,1):
        beam(m,(0,s*1.21,0),(0,s*1.69,0),.32,"Band",10)
        beam(m,(0,s*1.46,0),(0,s*1.57,0),.39,"Iron",10)
        beam(m,(0,s*1.85,0),(0,s*1.85,.48),.092,"Band",8)
    return [m.finish()]


def build_drive():
    m = Mesh("SM_Foundry_DriveBase", IRON, seed=721)
    for x,z,r in ((0,2.62,.55), (3.86,1.77,.33)):
        chamfer_box(m,(x,1.12,.185),(1.85,1.28,.37),.085,"Band")
        chamfer_box(m,(x,1.07,.51*z+.16),(1.24,.9,z+.2),.08,"Iron")
        chamfer_box(m,(x,1.07,z),(1.51,1.03,1.16),.08,"Band")
        rings = []
        for y, radius in ((-.68,r*1.1),(-.61,r*1.24),(-.51,r*1.24),(-.51,r),(1.69,r)):
            rings.append(add_ring(m, [(x+dx,y,z+dz) for dx,dz,_ in
                                      (polar(radius,a) for a in range(0,360,30))]))
        cap(m,rings[0],"Iron")
        for l,h,slot in zip(rings,rings[1:],("Band","Iron","Band","Iron")):
            bridge(m,l,h,slot)
        cap(m,rings[-1],"Iron",up=False)
    return [m.finish()]


ASSETS = [
    Asset("SM_Foundry_Apron", build_apron, APRON),
    Asset("SM_Foundry_TapPool", build_pool, LAVA),
    Asset("SM_Foundry_DriveBase", build_drive, IRON),
    Asset("SM_Foundry_Trunnion", build_trunnion, IRON),
]
NO_COLLISION = ["SM_Foundry_Apron", "SM_Foundry_DriveBase", "SM_Foundry_Trunnion"]
COMPLEX = ["SM_Foundry_TapPool"]
