"""Builds a Cookie Dash course out of the art kit pieces (docs/art-kit.md), instead of generated ribbons.

Run inside the editor, with the target map already open and the editor not playing:

    import sys; sys.path.append(r"G:/Documents/Projects/BallMania/Tools")
    import race_kit_course as k; import importlib; importlib.reload(k)
    k.build("Kit")

The map is a copy of Race.umap (see race_course_gen.build_course) loaded first; this clears it and lays the
course from the cursor start at x -1100, z 2000, heading +X. Pieces travel +Y in their own frame, so each is
rotated by heading - 90. Pieces are scaled in width (X) to a 8 m road; turns scale uniformly.
"""
import math
import random
import unreal

import race_course_gen as g

EL = g.EL
W = 2.0            # width scale for 4 m kit pieces -> 8 m road
WIDE = 3.0         # -> 12 m, where the pack needs room
HW = 400.0         # half width of the road
# road colour for each section, in order (MI_Kit_*)
COLOURS = ("Frosting", "Mint", "Blueberry", "Lilac", "Mint", "Gold", "CandyRed", "Blueberry", "Frosting")

# name: (mesh, kind, length, exit_dz, exit_dyaw, exit_local_x)   kind c = centred on y, e = entry pivot (y 0..L)
PIECES = {
    "slab800":  ("SM_Track_Slab_400x800", "c", 800.0, 0.0, 0.0, 0.0),
    "slab1600": ("SM_Track_Slab_400x1600", "c", 1600.0, 0.0, 0.0, 0.0),
    "square":   ("SM_Track_Slab_800", "c", 800.0, 0.0, 0.0, 0.0),
    "gentle":   ("SM_Track_Ramp_Gentle", "e", 800.0, 118.0, 0.0, 0.0),
    "steep":    ("SM_Track_Ramp_Steep", "e", 600.0, 234.0, 0.0, 0.0),
    "kicker":   ("SM_Track_Ramp_Kicker", "e", 400.0, 154.0, 0.0, 0.0),
    "s_ramp":   ("SM_Track_Ramp_S_400x1200", "e", 1200.0, 150.0, 0.0, 0.0),
    "hump":     ("SM_Track_Hump_400x1200", "e", 1200.0, 0.0, 0.0, 0.0),
    "dip":      ("SM_Track_Dip_400x1200", "e", 1200.0, 0.0, 0.0, 0.0),
    # turns: exit offset is (local x, local y) at scale 1; the lane is 4 m, centre radius 6 m
    "turn90_a": ("SM_Track_Turn90_L", "t", (-600.0, 600.0), 0.0, 90.0, 0.0),
    "turn90_b": ("SM_Track_Turn90_R", "t", (600.0, 600.0), 0.0, -90.0, 0.0),
    "turn45_a": ("SM_Track_Turn45_L", "t", (-176.0, 424.0), 0.0, 45.0, 0.0),
    "turn45_b": ("SM_Track_Turn45_R", "t", (176.0, 424.0), 0.0, -45.0, 0.0),
}


