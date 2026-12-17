"""Makes the ball pattern masks for customisation.

    python Tools/ball_patterns.py            (needs numpy and Pillow)

Each pattern is a black-and-white mask wrapped round the ball: black takes the player's primary colour, white their
secondary. Written to Imports/Textures/Patterns/T_Pattern_<NN>_<Name>.png as 1024 x 512 equirectangular maps, in the
same mapping M_Ball uses: u = atan2(y, x) / 2pi + 0.5, v = acos(z) / pi, with x, y, z the direction from the ball's
centre in the ball mesh's own space. Every pattern is worked out on the sphere itself (not drawn flat), so nothing
stretches at the poles. Edges are left slightly soft; the material sharpens them at any distance.

The order (NN) is the order in the customise menu and the index stored in a player's look. Add new patterns at the
end so saved looks keep their meaning. Import with Tools/customise_import.py.
"""
import os
import math
import numpy as np
from PIL import Image, ImageFilter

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


PATTERNS = [
    ("Classic", p_classic), ("Plain", p_plain), ("Stripes", p_stripes), ("Polka", p_polka), ("Beach", p_beach),
    ("Checker", p_checker), ("Zigzag", p_zigzag), ("Stars", p_stars), ("Swirl", p_swirl), ("Seam", p_seam),
    ("Spots", p_spots), ("Hearts", p_hearts),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for i, (name, fn) in enumerate(PATTERNS):
        mask = fn().astype(np.float32) * 255
        im = Image.fromarray(mask.astype(np.uint8), "L").resize((W, H), Image.BOX)
        im = im.filter(ImageFilter.GaussianBlur(1.2))       # a soft edge for the material to sharpen
        path = os.path.join(OUT, "T_Pattern_%02d_%s.png" % (i, name))
        im.save(path)
        print(path)


if __name__ == "__main__":
    main()
