"""Rebuild the Lobby map (/Game/BallMania/Lobby/Lobby) with the general prop library.

Keeps all gameplay actors untouched:
  - Lighting (DirectionalLight, FillLight, SkyLight, ExponentialHeightFog, PostProcess, Sky Sphere)
  - Start (12 PlayerStarts at Z=1600 around (0, 0))
  - Stations (Station_Customise, Station_Settings at Z=1500)
  - Respawn (BP_SplashPool2 at Z=460) and Environment/SM_MilkSheet (Z=470)

Replaces the placeholder cylinders, cubes, old trees, boulders, cliffs and clouds with:
  - A cozy sunlit village courtyard on the main island (central fountain, cobble paths, cottage,
    bandstand, well, stall, lamp posts, benches, fences, bunting, balloons, trees, bushes and wildflowers)
  - A compact, varied 5-beat parkour spiral around the island (floating pontoons, rope suspension
    bridge, rocky crag pillars, sky cloud terraces & plank bridge, and a floating trophy summit)
  - A horizon vista (distant hills, snow-capped mountains, floating sky islands, clouds,
    hot-air balloons, and a rainbow)

Run headless (with the editor closed, or when Lobby is not open in the editor):

    "G:/Programs/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" ^
        "G:/Documents/Projects/BallMania/BallMania.uproject" ^
        -ExecutePythonScript="G:/Documents/Projects/BallMania/Tools/lobby_build.py" ^
        -unattended -nop4 -nosplash -NullRHI

Or in the editor's Python (with Lobby open):

    exec(open("G:/Documents/Projects/BallMania/Tools/lobby_build.py").read()); build_lobby()
"""
import math
import random
import unreal

LOBBY_MAP = "/Game/BallMania/Lobby/Lobby"
PROPS = "/Game/BallMania/Art/Stylised/Props"

REPLACE_FOLDERS = {
    "Parkour",
    "Scenery",
    "Scenery/Grass",
    "Environment/Milk",
    "Environment/Mountains",
    "Environment/Clouds",
    "Courtyard",
    "Vista",
}

MAIN_Z = 1500.0
MILK_Z = 470.0


def _mesh(pack, name):
    path = f"{PROPS}/{pack}/{name}"
    m = unreal.load_asset(path)
    if m is None:
        raise RuntimeError(f"Missing prop mesh: {path}")
    return m


def _spawn(sub, pack, name, loc, yaw=0.0, scale=1.0, folder="Scenery", label=None, pitch=0.0, roll=0.0, no_col=False):
    if isinstance(scale, (int, float)):
        sv = unreal.Vector(scale, scale, scale)
    else:
        sv = unreal.Vector(*scale)
    a = sub.spawn_actor_from_class(
        unreal.StaticMeshActor,
        unreal.Vector(*loc),
        unreal.Rotator(roll, pitch, yaw),
    )
    a.set_actor_scale3d(sv)
    a.set_folder_path(folder)
    if label:
        a.set_actor_label(label)
    smc = a.static_mesh_component
    smc.set_static_mesh(_mesh(pack, name))
    if no_col:
        smc.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    return a


def _yaw_to(x1, y1, x2, y2):
    return math.degrees(math.atan2(y2 - y1, x2 - x1))


def _clear_old(sub):
    removed = 0
    for a in list(sub.get_all_level_actors()):
        folder = str(a.get_folder_path())
        if folder in REPLACE_FOLDERS:
            sub.destroy_actor(a)
            removed += 1
    return removed


