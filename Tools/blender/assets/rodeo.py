"""Rodeo pack. Metres, +X forward, fence along Unreal +Y."""
from math import sin, cos, pi
from kit_lib import *
from props_critter import ell, slab, limb, mi, hullp, eye

TUNE = dict(seed=926, radius=24, facets=64)
EXTRA_COLOURS = {'RodeoBull': ((0.1, 0.06, 0.04), 0.08, 0.1, 1.0),
 'RodeoBullLight': ((0.32, 0.2, 0.12), 0.08, 0, 1.0),
 'RodeoDirt': ((0.72, 0.55, 0.36), 0.18, 0, 1.0),
 'RodeoDirtDark': ((0.38, 0.25, 0.15), 0.08, 0, 1.0),
 'RodeoEye': ((1, 0.35, 0.05), 0.08, 3, 1.0),
 'RodeoLine': ((1, 0.2, 0.05), 0.08, 2.5, 1.0),
 'RodeoPaper': ((0.9, 0.8, 0.58), 0.08, 0, 1.0),
 'RodeoRag': ((0.85, 0.06, 0.04), 0.08, 0.3, 1.0),
 'RodeoRock': ((0.7, 0.32, 0.18), 0.2, 0, 1.0),
 'RodeoRoof': ((0.6, 0.2, 0.15), 0.08, 0, 1.0)}
VARIATION_SCALE = {'RodeoDirt':400,'RodeoRock':900}
NO_COLLISION = ['SM_Rodeo_Fence',
 'SM_Rodeo_Gate',
 'SM_Rodeo_RagSquare',
 'SM_Rodeo_RagPennant',
 'SM_Rodeo_BullBody',
 'SM_Rodeo_BullBodyStar',
 'SM_Rodeo_BullHead',
 'SM_Rodeo_BullLeg',
 'SM_Rodeo_BullTail',
 'SM_Rodeo_ChargeLine',
 'SM_Rodeo_Poster',
 'SM_Rodeo_Stand',
 'SM_Rodeo_Cactus',
 'SM_Rodeo_Mesa']
ASSETS = []

def register(key, **slots):
    name = 'SM_Rodeo_'+key
    def create():
        m = Mesh(name,list(slots),seed=TUNE['seed'])
        col = []
        def box(c,s,slot,bevel=.025):
            chamfer_box(m,c,s,min(bevel,min(s)*.22),slot)
        def star(x,y,z,r,slot):
            for i in range(5):
                a=i*2*pi/5
                slab(m,[(x+sin(t)*d,y,z+cos(t)*d) for t,d in
                        [(a-.63,r*.45),(a,r),(a+.63,r*.45),(a+pi,r*.25)]],(0,1,0),.015,slot)
        if key=='Ground':
            r=TUNE['radius']
            limb(m,[(0,0,-1),(0,0,0)],[r,r],'Dirt',TUNE['facets'])
            col=[collision_box(name,(48,48,1),(0,0,-.5))]
            for i in range(150):
                a=i*2.4
                d=m.rnd.uniform(20,23.5)
                ell(m,(d*cos(a),d*sin(a),0),(.38,.17,.034),'DirtDark',6,3)
        elif key in ('Fence','Gate'):
            gate=key=='Gate'
            h=1.5 if gate else 1.3
            box((0,0,h/2),(.22,.22,h),'Wood' if gate else 'WoodDark')
            for z in (.28,.69,1.11):
                box((.06,-2,z),(.11,4,.16),'Wood')
            if gate:
                limb(m,[(.14,0,.25),(.14,-4,1.16)],[.09,.09],'Wood',4)
                for z in (.3,1.1): box((0,0,z),(.26,.25,.12),'Iron')
        elif key=='Post':
            limb(m,[(0,0,0),(0,0,2.05)],[.25,.22],'WoodDark',10)
            box((0,0,2.1),(.74,.65,.2),'WoodDark')
            limb(m,[(0,0,1),(.49,0,1),(.49,0,1.12)],[.05]*3,'Iron')
            col=collision_hulls(name,[sum([poly_ring(12,.25,.25,z) for z in (0,2.2)],[])])
        elif key=='Bale':
            box((0,0,.5),(1.6,.98,.98),'Straw',.09)
            for x in (-.48,.48): box((x,0,.5),(.05,1,1),'Twine')
            col=[collision_box(name,(1.6,1,1),(0,0,.5))]
        elif key.startswith('Rag'):
            limb(m,[(0,0,0),(.075,0,.07),(.15,0,0),(.075,0,-.07),(0,0,0)],[.024]*5,'Rag')
            if key=='RagSquare':
                for i in range(4):
                    x=.15+i*.15
                    y=(i%2)*.05
                    slab(m,[(x,y,0),(x+.15,.05-y,.02),(x+.15,.05-y,-.48),(x,y,-.5)],(0,1,0),.02,'Rag')
            else:
                slab(m,[(.15,0,.03),(.85,0,-.21),(.15,0,-.5)],(0,1,0),.03,'Rag')
                for y in (-.035,.035): star(.35,y,-.22,.145,'Star')
        elif key.startswith('BullBody'):
            ell(m,(0,0,.45),(1.3,.65,.65),'Hide',12,6)
            ell(m,(.63,0,.6),(.66,.64,.55),'Hide',10,5)
            ell(m,(0,0,.12),(.95,.5,.27),'Belly')
            for y in (-.64,.64):
                if key.endswith('Star'): star(-.12,y,.45,.26,'Mark')
                else: box((-.12,y,.45),(.34,.045,.34),'Mark')
        elif key=='BullHead':
            head(m)
        elif key=='BullLeg':
            limb(m,[(0,0,.26),(0,0,0),(-.04,0,-.36),(0,0,-.67)],[.12,.21,.16,.12],'Hide')  # thigh runs up inside the body
            box((.04,0,-.7),(.38,.3,.2),'Hoof')
        elif key=='BullTail':
            limb(m,[(0,0,0),(-.28,0,-.26),(-.38,0,-.55)],[.06,.045,.035],'Hide')
            ell(m,(-.38,0,-.55),(.09,.09,.14),'Hide')
        elif key=='ChargeLine':
            for x in (0,.5):
                for y in (-.6,.6):
                    m.one_sided([(x,y,.02),(x+.18,y,.02),(x+.5,0,.02),(x+.32,0,.02)],'Line',(0,0,1))
        elif key=='Poster':
            slab(m,[(0,y,z) for y,z in [(-.4,-.42),(-.33,-.5),(.4,-.5),(.4,.43),(.32,.5),(-.4,.5)]],(1,0,0),.025,'Paper')
        elif key=='Stand':
            for i in range(4):
                box((-.5-i,0,.3*(i+1)),(1,8,.6*(i+1)),'Wood')
            for y in (-3.8,3.8):
                for x in (-.25,-3.75): box((x,y,2.4),(.2,.2,4.8),'WoodDark')
            for j in range(16): box((-2,j*.5-3.75,4.85),(4.8,.495,.16),'Roof')
        elif key=='Cactus':
            limb(m,[(0,0,0),(0,0,2.85),(0,0,3)],[.22,.22,.08],'Cactus',8)
            for s in (-1,1):
                z=1.4+s*.35
                limb(m,[(0,0,z),(0,s*.61,z),(0,s*.81,z+.2),(0,s*.81,z+.94),(0,s*.81,z+1.04)],[.16]*4+[.05],'Cactus')
        elif key=='Mesa':
            limb(m,[(0,0,z) for z in (0,5,6,15,16,18)],[15,12,9,8,9,8],'Rock',10)
        return [m.finish(triangulate=True)] + col
    ASSETS.append(Asset(name,create,{k:mi(v) for k,v in slots.items()}))



