"""Gate Crashers surroundings (23 December 2026): moat water, bank walls, land, bridge piers, chain rings, gate posts.

Scenery only, nothing here collides. Metres, X along the bridge, z = 0 at the deck top, water at z = -5.
The moving gate, deck, parapets, gatehouses and towers stay in castle.py. Placement: environment/layout.py.

  * SM_GCE_Water       40 x 44, faceted sheet with 2 cm ripples. Origin at its centre, on the surface.
  * SM_GCE_BankWall_A  7 m of block wall along X, face toward -Y, turf lip on top at z = 3.85. Origin on the water line
                       (in Unreal the face looks toward +Y: Y flips on import).
  * SM_GCE_BankWall_B  the same with a buttress and an arched drain.
  * SM_GCE_Land        300 x 300 m of meadow with a hole for the moat, castle yard at +X, road at -X. Origin at the deck centre.
  * SM_GCE_Pier        stone pier under the deck, 7.4 m wide so it fits both bridge widths. Origin at the deck top.
  * SM_GCE_GatePost    timber and iron post, 1.5 x 1.7 m, z -5.4 to 9. Origin at the deck top.
  * SM_GCE_Threshold   1.8 x 13.3 m stone sill between the deck's end and the road. Origin at the deck top.
  * SM_GCE_Castle      the castle behind the +X gatehouse, 100 m wide, built to the play camera's sight lines (see SIGHT).
                       Drawn for the 40 m bridge: the layout places it 8 m nearer (x = -800).
  * SM_GCE_ChainRing   stone block with an iron ring, for the deck end of a chain. Origin at its foot.
  * SM_GCE_FoamStrip   7 m white water line along X. SM_GCE_FoamRing the same round a 3.4 m radius tower.
"""
from math import sin, cos, pi, hypot
from kit_lib import Asset, Mesh, chamfer_box
from props_castle import link, tube, facet
from props_palette import mi

# The bridge was 40 m long until 25 December 2026 and the ground was drawn for that. Now it is 24 m: both ends of the ground came in
# by END metres and the moat between them is narrower. was(x) is the place on the old drawing that now lies at x.
END, MOAT = 8, 14                                                     # MOAT: half the hole in the ground, along the bridge


def was(x):
    return x*22/MOAT if abs(x) <= MOAT else x+END*(1 if x > 0 else -1)


TUNE = dict(ripple=.02, water_step=2.6, courses=4, block=1.35, foam=.32)
COLOURS = dict(Water='CastleMoat', Foam='PropWhite', Stone='CastleStone', Dark='CastleStoneDark', Grass='CastleGrass',
               Shade='CastleGrassDark', Road='CastleGravel', Wood='DockWoodDark', Iron='Iron', Far='CastleStoneFar', Pale='CastleStonePale', Court='CastleCourt', Slit='PropStoneDark', Roof='CastleRoof')
# every instance exists already except the new MI_Kit_Castle* ones, which import_env.py makes
ASSETS, NO_COLLISION = [], []


def piece(key, slots, seed=23, recalc=True):
    name, colours = 'SM_GCE_' + key, {s: mi(COLOURS[s]) for s in slots.split()}
    NO_COLLISION.append(name)

    def register(draw):
        def build():
            m = Mesh(name, list(colours), seed=seed)

            def box(slot, x, y, z, a, b, c, jitter=0.0, ch=None):
                chamfer_box(m, (x, y, z), (a, b, c), ch or min(.07, a*.18, b*.18, c*.18), slot, jitter=jitter)
            draw(m, box)
            return [m.finish(recalc=recalc)]
        ASSETS.append(Asset(name, build, colours))
        return draw
    return register


def sheet(m, xs, ys, height, slot, skip=lambda x, y: False, wob=0.0, bend=lambda x, y: 0):
    """Open height field over a grid of lines, wound to face up. slot(x, y, normal_z) picks the material."""
    grid = {}
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            edge = i in (0, len(xs)-1) or j in (0, len(ys)-1)
            w = 0 if edge else wob
            px = x + m.rnd.uniform(-w, w)
            py = y + m.rnd.uniform(-w, w) + bend(x, y)
            grid[i, j] = m.bm.verts.new((px, py, height(px, py)))
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            if skip((xs[i]+xs[i+1])/2, (ys[j]+ys[j+1])/2):
                continue
            a, b, c, d = grid[i, j], grid[i+1, j], grid[i+1, j+1], grid[i, j+1]
            for tri in (((a, b, c), (a, c, d)) if (i+j) % 2 else ((a, b, d), (b, c, d))):
                cx, cy = sum(v.co.x for v in tri)/3, sum(v.co.y for v in tri)/3
                f = m.face(tri, m.slots[0])
                f.normal_update()
                f.material_index = m.slots.index(slot(cx, cy, f.normal))


