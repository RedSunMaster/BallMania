"""Where the sewing box's props stand. Used by button_it_build.py. Unreal units and axes: cm, degrees, relative to the court centre.
Row: label, mesh, (x, y, z), (pitch, yaw, roll), scale, {slot: material}, folder, casts shadow, arena tag.
Arena tag: 'NoExtension' = only with the small court, 'Extension' = only with the nine-player court, '' = always.
Run it to check overlaps, both cameras, shadows and heights."""
import math

def polar(r, a, z=0.):
    return (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)

E = "SM_SewEnv_"
S = "SM_Sewing_"
WOOD = "SewEnvWoodLight"
SUN_YAW = 296              # where the light comes from; the window faces it
RIM = {"NoExtension": 1800, "Extension": 2400}
CLEAR = 240                # tall props start this far beyond the rim's inner face: the camera can look over by 200
WALL = 3890

ROWS = []
SOLID = []                 # (label, arena tag, x, y, radius, height) for the checks
def add(label, mesh, pos, rot=(0, 0, 0), scale=1., mats=None, folder="Props", shadow=True, tag=""):
    ROWS.append((label, mesh, pos, rot, scale, mats or {}, folder, shadow, tag))
def solid(label, tag, x, y, r, h):
    SOLID.append((label, tag, x, y, r, h))

add("BoxFloor", E+"BoxFloor", (0, 0, 0), folder="Shell", shadow=False)
add("Room", E+"Room", (0, 0, 0), (0, SUN_YAW, 0), folder="Shell", shadow=False)
add("Lid", E+"Lid", polar(4010, 104, 1240), (0, 104, 0), folder="Shell", shadow=False)

class Set:
    """Props for one court size. `gap` is the clear distance from the tall-prop line to the prop's near side."""
    def __init__(self, tag):
        self.tag, self.rim, self.line, self.n = tag, RIM[tag], RIM[tag]+CLEAR, "S_" if tag == "NoExtension" else "L_"
    def put(self, label, mesh, pos, rot, s, mats=None):
        add(self.n+label, mesh, pos, rot, s, mats, "Small court" if self.n == "S_" else "Large court", True, self.tag)
    def reel(self, label, gap, a, s, thread):
        p = polar(self.line+gap+120*s, a); self.put(label, S+"Spool", p, (0, a, 0), s, {"Wood": WOOD, "Thread": thread})
        solid(self.n+label, self.tag, p[0], p[1], 120*s, 300*s)
    def lying(self, label, gap, a, s, thread, turn=0):
        """On its side, along the rim."""
        c = polar(self.line+gap+120*s, a, 120*s); d = a+90+turn     # the reel's axis runs along d, starting half a length back
        p = (c[0]-150*s*math.cos(math.radians(d)), c[1]-150*s*math.sin(math.radians(d)), c[2])
        self.put(label, S+"Spool", p, (90, d+180, 0), s, {"Wood": WOOD, "Thread": thread})
        for k in range(-2, 3): solid(self.n+label, self.tag, c[0]+60*s*k*math.cos(math.radians(d)), c[1]+60*s*k*math.sin(math.radians(d)), 120*s, 240*s)
    def round(self, label, mesh, gap, a, s, r, h, yaw=0, mats=None):
        p = polar(self.line+gap+r*s, a); self.put(label, mesh, p, (0, yaw, 0), s, mats); solid(self.n+label, self.tag, p[0], p[1], r*s, h*s)
        return p
    def tomato(self, gap, a, s):
        o = self.round("Tomato", S+"Pincushion", gap, a, s, 400, 560)
        for i, (lean, head) in enumerate(((-18, "ChinaBlue"), (12, "SewEnvTape"), (-8, "SewEnvFabricCream"), (17, "ChinaBlue"), (24, "SewEnvTape"))):
            q = polar(175*s, 72*i); self.put("Pin%d" % i, S+"Pin", (o[0]+q[0], o[1]+q[1], 276*s), (lean, 72*i, 0), s, {"Head": head, "Steel": "SewEnvSteel"})
    def lean_rim(self, label, a, s):
        """A wooden button leaning on the outside of the rim, its top just under the rim's."""
        R, t = 200*s, 50*s
        tilt = max(k for k in range(20, 80) if 2*R*math.sin(math.radians(k))+t*math.cos(math.radians(k)) <= 292)
        c, h = R*math.cos(math.radians(tilt)), R*math.sin(math.radians(tilt))
        r = self.rim+56+c; self.put(label, E+"BigButton", polar(r, a, h), (-tilt, a, 0), s)
        p = polar(r, a); solid(self.n+label, self.tag, p[0], p[1], R*.86, 292)
    def lean_reel(self, label, a, s, tilt, gap):
        """A wooden button facing the court, leaning on whatever stands `gap` behind the line."""
        R = 200*s; c, h = R*math.cos(math.radians(tilt)), R*math.sin(math.radians(tilt)); sink = 50*s*math.sin(math.radians(tilt))
        self.put(label, E+"BigButton", polar(self.line+gap-c-4, a, h), (tilt, a, 0), s)
        p = polar(self.line+gap-c-sink, a); solid(self.n+label+"*", self.tag, p[0], p[1], c+sink, 2*h)
    def stack(self, label, gap, a, s, n):
        """Wooden buttons in a lopsided pile."""
        for i in range(n):
            p = polar(self.line+gap+200*s, a, 50*s*i); q = polar((0, 26, 14, 30, 18, 24)[i]*s, 140*i)
            self.put("%s%d" % (label, i), E+"BigButton", (p[0]+q[0], p[1]+q[1], p[2]), (0, 31*i, 0), s*(1, .94, 1, .88, .95, .8)[i])
        p = polar(self.line+gap+200*s, a); solid(self.n+label, self.tag, p[0], p[1], 215*s, 50*s*n)
    def flat(self, label, r, a, s):
        self.put(label, E+"BigButton", polar(r, a, 1), (0, 3*a, 0), s); p = polar(r, a); solid(self.n+label, self.tag, p[0], p[1], 200*s, 50*s)
    def strip(self, label, mesh, r, a, yaw, s, x0, x1, rad, h):
        p = polar(r, a); self.put(label, mesh, p, (0, yaw, 0), s)
        for k in range(17):
            t = (x0+(x1-x0)*k/16)*s
            solid(self.n+label, self.tag, p[0]+t*math.cos(math.radians(yaw)), p[1]+t*math.sin(math.radians(yaw)), rad*s, h(x0+(x1-x0)*k/16)*s)

