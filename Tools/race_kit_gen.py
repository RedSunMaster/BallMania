"""Rebuilds the generated Cookie Dash courses out of art kit pieces, in the style of Race_Kit (docs/art-kit.md).

Each course keeps its seed and palette from race_course_gen, with a short section list (see PLANS), and its
road is kit slabs, turns, ramps and humps, one colour per section, with kit hazards and Race_Kit's 450 jump.

Run inside the editor, with the editor not playing:

    import sys; sys.path.append(r"G:/Documents/Projects/BallMania/Tools")
    import race_kit_gen as kg; import importlib; importlib.reload(kg)
    kg.open_course("Meadow")       # loads Minigames/Race/Courses/Race_Meadow
    kg.build("Meadow")             # clears it and lays the kit course, then saves
    # then, for the pusher floor inlays (async, from execute_python):
    exec(open(r"G:/Documents/Projects/BallMania/Tools/race_wire_kit.py").read()); await wire_current_level()

`layout(name)` runs without the editor (with a stub `unreal` module) to check a course offline.
"""
import math
import random

import race_course_gen as g
import race_kit_course as k

W, WIDE, HW = k.W, k.WIDE, k.HW

# name: (seed, palette, section order, rest stop after each section?, fork lanes)
# Cut to two or three sections on 16 December 2026 (the five-section versions ran 33,000 to 39,500 units and
# played long and lonely). Every course now ends on a wide, busy section (spinners, bumps, hills or stones)
# straight into the finish, with no rest stop before it, so places can still change at the end.
# Measured lengths: 17,700 to 22,300 units.
PLANS = {
    "Meadow": (11, "mint", ["fork", "spinners"], [True, False], None),
    "Sunrise": (27, "pink", ["stones", "fork", "bumps"], [True, True, False], None),
    "Blueberry": (43, "blue", ["climb", "pad", "spinners"], [True, True, False], None),
    "Ridge": (58, "gold", ["pad", "hammers", "hills"], [True, True, False], None),
    "Cloudtop": (71, "pink", ["stones", "pad", "hills"], [True, True, False], None),
    "Fudge": (93, "blue", ["gaps", "pushers", "bumps"], [True, True, False], None),
    # docs/levels/gumdrop-gauntlet.md: hand-ordered, cut from seven sections to three. Its fork was Steps or
    # Hills; the steps were no risk to a good player, so it now uses the shared hammer gauntlet (k_fork)
    "Gumdrop": (5, "pink", ["gaps", "fork", "stones"], [True, True, False], None),
}

# road colours (MI_Kit_*) per palette, one per section in turn, as Race_Kit's COLOURS
COLOURS = {
    "mint": ("Mint", "Frosting", "Lilac", "Blueberry", "Peach", "Gold", "Mint", "CandyRed"),
    "pink": ("Frosting", "Mint", "Lilac", "Peach", "Blueberry", "Gold", "Frosting", "CandyRed"),
    "blue": ("Blueberry", "Mint", "Lilac", "Frosting", "Gold", "Peach", "Blueberry", "CandyRed"),
    "gold": ("Gold", "Peach", "Mint", "Lilac", "Frosting", "Blueberry", "Gold", "CandyRed"),
}

START_Z = 2400.0     # Race_Kit starts at 2000; a little higher leaves room for the downhill sections
MAX_GAP = 400.0     # a 450 jump carries about 690 at full speed; Race_Kit's fast lane uses 400


