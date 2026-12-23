"""Polar Shuffle's surroundings (23 December 2026), added to assets/fjord.py. Metres, +X points down the sheet, z 0 = the ice,
water at z -3. No piece has collision. Floors are flat paint 1 to 2 cm above the real floor: the rules stay in fjord.py.

  * SM_FjordEnv_SnowFloor / _SnowFloorSide   run-up in close snow tones with faint groomed lines (32 m; the 6 m side strip)
  * SM_FjordEnv_IceFloor / _IceFloorSide     faceted ice between the red line and band 1, with hairline cracks
  * SM_FjordEnv_PaintLong / _PaintShort      navy edge under every number and stripe, quiet facets in the band paint. Never past the edge
  * SM_FjordEnv_Shore_L / _R                 snowfield beside the run-up, rock face to the water (_L is -Y here, +Y in Unreal)
  * SM_FjordEnv_BankEnd                      closes the bank over the floe, x 34 to 36
  * SM_FjordEnv_IceFoot                      4 m of white ice at the water line. Origin at the wall, on the water
  * SM_FjordEnv_Drift                        floating ice with a snowy top and a pale edge under water. Origin on the water
  * SM_FjordEnv_Skerry                       rock islet for the lighthouse, flat top 2 m over the water
  * SM_FjordEnv_Headland                     90 m of low snowy coast for the far side of the bay. Origin on the water
  * SM_FjordEnv_Cabin                        red fishing cabin with a snowy roof and lit windows, door on +X
  * SM_FjordEnv_Sea                          faceted water, calm to 90 m, flat to 400 m
"""
import math
import random
import bpy, bmesh
from kit_lib import Asset, Mesh, add_ring, bridge, cap, chamfer_box, poly_ring
from props_palette import mi

EXTRA_COLOURS = {
    'FjordSnow': ((.88, .87, .90), .02, 0, .95), 'FjordSnowLight': ((.95, .935, .95), .02, 0, .95), 'FjordSnowShade': ((.77, .785, .86), .02, 0, .95),
    'FjordIce': ((.36, .60, .70), .02, 0, .35), 'FjordIceLight': ((.45, .67, .755), .02, 0, .35), 'FjordIceDeep': ((.27, .51, .63), .02, 0, .35),
    'FjordFrost': ((.70, .80, .84), .02, 0, .6),
    'FjordBand1': ((.22, .43, .81), .02, 0, .45), 'FjordBand1Lit': ((.28, .49, .85), .02, 0, .45),
    'FjordBand2': ((.15, .64, .30), .02, 0, .45), 'FjordBand2Lit': ((.19, .70, .35), .02, 0, .45),
    'FjordBand3': ((.38, .22, .80), .02, 0, .45), 'FjordBand3Lit': ((.43, .27, .84), .02, 0, .45),
    'FjordBand5': ((.99, .68, .20), .02, .06, .45), 'FjordBand5Lit': ((1.0, .74, .28), .02, .06, .45),
    'FjordInk': ((.012, .02, .06), 0, 0, .8), 'FjordNumber': ((.93, .92, .87), 0, .12, .7),
    'FjordRock': ((.29, .215, .165), .1, 0, 1), 'FjordRockFar': ((.37, .40, .45), .06, 0, 1),
    'FjordSea': ((.007, .048, .088), .03, 0, .75), 'FjordSeaLight': ((.012, .07, .12), .03, 0, .75), 'FjordShallow': ((.05, .29, .34), .03, .05, .4),
    'FjordBerg': ((.50, .74, .82), .05, .06, .6), 'FjordCabin': ((.40, .055, .035), .08, 0, 1)}
