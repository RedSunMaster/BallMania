"""Builds Cookie Dash courses: curving, forking, hilly ribbon tracks made from generated meshes.

Run inside the editor (Output Log set to Python), with the editor not playing:

    import sys; sys.path.append(r"G:/Documents/Projects/BallMania/Tools")
    import race_course_gen as g; import importlib; importlib.reload(g)
    g.build_all()          # every course in COURSES
    g.build_course("Meadow", 11, "mint")     # or one course

Each course is a map in Minigames/Race/Courses, copied from Race.umap so lighting, sky, kill zone and
game mode carry over. The course starts at the origin facing +X (same start as the original Race map).
Same seed = same course.
"""
import math
import random
import unreal

import scenery_camera

RACE = "/Game/BallMania/Minigames/Race"
COURSES = RACE + "/Courses"
ART = "/Game/BallMania/Art/Stylised"
GRAV = 980.0

# name, seed, palette
COURSES_LIST = [
    ("Meadow", 11, "mint"),
    ("Sunrise", 27, "pink"),
    ("Blueberry", 43, "blue"),
    ("Ridge", 58, "gold"),
    ("Cloudtop", 71, "pink"),
    ("Fudge", 93, "blue"),
    ("Gumdrop", 5, "pink"),
]

# Hand-ordered courses: see docs/levels/gumdrop-gauntlet.md. (section, rest stop after it?)
AUTHORED = {
    "Gumdrop": dict(
        fork=("steps", "hills"),
        plan=[("gaps", True), ("pushers", False), ("fork", True), ("stones", True),
              ("slide", False), ("hammers", False), ("pad", False)],
    ),
}

PALETTES = {
    "mint": dict(top="MI_Race_Mint", alt="MI_Race_Marshmallow", rest="MI_Race_Frosting", gap="MI_Race_Wafer"),
    "pink": dict(top="MI_Race_Frosting", alt="MI_Race_Marshmallow", rest="MI_Race_Mint", gap="MI_Race_Wafer"),
    "blue": dict(top="MI_Race_Blueberry", alt="MI_Race_Marshmallow", rest="MI_Race_Mint", gap="MI_Race_Frosting"),
    "gold": dict(top="MI_Race_Wafer", alt="MI_Race_Gold", rest="MI_Race_Marshmallow", gap="MI_Race_Frosting"),
}

TOP_T = 45.0      # frosting layer thickness
BODY_T = 90.0     # sponge underneath

EL = unreal.EditorLevelLibrary
EAL = unreal.EditorAssetLibrary


def smooth(t):
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- layout

class Builder:
    """Walks a cursor along the course, recording strips of track and everything placed on it."""

    def __init__(self, rng):
        self.rng = rng
        self.x, self.y, self.z, self.yaw, self.hw = -700.0, 0.0, 2000.0, 0.0, 550.0
        self.strips = []      # each: dict(pts=[(x,y,z,yaw,hw)], mat='top'|'rest'|'gap', sec=int)
        self.open = None
        self.gates = []       # (x,y,z,yaw,width,finish)
        self.hazards = []     # (kind, x,y,z,yaw, params)
        self.stones = []
        self.pads = []
        self.gantries = []
        self.cake = None
        self.trace = []       # (x,y,z,sec)
        self.yaws = []
        self.sec = 0
        self.mat = "top"
        self.gate_count = 0

    # -- cursor helpers
    def fwd(self):
        r = math.radians(self.yaw)
        return math.cos(r), math.sin(r)

    def right(self):
        r = math.radians(self.yaw)
        return -math.sin(r), math.cos(r)

    def at(self, forward=0.0, lateral=0.0):
        fx, fy = self.fwd()
        rx, ry = self.right()
        return self.x + fx * forward + rx * lateral, self.y + fy * forward + ry * lateral

    def state(self):
        return (self.x, self.y, self.z, self.yaw, self.hw, self.sec)

    def restore(self, s):
        self.x, self.y, self.z, self.yaw, self.hw, self.sec = s
        self.open = None

    def _sample(self):
        if self.open is None:
            self.open = dict(pts=[], mat=self.mat, sec=self.sec)
            self.strips.append(self.open)
        self.open["pts"].append((self.x, self.y, self.z, self.yaw, self.hw))
        self.trace.append((self.x, self.y, self.z, self.sec))
        self.yaws.append(self.yaw)

    def close(self):
        self.open = None

    # -- movement
    def seg(self, length, dyaw=0.0, zfn=None, hw=None, step=100.0):
        """Move `length` along the heading while turning `dyaw` degrees, shaping height with zfn(t)."""
        if self.open is None:
            self._sample()
        n = max(1, int(math.ceil(length / step)))
        z0, hw0 = self.z, self.hw
        for i in range(1, n + 1):
            t = i / n
            yaw_mid = self.yaw + dyaw / n * 0.5
            r = math.radians(yaw_mid)
            self.x += math.cos(r) * length / n
            self.y += math.sin(r) * length / n
            self.yaw += dyaw / n
            self.z = z0 + (zfn(t) if zfn else 0.0)
            if hw is not None:
                self.hw = hw0 + (hw - hw0) * smooth(t)
            self._sample()

    def straight(self, length, dz=0.0, hw=None):
        self.seg(length, 0.0, (lambda t: dz * smooth(t)) if dz else None, hw)

    def curve(self, angle, radius, dz=0.0, hw=None):
        radius = max(radius, self.hw * 2.4)
        arc = abs(angle) * math.pi / 180.0 * radius
        self.seg(arc, angle, (lambda t: dz * smooth(t)) if dz else None, hw)

    def hill(self, length, height, hw=None):
        self.seg(length, 0.0, lambda t: height * math.sin(math.pi * t) ** 2, hw)

    def gap(self, length, dz=0.0):
        """Break in the track; the next piece starts a new strip."""
        self.close()
        r = math.radians(self.yaw)
        self.x += math.cos(r) * length
        self.y += math.sin(r) * length
        self.z += dz
        self.trace.append((self.x, self.y, self.z, self.sec))

    # -- things on the track
    def gate(self, finish=False, width=None):
        w = width if width else self.hw * 2.0 * 0.92
        self.gates.append((self.x, self.y, self.z, self.yaw, w, finish))

    def hazard(self, kind, forward=0.0, lateral=0.0, dz=0.0, **params):
        x, y = self.at(forward, lateral)
        self.hazards.append((kind, x, y, self.z + dz, self.yaw, params))

    def pad(self, vx, vy, vz, forward=0.0):
        x, y = self.at(forward, 0.0)
        self.pads.append((x, y, self.z, self.yaw, (vx, vy, vz)))

    def next_section(self):
        self.sec += 1


