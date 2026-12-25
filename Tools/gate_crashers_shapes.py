"""Gate Crashers: every hole's outline and every number that makes the gates harder. One place, three readers:
  the Blueprints   defaults() gives the arrays each ball and the host judge with (BP_GC_Frame has the outlines) and the gate is drawn from
  the material     hole_mask() is the code of the hole mask in M_GC_Gate, with the same points in it
  Blender          assets/gate_crashers_shapes_kit.py builds the walls and one rim for each shape from OUTLINES
Change a shape or a number here, then: python Tools/gate_crashers_shapes.py (checks everything by arithmetic), rebuild the
rims, and run the install steps that write the defaults and the material. Never change one of the three on its own.

Outlines are (across, up) in hole sizes, anticlockwise. Size is the half width a ball has to play with, in cm: a circle of
that radius always fits. Floor shapes stand on the deck (up = 0 is the deck), air shapes hang round their own middle."""
from math import cos, sin, pi, sqrt, hypot


def arc(cx, cy, r, a, b, n):
    return [(cx + r * cos(a + (b - a) * i / n), cy + r * sin(a + (b - a) * i / n)) for i in range(n + 1)]


def _heart():
    pts = []
    for i in range(24):                       # starts at the notch and goes round to the left, so it runs anticlockwise
        if i in (1, 23):                      # the notch is one clean corner, or its rim would cross itself
            continue
        t = 2 * pi * i / 24
        pts.append((-16 * sin(t) ** 3, 13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t)))
    return [(x / 9.8, (y + 4.4) / 9.8 - .06) for x, y in pts]    # its own point is the middle of the biggest circle that fits


FLOOR = [
    ("Arch", [(-1, 0), (1, 0)] + arc(0, 1.15, 1, 0, pi, 12)),
    ("Square", [(-1.02, 0), (1.02, 0), (1.02, 2.04), (-1.02, 2.04)]),
    ("Triangle", [(-1.62, 0), (1.62, 0), (1.62, .16), (.1, 2.75), (-.1, 2.75), (-1.62, .16)]),
    ("House", [(-1, 0), (1, 0), (1, 1.3), (1.3, 1.3), (0, 2.6), (-1.3, 1.3), (-1, 1.3)]),
    ("HalfMoon", arc(0, 0, 1.5, 0, pi, 16)),
]
AIR = [
    ("Circle", arc(0, 0, 1, 0, 2 * pi, 20)[:-1]),
    ("Star", [((1.72 if i % 2 == 0 else 1.0) * cos(pi / 2 + i * pi / 5), (1.72 if i % 2 == 0 else 1.0) * sin(pi / 2 + i * pi / 5)) for i in range(10)]),
    ("Heart", _heart()),
    ("Diamond", [(0, -1.55), (1.32, 0), (0, 1.55), (-1.32, 0)]),
    ("Hexagon", [(1.17 * cos(i * pi / 3), 1.17 * sin(i * pi / 3)) for i in range(6)]),
    ("Plus", [(-.72, -1.5), (.72, -1.5), (.72, -.72), (1.5, -.72), (1.5, .72), (.72, .72), (.72, 1.5), (-.72, 1.5), (-.72, .72), (-1.5, .72), (-1.5, -.72), (-.72, -.72)]),
]
SHAPES = FLOOR + AIR
NAMES = [n for n, _ in SHAPES]
OUTLINES = dict(SHAPES)
FLOORS = len(FLOOR)                           # shapes 0 to FLOORS - 1 stand on the deck
GLOW, BAND = .17, .29                         # width of a rim's glowing part, and of the whole rim with its iron band

# ---- the fixed sizes, cm and seconds
BRIDGE = 2400.0                               # deck, end to end: the gate starts at one end and stops at the other
HALF_NARROW, HALF_WIDE = 350.0, 550.0         # holes and their rims stay inside this, clear of the parapets
ROOM_NARROW, ROOM_WIDE = 335.0, 535.0         # where a ball's middle can be, between the parapets
ROLL, PUSH, REST, APEX = 650.0, 1000.0, 27.0, 277.0   # top speed, acceleration, a ball's middle on the deck and at the top of a jump
MARGIN = 15.0                                 # a ball is through if its middle is this far inside the outline (the ball is 25)
WIDE_FROM = 7                                 # players for the wide bridge