def lines(lo, hi, step):
    n = max(1, round((hi-lo)/step))
    return [lo+(hi-lo)*i/n for i in range(n+1)]


@piece('Water', 'Water', recalc=False)
def water(m, b):
    s = TUNE['water_step']
    sheet(m, lines(-20, 20, s), lines(-22, 22, s), lambda x, y: m.rnd.uniform(-1, 1)*TUNE['ripple'],
          lambda x, y, n: 'Water', wob=s*.3)


def foam_edge(m, path, slot='Foam', z=.055):
    """Flat ribbon with a wavy outer edge. path = [(inner x, y), (outward x, y)]"""
    prev = None
    for i, ((x, y), (nx, ny)) in enumerate(path):
        w = TUNE['foam']*(1+.45*sin(i*1.9)+.25*sin(i*4.3+1))
        pair = (m.bm.verts.new((x-nx*.25, y-ny*.25, z)), m.bm.verts.new((x+nx*w, y+ny*w, z)))
        if prev:
            f = m.face((prev[0], prev[1], pair[1], pair[0]), slot)
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        prev = pair


@piece('FoamStrip', 'Foam', recalc=False)
def foam_strip(m, b):
    foam_edge(m, [((-3.5+i*.5, 0), (0, -1)) for i in range(15)])


@piece('FoamRing', 'Foam', recalc=False)
def foam_ring(m, b):
    n = 40
    # whole waves only, so the ends meet
    global TUNE
    ring = [(cos(2*pi*i/n), sin(2*pi*i/n)) for i in range(n+1)]
    prev = first = None
    for i, (c, s) in enumerate(ring):
        w = TUNE['foam']*(1+.4*sin(2*pi*i*9/n)+.2*sin(2*pi*i*4/n+1))
        pair = first if i == n else (m.bm.verts.new((c*3.1, s*3.1, .055)), m.bm.verts.new((c*(3.4+w), s*(3.4+w), .055)))
        first = first or pair
        if prev:
            m.face((prev[0], prev[1], pair[1], pair[0]), 'Foam')
        prev = pair


def bank_wall(m, b, feature):
    top, L = 3.5, 7.0
    b('Dark', 0, .75, top/2-.4, L, .9, top+.8, ch=.02)                # solid core behind the blocks
    course = (top+.5)/TUNE['courses']
    for r in range(TUNE['courses']):
        z, lean = -.5+course*(r+.5), .05*(TUNE['courses']-r)
        cuts, x = [-L/2], -L/2
        x += TUNE['block']*(.55 if r % 2 else 1)*m.rnd.uniform(.85, 1.15)
        while x < L/2-.6:
            cuts.append(x)
            x += TUNE['block']*m.rnd.uniform(.8, 1.35)
        cuts.append(L/2)
        for x0, x1 in zip(cuts, cuts[1:]):
            if feature and r < 2 and abs((x0+x1)/2-1.9) < .9:
                continue
            proud = m.rnd.uniform(0, .1)
            b('Dark' if m.rnd.random() < .16 else 'Stone', (x0+x1)/2, .3-lean-proud/2, z,
              x1-x0-.05, .55+proud, course-.05, ch=.07)
    # turf lip: chunky tongues hanging over the blocks
    cuts = [-L/2]+[-L/2+L*(i+m.rnd.uniform(-.3, .3))/5 for i in range(1, 5)]+[L/2]
    for x0, x1 in zip(cuts, cuts[1:]):
        b('Grass', (x0+x1)/2, .75, top+.08, x1-x0+.06, 1.8+m.rnd.uniform(-.12, .12), .54, ch=.05)
        for k in range(2):                                            # tongues of turf over the stones
            b('Grass', x0+(x1-x0)*(.28+.44*k)+m.rnd.uniform(-.1, .1), -.1, top-.2, (x1-x0)*m.rnd.uniform(.22, .4), .2,
              m.rnd.uniform(.25, .6), ch=.06)
    if feature:
        for k in range(3):                                            # stepped buttress
            b('Stone', -2.1, -.16-.1*(2-k), .35+k*1.05, 1.05-.06*k, .8, 1.03, ch=.08)
        b('Dark', -2.1, -.1, 3.27, 1.2, .8, .26, ch=.07)
        b('Dark', 1.9, .5, .45, 1.8, .3, 1.7, ch=.02)                 # drain: dark recess, arch of stones
        for j in range(7):
            t = pi*j/6
            x, z = 1.9-cos(t)*.86, .78+sin(t)*.72
            b('Stone', x, .02, z, .42, .5, .42, ch=.08)
        for s in (-1, 1):
            b('Stone', 1.9+s*.9, .02, .15, .42, .5, .95, ch=.08)
        for i in (-1, 0, 1):
            b('Iron', 1.9+i*.36, .22, .45, .09, .09, 1.6, ch=.02)
    foam = [((-L/2+i*.5, -.18), (0, -1)) for i in range(15)]
    foam_edge(m, foam)


