"""Rock Paper Stampede's concept variants, companions to desk.py, built in metres.

Cap origins coincide with the 25 cm ball centre. The follow view looks along +X.
The tip of each note print points +X. Icons turn around Z and stand in XZ.
The zipped case sits on its base, long side along X, slider toward +X.
"""
from math import cos, sin, pi, radians
from mathutils import Vector

from kit_lib import Mesh, Asset, add_ring, bridge, cap, chamfer_box
from magma import obox
from desk import mi, box, stick, plates, NOTE, NOTE_GLYPH, ICON_H, ICON_T, BALL_R, CASE

# TUNE
ROCK_SIDES = 14
SAIL_HEIGHT = .475
BRIM_HALF = .315
SHEAR_PITCH = radians(49)
SHEAR_SIZE = .54
RING_N = 14
ZIP_TEETH = 26
PAPER_WHITE = mi("PropTrimWhite")
METAL = mi("Silver")
PIVOT = mi("PropYellow")
TYPES = {
    "Rock": {"Type": mi("PropOrange"), "Shadow": mi("PropClay"), "Light": mi("Gold")},
    "Paper": {"Type": mi("PropBlue"), "Lining": PAPER_WHITE, "Fold": mi("PropIce"), "Shade": mi("PropRoofBlue")},
    "Scissors": {"Type": mi("PropPurple"), "Steel": METAL, "Pivot": PIVOT, "Edge": PAPER_WHITE},
}
SHEETS = {"Rock": mi("Peach"), "Paper": mi("PropIce"), "Scissors": mi("Lilac")}


def rock(m):
    # Offset successive loops so each crag shares edges with its neighbours.
    # The scalloped lower rim turns back inside the ball, leaving a raised brow.
    n = ROCK_SIDES
    loops = []
    for j, (r, z, rough, offset) in enumerate([
            (.78, .32, .02, 0), (1.11, .34, .085, 0), (1.15, .64, .09, .12),
            (.95, 1.03, .125, -.16), (.55, 1.30, .16, .17)]):
        points = []
        for i in range(n):
            a = (i + offset) * 2 * pi / n
            radius = r + m.rnd.uniform(-rough, rough)
            brow = (.22 * abs(cos(a))**3) if j < 3 else 0
            height = z + brow + m.rnd.uniform(-rough, rough)
            points.append((radius * cos(a), radius * sin(a), height))
        loops.append(add_ring(m, [Vector(p)*BALL_R for p in points]))
    cap(m, loops[0], "Shadow", fill=True)
    for j, (lower, upper) in enumerate(zip(loops, loops[1:])):
        for i in range(n):
            k = (i+1) % n
            m.face((lower[i], lower[k], upper[i]), "Shadow" if j == 0 or i in (3, 6, 11) else "Type")
            m.face((upper[i], lower[k], upper[k]), "Light" if j == 3 and i in (1, 7, 10) else "Type")
    summit = m.bm.verts.new((.013, .025, .385))
    for i in range(n):
        m.face((loops[-1][i-1], loops[-1][i], summit), "Type")


def fold(m, points, delta, colour, inside="Lining"):
    """One folded panel with a contrasting paper edge and a real back."""
    outer = add_ring(m, points)
    inner = add_ring(m, [Vector(p)+Vector(delta) for p in points])
    bridge(m, outer, inner, inside)
    cap(m, outer, colour)
    cap(m, inner, inside)


def paper(m):
    # Four triangular folds meet at the top, with a narrow white central crease.
    box(m, (-.049, -.279, .155), (.049, .279, .164), "Fold")
    for side in (-1, 1):
        seam = (side*.114, 0, .202)
        apex = (0, 0, SAIL_HEIGHT)
        for end in (-1, 1):
            fold(m, [seam, (0, end*.252, .202), apex], (-side*.01, 0, 0),
                 "Type" if side == end else "Shade", "Fold")
        stick(m, seam, Vector(apex)-Vector(seam),
              [(0, .007, "Lining"), ((Vector(apex)-Vector(seam)).length, .004, "Lining")], n=5)
        # The two brim panels slant in opposite directions, meeting at a V in the middle.
        fold(m, [(side*.145, 0, .155), (side*.049, .279, .155), (side*.049, -.279, .155)], (0, 0, .009), "Fold")
        for end in (-1, 1):
            corner = (side*.054, end*BRIM_HALF, .35)
            bottom = (side*.049, end*.279, .155)
            mid = (side*.178, 0, .253)
            axis = (-side*.009, 0, 0)
            fold(m, [corner, bottom, mid], axis, "Fold")
            fold(m, [bottom, (side*.145, 0, .155), mid], axis,
                 "Lining" if side == end else "Type", "Fold")
            fold(m, [corner, (0, end*(BRIM_HALF+.004), .353),
                     (0, end*.282, .155), bottom], axis, "Fold")