# ---------------------------------------------------------------- sections

def rest(b, length=1000.0, hw=620.0, finish=False):
    b.close()
    b.mat = "rest"
    b.straight(300.0, hw=hw)
    b.gate(finish=finish)
    drift = b.rng.uniform(-250, 380)
    if b.z + drift < 1700 or b.z + drift > 3600:
        drift = -drift
    b.straight(length - 300.0, dz=0.0 if finish else drift)
    b.close()
    b.mat = "top"


def spinner(b, forward, hw, rate=None, phase=0.0):
    rate = rate if rate is not None else b.rng.choice([-1, 1]) * b.rng.uniform(62, 98)
    length = min(11.4, (hw * 2 - 80) / 100.0)
    b.hazard("spinner", forward, 0.0, SpinRate=rate, HitX=length, Phase=phase)


def bumper(b, forward, lateral=0.0):
    """A kit bumper (SM_Bumper) that knocks balls away from its centre. Not in any section yet: call it from one."""
    b.hazard("bumper", forward, lateral)


def pusher(b, forward, hw, phase=0.0, period=None):
    b.hazard("pusher", forward, 0.0, Slide=max(120.0, hw - 190.0), Period=period or b.rng.uniform(2.6, 3.6), Phase=phase)


def hammer(b, forward, phase=0.0, period=None):
    b.hazard("hammer", forward, 0.0, dz=136.0, Period=period or b.rng.uniform(2.3, 3.0), Phase=phase)
    x, y = b.at(forward, 0.0)
    b.gantries.append((x, y, b.z + 136.0, b.yaw))


def sec_curves(b):
    r = b.rng
    hw = r.uniform(380, 500)
    b.straight(300, hw=hw)
    for _ in range(r.randint(2, 3)):
        sign = r.choice([-1, 1])
        b.curve(sign * r.uniform(32, 55), r.uniform(1500, 2000), dz=r.uniform(-60, 90))
        b.straight(r.uniform(250, 500))
        if r.random() < 0.4:
            pusher(b, 0.0, b.hw)
    b.straight(300)


def sec_hills(b):
    r = b.rng
    hw = r.uniform(450, 560)
    b.straight(300, hw=hw)
    for _ in range(r.randint(2, 3)):
        L = r.uniform(1500, 2100)
        H = r.uniform(150, 270)
        b.hill(L, H)
        b.straight(r.uniform(150, 350))
    if r.random() < 0.6:
        b.curve(r.choice([-1, 1]) * r.uniform(30, 50), 2000)


def sec_bumps(b):
    r = b.rng
    b.straight(300, hw=r.uniform(420, 520))
    for _ in range(r.randint(5, 7)):
        b.hill(r.uniform(550, 750), r.uniform(70, 120))
    b.straight(250)