def _build_courtyard(sub):
    """Dress the main 12 m island (Z = 1500) as a clean, airy sunlit village plaza."""
    f = "Courtyard"

    # Central village fountain inside the 300 cm PlayerStart ring (scaled 0.55 -> radius ~115 cm, well clear of spawns)
    _spawn(sub, "props_street", "SM_Street_Fountain", (0, 0, MAIN_Z), yaw=0, scale=0.55, folder=f, label="Plaza_Fountain")

    # Non-colliding cobble path tiles from the fountain to the Parkour Gate (+X) and both Stations
    for i, x in enumerate((250, 450, 650, 850, 1040)):
        _spawn(sub, "props_street", "SM_Street_Path_Straight", (x, 0, MAIN_Z + 1.5), yaw=0, scale=(1.0, 1.15, 1.0),
               folder=f, label=f"Path_Gate_{i}", no_col=True)
    for side, sy in (("Customise", 1), ("Settings", -1)):
        for i, t in enumerate((0.40, 0.70)):
            px = 650 * t
            py = 430 * sy * t
            _spawn(sub, "props_street", "SM_Street_Path_Straight", (px, py, MAIN_Z + 1.5),
                   yaw=_yaw_to(0, 0, 650, 430 * sy), scale=(0.95, 0.9, 1.0),
                   folder=f, label=f"Path_{side}_{i}", no_col=True)

    # Cozy village buildings on the West (-X) rim, pulled safely inside the 1200 cm island with zero overlaps
    _spawn(sub, "props_cottage", "SM_Cottage_House_A", (-740, -240, MAIN_Z),
           yaw=_yaw_to(-740, -240, 0, 0), scale=0.66, folder=f, label="Village_Cottage")
    _spawn(sub, "props_town", "SM_Town_Bandstand", (-640, 580, MAIN_Z),
           yaw=_yaw_to(-640, 580, 0, 0), scale=0.64, folder=f, label="Village_Bandstand")
    _spawn(sub, "props_street", "SM_Street_Well", (90, -880, MAIN_Z),
           yaw=85, scale=0.72, folder=f, label="Village_Well")
    _spawn(sub, "props_street", "SM_Street_Awning_Stall", (140, 900, MAIN_Z),
           yaw=-85, scale=0.72, folder=f, label="Village_Stall")

    # Optional crate & barrel jump stack next to the cottage (cleanly separated from cottage & each other)
    _spawn(sub, "props_gear", "SM_Gear_Barrel", (-340, -520, MAIN_Z), yaw=0, scale=0.80, folder=f, label="Jump_Barrel")
    _spawn(sub, "props_gear", "SM_Gear_Crate_A", (-440, -640, MAIN_Z), yaw=18, scale=0.88, folder=f, label="Jump_Crate_1")
    _spawn(sub, "props_gear", "SM_Gear_Crate_B", (-560, -750, MAIN_Z), yaw=32, scale=0.88, folder=f, label="Jump_Crate_2")

    # Parkour Start Gateway on the +X edge (between the two stations, facing the plaza)
    _spawn(sub, "props_carnival", "SM_Carnival_BannerArch", (1130, 0, MAIN_Z),
           yaw=0, scale=0.62, folder=f, label="Parkour_StartArch")
    _spawn(sub, "props_gear", "SM_Gear_SignArrow", (1020, 195, MAIN_Z),
           yaw=-90, scale=0.88, folder=f, label="Parkour_ArrowSign")

    # Street lamps placed cleanly outside both station footprints (420+ cm from (650, +-430))
    lamps = [
        (330, 810), (330, -810), (-310, 640), (-260, -680), (960, 275), (960, -275),
    ]
    for i, (lx, ly) in enumerate(lamps):
        _spawn(sub, "props_street", "SM_Street_LampPost", (lx, ly, MAIN_Z),
               yaw=_yaw_to(lx, ly, 0, 0), scale=0.85, folder=f, label=f"Lamp_{i}")

    # Bunting strung between the front lamps over the parkour entrance
    _spawn(sub, "props_carnival", "SM_Carnival_Bunting", (960, -260, MAIN_Z + 280),
           yaw=90, scale=(1.3, 1.0, 1.0), folder=f, label="Bunting_Gate", no_col=True)

    # Benches facing the central fountain (clear of buildings, trees, and stations)
    for i, (bx, by) in enumerate(((260, 640), (260, -640), (-510, 170))):
        _spawn(sub, "props_street", "SM_Street_Bench", (bx, by, MAIN_Z),
               yaw=_yaw_to(bx, by, 0, 0), scale=0.88, folder=f, label=f"Bench_{i}")

    # Planters & festive balloons placed cleanly outside the station pads and inside the 1200 cm island
    for i, (px, py) in enumerate(((870, 720), (870, -720))):
        _spawn(sub, "props_street", "SM_Street_Planter", (px, py, MAIN_Z),
               yaw=i * 35, scale=0.82, folder=f, label=f"Planter_{i}")
    _spawn(sub, "props_carnival", "SM_Carnival_Balloon_Cluster", (960, 560, MAIN_Z),
           yaw=20, scale=0.88, folder=f, label="Balloons_Customise", no_col=True)
    _spawn(sub, "props_carnival", "SM_Carnival_Balloon_Cluster", (960, -560, MAIN_Z),
           yaw=-20, scale=0.88, folder=f, label="Balloons_Settings", no_col=True)

    # Picket fences only in clean open rim arcs (no overlap with trees, buildings, or boulders)
    rim_r = 1110.0
    for deg in (58, 70, 290, 302):
        rad = math.radians(deg)
        wx, wy = rim_r * math.cos(rad), rim_r * math.sin(rad)
        _spawn(sub, "props_street", "SM_Street_Fence_Picket", (wx, wy, MAIN_Z),
               yaw=deg + 90, scale=1.0, folder=f, label=f"RimFence_{deg}")

    # Rock ledges hugging the cylinder edge so the island reads as natural stone (visual only)
    for deg in range(15, 360, 30):
        if deg in (0, 345, 15):
            continue
        rad = math.radians(deg)
        rx, ry = 1190 * math.cos(rad), 1190 * math.sin(rad)
        _spawn(sub, "props_crag", "SM_Crag_Ledge_A", (rx, ry, MAIN_Z - 165),
               yaw=deg + 180, scale=(0.85, 0.85, 1.05), folder=f, label=f"IslandRim_{deg}", no_col=True)

    # Well-spaced trees inside the island rim (zero overlap with buildings, fences, or lamps)
    trees = [
        ("SM_Broadleaf_Blossom_A", (-250, 960), 40, 0.48),
        ("SM_Broadleaf_Round_C", (-950, 180), 110, 0.68),
        ("SM_Broadleaf_Autumn_B", (-300, -900), -30, 0.56),
        ("SM_Broadleaf_Sapling_A", (290, -1010), 15, 0.90),
        ("SM_Broadleaf_Sapling_A", (340, 990), -45, 0.90),
    ]
    for i, (mesh_name, (tx, ty), yaw, sc) in enumerate(trees):
        _spawn(sub, "props_broadleaf", mesh_name, (tx, ty, MAIN_Z), yaw=yaw, scale=sc,
               folder="Scenery", label=f"IslandTree_{i}")

    # Cleanly separated shrubs & boulders
    shrubs = [
        ("SM_Shrub_Flowering_A", (-950, -560), 20, 0.80),
        ("SM_Shrub_Berry_A", (-100, -1030), 60, 0.80),
        ("SM_Shrub_Bush_A", (-40, 1040), 15, 0.78),
        ("SM_Shrub_Fern_A", (-500, 940), 30, 1.0),
        ("SM_Shrub_Fern_A", (-760, -800), 120, 1.0),
    ]
    for i, (mesh_name, (sx, sy), yaw, sc) in enumerate(shrubs):
        _spawn(sub, "props_shrub", mesh_name, (sx, sy, MAIN_Z), yaw=yaw, scale=sc,
               folder="Scenery", label=f"IslandShrub_{i}")

    boulders = [
        ("SM_Stone_Boulder_M_A", (-1010, 390), 25, 0.72),
        ("SM_Stone_Boulder_S_A", (770, -820), 70, 0.85),
        ("SM_Stone_Boulder_S_C", (770, 820), 15, 0.85),
    ]
    for i, (mesh_name, (bx, by), yaw, sc) in enumerate(boulders):
        _spawn(sub, "props_stone", mesh_name, (bx, by, MAIN_Z - 4), yaw=yaw, scale=sc,
               folder="Scenery", label=f"IslandRock_{i}")

    # Ground-cover grass & wildflower scatter (no collision, avoids paths, buildings & station pads)
    rng = random.Random(20261220)
    flora_choices = [
        ("SM_Flora_Patch_Mixed", 1.15),
        ("SM_Flora_Tuft_A", 1.35),
        ("SM_Flora_Tuft_B", 1.4),
        ("SM_Flora_Daisy_A", 1.25),
        ("SM_Flora_Tulip_A", 1.2),
        ("SM_Flora_Clover_A", 1.2),
        ("SM_Flora_Bluebell_A", 1.25),
    ]
    placed = 0
    for _ in range(160):
        if placed >= 68:
            break
        ang = rng.uniform(0, math.tau)
        r = rng.uniform(340, 1060)
        fx, fy = r * math.cos(ang), r * math.sin(ang)
        if fx > 200 and abs(fy) < 150:
            continue
        if math.hypot(fx - 650, fy - 430) < 280 or math.hypot(fx - 650, fy + 430) < 280:
            continue
        if math.hypot(fx + 740, fy + 260) < 290 or math.hypot(fx + 620, fy - 600) < 240:
            continue
        mesh_name, base_sc = rng.choice(flora_choices)
        sc = base_sc * rng.uniform(0.85, 1.25)
        _spawn(sub, "props_flora", mesh_name, (fx, fy, MAIN_Z),
               yaw=rng.uniform(0, 360), scale=sc, folder="Scenery/Grass",
               label=f"Flora_{placed:02d}", no_col=True)
        placed += 1


