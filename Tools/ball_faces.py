"""Draws the ball faces for customisation: one sheet of six expressions a face, and its menu icon.

    python Tools/ball_faces.py [--only KITTY,ROBOT] [--sheets]      (needs numpy and Pillow; --sheets also draws the previews)

Writes Imports/Textures/Faces/T_Face_<NN>_<Name>.png (1536 x 1024 RGBA, 3 x 2 cells of 512: neutral, blink, boost, ouch,
happy, dizzy) and Imports/UI/Faces/T_Face_<Name>_Icon.png (256). In a cell u = 0.5 + azimuth / 100 and
v = 0.5 - elevation / 100, in degrees on the ball, +X forward and +Y the viewer's right.

Faces are drawn in DEGREES on a plane wrapped round the ball from its front (azimuthal equidistant), where a circle stays
round to within a few per cent, then bent into the cell. Eyes belong at (+-20, 10) and the mouth at (0, -20). Every shape is
a signed distance (negative inside), so they combine with np.maximum (both) and np.minimum (either). A cream sticker
edge is laid under everything at the end, which is what lets dark ink read on a black ball.

FACES is the menu order, and a saved look stores its index (0 is NO FACE): only ever add at the end.
"""
import os, sys, math
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT, ICONS = os.path.join(ROOT, "Imports", "Textures", "Faces"), os.path.join(ROOT, "Imports", "UI", "Faces")
SHEETS = os.path.join(ROOT, "Saved", "Customise2", "sheets")
CELL, N, SPAN = 512, 1024, 100.0                    # cell pixels, drawing plane pixels, degrees across either
PX = SPAN / N
_a = (np.arange(N) + 0.5) * PX - SPAN / 2
X, Y = np.meshgrid(_a.astype(np.float32), -_a.astype(np.float32))
NEUTRAL, BLINK, BOOST, OUCH, HAPPY, DIZZY = range(6)
EXPRESSIONS = ("NEUTRAL", "BLINK", "BOOST", "OUCH", "HAPPY", "DIZZY")

rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
INK, CREAM, WHITE, SHADE = rgb("2b1a3d"), rgb("fff4dc"), rgb("ffffff"), rgb("d3d6ee")
MOUTH, TONGUE, TONGUE2, BLUSH = rgb("8c1c40"), rgb("ff7088"), rgb("d94a68"), rgb("ff8ba3")
GOLD, AMBER, ORANGE, RED = rgb("ffd23c"), rgb("f5a51e"), rgb("ff7a22"), rgb("e8283c")
LIME, TEAL, CYAN, WATER = rgb("c6ec4e"), rgb("22b5b0"), rgb("4df0ff"), rgb("7fd4ff")
LILAC, PLUM, BROWN, SCREEN = rgb("a892e6"), rgb("7a4bb5"), rgb("a5673a"), rgb("172a52")


# ---------------------------------------------------------------- shapes: signed distances in degrees

def win(x0, y0, x1, y1, fn, pad=5):
    """Works out fn only near its box: everywhere else is simply far outside."""
    d = np.full_like(X, 99)
    i = lambda v: int(np.clip((v + SPAN / 2) / PX, 0, N))
    s = np.s_[i(-y1 - pad):i(-y0 + pad), i(x0 - pad):i(x1 + pad)]
    d[s] = fn(X[s], Y[s])
    return d


def oval(x, y, rx, ry=None, rot=0):
    ry, c, s = ry or rx, math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def f(X, Y):
        a, b = (X - x) * c + (Y - y) * s, (Y - y) * c - (X - x) * s
        k = np.hypot(a / rx, b / ry)
        return k * (k - 1) / np.maximum(np.hypot(a / rx ** 2, b / ry ** 2), 1e-4)
    m = max(rx, ry)
    return win(x - m, y - m, x + m, y + m, f)


def box(x, y, hw, hh, r=1.0, rot=0):
    c, s, m = math.cos(math.radians(rot)), math.sin(math.radians(rot)), math.hypot(hw, hh)

    def f(X, Y):
        a, b = np.abs((X - x) * c + (Y - y) * s) - hw + r, np.abs((Y - y) * c - (X - x) * s) - hh + r
        return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    return win(x - m, y - m, x + m, y + m, f)


def poly(pts, r=0.0):
    """Closed polygon with its corners rounded outward by r."""
    p = np.array(pts, np.float32)

    def f(X, Y):
        d, sign = np.full_like(X, 1e9), np.ones_like(X)
        for (ax, ay), (bx, by) in zip(p, np.roll(p, 1, 0)):
            ex, ey, wx, wy = bx - ax, by - ay, X - ax, Y - ay
            t = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-6), 0, 1)
            d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            c1, c2, c3 = Y >= ay, Y < by, ex * wy > ey * wx
            sign = np.where((c1 & c2 & c3) | ~(c1 | c2 | c3), -sign, sign)
        return sign * np.sqrt(d) - r
    return win(*(p.min(0) - r), *(p.max(0) + r), f)


def spline(pts, closed=False, n=8):
    """Catmull-Rom points through pts."""
    p = np.array(pts, float)
    p = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [p[-2]]


def blob(*pts, r=0.0):
    return poly(spline(pts, True), r)


def path(pts, w):
    """A round-ended stroke w wide through straight points."""
    p = np.array(pts, np.float32)

    def f(X, Y):
        d = np.full_like(X, 1e9)
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            ex, ey, wx, wy = bx - ax, by - ay, X - ax, Y - ay
            t = np.clip((wx * ex + wy * ey) / max(ex * ex + ey * ey, 1e-6), 0, 1)
            d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        return np.sqrt(d) - w / 2
    return win(*(p.min(0) - w), *(p.max(0) + w), f)


def curve(w, *pts):
    return path(spline(pts), w)


def arc(x, y, hw, h, w):
    """A bow hw either side of x: h above 0 is a happy arch, below 0 a smile."""
    return path([(x + hw * math.sin(t), y + h * (math.cos(t) - 0.5)) for t in np.linspace(-1.45, 1.45, 17)], w)


def spiral(x, y, r, w, turns=2.2, way=1, start=0.0):
    t = np.linspace(0.04, 1, 40)
    return path([(x + r * k * math.cos(way * k * turns * 6.283 + start), y + r * k * math.sin(way * k * turns * 6.283 + start))
                 for k in t], w)


def cross(x, y, r, w):
    return np.minimum(path([(x - r, y - r), (x + r, y + r)], w), path([(x - r, y + r), (x + r, y - r)], w))


def star(x, y, r, inner=0.5, rot=0, n=5, soft=1.2):
    return poly([(x + q * math.sin(a), y + q * math.cos(a)) for i in range(2 * n)
                 for q, a in [((r if i % 2 == 0 else r * inner) - soft, math.pi * i / n + math.radians(rot))]], soft)


def heart(x, y, r):
    return poly([(x + r * math.sin(a) ** 3, y + r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 2) / 16)
                 for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 0.4)


def jaw(x, y, w, h, sag=0.0, r=1.5):
    """An open mouth: a lip w either side that dips by sag, over a bowl h deep (h below 0 opens upward, a wail)."""
    lip = [(x + k * w, y - sag * (1 - k * k)) for k in np.linspace(-1, 1, 9)]
    return poly(lip + [(x + w * math.cos(t), y - h * math.sin(t) ** 0.8) for t in np.linspace(0, math.pi, 41)[1:-1]], r)