# ---- harder every gate: one entry for each gate, the last one goes on for ever
TUNE = dict(
    HolesNarrow=[4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1],
    HolesWide=[6, 6, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2],
    HoleSizes=[52., 52., 50., 48., 46., 45., 43., 42., 40., 38., 36., 34.],
    JumpShares=[0., .3, .3, .35, .4, .45, .5, .5, .5, .5, .55, .55],
    Speeds=[730., 800., 870., 940., 1010., 1080., 1150., 1220., 1290., 1360., 1430., 1500.],
    Warnings=[1.6, 1.55, 1.5, 1.45, 1.4, 1.35, 1.3, 1.2, 1.15, 1.1, 1.05, 1.0],
    Gaps=[2.2, 2.1, 2.0, 1.9, 1.9, 1.8, 1.7, 1.6, 1.6, 1.5, 1.5, 1.5],
    SlideSpeeds=[0., 0., 0., 0., 0., 0., 0., 60., 80., 100., 120., 140.],
    Shouts=["", "BLUE HOLES: JUMP!", "FEWER HOLES!", "FASTER!", "SMALLER HOLES!", "FASTER!", "MORE JUMPS!", "THEY SLIDE!", "FASTER!", "SMALLER HOLES!", "FASTER!", "TOP SPEED!"],
)
SINGLE = dict(FirstGateAt=3.0, RevealAhead=0.3, SizeJitter=0.1, HoleGap=8.0, GapLeast=0.45, GapMost=1.55, SlideReach=110.0, FitMargin=MARGIN,
              AirTop=APEX + 14, AirDrop=0.2, HalfNarrow=HALF_NARROW, HalfWide=HALF_WIDE, SettleWait=1.9, AllBackLimit=2, AllBackPause=2.2, LastGate=30,
              BackLeast=0.8, ReturnX=-80.0)
# class defaults of BP_GC_Ball: the wood pushes a ball in front of it to the barbican. Standoff: from the gate's middle to the ball's (25 + the planks).
# EndRoom: how far before the end of the bridge its time is up, when the ball is against the end wall. ShoveShare, ShoveRate: how much of an overlap
# with another pushed ball each ball gives way a frame, and at most how fast. TrustReach: how near the gate must be for the host to take a player's place
PUSHED = dict(Standoff=55.0, EndRoom=50.0, ShoveShare=0.3, ShoveRate=500.0, TrustReach=500.0)


def half_width(name):
    return max(abs(x) for x, _ in OUTLINES[name]) + BAND * (1.12 if name in ("Triangle", "Star", "Diamond", "House") else 1)


def first_points():
    out = [0]
    for _, p in SHAPES:
        out.append(out[-1] + len(p))
    return out


def defaults():
    """Class defaults of BP_MG_GateCrashers_GM."""
    pts = [q for _, p in SHAPES for q in p]
    d = dict(OutlineY=[round(x, 4) for x, _ in pts], OutlineZ=[round(y, 4) for _, y in pts], FirstPoint=first_points(),
             HalfWidths=[round(half_width(n), 4) for n in NAMES], FloorDeck=list(range(FLOORS)), AirDeck=list(range(FLOORS, len(SHAPES))))
    d.update(TUNE)
    d.update(SINGLE)
    return d


# ---- the material. A hole comes in as one colour parameter: across cm, up cm, shape * 1000 + size cm. Size 0 is no hole
MOST_HOLES = 6


def hole_mask():
    pts = [q for _, p in SHAPES for q in p]
    first = first_points()
    return """// made by Tools/gate_crashers_shapes.py: the same outlines the host judges with. Don't edit here
static const float2 Pt[%d] = {%s};
static const int First[%d] = {%s};
float3 Holes[%d] = {%s};
for (int h = 0; h < %d; h++)
{
    float3 H = Holes[h];
    if (H.z < 1.0) continue;
    int s = (int)floor(H.z * 0.001 + 0.0001);
    float size = H.z - 1000.0 * s;
    float2 q = float2(P.y - H.x - Slide, P.z - H.y) / size;
    if (s < %d) q.y = max(q.y, 0.01);
    if (abs(q.x) > 2.0 || abs(q.y) > 3.0) continue;
    bool within = false;
    int j = First[s + 1] - 1;
    for (int i = First[s]; i < First[s + 1]; i++)
    {
        float2 a = Pt[i], b = Pt[j];
        if ((a.y > q.y) != (b.y > q.y) && q.x < (b.x - a.x) * (q.y - a.y) / (b.y - a.y) + a.x) within = !within;
        j = i;
    }
    if (within) return 0.0;
}
return 1.0;
""" % (len(pts), ", ".join("float2(%.4f, %.4f)" % p for p in pts), len(first), ", ".join(map(str, first)), MOST_HOLES,
       ", ".join("H%d" % i for i in range(MOST_HOLES)), MOST_HOLES, FLOORS)