def sec_gaps(b):
    r = b.rng
    hw = r.uniform(300, 420)
    b.straight(250, hw=hw)
    for i in range(r.randint(4, 5)):
        b.gap(r.uniform(300, 430), dz=r.uniform(-60, 60))
        b.straight(r.uniform(450, 750), dz=r.uniform(-60, 60))
        if r.random() < 0.3:
            b.curve(r.choice([-1, 1]) * r.uniform(15, 30), 1800)


def sec_stones(b):
    r = b.rng
    rows = r.randint(6, 8)
    b.straight(300, hw=480)
    start_z = b.z
    b.gap(rows * 300 + 250, dz=-30)
    prev = {0, 1, 2}
    for i in range(rows):
        while True:
            cols = set(r.sample([0, 1, 2], 2))
            if cols & prev:
                break
        prev = cols
        fx, fy = b.fwd()
        rx, ry = b.right()
        back = -(rows * 300 + 250) + 150 + i * 300
        for c in cols:
            lat = (c - 1) * 245.0 + r.uniform(-15, 15)
            sx = b.x + fx * back + rx * lat
            sy = b.y + fy * back + ry * lat
            b.stones.append((sx, sy, start_z - 75 - 6 * i, r.uniform(-180, 180)))
    b.straight(400, hw=480)


def sec_spinners(b):
    r = b.rng
    hw = r.uniform(560, 680)
    b.straight(300, hw=hw)
    n = r.randint(2, 3)
    for i in range(n):
        b.straight(r.uniform(550, 750))
        spinner(b, 0.0, hw, phase=r.random())
    b.straight(450)


def sec_pushers(b):
    r = b.rng
    hw = r.uniform(430, 560)
    b.straight(300, hw=hw)
    for i in range(r.randint(3, 4)):
        b.straight(r.uniform(550, 700))
        pusher(b, 0.0, hw, phase=i * 0.25 + r.uniform(-0.05, 0.05))
    b.straight(350)


def sec_bumpers(b):
    """A bumper field: staggered rows of kit bumpers on a wide road (opt-in, not in compose)."""
    r = b.rng
    hw = r.uniform(600, 720)
    b.straight(300, hw=hw)
    rows = r.randint(3, 4)
    for i in range(rows):
        b.straight(420)
        # alternate 3 / 2 bumpers so every gap stays at least ~2.3 m wide
        for lat in ((-hw * 0.6, 0.0, hw * 0.6) if i % 2 == 0 else (-hw * 0.3, hw * 0.3)):
            bumper(b, 0.0, lat)
    b.straight(450)


def sec_hammers(b):
    r = b.rng
    hw = 330.0
    b.straight(350, hw=hw, dz=r.uniform(-60, 60))
    for i in range(3):
        b.straight(650)
        hammer(b, 0.0, phase=i / 3.0 + r.uniform(-0.04, 0.04))
    b.straight(450)


def sec_climb(b):
    """A long rolling ramp up with a bend in it, and a hill at the top."""
    r = b.rng
    up = 1 if b.z < 2900 else -1
    b.straight(300, hw=r.uniform(430, 540))
    rise = r.uniform(240, 320)
    b.seg(1100, r.choice([-1, 1]) * r.uniform(20, 40), lambda t: up * rise * smooth(t))
    b.seg(1300, 0.0, lambda t: up * rise * smooth(t))
    b.hill(1100, r.uniform(120, 200))
    b.straight(300)


def sec_slide(b):
    r = b.rng
    b.straight(300, hw=r.uniform(320, 400))
    b.seg(1100, r.choice([-1, 1]) * r.uniform(20, 35), lambda t: -190 * smooth(t))
    b.seg(1100, 0.0, lambda t: -190 - 140 * smooth(t))
    b.straight(300)


def sec_padjump(b):
    r = b.rng
    hw = 560.0
    b.straight(350, hw=hw)
    b.straight(450)
    G = r.uniform(1100, 1500)
    dz = r.uniform(-80, 160)
    T = 1.9
    # launch from 150 before the edge, land 250 into the next platform
    D = 150 + G + 250
    vh = D / T
    vz = (dz + 0.5 * GRAV * T * T) / T
    fx, fy = b.fwd()
    b.pad(fx * vh, fy * vh, vz, forward=-150.0)
    b.gap(G, dz=dz)
    b.mat = "rest"
    b.straight(900, hw=hw + 40)
    b.close()
    b.mat = "top"