def shears(m, xyz, thickness, bevel):
    """One drawing shared by the bevelled cap, flat coloured prisms and prints.
    xyz maps the drawing's right/up/depth to the three different orientations.
    """
    half = thickness/2
    for s in (-1, 1):
        # Thick open rings, necks and tapering blades. v increases towards the handles.
        cx, cy = s*.255, .27
        profile = [(.214, -half), (.214, half), (.124, half), (.124, -half)]
        if bevel:
            profile = [(.194, -half), (.214, -half+.02), (.214, half-.02), (.194, half),
                       (.144, half), (.124, half-.02), (.124, -half+.02), (.144, -half)]
        loops = [add_ring(m, [xyz(cx+r*cos(2*pi*i/RING_N), cy+r*sin(2*pi*i/RING_N), h)
                              for i in range(RING_N)]) for r, h in profile]
        for i, loop in enumerate(loops):
            bridge(m, loops[i-1], loop, "Type")
        neck = [(s*x, y) for x, y in ((-.055, .021), (.111, .196), (.21, .107), (.06, -.03))]
        plates(m, [neck], -half*.8, half*.8, "Type", xyz)
        blade = [(s*x, y) for x, y in ((-.066, .025), (.044, .082), (.358, -.239),
                                         (.427, -.431), (.423, -.484), (.38, -.481), (-.068, -.058))]
        rim = [xyz(x, y, half*.65) for x, y in blade]
        top = add_ring(m, rim)
        base = add_ring(m, [xyz(x, y, -half*.65) for x, y in blade])
        cap(m, base, "Steel")
        bridge(m, base, top, "Steel")
        if bevel:
            inset = add_ring(m, [xyz(.88*x + s*.016, .88*y - .028, half) for x, y in blade])
            for i in range(len(top)):
                m.face((top[i-1], top[i], inset[i], inset[i-1]), "Edge" if i == 6 else "Steel")
            cap(m, inset, "Steel")
        else:
            cap(m, top, "Steel")
    pivot = [(cos(i*pi/6)*.09, sin(i*pi/6)*.09) for i in range(12)]
    plates(m, [pivot], -half*1.25, half*1.25, "Pivot", xyz)


def scissors(m):
    # The handles rise toward +X while the blades flank the rear hemisphere.
    c, s = cos(SHEAR_PITCH), sin(SHEAR_PITCH)

    def project(x, y, z):
        return (-.12 + SHEAR_SIZE*(y*c - z*s), -x*SHEAR_SIZE, .28 + SHEAR_SIZE*(y*s + z*c))

    shears(m, project, .106, True)


def glyph(m, kind, xyz, depth):
    """Two-tone faces on each side, so the print and the spinning icon agree."""
    def panel(slot, *points):
        plates(m, [points], -depth/2, depth/2, slot, xyz)

    if kind == "Rock":
        a, b, c, d, e, f, g, h = ((-.55, -.18), (-.34, -.35), (.39, -.35), (.55, -.16),
                                  (.44, .16), (.21, .35), (-.19, .31), (-.45, .1))
        ridge = (.025, -.04)
        panel("Type", a, b, ridge, g, h)
        panel("Light", g, ridge, f)
        panel("Type", f, ridge, e)
        panel("Shadow", b, c, d, e, ridge)
    elif kind == "Paper":
        a, b, c, d = (-.58, 0), (-.4, -.31), (.4, -.31), (.58, 0)
        top, v = (0, .31), (0, -.114)
        panel("Fold", a, (-.31, 0), v)
        panel("Lining", (-.31, 0), top, v)
        panel("Type", v, top, (.31, 0))
        panel("Lining", v, (.31, 0), d)
        panel("Type", a, b, v)
        panel("Shade", b, c, v)
        panel("Type", v, c, d)
    else:
        shears(m, xyz, depth*.8, False)