# ---- the same sums the host does, for the checks and the pictures
def fits(name, size, y, z, margin=MARGIN):
    """Is a ball's middle (cm from the hole's own point) inside the outline by the margin?"""
    p = OUTLINES[name]
    if NAMES.index(name) < FLOORS:
        z = max(z, margin + 1)
    inside, near, b = False, 1e9, p[-1]
    for a in p:
        ay, az, by, bz = a[0] * size, a[1] * size, b[0] * size, b[1] * size
        if (az > z) != (bz > z) and y < (by - ay) * (z - az) / (bz - az) + ay:
            inside = not inside
        ey, ez = by - ay, bz - az
        t = max(0, min(1, ((y - ay) * ey + (z - az) * ez) / (ey * ey + ez * ez)))
        near = min(near, hypot(y - ay - ey * t, z - az - ez * t))
        b = a
    return inside and near >= margin


def at(key, gate):
    v = TUNE[key]
    return v[min(gate, len(v)) - 1]


def lay(rnd, gate, wide, shapes=None):
    """The host's layout of one gate (MakeGate in the game mode), for the pictures and the checks."""
    n, size, half = at("HolesWide" if wide else "HolesNarrow", gate), at("HoleSizes", gate), HALF_WIDE if wide else HALF_NARROW
    if shapes:
        n = len(shapes)
    else:
        air = int(at("JumpShares", gate) * n + rnd.random())
        decks = rnd.sample(range(FLOORS), FLOORS), rnd.sample(range(FLOORS, len(SHAPES)), len(AIR))
        shapes = [decks[1][i % len(AIR)] for i in range(air)] + [decks[0][i % FLOORS] for i in range(n - air)]
        rnd.shuffle(shapes)
    sizes = [size * rnd.uniform(1 - SINGLE["SizeJitter"], 1 + SINGLE["SizeJitter"]) for _ in shapes]
    wide_of = lambda i: 2 * half_width(NAMES[shapes[i]])
    total, room = sum(wide_of(i) * sizes[i] for i in range(n)), 2 * half - (n + 1) * SINGLE["HoleGap"]
    shrink = min(1, room / total)
    sizes = [s * shrink for s in sizes]
    slack = room - total * shrink
    slide = min(SINGLE["SlideReach"], slack / 4) if at("SlideSpeeds", gate) else 0
    slack -= 2 * slide
    w = [rnd.uniform(SINGLE["GapLeast"], SINGLE["GapMost"]) for _ in range(n + 1)]
    y, out = -half + slide, []
    for i in range(n):
        y += SINGLE["HoleGap"] + slack * w[i] / sum(w) + wide_of(i) * sizes[i] / 2
        z = 0 if shapes[i] < FLOORS else SINGLE["AirTop"] - (sizes[i] - MARGIN) * (1 + SINGLE["AirDrop"] * rnd.random())
        out.append((shapes[i], y, z, sizes[i]))
        y += wide_of(i) * sizes[i] / 2
    return out, slide


def reach_time(d):
    """Seconds from standing still to d cm away."""
    d, run = max(0, d), ROLL * ROLL / 2 / PUSH
    return sqrt(2 * d / PUSH) if d < run else ROLL / PUSH + (d - run) / ROLL


def farthest(n, wide, size, slides):
    """The longest way a ball can have to its nearest hole: the worst split of the free room, with the holes slid the wrong way."""
    half, room = (HALF_WIDE, ROOM_WIDE) if wide else (HALF_NARROW, ROOM_NARROW)
    thin = 2 * min(half_width(x) for x in NAMES) * size * (1 - SINGLE["SizeJitter"])
    slack = 2 * half - (n + 1) * SINGLE["HoleGap"] - n * thin
    slide = min(SINGLE["SlideReach"], slack / 4) if slides else 0
    slack -= 2 * slide
    most, least = SINGLE["GapMost"], SINGLE["GapLeast"]
    gap = SINGLE["HoleGap"] + slack * most / (most + n * least)
    end = gap + thin / 2 + 2 * slide - (half - room)          # from the wall to the first hole, everything pushed the other way
    between = (gap + thin) / 2 + slide if n > 1 else 0
    return max(end, between) - (size - MARGIN)