def lane_fill(b, kind, M, hw):
    r = b.rng
    if kind == "pushers":
        b.straight(M * 0.2)
        for i in range(2):
            b.straight(M * 0.3)
            pusher(b, 0.0, hw, phase=i * 0.5)
        b.straight(M * 0.3)
    elif kind == "spinner":
        b.straight(M * 0.5)
        spinner(b, 0.0, hw, phase=r.random())
        b.straight(M * 0.5)
    elif kind == "steps":
        left = M
        while left > 700:
            g = r.uniform(300, 400)
            p = min(left - g, r.uniform(420, 600))
            b.gap(g)
            b.straight(p)
            left -= g + p
        if left > 0:
            b.straight(left)
    elif kind == "hills":
        b.hill(M * 0.5, r.uniform(120, 190))
        b.hill(M * 0.5, r.uniform(120, 190))
    else:
        b.straight(M)


def sec_fork(b):
    """Two lanes that split and rejoin, different hazards on each."""
    r = b.rng
    A = r.uniform(26, 36)
    R = 1500.0
    M = r.uniform(1800, 2300)
    kinds = list(getattr(b, "fork_kinds", None) or r.sample(["pushers", "spinner", "steps", "hills", "plain"], 2))
    start = b.state()
    end = None
    for sign, kind in ((1, kinds[0]), (-1, kinds[1])):
        b.restore(start)
        b.sec = start[5] + (1 if sign > 0 else 2)
        lane_hw = 420.0 if kind != "steps" else 340.0
        b.curve(sign * A, R, hw=lane_hw)
        b.straight(300)
        b.curve(-sign * A, R)
        lane_fill(b, kind, M, lane_hw)
        b.curve(-sign * A, R)
        b.straight(300)
        b.curve(sign * A, R)
        b.close()
        if end is None:
            end = b.state()
    b.restore(end)
    b.sec = start[5] + 3
    b.straight(250, hw=600)


SECTIONS = {
    "curves": sec_curves, "hills": sec_hills, "bumps": sec_bumps, "gaps": sec_gaps,
    "stones": sec_stones, "spinners": sec_spinners, "pushers": sec_pushers,
    "hammers": sec_hammers, "bumpers": sec_bumpers, "slide": sec_slide, "climb": sec_climb, "pad": sec_padjump, "fork": sec_fork,
}


def compose(rng, count):
    """A mix of terrain, obstacle and skill sections, with at least one fork and one hill piece."""
    terrain = ["curves", "hills", "bumps", "slide", "climb"]
    hazard = ["spinners", "pushers", "hammers"]
    skill = ["gaps", "stones", "pad"]
    plan = ["fork", rng.choice(["curves", "hills"]), rng.choice(["bumps", "slide", "curves", "hills", "climb", "climb"]), rng.choice(hazard), rng.choice(skill)]
    pool = terrain + hazard + skill
    while len(plan) < count:
        plan.append(rng.choice(pool))
    rng.shuffle(plan)
    # never two of the same in a row
    for i in range(1, len(plan)):
        while plan[i] == plan[i - 1]:
            plan[i] = rng.choice(pool)
    return plan


def layout(seed, sections=5, authored=None):
    """authored: dict(plan=[(section, rest_after), ...], fork=(left, right)) for a hand-ordered course.
    Section details (widths, counts, phases) still vary with the seed; the order does not."""
    rng = random.Random(seed)
    for attempt in range(60):
        b = Builder(random.Random(rng.random()))
        if authored:
            b.fork_kinds = authored.get("fork")
            steps = authored["plan"]
            plan = [s for s, _ in steps]
        else:
            plan = compose(b.rng, sections)
            steps = [(s, True) for s in plan]
        # start platform
        b.mat = "rest"
        b.straight(1000.0, hw=560.0)
        b.gate()
        b.straight(900.0)
        b.close()
        b.mat = "top"
        try:
            for name, rest_after in steps:
                b.next_section()
                SECTIONS[name](b)
                b.next_section()
                if rest_after:
                    rest(b, length=1000.0, hw=620.0)
            b.next_section()
            b.close()
            b.mat = "rest"
            b.straight(300, hw=760.0)
            b.gate(finish=True)
            b.straight(1700)
            fx, fy = b.fwd()
            b.cake = (b.x - fx * 700, b.y - fy * 700, b.z, b.yaw)
        except Exception as e:  # a bad roll, try again
            unreal.log_warning("layout attempt failed: %s" % e)
            continue
        if valid(b):
            # gates must be numbered in order of travel
            b.plan = plan
            return b
    raise RuntimeError("no valid layout for seed %s" % seed)


def valid(b):
    zs = [p[2] for p in b.trace]
    xs = [p[0] for p in b.trace]
    ys = [p[1] for p in b.trace]
    if min(zs) < 1500 or max(zs) > 4800:
        return False
    if max(abs(y) for y in ys) > 5500:
        return False
    if max(abs(a) for a in b.yaws) > 100:
        return False
    return max(xs) > 18000


# ---------------------------------------------------------------- meshes