@piece('BankWall_A', 'Stone Dark Grass Foam', seed=4)
def wall_a(m, b):
    bank_wall(m, b, False)


@piece('BankWall_B', 'Stone Dark Grass Foam Iron', seed=9)
def wall_b(m, b):
    bank_wall(m, b, True)


def step(a, b, t):
    t = max(0, min(1, (t-a)/(b-a)))
    return t*t*(3-2*t)


def road_y(x):
    """Centre of the road leaving the barbican."""
    return 0 if x > -34 else -14*step(-34, -95, x)


def land_height(x, y):
    x = was(x)
    d = max(abs(x)-22, abs(y)-20, 0)
    roll = step(4, 40, d)*(1.1*sin(x*.071+1)*cos(y*.083)+.7*sin(x*.031-y*.047))
    low = -1.2+roll+2.2*step(30, 120, d)
    yard = (step(16, 21.5, x) if abs(y) < 14 else step(22.5, 26.5, x))*(1-step(31, 44, abs(y)))*(1-step(86, 100, x))
    lane = (1-step(5.5, 13, abs(y-road_y(x))))*step(-17, -21.5, x)*(1-step(-40, -75, x)*.999)
    w = max(yard, lane)
    return low*(1-w)-.12*w


@piece('Land', 'Grass Shade Road Dark Court', seed=31, recalc=False)
def land(m, b):
    near = lines(-20, 20, 5)
    ys = [-150, -122, -98, -78, -62, -50, -41, -34, -29, -24.5]+near+[24.5, 29, 34, 41, 50, 62, 78, 98, 122, 150]
    far = [x-END for x in (27, 32, 37, 43, 51, 61, 72, 84, 98, 122)]+[150]
    xs = [-x for x in far[::-1]]+lines(-MOAT, MOAT, 4.7)+far

    def paint(x, y, n):
        x = was(x)
        if 21 < x < 51.5 and abs(y) < 14.6 or -44 < x < -21 and abs(y-road_y(x)) < 9.8:
            return 'Court'                                             # ground seen through the openings: bright even in shade
        if x > 21 and x < 66 and abs(y) < 34 or x < -21 and x > -98 and abs(y-road_y(x)) < 14.2:   # wide, so no dark grass shows through the gate
            return 'Road'
        d = max(abs(x)-22, abs(y)-20)
        patch = sin(x*.11+1.3)*sin(y*.13+.4)+.5*sin(x*.05-y*.07)      # broad darker meadow patches, none by the moat
        return 'Shade' if (d > 14 and (n.y < -.09 or n.x > .12)) or (d > 24 and patch > .62) else 'Grass'
    # extra lines along the road so its edges are clean
    ys = sorted(set(ys+[-14.2, 14.2, -9.8, 9.8, -7, 7]))
    sheet(m, xs, ys, land_height, paint, skip=lambda x, y: abs(x) < MOAT and abs(y) < 20,
          bend=lambda x, y: road_y(was(x))*(1-step(8, 45, abs(y))))          # rows follow the road, so its edges stay clean
    # dark face down into the moat all round the hole, so no gap between towers and walls shows sky
    ring = [(x, -20) for x in xs if -MOAT <= x <= MOAT]+[(MOAT, y) for y in ys if -20 < y <= 20]
    ring += [(-x, -y) for x, y in ring]
    pairs = [(m.bm.verts.new((x, y, land_height(x, y))), m.bm.verts.new((x, y, -5.6))) for x, y in ring]
    for i, (a, c) in enumerate(pairs):
        a2, c2 = pairs[(i+1) % len(pairs)]
        f = m.face((a, a2, c2, c), 'Dark')
        f.normal_update()
        mid = f.calc_center_median()
        if f.normal.x*mid.x+f.normal.y*mid.y > 0:
            f.normal_flip()


