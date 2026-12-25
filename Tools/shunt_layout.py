"""Shunt! scenery: where every piece goes, how the yard is lit, the material overrides. Data only.
Unreal centimetres from ArenaCentre (the map adds its floor height, 2000), Unreal yaw and pitch. ORANGE's end is -X, BLUE's +X.
The sheds stand on the -Y side, so looking at them puts ORANGE on the left, the same as the track strip on the HUD.

    blender --background --python Saved/new_games/2026-12-25/shunt/art/preview.py -- ground
traces every tree and crate down to the land and writes the finished list to Tools/shunt_layout.json. The map script reads that file:
rows of dict(mesh, asset (its full path), x, y, z, yaw, pitch, scale [x, y, z], over {slot: MI_Kit_ name}, tags, group). tags: NoExtension = small yard
(up to 6 players), Extension = large yard (7 or more), none = both."""
import random
from math import cos, sin, hypot, pi

LEAF = dict(Leaf="CastleLeaf", LeafTop="CastleLeafLight")
PINE = dict(NeedleTip="CastleLeaf")
FERN = dict(Frond="CastleLeaf", Tip="CastleLeafLight")
BLADE = dict(Blade="CastleLeaf", Tip="RailGrass")
CRATE = dict(Wood="RailTimber", Frame="RailSleeper")
HILL = dict(Grass="CastleHill", Shade="CastleHillShade")
ORANGE, BLUE = "RailOrange", "RailBlue"
SMALL, LARGE = ("NoExtension",), ("Extension",)
LIGHT = dict(
    DirectionalLight=dict(pitch=-46, yaw=-58, intensity=3.6, colour=(1.0, .9, .72)),          # afternoon sun from (-X, +Y)
    FillLight=dict(pitch=-25, yaw=115, intensity=.9, colour=(.8, .88, 1.0)),                  # no shadows
    SkyLight=dict(intensity=1.1, colour=(.9, .95, 1.0)),
    ExponentialHeightFog=dict(z=-600, density=.005, falloff=.08, start=5000, opacity=.45, colour=(.74, .83, .90)),
    Sky=dict(material="/Game/BallMania/Minigames/MoleInOne/M_MO_SpringSky"),
)


