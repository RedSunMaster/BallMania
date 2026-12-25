"""Gate Crashers scenery: where every piece goes and how the map is lit. Data only; Tools/gate_crashers_build.py places it.
Unreal centimetres from the deck centre (the map adds 2000 to z), Unreal yaw. Castle at +x (blue), barbican at -x (red).
The bridge is 24 m long (25 December 2026; it was 40 m, 8 m more at each end).
Row: mesh, x, y, z, yaw, scale, overrides {slot: material}, tags, end (chains only: the point the chain reaches)."""
import random
from math import cos, sin, radians

CASTLE = dict(Stone='CastleStone', Block='CastleStoneDark', Roof='CastleRoof', Top='CastleStoneDark')
GREENS = dict(Leaf='CastleLeaf', LeafTop='CastleLeafLight')
REEDS = dict(Blade='CastleGrass')
BLUE, RED = dict(Cloth='DuelBlue'), dict(Cloth='DuelRed')
PENNANT = dict(Flag='DuelBlue'), dict(Flag='DuelRed')
WATER = -500
# heights of SM_GCE_Land under each tree and building, so nothing floats. Measured offline: a piece
# moved to a spot not listed here uses the z in its row, so trace down to the land and add it
GROUND = {
    "-6900,-4300": -96, "-6555,-4426": -98, "-4800,-3900": -80, "-6200,3000": -206, "-7800,4100": -188, "-3800,2500": -110, "-3450,2250": -116,
    "-1450,3250": -104, "-1020,3090": -113, "-650,3600": -111, "-220,3440": -120, "120,3250": -123, "550,3090": -123, "-1183,-3075": -125,
    "-820,-2764": -123, "-1553,-2822": -121, "-793,-3267": -130, "-1464,-2780": -121, "-514,-3479": -144, "-63,-3706": -165, "-274,-3140": -137,
    "-675,-3822": -153, "383,-3468": -157, "-636,-3380": -137, "-1525,3583": -89, "-1701,3180": -104, "-1059,3471": -101, "-1979,3632": -80,
    "-1850,3280": -100, "-453,5693": -73, "-155,5340": -101, "-62,5925": -70, "-774,5431": -62, "373,5413": -108, "-611,6155": -60, "-605,5480": -70,
    "972,5828": -105, "1018,6252": -88, "485,5845": -85, "1427,5870": -121, "550,6461": -58, "541,5880": -84, "-3268,-3426": -91, "-2760,-3297": -106,
    "-3435,-3060": -98, "-3045,-3746": -88, "-2698,-2871": -114, "-3450,-3180": -93, "-2953,3837": -65, "-2804,3428": -89, "-2492,3963": -56,
    "-3358,3666": -70, "-2273,3369": -95, "-3150,3580": -79, "-4425,3780": -77, "-4641,4170": -84, "-4862,3607": -114, "-4052,3993": -63,
    "-5177,4172": -122, "-4950,3780": -115, "-8213,-5493": 21, "-8737,-5567": 31, "-8108,-5874": 34, "-8380,-5152": 7, "-8750,-5480": 31,
    "-7971,5248": -85, "-8051,5669": -33, "-8449,5172": -73, "-7541,5374": -87, "-8567,5784": -21, "-8450,5280": -61, "180,-5921": -116,
    "-155,-6252": -82, "572,-6153": -102, "-226,-5752": -130, "87,-6635": -49, "687,-5666": -149, "-223,-5980": -108, "-1738,-6053": -102,
    "-1634,-6471": -101, "-1264,-5960": -109, "-2160,-6194": -105, "-1112,-6567": -80, "-1950,-6080": -103, "1009,-6110": -124, "1315,-6459": -111,
    "1395,-5872": -157, "694,-6376": -87, "1841,-6378": -147, "859,-6080": -120, "-1525,7083": -104, "-1701,6680": -97, "-1059,6971": -76,
    "-1979,7132": -114, "-1311,6386": -78, "-1850,6780": -102, "-1040,-2090": -120, "-280,-2090": -120, "360,-2090": -120, "930,-2090": -120,
    "-860,2090": -120, "-100,2090": -120, "540,2090": -120, "1110,2090": -120,
}
LIGHT = dict(
    DirectionalLight=dict(pitch=-46, yaw=82, intensity=3.5, colour=(1.0, .85, .62)),
    FillLight=dict(pitch=-24, yaw=205, intensity=1.4, colour=(1.0, .82, .62)),
    SkyLight=dict(intensity=1.3, colour=(1.0, .88, .72)),
    ExponentialHeightFog=dict(z=-900, density=.006, falloff=.08, start=4500, opacity=.5, colour=(.80, .86, .90)),
)