def drop(x, y, r, rot=0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    pts = [(0, 2.3)] + [(math.cos(t), math.sin(t)) for t in np.linspace(0.45, -math.pi - 0.45, 15)]
    return poly([(x + r * (a * c - b * s), y + r * (a * s + b * c)) for a, b in pts], 0.4)


def zigzag(x0, x1, y, h, n, sag=0.0):
    """Points up and down between x0 and x1; sag bends the row into a smile."""
    return [(x0 + (x1 - x0) * i / n, y + (h if i % 2 else -h) - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]


def below(y, slope=0.0, x=0.0):
    return (Y - y - slope * (X - x)) / math.hypot(1, slope)


def above(y, slope=0.0, x=0.0):
    return -below(y, slope, x)


both = lambda *d: np.maximum.reduce(d)
either = lambda *d: np.minimum.reduce(d)


# ---------------------------------------------------------------- the pen

class Pen:
    """Paints distances in order; `edge` is how wide the cream sticker edge is."""

    def __init__(self, edge=2.2):
        self.rgb, self.edge = np.zeros((N, N, 3), np.float32), edge
        self.a, self.solid = np.zeros((2, N, N), np.float32)

    def fill(self, d, col, clip=None, edge=True):
        k = np.clip(0.5 - (d if clip is None else np.maximum(d, clip)) / PX, 0, 1)
        self.rgb = self.rgb * (1 - k[..., None]) + np.asarray(col, np.float32) * k[..., None]
        self.a = self.a + k - self.a * k
        if edge:
            self.solid = np.maximum(self.solid, k)

    def ink(self, d, col, w=1.9, clip=None):
        """A filled shape with an ink outline w wide outside it."""
        self.fill(d - w, INK, clip)
        self.fill(d, col, clip)

    def line(self, w, *pts, col=INK, clip=None):
        self.fill(curve(w, *pts), col, clip)

    def cell(self):
        """The finished cell: sticker edge underneath, bent on to the ball, straight alpha, clear pixels cream."""
        k = np.clip(0.5 + self.edge / PX - reach(self.solid > 0.5, int(self.edge / PX) + 2), 0, 1) * (1 - self.a)
        pre = np.dstack([self.rgb + CREAM * k[..., None], self.a + k])
        az, el = np.meshgrid(*[np.radians((np.arange(CELL * 2) + 0.5) / (CELL * 2) * SPAN - SPAN / 2) * s for s in (1, -1)])
        r, th = np.arccos(np.clip(np.cos(el) * np.cos(az), -1, 1)), np.arctan2(np.sin(el), np.cos(el) * np.sin(az))
        big = sample(pre, np.degrees(r) * np.cos(th) / SPAN + 0.5, 0.5 - np.degrees(r) * np.sin(th) / SPAN)
        return bleed(big.reshape(CELL, 2, CELL, 2, 4).mean((1, 3)))


def reach(m, R):
    """Distance in pixels to the nearest set pixel, right up to R."""
    g = np.where(m, 0.0, 1e6).astype(np.float32)
    for rows in (range(1, N), range(N - 2, -1, -1)):
        for y in rows:
            g[y] = np.minimum(g[y], g[y - rows.step] + 1)
    g, d = g * g, np.full_like(g, 1e9)
    for k in range(-R, R + 1):
        a, b = np.s_[:, max(0, k):N + min(0, k)], np.s_[:, max(0, -k):N + min(0, -k)]
        d[a] = np.minimum(d[a], g[b] + k * k)
    return np.sqrt(d)


def sample(im, u, v):
    """Bilinear lookup, u and v 0 to 1."""
    h, w = im.shape[:2]
    x, y = np.clip(u * w - 0.5, 0, w - 1.001), np.clip(v * h - 0.5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[..., None], (y - j)[..., None]
    return (im[j, i] * (1 - fx) + im[j, i + 1] * fx) * (1 - fy) + (im[j + 1, i] * (1 - fx) + im[j + 1, i + 1] * fx) * fy


def bleed(pre):
    """Premultiplied to straight alpha. Clear pixels are the edge's cream, so mips never darken a sticker edge."""
    a = pre[..., 3:]
    return np.dstack([np.where(a > 0.004, pre[..., :3] / np.maximum(a, 1e-5), CREAM), a])


# ---------------------------------------------------------------- pieces several faces share

SIDES = (-1, 1)                                         # the viewer's left, then right


def say(c, d, tongue=None):
    """An open mouth, dark inside, with an optional tongue oval."""
    c.ink(d, MOUTH, 2.2)
    if tongue:
        c.fill(oval(*tongue), TONGUE, d)


def grit(c, d, xs, y):
    """Clenched teeth: a white shape with one line across and a gap at each x."""
    c.ink(d, WHITE, 2.2)
    for x in xs:
        c.fill(box(x, y, 0.6, 30, 0.1), INK, d)
    c.fill(box(0, y, 60, 0.6, 0.1), INK, d)


def blush(c, x=34, y=-7, rx=6.5, ry=4.2):
    for s in SIDES:
        c.fill(oval(s * x, y, rx, ry), BLUSH, edge=False)


def tear(c, x, y, r=2.6, rot=0):
    c.ink(drop(x, y, r, rot), WATER, 1.3)
    c.fill(oval(x - r * 0.3, y - r * 0.1, r * 0.28), WHITE)


def squeeze(c, x, y, w, h, s, t=3.8):
    """An eye screwed shut: > on the left, < on the right."""
    c.fill(path([(x + s * w, y + h), (x - s * w, y), (x + s * w, y - h)], t), INK)


# ---------------------------------------------------------------- the faces

def chipper(c, e):
    """Old-cartoon ink eyes and a grin."""
    c.edge = 2.8
    blush(c)
    for s in SIDES:
        x = s * 19
        if e in (NEUTRAL, BOOST):
            c.fill(oval(x, 10, 9.3, 13.4), INK, below(14, s * 0.45, x) if e == BOOST else None)
            c.fill(oval(x - 2.6, 13 - 5 * (e == BOOST), 3.4, 4), WHITE)
            c.fill(oval(x + 2.8, 4, 1.7), WHITE)
            if e == BOOST:
                c.line(4.6, (x - s * 11, 11.5), (x, 17.5), (x + s * 11, 21.5))
        elif e == BLINK:
            c.fill(arc(x, 8.5, 9.5, -5, 3.8), INK)
        elif e == OUCH:
            squeeze(c, x, 10, 7, 7.5, s, 4.4)
        elif e == HAPPY:
            c.fill(arc(x, 9, 9.5, 14, 4.6), INK)
        else:
            c.fill(spiral(x, 10, 11.5, 3.5, 1.7, s), INK)
    if e == NEUTRAL:
        say(c, jaw(0, -12, 13, 13, 2.5), (0, -25, 8, 6))
    elif e == BLINK:
        c.fill(arc(0, -15, 12, -8, 3.6), INK)
    elif e == BOOST:
        grit(c, jaw(0, -13, 15, 10, 1), (-8, 0, 8), -18)
    elif e == OUCH:
        say(c, jaw(0, -28, 11, -13), (0, -29, 7, 4.5))
        tear(c, 35, 16, 2.8, -30)
    elif e == HAPPY:
        d = jaw(0, -8, 19, 22, 3)
        say(c, d, (0, -29, 12, 9))
        c.fill(both(d, above(-14.5)), WHITE)
    else:
        c.line(3.6, (-15, -19), (-9, -15), (-3, -20), (3, -16), (9, -21), (15, -17))


def starry(c, e):
    """Huge glistening anime eyes over a tiny mouth: hearts, stars and tears."""
    blush(c, 34, -8, 7, 4.5)
    for s in SIDES:
        x = s * 19.5
        for k in (-2.4, 0.6):
            c.fill(path([(s * 34 + k, -9.6), (s * 34 + k + 1.8, -6.4)], 1.2), TONGUE2, edge=False)
        if e in (NEUTRAL, OUCH, DIZZY):
            d = oval(x, 10, 11.5, 13.5)
            c.fill(d, INK)
            if e == DIZZY:
                c.fill(d + 2.2, rgb("ffd9f3"))
                c.fill(spiral(x, 10, 9.6, 2.9, 1.9, 1, s), rgb("e0469b"), d + 2)
                continue
            c.fill(d + 2.2, PLUM)
            c.fill(oval(x, 13, 9, 10), INK, d + 2.2)
            c.fill(oval(x, 1.5, 7, 4.5), rgb("ff86d0"), d + 2.2)
            c.fill(oval(x - 3.6, 15, 4.6, 5.2), WHITE)
            c.fill(oval(x + 4, 6.5, 2.5), WHITE)
            if e == NEUTRAL:
                for k in (0, 1):
                    c.line(2.6, (x + s * (8 + k * 2), 18 - 5 * k), (x + s * (13.5 + k), 21.5 - 6 * k))
            else:
                c.fill(both(d + 2.2, below(3 + 1.2 * np.sin(X * 0.9))), WATER)
                c.line(2.8, (x + s * 11, 21), (x, 27.5), (x - s * 8, 29.5))
                tear(c, x + s * 11, -5, 3)
        elif e == BLINK:
            c.fill(arc(x, 7, 11, -7, 3.6), INK)
            for k in (-1, 0, 1):
                c.line(2.6, (x + k * 6.5, 3.4 + abs(k) * 1.5), (x + k * 9, -2.2 + abs(k) * 2.4))
        elif e == BOOST:
            d = star(x, 9.5, 14.5, 0.52, s * 8)
            c.ink(d, GOLD, 2.2)
            c.fill(d, rgb("fff0a0"), above(10, 0.3, x))
        else:
            c.ink(heart(x, 9.5, 13), rgb("ff4f7d"), 2.2)
            c.fill(oval(x - 5, 14, 2.8, 3.6, -30), WHITE)
    if e == NEUTRAL:
        c.line(3, (-7, -15), (-3.8, -18.4), (0, -15.2), (3.8, -18.4), (7, -15))
    elif e == BLINK:
        c.fill(arc(0, -15.5, 5, -4, 3), INK)
    elif e == BOOST:
        say(c, poly([(-9, -14), (9, -14), (0, -27)], 2.4), (0, -25, 5, 4))
    elif e == OUCH:
        c.line(3, (-8, -21), (-4, -17), (0, -20), (4, -17), (8, -21))
    elif e == HAPPY:
        say(c, jaw(0, -13, 9, 13, 1), (0, -25, 6, 5))
    else:
        say(c, oval(0, -20, 4.6, 5.8))


def kitty(c, e):
    """Slit pupils, whiskers and a cat's mouth."""
    c.edge = 2.0
    lift = {BOOST: 6, HAPPY: 4, DIZZY: -9}.get(e, 0)
    for s in SIDES:
        x = s * 20
        for k in (0, 1, 2):
            y0, y1, tip = -8 - 4 * k, -4 - 7 * k + lift, 42 - k - 2.5 * (e == DIZZY)
            bend = (3 if k % 2 else -3) if e == OUCH else 1.4
            c.line(2.1, (s * 27, y0), (s * 35, (y0 + y1) / 2 + bend), (s * tip, y1))
        eye = blob((x - s * 11, 6), (x - s * 4, 17), (x + s * 5, 21), (x + s * 13, 20.5), (x + s * 11, 8), (x + s * 3, -1), (x - s * 6, 0))
        if e in (NEUTRAL, BOOST):
            lid = below(15.5 if e == BOOST else 99, s * 0.5, x)
            c.ink(eye, LIME, 2.2, lid)
            c.fill(both(eye, below(5), lid), rgb("8fd23c"))
            c.fill(oval(x, 9.5, 2 if e == BOOST else 4.6, 10), INK, both(eye, lid))
            if e == BOOST:
                c.line(4, (x - s * 12, 8), (x, 15.5), (x + s * 13, 22))
            else:
                c.fill(oval(x - 2.6, 14.5, 2.7), WHITE)
        elif e == BLINK:
            c.line(3.8, (x - s * 11, 9), (x - s * 2, 3.5), (x + s * 7, 6.5), (x + s * 13, 14))
        elif e == OUCH:
            c.ink(oval(x, 11, 13), LIME, 2.2)
            c.fill(oval(x, 11, 1.8, 6.5), INK)
        elif e == HAPPY:
            c.fill(path([(x - s * 11, 4), (x + s, 15.5), (x + s * 12, 6)], 4.4), INK)
        else:
            c.ink(eye, LIME, 2.2)
            c.fill(spiral(x, 9.5, 9.5, 3, 1.5, -s), INK, eye)
    if e == BOOST:
        d = jaw(0, -13, 14, 13, -2)
        say(c, d, (0, -27, 7, 5))
        for s in SIDES:
            c.fill(poly([(s * 5.5, -9), (s * 12.5, -11), (s * 9.5, -20)], 0.4), WHITE, d)
    elif e == OUCH:
        d = oval(0, -23, 9, 9)
        say(c, d, (0, -31, 7, 4.5))
        for s in SIDES:
            c.fill(poly([(s * 2.5, -13), (s * 7.5, -13), (s * 5, -20.5)], 0.4), WHITE, d)
    elif e == HAPPY:
        d = either(jaw(0, -14, 13, 17, -1), oval(-7, -14.5, 7.4, 4.6), oval(7, -14.5, 7.4, 4.6))
        say(c, d, (0, -29, 8, 6.5))
        c.fill(poly([(5, -9), (11, -9), (8, -19.5)], 0.4), WHITE, d)
    else:
        if e == DIZZY:
            c.ink(blob((-2, -16), (7, -16), (7.5, -26), (3, -29), (-1.5, -26)), TONGUE, 2)
            c.line(1.4, (3, -18), (3, -23), col=TONGUE2)
        for s in SIDES:
            c.line(3.2, (0, -13), (s * 2, -17.5), (s * 6.5, -19), (s * 11.5, -14.5))
    c.ink(poly([(-3.4, -7), (3.4, -7), (0, -11)], 1.6), rgb("ff8fae"), 1.7)


def puppy(c, e):
    """A brown eye patch, a big wet nose and a tongue that tells you everything."""
    c.fill(blob((9, 21), (20, 28.5), (32, 25), (36, 12), (32, -2), (20, -6), (10, 1)), BROWN)
    for s in SIDES:
        x = s * 20
        if e == NEUTRAL:
            c.fill(oval(x, 9.5, 10), INK)
            c.fill(oval(x - 3.2, 13.2, 3.7), WHITE)
            c.fill(oval(x + 3.4, 5.4, 1.9), WHITE)
            c.line(4, (x - s * 5, 24), (x + s * 3, 24.8))
        elif e == BLINK:
            c.fill(arc(x, 8, 9.5, -5, 4), INK)
            c.line(4, (x - s * 5, 22), (x + s * 3, 22.8))
        elif e == BOOST:
            c.ink(oval(x, 10, 11.5, 12.5), WHITE, 2.1)
            c.fill(oval(x - s * 3.4, 9, 6.6, 7.4), INK)
            c.fill(oval(x - s * 3.4 - 2, 12, 2.4), WHITE)
            c.line(4, (x - s * 8, 25), (x + s * 5, 28.5))
        elif e == OUCH:
            d = oval(x, 7.5, 11, 10.5)
            c.ink(d, WHITE, 2.1)
            c.fill(oval(x, 5.5, 8.4), INK, d)
            c.fill(oval(x - 3, 9.4, 3), WHITE)
            c.fill(oval(x + 2.6, 2.2, 2.1), WHITE)
            c.line(4.4, (x + s * 11, 17.5), (x + s * 2, 23), (x - s * 7, 28))
            tear(c, x + s * 10, -7, 2.6)
        elif e == HAPPY:
            c.fill(arc(x, 8, 10, 14, 4.8), INK)
        else:
            c.fill(cross(x, 10, 7, 4.6), INK)
    if e == BOOST:                                      # the tongue streams off in the wind
        say(c, jaw(0, -13, 15, 13, 1))
        c.ink(blob((2, -17), (12, -16), (22, -13), (31, -17), (38, -13), (39, -20), (31, -25), (22, -21), (12, -25), (3, -24)), TONGUE, 1.9)
        c.line(1.5, (8, -20), (17, -18), (26, -20.5), (34, -18.5), col=TONGUE2)
    elif e == HAPPY:
        say(c, jaw(0, -12, 17, 15, 1))
        c.ink(blob((-8, -19), (0, -17), (8, -19), (9, -30), (0, -35), (-9, -30)), TONGUE, 1.9)
        c.line(1.6, (0, -20), (0, -29), col=TONGUE2)
    elif e == OUCH:
        c.line(3.6, (-12, -26), (-6, -20), (0, -21.5), (6, -20), (12, -26))
    else:
        if e != BLINK:
            n, k = (-35, 9) if e == DIZZY else (-29.5, 0)
            c.ink(blob((k - 5, -19), (k + 5, -19), (k + 5.8, n + 4), (k, n), (k - 5.8, n + 4)), TONGUE, 1.9)
            c.line(1.6, (k, -20), (k, n + 6), col=TONGUE2)
        for s in SIDES:
            c.line(3.4, (0, -11), (s * 2.5, -17.5), (s * 8, -19.5), (s * 15, -14))
    c.fill(blob((-9, -4), (0, -2), (9, -4), (6.5, -11), (0, -14), (-6.5, -11)), INK)
    c.fill(oval(-3, -5.8, 3.2, 1.7, 8), WHITE)


def goofball(c, e):
    """Stick-on googly eyes that don't match, and buck teeth."""
    at = ((-22, 14, 14.5), (19, 7, 11.5)) if e == OUCH else ((-19, 11, 15.5), (17.5, 8, 11.5))
    look = {NEUTRAL: ((5, -5.5), (-1, 4.6)), BOOST: ((-8.5, 1), (5, 0.6)), HAPPY: ((3, 7.6), (-3, 5)), DIZZY: ((-6, -6), (4.8, 1))}
    for i, (x, y, r) in enumerate(at):
        d = oval(x, y, r)
        c.ink(d, WHITE, 2.2)
        c.fill(both(d, -oval(x - 1.5, y + 2, r)), SHADE)
        if e == BLINK:
            c.fill(d, rgb("ff9d5c"))
            c.fill(both(d, -oval(x - 1, y + 2, r)), rgb("e87a3c"))
            c.fill(arc(x, y - 2, r * 0.95, -3, 3.2), INK, d - 1)
        elif e == OUCH:
            c.fill(oval(x + 1, y, 2.9), INK)
        else:
            dx, dy = look[e][i]
            if e == DIZZY:                              # each pupil leaves its track as it rolls round
                c.fill(np.abs(oval(x, y, r * 0.55)) - 0.9, rgb("a9a6cf"))
            c.fill(oval(x + dx, y + dy, r * 0.47), INK)
            c.fill(oval(x + dx - r * 0.16, y + dy + r * 0.17, r * 0.13), WHITE)
    if e in (NEUTRAL, BLINK):
        c.line(3.4, (-17, -15), (-8, -18.5), (4, -18.5), (15, -13.5))
        for s in SIDES:
            c.ink(box(-3 + s * 3.4, -22, 2.7, 3.6, 1), WHITE, 1.6)
    elif e == BOOST:                                    # cheeks flapping
        d = blob((-26, -13), (-12, -11), (0, -14), (12, -11), (26, -13), (28, -21), (18, -25), (0, -23), (-18, -25), (-28, -21))
        say(c, d, (0, -25, 16, 3.5))
        c.fill(both(d, box(0, -13, 7, 5.2, 1)), WHITE)
        c.fill(box(0, -13, 0.7, 5.2, 0.1), INK, d)
    elif e == OUCH:
        d = oval(1, -21, 8.5, 9)
        say(c, d, (1, -29, 6, 4.5))
        c.fill(box(1, -13, 4.6, 4, 1), WHITE, d)
    elif e == HAPPY:
        d = jaw(0, -10, 21, 21, 2)
        say(c, d, (2, -30, 12, 8))
        for s in SIDES:
            c.ink(box(s * 4.3, -14, 3.4, 5.4, 1.2), WHITE, 1.4, d)
    else:
        c.ink(blob((5, -18), (14, -16), (17, -27), (12, -32), (6, -28)), TONGUE, 1.9)
        c.line(1.5, (10, -19), (11.5, -26), col=TONGUE2)
        c.fill(path(zigzag(-18, 18, -17.5, 2.4, 6), 3.4), INK)


def froggy(c, e):
    """Bulging lids, sideways pupils and a mouth as wide as the pond."""
    skin, dark = rgb("6cc644"), rgb("3f9436")
    for s in SIDES:
        x, y = s * 21, 15.5
        d, bulge = oval(x, y, 11.5), oval(x, y + 0.5, 14.8)
        c.ink(bulge, skin, 2)
        c.fill(both(bulge, -oval(x, y + 3, 14.6)), dark)
        if e in (NEUTRAL, BOOST, DIZZY):
            c.ink(d, GOLD, 1.6)
            c.fill(both(d, below(y - 3)), AMBER)
            c.fill(oval(x, y, 8.4, 2.2 if e == BOOST else 4.6, s * 55 + 15 if e == DIZZY else 0), INK, d)
            c.fill(oval(x - 3.6, y + 4.6, 2.2), WHITE)
            if e == BOOST:
                c.fill(both(d - 1.9, above(y + 3.5, s * 0.42, x)), skin)
                c.fill(both(d - 1.6, np.abs(below(y + 3.5, s * 0.42, x)) - 1.5), INK)
        elif e == BLINK:
            c.fill(arc(x, y - 1, 12, -7, 3.6), INK)
        elif e == OUCH:
            squeeze(c, x, y, 7, 6.5, s, 4.2)
        else:
            c.fill(arc(x, y, 9.5, 13, 4.8), INK)
        c.fill(oval(s * 4, -4, 1.7, 1.3), INK)
    if e in (NEUTRAL, BLINK):
        c.line(3.8, (-37, -9), (-31, -13), (-16, -17), (0, -18.5), (16, -17), (31, -13), (37, -9))
    elif e == BOOST:                                    # lunch
        c.ink(jaw(0, -10, 24, 13, 1), MOUTH, 2.2)
        c.ink(either(curve(7, (-4, -17), (3, -24), (14, -28), (24, -24), (30, -17)), oval(31, -15, 5.4)), TONGUE, 1.8)
        c.line(1.5, (3, -23), (14, -27), (23, -23.5), col=TONGUE2)
        for s in SIDES:
            c.ink(oval(32.5 + s * 4.2, -6.6, 3.8, 2.6, -s * 35), WHITE, 1.1)
        c.fill(oval(32.5, -10.5, 3.6), INK)
        c.fill(oval(31.2, -10, 0.9), WHITE), c.fill(oval(33.8, -10, 0.9), WHITE)
    elif e == OUCH:
        for s in SIDES:
            c.ink(oval(s * 25, -16, 9.5, 8.5), rgb("b4e680"), 2)
            c.fill(arc(s * 25, -13, 5, 4, 1.6), dark)
        c.line(4, (-15, -18), (-8, -15), (0, -18.5), (8, -15), (15, -18))
    elif e == HAPPY:
        say(c, jaw(0, -7, 33, 25, 4), (0, -31, 20, 9))
        c.line(1.7, (0, -24), (0, -31), col=TONGUE2)
    else:
        c.line(3.8, (-30, -15), (-18, -12), (-6, -17), (8, -13), (20, -17), (31, -12))
        c.ink(blob((-17, -15), (-7, -17), (-7, -28), (-12, -33), (-17.5, -28)), TONGUE, 1.9)
        c.line(1.5, (-12, -18), (-12.5, -27), col=TONGUE2)


def snoozy(c, e):
    """Lavender eyelids that weigh a ton."""
    crease, bubble = rgb("8570c8"), rgb("c8ecff")

    def eye(x, open_, r=11.5, pupil=5.6, look=-1.5):
        d = oval(x, 9.5, r)
        c.ink(d, WHITE, 2.2)
        c.fill(oval(x, 9.5 + look, pupil), INK, d)
        c.fill(oval(x - 1.8, 9.5 + look + 2, pupil * 0.32), WHITE, d)
        c.fill(both(d, above(9.5 + open_)), LILAC)
        c.fill(both(d, above(9.5 + r * 0.62)), crease)
        c.fill(both(d - 1.8, np.abs(Y - 9.5 - open_) - 1.4), INK)

    if e == NEUTRAL:
        for s in SIDES:
            eye(s * 19.5, 1.2, look=-4)
            c.fill(arc(s * 19.5, -5.5, 8, -3, 1.9), crease)
        c.fill(arc(0, -18, 6, -3, 3.2), INK)
    elif e == BLINK:
        for s in SIDES:
            x, d = s * 19.5, oval(s * 19.5, 9, 11.5, 10)
            c.ink(d, LILAC, 2.2)
            c.fill(both(d, above(14)), crease)
            c.fill(arc(x, 5, 10.5, -5, 3.2), INK, d - 1.5)
        c.line(3.4, (-14, -18), (-8, -20.5), (-2, -18.5))
        c.ink(oval(8, -18.5, 9.5), bubble, 1.8)         # a snooze bubble
        c.fill(oval(4.6, -14.6, 2.6), WHITE)
        c.fill(arc(9, -22, 5, -4, 1.6), WHITE)
    elif e == BOOST:                                    # one eye makes it
        eye(-19.5, 8.5, 13, 5, 0)
        eye(19.5, -2, look=-5)
        c.line(3.4, (-29, 27), (-20, 30), (-11, 28))
        grit(c, box(0, -19, 11, 5, 3), (-5.5, 0, 5.5), -19)
        tear(c, 36, 19, 2.4, -30)
    elif e == OUCH:
        for s in SIDES:
            x = s * 19.5
            c.ink(oval(x, 9, 12, 10), LILAC, 2.2)
            squeeze(c, x, 9, 6, 5, s, 3.4)
            tear(c, x + s * 12.5, -4, 2.4)
        say(c, jaw(0, -30, 13, -16), (0, -30, 8, 5))
    elif e == HAPPY:                                    # finally awake
        for s in SIDES:
            eye(s * 19.5, 9, 12.5, 8, -0.5)
            c.fill(oval(s * 19.5 + 3, 5.5, 1.7), WHITE)
        blush(c, 34, -7, 5.5, 3.8)
        say(c, jaw(0, -13, 14, 14, 2), (0, -26, 9, 6))
    else:
        for s in SIDES:
            x, d, k = s * 19.5, oval(s * 19.5, 9.5, 11.5), 0.25 * s
            c.ink(d, WHITE, 2.2)
            c.fill(spiral(x, 7.5, 9.5, 3, 1.6, s), INK, d)
            c.fill(both(d, above(13.5, k, x)), LILAC)
            c.fill(both(d - 1.8, np.abs(below(13.5, k, x)) - 1.4), INK)
        c.line(3.4, (-10, -17), (-3, -20), (4, -18), (11, -21))
        c.ink(blob((5, -20), (10, -20), (10.5, -29), (7.5, -32), (5, -29)), bubble, 1.5)


def smug(c, e):
    """Half-moon eyes, one eyebrow and all the confidence in the world."""
    c.edge = 2.4
    iris = rgb("2f9e7a")

    def eye(x, cut, look=6, r=11.5, slope=0.0):
        d = both(oval(x, 9, r + 0.8, r), below(9 + cut, slope, x))
        c.ink(d, WHITE, 2.1)
        c.fill(oval(x + look, 7.5, 5.6), iris, d)
        c.fill(oval(x + look, 7.5, 3), INK, d)
        c.fill(path([(x - r - 2, 9 + cut - slope * (r + 2)), (x + r + 2, 9 + cut + slope * (r + 2))], 4.4), INK)

    if e in (NEUTRAL, BLINK):
        if e == NEUTRAL:
            eye(-20, 2.5)
            eye(20, 4)
        for s in SIDES if e == BLINK else ():
            c.fill(path([(s * 20 - 12, 9), (s * 20 + 12, 9)], 4.4), INK)
            c.line(2.4, (s * 27, 8), (s * 31, 4.4))
        up = 3 * (e == NEUTRAL)
        c.line(4.4, (-31, 17), (-20, 19), (-10, 16.5))
        c.line(4.4, (10, 20 + up), (20, 26 + up), (31, 23 + up))
        c.line(3.8, (-11, -20), (0, -21), (10, -18), (17, -11))
        c.line(2.8, (14.5, -9), (19.5, -11.5))
    elif e == BOOST:
        eye(-20, 0, 4, slope=-0.28)
        eye(20, 0, 4, slope=0.28)
        grit(c, blob((-16, -18), (0, -17), (12, -13), (22, -8), (20, -20), (8, -28), (-8, -27)), (-7, 1, 9), -21)
        c.ink(star(28, -7, 7, 0.3, 0, 4, 0.5), WHITE, 1.3)
    elif e == OUCH:                                     # composure gone
        for s in SIDES:
            c.ink(oval(s * 20, 9, 11.5, 12.5), WHITE, 2.1)
            c.fill(oval(s * 20, 9, 3), INK)
            c.line(4.4, (s * 11, 27.5), (s * 20, 29), (s * 30, 24))
        c.line(3.6, (-12, -20), (-7, -17), (-2, -21), (3, -17), (8, -21), (12, -18))
        tear(c, 36, 12, 2.8)
        tear(c, -35, -3, 2.3)
    elif e == HAPPY:                                    # wink
        eye(-20, 5, 2)
        c.line(4.4, (-31, 24), (-20, 28.5), (-10, 25))
        c.fill(path([(31, 15.5), (11, 9), (30, 4)], 4.4), INK)
        d = blob((-14, -14), (0, -15), (13, -11), (21, -6), (20, -19), (8, -29), (-7, -26))
        say(c, d, (6, -28, 9, 6))
        c.fill(both(d, above(-15.5, 0.25)), WHITE)
        c.ink(star(33.5, 21, 5.4, 0.3, 0, 4, 0.5), GOLD, 1.3)
    else:
        for s in SIDES:
            x = s * 20
            d = both(oval(x, 9, 12.3, 11.5), below(14, -0.22, x))
            c.ink(d, WHITE, 2.1)
            c.fill(spiral(x, 7, 9.5, 3.3, 1.5), iris * 0.8, d)
            c.fill(path([(x - 13, 16.8), (x + 13, 11.2)], 4.4), INK)
        c.line(4.4, (10, 25), (20, 23), (31, 29))
        c.ink(blob((6, -19), (15, -15), (19, -24), (14, -30), (7, -26)), TONGUE, 1.9)
        c.line(3.8, (-14, -16), (-5, -21), (6, -19), (17, -13))


def grumpy(c, e):
    """One enormous eyebrow, an underbite and two tusks."""
    def brow(*pts):
        d = curve(8.4, *pts)
        c.ink(d, rgb("6b3a2c"), 1.8)
        for x, y in pts[1:-1]:
            c.line(1.6, (x - 1.2, y - 2), (x + 1.2, y + 2), clip=d)

    def tusk(s, y, up=1, w=9.5):
        c.ink(poly([(s * w - 3, y), (s * w + 3, y), (s * w + s * 0.8, y + up * 8.5)], 0.7), CREAM, 1.6)

    for s in SIDES:
        x = s * 17.5
        if e == NEUTRAL:
            c.ink(oval(x, 6, 10, 9.5), rgb("fff3b8"), 2.1)
            c.fill(oval(x - s * 3, 4.5, 4.4), INK)
        elif e == BOOST:
            c.ink(oval(x, 6, 11, 9.5), rgb("ffb3a3"), 2.1)
            c.fill(oval(x - s * 3, 4.5, 4.4), RED)
            c.fill(oval(x - s * 3, 4.5, 2), INK)
        elif e == BLINK:
            c.line(3.8, (x - 9, 3.5), (x, 0.8), (x + 9, 3.5))
        elif e == OUCH and s < 0:
            squeeze(c, x - 1, 5, 7, 6, s, 4)
        elif e == OUCH:
            c.ink(oval(x, 6, 9.5, 10), rgb("fff3b8"), 2.1)
            c.fill(oval(x, 5, 2.6), INK)
        elif e == HAPPY:
            c.fill(arc(x, 3, 9, 11, 4.2), INK)
        else:
            c.fill(cross(x, 5, 6, 4.4), INK)
    if e == NEUTRAL:
        brow((-33, 21), (-17, 17), (0, 10.5), (17, 17), (33, 21))
        c.line(4.4, (-20, -27), (-12, -20), (0, -17.5), (12, -20), (20, -27))
        tusk(-1, -20.5), tusk(1, -20.5)
    elif e == BLINK:
        brow((-33, 17), (-17, 13), (0, 8), (17, 13), (33, 17))
        c.line(4.4, (-19, -26), (-12, -20), (0, -18), (12, -20), (19, -26))
        tusk(-1, -19.5), tusk(1, -19.5)
    elif e == BOOST:
        brow((-33, 26), (-17, 18), (0, 7), (17, 18), (33, 26))
        grit(c, blob((-17, -26), (-12, -16), (0, -13.5), (12, -16), (17, -26), (0, -25)), (-10, -3.4, 3.4, 10), -20)
        for s in SIDES:                                 # steam
            tusk(s, -25, w=14)
            for x, y, r in ((36, -8, 3.6), (39.4, -8, 3), (37, -3.6, 2.8)):
                c.fill(oval(s * x, y, r), WHITE)
    elif e == OUCH:
        brow((-33, 14), (-18, 14), (0, 14), (17, 22), (32, 25))
        say(c, jaw(0, -29, 14, -14), (0, -29, 9, 4.5))
        tusk(-1, -30)
        c.ink(poly([(22, -21), (27.5, -23), (27, -15)], 0.7), CREAM, 1.6)       # there goes one
    elif e == HAPPY:                                    # trying not to
        brow((-33, 21), (-17, 20), (0, 15), (17, 20), (33, 21))
        blush(c, 31, -9, 7, 4.4)
        c.line(4, (-16, -15), (-8, -21), (0, -22.5), (8, -21), (16, -15))
        tusk(-1, -20.5, w=9), tusk(1, -20.5, w=9)
    else:
        brow((-34, 25), (-24, 18), (-13, 22), (-6, 17))
        brow((7, 24), (16, 18), (25, 23), (34, 14))
        c.line(4, (-15, -20), (-8, -24), (0, -19), (8, -24), (15, -20))
        tusk(-1, -21), tusk(1, -22, -1)


def cyclops(c, e):
    """One eye, and it is enormous."""
    y, r = 10, 21.5
    d, lid = oval(0, y, r), rgb("f2a03d")

    def iris(iy, q, a, b, p):
        c.fill(oval(0, iy, q), a, d)
        c.fill(oval(0, iy - q * 0.25, q * 0.8, q * 0.7), b, d)
        c.fill(oval(0, iy, p), INK, d)
        c.fill(oval(-q * 0.36, iy + q * 0.42, q * 0.27), WHITE, d)

    if e in (NEUTRAL, BOOST, OUCH, DIZZY):
        c.ink(d, WHITE, 2.4)
        c.fill(both(d, -oval(-2, y + 3, r)), SHADE)
    if e == NEUTRAL:
        iris(9, 13, rgb("138b96"), TEAL, 5.8)
        c.fill(both(d, above(23)), lid)
        c.fill(both(d - 2, np.abs(Y - 23) - 1.3), INK)
        for s in SIDES:
            c.line(3, (s * 18, 23), (s * 24, 27.5))
        c.fill(arc(0, -21, 14, -7, 3.6), INK)
        c.ink(poly([(4, -25), (9.4, -23), (7.7, -17.5)], 0.7), WHITE, 1.5)
    elif e == BLINK:                                    # a lens, not the whole eye: a full disc looks like a burger
        low = spline([(-21.5, 8), (-12, 1), (0, -1.6), (12, 1), (21.5, 8)])
        d = poly(low + spline([(21.5, 8), (12, 13.6), (0, 15.6), (-12, 13.6), (-21.5, 8)])[1:-1], 0.6)
        c.ink(d, lid, 2)
        c.fill(both(d, -oval(-1, 23, 30, 19)), rgb("d67f24"))
        c.fill(path(low, 5.4), INK)
        for s in SIDES:
            for x, y0, dx, dy in ((7.5, -0.5, 2.6, -6.8), (15, 3, 5, -5.8), (21, 7.5, 6.6, -2.8)):
                c.line(3, (s * x, y0), (s * (x + dx), y0 + dy))
        c.fill(arc(0, -22, 11, -5, 3.6), INK)
    elif e == BOOST:
        iris(6, 11.5, RED, AMBER, 3.6)
        for s in SIDES:
            c.fill(both(d, above(12, s * 0.5), -s * X), lid)
        c.fill(path([(-23, 25.5), (0, 13), (23, 25.5)], 5.8), INK)
        grit(c, box(0, -24, 14, 5.4, 3), (-7, 0, 7), -24)
    elif e == OUCH:
        for a in np.radians(np.arange(12, 372, 45)):    # bloodshot
            c.line(1.5, *[(q * math.cos(a + k), y + q * math.sin(a + k)) for q, k in ((r, 0), (14, .1), (10, -.12))], col=RED, clip=d)
        iris(y, 6.4, rgb("138b96"), TEAL, 3)
        tear(c, 23, -9, 3.8)
        c.line(3.8, (-12, -27), (-6, -21.5), (0, -24), (6, -21.5), (12, -27))
    elif e == HAPPY:
        c.fill(arc(0, 14, 21, 20, 6.4), INK)
        for s in SIDES:
            c.line(3.6, (s * 17, 19.5), (s * 24, 25))
        blush(c, 30, -8, 7, 4.4)
        m = jaw(0, -10, 18, 20, 2)
        say(c, m, (0, -28, 10, 7))
        c.ink(box(5, -13.5, 3.4, 4.4, 1), WHITE, 1.4, m)
    else:
        c.fill(spiral(0, y, 20, 4.8, 2.3), rgb("138b96"), d)
        c.fill(path(zigzag(-14, 14, -23, 2.2, 5), 3.6), INK)
        c.ink(poly([(4, -24), (9, -24), (6.5, -31)], 0.7), WHITE, 1.5)


def robot(c, e):
    """A glass visor with lights for eyes and an LED mouth."""
    glass, mouth = box(0, 10, 36, 14.5, 7), box(0, -21, 17, 7, 3.5)
    for d, w, top in ((glass, 3, 20), (mouth, 2.6, -14.5)):
        c.fill(d - w - 1.7, INK)
        c.fill(d - w, rgb("b9c4d8"))
        c.fill(both(d - w, above(top)), WHITE)
        c.fill(d - 0.6, INK)
        c.fill(d, SCREEN)
    if e != DIZZY:
        c.fill(both(glass, above(17, -0.9, 28), below(23, -0.9, 28)), rgb("2b4a80"))
    glow = {BOOST: ORANGE, OUCH: rgb("ff4a5c"), HAPPY: rgb("7dff8a")}.get(e, CYAN)

    def led(d, clip):
        c.fill(d - 1.3, SCREEN * 0.55 + glow * 0.45, clip)
        c.fill(d, glow, clip)

    for s in SIDES:
        x = s * 18
        if e == NEUTRAL:
            led(box(x, 10, 6.2, 8.6, 2.6), glass)
            c.fill(box(x - 2, 14, 2, 2.2, 0.8), WHITE)
        elif e == BLINK:
            led(box(x, 8, 8.5, 1.7, 0.8), glass)
        elif e == BOOST:
            for k in (-6, 4):
                led(path([(x + k - 3, 17), (x + k + 4.5, 10), (x + k - 3, 3)], 4), glass)
        elif e == OUCH:
            led(path([(x + s * 7, 17), (x - s * 7, 10), (x + s * 7, 3)], 3.8), glass)
        elif e == HAPPY:
            led(arc(x, 9.5, 8.5, 13, 4.4), glass)
    if e == NEUTRAL:
        led(arc(0, -20, 10, -5, 2.6), mouth)
    elif e == BLINK:
        led(path([(-8, -21), (8, -21)], 2.4), mouth)
    elif e == BOOST:
        for i, h in enumerate((2, 4.2, 5.2, 3.4, 5.2, 4.2, 2)):
            led(box(-12 + 4 * i, -21, 1.2, h, 0.3), mouth)
    elif e == OUCH:
        led(path(zigzag(-12, 12, -21, 2.8, 6), 2.4), mouth)
        for w, *crack in ((1.5, (6, 25), (2, 17), (7, 12), (0, 4), (4, -5)), (1.2, (7, 12), (14, 8)), (1.2, (2, 17), (-6, 20))):
            c.fill(path(crack, w), WHITE, glass)
    elif e == HAPPY:
        led(jaw(0, -18, 11, 6, 0, 0.6), mouth)
    else:                                               # no signal
        n = np.random.default_rng(5).choice(4, (200, 200), p=(.42, .2, .2, .18))
        at = n[((Y + 60) / 2.5).astype(int), ((X + 60) / 4.2).astype(int)]
        for i, col in enumerate((WHITE, rgb("8d97b5"), rgb("3a4870"))):
            c.fill(np.where(at == i, -1, 1).astype(np.float32), col, glass)
        for y, col in ((17.5, rgb("ff4fa0")), (4, CYAN)):
            c.fill(both(glass, np.abs(Y - y) - 1.7), col)
        led(path([(-12, -21), (-5, -21), (-2, -17.6), (2, -24.4), (5, -21), (12, -21)], 2), mouth)


def sharky(c, e):
    """Little cold eyes, a lot of teeth."""
    steel = rgb("cfe8f5")

    def teeth(d, y, h, n, w, gaps=(), sag=0.0, up=True):
        lip, h, root = lambda q: y - sag * (1 - (q / w) ** 2), -h if up else h, 6 if up else -6
        for i in set(range(n)) - set(gaps):
            a, b = -w + 2 * w * i / n, -w + 2 * w * (i + 1) / n
            c.fill(poly([(a, lip(a) + root), (a + .3, lip(a)), ((a + b) / 2, lip((a + b) / 2) + h), (b - .3, lip(b)), (b, lip(b) + root)], 0.3), WHITE, d)

    for s in SIDES:
        x = s * 21
        if e in (NEUTRAL, BOOST):
            c.ink(oval(x, 11, 8.6), steel, 2.1)
            c.fill(oval(x - s, 11, 5.8 if e == NEUTRAL else 3.2, 5.8), INK)
            c.fill(oval(x - s - 2, 13.4, 1.9), WHITE)
            k = 4 * (e == BOOST)
            c.line(5, (x - s * 11, 14.5 - k), (x, 19.5 - k * 0.3), (x + s * 10, 22 + k * 0.5))
        elif e == BLINK:
            c.ink(oval(x, 10, 8.6), rgb("8fb3c9"), 2.1)
            c.fill(path([(x - 9, 9), (x + 9, 9)], 3), INK, oval(x, 10, 8.6) - 1.5)
        elif e == OUCH:
            squeeze(c, x, 10, 7, 6.5, s, 4.2)
        elif e == HAPPY:
            c.fill(arc(x, 10, 9, 13, 4.6), INK)
        else:
            c.ink(oval(x, 10, 10), steel, 2.1)
            c.fill(spiral(x, 10, 8.8, 3, 1.5, -s), INK)
        for k in (0, 1) if e != BOOST else ():          # gills
            c.line(2.4, (s * (36 + 4 * k), 4 - k), (s * (38 + 3.4 * k), -1.5), (s * (36 + 4 * k), -7 + k))
    if e in (NEUTRAL, BLINK):
        d = blob((-32, -6), (-20, -12), (0, -15.5), (20, -12), (32, -6), (24, -20), (0, -29), (-24, -20))
        c.ink(d, WHITE, 2.4)
        c.fill(path(zigzag(-32, 32, -11, 3.2, 14, 11), 2), INK, d)
    elif e == BOOST:
        d = both(oval(0, -16, 29, 18.5), below(-4))
        c.ink(d, MOUTH, 2.4)
        c.fill(oval(0, -33, 14, 8), TONGUE, d)
        teeth(d, -7, 8.5, 7, 28, sag=0.5)
        teeth(d, -27, 7.5, 7, 28, up=False, sag=6.5)
    elif e == OUCH:
        d = blob((-24, -30), (-14, -18), (0, -14), (14, -18), (24, -30), (0, -25.5))
        c.ink(d, WHITE, 2.4)
        c.fill(path(zigzag(-24, 24, -26.5, 2.6, 10, -7), 2), INK, d)
        c.fill(box(6, -20, 3.4, 9, 1, 12), MOUTH, d)
        c.ink(poly([(28, -13), (35, -15), (33, -23)], 0.5), WHITE, 1.7)
    elif e == HAPPY:
        d = blob((-33, -2), (-20, -8), (0, -11), (20, -8), (33, -2), (27, -20), (12, -32), (-12, -32), (-27, -20))
        c.ink(d, MOUTH, 2.4)
        c.fill(oval(0, -34, 15, 10), TONGUE, d)
        teeth(d, -3.5, 7, 9, 32, sag=8.5)
    else:
        d = blob((-28, -12), (-14, -15), (0, -11), (14, -15), (28, -10), (24, -23), (10, -27), (-4, -23), (-20, -26))
        c.ink(d, MOUTH, 2.4)
        teeth(d, -13, 6.5, 7, 27, (1, 4))
        teeth(d, -24, 5.5, 7, 27, (0, 3, 5), up=False)


def ragdoll(c, e):
    """Two odd buttons and a mouth sewn on by somebody's gran."""
    thread, wool = rgb("a8203a"), {-1: rgb("3f7fe0"), 1: rgb("ef5b4c")}

    def button(x, y, r, col, rot=0, clip=None):
        d = oval(x, y, r)
        c.ink(d, col, 2.1, clip)
        c.fill(both(d, -oval(x + 1.2, y - 1.6, r)), col * 0.45 + 0.55, clip)
        c.fill(np.abs(oval(x, y, r * 0.74)) - 0.7, col * 0.68, clip)
        q = [(x + r * 0.33 * math.cos(a), y + r * 0.33 * math.sin(a)) for a in np.radians(np.arange(45, 405, 90) + rot)]
        c.fill(either(*[oval(*p, r * 0.2) for p in q]), INK, clip)
        c.fill(either(path([q[0], q[2]], 2), path([q[1], q[3]], 2)), CREAM, clip)

    def seam(pts, w=3.4, step=8.0, h=4.0, col=thread):
        p = np.array(spline(pts))
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        c.fill(path(p, w), col)
        for t in np.arange(step / 2, run[-1], step):
            i = min(np.searchsorted(run, t), len(p) - 1)
            nx, ny = (p[i] - p[i - 1]) / np.hypot(*(p[i] - p[i - 1])) * h
            c.fill(path([(p[i][0] - ny, p[i][1] + nx), (p[i][0] + ny, p[i][1] - nx)], 2.5), col)

    if e in (NEUTRAL, BOOST):
        for s in SIDES:
            button(s * 20, 10, 12, wool[s], 10 + 10 * s)
    if e == NEUTRAL:
        seam([(-21, -13), (-11, -20.5), (0, -23), (11, -20.5), (21, -13)])
    elif e == BLINK:
        for s in SIDES:
            seam([(s * 20 - 11, 10), (s * 20, 4.5), (s * 20 + 11, 10)], 4.2, 8, 4.6, wool[s] * 0.75)
        seam([(-17, -17), (0, -22), (17, -17)])
    elif e == BOOST:
        for s in SIDES:
            seam([(s * 7, 18), (s * 20, 23.5), (s * 33, 27)], 4.4, 8, 4, INK)
        c.fill(path(zigzag(-21, 21, -20, 5, 8), 4), thread)
    elif e == OUCH:
        for s in SIDES:                                 # crossed stitches where the buttons pull tight
            button(s * 20, 10, 12, wool[s], 45)
            c.fill(cross(s * 20, 10, 9, 4.2), INK)
        c.ink(oval(0, -22, 9, 8), MOUTH, 2)
        for k in (-4, 1, 6):
            c.line(1.8, (k - 1, -13), (k, -17.5 - k * 0.2), col=thread)
            c.line(1.8, (-k, -31), (1 - k, -26.5), col=thread)
        for x, y, r in ((13, -28, 3), (17, -25, 2.6), (16.5, -30, 2.2)):
            c.fill(oval(x, y, r), WHITE)                # stuffing
    elif e == HAPPY:
        for s in SIDES:                                 # cheeks push the buttons into arches
            x, cheek = s * 20, -oval(s * 20, -7, 17, 14)
            c.fill(both(oval(x, 10, 14.1), cheek + 0.5), INK)
            button(x, 10, 12, wool[s], 20, both(oval(x, 10, 14.1), cheek + 2.6))
        blush(c, 33, -8, 7, 4.6)
        say(c, jaw(0, -11, 17, 17, 2), (0, -27, 10, 6.5))
        for k in range(-2, 3):
            y = -9.5 - 2 * (1 - (k / 2) ** 2)
            c.fill(path([(6.5 * k, y), (6.5 * k, y - 5.5)], 2.2), thread)
    else:                                               # hanging by a thread
        button(-20, 10, 12, wool[-1], 30)
        c.fill(cross(19, 10, 5, 2.6), thread)
        c.line(1.9, (19, 10), (26, 4), (21, -2), (25, -7), col=thread)
        button(26, -15, 10.5, wool[1], 70)
        seam([(-22, -17), (-14, -23), (-6, -18), (2, -24), (9, -20)])
    if e != OUCH:
        c.ink(poly([(-3, -7.5), (3, -7.5), (0, -2.8)], 1.3), ORANGE, 1.6)


def vampire(c, e):
    """Widow's peak, red eyes, purple lids and two very good fangs."""
    half = (spline([(0, 33), (12, 33.7), (24, 34.2), (32.5, 32), (38.2, 26.5), (40.2, 18)])
            + spline([(35.5, 17), (33, 22.6), (27, 25.8), (18.5, 26.4), (10.5, 24.2), (4.6, 17.6), (0, 9)])[:-1])
    c.fill(poly(half + [(0, 9)] + [(-x, y) for x, y in half[:0:-1]], 0.4), INK)
    for s in SIDES:                                     # combed back from the hairline
        for a, b, x, y in ((2.8, 18.5, 5.2, 30.4), (10.5, 26.2, 14, 31.4), (20, 28, 24.5, 31.8), (29.5, 26.6, 33.5, 29.4)):
            c.line(1.7, (s * a, b), (s * x, y), col=rgb("7a63ac"))
        lift, tilt, bow = {NEUTRAL: (14.9, 0.1, 1.2), BLINK: (14.2, -0.06, 1.2), BOOST: (14.2, 0.4, 0), OUCH: (14.8, -0.3, 0.8),
                           HAPPY: (16.4, -0.08, 1.8), DIZZY: (15.8 + s, 0.25 * s, 1)}[e]
        c.line(3.6, *[(s * (19 + k), lift + tilt * k + bow * (1 - (k / 8) ** 2)) for k in (-8, 0, 8)])

    def fangs(y, xs=SIDES, w=7.5, h=9, clip=None):
        for s in xs:
            c.ink(poly([(s * w - 2.6, y), (s * w + 2.6, y), (s * w, y - h)], 0.6), WHITE, 1.5, clip)

    for s in SIDES:
        x = s * 19
        d = oval(x, 4.9, 10.2, 7.8)
        if e in (NEUTRAL, BOOST):
            cut, k = (7.9, 0.14) if e == NEUTRAL else (8.7, 0.4)
            c.ink(d, WHITE if e == NEUTRAL else rgb("ffe37a"), 2.1)
            c.fill(oval(x - s, 4.1, 5.6, 6), RED, d)
            c.fill(oval(x - s, 4.1, 1.6 if e == BOOST else 2.6, 4.6 if e == BOOST else 2.6), INK, d)
            c.fill(both(d, above(cut, s * k, x)), PLUM)
            c.fill(both(d - 2, np.abs(below(cut, s * k, x)) - 1.6), INK)
            if e == NEUTRAL:
                c.fill(oval(x - s - 2.1, 5.7, 1.4), WHITE)
        elif e == BLINK:
            c.ink(d, PLUM, 2.1)
            c.fill(both(d, above(8.3)), rgb("9a6bd1"))
            c.line(3.2, (x - 10.5, 3.5), (x, -0.3), (x + 10.5, 3.5), clip=d - 1.5)
        elif e == OUCH:
            c.ink(d, PLUM, 2.1)
            squeeze(c, x, 4.9, 5.6, 4.2, s, 3.2)
        elif e == HAPPY:
            c.fill(both(oval(x, 1, 12, 12), -oval(x, -4, 11, 10.5), above(-2)) - 0.4, INK)
            c.fill(both(oval(x, 1, 10, 10) - 0.2, -oval(x, -3, 10, 10), above(0.5)), PLUM)
        else:                                           # hypnotised himself
            c.ink(oval(x, 4.7, 9.2), WHITE, 2.1)
            for r in (7.7, 3.1):
                c.fill(oval(x, 4.7, r), RED)
                c.fill(oval(x, 4.7, r - 2.4), WHITE if r > 5 else RED)
    if e in (NEUTRAL, BLINK):
        fangs(-17)
        c.line(3.6, (-15, -13), (-7, -16.4), (0, -17), (7, -16.4), (15, -13))
    elif e == BOOST:
        d = blob((-16, -11), (0, -13), (16, -11), (14, -25), (6, -32), (-6, -32), (-14, -25))
        say(c, d, (0, -31, 9, 5.5))
        fangs(-11.5, w=8.5, h=12, clip=d)
    elif e == OUCH:
        fangs(-20, h=8.5, w=6)
        c.line(3.6, (-14, -23), (-7, -18.6), (0, -17.4), (7, -18.6), (14, -23))
        tear(c, 37, 3, 2.8, -20)
    elif e == HAPPY:
        d = jaw(0, -11, 17, 19, 2.5)
        say(c, d, (0, -29, 10, 6.5))
        fangs(-12, w=9, h=8.5, clip=d)
    else:
        fangs(-18.5, (1,), 6)
        c.line(3.6, (-16, -16), (-9, -20), (-2, -16), (6, -19.5), (15, -15))


def bones(c, e):
    """Hollow sockets, a missing nose and a full set of teeth, in a wide bone edge."""
    c.edge = 4.2
    for s in SIDES:
        x, k = s * 19, 1 - 0.16 * s * (e == OUCH)
        if e in (BLINK, HAPPY):
            c.fill(arc(x, 8, 10.5, 15, 6.4) if e == HAPPY else path([(x - 9.5, 8), (x + 9.5, 8)], 5), INK)
            continue
        d = blob((x - s * 10 * k, 5), (x - s * 7 * k, 18 * k), (x + s * 5, 21.5 * k), (x + s * 12.5 * k, 13), (x + s * 9 * k, 0.5), (x - s * 3, -2.5))
        if e == BOOST:
            d = both(d, below(15, s * 0.5, x))
        c.fill(d, INK)
        if e == NEUTRAL:
            c.fill(oval(x, 9.5, 4), WHITE)
        elif e == OUCH:
            c.fill(oval(x + 2, 10, 2.4), WHITE)
        elif e == BOOST:                                # lit from inside
            for q, col in ((1, ORANGE), (0.6, GOLD)):
                c.fill(blob(*[(x + a * q, 1.5 + b * q) for a, b in ((-6, 0), (-5.4, 7), (-3, 6), (0, 14), (3.4, 7), (6, 8), (5.4, 0), (0, -2.2))]), col, d)
        else:
            c.fill(spiral(x, 9, 9, 3, 1.5, s), CREAM, d + 1)
        c.fill(poly([(s * 4.4, -9.5), (s, -9.5), (s * 1.4, -3.4)], 0.8), INK)
    if e in (BLINK, HAPPY):
        for s in SIDES:
            c.fill(poly([(s * 4.4, -9.5), (s, -9.5), (s * 1.4, -3.4)], 0.8), INK)

    def row(x, y, w, n, h, miss=(), rot=0):
        c.fill(box(x, y, w + 2, h + 2, 3, rot), INK)
        for i in set(range(n)) - set(miss):
            t = -w + (2 * i + 1) * w / n
            c.fill(box(x + t * math.cos(math.radians(rot)), y + t * math.sin(math.radians(rot)), w / n - 0.6, h, 1.4, rot), CREAM)

    if e in (NEUTRAL, BLINK, BOOST):
        w = 17 if e == BOOST else 14
        row(0, -18.5, w, 6, 3.2)
        row(0, -25.5, w, 6, 3.2)
        c.fill(path([(-w - 3, -22), (w + 3, -22)], 2.2), INK)
    elif e == OUCH:
        row(0, -16.5, 13, 5, 2.8, (3,))
        c.fill(box(0, -24, 9.5, 7, 3), INK)
        row(0, -31, 10, 4, 2.8)
        c.fill(path([(2.4, 31.5), (-1, 28), (4, 23), (-1, 17), (2, 12)], 2.2), INK)
        c.fill(path([(4, 23), (9, 26)], 1.8), INK)
    elif e == HAPPY:
        d = jaw(0, -13, 19, 19, 1)
        c.fill(d - 1, INK)
        c.fill(oval(0, -30, 11, 6), RED, d)
        for i in range(6):
            c.fill(box(-14 + 5.6 * i, -16, 2.3, 3.4, 1), CREAM, d)
        for i in range(3):
            c.fill(box(-5.6 + 5.6 * i, -30, 2.3, 2.6, 1), CREAM, d)
    else:                                               # jaw hanging off its hinge
        row(0, -17, 14, 6, 3, (1,))
        row(5, -28, 12, 5, 3, (2,), 14)


PIXELS = {"#": INK, "w": WHITE, "m": MOUTH, "t": TONGUE, "p": BLUSH, "b": rgb("3b6cff"), "r": RED}
PIXEL_ROWS = {                                          # half rows are mirrored about their last column; whole rows are 19 wide
    NEUTRAL: """
        ..........
        ..........
        ...####...
        ...#ww#...
        ...#ww#...
        ...####...
        ...####...
        ..........
        ppp.......
        ..........
        ....##....
        .....#####""",
    BLINK: """
        ..........
        ..........
        ..........
        ..........
        ..........
        ..######..
        ..######..
        ..........
        ppp.......
        ..........
        .....#####""",
    BOOST: """
        .##.......
        .####.....
        ..#####...
        ..##rr##..
        ..##rr##..
        ...#####..
        ....###...
        ..........
        ..########
        ..#w#ww#ww
        ..########
        ..#w#ww#ww
        ..########""",
    OUCH: """
        ..........
        ..##......
        ..####....
        ....####..
        ......##..
        ....####..
        ..####....
        ..##......
        ..........
        .....#####
        ....##mmmm
        ....#mmttt
        ....#mtttt
        ....######""",
    HAPPY: """
        ...................
        ...................
        ###################
        ..#wwbb#...#wwbb#..
        ..#wbbb#...#wbbb#..
        ..#bbbb#...#bbbb#..
        ...####.....####...
        ...................
        ..........
        ...#######
        ...#wwwwww
        ...##mmttt
        ....##tttt
        .....#####""",
    DIZZY: """
        ..........
        .##...##..
        .###.###..
        ..#####...
        ...###....
        ..#####...
        .###.###..
        .##...##..
        ..........
        ..........
        ...##...##...##....
        ...#.#.#.#.#.#.#...
        .....#...#...#.....""",
}


def pixel(c, e):
    """Eight bits, sharp corners: the face is a little bitmap."""
    q = 4.3
    for j, row in enumerate(PIXEL_ROWS[e].split()):
        row = row if len(row) > 10 else row + row[-2::-1]
        for i, k in enumerate(row):
            if k != ".":
                c.fill(box((i - 9) * q, 25.5 - j * q, q / 2 + 0.05, q / 2 + 0.05, 0.01), PIXELS[k])


FACES = [("Chipper", chipper, "CHIPPER"), ("Starry", starry, "STARRY"), ("Kitty", kitty, "KITTY"), ("Puppy", puppy, "PUPPY"),
         ("Goofball", goofball, "GOOFBALL"), ("Froggy", froggy, "FROGGY"), ("Snoozy", snoozy, "SNOOZY"), ("Smug", smug, "SMUG"),
         ("Grumpy", grumpy, "GRUMPY"), ("Cyclops", cyclops, "CYCLOPS"), ("Robot", robot, "ROBOT"), ("Sharky", sharky, "SHARKY"),
         ("RagDoll", ragdoll, "RAG DOLL"), ("Vampire", vampire, "VAMPIRE"), ("Bones", bones, "BONES"), ("Pixel", pixel, "8-BIT")]
NAMES = [f[2] for f in FACES]
file_of = lambda i: os.path.join(OUT, "T_Face_%02d_%s.png" % (i + 1, FACES[i][0]))


# ---------------------------------------------------------------- on a ball

BALLS = dict(red=("d8343c", "fff4dc"), blue=("2f7de1", "ffd23c"), green=("3fae49", "fff4dc"), yellow=("ffcf2e", "ff7a22"), pink=("ff7eb6", "ffffff"),
             orange=("f47b20", "7fd4ff"), purple=("8a4fc7", "ffd23c"), cyan=("35c6d8", "ffffff"), brown=("7a4a2b", "fff4dc"),
             navy=("1c2a5e", "ff7eb6"), black=("1b1a20", "e8e4dc"), lime=("a4d63a", "8a4fc7"))


def ball(size, cell=None, main="e4e4ea", trim=None, pattern=None, yaw=0.0, pitch=8.0, facets=0, ss=3):
    """A cel-shaded ball with a face cell on it, seen from the front by a camera pitch degrees up; size x size RGBA, 0 to 1."""
    n = size * ss
    b, a = np.meshgrid(*[(np.arange(n) + 0.5) / n * 2.12 - 1.06] * 2)
    a, r = -a, np.hypot(b, a)
    x = np.sqrt(np.maximum(1 - r * r, 0))
    p, w = math.radians(pitch), math.radians(yaw)
    x, z = x * math.cos(p) - a * math.sin(p), x * math.sin(p) + a * math.cos(p)
    x, y = x * math.cos(w) - b * math.sin(w), x * math.sin(w) + b * math.cos(w)
    az, el = np.degrees(np.arctan2(y, x)), np.degrees(np.arcsin(np.clip(z, -1, 1)))
    col = np.broadcast_to(rgb(main), (n, n, 3)).copy()
    if pattern:
        m = np.asarray(Image.open(os.path.join(ROOT, "Imports", "Textures", "Patterns", pattern)).convert("L"), np.float32)[..., None] / 255
        col = np.where(sample(m, az / 360 + 0.5, (90 - el) / 180) > 0.5, rgb(trim), col)
    ea, ee = (np.floor(np.stack([az, el]) / facets) + 0.5) * facets if facets else (az, el)
    lit = np.cos(np.radians(ee)) * np.cos(np.radians(ea + 30 - yaw)) * 0.62 + np.sin(np.radians(ee)) * 0.78
    lit = (0.78 + 0.26 * lit) if facets else np.where(lit > 0.42, 1.0, np.where(lit > -0.05, 0.86, 0.7))
    lit = lit[..., None]
    if cell is not None:
        f = sample(cell, az / 100 + 0.5, 0.5 - el / 100)
        k = np.where((np.abs(az) < 49.5) & (np.abs(el) < 49.5) & (r < 1), f[..., 3], 0)[..., None]
        col, lit = col * (1 - k) + f[..., :3] * k, lit * (1 - k) + (0.5 + 0.5 * lit) * k
    out = np.dstack([np.clip(col * lit, 0, 1), r < 1.0])
    out[..., :3][r > 0.985] = rgb("8d86a0" if facets else "2b1a40")
    out[..., :3] *= out[..., 3:]
    out = out.reshape(size, ss, size, ss, 4).mean((1, 3))
    out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
    return out


to_image = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
slot = lambda e: np.s_[CELL * (e // 3):CELL * (e // 3 + 1), CELL * (e % 3):CELL * (e % 3 + 1)]


def draw(i):
    """One face: its sheet and its icon. Says so if anything leaves the area the contract gives a face."""
    name, fn, _ = FACES[i]
    sheet, deg = np.zeros((CELL * 2, CELL * 3, 4), np.float32), (np.arange(CELL) + 0.5) / CELL * SPAN - SPAN / 2
    for e in range(6):
        pen = Pen()
        fn(pen, e)
        sheet[slot(e)] = cell = pen.cell()
        on = cell[..., 3] > 0.02
        az, el = deg[on.any(0)], -deg[on.any(1)]
        if az[0] < -45.3 or az[-1] > 45.3 or el[-1] < -40.5 or el[0] > 37.5:
            print("outside the face area: %s %s  az %.1f..%.1f  el %.1f..%.1f" % (name, EXPRESSIONS[e], az[0], az[-1], el[-1], el[0]))
        if e == NEUTRAL:
            to_image(ball(256, cell, facets=18, pitch=6)).save(os.path.join(ICONS, "T_Face_%s_Icon.png" % name))
    to_image(sheet).save(file_of(i))
    return name


def preview(job):
    """A sheet of balls, a row a face and a column an expression."""
    out, faces, size, plan = job
    pad, left = max(4, size // 20), 92
    im = Image.new("RGB", (left + 6 * (size + pad) + pad, 22 + len(faces) * (size + pad)), (150, 190, 160))
    g, font = ImageDraw.Draw(im), ImageFont.load_default()
    for e in range(6):
        g.text((left + e * (size + pad) + 2, 5), EXPRESSIONS[e], (30, 20, 45), font)
    for j, i in enumerate(faces):
        g.text((6, 22 + j * (size + pad) + size // 2 - 5), "%02d %s" % (i + 1, NAMES[i]), (30, 20, 45), font)
        sheet = np.asarray(Image.open(file_of(i)), np.float32) / 255
        for e in range(6):
            main_, pattern, yaw = plan(i, e)
            b = to_image(ball(size, sheet[slot(e)], *BALLS[main_], pattern, yaw, ss=max(3, 240 // size)))
            im.paste(b, (left + e * (size + pad), 22 + j * (size + pad)), b)
    im.save(out)
    return out


ORDER = ("red", "yellow", "black", "cyan", "pink", "green", "navy", "orange", "purple", "lime", "blue", "brown")
PATTERNS = ("02_Stripes", "03_Polka", "05_Checker", "06_Zigzag", "07_Stars", "08_Swirl", "00_Classic", "10_Spots", "11_Hearts", "04_Beach")


def plan_mixed(i, e):
    return ORDER[(i * 5 + e) % 12], "T_Pattern_%s.png" % PATTERNS[(i + e) % 10] if (i + e) % 3 == 2 else None, 0


def plan_hard(i, e):                                    # the worst balls, all patterned, turned a little
    return ("black", "yellow", "navy", "pink", "green", "red")[(e + i) % 6], "T_Pattern_%s.png" % PATTERNS[(i * 3 + e) % 10], (-28, 0, 28)[e % 3]


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(ICONS, exist_ok=True)
    only = sys.argv[sys.argv.index("--only") + 1].upper().split(",") if "--only" in sys.argv else NAMES
    todo = [i for i, n in enumerate(NAMES) if n in only]
    with Pool(6) as pool:
        print("drew", ", ".join(pool.imap(draw, todo)))
        if "--sheets" in sys.argv:
            os.makedirs(SHEETS, exist_ok=True)
            at = lambda n: os.path.join(SHEETS, "faces_%s.png" % n)
            jobs = [(at(k // 4 + 1), range(k, k + 4), 180, plan_mixed) for k in range(0, 16, 4) if set(todo) & set(range(k, k + 4))]
            jobs += [(at("patterns_%d" % (k // 8 + 1)), range(k, k + 8), 120, plan_hard) for k in (0, 8)] + [(at("40px"), range(16), 40, plan_mixed)]
            print("\n".join(pool.imap(preview, jobs)))
            icons = Image.new("RGB", (8 * 136, 2 * 136), (255, 246, 226))
            for i, f in enumerate(FACES):
                b = Image.open(os.path.join(ICONS, "T_Face_%s_Icon.png" % f[0])).resize((128, 128), Image.LANCZOS)
                icons.paste(b, (4 + i % 8 * 136, 4 + i // 8 * 136), b)
            icons.save(at("icons"))


if __name__ == "__main__":
    main()