def _transform_path(pts):
    """Sweep path with rotation along the tangent and the half width as Y scale."""
    out = []
    n = len(pts)
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        c = pts[min(n - 1, i + 1)]
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, max(1e-3, math.hypot(dx, dy))))
        out.append(unreal.Transform(
            location=unreal.Vector(p[0], p[1], p[2]),
            rotation=unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
            scale=unreal.Vector(1.0, p[4], 1.0)))
    return out


def _new_mesh_asset(mesh, path, collide):
    if EAL.does_asset_exist(path):
        EAL.delete_asset(path)
    opt = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opt.set_editor_property("enable_collision", collide)
    if collide:
        opt.set_editor_property("collision_mode", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh, path, opt, None)
    return res[0]


def strip_meshes(pts, name):
    """Frosting top (collides) and sponge body (does not) for one strip of track."""
    path = _transform_path(pts)
    top_poly = [unreal.Vector2D(-1, -TOP_T), unreal.Vector2D(1, -TOP_T), unreal.Vector2D(1, 0), unreal.Vector2D(-1, 0)]
    body_poly = [unreal.Vector2D(-0.92, -TOP_T - BODY_T), unreal.Vector2D(0.92, -TOP_T - BODY_T),
                 unreal.Vector2D(1, -TOP_T), unreal.Vector2D(-1, -TOP_T)]
    out = []
    for suffix, poly, collide in (("Top", top_poly, True), ("Body", body_poly, False)):
        m = unreal.DynamicMesh()
        m = unreal.GeometryScript_Primitives.append_sweep_polygon(
            m, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), poly, path, False, True, 1.0, 1.0, 0.0, 1.0, None)
        unreal.GeometryScript_Normals.recompute_normals(m, unreal.GeometryScriptCalculateNormalsOptions(), False, None)
        out.append(_new_mesh_asset(m, "%s_%s" % (name, suffix), collide))
    return out


def hill_height(spec, x, y):
    """Height of an island at world x, y (0 at the foot). spec = (cx, cy, radius, peak, phases)."""
    cx, cy, R, peak, ph = spec
    dx, dy = (x - cx) / R, (y - cy) / R
    r = math.hypot(dx, dy)
    if r >= 1.0:
        return -400.0
    core = max(0.0, 1.0 - r * r) ** 1.4
    wob = 0.10 * math.sin(dx * 5.1 + ph[0]) * math.cos(dy * 4.3 + ph[1]) + 0.06 * math.sin((dx + dy) * 8.7 + ph[2])
    h = peak * (core * (1.0 + wob))
    if r > 0.86:
        h = h * (1.0 - (r - 0.86) / 0.14) - 400.0 * ((r - 0.86) / 0.14)
    return h


def island_mesh(spec, path):
    cx, cy, R, peak, ph = spec
    m = unreal.DynamicMesh()
    m = unreal.GeometryScript_Primitives.append_disc(
        m, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), R, 36, 22, 0.0, 360.0, 0.0, None)
    r = unreal.GeometryScript_MeshQueries.get_all_vertex_positions(m, False)
    arr = unreal.GeometryScript_List.convert_vector_list_to_array(r[1])
    new = []
    for v in arr:
        h = hill_height((0.0, 0.0, R, peak, ph), v.x, v.y)
        new.append(unreal.Vector(v.x, v.y, h))
    vl = unreal.GeometryScript_List.convert_array_to_vector_list(new)
    m = unreal.GeometryScript_MeshEdits.set_all_mesh_vertex_positions(m, vl, None)
    unreal.GeometryScript_Normals.recompute_normals(m, unreal.GeometryScriptCalculateNormalsOptions(), False, None)
    return _new_mesh_asset(m, path, True)


# ---------------------------------------------------------------- level

def L(path):
    return unreal.load_asset(path)


def KIT(name):
    return L("/Game/BallMania/Art/Stylised/Kit/%s" % name)


def MI(name):
    return L("%s/%s" % (RACE, name))


def spawn_sm(mesh, loc, mats, label, folder, rot=(0, 0, 0), scale=(1, 1, 1), collision="BlockAll"):
    a = EL.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2]))
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_static_mesh(mesh)
    for i, m in enumerate(mats):
        c.set_material(i, m)
    a.set_actor_scale3d(unreal.Vector(*scale))
    c.set_collision_profile_name(collision)
    if collision != "NoCollision" and scenery_camera.is_scenery(mesh):
        scenery_camera.let_camera_through(c)   # trees and rocks don't pull the camera in
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def spawn_bp(path, loc, yaw, label, folder, props=None, scale=None):
    cls = EAL.load_blueprint_class(path)
    a = EL.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    for k, v in (props or {}).items():
        a.set_editor_property(k, v)
    if scale:
        a.set_actor_scale3d(unreal.Vector(*scale))
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