@piece('Threshold', 'Stone Dark')
def threshold(m, b):
    b('Dark', 0, 0, -.6, 1.7, 13.4, .8)
    for i in range(7):
        b('Stone', 0, (i-3)*1.9, -.17, 1.8, 1.86, .26, ch=.05)


@piece('Pier', 'Stone Dark')
def pier(m, b):
    b('Dark', 0, 0, -.98, 2.0, 7.4, .5)
    for r in range(4):
        z, long = -1.75-r*1.02, 6.4+.22*r
        for i in range(3):
            shift = .3 if r % 2 else -.3
            w = long/3
            y0, y1 = -long/2+w*i, -long/2+w*(i+1)
            y0, y1 = (y0+shift if i else y0), (y1+shift if i < 2 else y1)
            b('Stone', 0, (y0+y1)/2, z, 1.45+.1*r, y1-y0-.04, .99, ch=.09)
        for s in (-1, 1):                                             # cutwater noses
            b('Dark', 0, s*(long/2+.18), z, .95+.08*r, .5, .97, ch=.2)


@piece('GatePost', 'Stone Dark Wood Iron')
def gate_post(m, b):
    b('Dark', 0, 0, -3.3, 1.9, 1.66, 4.3)
    b('Stone', 0, 0, -.55, 2.1, 1.7, 1.3, ch=.12)
    b('Stone', 0, 0, .5, 1.9, 1.6, .9, ch=.12)
    b('Wood', 0, 0, 4.7, 1.45, 1.3, 7.8, ch=.12)
    for z in (1.35, 4.2, 7.4):
        b('Iron', 0, 0, z, 1.58, 1.43, .42, ch=.05)
        for sx in (-1, 1):
            for sy in (-.38, .38):
                b('Iron', sx*.8, sy, z, .1, .18, .18, ch=.04)
    b('Dark', 0, 0, 8.75, 1.75, 1.6, .34, ch=.1)


@piece('ChainRing', 'Dark Iron')
def chain_ring(m, b):
    b('Dark', 0, 0, .36, .8, .62, .72, ch=.1)
    b('Iron', 0, 0, .7, .5, .4, .1, ch=.03)
    link(m, (0, 0, .9), .15, .22, .045, 'Iron', 'xz')


# SIGHT: the camera is 3.7 m up, 8.2 m behind the ball, and sees 10 degrees above the horizon. So from mid-bridge the tops
# that show behind the gatehouse are 9 to 12 m high at x = 36, and over the gatehouse (from the start) 12 to 17 m at x = 58.
def turned(m, slot, centre, size, yaw, ch=.08):
    """Chamfered box turned by yaw (radians) about its own centre."""
    verts = {v for f in chamfer_box(m, (0, 0, 0), size, ch, slot) for v in f.verts}
    c, s = cos(yaw), sin(yaw)
    for v in verts:
        x, y, z = v.co
        v.co = (centre[0]+x*c-y*s, centre[1]+x*s+y*c, centre[2]+z)


