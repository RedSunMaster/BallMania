"""Mole in One. Sealed departure mound and local garden palette. Dimensions in metres."""
import math
from kit_lib import Asset, Mesh, add_ring, bridge, poly_ring
from garden import hull, blob

EXTRA_COLOURS = {
    "BurrowGrass": ((0.117, 0.236, 0.063), 0.21, 0.0, 0.98),
    "BurrowOak": ((0.4, 0.202, 0.095), 0.18, 0.16, 0.92, (0.36, 0.145, 0.056)),
    "BurrowSoil": ((0.215, 0.114, 0.060), 0.21, 0.0, 1.0),
    "BurrowLip": ((0.305, 0.161, 0.073), 0.17, 0.0, 1.0),
    "BurrowTurf": ((0.25, 0.49, 0.06), 0.21, 0.0, 1.0),
}
VARIATION_SCALE = {"BurrowGrass": 520, "BurrowOak": 110, "BurrowSoil": 60}
NO_COLLISION = ["SM_Garden_ClosedHill"]
COMPLEX = []
RADIUS, HEIGHT, SEED = 0.92, 0.18, 921


def build():
    m = Mesh(NO_COLLISION[0], ["Soil", "Lip"], seed=SEED)
    rnd = m.rnd
    def ring(radius, z, angle, jitter):
        return add_ring(m, [(x, y, h+rnd.uniform(-jitter, jitter)) for x, y, h in
                            poly_ring(14, radius, radius*.95, z, rot=angle, rnd=rnd, jitter=.026)])
    foot = ring(RADIUS, -.024, 0, .005)
    flank = ring(RADIUS*.90, HEIGHT*.60, 10, .026)
    rim = ring(RADIUS*.73, HEIGHT, 0, .027)
    cap = ring(RADIUS*.49, HEIGHT*1.01, 11, .008)
    bridge(m, foot, flank, "Soil")
    bridge(m, flank, rim, "Soil")
    bridge(m, rim, cap, "Lip")
    m.face(cap, "Lip")
    m.face(foot[::-1], "Soil")
    for i in range(11):
        a = 2*math.pi*(i+rnd.uniform(-.3,.3))/11
        r = rnd.uniform(.76,1.08)
        s = rnd.uniform(.04,.096)
        hull(m,blob(rnd,(r*math.cos(a),r*math.sin(a),.038 if r>.91 else .081),
                    (s*1.25,s,s),n=9,zmin=-.016),"Soil")
    return [m.finish()]


ASSETS = [Asset(NO_COLLISION[0], build, {key: "/Game/BallMania/Art/Stylised/Kit/MI_Kit_Burrow"+key
                                         for key in ("Soil","Lip")})]