def note(m, kind):
    # Flush floor graphics. One clipped corner replaces the raised curl.
    h = NOTE/2
    outline = [(-h, -h), (h, -h), (h, h-.22), (h-.22, h), (-h, h)]
    low, high = [add_ring(m, [(x, y, z) for x, y in outline]) for z in (-.001, 0)]
    cap(m, low, "Note", False)
    cap(m, high, "Note")
    bridge(m, low, high, "Note")
    scale = NOTE_GLYPH/GLYPH_SIZE[kind][0]
    glyph(m, kind, lambda u, v, w: (v*scale, -u*scale, .0016+w*.1), .012)


GLYPH_SIZE = {"Rock": (1.1, .7), "Paper": (1.16, .62), "Scissors": (.938, .968)}


def icon(m, kind):
    scale = ICON_H/GLYPH_SIZE[kind][1]
    glyph(m, kind, lambda u, v, w: (u*scale, w, v*scale), ICON_T)


def case(m):
    length, width, height = CASE
    # A pouch lofted across its long axis with pinched ends and a flat zipper tape.
    rings = []
    for x, radius, foot, top in ((-1, .33, .05, .79), (-.94, .8, 0, .895),
                                  (-.8, 1, 0, .928), (.8, 1, 0, .928),
                                  (.92, .8, 0, .895), (.954, .33, .05, .79)):
        r = radius*width/2
        points = [(-.75*r, foot), (.75*r, foot), (r, foot+.13), (r, .49),
                  (.75*r, top-.1), (.46*r, top), (-.46*r, top), (-.75*r, top-.1),
                  (-r, .49), (-r, foot+.13)]
        rings.append(add_ring(m, [(x*length/2, y, z*height) for y, z in points]))
    cap(m, rings[0], "Case")
    for a, b in zip(rings, rings[1:]):
        bridge(m, a, b, "Case")
    cap(m, rings[-1], "Case")
    box(m, (-1.32, -.135, .9), (1.32, .135, .936), "Tape")
    for i in range(ZIP_TEETH):
        x = -1.232 + (2.36 / ZIP_TEETH)*i
        y = .027 if i % 2 else -.027
        box(m, (x-.033, y-.076, .934), (x+.033, y+.076, .958), "Teeth")
    chamfer_box(m, (1.17, 0, .946), (.244, .244, .108), .024, "Slider")
    # Heavy hanging tab with a cut-out grip, on the +X end panel.
    obox(m, (1.34, 0, .931), (1, 0, -.35), (0, 1, 0), (.294, .092, .041), "Slider")
    for side in (-1, 1):
        obox(m, (1.462, side*.071, .691), (.013, 0, -.42), (0, 1, 0), (.415, .055, .053), "Slider")
    for z in (.858, .506):
        obox(m, (1.462, 0, z), (0, 0, 1), (0, 1, 0), (.066, .173, .049), "Slider")
    # Include the pull in the prescribed length.
    span = max(v.co.x for v in m.bm.verts) + length/2
    for v in m.bm.verts:
        v.co.x = (v.co.x + length/2)*length/span - length/2


def asset(part, build, slots):
    name = "SM_Stampede_" + part

    def make():
        m = Mesh(name, slots, seed=264)
        build(m)
        return [m.finish(triangulate=True)]

    return Asset(name, make, slots)


ASSETS = [
    asset("CapRock", rock, TYPES["Rock"]),
    asset("CapPaper", paper, TYPES["Paper"]),
    asset("CapScissors", scissors, TYPES["Scissors"]),
    asset("Case", case, {"Case": mi("PropRoofSlate"), "Tape": mi("PropBlack"),
                         "Teeth": PAPER_WHITE, "Slider": METAL}),
]
for kind in TYPES:
    inks = TYPES[kind].copy()
    if kind == "Scissors":
        del inks["Edge"]
    ASSETS += [
        asset("Icon"+kind, lambda m, k=kind: icon(m, k), inks),
        asset("Note"+kind, lambda m, k=kind: note(m, k), {"Note": SHEETS[kind], **inks}),
    ]

NO_COLLISION = ["SM_Stampede_CapRock", "SM_Stampede_CapPaper", "SM_Stampede_CapScissors",
                "SM_Stampede_IconRock", "SM_Stampede_IconPaper", "SM_Stampede_IconScissors",
                "SM_Stampede_NoteRock", "SM_Stampede_NotePaper", "SM_Stampede_NoteScissors"]
COMPLEX = ["SM_Stampede_Case"]