NO_COLLISION = ['SM_FjordEnv_SnowFloor', 'SM_FjordEnv_SnowFloorSide', 'SM_FjordEnv_IceFloor', 'SM_FjordEnv_IceFloorSide', 'SM_FjordEnv_PaintLong', 'SM_FjordEnv_PaintShort', 'SM_FjordEnv_Shore_L', 'SM_FjordEnv_Shore_R', 'SM_FjordEnv_BankEnd', 'SM_FjordEnv_IceFoot', 'SM_FjordEnv_Drift', 'SM_FjordEnv_Skerry', 'SM_FjordEnv_Headland', 'SM_FjordEnv_Cabin', 'SM_FjordEnv_Sea']
SNOW = dict(Snow='FjordSnow', Lit='FjordSnowLight', Shade='FjordSnowShade')
ICE = dict(Ice='FjordIce', Lit='FjordIceLight', Deep='FjordIceDeep', Crack='FjordFrost')
PAINT = dict(Ink='FjordInk', B1='FjordBand1Lit', B2='FjordBand2Lit', B3='FjordBand3Lit', B5='FjordBand5Lit', **{k: v for k, v in ICE.items()})
SHORT_EDGES, LONG_EDGES = (7, 15, 23, 28, 32), (8, 18, 26, 32, 36)       # the paint in fjord.py; rules, don't change
ASSETS = []


def piece(key, recalc=True, **slots):
    def register(draw):
        name = 'SM_FjordEnv_' + key

        def build():
            m = Mesh(name, list(slots), seed=17)
            draw(m, random.Random(key))
            return [m.finish(recalc=recalc)]
        ASSETS.append(Asset(name, build, {k: (v if v.startswith('/') else mi(v)) for k, v in slots.items()}))
        return draw
    return register


def flat(m, pts, z, slot):
    """One face looking up, whichever way round its points are."""
    area = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(pts, pts[1:]+pts[:1]))
    m.face(add_ring(m, [(x, y, z) for x, y in (pts if area > 0 else pts[::-1])]), slot)


def facets(m, rng, x0, x1, y0, y1, step, z, slots, weights, only=None):
    """A jittered triangle floor in close tones. The border stays straight, so tiles meet."""
    nx, ny = max(1, round((x1-x0)/step)), max(1, round((y1-y0)/step))
    p = {}
    for i in range(nx+1):
        for j in range(ny+1):
            jx = rng.uniform(-.34, .34)*(x1-x0)/nx if 0 < i < nx else 0
            jy = rng.uniform(-.34, .34)*(y1-y0)/ny if 0 < j < ny else 0
            p[i, j] = (x0+(x1-x0)*i/nx+jx, y0+(y1-y0)*j/ny+jy)
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = p[i, j], p[i+1, j], p[i+1, j+1], p[i, j+1]
            for t in (((a, b, c), (a, c, d)) if rng.random() < .5 else ((a, b, d), (b, c, d))):
                s = rng.choices(slots, weights)[0]
                if s: flat(m, list(t), z, s)


def line(m, pts, w, z, slot):
    """A thin flat line that tapers at both ends."""
    n = len(pts)
    for i in range(n-1):
        (ax, ay), (bx, by) = pts[i], pts[i+1]
        d = math.hypot(bx-ax, by-ay) or 1
        ox, oy = -(by-ay)/d*w/2, (bx-ax)/d*w/2
        ka, kb = math.sin(math.pi*(i+.25)/(n-.5)), math.sin(math.pi*(i+1.25)/(n-.5))
        flat(m, [(ax-ox*ka, ay-oy*ka), (bx-ox*kb, by-oy*kb), (bx+ox*kb, by+oy*kb), (ax+ox*ka, ay+oy*ka)], z, slot)


def groomed(m, rng, half0, half1):
    facets(m, rng, -22, -.24, half0, half1, 2.4, .010, ('Snow', 'Lit', 'Shade'), (6, 4, 1.1))
    # shallow combed arcs across the run-up: something to read your speed by, too faint to look like a marking
    for i in range(13):
        x, y = -20.8+i*1.6, half0
        while y < half1-.8:
            w = min(rng.uniform(1.4, 3.4), half1-y-.1)
            line(m, [(x+.16*math.sin((y+w*k/4)*.9+i), y+w*k/4) for k in range(5)], .10, .014, 'Shade')
            y += w+rng.uniform(.7, 2.2)


@piece('SnowFloor', False, **SNOW)
def snow_floor(m, rng): groomed(m, rng, -16, 16)