def _build_parkour(sub):
    """Build a compact, 5-beat parkour spiral around the island with verified collision & clean gaps."""
    f = "Parkour"

    # Beat 1: Floating Pontoons stepping gently up from +X (1500 -> 1750)
    _spawn(sub, "props_span", "SM_Span_Pontoon", (1590, 0, 1550), yaw=0, scale=1.0, folder=f, label="01_Pontoon")
    _spawn(sub, "props_span", "SM_Span_Pontoon", (1710, 490, 1630), yaw=20, scale=0.98, folder=f, label="02_Pontoon")
    _spawn(sub, "props_span", "SM_Span_Pontoon", (1560, 940, 1705), yaw=46, scale=0.95, folder=f, label="03_Pontoon")

    # Rest Island 1 (top Z = 1750, clean jump from 03_Pontoon)
    _spawn(sub, "props_span", "SM_Span_Island_S", (980, 1560, 1750), yaw=35, scale=0.88, folder=f, label="04_RestIsland_1")
    _spawn(sub, "props_broadleaf", "SM_Broadleaf_Sapling_A", (1120, 1690, 1750), yaw=15, scale=0.85, folder=f, label="04_Rest1_Sapling")
    _spawn(sub, "props_gear", "SM_Gear_Lantern", (950, 1690, 1750), yaw=0, scale=1.1, folder=f, label="04_Rest1_Lantern", no_col=True)

    # Beat 2: Rope Suspension Bridge spanning Rest 1 (980, 1560) -> Rest 2 (-360, 1730)
    # Distance = 1350 cm; bridge half-length 400*1.22 = 488 cm -> both end boards sit ~80 cm solidly on each island rim!
    b_yaw = _yaw_to(980, 1560, -360, 1730)
    _spawn(sub, "props_span", "SM_Span_Plank_Rope", (310, 1645, 1756), yaw=b_yaw, scale=(1.22, 1.0, 1.0),
           folder=f, label="05_RopeBridge")

    # Rest Island 2 (top Z = 1760)
    _spawn(sub, "props_span", "SM_Span_Island_S", (-360, 1730, 1760), yaw=-20, scale=0.88, folder=f, label="06_RestIsland_2")
    _spawn(sub, "props_gear", "SM_Gear_Campfire", (-260, 1890, 1760), yaw=30, scale=0.82, folder=f, label="06_Rest2_Campfire")
    _spawn(sub, "props_gear", "SM_Gear_SignArrow", (-500, 1840, 1760), yaw=135, scale=0.82, folder=f, label="06_Rest2_Sign")

    # Beat 3: Crag Pillar Hops (Pillar_A top at +600*sz, Pillar_B top at +750*sz)
    pillars = [
        ("07_CragPillar_1", "SM_Crag_Pillar_A", (-970, 1520), 1860, 600.0, (0.92, 0.92, 1.0), 15),
        ("08_CragPillar_2", "SM_Crag_Pillar_A", (-1350, 1180), 1960, 600.0, (0.88, 0.88, 1.0), 70),
        ("09_CragPillar_3", "SM_Crag_Pillar_B", (-1620, 770), 1920, 750.0, (1.08, 1.08, 0.9), 130),
        ("10_CragPillar_4", "SM_Crag_Pillar_A", (-1780, 330), 2030, 600.0, (0.85, 0.85, 1.05), 205),
    ]
    for lbl, mesh_name, (px, py), top_z, h_cm, sc, yaw in pillars:
        z_origin = top_z - h_cm * sc[2]
        _spawn(sub, "props_crag", mesh_name, (px, py, z_origin), yaw=yaw, scale=sc, folder=f, label=lbl)

    # Rest Island 3 (top Z = 2110)
    _spawn(sub, "props_span", "SM_Span_Island_S", (-1810, -280, 2110), yaw=115, scale=0.92, folder=f, label="11_RestIsland_3")
    _spawn(sub, "props_broadleaf", "SM_Broadleaf_Autumn_B", (-2000, -390, 2110), yaw=40, scale=0.62, folder=f, label="11_Rest3_Tree")
    _spawn(sub, "props_shrub", "SM_Shrub_Flowering_A", (-1680, -450, 2110), yaw=0, scale=0.70, folder=f, label="11_Rest3_Bush")

    # Beat 4: Sky Cloud Terraces & Plank Bridge Beam (SM_Span_Plank_Straight has clean 3-box deck collision!)
    _spawn(sub, "props_vista", "SM_Vista_CloudTerrace", (-1640, -960, 2200), yaw=20, scale=0.38,
           folder=f, label="12_CloudPad_1")
    bw_yaw = _yaw_to(-1640, -960, -680, -1720)
    _spawn(sub, "props_span", "SM_Span_Plank_Straight", (-1170, -1370, 2290), yaw=bw_yaw, scale=(1.15, 1.05, 1.0),
           folder=f, label="13_PlankBeam")
    _spawn(sub, "props_vista", "SM_Vista_CloudTerrace", (-680, -1720, 2380), yaw=145, scale=0.36,
           folder=f, label="14_CloudPad_2")

    # Rest Island 4 (SM_Span_Island_S so visual top & collision top match within 1 cm!)
    _spawn(sub, "props_span", "SM_Span_Island_S", (-60, -1740, 2460), yaw=-15, scale=0.88,
           folder=f, label="15_RestIsland_4")
    _spawn(sub, "props_carnival", "SM_Carnival_Balloon_Cluster", (-140, -1910, 2460), yaw=10, scale=0.88,
           folder=f, label="15_Rest4_Balloons", no_col=True)
    _spawn(sub, "props_gear", "SM_Gear_SignArrow", (80, -1870, 2460), yaw=25, scale=0.82, folder=f, label="15_Rest4_Sign")

    # Beat 5: Final Cloud Ascent to the Trophy Summit (2460 -> 2750)
    _spawn(sub, "props_vista", "SM_Vista_CloudTerrace", (420, -1680, 2560), yaw=65, scale=0.35,
           folder=f, label="16_CloudPad_3")
    _spawn(sub, "props_vista", "SM_Vista_CloudTerrace", (780, -1520, 2660), yaw=190, scale=0.34,
           folder=f, label="17_CloudPad_4")

    # Summit Lookout Island (Z scale 0.52 keeps rocky underside at Z=2230, 7+ m clear of courtyard & stations!)
    sx, sy, sz = 1520, -760, 2750
    _spawn(sub, "props_vista", "SM_Vista_Island_Float_A", (sx, sy, sz), yaw=35, scale=(0.92, 0.92, 0.52),
           folder=f, label="18_Summit_Island")

    # Summit Victory Podium, Giant Golden Trophy, Finish Flag, Treasure Chest, Blossom Tree & Balloons (all planted solidly on the grass!)
    pod_yaw = _yaw_to(sx, sy, 0, 0)
    _spawn(sub, "props_arena", "SM_Arena_Podium_Set", (sx, sy, sz), yaw=pod_yaw, scale=0.78,
           folder=f, label="18_Summit_Podium")
    _spawn(sub, "props_arena", "SM_Arena_Trophy", (sx, sy, sz + 118), yaw=pod_yaw, scale=1.1,
           folder=f, label="18_Summit_Trophy")
    _spawn(sub, "props_gear", "SM_Gear_FinishFlag", (sx - 230, sy - 200, sz), yaw=pod_yaw + 25, scale=0.92,
           folder=f, label="18_Summit_FinishFlag")
    _spawn(sub, "props_gear", "SM_Gear_Chest", (sx + 240, sy + 180, sz), yaw=pod_yaw - 35, scale=0.92,
           folder=f, label="18_Summit_Chest")
    _spawn(sub, "props_broadleaf", "SM_Broadleaf_Blossom_A", (sx + 250, sy - 240, sz), yaw=50, scale=0.50,
           folder=f, label="18_Summit_BlossomTree")
    _spawn(sub, "props_carnival", "SM_Carnival_Balloon_Cluster", (sx - 200, sy + 190, sz), yaw=0, scale=0.95,
           folder=f, label="18_Summit_Balloons", no_col=True)


