"""Makes the ball pattern masks for customisation.

    python Tools/ball_patterns.py            (needs numpy and Pillow)
    python Tools/ball_patterns.py Maze Web       only those
    python Tools/ball_patterns.py --preview sheet.png    contact sheet of the saved PNGs

Each pattern is a black-and-white mask wrapped round the ball: black takes the player's primary colour, white their
secondary. Written to Imports/Textures/Patterns/T_Pattern_<NN>_<Name>.png as 1024 x 512 equirectangular maps, in the
same mapping M_Ball uses: u = atan2(y, x) / 2pi + 0.5, v = acos(z) / pi, with x, y, z the direction from the ball's
centre in the ball mesh's own space. Every pattern is worked out on the sphere itself (not drawn flat), so nothing
stretches at the poles. Edges are left slightly soft; the material sharpens them at any distance.

The order (NN) is the order in the customise menu and the index stored in a player's look. Add new patterns at the
end so saved looks keep their meaning. Import with Tools/customise_import.py.
"""
import os
import sys
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "Imports", "Textures", "Patterns")
W, H = 1024, 512
SS = 2                                   # supersampling before the downsample


def directions():
    w, h = W * SS, H * SS
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    lon = (u - 0.5) * 2 * np.pi
    colat = v * np.pi
    lon, colat = np.meshgrid(lon, colat)
    x = np.sin(colat) * np.cos(lon)
    y = np.sin(colat) * np.sin(lon)
    z = np.cos(colat)
    return x, y, z, lon, colat


X, Y, Z, LON, COLAT = directions()
LAT = np.pi / 2 - COLAT


def fib_points(n, seed=0.0):
    pts = []
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        zz = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - zz * zz)
        a = g * i + seed
        pts.append((r * math.cos(a), r * math.sin(a), zz))
    return pts


def tangent_coords(c, spin=0.0):
    """Gnomonic coordinates (angles, roughly) of every pixel round centre c; mask of the near side."""
    c = np.array(c, float)
    c /= np.linalg.norm(c)
    up = np.array([0, 0, 1.0]) if abs(c[2]) < 0.95 else np.array([1.0, 0, 0])
    e1 = np.cross(up, c)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(c, e1)
    ca, sa = math.cos(spin), math.sin(spin)
    e1, e2 = e1 * ca + e2 * sa, -e1 * sa + e2 * ca
    d = X * c[0] + Y * c[1] + Z * c[2]
    front = d > 0.05
    dd = np.where(front, d, 1.0)
    a = (X * e1[0] + Y * e1[1] + Z * e1[2]) / dd
    b = (X * e2[0] + Y * e2[1] + Z * e2[2]) / dd
    return a, b, front