class KitBuilder(g.Builder):
    def __init__(self):
        super().__init__(random.Random(1))
        self.x, self.y, self.z, self.yaw, self.hw = -1100.0, 0.0, 2000.0, 0.0, HW
        self.pieces = []   # (mesh, loc, yaw, scale)
        self.trace.append((self.x, self.y, self.z, 0))

    def piece(self, name, sx=W, sy=1.0, sz=1.0, colour=None, drop=0.0):
        mesh, kind, L, dz, dyaw, _ = PIECES[name]
        th = math.radians(self.yaw - 90.0)
        c, s = math.cos(th), math.sin(th)
        fx, fy = self.fwd()
        if kind == "c":
            ln = L * sy
            loc = (self.x + fx * ln / 2, self.y + fy * ln / 2, self.z)
            ex, ey, ez, eyaw = self.x + fx * ln, self.y + fy * ln, self.z, self.yaw
        elif kind == "e":
            loc = (self.x, self.y, self.z)
            ln = L * sy
            ex, ey, ez, eyaw = self.x + fx * ln, self.y + fy * ln, self.z + dz * sz, self.yaw
        else:  # turn, uniform scale sx
            sy = sz = sx
            lx, ly = L[0] * sx, L[1] * sx
            loc = (self.x, self.y, self.z)
            ex, ey, ez = self.x + lx * c - ly * s, self.y + lx * s + ly * c, self.z
            eyaw = self.yaw + dyaw
        self.hw = (400.0 if name == "square" else 200.0) * sx
        loc = (loc[0], loc[1], loc[2] - drop)   # drop hides z-fighting where two roads overlap
        self.pieces.append((mesh, loc, self.yaw - 90.0, (sx, sy, sz), "%s_%02d" % (name, len(self.pieces)), self.sec, colour))
        mx, my = (self.x + ex) / 2, (self.y + ey) / 2
        self.trace.append((mx, my, (self.z + ez) / 2, self.sec))
        self.x, self.y, self.z, self.yaw = ex, ey, ez, eyaw
        self.trace.append((self.x, self.y, self.z, self.sec))

    def fork(self):
        """Two ways to the same point: a wide, safe loop out to one side over two humps, or a 4 m lane straight on
        under three hammers (the loop is about 40% longer, some 4 s at full speed). Plain gaps on the short lane
        were no risk to a competent player (Richard, 16 December 2026): a hammer covers the whole lane, so it has
        to be timed, and a bump from another ball there can mean the milk.
        Records which piece indices belong to each, so a test driver can follow one of them."""
        start = self.state()
        first = len(self.pieces)
        self.piece("turn90_a", W)
        self.piece("slab800", W, 0.5)
        self.piece("turn90_b", W)
        self.piece("slab800", WIDE, 0.5)
        self.piece("hump", WIDE, 1.0, 1.4)
        self.piece("slab800", WIDE, 0.5)
        self.piece("hump", WIDE, 1.0, 1.2)
        self.piece("slab800", WIDE, 0.5)
        self.piece("turn90_b", W)
        self.piece("slab800", W, 0.5)
        self.piece("turn90_a", W)
        end = self.state()
        safe = list(range(first, len(self.pieces)))
        length = math.hypot(end[0] - start[0], end[1] - start[1])
        self.restore(start)
        first = len(self.pieces)
        self.piece("slab800", 1.0, colour="Peach", drop=1.0)
        for i in range(3):
            if i == 1:
                self.gap(300.0)
            self.piece("slab1600", 1.0, colour="Peach", drop=1.0)
            self.haz("hammer", 800, Period=2.6, Phase=i / 3.0, Swing=52.0)
            self.gantry(800, half=self.hw, swing=52.0)
        left = length - math.hypot(self.x - start[0], self.y - start[1])
        self.piece("slab800", 1.0, left / 800.0, colour="Peach", drop=1.0)
        self.forks = (safe, list(range(first, len(self.pieces))))
        self.restore(end)

    def haz(self, kind, back, lateral=0.0, **params):
        """A hazard `back` cm behind the cursor (so it can be placed after the piece it sits on)."""
        self.hazard(kind, -back, lateral, **params)

    def gantry(self, back, lateral=0.0, half=HW, swing=62.0):
        """half: half width of the road under it; swing: the hammer's SwingDegrees.
        The posts stand at the road's edges or clear of the hammer head at the end of its swing, whichever is
        further out. The head (190 long, 140 thick) hangs 480 below the pivot, so it reaches out about
        550 sin(swing) + 95 cos(swing); a post is 52 in radius."""
        x, y = self.at(-back, lateral)
        r = math.radians(self.yaw)
        rx, ry = -math.sin(r), math.cos(r)
        s = math.radians(swing)
        post = max(half + 40.0, 550.0 * math.sin(s) + 95.0 * math.cos(s) + 52.0 + 30.0)
        beam = g.KIT("SM_Hammer_Beam")
        g.spawn_sm(beam, (x, y, self.z + 600), [g.KIT("MI_Kit_CandyRed"), g.KIT("MI_Kit_Cream")], "Gantry_Bar", "Race/Track",
                   rot=(0, 0, self.yaw), scale=(1.0, (post * 2 + 60) / 900.0, 1.0), collision="NoCollision")
        for sgn in (-1, 1):
            g.spawn_sm(g.KIT("SM_Hammer_Post"), (x + rx * post * sgn, y + ry * post * sgn, self.z),
                       [g.KIT("MI_Kit_Cream"), g.KIT("MI_Kit_CandyRed")], "Gantry_Post", "Race/Track", collision="NoCollision")


