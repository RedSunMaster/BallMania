"""Where every piece of the Hey Presto theatre stands. Plain Python, used by the Blender mock-up
(Tools/blender/preview_presto.py) and the map script (Tools/hey_presto_dress.py), so both show the same set.

placements(layout) gives dicts: mesh, group, x, y, z (cm from the stage top), pitch, yaw, roll (Unreal degrees),
scale (number or triple), mats (slot -> kit colour, or None), tag ("" always there, "NoExtension" only without the wings, "Extension" only with them).
"""
import math

CRATE = "SM_Gear_Crate_A"       # prop library, 1 m
WOOD = {"Plank": "PrestoBoardB", "Frame": "PrestoBoardC"}     # warmer than the library colours


def _between(a, b, n):
    return [(a[0] + (b[0] - a[0]) * (i + .5) / n, a[1] + (b[1] - a[1]) * (i + .5) / n) for i in range(n)]


def along(line, step, first=0.0):
    """Points every `step` along a line, with the travel angle."""
    out, left = [], first
    for a, b in zip(line, line[1:]):
        d = math.dist(a, b)
        while left <= d:
            t = left / d
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
            left += step
        left -= d
    return out


def placements(lay, wings=None):
    wings = lay["use_wings"] if wings is None else wings
    out = []

    def put(mesh, x, y, z=0, yaw=0, scale=1, tag="", group="Dressing", pitch=0, roll=0, mats=None):
        if tag and not wings:
            if tag == "Extension":
                return
            tag = ""
        out.append(dict(mesh=mesh if mesh.startswith("SM_") else "SM_Presto_" + mesh, group=group, x=x, y=y, z=z,
                        pitch=pitch, yaw=yaw, roll=roll, scale=scale, tag=tag, mats=mats))

    # the stage itself
    put("Floor", 0, 0, group="Stage")
    put("Pit", 0, 0, group="Stage")
    put("PitWater", 0, 0, lay["tank"]["water_z"], group="Water")
    for x, y in lay["trapdoors"]["centres"]:
        put("TrapWater", x, y, lay["trapdoors"]["water_z"], group="Water")
    for s in (-1, 1):
        put("Steps", s * 1668, -400, group="Stage")

    # footlights, evenly along the curved front, each facing the stage squarely
    front = lay["stage"]["front_edge"][::-1]
    total = sum(math.dist(a, b) for a, b in zip(front, front[1:]))
    n = 15
    step = (total - 160) / (n - 1)
    for x, y, a in along(front, step, 80)[:n]:
        put("Footlight", x, y, yaw=a, group="Footlights")
        put("LampGlow", x, y, yaw=a, group="Footlights")

    # curtains and arch
    put("Backdrop", 0, 815, group="Theatre")
    put("Drape_L", 0, 760, group="Theatre")
    put("Drape_R", 0, 760, group="Theatre")
    put("Swags", 0, 745, group="Theatre")
    put("Header", 0, 770, group="Theatre")
    for s in (-1, 1):
        put("Column", s * 1310, 745, group="Theatre")
        for x, y in ((1560, 600), (1815, 470)):
            put("Pillar", s * x, y, lay["tank"]["house_floor_z"] if x > 1850 else -20, scale=(1, 1, 310 / 488 + .015), group="Theatre")
        put("Pillar", s * 2160, 420, lay["tank"]["house_floor_z"], group="Theatre")
        for i in range(3):
            put("Balustrade", s * 1828, -385 + 285 * i, yaw=90, group="Theatre")

    # the house
    put("Shell", 0, 0, group="House")
    for lift in (0, 640):
        for side, s in (("L", -1), ("R", 1)):
            put("Balcony_" + side, 0, 0, lift, group="House")
            for (x, y, yaw), z in [((1735, 668, 27), 355), ((2010, 575, 14), 355), ((1800, 790, 24), 400), ((2075, 700, 12), 400), ((2470, 460, 30), 355)]:
                put("SeatRow", s * x, y, z + lift, yaw=180 - s * yaw, scale=.6, group="House")
    for r in range(8):
        y = -1110 - 235 * r
        half = 5 if r < 6 else 3
        for i in range(half):
            for s in (-1, 1):
                put("SeatRow", s * (330 + 490 * i), y, lay["tank"]["house_floor_z"], group="House")

    # ropes along the edges that have no other limit
    def rope(line, tag):
        for a, b in zip(line, line[1:]):
            d = math.dist(a, b)
            k = max(1, round(d / 240))
            yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for i in range(k):
                x, y = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k
                put("RopePost", x, y, tag=tag, group="Ropes")
                put("RopeSpan", x, y, yaw=yaw, scale=(d / k / 200, 1, 1), tag=tag, group="Ropes")
        put("RopePost", *line[-1], tag=tag, group="Ropes")
    for s in (-1, 1):
        rope([(s * 1022, -505), (s * 1022, 269), (s * 640, 651)], "NoExtension")
        rope([(s * 1422, -375), (s * 1422, 329), (s * 1090, 661)], "Extension")

    # the magician's things. Screen right is -x.
    no, ext = "NoExtension", "Extension"
    # screen left, front to back
    put("Hat", 1225, -285, yaw=12, tag=no)
    put("CardHeart", 1330, -55, yaw=22, tag=no)
    put("CardSpade", 1165, -75, yaw=12, tag=no)
    put("Wand", 1105, -245, yaw=74, scale=.85, tag=no)
    # screen right
    put("CardDiamond", -1150, 250, yaw=-14, tag=no)
    put("CardClub", -1325, 275, yaw=-6, tag=no)
    put("Hat", -1240, 20, yaw=-20, tag=no)
    put("Wand", -1215, -205, yaw=-8, scale=.9, tag=no)
    # the two back corners, behind the ropes
    put("Hat", 925, 545, yaw=30, scale=.86, tag=no)
    put("CardSpade", 770, 660, yaw=16, scale=.86, tag=no)
    put("Hat", -780, 640, yaw=-10, scale=.80, tag=no)
    for x, y, z, yaw in ((-930, 655, 0, 8), (-1048, 545, 0, -14), (-985, 602, 100, 20)):
        put(CRATE, x, y, z, yaw, tag=no, mats=WOOD)
    # crates on the outer boards, there for any number of players
    for s, rows in ((1, ((1560, 40, 0, 10, 1.2), (1700, 10, 0, -12, 1.15), (1600, 30, 120, 28, 1.1), (1660, 190, 0, 5, 1.2))),
                    (-1, ((-1600, 330, 0, 8, 1.2), (-1735, 300, 0, -20, 1.1), (-1650, 320, 120, 24, 1.0)))):
        for x, y, z, yaw, k in rows:
            put(CRATE, x, y, z, yaw, k, mats=WOOD)
    # with the wings open the big props move out
    put("CardHeart", 1600, -150, yaw=26, tag=ext)
    put("Hat", 1640, 372, yaw=8, tag=ext)
    put("CardClub", -1560, 60, yaw=-16, tag=ext)
    put("Hat", -1650, -140, yaw=-12, tag=ext)
    return out