END = 1200                 # the deck's ends. Whatever stands at an end is placed from here
MOAT = 1400                # where the ground starts again: half the hole in SM_GCE_Land

def inward(x):
    """A place drawn for the 40 m bridge: beyond its ends 8 m nearer, beside it squeezed with the moat."""
    return x-800 if x >= 2200 else x+800 if x <= -2200 else round(x*MOAT/2200)

def rows():
    out = []

    def put(mesh, x, y, z=0, yaw=0, scale=1, over=None, tags=(), end=None):
        # (GROUND holds the height of the land under each of these)
        if not mesh.startswith(('SM_GCE_', 'SM_GC_', 'SM_Vista_', 'SM_Olympus_', 'SM_Castle_')) or y > 3000 and mesh == 'SM_Castle_Pennant' and x < 2000:
            z = GROUND.get('%s,%s' % (x, y), z)
        out.append(dict(mesh=mesh, x=x, y=y, z=z, yaw=yaw, scale=scale, over=over or {}, tags=tuple(tags), end=end))

    put('SM_GCE_Water', 0, 0, WATER)
    put('SM_GCE_Land', 0, 0)
    for x in (-600, 0, 600):
        put('SM_GCE_Pier', x, 0)
    # side banks: low block walls with turf, instead of blank curtain walls stretched to 32 m
    for side in (-1, 1):
        for i in range(4):
            kind = 'B' if (i+(side > 0)) % 3 == 1 else 'A'
            put('SM_GCE_BankWall_'+kind, (i-1.5)*700, side*1910, WATER, 180 if side > 0 else 0)
    # castle and barbican end walls
    for end in (-1, 1):
        yaw = 180 if end > 0 else 0
        for side in (-1, 1):
            for i in range(5 if end > 0 else 3):
                put('SM_Castle_Wall_A', end*(END+265), side*(1650+i*580), -535, yaw, 1.45, CASTLE)
            put('SM_Castle_Banner', end*(END+95), side*1635, 60, yaw, 1.25, BLUE if end > 0 else RED)
            for y in (1620,):
                put('SM_GCE_FoamStrip', end*(END+90), side*y, WATER, 90*end)
            put('SM_GCE_FoamRing', end*(END+180), side*1100, WATER)
            put('SM_Castle_Pennant', end*(END+300), side*1910, 395, 25*side, 1.5, PENNANT[end < 0])
        put('SM_GCE_FoamStrip', end*(END-75), 0, WATER, 90*end, (2.0, 1, 1))
    for end in (-1, 1):
        put('SM_GCE_Threshold', end*(END+150), 0)
    for side in (-1, 1):
        put('SM_GCE_GatePost', -END, side*735)
    # drawbridge chains now reach a ring on the deck's edge, at either width
    for width, tag, x in ((400, 'NoExtension', END-760), (600, 'Extension', END-840)):
        for end in (-1, 1):
            for side in (-1, 1):
                ring = (end*x, side*(width+32), -40)
                put('SM_GCE_ChainRing', *ring, tags=(tag,))
                put('SM_GC_Chain', end*(END-80), side*655, 615, tags=(tag,), end=(ring[0], ring[1], ring[2]+100))
    # the castle itself: big towers beside the gatehouse, plain keep above it
    put('SM_GCE_Castle', -800, 0)                                     # the piece was drawn 8 m further out
    for side in (-1, 1):
        put('SM_Castle_Banner', 2285, side*2600, 1120, 180, 2.3, BLUE)
        put('SM_Castle_Pennant', 2750, side*2600, 1890, 25*side, 2.2, PENNANT[0])
        put('SM_Castle_Pennant', 4900, side*960, 2290, 25*side, 2.2, PENNANT[0])
        # outwork: castle wall on the near half of each bank, a thin strip of turf in front (as in the concept)
        for i in range(3):
            put('SM_Castle_Wall_A', 460+i*320, side*2420, -135, -90*side, .8, CASTLE)
        put('SM_Castle_Tower_Small', 270, side*2440, -135, -90*side, .82, CASTLE)
        put('SM_Castle_Pennant', 270, side*2440, 520, 160, 1.2, PENNANT[0])
        for x in (460,):
            put('SM_Castle_Banner', x, side*2345, 235, -90*side, .9, BLUE)
    # beyond the barbican: road, hamlet, windmill
    put('SM_Farm_Windmill', -6900, -4300, -110, -20, 1.5)
    hub = 2.45*150, 9.6*150                                           # WINDMILL_HUB in props_farm.py, scaled
    put('SM_Farm_Windmill_Sails', round(-6900+hub[0]*cos(radians(-20))), round(-4300+hub[0]*sin(radians(-20))), GROUND.get('-6900,-4300', -110)+hub[1], -20, 1.5)
    put('SM_Cottage_House_C', -4800, -3900, -70, 60, 1.05)
    put('SM_Cottage_House_A', -6200, 3000, -70, -60, 1.1)
    put('SM_Cottage_House_B', -7800, 4100, -60, 20, 1.15)
    put('SM_Farm_HayStack', -3800, 2500, -70, 0, 1.2)
    put('SM_Farm_HayBale_Round', -3450, 2250, -80, 70, 1.2)
    # tourney field on the +y side: three tents and pennants
    for i, (x, y, cloth) in enumerate(((-1450, 3250, 'DuelRed'), (-650, 3600, 'PropWhite'), (120, 3250, 'DuelBlue'))):
        put('SM_Gear_Tent', x, y, -115, -90+(-14, 0, 14)[i], 2.1, dict(Canvas=cloth, Flap='PropYellow'))
        put('SM_Castle_Pennant', x+430, y-160, -110, 20*i, 1.35, PENNANT[i == 0])
    # woods: mixed kinds in clumps with gaps, well back from the water
    rnd = random.Random(8)
    TREES = ('SM_Broadleaf_Round_A', 'SM_Broadleaf_Round_B', 'SM_Broadleaf_Oak_Giant', 'SM_Broadleaf_Poplar_A',
             'SM_Broadleaf_Round_C', 'SM_Broadleaf_Fruit_A')
    CLUMPS = ((-1750, -2900, 4), (-450, -3500, 5), (-2300, 3400, 4),
              (-400, 5600, 6), (1400, 6000, 5), (-3900, -3300, 5), (-3600, 3700, 5), (-5400, 3900, 5),
              (-9200, -5600, 4), (-8900, 5400, 5), (200, -6100, 6), (-2400, -6200, 5), (1900, -6200, 5), (-2300, 6900, 5))
    for cx, cy, n in CLUMPS:
        cx = inward(cx)
        for k in range(n):
            r, a = 230+110*k, k*2.4+cx           # radians
            name = TREES[2] if k == 0 and n > 4 else rnd.choice(TREES[:2]+TREES[3:])
            put(name, round(cx+r*cos(a)), round(cy+r*sin(a)*.8), -125, rnd.randrange(360), round(rnd.uniform(.85, 1.15), 2), GREENS)
        put('SM_Broadleaf_Bush_A', cx-350, cy-(120 if cy > 0 else -120), -125, rnd.randrange(360), 1.3, GREENS)
    # water's edge: reeds against the walls, lily pads, one moored boat
    for side in (-1, 1):
        for x in (-1190, -1100, -620, -540, 210, 800, 890, 1180):
            put('SM_Shrub_Reeds_A', x+40*side, side*1845, WATER-10, rnd.randrange(360), round(rnd.uniform(1.1, 1.6), 2), REEDS)
        for x, y in ((-1080, 1690), (-940, 1755), (690, 1700), (960, 1740)):
            put('SM_Shrub_LilyPad_A', -side*x, side*y, WATER+6, rnd.randrange(360), 1.2)
        for x in (-950, -190, 450, 1020):
            put('SM_Shrub_Bush_A', x+90*side, side*2090, -118, rnd.randrange(360), 1.1, GREENS)
    put('SM_Harbour_Rowboat', 430, -1740, WATER+4, 8, 1.25)
    # horizon
    for q in range(4):
        put('SM_Vista_HillRing_Near', 0, 0, -30, q*90, 1, dict(Grass='CastleHill', Shade='CastleHillShade'))
    for i, (x, y, z) in enumerate(((11500, 5200, 4300), (12000, -4600, 5200), (-11800, 4300, 4700), (-12200, -3200, 5600),
                                   (3500, 12200, 4600), (-4600, 12000, 5400), (4300, -12100, 5200), (-3400, -12300, 4400))):
        put('SM_Olympus_CloudBankA', x, y, z, i*39, 1.0)
    return out


if __name__ == '__main__':
    r = rows()
    print(len(r), 'pieces,', len({a['mesh'] for a in r}), 'meshes')