def noise3(scale, seed):
    """Cheap smooth 3D noise: a few random sine waves."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(X)
    for _ in range(6):
        k = rng.normal(size=3)
        k /= np.linalg.norm(k)
        out += np.sin((X * k[0] + Y * k[1] + Z * k[2]) * scale + rng.uniform(0, 6.3))
    return out / 6


# ---------------------------------------------------------------- patterns (True = secondary colour)

def p_classic():
    return X * Y * Z < 0                                    # the original beach-ball octants


def p_plain():
    return np.zeros_like(X, bool)


def p_stripes():
    return (np.floor((Z + 1) * 3.5) % 2) == 1


def p_polka():
    m = np.zeros_like(X, bool)
    for c in fib_points(26, 0.4):
        m |= (X * c[0] + Y * c[1] + Z * c[2]) > math.cos(0.2)
    return m


def p_beach():
    wedge = (np.floor((LON + np.pi) / (np.pi / 3)) % 2) == 1
    caps = np.abs(Z) > 0.94
    return wedge | caps


def p_checker():
    return ((np.floor((LON + np.pi) / (np.pi / 4)) + np.floor(COLAT / (np.pi / 6))) % 2) == 1


def p_zigzag():
    tri = lambda t: 2 * np.abs(t - np.floor(t + 0.5))      # 0..1 triangle wave
    m = np.zeros_like(X, bool)
    for off in (-0.42, 0.0, 0.42):
        zz = LAT - off - 0.12 * (tri((LON + np.pi) / (2 * np.pi) * 10) - 0.5) * 2
        m |= np.abs(zz) < 0.07
    return m


def p_stars():
    m = np.zeros_like(X, bool)
    for i, c in enumerate(fib_points(14, 1.1)):
        a, b, front = tangent_coords(c, spin=i * 0.7)
        r = np.hypot(a, b)
        th = np.arctan2(b, a)
        star = 0.115 + 0.2 * np.clip(np.cos(5 * th) * 0.5 + 0.5, 0, 1) ** 2
        m |= front & (r < star)
    return m


def p_swirl():
    return np.sin(3 * LON + 9 * LAT) > 0                    # candy spiral


def p_seam():
    t = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    a, b = 0.65, 0.35
    curve = np.stack([a * np.cos(t) + b * np.cos(3 * t), a * np.sin(t) - b * np.sin(3 * t),
                      2 * math.sqrt(a * b) * np.sin(2 * t)], axis=1)
    curve /= np.linalg.norm(curve, axis=1, keepdims=True)
    best = np.full(X.shape, -1.0)
    for p in curve:
        best = np.maximum(best, X * p[0] + Y * p[1] + Z * p[2])
    return best > math.cos(0.11)


def p_spots():
    rng = np.random.default_rng(7)
    wob = noise3(7.0, 3) * 0.06
    m = np.zeros_like(X, bool)
    for c in fib_points(16, 2.0):
        c = np.array(c) + rng.normal(scale=0.18, size=3)
        c /= np.linalg.norm(c)
        r = rng.uniform(0.2, 0.34)
        ang = np.arccos(np.clip(X * c[0] + Y * c[1] + Z * c[2], -1, 1))
        m |= ang < r + wob
    return m


def p_hearts():
    m = np.zeros_like(X, bool)
    for i, c in enumerate(fib_points(16, 0.3)):
        a, b, front = tangent_coords(c)
        s = 0.21
        x, y = a / s, b / s + 0.25
        heart = (x * x + y * y - 1) ** 3 - x * x * y ** 3 < 0
        m |= front & heart
    return m


# ---- second set (24 December 2026). Shared pieces first.

def ico_points():
    """Icosahedron directions: 12 corners and 20 face centres."""
    g = (1 + math.sqrt(5)) / 2
    v = np.array([p for a in (-1, 1) for b in (-g, g) for p in ((0, a, b), (a, b, 0), (b, 0, a))], float)
    v /= np.linalg.norm(v[0])
    near = lambda i, j: v[i] @ v[j] > 0.4
    unit = lambda p: p / np.linalg.norm(p)
    r = range(12)
    faces = [unit(v[i] + v[j] + v[k]) for i in r for j in r for k in r if i < j < k and near(i, j) and near(j, k) and near(i, k)]
    return v, np.array(faces)


def cells(pts):
    """Nearest of pts for every pixel, and the angle from there to that cell's border."""
    pts = np.array(pts)
    best, own = np.full(X.shape, -2.0), np.zeros(X.shape, int)
    for i, p in enumerate(pts):
        d = X * p[0] + Y * p[1] + Z * p[2]
        own[d > best] = i
        best = np.maximum(best, d)
    edge = np.full(X.shape, 9.0)
    for i, p in enumerate(pts):
        gap = np.linalg.norm(pts - p, axis=1)
        gap[i] = 1
        d = (best - (X * p[0] + Y * p[1] + Z * p[2])) / gap[own]
        edge = np.where(own == i, edge, np.minimum(edge, d))
    return own, np.arcsin(np.clip(edge, 0, 1))


def cube_grid(n):
    """The ball cut into 6 faces of n x n nearly equal squares: a cell number, and the place inside the cell, 0..1."""
    return cube_cell(np.stack([X, Y, Z]), n)


def cube_cell(p, n):
    ax = np.argmax(np.abs(p), axis=0)
    pick = lambda k: np.take_along_axis(p, ((ax + k) % 3)[None], 0)[0]
    m = pick(0)
    s, t = (np.clip((np.arctan(pick(k) / np.abs(m)) / (np.pi / 2) + 0.5) * n, 0, n - 1e-9) for k in (1, 2))
    return ((ax * 2 + (m > 0)) * n + s.astype(int)) * n + t.astype(int), s % 1, t % 1