def clear_level():
    keep_folders = ("Lighting",)
    for a in EL.get_all_level_actors():
        f = str(a.get_folder_path())
        cls = a.get_class().get_name()
        if f in keep_folders or cls in ("WorldSettings", "PlayerStart", "CameraActor", "PostProcessVolume",
                                         "SkyLight", "ExponentialHeightFog", "DirectionalLight", "BP_BreakawayEliminationZone_C",
                                         "BuoyancyManager", "Brush", "DefaultPhysicsVolume", "AbstractNavData",
                                         "GameplayDebuggerPlayerManager"):
            continue
        if f == "Environment" and a.get_actor_label() == "Milk":
            continue
        if cls.startswith("Race_") or cls == "Actor":
            continue
        a.destroy_actor()


def hazard_props(kind, p):
    red = MI("MI_Race_CandyRed")
    cube = L("/Engine/BasicShapes/Cube")
    cyl = L("/Engine/BasicShapes/Cylinder")
    V = unreal.Vector
    if kind == "spinner":
        return dict(SpinRate=p["SpinRate"], SwingDegrees=0.0, SlideOffset=V(0, 0, 0), Period=2.0, Phase=p.get("Phase", 0.0),
                    PivotHeight=45.0, HitMesh=KIT("SM_Spinner_Bar"), HitMaterial=KIT("MI_Kit_CandyRed"), HitOffset=V(0, 0, 0),
                    HitScale=V(p["HitX"] / 10.0, 1.0, 1.0), RodScale=V(1.0, 1.0, 1.0), RodOffset=V(0, 0, 0), KnockSpeed=500.0, MaxKnockSpeed=500.0, KnockLift=400.0)
    if kind == "bumper":
        return dict(SpinRate=0.0, SwingDegrees=0.0, SlideOffset=V(0, 0, 0), Period=2.0, Phase=0.0,
                    PivotHeight=0.0, HitMesh=KIT("SM_Bumper"), HitMaterial=KIT("MI_Kit_Sun"), HitOffset=V(0, 0, 0),
                    HitScale=V(1.0, 1.0, 1.0), RodScale=V(0, 0, 0), RodOffset=V(0, 0, 0), KnockSpeed=650.0, MaxKnockSpeed=650.0, KnockLift=480.0, bBumper=True)
    if kind == "pusher":
        return dict(SpinRate=0.0, SwingDegrees=0.0, SlideOffset=V(0, p["Slide"], 0), Period=p["Period"], Phase=p.get("Phase", 0.0),
                    PivotHeight=0.0, HitMesh=KIT("SM_Pusher_Head"), HitMaterial=KIT("MI_Kit_CandyRed"), HitOffset=V(0, 0, 75),
                    HitScale=V(1.0, 1.0, 1.0), RodScale=V(0, 0, 0), RodOffset=V(0, 0, 0), KnockSpeed=700.0, KnockLift=320.0)
    return dict(SpinRate=0.0, SwingDegrees=p.get("Swing", 62.0), SlideOffset=V(0, 0, 0), Period=p["Period"], Phase=p.get("Phase", 0.0),
                PivotHeight=560.0, HitMesh=KIT("SM_Hammer_Head"), HitMaterial=KIT("MI_Kit_CandyRed"), HitOffset=V(0, 0, -480),
                HitScale=V(1.0, 1.0, 1.0), RodScale=V(1.0, 1.0, 1.0), RodOffset=V(0, 0, -210), KnockSpeed=550.0, MaxKnockSpeed=550.0, KnockLift=350.0)


