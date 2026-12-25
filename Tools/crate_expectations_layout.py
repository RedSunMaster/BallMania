"""Where every piece of the Crate Expectations dry dock goes, and how the crane is posed. Plain Python: the Blender mock-up
(Tools/blender/preview_drydock.py) and the map script both read it, so what was looked at is what gets built.

Unreal cm and yaw, z above the dock floor (the map puts the floor at z 2000). The camera looks from -Y, so +X is on the
LEFT of the screen and -X on the right."""
FLOOR_Z = 2000
CELL, LEVEL = 150, 160
KIT = "/Game/BallMania/Art/Stylised/Kit/"
QUAY, SEA, TIDE_START = 1200, 950, -40
RAIL_TOP = QUAY + 22
GANTRY_Y, GAUGE, LEG_X = 1050, 220, 230          # the crane stands on the far quay and reaches out over the dock
BEAM_Z, BEAM_Y, BEAM_UNDER = 1700, 200, 1640
TROLLEY_Z = BEAM_UNDER - 62
HOOK_H = 150                                     # the hook's origin to the top of the lid of the crate it holds
LID = 8                                          # a gold lid stands this far above its crate
CARRY_Z = 900                                    # underside of a carried crate: clear of a ball on a five-high stack (800 + 8 + 50)
FOV = 64.8                                       # across at 16:9 (half-height tangent 0.3571)


CAMERA, AIM = (0, -1287, 2667), (0, 80, 300)     # fixed, 60 degrees: as close as shows the whole dock


# The closer camera: same pitch, CLOSE of the distance, its aim FOLLOW of the way from the middle toward your own ball
CLOSE, FOLLOW, REACH = .65, .5, (200, 260, 250)


def close_camera(x, y, z=0):
    """(eye, aim) for your own ball at x, y, standing at height z. The aim never leaves AIM +- REACH, well inside the dock."""
    aim = [AIM[k] + max(-REACH[k], min(REACH[k], FOLLOW * v)) for k, v in enumerate((x, y, z - 300))]
    return tuple(aim[k] + CLOSE * (CAMERA[k] - AIM[k]) for k in range(3)), tuple(aim)


# the crate's paint: SM_Dock_Crate's two slots. From cell and level only, so every machine paints the same
CRATE = {c: dict(Wood="DryDockCrate" + c, Frame="DryDockCrate%sDark" % c) for c in ("Wood", "Teal", "Brick")}


def crate_paint(i, j, level):
    return CRATE["Wood Wood Teal Wood Brick Wood Teal Wood Wood Brick Teal".split()[(i * 3 + j * 5 + level * 4) % 11]]


def path(mesh):
    """The Unreal asset of a mesh named in rows() or crane()."""
    pack = mesh.split("_")[1]
    props = ("Gear", "Harbour", "Vista", "Works")
    return ("/Game/BallMania/Art/Stylised/Props/props_%s/" % pack.lower() if pack in props else KIT) + mesh


def cell(i, j):
    """Centre of cell i, j (0 to 9 on the large grid; the small dock uses 1 to 8)."""
    return (i - 4.5) * CELL, (j - 4.5) * CELL


def crane(x, y, crate_z=CARRY_Z, overhead=False):
    """The crane holding a crate (or an empty hook) over x, y: [(mesh, x, y, z, yaw, scale)]. Only x moves the gantry, only y
    the trolley, only crate_z the cable. overhead: during play, because the girder would cross the view: only the hook and
    a cable that runs up past the camera (hide the other parts, keep their shadows)."""
    hook = crate_z + LEVEL + LID + HOOK_H
    run = TROLLEY_Z + 14 - hook                                  # from the drum down to the hook
    assert run > 20, "the crate is too high for the crane"
    if overhead:
        return [("SM_DryDock_Cable", x, y, hook + 2000, 0, (1, 1, 20)), ("SM_DryDock_Hook", x, y, hook, 0, 1)]
    return [("SM_DryDock_CraneLeg", x - LEG_X, GANTRY_Y, RAIL_TOP, 0, 1), ("SM_DryDock_CraneLeg", x + LEG_X, GANTRY_Y, RAIL_TOP, 180, 1),
            ("SM_DryDock_CraneBeam", x, BEAM_Y, BEAM_Z, 0, 1), ("SM_DryDock_Trolley", x, y, TROLLEY_Z, 0, 1),
            ("SM_DryDock_Cable", x, y, TROLLEY_Z + 14, 0, (1, 1, run / 100)), ("SM_DryDock_Hook", x, y, hook, 0, 1)]


