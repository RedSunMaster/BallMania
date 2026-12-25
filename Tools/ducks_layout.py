"""Where everything in the Ducks in a Row bathroom stands. Plain Python: the Blender mock-up (Tools/blender/preview_ducks.py) and the map
script (Tools/ducks_build.py) both read it, so what was judged against the concept is what gets built.
Unreal centimetres and degrees, relative to the drain, z 0 = the water (add ArenaCentre and FloorZ). Run it to check itself."""
from math import atan2, cos, degrees, hypot, pi, sin

LENGTH, WIDTH, CORNER = 3200, 2000, 700      # the water; bathtub.py builds the same outline
SINK = 24                                    # the floor is this far under the water. A ball (radius 25) hangs 2 over its floor, so it floats 22 or 44% under. Anything solid stands on it
FLOOR, LEDGE = -850, 50                      # the bathroom floor, and the top of the ledge round it
WALL_X, WALL_Y = 4000, 3000
KIT, PROPS = "/Game/BallMania/Art/Stylised/Kit/", "/Game/BallMania/Art/Stylised/Props/"
# not made for this game: where each borrowed mesh lives
BORROWED = {"SM_Kitchen_Garden": KIT, "SM_Harbour_Sailboat": PROPS + "props_harbour/", "SM_Beach_Shell_A": PROPS + "props_beach/",
            "SM_Beach_Starfish": PROPS + "props_beach/", "SM_Bazaar_PlanterPalm": KIT, "SM_Bazaar_Planter": KIT}