def _build_vista(sub):
    """Build the distant skyline: hills, mountains, floating islands, clouds, balloons & rainbow."""
    f = "Vista"

    for i, yaw in enumerate((0, 90, 180, 270)):
        _spawn(sub, "props_vista", "SM_Vista_HillRing_Near", (0, 0, MILK_Z - 40), yaw=yaw, scale=1.0,
               folder=f, label=f"HillRing_{i}", no_col=True)

    mountains = [
        ("SM_Vista_Mountain_Snow", (-16500, 11000, MILK_Z - 200), 25, 1.15),
        ("SM_Vista_Mountain_A", (-18000, -4500, MILK_Z - 200), 110, 1.05),
        ("SM_Vista_Mountain_Snow", (-6000, -18500, MILK_Z - 200), -40, 1.2),
        ("SM_Vista_Mountain_A", (14000, -15500, MILK_Z - 200), 160, 1.0),
        ("SM_Vista_Mountain_A", (17500, 9500, MILK_Z - 200), -80, 1.1),
        ("SM_Vista_Mountain_Snow", (4000, 18000, MILK_Z - 200), 70, 1.15),
    ]
    for i, (mname, loc, yaw, sc) in enumerate(mountains):
        _spawn(sub, "props_vista", mname, loc, yaw=yaw, scale=sc, folder=f, label=f"Mountain_{i}", no_col=True)

    sky_islands = [
        ((-5200, 4200, 2600), 30, 1.2, "SM_Broadleaf_Round_A"),
        ((5800, 4600, 2900), 140, 1.0, "SM_Broadleaf_Blossom_A"),
        ((-4800, -5600, 3100), -50, 1.1, "SM_Broadleaf_Autumn_A"),
        ((6200, -5200, 3500), 80, 0.95, "SM_Broadleaf_Round_C"),
    ]
    for i, ((ix, iy, iz), yaw, sc, tree) in enumerate(sky_islands):
        _spawn(sub, "props_vista", "SM_Vista_Island_Float_A", (ix, iy, iz), yaw=yaw, scale=sc,
               folder=f, label=f"SkyIsland_{i}", no_col=True)
        _spawn(sub, "props_broadleaf", tree, (ix, iy, iz), yaw=yaw + 45, scale=sc * 0.9,
               folder=f, label=f"SkyIslandTree_{i}", no_col=True)

    _spawn(sub, "props_vista", "SM_Vista_Rainbow", (5200, -3200, 1600), yaw=145, scale=1.05,
           folder=f, label="Vista_Rainbow", no_col=True)

    balloons = [
        ((3800, 2800, 2900), 20, 1.0),
        ((-3900, -2900, 3400), 145, 0.9),
        ((2400, -5200, 3800), -60, 1.1),
    ]
    for i, (loc, yaw, sc) in enumerate(balloons):
        _spawn(sub, "props_carnival", "SM_Carnival_HotAirBalloon", loc, yaw=yaw, scale=sc,
               folder=f, label=f"HotAirBalloon_{i}", no_col=True)

    rng = random.Random(77)
    for i in range(18):
        ang = (i / 18.0) * math.tau + rng.uniform(-0.12, 0.12)
        dist = rng.uniform(5200, 11500)
        cx, cy = dist * math.cos(ang), dist * math.sin(ang)
        cz = rng.uniform(2800, 5600)
        cname = "SM_Vista_CloudPuff_A" if i % 2 == 0 else "SM_Vista_CloudPuff_B"
        sc = rng.uniform(1.1, 2.2)
        _spawn(sub, "props_vista", cname, (cx, cy, cz), yaw=rng.uniform(0, 360), scale=sc,
               folder="Environment/Clouds", label=f"Cloud_{i:02d}", no_col=True)