coil = lambda x: 450 if x < 240 else 45

def crowd(tag):
    """The same landmarks round either court; the small one also gets a back row. Yaw 190 to 290 stays low (results camera)."""
    c = Set(tag); small = c.n == "S_"
    # left of the concept's view: a wall of reels
    c.reel("Blue", 25, 6 if small else 10, 2.45, "ChinaBlue")
    c.reel("Gold", 60, 25 if small else 25, 2.8, "SewEnvTape")
    c.lying("Sky", 15, 44 if small else 41, 1.75, "SewEnvThreadSky", 6)
    c.reel("Teal", 312, 62 if small else 56, 2.7, "SewEnvFabricTeal")
    c.lean_reel("OnTeal", 62 if small else 56, 1.1, 62, 306)
    # back right: pincushion, tin, thimble, plum reel
    c.tomato(20, 98 if small else 92, 1.25)
    c.round("Tin", E+"ButtonTin", 15, 121 if small else 111, 1.6, 218, 313, 20)
    c.round("Thimble", S+"Thimble", 25, 139 if small else 126, 1.85, 180, 400, 0, {"Silver": "SewEnvBrass", "Dimple": "SewEnvWood"})
    c.reel("Plum", 45, 157 if small else 143, 2.45, "SewEnvFabricPlum")
    c.stack("Pile", 10, 176 if small else 156, 1.15, 5)
    # beside the window: tape and two reels, thinner so the light still gets in
    c.strip("Tape", E+"TapeCoil", c.line+230, 315 if small else 322, 47 if small else 52, 1.35, -240, 690, 95, coil)
    c.reel("Mint", 40, 347 if small else 352, 2.0, "Mint")
    # wooden buttons against the outside of the rim, in uneven pairs
    for i, (a, s) in enumerate(((17, 1.0), (75, 1.2), (85.5, .85), (110 if small else 118.5, .9), (189, 1.25), (200, .95), (238, 1.2), (272, 1.0), (285, 1.3), (333, .95))):
        c.lean_rim("Lean%d" % i, a if small or i not in (0, 3) else a+(1.5 if i else 0), s)
    if small:
        c.reel("BackRed", 830, 14, 2.1, "CandyRed"); c.reel("BackCream", 900, 36, 2.3, "SewEnvFabricCream")
        c.lying("BackRose", 960, 80, 1.7, "SewEnvFabricRose", -12)
        c.round("Stack", E+"FabricStack", 830, 128, 1.45, 330, 542, 128); c.reel("BackSun", 940, 151, 2.3, "SewEnvTape")
        c.strip("Rolls", E+"FabricRolls", 3260, 183, 8, 1.4, -120, 120, 330, lambda x: 408)
        c.reel("BackRed2", 1000, 338, 2.2, "CandyRed"); c.reel("BackPlum", 1080, 354, 1.7, "SewEnvFabricPlum")
        c.strip("Needle", E+"Needle", 2830, 215, 300, 1.35, -690, 450, 60, lambda x: 60)
        for i, (r, a, s) in enumerate(((2560, 196, .9), (3380, 226, 1.3), (3500, 243, 1.), (3420, 286, 1.2), (2900, 297, 1.1), (3420, 304, 1.4))): c.flat("Flat%d" % i, r, a, s)
    else:
        c.strip("Rolls", E+"FabricRolls", 3270, 172, 262, 1.2, -60, 60, 350, lambda x: 408)
        c.strip("Needle", E+"Needle", 3080, 214, 300, 1.2, -690, 450, 60, lambda x: 60)
        for i, (r, a, s) in enumerate(((3560, 206, 1.1), (3500, 228, 1.3), (3560, 284, 1.2), (3330, 300, 1.4), (3480, 75, 1.2), (3630, 2, 1.))): c.flat("Flat%d" % i, r, a, s)