def tub_line():
    """The inside of the tub at the water as (x, y, outward yaw), 60 points round."""
    out = []
    for k, (cx, cy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        x0, y0 = cx * (LENGTH / 2 - CORNER), cy * (WIDTH / 2 - CORNER)
        for i in range(9):
            a = pi / 2 * (k + i / 8)
            out.append((x0 + CORNER * cos(a), y0 + CORNER * sin(a), degrees(a)))
        a, steps = pi / 2 * (k + 1), (10, 4)[k % 2]
        side = (LENGTH, WIDTH)[k % 2] - 2 * CORNER
        for i in range(1, steps):
            out.append((x0 + CORNER * cos(a) - sin(a) * side * i / steps, y0 + CORNER * sin(a) + cos(a) * side * i / steps, degrees(a)))
    return out


def barrier(high=450, thick=50, foot=-50):
    """Boxes for the invisible walls: x, y, z of the middle, yaw, and full size (thick, long, high). Their inner faces lie on the tub's side.
    They start under the floor the balls roll on (-SINK)."""
    pts, out = tub_line(), []
    for (x0, y0, _), (x1, y1, _) in zip(pts, pts[1:] + pts[:1]):
        a = atan2(y1 - y0, x1 - x0) - pi / 2
        out.append(((x0 + x1) / 2 + cos(a) * thick / 2, (y0 + y1) / 2 + sin(a) * thick / 2, foot + high / 2, degrees(a), (thick, hypot(x1 - x0, y1 - y0) + 12, high)))
    return out


def inside(x, y, margin=0):
    """Is this point in the water, at least margin from the tub's side?"""
    dx, dy = max(0, abs(x) - (LENGTH / 2 - CORNER)), max(0, abs(y) - (WIDTH / 2 - CORNER))
    return abs(x) <= LENGTH / 2 - margin and abs(y) <= WIDTH / 2 - margin and hypot(dx, dy) <= CORNER - margin


def spawns():
    """12 markers round the drain, facing it, 92 above the floor under the water (the game stages a ball 65 below its marker)."""
    return [(700 * cos(pi * i / 6), 700 * sin(pi * i / 6), 92 - SINK, (30 * i + 180) % 360) for i in range(12)]


# solid in the tub: mesh, x, y, yaw, half length, half width. All clear of the first patch (600) and of the ducks behind every spawn.
OBSTACLES = [("SM_Bath_Soap", -1140, -430, 28, 125, 75), ("SM_Bath_Soap", 575, -575, -45, 125, 75), ("SM_Bath_Soap", -575, 575, -45, 125, 75),
             ("SM_Bath_Sponge", 1170, -420, 24, 150, 100), ("SM_Bath_Float", 1130, 440, 0, 150, 150)]
SAGE, ROSE = "BathBottleSage", "BathBottleRose"


def rows():
    """Every placed mesh but balls and ducks: dict(mesh, x, y, z, yaw, scale, over, group). over = slot name -> MI_Kit_ name."""
    out = []

    def put(group, mesh, x, y, z=0, yaw=0, scale=1, **over):
        out.append(dict(group=group, mesh=mesh, x=x, y=y, z=z, yaw=yaw, scale=scale, over=over))
    B = "SM_Bath_"
    put("Tub", B + "Tub", 0, 0)
    put("Tub", B + "Water", 0, 0)
    put("Tub", B + "Drain", 0, 0)
    put("Tub", B + "Plug", 0, 0, 2)
    for i in range(30):
        put("Tub", B + "Chain", 0, 0, 42 + 100 * i)
    for mesh, x, y, yaw, _, _ in OBSTACLES:
        put("Obstacles", mesh, x, y, -SINK, yaw)            # they float as deep as the balls, so a ball meets them where it always did
    # suds piled on the rim and down its outside: never on the water, so they can't hide a ball
    line = tub_line()
    for i, out_by, s in ((3, 125, 1.4), (4, 95, .7), (6, 80, .5), (14, 80, .6), (21, 125, 1.5), (23, 90, .7), (30, 85, .5), (35, 125, 1.35), (36, 100, .8), (45, 80, .5), (52, 125, 1.5), (54, 90, .65)):
        x, y, a = line[i]
        put("Suds", B + "Bubbles", round(x + out_by * cos(a * pi / 180)), round(y + out_by * sin(a * pi / 180)), 22, (i * 67) % 360, s)
    # the room
    put("Room", B + "Floor", 0, 0, FLOOR)
    P, W, N = B + "WallPlain", B + "Wall", B + "WallWindow"
    walls = [(WALL_X, y, 180, m) for y, m in ((-2000, P), (0, P), (2000, W))] + [(-WALL_X, y, 0, m) for y, m in ((-2000, P), (0, W), (2000, P))]
    walls += [(x, -WALL_Y, 90, m) for x, m in ((-3000, P), (-1000, N), (1000, N), (3000, P))]
    walls += [(x, WALL_Y, -90, m) for x, m in ((-3000, W), (-1000, P), (1000, P), (3000, P))]
    for x, y, yaw, mesh in walls:
        put("Room", mesh, x, y, FLOOR, yaw)
        put("Room", B + "WallTop", x, y, FLOOR + 2000, yaw)
        if not (abs(x) == WALL_X and abs(y) == 2000):
            put("Room", B + "Ledge", x, y, FLOOR, yaw)
    for x in (WALL_X, -WALL_X):                           # the end walls are 60 m long: their ledges fit between the side ones
        out[:] = [r for r in out if not (r["mesh"] == B + "Ledge" and r["x"] == x)]
        for y in (-1000, 1000):
            put("Room", B + "Ledge", x, y, FLOOR, 180 if x > 0 else 0)
    put("Room", "SM_Kitchen_Garden", 0, 0, FLOOR - 400)   # what the windows look out on
    # the tap end
    put("Dressing", B + "Taps", 3520, 40, LEDGE, 172, 2.2)
    put("Dressing", B + "Sponge", 3480, -1000, LEDGE, 78, 2.3, Sponge="BathDuck", Hole="BathSpongeHole")
    put("Dressing", B + "Bottle", 3560, -1560, LEDGE, 190, 1.25, Body=SAGE)
    put("Dressing", B + "Bottle", 3600, -2020, LEDGE, 172, 1.35, Body=ROSE, Band=SAGE)
    put("Dressing", B + "Bubbles", 3260, -1370, LEDGE, 40, 1.7)
    put("Dressing", B + "PumpBottle", 3480, 1010, LEDGE, 200, 1.35, Body=SAGE, Cap="ChinaBlue")
    put("Dressing", B + "PumpBottle", 3520, 1470, LEDGE, 165, 1.2, Body="BathMat", Label="BathTilePale", Cap="BathBottleRose")
    put("Dressing", B + "Bubbles", 3230, 730, LEDGE, 200, 1.3)
    put("Dressing", B + "Jar", 3420, 1900, LEDGE, 0, 1.5)
    # under the windows
    put("Dressing", B + "BrushCup", 0, -2560, LEDGE, 20, 1.2)
    put("Dressing", "SM_Harbour_Sailboat", 1050, -2520, LEDGE + 60, 160, .8)
    put("Dressing", "SM_Bazaar_PlanterPalm", 2250, -2560, LEDGE, 0, 1.5)
    put("Dressing", "SM_Bazaar_Planter", 2250, -2560, LEDGE, 0, 1.5)
    put("Dressing", B + "Towels", -1150, -2500, LEDGE, 80, 1.3)
    put("Dressing", B + "Jar", -1900, -2520, LEDGE, 0, 1.3, Salt="BathTileSage")
    # the far side
    put("Dressing", B + "Shelf", 1000, WALL_Y - 12, 780, -90, 1.2)
    put("Dressing", B + "Towels", 1500, 2500, LEDGE, -84, 1.4, Towel=ROSE, Rose="BathTowel")
    put("Dressing", "SM_Beach_Shell_A", 480, 2480, LEDGE, 130, 6)
    put("Dressing", "SM_Beach_Starfish", 60, 2350, LEDGE, 20, 5)
    put("Dressing", B + "Bottle", -900, 2560, LEDGE, -80, 1.2, Body="BathTowel", Band=SAGE)
    put("Dressing", B + "PumpBottle", -1350, 2500, LEDGE, -110, 1.15)
    put("Dressing", B + "Soap", -3400, 700, LEDGE, 70, 2.2, Soap="BathTilePale", Dark="BathTileSage")
    put("Dressing", B + "Towels", -3450, -700, LEDGE, 6, 1.4)
    # on the floor
    put("Dressing", B + "Mat", -350, 1570, FLOOR)
    put("Dressing", B + "Slipper", 760, 1700, FLOOR, 160)
    put("Dressing", B + "Slipper", 820, 1420, FLOOR, 172, (1, -1, 1))
    put("Dressing", B + "Mat", -2400, 0, FLOOR, 90, 1, Mat="BathTowel", Stripe="BathMat")
    return out


# light, as judged in the mock-up. to = the way the light travels.
LIGHTS = dict(
    sun=dict(to=(.35, .60, -.85), colour=(1.0, .88, .70), blender=2.7),
    sky=dict(colour=(.72, .82, .90), blender=.45))

if __name__ == "__main__":
    walls = barrier()
    assert len(walls) == len(tub_line()) == 60
    assert all(z - s[2] / 2 < -SINK and z + s[2] / 2 >= 400 for _, _, z, _, s in walls)
    assert 0 < SINK < 25 and {s[2] + SINK for s in spawns()} == {92} and all(r["z"] == -SINK for r in rows() if r["group"] == "Obstacles")
    for x, y, _, yaw in spawns():                         # the ball and three ducks behind it are in the water and clear of everything solid
        for back in range(0, 226, 25):
            r = 1 + back / 700
            assert inside(x * r, y * r, 25), (x, y, back)
            for mesh, ox, oy, oyaw, hx, hy in OBSTACLES:
                a = -oyaw * pi / 180
                u, v = (x * r - ox) * cos(a) - (y * r - oy) * sin(a), (x * r - ox) * sin(a) + (y * r - oy) * cos(a)
                gap = hypot(max(0, abs(u) - hx), max(0, abs(v) - hy))
                assert gap > 40, (mesh, ox, oy, "is", round(gap), "from the line behind", round(x), round(y))
    for mesh, x, y, yaw, hx, hy in OBSTACLES:
        a = yaw * pi / 180
        corners = [(x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a)) for u in (-hx, hx) for v in (-hy, hy)]
        side = 0
        while all(inside(*c, side + 5) for c in corners):
            side += 5
        near = min(hypot(*c) for c in corners)
        print("%-15s %3d to the side, %d from the drain" % (mesh, side, near))
        assert side >= 100 and near > 600
    print(len(rows()), "pieces,", len(walls), "wall boxes")