def populate(b, name, palette, seed):
    rng = random.Random(seed * 7 + 1)
    pal = PALETTES[palette]
    mats = {k: MI(v) for k, v in pal.items()}
    body_mat = L("%s/MI_Chocolate" % ART)
    mesh_dir = "%s/Meshes/%s" % (COURSES, name)
    for i, s in enumerate(b.strips):
        if len(s["pts"]) < 2:
            continue
        top, body = strip_meshes(s["pts"], "%s/SM_%s_S%02d" % (mesh_dir, name, i))
        spawn_sm(top, (0, 0, 0), [mats[s["mat"]]], "Track_%02d" % i, "Race/Track", collision="BlockAll")
        spawn_sm(body, (0, 0, 0), [body_mat], "Sponge_%02d" % i, "Race/Track", collision="NoCollision")

    for i, g in enumerate(b.gates):
        spawn_bp("%s/BP_Race_Checkpoint" % RACE, (g[0], g[1], g[2]), g[3], "Gate_%d" % i, "Race/Gates",
                 dict(Index=i, Width=float(g[4]), bFinish=bool(g[5])))
    for i, h in enumerate(b.hazards):
        spawn_bp("%s/BP_Race_Hazard" % RACE, (h[1], h[2], h[3]), h[4], "%s_%d" % (h[0].title(), i), "Race/Hazards", hazard_props(h[0], h[5]))
    cube = L("/Engine/BasicShapes/Cube")
    cyl = L("/Engine/BasicShapes/Cylinder")
    for i, g in enumerate(b.gantries):
        x, y, z, yaw = g
        r = math.radians(yaw)
        rx, ry = -math.sin(r), math.cos(r)
        spawn_sm(KIT("SM_Hammer_Beam"), (x, y, z + 560 + 40), [KIT("MI_Kit_CandyRed"), KIT("MI_Kit_Cream")], "Gantry_Bar_%d" % i,
                 "Race/Track", rot=(0, 0, yaw), scale=(1.0, 1180.0 / 900.0, 1.0), collision="NoCollision")
        for sgn in (-1, 1):
            spawn_sm(KIT("SM_Hammer_Post"), (x + rx * 560 * sgn, y + ry * 560 * sgn, z), [KIT("MI_Kit_Cream"), KIT("MI_Kit_CandyRed")],
                     "Gantry_Post_%d" % i, "Race/Track", collision="NoCollision")
    for i, s in enumerate(b.stones):
        spawn_bp("%s/BP_Race_CrumbleStone" % RACE, (s[0], s[1], s[2]), s[3], "Stone_%d" % i, "Race/Stones", scale=(2, 2, 2))
    for i, p in enumerate(b.pads):
        spawn_bp("/Game/BallMania/Playground/BP_LaunchPad", (p[0], p[1], p[2]), p[3], "Pad_%d" % i, "Race/Pads",
                 dict(LaunchVelocity=unreal.Vector(*p[4])), scale=(1.6, 3.4, 1.0))
    if b.cake:
        x, y, z, yaw = b.cake
        for j, (mname, sc, dz) in enumerate((("MI_Race_Marshmallow", 5.0, 60), ("MI_Race_Frosting", 3.4, 180), ("MI_Race_Gold", 1.9, 290))):
            spawn_sm(cyl, (x, y, z + dz), [MI(mname)], "Cake_%d" % j, "Race/Track", scale=(sc, sc, 1.2 if j < 2 else 1.0))
    return mats