# the crane's fixed stays, from the head of the A-frame to the girder: from, to (relative to x of the gantry)
STAYS = [((0, 1050, 2570), (0, -560, 1755)), ((0, 1050, 2570), (0, 180, 1755)), ((0, 1050, 2570), (0, 1155, 1950))]


# painted lines: in colour on the far wall, faint on the sides, none beyond the play area
FAINT, PLAIN = ({s: "DryDock" + m for s in ("LineBlue", "LineOchre", "LineRust")} for m in ("LineFaint", "Stone"))


def rows():
    """[(mesh, x, y, z, yaw, scale, tag, {slot: material})]. Tag "" is scenery, "Small" shows only with the 8 x 8 dock, "Large" only
    with the 10 x 10, "Tide" is posed or started by the tide."""
    out = []

    def put(mesh, x, y, z=0, yaw=0, scale=1, tag="", over=None):
        out.append((mesh, x, y, z, yaw, scale, tag, over or {}))
    D = "SM_DryDock_"
    put(D + "Floor", 0, 0)
    put(D + "Floor", 0, -1600, 0, 180)
    s = (1, .9375, 1)
    for at in (-562.5, -187.5, 187.5, 562.5):
        put(D + "Wall", -750, at, 0, 0, s, "", FAINT)
        put(D + "Wall", at, 750, 0, -90, s)
    for x, y, yaw in ((-750, 750, 0), (750, 750, -90), (-750, -750, 90), (750, -750, 180)):
        put(D + "Corner", x, y, 0, yaw)
    for i in range(5):                                             # the dock goes on past the camera
        put(D + "Wall", -750, -1150 - 400 * i, 0, 0, 1, "", PLAIN)
        put(D + "Wall", 750, -1150 - 400 * i, 0, 180, 1, "", PLAIN)
    put(D + "Gate", 750, 0, 0, 180)
    put(D + "GateSpouts", 750, 0, 0, 180, 1, "Tide")
    for i in range(5):                                             # kerbs where an unseen wall stops the balls
        put(D + "Sill", (i - 2) * 300, -750, 0, 90, 1, "Large")
    for i in range(4):
        a = (i - 1.5) * 300
        for x, y, yaw in ((a, -600, 90), (a, 600, -90), (-600, a, 0), (600, a, 180)):
            put(D + "Sill", x, y, 0, yaw, 1, "Small")
    # quays
    far = [(-475, 1.1875), (475, 1.1875)] + [(sx * (1350 + 800 * i), 1) for sx in (-1, 1) for i in range(3)]
    for x, sc in far:
        for y in (1350, 2150, 2950):
            put(D + "Quay", x, y, QUAY, 0, (sc, 1, 1))
    for x in (1350, 2150, 2950):
        for y in (550, -250, -1050, -1850, -2650):
            put(D + "Quay", -x, y, QUAY, 180)
        for y in (-1350, -2150, -2950):
            put(D + "Quay", x, y, QUAY, 180)
    for i in range(6):                                             # quay faces along the channel outside the gates
        put("SM_Harbour_DockWall" + ("" if i == 2 else "_Plain"), 1150 + 400 * i, 950, QUAY, -90)
        put("SM_Harbour_DockWall" + ("" if i == 3 else "_Plain"), 1150 + 400 * i, -950, QUAY, 90)
    put(D + "Water", 10890, 0, SEA, 0, (10, 10, 1))                # the harbour: never under the dock itself
    put(D + "Water", -4110, 13350, SEA, 0, (15, 10, 1))
    put(D + "Water", -13350, -1650, SEA, 0, (10, 15, 1))
    for i in range(7):
        for y in (GANTRY_Y - GAUGE, GANTRY_Y + GAUGE):
            put(D + "Rail", (i - 3) * 400, y, QUAY)
    # dressing on the wall tops. Nothing stands within 6 m of the middle on the near side: the camera is there
    for i in range(4):
        put(D + "Bollard", -820, -500 + 420 * i, QUAY, 20 * i)
        for sx in (-1, 1):
            put(D + "Bollard", sx * 820, -1150 - 420 * i, QUAY, 35 * i)
    box, steel = "SM_Works_Container", dict(Body="PropTeal")
    for x, y, z, yaw, over in ((-1900, 1750, 0, 0, None), (-1900, 1750, 260, 4, steel), (-1250, 1850, 0, 88, steel), (1700, 1800, 0, 0, dict(Body="PropBlue")),
                               (1720, 1800, 260, -3, None), (2450, 1750, 0, 90, steel), (-1700, -300, 0, 90, None), (-1700, -300, 260, 86, dict(Body="PropBlue")),
                               (-1720, 420, 0, 92, steel), (1650, -1750, 0, 90, steel), (300, 2050, 0, 2, None)):
        put(box, x, y, QUAY + z, yaw, 1, "", over)
    put(D + "Shed", -900, 2650, QUAY, -90)
    put(D + "Shed", 1100, 2700, QUAY, -90)
    put(D + "Shed", -2500, -900, QUAY, 0)
    put(D + "Shed", 2500, -2300, QUAY, 180)
    for m, x, y, yaw in (("SM_Dock_Crate", -1020, 250, 12), ("SM_Dock_Crate", -1180, 190, 40), ("SM_Dock_Barrel", -1010, 90, 0), ("SM_Dock_Barrel", -1000, -760, 0),
                         ("SM_Dock_Barrel", -1130, -720, 30), ("SM_Dock_Crate", 1050, -1350, 25), ("SM_Dock_Barrel", 1010, -1540, 0), ("SM_Dock_Barrel", 1700, 1130, 0),
                         ("SM_Dock_Barrel", 1830, 1180, 0), ("SM_Dock_Crate", -1800, 1080, 15), ("SM_Gear_RopeCoil", -1000, -250, 0), ("SM_Gear_RopeCoil", 1010, -1150, 60),
                         ("SM_Harbour_NetPile", -1080, 620, 70), ("SM_Harbour_LobsterPot", -1230, -1000, 20), ("SM_Harbour_LifeRing", -930, -40, 0),
                         ("SM_Harbour_Seagull", -830, 330, 40), ("SM_Harbour_Seagull", 880, -880, 100), ("SM_Harbour_Anchor", -1300, -650, 15),
                         ("SM_Harbour_PierLamp", -1000, 850, 0), ("SM_Harbour_PierLamp", 1080, 1500, 90), ("SM_Harbour_PierLamp", -1000, -1300, 0)):
        put(m, x, y, QUAY, yaw)
    for i in range(3):                                             # rope rail along the harbour side of the far quay
        put("SM_Dock_Rail", 1400 + 400 * i, 990, QUAY)
    put("SM_Harbour_FishingBoat", 2100, 250, SEA, 160)
    put("SM_Dock_Mast", 3000, -500, SEA - 60, 20)                  # masts of ships moored beyond the gates
    put("SM_Dock_Mast", 3500, -560, SEA - 60, 20)
    put("SM_Harbour_Sailboat", 4300, 700, SEA, 70)
    put("SM_Harbour_Buoy", 3000, 600, SEA)
    put("SM_Harbour_Lighthouse", 3000, 3000, QUAY, -120)
    for i, (x, y, z, k) in enumerate(((-3500, 9000, 3300, "A"), (900, 11500, 4000, "A"), (5200, 9500, 3300, "B"), (9500, 3500, 3600, "A"), (-9000, 4000, 3900, "B"))):
        put("SM_Vista_CloudPuff_" + k, x, y, z, 40 * i, 1.6)
    return out