register('Ground',Dirt='RodeoDirt',DirtDark='RodeoDirtDark')
register('Fence',Wood='DockWood',WoodDark='DockWoodDark')
register('Gate',Wood='DockWood',Iron='Iron')
register('Post',WoodDark='DockWoodDark',Iron='Iron')
register('Bale',Straw='Straw',Twine='Rope')
register('RagSquare',Rag='RodeoRag')
register('RagPennant',Rag='RodeoRag',Star='Gold')
for part in ('BullBody','BullBodyStar'):
    register(part,Hide='RodeoBull',Belly='RodeoBullLight',Mark='Gold')
register('BullHead',Hide='RodeoBull',Horn='Cream',Ring='Brass',Eye='RodeoEye',Nose='RodeoBullLight',Brow='RodeoBull',Pupil='RodeoBull')
register('BullLeg',Hide='RodeoBull',Hoof='RodeoDirtDark')
register('BullTail',Hide='RodeoBull')
register('ChargeLine',Line='RodeoLine')
register('Poster',Paper='RodeoPaper')
register('Stand',Wood='DockWood',WoodDark='DockWoodDark',Roof='RodeoRoof')
register('Cactus',Cactus='Hedge')
register('Mesa',Rock='RodeoRock')


# Adapted from the kit critter head, with no collision and a hanging frontal ring.
def head(m):
    ell(m, (0.0, 0, 0.0), (0.3, 0.3, 0.32), "Hide", seg=8, rings=4)          # neck collar
    # skull: a chunky wedge, wide at the top
    hullp(m, [(0.05, y, z) for y in (-0.3, 0.3) for z in (-0.22, 0.3)]
          + [(0.5, y, z) for y in (-0.27, 0.27) for z in (-0.25, 0.25)]
          + [(0.3, y, 0.36) for y in (-0.2, 0.2)], "Hide")
    # wide muzzle
    ell(m, (0.6, 0, -0.18), (0.22, 0.27, 0.2), "Nose", seg=8, rings=4)
    for sy in (1, -1):
        ell(m, (0.78, sy * 0.1, -0.12), (0.03, 0.05, 0.06), "Pupil", seg=6, rings=3)
    # brass nose ring hanging from the septum
    n = 8
    pts = [(0.8, 0.1 * math.sin(2 * math.pi * i / n), -0.26 + 0.1 * math.cos(2 * math.pi * i / n))
           for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]):
        limb(m, [a, b], [0.022, 0.022], "Ring", n=4)
    # wide horns: out sideways, then up and forward
    for sy in (1, -1):
        limb(m, [(0.25, sy * 0.22, 0.22), (0.28, sy * 0.48, 0.24), (0.33, sy * 0.66, 0.38), (0.45, sy * 0.72, 0.56)],
             [0.11, 0.09, 0.06, 0.015], "Horn", n=6)
        # ears under the horns
        hullp(m, [(0.15, sy * 0.28, 0.05), (0.25, sy * 0.28, 0.1), (0.2, sy * 0.5, 0.0), (0.18, sy * 0.47, -0.06),
                  (0.2, sy * 0.3, 0.02)], "Hide")
        # eyes and angry brows slanting down toward the middle
        eye(m, (0.47, sy * 0.2, 0.1), 0.075, sy * 35, "Eye", "Pupil", pr=0.55)
        hullp(m, [(0.48, sy * 0.08, 0.2), (0.54, sy * 0.1, 0.2), (0.48, sy * 0.3, 0.3), (0.52, sy * 0.3, 0.3),
                  (0.46, sy * 0.08, 0.15), (0.46, sy * 0.3, 0.25)], "Brow")