GAP = 400.0        # the jump on the fast lane; a 450 jump carries about 690 at full speed


def layout():
    """Cut on 16 December 2026 from about 45,000 units to about 23,000 (S bend, climb, hammers and pushers out):
    a long race is decided early and spent alone. The fork's hammer lane holds the hammers now."""
    b = KitBuilder()
    r = b.rng
    # start: a 12 x 12 m pad, then the road narrows to 8 m
    b.piece("square", 1.5, 1.5)
    b.gate()
    b.piece("gentle", WIDE)
    b.piece("hump", WIDE)
    b.piece("slab800", WIDE)
    b.next_section()
    # spinner run
    b.piece("slab1600", WIDE)
    b.haz("spinner", 900, SpinRate=-82.0, HitX=7.2, Phase=0.0)
    b.piece("slab1600", WIDE)
    b.haz("spinner", 800, SpinRate=82.0, HitX=7.2, Phase=0.5)
    b.piece("slab800", WIDE)
    b.gate()
    b.next_section()
    # bumper field: 5 rows of 2 / 1 bumpers on a 8 x 20 m pad
    b.piece("square", 1.0, 2.5)
    for i in range(5):
        for lat in ((-190.0, 190.0) if i % 2 == 0 else (0.0,)):
            b.haz("bumper", 2000 - 300 - 400 * i, lat)
    b.piece("slab800")
    b.gate()
    b.next_section()
    b.fork()
    b.piece("square", 1.5, 0.75)
    b.gate()
    b.next_section()
    # finale: three pushers on a 12 m road, so places can still change at the end
    b.piece("square", 1.5, 2.5)
    for i, back in enumerate((1500, 1000, 500)):
        b.haz("pusher", back, Slide=410.0, Period=2.8, Phase=i / 3.0)
    # finish
    b.piece("square", 1.5, 1.0)
    b.gate(finish=True, width=1100.0)
    b.piece("square", 1.5, 1.2)
    fx, fy = b.fwd()
    b.cake = (b.x - fx * 500, b.y - fy * 500, b.z, b.yaw)
    return b


def build(name="Kit", palette="pink", seed=19):
    world = EL.get_editor_world().get_name()
    if world != "Race_%s" % name:
        raise RuntimeError("expected Race_%s open, the editor has %s" % (name, world))
    g.clear_level()
    b = layout()
    for mesh, loc, yaw, sc, label, sec, colour in b.pieces:
        # slot 0 of every track piece is the frosting top
        top = g.KIT("MI_Kit_%s" % (colour or COLOURS[sec % len(COLOURS)]))
        g.spawn_sm(g.KIT(mesh), loc, [top], label, "Race/Track", rot=(0, 0, yaw), scale=sc, collision="BlockAll")
    # a gentler jump than the default 700, so balls cannot clear hazards or cut across bends
    g.spawn_bp("%s/BP_CourseRules" % g.RACE, (-1100, 0, 2400), 0, "CourseRules", "Race", dict(JumpSpeed=450.0))
    g.populate(b, name, palette, seed)
    g.environment(b, name, palette, seed)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    return "%d pieces, %d gates, %d hazards" % (len(b.pieces), len(b.gates), len(b.hazards))