class Course(k.KitBuilder):
    def __init__(self, rng):
        super().__init__()
        self.rng = rng
        self.gantry_list = []
        self.length = 0.0

    # -- pieces
    def piece(self, name, sx=W, sy=1.0, sz=1.0, colour=None, drop=0.0):
        x0, y0 = self.x, self.y
        super().piece(name, sx, sy, sz, colour, drop)
        self.length += math.hypot(self.x - x0, self.y - y0)

    def down(self, name, sx=W, sy=1.0, sz=1.0):
        """A ramp or turn-free entry piece laid backwards, so it descends: its low entry sits at the far end."""
        mesh, kind, L, dz, _, _ = k.PIECES[name]
        assert kind == "e"
        fx, fy = self.fwd()
        ln, rise = L * sy, dz * sz
        ex, ey, ez = self.x + fx * ln, self.y + fy * ln, self.z - rise
        self.pieces.append((mesh, (ex, ey, ez), self.yaw + 90.0, (sx, sy, sz), "%s_down_%02d" % (name, len(self.pieces)), self.sec, None))
        self.trace.append(((self.x + ex) / 2, (self.y + ey) / 2, (self.z + ez) / 2, self.sec))
        self.x, self.y, self.z = ex, ey, ez
        self.hw = 200.0 * sx
        self.length += ln
        self.trace.append((self.x, self.y, self.z, self.sec))

    def turn(self, deg, sign):
        """sign +1 turns toward +yaw (the _L meshes), -1 toward -yaw."""
        self.piece("turn%d_%s" % (deg, "a" if sign > 0 else "b"), 2.0)

    def pick(self, deg=45):
        """A turn direction that keeps the heading within 90 degrees of +X."""
        if self.yaw + deg > 90.0:
            return -1
        if self.yaw - deg < -90.0:
            return 1
        if abs(self.yaw) >= 45.0 and self.rng.random() < 0.7:
            return -1 if self.yaw > 0 else 1
        return self.rng.choice([-1, 1])

    def straighten(self):
        """Turn back toward +X if the heading is off by 90."""
        while abs(self.yaw) > 45.0:
            self.turn(45, -1 if self.yaw > 0 else 1)
            self.piece("slab800")

    def gap(self, length, dz=0.0):
        super().gap(length, dz)
        self.length += length

    def gantry(self, back, lateral=0.0, swing=62.0):
        self.gantry_list.append((back, lateral, self.x, self.y, self.z, self.yaw, self.hw, swing))


# ---------------------------------------------------------------- sections (all start and end at the cursor)

def rest(b):
    b.piece("square", 1.5, 0.85)       # 680 of level floor before the gate (it needs about 450)
    b.gate()
    b.piece("square", 1.5, 0.4)


def k_curves(b):
    r = b.rng
    for i in range(2):
        sign = b.pick()
        b.turn(45, sign)
        if r.random() < 0.45:
            b.piece("slab1600")
            b.haz("pusher", 800, Slide=HW - 190.0, Period=r.uniform(2.6, 3.4), Phase=r.random())
        else:
            b.piece("slab800", W, r.uniform(0.6, 1.0))
        if i == 1 or r.random() < 0.5:
            b.turn(45, -sign)
    b.straighten()
    b.piece("slab800", W, 0.6)


def k_hills(b):
    r = b.rng
    up = b.z < 3200
    b.piece("gentle", WIDE) if up else b.down("gentle", WIDE)
    for _ in range(2):
        b.piece("hump", WIDE, 1.0 + r.uniform(0.0, 0.3), r.uniform(1.0, 1.6))
        b.piece("slab800", WIDE, r.uniform(0.3, 0.5))
    if r.random() < 0.5:
        sign = b.pick()
        b.turn(45, sign)
        b.turn(45, -sign)
    b.piece("slab800", WIDE, 0.5)


def k_bumps(b):
    r = b.rng
    b.piece("slab800", 2.5, 0.5)
    for _ in range(r.randint(3, 4)):
        b.piece("hump", 2.5, r.uniform(0.5, 0.65), r.uniform(0.6, 0.9))
    b.piece("slab800", 2.5, 0.5)


def k_gaps(b):
    """Hop Along: gaps that start easy and widen, on a 6 m lane."""
    r = b.rng
    b.piece("slab800", 1.5)
    n = r.randint(4, 5)
    for i in range(n):
        g_len = 280.0 + (MAX_GAP - 280.0) * i / (n - 1) + r.uniform(-20, 0)
        b.gap(g_len, dz=-r.uniform(0, 60) if r.random() < 0.4 else 0.0)
        b.piece("slab800", 1.5, r.uniform(0.6, 0.9))
    b.piece("slab800", 1.5, 0.5)