@piece('SnowFloorSide', False, **SNOW)
def snow_side(m, rng): groomed(m, rng, 0, 6)


def cracks(m, rng, x0, x1, y0, y1, count, z):
    for _ in range(count):
        x, y, a = rng.uniform(x0+.4, x1-.4), rng.uniform(y0+.3, y1-.3), rng.uniform(0, math.tau)
        pts = [(x, y)]
        for _ in range(rng.randint(3, 6)):
            a += rng.uniform(-.7, .7); s = rng.uniform(.5, 1.3)
            x, y = x+s*math.cos(a), y+s*math.sin(a)
            if not (x0+.05 < x < x1-.05 and y0+.05 < y < y1-.05): break
            pts.append((x, y))
        if len(pts) > 2: line(m, pts, rng.uniform(.035, .07), z, 'Crack')


@piece('IceFloor', False, **ICE)
def ice_floor(m, rng):
    facets(m, rng, .24, 7, -16, 16, 2.1, .008, ('Ice', 'Lit', 'Deep'), (6, 3, 2))
    cracks(m, rng, .24, 7, -16, 16, 26, .012)


@piece('IceFloorSide', False, **ICE)
def ice_side(m, rng):
    facets(m, rng, .24, 7, 0, 6, 2.1, .008, ('Ice', 'Lit', 'Deep'), (6, 3, 2))
    cracks(m, rng, .24, 7, 0, 6, 5, .012)


def paint(edges, first):
    def draw(m, rng):
        g, z = .13, .0175
        if first > 7: facets(m, rng, 7, first, -16, 16, 2, .008, ('Ice', 'Lit', 'Deep'), (6, 3, 2))
        for n, a, b in zip((1, 2, 3, 5), edges, edges[1:]):
            facets(m, rng, a+.02, b-.02, -16, 16, 2.2, .0145, ('B%d' % n, None), (3, 5))
            x = (a+b)/2

            def r(x0, x1, y0, y1): flat(m, [(x0-g, y0-g), (x1+g, y0-g), (x1+g, y1+g), (x0-g, y1+g)], z, 'Ink')
            if n in (2, 3): flat(m, [(a+.04, -16), (a+(.23 if n == 2 else .40), -16), (a+(.23 if n == 2 else .40), 16), (a+.04, 16)], z, 'Ink')   # behind the white stripes
            for y in range(-12, 13, 6):                               # the digits of fjord.py, .13 m bigger all round
                if n == 1:
                    r(x-1.02, x+1.34, y-.2, y+.2); r(x-1.34, x-1.02, y-.74, y+.74)
                    flat(m, [(x+.53-g, y+.72+g), (x+.98+g*.6, y+.72+g), (x+1.34+g, y+.2+g*.6), (x+1.34+g, y), (x+.86-g, y)], z, 'Ink')
                    continue
                for k in {2: 'abged', 3: 'abgcd', 5: 'afgcd'}[n]:
                    if k in 'agd':
                        u = x+1.18*(1-'agd'.index(k)); r(u-.16, u+.16, y-.77, y+.77)
                    else:
                        u, v = x+(.59 if k in 'bf' else -.59), y+(-.61 if k in 'bc' else .61); r(u-.43, u+.43, v-.16, v+.16)
    return draw


piece('PaintLong', False, **PAINT)(paint(LONG_EDGES, 8))
piece('PaintShort', False, **PAINT)(paint(SHORT_EDGES, 7))