crowd("NoExtension")
crowd("Extension")

def segment(p, q, n=26):
    return [tuple(a+(b-a)*k/n for a, b in zip(p, q)) for k in range(n+1)]

def check():
    bad = {}
    note = lambda k, v: bad.setdefault(k, set()).add(v)
    for tag, rim in RIM.items():
        items = [s for s in SOLID if s[1] in (tag, "")]
        for sg in (-1, 1):
            o = polar(3190, 260)
            for k in range(25):
                t = -480+60*k; w = math.radians(350+sg*19.5)
                items.append(("Scissors", tag, o[0]+t*math.cos(w), o[1]+t*math.sin(w), 45, 60))
        for i, (n, _, x, y, r, h) in enumerate(items):
            d = math.hypot(x, y)
            if d+r > WALL: note("into the wall", (n, round(d+r-WALL)))
            if h > 1150: note("too tall for the intro", n)
            if h > 292 and d-r < rim+CLEAR-1: note("tall and too near the rim", (n, round(rim+CLEAR-d+r)))
            if d-r < rim+50 and "Lean" not in n: note("inside the rim", n)
            for m, _, p, q, t, _h in items[i+1:]:
                a, b = n.split("*")[0], m.split("*")[0]
                if a != b and not {a[2:], b[2:]} == {"Teal", "OnTeal"} and math.hypot(x-p, y-q) < r+t-4: note("overlap", (a, b, round(r+t-math.hypot(x-p, y-q))))
            reach = h/math.tan(math.radians(52))          # shadow tip on the cloth, along the light
            sx, sy = x+reach*math.cos(math.radians(116)), y+reach*math.sin(math.radians(116))
            if math.hypot(sx, sy) < rim-450 and math.hypot(sx, sy) < d: note("shadow far into the court", (n, round(math.hypot(sx, sy))))
        tall = [s for s in items if s[5] > 40]
        def hits(cam, ball, why):
            pts = segment(ball, cam, 50)
            if any(z < 312 and rim-20 < math.hypot(px, py) < rim+60 for px, py, z in pts): return      # the rim itself is already in the way
            for n, _, x, y, r, h in tall:
                if any(z < h+12 and math.hypot(px-x, py-y) < r+12 for px, py, z in pts if math.hypot(px, py) > rim+40): note(why, n)
        # play camera: 660 arm, stopped by the rim
        for r in range(rim-900, rim-20, 60):
            for dyaw in range(-90, 91, 10):
                for pitch in range(10, 81, 5):
                    c, s = 660*math.cos(math.radians(pitch)), 660*math.sin(math.radians(pitch)); wa = math.radians(dyaw)
                    ex, ey = r+c*math.cos(wa), c*math.sin(wa)
                    if any(z < 300 and rim < math.hypot(px, py) < rim+50 for px, py, z in segment((r, 0, 27), (ex, ey, 27+s), 60)): continue
                    if math.hypot(ex, ey) < rim: continue
                    for a in range(0, 360, 4):
                        w = math.radians(a); C, D = math.cos(w), math.sin(w)
                        px, py = ex*C-ey*D, ex*D+ey*C
                        for n, _, x, y, R, h in tall:
                            if 27+s < h+12 and math.hypot(px-x, py-y) < R+12: note("in front of the play camera", n)
        # results camera, from AimWinner: 800 to 230 away over 3 s, turning from yaw 200 at 35 a second
        for r in range(0, rim-20, 150):
            for a in range(0, 360, 8):
                b = polar(r, a, 27)
                for k in range(13):
                    t = k/4; dist = 800-190*t; w = math.radians(200+35*t)
                    cam = (b[0]+dist*math.cos(w), b[1]+dist*math.sin(w), 7+.38*dist)
                    if math.hypot(cam[0], cam[1]) > rim+40: hits(cam, b, "in front of the results camera")
    return bad

if __name__ == "__main__":
    for k, v in check().items(): print(k, sorted(v, key=str))
    print("checked", len(ROWS), "rows;", {t: sum(r[8] == t for r in ROWS) for t in ("NoExtension", "Extension", "")})