def k_stones(b):
    """Crumbling cookie stones over the milk (race_course_gen.sec_stones on a kit approach)."""
    r = b.rng
    rows = r.randint(6, 8)
    b.piece("slab800", 2.5)
    start_z = b.z
    span = rows * 300 + 250
    b.gap(span, dz=-30)
    prev = {0, 1, 2}
    fx, fy = b.fwd()
    rx, ry = b.right()
    for i in range(rows):
        while True:
            cols = set(r.sample([0, 1, 2], 2))
            if cols & prev:
                break
        prev = cols
        back = -span + 150 + i * 300
        for c in cols:
            lat = (c - 1) * 245.0 + r.uniform(-15, 15)
            b.stones.append((b.x + fx * back + rx * lat, b.y + fy * back + ry * lat, start_z - 75 - 6 * i, r.uniform(-180, 180)))
    b.piece("slab800", 2.5)


def k_spinners(b):
    r = b.rng
    n = r.randint(2, 3)
    rate = r.choice([-1, 1]) * r.uniform(72, 90)
    for i in range(n):
        b.piece("slab1600", WIDE)
        b.haz("spinner", 800, SpinRate=rate * (-1) ** i, HitX=7.2, Phase=r.random())
    b.piece("slab800", WIDE)


def k_pushers(b):
    r = b.rng
    period = r.uniform(2.8, 3.4)
    n = r.randint(3, 4)
    i = 0
    while i < n:
        b.piece("slab1600")
        for back in (1100, 400):
            if i < n:
                b.haz("pusher", back, Slide=HW - 190.0, Period=period, Phase=i * 0.25 + r.uniform(-0.05, 0.05))
                i += 1
    b.piece("slab800")


def k_hammers(b):
    r = b.rng
    period = r.uniform(2.6, 3.0)
    b.piece("slab800", W, 0.5)
    b.piece("slab1600")
    for i, back in enumerate((1500, 800)):
        b.haz("hammer", back, Period=period, Phase=i / 3.0 + r.uniform(-0.04, 0.04))
        b.gantry(back)
    b.piece("slab1600")
    b.haz("hammer", 1300, Period=period, Phase=2 / 3.0 + r.uniform(-0.04, 0.04))
    b.gantry(1300)
    b.piece("slab800")


def k_bumpers(b):
    b.piece("square", 1.0, 2.5)
    for i in range(5):
        for lat in ((-190.0, 190.0) if i % 2 == 0 else (0.0,)):
            b.haz("bumper", 2000 - 300 - 400 * i, lat)
    b.piece("slab800")


def k_slide(b):
    """Sugar Slide: a fast run downhill with two bends and nothing to hit."""
    r = b.rng
    sign = b.pick()
    b.down("s_ramp", 1.75)
    b.turn(45, sign)
    b.down("gentle", 1.75, 1.0, r.uniform(1.0, 1.4))
    b.turn(45, -sign)
    b.down("s_ramp", 1.75)
    b.piece("slab800", 1.75, 0.5)


def k_climb(b):
    """A steep ramp, a rolling S ramp with a bend, and a hump at the top (downhill when already high)."""
    r = b.rng
    up = b.z < 2900
    b.piece("steep") if up else b.down("steep")
    b.piece("slab800", W, 0.5)
    b.piece("s_ramp") if up else b.down("s_ramp")
    sign = b.pick()
    b.turn(45, sign)
    b.turn(45, -sign)
    b.piece("hump", W, 1.0, r.uniform(1.0, 1.5))
    b.piece("slab800", W, 0.5)


def k_pad(b):
    """The Leap: a bounce pad over a 11 to 15 m gap onto a wide landing."""
    r = b.rng
    b.piece("slab800", 1.75)
    G = r.uniform(1100, 1500)
    dz = r.uniform(-80, 160)
    T = 1.9
    D = 150 + G + 250        # launch 150 before the edge, land 250 into the next platform
    vh = D / T
    vz = (dz + 0.5 * g.GRAV * T * T) / T
    fx, fy = b.fwd()
    b.pad(fx * vh, fy * vh, vz, forward=-150.0)
    b.gap(G, dz=dz)
    b.piece("square", 1.5, 1.25)