def drum(m, x, y, r, top, slot, slits=(), n=10, foot=-.4):
    """Round tower with a corbelled, battlemented crown, as in the concept."""
    tube(m, n, [(r*1.14, foot, 'Dark'), (r*1.1, foot+1.6, slot), (r, foot+2.2, slot), (r*.94, top-2.6, 'Dark'),
                (r*1.14, top-1.7, slot), (r*1.16, top-.2, 'Dark'), (r*1.16, top, 'Dark')], (x, y))
    for i in range(n):
        a = 2*pi*(i+.5)/n
        apo = r*1.16*cos(pi/n)
        turned(m, slot, (x+cos(a)*(apo-.3), y+sin(a)*(apo-.3), top+.55), (.75, r*.42, 1.2), a, .1)
        turned(m, 'Dark', (x+cos(a)*(r*1.0), y+sin(a)*(r*1.0), top-2.15), (.6, r*.2, .7), a, .08)     # corbels
        if cos(a) < .3:                                                                                  # stones that stand proud
            for _ in range(3):
                z = m.rnd.uniform(foot+3, top-4)
                w = r*(1-.06*(z-foot)/(top-foot))*cos(pi/n)
                turned(m, 'Dark' if m.rnd.random() < .5 else slot, (x+cos(a)*w, y+sin(a)*w, z), (.24, m.rnd.uniform(.7, 1.2), .5), a, .06)
    for z in slits:
        for i in range(n):
            a = 2*pi*(i+.5)/n
            if cos(a) < -.75:
                w = r*(1-.06*(z-foot)/(top-foot))*cos(pi/n)
                turned(m, 'Slit', (x+cos(a)*w, y+sin(a)*w, z), (.3, .5, 1.9), a, .05)
                turned(m, 'Dark', (x+cos(a)*w, y+sin(a)*w, z-1.1), (.6, .95, .26), a, .05)


def ward_wall(m, x, y0, y1, top, slot, stones=True):
    """Battlemented wall along Y, front toward -X."""
    mid, L = (y0+y1)/2, y1-y0
    chamfer_box(m, (x, mid, top/2-.2), (2.2, L, top+.4), .05, slot)
    chamfer_box(m, (x-.1, mid, .5), (2.5, L, 1.6), .1, 'Dark')
    chamfer_box(m, (x-.1, mid, top-.9), (2.7, L, .5), .1, 'Dark')
    n = max(2, round(L/2.1))
    for i in range(n):
        y = y0+L*(i+.5)/n
        chamfer_box(m, (x-1.0, y, top+.5), (.6, L/n*.58, 1.15), .1, slot)
        chamfer_box(m, (x-1.15, y, top-1.4), (.4, .4, .6), .06, 'Dark')
    if stones:
        for _ in range(round(L*.8)):
            chamfer_box(m, (x-1.12, m.rnd.uniform(y0+.8, y1-.8), m.rnd.uniform(1.8, top-2.2)),
                        (.2, m.rnd.uniform(.8, 1.4), .5), .06, 'Dark' if m.rnd.random() < .5 else slot)


@piece('Castle', 'Stone Dark Far Pale Slit Roof', seed=52)
def castle(m, b):
    # keep: plain wall in the middle (the clock and callouts sit in front of it), strong towers either side
    b('Far', 64, 0, 7, 12, 25, 14.8, ch=.15)
    b('Dark', 57.8, 0, 13.1, .7, 23, .5, ch=.1)
    for i in range(9):
        b('Far', 58.1, (i-4)*2.55, 14.9, .8, 1.5, 1.3, ch=.1)
    for s in (-1, 1):
        drum(m, 57, s*9.6, 3.6, 23, 'Far', (13.6,))
        drum(m, 71, s*13, 4.2, 26, 'Far')
        tube(m, 10, [(4.7, 26.2, 'Roof'), (.06, 33.5, 'Roof')], (71, s*13))
    # pale, bare forecourt wall: all that shows through the gate's openings
    b('Pale', 51.5, 0, 2.6, 1.2, 38, 6, ch=.1)
    b('Far', 51.4, 0, 5.8, 1.6, 38, .5, ch=.1)
    for i in range(15):
        b('Far', 51.4, (i-7)*2.5, 6.5, .8, 1.5, 1.0, ch=.1)
    for s in (-1, 1):
        ward_wall(m, 37, *sorted((s*15.5, s*47)), 6.9, 'Stone')           # inner wall: skyline beside the gatehouse
        drum(m, 35.5, s*26, 4.6, 19, 'Stone', (7.6, 13))                   # the two big towers that frame the gate
        drum(m, 38, s*47, 4.4, 10, 'Stone', (5.5,))
        tube(m, 10, [(5.3, 10.7, 'Roof'), (.06, 17.5, 'Roof')], (38, s*47))
        drum(m, 37, s*15.5, 2.6, 10.5, 'Stone', ())                         # inner gate towers
        b('Stone', 52, s*46, 3.3, 28, 2.2, 7)                            # side walls back to the keep
        b('Stone', 65, s*30, 3.3, 2.2, 32, 7)
        for i in range(12):
            b('Stone', 39.5+i*2.2, s*47, 7.3, 1.3, .6, 1.1)