def environment(b, name, palette, seed):
    rng = random.Random(seed * 13 + 5)
    pts = b.trace
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    hx, hy = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
    # milk and the fall zone cover the whole course
    for a in EL.get_all_level_actors():
        if a.get_actor_label() == "Milk":
            s = max(hx + 9000, hy + 9000) / 12000.0
            a.set_actor_location(unreal.Vector(cx, cy, 470), False, False)
            a.set_actor_scale3d(unreal.Vector(s, s, 1))
        if a.get_class().get_name() == "BP_BreakawayEliminationZone_C":
            a.set_actor_location(unreal.Vector(cx, cy, 0), False, False)
            a.set_actor_scale3d(unreal.Vector((hx + 6000) / 17500.0, (hy + 6000) / 9000.0, 1))

    cliffs = [L("%s/SM_Cliff_%s" % (ART, c)) for c in "ABC"]
    rock_m = [L("%s/MI_Rock" % ART), L("%s/MI_RockPale" % ART), L("%s/MI_Grass" % ART)]
    # pillars under the track
    last = None
    for i, p in enumerate(pts):
        if last is not None and math.hypot(p[0] - last[0], p[1] - last[1]) < 1700:
            continue
        last = p
        sz = (p[2] - 150.0) / 2045.0
        sc = rng.uniform(0.32, 0.5)
        spawn_sm(rng.choice(cliffs), (p[0], p[1], 0), [], "Pillar", "Environment/Cliffs", rot=(0, 0, rng.uniform(0, 360)),
                 scale=(sc, sc, sz))

    # hill islands, kept clear of the track
    def clear_of_track(x, y, R):
        return all(math.hypot(x - q[0], y - q[1]) > R + 500 for q in pts)

    leaf = [L("%s/SM_PuffTree" % ART), L("%s/SM_PuffTreeAutumn" % ART), L("%s/SM_PuffTreeLime" % ART), L("%s/SM_PineTree" % ART)]
    boulder = L("%s/SM_Boulder" % ART)
    grass = MI("../../../Art/Stylised/MI_Grass") if False else L("%s/MI_Grass" % ART)
    placed = []
    tries = 0
    while len(placed) < 9 and tries < 400:
        tries += 1
        R = rng.uniform(1300, 2600)
        x = rng.uniform(min(xs) - 2500, max(xs) + 2500)
        y = rng.uniform(min(ys) - 4500, max(ys) + 4500)
        if not clear_of_track(x, y, R):
            continue
        if any(math.hypot(x - o[0], y - o[1]) < R + o[2] + 200 for o in placed):
            continue
        peak = rng.uniform(900, 1500)
        spec = (x, y, R, peak, (rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28)))
        placed.append((x, y, R))
        mesh = island_mesh((x, y, R, peak, spec[4]), "%s/Meshes/%s/SM_%s_Hill%02d" % (COURSES, name, name, len(placed)))
        spawn_sm(mesh, (x, y, 330), [grass], "Hill", "Environment/Hills")
        for _ in range(rng.randint(5, 10)):
            ang = rng.uniform(0, 6.28)
            rr = math.sqrt(rng.uniform(0.0, 0.55)) * R
            tx, ty = x + math.cos(ang) * rr, y + math.sin(ang) * rr
            th = hill_height(spec, tx, ty) + 330
            s = rng.uniform(0.8, 1.4)
            spawn_sm(rng.choice(leaf), (tx, ty, th - 15), [], "Tree", "Environment/Trees",
                     rot=(0, 0, rng.uniform(0, 360)), scale=(s, s, s))
        for _ in range(rng.randint(2, 4)):
            ang = rng.uniform(0, 6.28)
            rr = math.sqrt(rng.uniform(0.0, 0.6)) * R
            tx, ty = x + math.cos(ang) * rr, y + math.sin(ang) * rr
            s = rng.uniform(1.4, 3.2)
            spawn_sm(boulder, (tx, ty, hill_height(spec, tx, ty) + 330 - 20), [], "Boulder", "Environment/Rocks",
                     rot=(0, 0, rng.uniform(0, 360)), scale=(s, s, s))

    # clouds, balloons and cookies floating in the milk
    clouds = [L("%s/SM_Cloud_A" % ART), L("%s/SM_Cloud_B" % ART)]
    cloud_m = L("/Game/BallMania/Art/Stylised/M_Cloud") if EAL.does_asset_exist("/Game/BallMania/Art/Stylised/M_Cloud") else None
    for i in range(34):
        x = rng.uniform(min(xs) - 4000, max(xs) + 4000)
        y = rng.choice([-1, 1]) * rng.uniform(5000, 11000) + cy
        s = rng.uniform(2.5, 5.0)
        a = spawn_sm(rng.choice(clouds), (x, y, rng.uniform(3200, 4800)), [], "Cloud", "Environment/Clouds", rot=(0, 0, rng.uniform(0, 360)),
                     scale=(s, s, s), collision="NoCollision")
    sphere = L("/Engine/BasicShapes/Sphere")
    bal_m = ["MI_Race_Blueberry", "MI_Race_CandyWhite", "MI_Race_Frosting", "MI_Race_CandyRed", "MI_Race_Gold", "MI_Race_Mint"]
    for i in range(40):
        p = rng.choice(pts)
        side = rng.choice([-1, 1])
        x = p[0] + rng.uniform(-1500, 1500)
        y = p[1] + side * rng.uniform(1600, 3500)
        if not clear_of_track(x, y, 300):
            continue
        z = p[2] + rng.uniform(200, 900)
        s = rng.uniform(1.8, 2.6)
        spawn_sm(sphere, (x, y, z), [MI(rng.choice(bal_m))], "Balloon", "Environment/Balloons", scale=(s, s, s * 1.2), collision="NoCollision")
    disc = L("%s/SM_CookieDisc" % ART)
    for i in range(16):
        x = rng.uniform(min(xs) - 3000, max(xs) + 3000)
        y = cy + rng.uniform(-hy - 4000, hy + 4000)
        if not clear_of_track(x, y, 300):
            continue
        spawn_sm(disc, (x, y, 478), [], "MilkCookie", "Environment/Milk", rot=(0, 0, rng.uniform(0, 360)), scale=(2.4, 2.4, 2.4), collision="NoCollision")


def build_course(name, seed, palette):
    unreal.log("building course %s" % name)
    src = RACE + "/Race"
    dst = "%s/Race_%s" % (COURSES, name)
    if EAL.does_asset_exist(dst):
        EAL.delete_asset(dst)
    EAL.duplicate_asset(src, dst)
    unreal.EditorLoadingAndSavingUtils.load_map(dst)
    world = EL.get_editor_world().get_name()
    if world != "Race_%s" % name:
        raise RuntimeError("expected Race_%s loaded but the editor has %s; refusing to touch it" % (name, world))
    clear_level()
    b = layout(seed, authored=AUTHORED.get(name))
    populate(b, name, palette, seed)
    environment(b, name, palette, seed)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log("course %s: %d strips, %d gates, %d hazards, %d stones, %d pads, plan %s" % (
        name, len(b.strips), len(b.gates), len(b.hazards), len(b.stones), len(b.pads), b.plan))
    return b


def build_all():
    for n, s, p in COURSES_LIST:
        build_course(n, s, p)