def lane(b, kind, length, sx, colour=None, drop=0.0):
    """Fill `length` along the heading with a lane of `kind`, flat in, flat out."""
    r = b.rng
    end_len = b.length + length

    def fill():
        left = end_len - b.length
        if left > 5.0:
            b.piece("slab800", sx, left / 800.0, colour=colour, drop=drop)

    if kind == "steps":
        b.piece("slab800", sx, colour=colour, drop=drop)
        while end_len - b.length > 2200:
            b.gap(r.uniform(300, MAX_GAP))
            b.piece("slab800", sx, r.uniform(0.6, 0.9), colour=colour, drop=drop)
    elif kind == "hills":
        for _ in range(2):
            if end_len - b.length > 2000:
                b.piece("hump", sx, 1.0, r.uniform(1.2, 1.6), colour=colour, drop=drop)
                b.piece("slab800", sx, 0.5, colour=colour, drop=drop)
    elif kind == "pushers":
        b.piece("slab800", sx, colour=colour, drop=drop)
        b.piece("slab1600", sx, colour=colour, drop=drop)
        b.haz("pusher", 1100, Slide=200.0 * sx - 190.0, Period=r.uniform(2.6, 3.4), Phase=0.0)
        b.haz("pusher", 400, Slide=200.0 * sx - 190.0, Period=r.uniform(2.6, 3.4), Phase=0.5)
    elif kind == "gauntlet":
        # the fork's short way: a 4 m lane under three hammers a third of a period apart, with one hop between
        # the first two. A hammer covers the whole lane, so even a good player has to time it, and a bump from
        # another ball here can mean the milk
        period = r.uniform(2.4, 2.8)
        b.piece("slab800", sx, colour=colour, drop=drop)
        for i in range(3):
            if i == 1:
                b.gap(300.0)
            b.piece("slab1600", sx, colour=colour, drop=drop)
            # 52 degrees still carries the whole head past the lane's edge (its inner end reaches about 265 out)
            b.haz("hammer", 800, Period=period, Phase=i / 3.0 + r.uniform(-0.04, 0.04), Swing=52.0)
            b.gantry(800, swing=52.0)
    elif kind == "spinner":
        b.piece("slab800", sx, colour=colour, drop=drop)
        b.piece("square", sx / 2.0, 2.0, colour=colour, drop=drop)
        b.haz("spinner", 800, SpinRate=r.choice([-1, 1]) * r.uniform(70, 88), HitX=min(11.4, (400.0 * sx / 2.0 * 2 - 80) / 100.0), Phase=r.random())
    fill()


def k_fork(b):
    """Two lanes that split and rejoin: a short, narrow lane with real risk straight ahead, or a wide, safe
    loop out to one side about 40% longer (about 4.5 s at full speed).

    The risk has to hold for good players (Richard, 16 December 2026: a lane of plain gaps was no risk to a
    competent player, so nobody had a reason to choose). So the short lane is a hammer gauntlet: the hammers
    are on a clock the player can read from the split but not control, and other balls can knock you off.
    The loop is hills, which pay back with downhill momentum (bSlopeSpeed)."""
    r = b.rng
    straight_kind, loop_kind = b.fork_kinds or ("gauntlet", "hills")
    b.straighten()
    b.piece("square", 1.5, 0.75)
    start = b.state()
    sign = r.choice([-1, 1])
    L0 = b.length
    mid = r.uniform(3300, 3600)
    # 90-degree turns: the side legs add length to the loop without adding to the straight
    b.turn(90, sign)
    b.piece("slab800", W, 0.5)
    b.turn(90, -sign)
    lane(b, loop_kind, mid, WIDE)
    b.turn(90, -sign)
    b.piece("slab800", W, 0.5)
    b.turn(90, sign)
    end = b.state()
    loop_len = b.length - L0
    b.forks_loop = (start, end)
    b.restore(start)
    b.sec += 1
    forward = math.hypot(end[0] - start[0], end[1] - start[1])
    lane(b, straight_kind, forward, 1.0 if straight_kind in ("steps", "gauntlet") else W, drop=1.0)
    b.length = L0 + max(loop_len, forward)     # count one lane, not both
    b.restore(end)
    b.sec += 1
    b.piece("square", 1.5, 0.75)


SECTIONS = {
    "curves": k_curves, "hills": k_hills, "bumps": k_bumps, "gaps": k_gaps, "stones": k_stones,
    "spinners": k_spinners, "pushers": k_pushers, "hammers": k_hammers, "bumpers": k_bumpers,
    "slide": k_slide, "climb": k_climb, "pad": k_pad, "fork": k_fork,
}