def cube_centre(cell, n, ds=0.5, dt=0.5):
    """Direction of the point (ds, dt) in a cube_grid cell; just outside 0..1 lands in the neighbour."""
    f, s, t = cell // (n * n), cell // n % n, cell % n
    ax, sign = f // 2, 1.0 if f % 2 else -1.0
    p = np.zeros(3)
    p[ax] = sign
    p[(ax + 1) % 3] = math.tan(((s + ds) / n - 0.5) * math.pi / 2)
    p[(ax + 2) % 3] = math.tan(((t + dt) / n - 0.5) * math.pi / 2)
    return p / np.linalg.norm(p)


def inside(a, b, poly):
    """Even-odd test of the points (a, b) against a polygon."""
    m = np.zeros(a.shape, bool)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if y0 != y1:
            m ^= ((b < y0) != (b < y1)) & (a < x0 + (b - y0) / (y1 - y0) * (x1 - x0))
    return m


def stamps(n, size, shape, seed=0.0, spin=2.4):
    """n copies of shape(a, b, i) spread over the ball, each turned a different way. The shape is about 1 in radius."""
    m = np.zeros_like(X, bool)
    for i, c in enumerate(fib_points(n, seed)):
        a, b, front = tangent_coords(c, spin=i * spin)
        front = front & (np.hypot(a, b) < size * 1.6)
        m[front] |= shape(a[front] / size, b[front] / size, i)
    return m