def shore(side):
    """Snowfield beside the run-up. Past y 26 it runs on beside the ice to about x 25, so the start row sees it."""
    def step(a, b, y): k = max(0, min(1, (y-a)/(b-a))); return k*k*(3-2*k)

    def draw(m, rng):
        nx = 19
        ys = [17.3, 19.4, 21.6, 23.9, 25.4, 26.9, 28.4, 30, 31.8, 34, 36.5, 39, 41.5, 44, 47]
        rows = []
        for j, y in enumerate(ys):
            end = 1.5+21*step(24.5, 33, y)+3*math.sin(y*.55)*step(27, 31, y)+(rng.uniform(-.6, .6) if j > 3 else 0)
            row = []
            for i in range(nx+1):
                inner = 0 < i < nx and 3 < j < len(ys)-1
                x = -24+(end+24)*i/nx+(rng.uniform(-.6, .6) if inner else 0)
                h = -.06
                if y > 24: h += min(1, (y-24)/5)*(.5+.5*math.sin(x*.23+j)*math.cos(y*.31+x*.17))*min(1, (nx-i)/2+.25)+(rng.uniform(-.14, .14) if inner else 0)
                row.append((x, (y+(rng.uniform(-.4, .4) if inner else 0))*side, h))
            rows.append(row)
        v = [add_ring(m, r) for r in rows]

        def tri(q, slot): m.face(q if side > 0 else q[::-1], slot)
        for j in range(len(v)-1):
            for i in range(nx):
                a, b, c, d = v[j][i], v[j][i+1], v[j+1][i+1], v[j+1][i]
                for t in (((a, b, c), (a, c, d)) if rng.random() < .5 else ((a, b, d), (b, c, d))):
                    tri(t, rng.choices(('Snow', 'Lit', 'Shade'), (6, 4, 1.5))[0])
        edge = [r[-1] for r in rows]; normal = []
        for j in range(len(edge)):
            p, q = edge[max(0, j-1)], edge[min(len(edge)-1, j+1)]
            dx, dy = q[0]-p[0], q[1]-p[1]; d = math.hypot(dx, dy); normal.append((side*dy/d, -side*dx/d))
        # snow lip, broken rock, pale ice at the water
        prev = [r[-1] for r in v]
        for z, out, slot in ((-.42, .35, 'Snow'), (-.7, -.1, 'Snow'), (-1.7, .35, 'Rock'), (-3.02, .9, 'Rock'), (-2.86, 1.05, 'Foam'), (-2.9, 1.9, 'Foam'), (-3.1, 2.0, 'Foam')):
            ring = []
            for (x, y, h), (nx_, ny_) in zip(edge, normal):
                o = out+rng.uniform(-.25, .25)
                ring.append((x+nx_*o, y+ny_*o, min(z+rng.uniform(-.08, .08)*(z > -2.5), h-.05)))
            ring = add_ring(m, ring)
            for j in range(len(v)-1): tri((prev[j], ring[j], ring[j+1], prev[j+1]), slot)
            prev = ring
    return draw


for name, side in (('L', -1), ('R', 1)): piece('Shore_'+name, False, Rock='FjordRock', Foam='FjordFrost', **SNOW)(shore(side))


@piece('BankEnd', Snow='FjordSnow', Ice='FjordBerg')
def bank_end(m, rng):
    prof = [(-.92, -.02), (-.8, .34), (-.52, .8), (-.12, 1.02), (.3, .95), (.68, .62), (.9, .1), (.98, -.55), (1.05, -1.7), (.9, -3.45), (-.75, -3.45)]
    rows = []
    for x, k, h in ((33.85, 1.05, 1.03), (34.6, 1, .97), (35.3, .92, .82), (35.85, .72, .5), (36.05, .5, .16)):
        rows.append(add_ring(m, [(x+(rng.uniform(-.06, .06) if x > 34 else 0), y*k if y > 0 else y*(1-(1-k)*.5), z*h if z > 0 else z) for y, z in prof]))
    n = len(prof)
    for a, b in zip(rows, rows[1:]):
        for k in range(n): m.face((a[k], b[k], b[(k+1) % n], a[(k+1) % n]), 'Snow' if k < 6 else 'Ice')
    cap(m, rows[0], 'Snow', fill=True); cap(m, rows[-1], 'Ice', fill=True)