# The mock-up's towers, {(i, j): height} on the 10 x 10 grid; j = 0 is nearest the camera. Late in a round, not a starting layout.
MOCK_LARGE = {(4, 0): 5, (4, 1): 4, (3, 0): 4, (3, 1): 3, (3, 2): 2, (2, 1): 1, (5, 1): 2, (6, 1): 1, (4, 3): 1, (5, 3): 3, (5, 4): 4, (6, 4): 2, (6, 3): 1,
              (7, 2): 3, (7, 3): 2, (8, 2): 1, (8, 5): 3, (8, 6): 4, (8, 7): 3, (7, 6): 2, (1, 3): 2, (1, 4): 3, (2, 4): 1, (0, 4): 1, (1, 6): 4, (1, 7): 5, (2, 7): 3,
              (2, 6): 2, (4, 6): 2, (4, 7): 4, (4, 8): 5, (3, 8): 4, (5, 8): 4, (6, 8): 3, (0, 9): 1, (9, 9): 1, (9, 0): 1, (0, 1): 1}
MOCK_SMALL = {(4, 1): 5, (3, 1): 4, (3, 2): 3, (2, 2): 1, (4, 2): 4, (5, 1): 2, (6, 2): 1, (7, 2): 2, (7, 3): 3, (5, 4): 3, (5, 5): 4, (6, 5): 2, (4, 4): 1, (2, 4): 2,
              (2, 5): 3, (1, 5): 1, (7, 6): 4, (7, 7): 5, (8, 7): 3, (6, 7): 2, (3, 7): 4, (3, 8): 4, (4, 8): 5, (5, 8): 3, (1, 8): 1, (8, 4): 1}