def oval(a, b, x, y, rx, ry, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    a, b = a - x, b - y
    return ((a * c + b * s) / rx) ** 2 + ((b * c - a * s) / ry) ** 2 < 1


def around(axis):
    """Latitude and longitude round any axis."""
    n = np.array(axis, float)
    n /= np.linalg.norm(n)
    e = np.cross(n, [0, 1.0, 0])
    e /= np.linalg.norm(e)
    f = np.cross(n, e)
    return (np.arcsin(np.clip(X * n[0] + Y * n[1] + Z * n[2], -1, 1)),
            np.arctan2(X * f[0] + Y * f[1] + Z * f[2], X * e[0] + Y * e[1] + Z * e[2]))


def p_football():
    v, f = ico_points()
    own, edge = cells(list(v * 0.94) + list(f))             # under 1 shrinks the 12 pentagons to make up for the seam round them
    return (own < 12) | (edge < 0.036)


def p_camo():
    n = 10
    cell, _, _ = cube_grid(n)
    c = np.array([cube_centre(k, n) for k in range(6 * n * n)])
    rng = np.random.default_rng(11)
    v = np.zeros(len(c))
    for _ in range(7):
        k = rng.normal(size=3)
        v += np.sin(c @ (k / np.linalg.norm(k)) * rng.uniform(4, 7.5) + rng.uniform(0, 6.3))
    v += rng.normal(scale=0.45, size=len(c))                # stray pixels at the edges
    return (v > np.quantile(v, 0.56))[cell]


def p_tiger():
    """Wedges reach in from both flanks to sharp points either side of a clear spine: up the front, over the top, down the back."""
    lat, az = np.degrees(LAT) - np.degrees(noise3(6, 31)) * 0.07, np.degrees(np.arctan2(np.abs(Y), X))
    across = np.degrees(np.arcsin(np.abs(Y)))
    m = np.zeros_like(X, bool)
    for side in (-1, 1):
        flank = Y * side > 0
        for back in (0, 1):
            a = 180 - az if back else az                    # 0 on the spine
            for i, at in enumerate((-46, -27, -8.5, 10, 28)):
                mid = at + 9.5 * back + side * (2 if i % 2 else -2)       # not quite a mirror image; front and back interlock
                off = np.abs(lat - mid - 13 * np.sin(np.radians(np.clip(a, 0, 90))) + 9)
                tip = 8 / math.cos(math.radians(mid - 7))
                fork = (i + back + (side > 0)) % 3 == 0
                end = 88 if fork else 91 + 6 * (i % 2)
                wide = 6.2 * np.clip((a - tip) / (54 - tip), 0, 1) ** 0.75 * np.clip((end - a) / (end - 56), 0, 1) ** 0.7
                if fork:                                    # a notch cut into the wide end
                    split = np.clip((a - 50) / (end - 50), 0, 1)
                    m |= flank & (off < np.maximum(wide, 6 * (split > 0) * (split < 1))) & (off >= 6 * split)
                else:
                    m |= flank & (off < wide)
        for at, end in ((-17, 31), (0, 38), (17, 31)):      # short straight pairs over the two ends, where the rows run out
            wedge = 5.2 * np.clip((across - 8) / 20, 0, 1) ** 0.8 * np.clip((end - across) / 9, 0, 1) ** 0.7
            m |= flank & (np.abs(np.degrees(np.arcsin(X)) - at - side * 2) < wedge) & (np.abs(Z) > 0.75)
    return m


def p_paws():
    def paw(a, b, i):
        m = oval(a, b, 0, -0.38, 0.56, 0.44)
        for x, y, t in ((-0.72, 0.12, 0.35), (-0.27, 0.56, 0.1), (0.27, 0.56, -0.1), (0.72, 0.12, -0.35)):
            m |= oval(a, b, x, y, 0.2, 0.29, t)
        return m
    return stamps(14, 0.42, paw, 0.7, 0.9)


def p_bolts():
    bolt = [(0.0, 1.0), (-0.72, -0.18), (-0.14, -0.18), (-0.38, -1.05), (0.74, 0.3), (0.16, 0.3), (0.62, 1.0)]
    return stamps(14, 0.48, lambda a, b, i: inside(a, b, bolt), 1.3, 0.5)


def p_melon():
    """Thin ragged rind stripes, all different, out to points before each pole; a stalk scar at the top only."""
    n = 8
    lat, ring = np.degrees(LAT), np.cos(LAT)
    rng = np.random.default_rng(6)
    m = (ring < 0.17) & (LAT > 0) & (ring > 0.075)
    for i in range(n):
        turn = (LON / (2 * np.pi) * n - i - rng.uniform(-0.1, 0.1) + n / 2) % n - n / 2
        x = np.degrees(turn * 2 * np.pi / n) * ring         # true distance from the stripe's middle, degrees
        top, low = rng.uniform(62, 74), -rng.uniform(62, 76)
        half = (7.6, 4.8, 6.6, 5.4)[i % 4]
        half = half * (np.clip((top - lat) / 45, 0, 1) * np.clip((lat - low) / 45, 0, 1)) ** 0.6
        def edge(rise):                                     # saw teeth, a different set on each side
            step, up = rng.uniform(13, 18), rng.uniform(0, 1)
            t = (lat / step + up + 0.12 * np.sin(np.radians(lat * 7) + i)) % 1
            return half * (0.5 + 1.0 * (t if rise else 1 - t))
        left, right = edge(False), edge(True)
        x = x + 2.8 * np.sin(np.radians(lat * 5) + i * 2)
        gap = 0.0
        if i in (1, 4, 6):                                  # splits in two toward one end
            gap = np.clip(((-lat if i == 4 else lat) - 6) / 34, 0, 1) * 6.5 * ring ** 0.5
        m |= (x < right + gap * 0.7) & (-x < left + gap * 0.7) & (np.abs(x) >= gap - 0.3 * half * (gap > 0)) & (half > 0.4)
    return m


def p_eight_ball():
    """The number disc of a pool ball on both poles and three times round the middle: beside the face, where it shows, and behind."""
    m = np.zeros_like(X, bool)
    for c in ((0.3, 0.91 ** 0.5, 0), (0.3, -0.91 ** 0.5, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
        a, b, front = tangent_coords(c)
        a, b = a / math.tan(math.radians(30)), b / math.tan(math.radians(30))
        eight = oval(a, b, 0, 0.29, 0.34, 0.33) | oval(a, b, 0, -0.27, 0.41, 0.39)
        eight &= ~(oval(a, b, 0, 0.29, 0.145, 0.135) | oval(a, b, 0, -0.27, 0.19, 0.17))
        m |= front & (np.hypot(a, b) < 1) & ~eight
    return m


def p_scales():
    m = np.zeros_like(X, bool)
    h, r = np.pi / 9, 0.42
    for k in range(10):                                     # bottom row first, each row laid over the one below
        lat = -np.pi / 2 + k * h
        n = max(int(round(2 * np.pi * math.cos(lat) / 0.6)), 1)
        for j in range(n):
            a = (j + 0.5 * (k % 2)) / n * 2 * np.pi
            c = (math.cos(lat) * math.cos(a), math.cos(lat) * math.sin(a), math.sin(lat))
            ang = np.arccos(np.clip(X * c[0] + Y * c[1] + Z * c[2], -1, 1))
            m = np.where(ang < r, ang > r - 0.1, m)
    return m


def p_maze():
    n, w = 4, 0.17
    cell, s, t = cube_grid(n)
    side = {(0, 0): (-0.02, 0.5), (0, 1): (1.02, 0.5), (1, 0): (0.5, -0.02), (1, 1): (0.5, 1.02)}
    step = lambda c, k: int(cube_cell(cube_centre(c, n, *side[k])[:, None], n)[0][0])
    rng = np.random.default_rng(5)
    seen, path, links = {0}, [0], set()
    while path:                                             # one route to every cell, right round the ball
        nxt = [(k, step(path[-1], k)) for k in side]
        nxt = [q for q in nxt if q[1] not in seen]
        if not nxt:
            path.pop()
            continue
        _, c = nxt[rng.integers(len(nxt))]
        links.add(frozenset((path[-1], c)))
        seen.add(c)
        path.append(c)
    s0, s1, t0, t1 = s < w, s > 1 - w, t < w, t > 1 - w
    m = (s0 | s1) & (t0 | t1)
    for k, near in (((0, 0), s0), ((0, 1), s1), ((1, 0), t0), ((1, 1), t1)):
        wall = np.array([frozenset((c, step(c, k))) not in links for c in range(6 * n * n)])
        m |= near & wall[cell]
    return m


def p_web():
    n = 9
    lat, lon = around((0.75, 0.5, 0.43))
    r = np.pi / 2 - np.abs(lat)                             # a web on each side, meeting halfway
    f = np.abs((lon / (2 * np.pi) * n) % 1 - 0.5)           # 0.5 on a spoke, 0 between two
    m = (0.5 - f) * 2 * np.pi / n * np.sin(r) < 0.045
    sag = 1 - 0.2 * np.cos(np.pi * f)
    for ring in (0.36, 0.76, 1.18, 1.6):
        m |= np.abs(r - ring * sag) < 0.045
    return m


INVADERS = [                             # nothing thinner than two pixels, or it turns to crumbs on a small ball
    ["..##..##..",
     "..##..##..",
     ".########.",
     "##########",
     "##..##..##",
     "##..##..##",
     "##########",
     ".########.",
     ".###..###.",
     "####..####",
     "####..####"],
    ["...####...",
     ".########.",
     "##########",
     "##########",
     "##..##..##",
     "##..##..##",
     "##########",
     "##########",
     "##..##..##",
     "##..##..##"],
]


def p_invaders():
    """Two staggered rows, all upright, as in the arcade."""
    m = np.zeros_like(X, bool)
    for row, lat in enumerate((26, -26)):
        rows = np.array([[c == "#" for c in r] for r in INVADERS[row]])
        for k in range(4):
            lon = math.radians(k * 90 + 45 * row)
            la = math.radians(lat)
            a, b, front = tangent_coords((math.cos(la) * math.cos(lon), math.cos(la) * math.sin(lon), math.sin(la)))
            x, y = np.floor(a / 0.091 + 5).astype(int), np.floor(len(rows) / 2 - b / 0.091).astype(int)
            ok = front & (x >= 0) & (x < 10) & (y >= 0) & (y < len(rows))
            m |= ok & rows[np.clip(y, 0, len(rows) - 1), np.clip(x, 0, 9)]
    return m


def p_racer():
    lat, lon = around((0.3, 0.35, 0.89))
    s = 0.21
    check = (np.floor(lat / s + 1.5) + np.floor((lon / (2 * np.pi) + 0.5) * 30)) % 2 == 1
    a = np.abs(lat)
    return np.where(a < 1.5 * s, check, (a > 0.42) & (a < 0.55)) | (a > 1.28)


def p_googly():
    def eye(a, b, i):
        big = (1.0, 0.72, 0.86)[i % 3]
        t = i * 2.1
        x, y = 0.3 * big * math.cos(t), 0.3 * big * math.sin(t)
        return oval(a, b, 0, 0, big, big) & ~oval(a, b, x, y, big * 0.52, big * 0.52) \
            | oval(a, b, x + big * 0.18, y + big * 0.18, big * 0.17, big * 0.17)
    return stamps(17, 0.42, eye, 0.5)


def p_flames():
    lon = LON + 0.22 * np.sin(4 * LAT + 1) + 0.1 * np.sin(2 * LON)
    def tongues(n, base, amp, shift):
        t = lon / (2 * np.pi) * n + shift
        tall = np.array([1.0, 0.55, 0.85, 0.6])[np.round(t).astype(int) % 4 if n % 4 == 0 else np.round(t).astype(int) % 2]
        return base + amp * tall * (1 - np.abs(np.sin(np.pi * t))) ** 1.6
    outer, inner = tongues(8, -0.1, 1.35, 0), tongues(8, -0.8, 1.05, 0)
    return (LAT < outer) & (LAT > inner)


def p_sprinkles():
    rng = np.random.default_rng(4)
    turn = rng.uniform(0, np.pi, 60)
    def rod(a, b, i):
        c, s = math.cos(turn[i]), math.sin(turn[i])
        u, v = a * c + b * s, b * c - a * s
        return np.hypot(np.maximum(np.abs(u) - 0.62, 0), v) < 0.38
    return stamps(46, 0.23, rod, 0.8, 0)


def p_skulls():
    def skull(a, b, i):
        m = oval(a, b, 0, 0.18, 0.82, 0.74) | ((np.abs(a) < 0.46) & (b < 0) & (b > -0.86))
        m &= ~(oval(a, b, -0.34, 0.1, 0.24, 0.27) | oval(a, b, 0.34, 0.1, 0.24, 0.27))
        m &= ~inside(a, b, [(0, -0.12), (-0.13, -0.36), (0.13, -0.36)])
        return m & ~((np.abs(np.abs(a) - 0.16) < 0.055) & (b < -0.56))
    return stamps(14, 0.4, skull, 0.6, 0.45)


PATTERNS = [
    ("Classic", p_classic), ("Plain", p_plain), ("Stripes", p_stripes), ("Polka", p_polka), ("Beach", p_beach),
    ("Checker", p_checker), ("Zigzag", p_zigzag), ("Stars", p_stars), ("Swirl", p_swirl), ("Seam", p_seam),
    ("Spots", p_spots), ("Hearts", p_hearts),
    ("Googly", p_googly), ("Flames", p_flames), ("Paws", p_paws), ("Football", p_football), ("Bolts", p_bolts),
    ("Melon", p_melon), ("Web", p_web), ("Tiger", p_tiger), ("Invaders", p_invaders), ("Maze", p_maze),
    ("Sprinkles", p_sprinkles), ("EightBall", p_eight_ball), ("Skulls", p_skulls), ("Scales", p_scales), ("Racer", p_racer),
    ("Camo", p_camo),
]
FIRST_NEW = 12
# menu names of the second set, in order
NAMES = ["GOOGLY EYES", "FLAMES", "PAW PRINTS", "FOOTBALL", "LIGHTNING", "WATERMELON", "SPIDER WEB", "TIGER", "INVADERS",
         "MAZE", "SPRINKLES", "8-BALL", "SKULLS", "FISH SCALES", "RACER", "CAMO"]


def pattern_path(i):
    return os.path.join(OUT, "T_Pattern_%02d_%s.png" % (i, PATTERNS[i][0]))


def main(only=()):
    os.makedirs(OUT, exist_ok=True)
    for i, (name, fn) in enumerate(PATTERNS):
        if only and name not in only:
            continue
        mask = fn().astype(np.float32) * 255
        im = Image.fromarray(mask.astype(np.uint8), "L").resize((W, H), Image.BOX)
        if i >= FIRST_NEW:                                  # blur across the wrap too (the first set stays as released)
            im = Image.fromarray(np.pad(np.asarray(im), ((0, 0), (8, 8)), "wrap"))
        im = im.filter(ImageFilter.GaussianBlur(1.2))       # a soft edge for the material to sharpen
        if i >= FIRST_NEW:
            im = im.crop((8, 0, W + 8, H))
        im.save(pattern_path(i))
        print(pattern_path(i))


def ball(mask, main_col, trim, yaw, pitch, size):
    """One shaded ball seen from yaw, pitch (degrees), 3 x 3 samples a pixel."""
    n = size * 3
    g = (np.arange(n) + 0.5) / n * 2.1 - 1.05
    a, b = np.meshgrid(g, -g)
    rr = a * a + b * b
    c = np.sqrt(np.clip(1 - rr, 0, 1))
    p, q = math.radians(yaw), math.radians(pitch)
    fwd = np.array([math.cos(q) * math.cos(p), math.cos(q) * math.sin(p), math.sin(q)])
    right = np.array([-math.sin(p), math.cos(p), 0])
    d = c[..., None] * fwd + a[..., None] * right + b[..., None] * np.cross(fwd, right)
    x = (np.arctan2(d[..., 1], d[..., 0]) / (2 * np.pi) + 0.5) * W - 0.5
    y = np.clip(np.arccos(np.clip(d[..., 2], -1, 1)) / np.pi * H - 0.5, 0, H - 1.001)
    x0, y0 = np.floor(x).astype(int), y.astype(int)
    fx, fy = x - x0, y - y0
    at = lambda i, j: mask[y0 + j, (x0 + i) % W]
    s = (at(0, 0) * (1 - fx) + at(1, 0) * fx) * (1 - fy) + (at(0, 1) * (1 - fx) + at(1, 1) * fx) * fy
    light = a * -0.4 + b * 0.65 + c * 0.65
    shade = np.where(light > 0.15, 1.0, 0.78) * (0.9 + 0.1 * np.clip(light, 0, 1))
    col = np.where((s > 127)[..., None], trim, main_col) * shade[..., None]
    col = np.where((rr < 1)[..., None], col, (236, 232, 222))
    return col.reshape(size, 3, size, 3, 3).mean((1, 3))


def preview(path):
    """Contact sheet from the saved PNGs: two sides in blue/cream, two in red/lemon, and each at 40 px. Prints trim share."""
    looks = (((38, 104, 214), (255, 240, 210)), ((214, 48, 44), (255, 226, 92)))
    big, cw, ch, cols = 128, 4 * 130 + 52, 154, 3
    rows = -(-len(PATTERNS) // cols)
    sheet = Image.new("RGB", (cols * cw, rows * ch), (236, 232, 222))
    draw = ImageDraw.Draw(sheet)
    area = np.sin((np.arange(H) + 0.5) / H * np.pi)
    for i, (name, _) in enumerate(PATTERNS):
        mask = np.asarray(Image.open(pattern_path(i))).astype(float)
        x, y = i % cols * cw, i // cols * ch
        share = ((mask > 127).mean(1) * area).sum() / area.sum() * 100
        draw.text((x + 6, y + 4), "%02d %s  trim %d%%" % (i, name.upper(), round(share)), (40, 30, 60))
        for k, (m, t) in enumerate(looks):
            for j, (yaw, pitch) in enumerate(((25, 18), (205, 40))):
                im = ball(mask, m, t, yaw, pitch, big)
                sheet.paste(Image.fromarray(im.astype(np.uint8)), (x + (k * 2 + j) * 130, y + 20))
            im = ball(mask, m, t, 25, 18, 40)
            sheet.paste(Image.fromarray(im.astype(np.uint8)), (x + 4 * 130 + 4, y + 36 + k * 52))
        print("%02d %-10s %4.1f%%" % (i, name, share))
    sheet.save(path)


if __name__ == "__main__":
    if "--preview" in sys.argv:
        preview(sys.argv[sys.argv.index("--preview") + 1])
    else:
        main(sys.argv[1:])
