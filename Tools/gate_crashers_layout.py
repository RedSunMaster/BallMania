"""Gate Crashers scenery: where every piece goes and how the map is lit. Data only; Tools/gate_crashers_build.py places it.
Unreal centimetres from the deck centre (the map adds 2000 to z), Unreal yaw. Castle at +x (blue), barbican at -x (red).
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
    "-7700,-4300": -127, "-5600,-3900": -106, "-7000,3000": -223, "-8600,4100": -218, "-4600,2500": -125, "-4250,2250": -125, "-1650,3250": -120,
    "-1220,3090": -119, "-850,3600": -122, "-420,3440": -124, "-80,3250": -130, "350,3090": -127, "-1978,-2876": -126, "-1532,-3109": -130,
    "-1730,-2540": -125, "-2147,-3216": -125, "-2100,-2780": -125, "-618,-3374": -148, "-424,-3771": -171, "-172,-3217": -145, "-1002,-3573": -148,
    "112,-3792": -179, "-800,-3380": -145, "-2084,3336": -108, "-2456,3642": -91, "-2419,3053": -114, "-1826,3639": -97, "-2650,3280": -105,
    "-521,5757": -77, "-464,5333": -93, "-39,5815": -81, "-957,5645": -81, "46,5200": -116, "-390,6224": -60, "-750,5480": -90, "1494,5832": -108,
    "1507,6258": -90, "1007,5825": -99, "1945,5896": -124, "1024,6444": -68, "1050,5880": -96, "-3965,-3124": -108, "-4049,-3544": -95,
    "-3481,-3168": -115, "-4423,-3139": -97, "-3601,-3780": -94, "-4250,-3180": -99, "-3378,3748": -76, "-3902,3825": -75, "-3445,3362": -99,
    "-3388,4115": -53, "-4206,3472": -77, "-3950,3580": -84, "-5612,3829": -110, "-5080,3808": -73, "-5610,4218": -102, "-5542,3467": -117,
    "-4837,4191": -64, "-5750,3780": -123, "-9165,-5782": 29, "-9012,-5374": 5, "-9637,-5686": 27, "-8709,-5815": 19, "-9550,-5480": 27,
    "-9128,5376": -64, "-8621,5244": -101, "-8998,5751": -26, "-9179,5012": -103, "-8261,5562": -73, "-9250,5280": -70, "312,-6261": -90,
    "278,-5835": -133, "-172,-6302": -85, "754,-6165": -106, "-223,-5685": -135, "155,-6723": -45, "-150,-5980": -110, "-2174,-6168": -108,
    "-2687,-6054": -107, "-2282,-6547": -104, "-2143,-5802": -111, "-3029,-6385": -108, "-2750,-6080": -108, "1719,-6087": -138, "1956,-6468": -114,
    "2145,-5898": -163, "1358,-6312": -107, "2492,-6451": -144, "1550,-6080": -132, "-2084,6836": -94, "-2456,7142": -115, "-2419,6553": -97,
    "-1826,7139": -89, "-2959,6995": -116, "-2650,6780": -107, "-1590,-2090": -124, "-390,-2090": -124, "610,-2090": -124, "1510,-2090": -124,
    "-1410,2090": -124, "-210,2090": -124, "790,2090": -124, "1690,2090": -124,
}
LIGHT = dict(
    DirectionalLight=dict(pitch=-46, yaw=82, intensity=3.5, colour=(1.0, .85, .62)),
    FillLight=dict(pitch=-24, yaw=205, intensity=1.4, colour=(1.0, .82, .62)),
    SkyLight=dict(intensity=1.3, colour=(1.0, .88, .72)),
    ExponentialHeightFog=dict(z=-900, density=.006, falloff=.08, start=4500, opacity=.5, colour=(.80, .86, .90)),
)

def rows():
    out = []

    def put(mesh, x, y, z=0, yaw=0, scale=1, over=None, tags=(), end=None):
        if not mesh.startswith(('SM_GCE_', 'SM_GC_', 'SM_Vista_', 'SM_Olympus_', 'SM_Castle_')) or y > 3000 and mesh == 'SM_Castle_Pennant' and x < 2000:
            z = GROUND.get('%s,%s' % (x, y), z)
        out.append(dict(mesh=mesh, x=x, y=y, z=z, yaw=yaw, scale=scale, over=over or {}, tags=tuple(tags), end=end))

    put('SM_GCE_Water', 0, 0, WATER)
    put('SM_GCE_Land', 0, 0)
    for x in (-1200, 0, 1200):
        put('SM_GCE_Pier', x, 0)
    # side banks: low block walls with turf, instead of blank curtain walls stretched to 32 m
    for side in (-1, 1):
        for i in range(6):
            kind = 'B' if (i+(side > 0)) % 3 == 1 else 'A'
            put('SM_GCE_BankWall_'+kind, (i-2.5)*700, side*1910, WATER, 180 if side > 0 else 0)
    # castle and barbican end walls
    for end in (-1, 1):
        yaw = 180 if end > 0 else 0
        for side in (-1, 1):
            for i in range(5 if end > 0 else 3):
                put('SM_Castle_Wall_A', end*2265, side*(1650+i*580), -535, yaw, 1.45, CASTLE)
            put('SM_Castle_Banner', end*2095, side*1635, 60, yaw, 1.25, BLUE if end > 0 else RED)
            for y in (1620,):
                put('SM_GCE_FoamStrip', end*2090, side*y, WATER, 90*end)
            put('SM_GCE_FoamRing', end*2180, side*1100, WATER)
            put('SM_Castle_Pennant', end*2300, side*1910, 395, 25*side, 1.5, PENNANT[end < 0])
        put('SM_GCE_FoamStrip', end*1925, 0, WATER, 90*end, (2.0, 1, 1))
    for end in (-1, 1):
        put('SM_GCE_Threshold', end*2150, 0)
    for side in (-1, 1):
        put('SM_GCE_GatePost', -2000, side*735)
    # drawbridge chains now reach a ring on the deck's edge, at either width
    for width, tag, x in ((400, 'NoExtension', 1240), (600, 'Extension', 1160)):
        for end in (-1, 1):
            for side in (-1, 1):
                ring = (end*x, side*(width+32), -40)
                put('SM_GCE_ChainRing', *ring, tags=(tag,))
                put('SM_GC_Chain', end*1920, side*655, 615, tags=(tag,), end=(ring[0], ring[1], ring[2]+100))
    # the castle itself: big towers beside the gatehouse, plain keep above it
    put('SM_GCE_Castle', 0, 0)
    for side in (-1, 1):
        put('SM_Castle_Banner', 3085, side*2600, 1120, 180, 2.3, BLUE)
        put('SM_Castle_Pennant', 3550, side*2600, 1890, 25*side, 2.2, PENNANT[0])
        put('SM_Castle_Pennant', 5700, side*960, 2290, 25*side, 2.2, PENNANT[0])
        # outwork: castle wall on the near half of each bank, a thin strip of turf in front (as in the concept)
        for i in range(5):
            put('SM_Castle_Wall_A', 620+i*320, side*2420, -135, -90*side, .8, CASTLE)
        put('SM_Castle_Tower_Small', 430, side*2440, -135, -90*side, .82, CASTLE)
        put('SM_Castle_Pennant', 430, side*2440, 520, 160, 1.2, PENNANT[0])
        for x in (1260,):
            put('SM_Castle_Banner', x, side*2345, 235, -90*side, .9, BLUE)
    # beyond the barbican: road, hamlet, windmill
    put('SM_Farm_Windmill', -7700, -4300, -110, -20, 1.5)
    hub = 2.45*150, 9.6*150                                           # WINDMILL_HUB in props_farm.py, scaled
    put('SM_Farm_Windmill_Sails', round(-7700+hub[0]*cos(radians(-20))), round(-4300+hub[0]*sin(radians(-20))), GROUND.get('-7700,-4300', -110)+hub[1], -20, 1.5)
    put('SM_Cottage_House_C', -5600, -3900, -70, 60, 1.05)
    put('SM_Cottage_House_A', -7000, 3000, -70, -60, 1.1)
    put('SM_Cottage_House_B', -8600, 4100, -60, 20, 1.15)
    put('SM_Farm_HayStack', -4600, 2500, -70, 0, 1.2)
    put('SM_Farm_HayBale_Round', -4250, 2250, -80, 70, 1.2)
    # tourney field on the +y side: three tents and pennants
    for i, (x, y, cloth) in enumerate(((-1650, 3250, 'DuelRed'), (-850, 3600, 'PropWhite'), (-80, 3250, 'DuelBlue'))):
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
        for k in range(n):
            r, a = 230+110*k, k*2.4+cx
            name = TREES[2] if k == 0 and n > 4 else rnd.choice(TREES[:2]+TREES[3:])
            put(name, round(cx+r*cos(a)), round(cy+r*sin(a)*.8), -125, rnd.randrange(360), round(rnd.uniform(.85, 1.15), 2), GREENS)
        put('SM_Broadleaf_Bush_A', cx-350, cy-(120 if cy > 0 else -120), -125, rnd.randrange(360), 1.3, GREENS)
    # water's edge: reeds against the walls, lily pads, one moored boat
    for side in (-1, 1):
        for x in (-1880, -1790, -980, -900, 330, 1240, 1330, 1850):
            put('SM_Shrub_Reeds_A', x+40*side, side*1845, WATER-10, rnd.randrange(360), round(rnd.uniform(1.1, 1.6), 2), REEDS)
        for x, y in ((-1700, 1690), (-1560, 1755), (1080, 1700), (1500, 1740)):
            put('SM_Shrub_LilyPad_A', -side*x, side*y, WATER+6, rnd.randrange(360), 1.2)
        for x in (-1500, -300, 700, 1600):
            put('SM_Shrub_Bush_A', x+90*side, side*2090, -118, rnd.randrange(360), 1.1, GREENS)
    put('SM_Harbour_Rowboat', 700, -1740, WATER+4, 8, 1.25)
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