# ---------------------------------------------------------------- layout

def layout(name):
    seed, palette, plan, rests, fork = PLANS[name]
    rests = rests or [True] * len(plan)
    rng = random.Random(seed)
    for attempt in range(80):
        b = Course(random.Random(rng.random()))
        b.z = START_Z
        b.trace[-1] = (b.x, b.y, b.z, 0)
        b.fork_kinds = fork
        # start: a 12 x 12 m pad, as Race_Kit
        b.piece("square", 1.5, 1.5)
        b.gate()
        for sec, rest_after in zip(plan, rests):
            b.next_section()
            SECTIONS[sec](b)
            if rest_after:
                b.next_section()
                rest(b)
        b.next_section()
        b.straighten()
        b.piece("square", 1.5, 1.0)
        b.gate(finish=True, width=1100.0)
        b.piece("square", 1.5, 1.2)
        fx, fy = b.fwd()
        b.cake = (b.x - fx * 500, b.y - fy * 500, b.z, b.yaw)
        problem = check(b)
        if problem is None:
            b.plan, b.palette, b.attempt = plan, palette, attempt
            return b
    raise RuntimeError("no valid kit layout for %s: %s" % (name, problem))


def check(b):
    """None if the course is usable, otherwise what is wrong."""
    zs = [p[2] for p in b.trace]
    if min(zs) < 1600 or max(zs) > 4600:
        return "height %d..%d" % (min(zs), max(zs))
    if max(abs(p[1]) for p in b.trace) > 5000:
        return "too far sideways"
    # no two parts of the road may overlap: compare piece centres that are far apart along the course
    pts = b.trace
    for i in range(len(pts)):
        for j in range(i + 8, len(pts)):
            a, c = pts[i], pts[j]
            if abs(a[3] - c[3]) <= 3:      # the same or neighbouring sections (the fork lanes are 2 apart)
                continue
            if math.hypot(a[0] - c[0], a[1] - c[1]) < 1300 and abs(a[2] - c[2]) < 900:
                return "overlap near %d, %d" % (a[0], a[1])
    return None


# ---------------------------------------------------------------- level

def open_course(name):
    import unreal
    path = "%s/Race_%s" % (g.COURSES, name)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(path)
    return g.EL.get_editor_world().get_name()


def build(name):
    import unreal
    world = g.EL.get_editor_world().get_name()
    if world != "Race_%s" % name:
        raise RuntimeError("expected Race_%s open, the editor has %s" % (name, world))
    b = layout(name)
    seed, palette = PLANS[name][0], PLANS[name][1]
    g.clear_level()
    cols = COLOURS[palette]
    for mesh, loc, yaw, sc, label, sec, colour in b.pieces:
        top = g.KIT("MI_Kit_%s" % (colour or cols[sec % len(cols)]))
        g.spawn_sm(g.KIT(mesh), loc, [top], label, "Race/Track", rot=(0, 0, yaw), scale=sc, collision="BlockAll")
    for back, lateral, x, y, z, yaw, half, swing in b.gantry_list:
        saved = (b.x, b.y, b.z, b.yaw)
        b.x, b.y, b.z, b.yaw = x, y, z, yaw
        k.KitBuilder.gantry(b, back, lateral, half, swing)
        b.x, b.y, b.z, b.yaw = saved
    g.spawn_bp("%s/BP_CourseRules" % g.RACE, (-1100, 0, 2400), 0, "CourseRules", "Race", dict(JumpSpeed=450.0))
    g.populate(b, name, palette, seed)
    g.environment(b, name, palette, seed)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    return dict(course=name, pieces=len(b.pieces), gates=len(b.gates), hazards=len(b.hazards), stones=len(b.stones),
                pads=len(b.pads), length=int(b.length), plan=b.plan)


def old_strip_meshes(name):
    """The ribbon track meshes the old version of a course used (SM_<Name>_S##_Top/_Body); unused after a rebuild."""
    import unreal
    folder = "%s/Meshes/%s" % (g.COURSES, name)
    return [p for p in unreal.EditorAssetLibrary.list_assets(folder, False, False)
            if "/SM_%s_S" % name in p and (p.split(".")[0].endswith("_Top") or p.split(".")[0].endswith("_Body"))]