def rows(ground=None):
    """ground(x, y, large) gives the height of the land; without it z is 0 for anything that stands on the land."""
    out = []

    def put(mesh, x, y, z=0, yaw=0, scale=1, over=None, tags=(), group="Yard", pitch=0):
        out.append(dict(mesh="SM_" + mesh, x=round(x, 1), y=round(y, 1), z=round(z, 1), yaw=round(yaw, 1), pitch=pitch,
                        scale=list(scale) if isinstance(scale, (tuple, list)) else [scale] * 3, over=over or {}, tags=list(tags), group=group))

    def stand(mesh, x, y, yaw=0, scale=1, over=None, tags=None, group="Dressing", sink=4):
        """On the land. If the two yards' land differs there, one copy for each."""
        a, b = (ground(x, y, big) if ground else 0 for big in (False, True))
        s = scale if isinstance(scale, (int, float)) else 1
        if tags or a is None or b is None or abs(a - b) > 3:
            for z, tag in ((a, SMALL), (b, LARGE)):
                if z is not None and (not tags or tags == tag):
                    put(mesh, x, y, z - sink * s, yaw, scale, over, tag, group)
        else:
            put(mesh, x, y, a - sink * s, yaw, scale, over, (), group)

    # ---- what is played on
    for tag, toe, beds, big in ((SMALL, 500, (0,), ""), (LARGE, 1100, (-600, 600), "Large")):
        put("Rail_Ground" + big, 0, 0, tags=tag)
        put("Rail_Land" + big, 0, 0, tags=tag, group="Scenery")
        put("Rail_BankLong", 0, toe, tags=tag)
        put("Rail_BankLong", 0, -toe, yaw=180, tags=tag)
        for x, y, yaw in ((2400, toe, 0), (3400, -toe - 1000, 90), (-3400, toe + 1000, -90), (-2400, -toe, 180)):
            put("Rail_BankEnd", x, y, yaw=yaw, tags=tag)
        for y in beds:
            for i in range(11):
                put("Rail_Track", (i - 5) * 400, y, 2, tags=tag, group="Track")
            for e, team, glyph in ((-1, ORANGE, "Rail_Glyph_Ring"), (1, BLUE, "Rail_Glyph_Spikes")):
                yaw, tint = (0 if e < 0 else 180), dict(Beam=team)
                put("Rail_Buffer", e * 2190, y, yaw=yaw, over=tint, tags=tag, group="Goals")
                put(glyph, e * (2190 - 60), y, 100, yaw, .95, tint, tag, "Goals")
                put("Rail_EndPaint", e * 2100, y, yaw=yaw, over=tint, tags=tag, group="Goals")
                put("Rail_EndBoard", e * 2520, y, yaw=yaw, over=tint, tags=tag, group="Goals")
                put(glyph, e * (2520 - 40), y, 475, yaw, 2.0, tint, tag, "Goals")
                for i in range(4):
                    put("Rail_Track", e * (2820 + 400 * i), y, 12, tags=tag, group="Track")
        for s in (-1, 1):
            for i in range(12):
                put("Rail_Fence", (i - 5.5) * 400, s * (toe + 1312), 270, 0 if s > 0 else 180, tags=tag, group="Fence")
            for e in (-1, 1):
                put("Rail_Fence", e * 2414, s * (toe + 1160), 270, 90 * -e, (.76, 1, 1), tags=tag, group="Fence")
    # ---- rolling stock past the ends
    for y, tag in ((0, SMALL), (600, LARGE)):
        put("Freight_Loco", 3420, y, 12, 180, tags=tag, group="Scenery")
        put("Freight_Boxcar", -3500, y, 12, 0, over=dict(Roof="RailSlate"), tags=tag, group="Scenery")
    put("Freight_Flatcar", 3500, -600, 12, 0, tags=LARGE, group="Scenery")
    put("Works_Wagon_Open", -3400, -600, 12, 0, tags=LARGE, group="Scenery")
    # ---- buildings on the -Y plateau, water tower on +Y
    stand("Rail_Shed", -900, -3100, 90, group="Buildings")
    stand("Rail_Store", 1350, -3250, 90, group="Buildings")
    stand("Rail_WaterTower", 1500, 2950, -120, group="Buildings")
    stand("Rail_Shed", 6900, 0, 180, 1.15, group="Buildings")
    stand("Rail_Store", -6700, -300, 0, 1.15, group="Buildings")
    # signals and lamps: outside the walls, never on the run-ups
    for tag, y in ((SMALL, 1860), (LARGE, 2460)):
        for x, s, yaw in ((-900, -1, 0), (2050, -1, 180), (-1250, 1, 0), (1150, 1, 180)):
            put("Rail_Signal", x, s * y, 268, yaw, tags=tag, group="Dressing")
        for e in (-1, 1):
            put("Rail_Signal", e * 2470, -470 if tag == SMALL else -1070, 0, 0 if e < 0 else 180, tags=tag, group="Dressing")
            put("Rail_Lamp", e * 2480, 470 if tag == SMALL else 1070, 0, -90, tags=tag, group="Dressing")
            for s in (-1, 1):
                put("Rail_Lamp", e * 620, s * (y + 50), 268, -90 * s, tags=tag, group="Dressing")
    # stacks of goods in front of the sheds
    for x, y, yaw, n in ((-1870, -2960, 12, 3), (-420, -2880, -8, 2), (-300, -2990, 20, 1), (380, -3030, 5, 3), (700, -2920, -15, 1), (2150, -2850, 30, 2), (1150, 2620, 10, 3), (1950, 2720, -20, 2),
                         (-1500, 2640, 15, 2), (3000, 1250, 25, 2), (-3050, -1250, -10, 3), (-2900, 420, 8, 1), (2950, -430, -12, 1)):
        for k in range(n):
            a = yaw * pi / 180
            dx = (k % 2) * 138
            if k == 2:
                z = (ground(x, y, True) or 0) if ground else 0
                put("Dock_Crate", x + 66 * cos(a), y + 66 * sin(a), z + 127, yaw + 18, .95, CRATE, group="Dressing", tags=LARGE if abs(y) < 2400 and abs(x) < 2400 else ())
            else:
                stand("Dock_Crate", x + dx * cos(a), y + dx * sin(a), yaw + 6 * k, over=CRATE, sink=3)
    for x, y in ((-1700, -2890), (-1640, -2960), (850, -3010), (1980, -2960), (1020, 2720), (1840, 2850), (-1330, 2720), (3110, 1390), (-3210, -1130)):
        stand("Dock_Barrel", x, y, x % 90, .9, sink=3)
    for x, y, yaw in ((-2500, -3500, 80), (2900, -3350, 95)):
        stand("Conifer_Log_A", x, y, yaw, over=dict(Moss="CastleLeaf"))
    # ---- trees: clumps with gaps, tall ones well back so the intro has open sky
    rnd = random.Random(12)
    kinds = "Broadleaf_Round_A Broadleaf_Round_B Broadleaf_Round_C Conifer_Pine_A Conifer_Pine_B".split()
    clumps = ((-2700, -3000, 3), (-3300, -2500, 4), (-2300, -5000, 5), (150, -5300, 5), (2900, -3000, 4), (3500, -2300, 3), (2500, -5000, 5), (-2100, 3000, 4), (-600, 3200, 3), (300, 2900, 2),
              (2500, 3000, 4), (-3400, 2500, 4), (3500, 2400, 4), (-1300, 4600, 5), (900, 4700, 5), (3200, 4300, 5), (-3600, 4300, 5), (5200, 1900, 5), (5300, -1900, 5), (-5200, 1800, 5), (-5100, -2100, 5),
              (7600, 2500, 5), (7700, -2600, 5), (-7600, 1500, 5), (-7600, -2500, 5), (0, 7000, 5), (-3300, 6800, 5), (3400, 7000, 5), (-3000, -7000, 5), (400, -7300, 5), (3600, -7000, 5))
    for cx, cy, n in clumps:
        for k in range(n):
            r, a = 110 + 150 * k, k * 2.4 + cx
            x, y = cx + r * cos(a), cy + r * sin(a) * .8
            name = rnd.choice(kinds)
            yaw, s = rnd.randrange(360), round(rnd.uniform(.85, 1.2), 2)
            if abs(y) < 2460 and abs(x) < 3500:
                continue
            stand(name, x, y, yaw, s, LEAF if "Broad" in name else PINE, group="Trees", sink=8)
        stand("Broadleaf_Bush_A", cx + 260, cy + 140, rnd.randrange(360), 1.0, LEAF, group="Trees", sink=8)
    # small yard only: trees where the large yard's banks would be, close in as in the concept
    for x, y, k, s in ((-2150, -2150, 4, 1), (-2080, -2420, 0, .95), (1950, -2200, 3, 1.05), (2250, -2080, 1, .9), (-450, 2300, 1, .9), (-1900, 2250, 0, 1), (650, 2250, 3, .95), (1900, 2200, 0, 1), (2250, 2350, 4, .9)):
        stand(kinds[k], x, y, x % 360, s, LEAF if k < 3 else PINE, SMALL, "Trees", 8)
    for x, y in ((-1750, -1980), (-700, -1960), (300, -2000), (1000, -1950), (1600, -2010), (-1400, 1980), (-250, 2010), (900, 1960), (1500, 2000), (2200, 1950)):
        stand("Shrub_Bush_A", x, y, x % 360, 1.05, LEAF, SMALL, sink=6)
    for x, y in ((-1700, -2560), (-600, -2540), (250, -2570), (1100, -2550), (1800, -2600), (-1000, 2560), (100, 2580), (900, 2550), (2100, 2560)):
        stand("Shrub_Bush_A", x, y, x % 360, 1.05, LEAF, LARGE, sink=6)
    # ---- grass, ferns and wheat on the banks: no collision, nothing taller than a ball, thin in the middle where players run
    for tag, toe in ((SMALL, 500), (LARGE, 1100)):
        rnd = random.Random(toe)
        for s in (-1, 1):
            for _ in range(46):
                up = rnd.choice((rnd.uniform(30, 180), rnd.uniform(180, 980), rnd.uniform(850, 1090), rnd.uniform(1265, 1295)))
                x = rnd.uniform(-2350, 2350)
                name = "Flora_Tuft_A" if up < 850 or rnd.random() < .3 else rnd.choice(("Flora_Tuft_Tall", "Shrub_Fern_A"))        # short where the low camera runs
                put(name, x, s * (toe + up), min(270, up * .27) - 3, rnd.randrange(360), round(rnd.uniform(.9, 1.35), 2) if "Flora" in name else .8,
                    FERN if "Fern" in name else BLADE, tag, "Grass")
    for _ in range(70):
        x, y = rnd.uniform(-4300, 4300), rnd.uniform(-4300, 4300)
        if (abs(y) > 2550 or abs(x) > 3500) and not (-3100 - 1500 < y < -2700 and -2100 < x < 2700):
            name = rnd.choice(("Flora_Tuft_Tall", "Flora_Tuft_Tall", "Shrub_Fern_B", "Stone_Boulder_S_A"))
            stand(name, x, y, rnd.randrange(360), 1.3, FERN if "Fern" in name else {} if "Boulder" in name else BLADE, group="Grass")
    # ---- horizon
    for q in range(4):
        put("Vista_HillRing_Near", 0, 0, 150, q * 90, .82, HILL, group="Vista")
    for i, (x, y, z) in enumerate(((3000, -9000, 3600), (-3600, -9500, 4200), (300, -11500, 3500), (9500, -3500, 4300), (10000, 3800, 3800), (-9800, -2500, 3900), (-10000, 4200, 4500), (1500, 10500, 4200), (-5200, 9200, 3700), (6000, 8800, 4600))):
        put("Vista_CloudPuff_A" if i % 3 else "Vista_CloudPuff_B", x, y, z, i * 71, 1.6 if i % 3 else 2.6, group="Vista")
    return out


if __name__ == "__main__":
    r = rows()
    print(len(r), "pieces,", len({a["mesh"] for a in r}), "meshes")