@piece('IceFoot', Foam='FjordFrost')
def ice_foot(m, rng):
    w = [.75, 1.0, .65, 1.15, .75]
    top, low = [], []
    for i, o in enumerate(w): top.append((-2+i, o, .12)); low.append((-2+i, o+.12, -.12))
    top += [(2, -.4, .2), (-2, -.4, .2)]; low += [(2, -.4, -.12), (-2, -.4, -.12)]
    a, b = add_ring(m, low), add_ring(m, top)
    cap(m, a, 'Foam', up=False, fill=True); bridge(m, a, b, 'Foam'); cap(m, b, 'Foam', fill=True)


@piece('Drift', Snow='FjordSnowLight', Ice='FjordBerg', Shallow='FjordShallow')
def drift(m, rng):
    n = 9; k = [rng.uniform(.8, 1.15) for _ in range(n)]
    def ring(s, z, j=0): return add_ring(m, [(2.6*s*k[i]*math.cos(math.tau*i/n), 1.9*s*k[i]*math.sin(math.tau*i/n), z+rng.uniform(-j, j)) for i in range(n)])
    rs = [ring(.8, -.8), ring(1.04, -.1), ring(1, .5, .05), ring(.93, .68, .05)]
    cap(m, rs[0], 'Ice', up=False)
    for i, (a, b) in enumerate(zip(rs, rs[1:])): bridge(m, a, b, 'Snow' if i == 2 else 'Ice')
    cap(m, rs[-1], 'Snow', fill=True)
    flat(m, [(2.6*1.28*k[i]*math.cos(math.tau*i/n), 1.9*1.32*k[i]*math.sin(math.tau*i/n)) for i in range(n)], .2, 'Shallow')


def rocky(m, rng, n, rx, ry, steps, cx=0, cy=0, rock='Rock', snow='Snow'):
    wob = [rng.uniform(.8, 1.18) for _ in range(n)]
    def ring(k, z, j=0): return add_ring(m, [(cx+rx*k*wob[i]*math.cos(math.tau*i/n), cy+ry*k*wob[i]*math.sin(math.tau*i/n), z+rng.uniform(-j, j)) for i in range(n)])
    prev = ring(1, -1.2); cap(m, prev, rock, up=False)
    for z, k, slot in steps:
        nxt = ring(k, z, .06*z if z > 0 else 0); bridge(m, prev, nxt, rock if slot == 'r' else snow); prev = nxt
    cap(m, prev, snow, fill=True)


@piece('Skerry', Rock='FjordRock', Snow='FjordSnowLight')
def skerry(m, rng):
    rocky(m, rng, 11, 9, 7, ((.5, 1.02, 'r'), (1.5, .8, 'r'), (2, .62, 's'), (2.02, .5, 's')))
    rocky(m, rng, 8, 3.2, 2.6, ((1, .9, 'r'), (2.6, .6, 'r'), (2.9, .4, 's')), -5, 3.5)
    rocky(m, rng, 7, 2, 2.4, ((.9, .7, 'r'), (1.1, .5, 's')), 9.5, -4)


@piece('Headland', Rock='FjordRockFar', Snow='FjordSnowLight')
def headland(m, rng):
    for cy, cx, rx, ry, h in ((-34, 0, 11, 15, 6), (-17, -4, 14, 17, 13), (5, -7, 16, 20, 22), (25, -3, 13, 17, 14), (40, 2, 10, 11, 5)):
        n = 7; wob = [rng.uniform(.75, 1.2) for _ in range(n)]; lx, ly = rng.uniform(-.3, 0)*rx, rng.uniform(-.35, .35)*ry
        def ring(k, z, j): return add_ring(m, [(cx+lx*z/h+rx*k*wob[i]*math.cos(math.tau*i/n), cy+ly*z/h+ry*k*wob[i]*math.sin(math.tau*i/n), z+rng.uniform(-j, j)*h) for i in range(n)])
        prev = ring(1, -1.2, 0); cap(m, prev, 'Rock', up=False)
        for z, k, slot in ((h*.45, .86, 'Rock'), (h*.62, .62, 'Snow'), (h*.8, .5, 'Rock'), (h, .12, 'Snow')):
            nxt = ring(k, z, .07); bridge(m, prev, nxt, slot); prev = nxt
        cap(m, prev, 'Snow', fill=True)