def check():
    bad = []
    n = len(TUNE["Speeds"])
    bad += ["%s has %d entries" % (k, len(v)) for k, v in TUNE.items() if len(v) != n]
    bad += ["SPEED does not rise at gate %d" % (i + 2) for i in range(n - 1) if TUNE["Speeds"][i + 1] <= TUNE["Speeds"][i]]
    for name, p in SHAPES:
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
        if area <= 0:
            bad.append(name + " is not anticlockwise")
        for size in (34., 52.):              # a circle of the size always fits, so a ball in the middle has size - 15 to spare
            floor = NAMES.index(name) < FLOORS
            z0 = REST if floor else 0
            side = max(y for y in range(200) if fits(name, size, y, z0) and fits(name, size, -y, z0))
            if side < size - MARGIN - 3:
                bad.append("%s at %d: only %d cm to spare" % (name, size, side))
            tall = [z for z in range(-200, 300) if fits(name, size, 0, z)]
            print("%-9s size %2d  half width with rim %3d  to spare each way %2d cm  %s" % (name, size, half_width(name) * size, side, "" if floor else "up and down %d to %d" % (tall[0], tall[-1])))
    print("\ngate  speed  warn  gap  size  jump  slide | narrow: holes farthest needs/has | wide: holes farthest needs/has | starts at")
    t, lines = SINGLE["FirstGateAt"], []
    for g in range(1, n + 1):
        sp, wa = at("Speeds", g), at("Warnings", g)
        has, row = wa + BRIDGE / 2 / sp, ""
        for wide, key in ((False, "HolesNarrow"), (True, "HolesWide")):
            k = at(key, g)
            d = farthest(k, wide, at("HoleSizes", g), at("SlideSpeeds", g) > 0)
            need = reach_time(d)
            row += " |  %d   %4d cm   %.2f / %.2f s" % (k, d, need, has)
            if need > has - .25:
                bad.append("gate %d %s: %.2f s to get there, %.2f s given" % (g, "wide" if wide else "narrow", need, has))
            widest = sorted([half_width(NAMES[i]) for i in range(FLOORS)] * 2, reverse=True)[:k]
            fit = (2 * (HALF_WIDE if wide else HALF_NARROW) - (k + 1) * SINGLE["HoleGap"]) / (2 * sum(widest) * at("HoleSizes", g))
            if fit < .8:
                bad.append("gate %d: the widest shapes shrink to %.2f" % (g, fit))
        print("%3d   %5d  %.2f  %.1f   %2d   %.2f   %3d%s | %5.1f s" % (g, sp, wa, at("Gaps", g), at("HoleSizes", g), at("JumpShares", g), at("SlideSpeeds", g), row, t))
        t += wa + BRIDGE / sp + at("Gaps", g)
    print("gate %d would show at %.1f s" % (n + 1, t))
    rise = (700 - sqrt(700 * 700 - 2 * 980 * (250 - REST))) / 980          # from the deck to 2.5 m up, where the hanging holes of gate 12 begin
    print("\npushed: the last chance. 0.25 s to react, then roll from rest or at full speed, or jump (%.2f s to a hanging hole)" % rise)
    for g in range(1, n + 1):
        push, start = [(x + BRIDGE / 2 - PUSHED["EndRoom"]) / at("Speeds", g) for x in (PUSHED["Standoff"], BRIDGE / 2)]
        left = max(0, push - .25)
        rest = PUSH * left * left / 2 if left < ROLL / PUSH else ROLL * left - ROLL * ROLL / 2 / PUSH
        print("gate %2d  from the middle %.2f s: %3d cm from rest, %3d cm rolling, jump %+.2f s spare | from showing to the end %.2f s wherever you stand"
              % (g, push, rest, ROLL * left, push - .25 - rise, at("Warnings", g) + start))
    for size in (52., 34.):                  # how long a straight jump is inside the lowest and highest hanging hole
        eff = size - MARGIN
        for drop in (0, SINGLE["AirDrop"]):
            mid = SINGLE["AirTop"] - eff * (1 + drop)
            up = lambda z: sqrt(max(0, 2 * (APEX - z) / 980))
            print("hanging hole, size %d, middle %d cm up: a jump is inside it for %.2f s" % (size, mid, 2 * (up(mid - eff) - up(mid + eff))))
            bad += ["the top of a jump is above %s at %d" % (n, size) for n, _ in AIR if not fits(n, size, 0, APEX - mid)]
            if fits("Circle", size, 0, REST - mid):
                bad.append("a rolling ball fits a hanging hole")
    import random
    rnd = random.Random(4)
    for g in range(1, n + 1):                # the layout never lets two rims touch or one leave the wall: the sums above, tried on a few gates each
        for wide in (False, True):
            for _ in range(200):
                holes, slide = lay(rnd, g, wide)
                edge = -(HALF_WIDE if wide else HALF_NARROW) + slide
                for s, y, z, size in holes:
                    w = half_width(NAMES[s]) * size
                    if y - w < edge + SINGLE["HoleGap"] - .01:
                        bad.append("overlap at gate %d" % g)
                    edge = y + w
                if edge + slide > (HALF_WIDE if wide else HALF_NARROW) - SINGLE["HoleGap"] + .01:
                    bad.append("off the wall at gate %d" % g)
    print("\npoints", first_points()[-1], " problems:", sorted(set(bad)) or "none")
    return not bad


if __name__ == "__main__":
    import sys
    sys.exit(not check())