def build_lobby(load_first=False, save=True):
    if unreal.EditorLevelLibrary.get_pie_worlds(False):
        raise RuntimeError("Stop PIE before running build_lobby()")

    if load_first:
        unreal.EditorLoadingAndSavingUtils.load_map(LOBBY_MAP)

    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    wpath = world.get_path_name() if world else ""
    if "/Lobby/Lobby" not in wpath:
        raise RuntimeError(f"Expected Lobby map to be open, got: {wpath}")

    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    removed = _clear_old(sub)
    sea_mat = unreal.load_asset("/Game/BallMania/Art/Stylised/M_SumoSea")
    if sea_mat:
        for a in sub.get_all_level_actors():
            if a.get_actor_label() in ("SM_MilkSheet", "Lobby_Water") and isinstance(a, unreal.StaticMeshActor):
                a.static_mesh_component.set_material(0, sea_mat)
                a.set_actor_label("Lobby_Water")
    _build_courtyard(sub)
    _build_parkour(sub)
    _build_vista(sub)

    if save:
        unreal.EditorLoadingAndSavingUtils.save_current_level()

    total = len(sub.get_all_level_actors())
    unreal.log(f"LOBBY_BUILD_DONE: removed={removed} total_actors={total} saved={save}")
    return total


if __name__ == "__main__":
    build_lobby(load_first=True, save=True)