@piece('Cabin', Wall='FjordCabin', Trim='PropTrimWhite', Snow='FjordSnowLight', Glass='PropGlowWarm', Post='PropWoodDark')
def cabin(m, rng):
    for x in (-1.5, 1.5):
        for y in (-2, 0, 2): chamfer_box(m, (x, y, .1), (.24, .24, 1.6), .03, 'Post')
    chamfer_box(m, (.35, 0, .82), (4.6, 5.4, .16), .04, 'Post')
    def prism(hx, hy0, hy1, z, top, slot, x=0):           # gable end faces +X
        a, b = (add_ring(m, [(xx, hy0, z), (xx, hy1, z), (xx, (hy0+hy1)/2, top)]) for xx in (x-hx, x+hx))
        m.face(a[::-1], slot); m.face(b, slot)
        for i in range(3): m.face((a[i], a[(i+1) % 3], b[(i+1) % 3], b[i]), slot)
    chamfer_box(m, (0, 0, 2.0), (3.7, 4.4, 2.3), .05, 'Wall')
    prism(1.85, -2.2, 2.2, 3.1, 4.75, 'Wall')
    for s in (-1, 1):                                          # thick snow on both roof slopes
        lo, hi = (s*2.6, 2.75), (0, 4.70)
        a, b = (add_ring(m, [(x, lo[0], lo[1]), (x, hi[0], hi[1]), (x, hi[0], hi[1]+.42), (x, lo[0]+s*.12, lo[1]+.34)]) for x in (-2.2, 2.2))
        m.face(a, 'Snow'); m.face(b[::-1], 'Snow'); bridge(m, a, b, 'Snow')
    for y in (-2.17, 2.17): chamfer_box(m, (1.86, y, 2), (.12, .2, 2.3), .02, 'Trim')
    chamfer_box(m, (1.88, -.85, 1.75), (.1, 1.1, 1.75), .02, 'Trim'); chamfer_box(m, (1.93, -.85, 1.7), (.1, .84, 1.6), .02, 'Post')
    for x, y, sx, sy in ((1.88, .95, .1, 1.15), (.2, -2.22, 1.3, .1), (.2, 2.22, 1.3, .1)):
        chamfer_box(m, (x, y, 2.2), (sx, sy, 1.15), .02, 'Trim')
        chamfer_box(m, (x+(.04 if sx < .2 else 0), y+(0 if sx < .2 else math.copysign(.04, y)), 2.2), (max(.1, sx-.28), max(.1, sy-.28), .85), .02, 'Glass')
    chamfer_box(m, (-.9, .9, 4.7), (.55, .55, 1.5), .04, 'Post'); chamfer_box(m, (-.9, .9, 5.5), (.7, .7, .18), .05, 'Snow')


@piece('Sea', False, Water='FjordSea', Lit='FjordSeaLight')
def sea(m, rng):
    n = 7.0; r = 90; pts = {}
    for i in range(-14, 15):
        for j in range(-16, 17):
            x, y = (i+(j % 2)*.5)*n, j*n*.87
            if math.hypot(x, y) < r-4: pts[x, y] = (x+rng.uniform(-2, 2), y+rng.uniform(-2, 2), rng.uniform(-.26, 0))
    bm = m.bm
    inner = [bm.verts.new(p) for p in pts.values()]
    rings = [add_ring(m, poly_ring(48, q, q, -.13)) for q in (r, 150, 250, 400)]
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    vs = inner+rings[0]
    out = delaunay_2d_cdt([Vector((v.co.x, v.co.y)) for v in vs], [], [], 0, 1e-4)
    assert len(out[0]) == len(vs)
    for f in out[2]:
        q = [vs[out[3][i][0]] for i in f]
        if (q[1].co-q[0].co).cross(q[2].co-q[0].co).z < 0: q.reverse()
        m.face(q, 'Lit' if rng.random() < .3 else 'Water')
    for a, b in zip(rings, rings[1:]):
        for i in range(48): m.face((a[i], b[i], b[(i+1) % 48], a[(i+1) % 48]), 'Water')
