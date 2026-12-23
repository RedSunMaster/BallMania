"""Polar Shuffle, metres. +X points down the sheet."""
import math
import random
from kit_lib import Asset, Mesh, add_ring, cap, bridge, poly_ring, collision_box, chamfer_box
from props_palette import mi
from props_frost import ico

EXTRA_COLOURS = {
    'IceSnow': ((.72,.81,.92),.06,0,.8), 'IceSheet': ((.6,.85,.95),.03,0,.25),
    'IceBand1': ((.22,.51,.89),0,0,.35), 'IceBand2': ((.09,.62,.56),0,0,.35),
    'IceBand3': ((.48,.28,.84),0,0,.35), 'IceBerg': ((.75,.88,1),.07,.15,.5),
    'IceRock': ((.27,.265,.28),.1,0,.9), 'IceSea': ((.025,.09,.18),.05,.16,.55)}
EDGES = [(8,18,26,32,36),(7,15,23,28,32)]
ASSETS = []

def piece(key, **slots):
    def register(draw):
        name='SM_Fjord_'+key
        def build():
            m=Mesh(name,list(slots),seed=17)
            boxes=draw(m,random.Random(17)) or []
            return [m.finish(recalc=not key.startswith('Bands'))]+[collision_box(name,size,pos) for size,pos in boxes]
        ASSETS.append(Asset(name,build,{k:mi(v) for k,v in slots.items()}))
        return draw
    return register

def rect(m,a,b,l,r,z,slot):
    m.face(add_ring(m,[(a,l,z),(b,l,z),(b,r,z),(a,r,z)]),slot)

def slab(m,a,b,l,r,slot,side=None):
    size,pos=(b-a,r-l,1),((a+b)/2,(l+r)/2,-.5)
    chamfer_box(m,pos,size,.008,slot,side_slot=side)
    return [(size,pos)]

def crag(m,rng,cx,cy,rx,ry,steps,rock,snow,n=9,tilt=.06,base=0.):
    """Chunky faceted rock: irregular rings that step in at each ledge, snow on every ledge and on top.
    steps = [(top z, radius scale at that top, ledge inset)], from the foot up."""
    wob=[rng.uniform(.8,1.15) for _ in range(n)]
    lean=(rng.uniform(-tilt,tilt),rng.uniform(-tilt,tilt))
    def ring(k,z,jz=0.):
        pts=[]
        for i,w in enumerate(wob):
            a=math.tau*(i+.5)/n
            x,y=rx*k*w*math.cos(a),ry*k*w*math.sin(a)
            pts.append((cx+x,cy+y,z+(x*lean[0]+y*lean[1]+rng.uniform(-jz,jz) if z>base else 0.)))
        return add_ring(m,pts)
    low=ring(1.,base)
    cap(m,low,rock,up=False)
    for top,k,inset in steps:
        wob=[max(.72,min(1.22,w+rng.uniform(-.05,.05))) for w in wob]
        high=ring(k,top,(top-base)*.025)
        bridge(m,low,high,rock)
        if inset:
            low=add_ring(m,[(cx+(v.co.x-cx)*(1-inset),cy+(v.co.y-cy)*(1-inset),v.co.z+.03*(top-base)*rng.random()) for v in high])
            bridge(m,high,low,snow)
        else: low=high
    cap(m,low,snow,fill=True)

def curtain(m,rng,x0,x1,y0,y1,top,bottom,slot,bulge=.3,step=1.7,rows=3):
    """Faceted ice wall round a slab, straight at the top so the edge you see is the edge you fall off."""
    xs=max(1,round((x1-x0)/step)); ys=max(1,round((y1-y0)/step))
    out=[(x0+(x1-x0)*i/xs,y0,0,-1) for i in range(xs)]+[(x1,y0+(y1-y0)*i/ys,1,0) for i in range(ys)]
    out+=[(x1-(x1-x0)*i/xs,y1,0,1) for i in range(xs)]+[(x0,y1-(y1-y0)*i/ys,-1,0) for i in range(ys)]
    rings=[]
    for r in range(rows+1):
        z=top+(bottom-top)*r/rows
        rings.append(add_ring(m,[(x+nx*o,y+ny*o,z+(rng.uniform(-.22,.22) if 0<r<rows else 0))
            for x,y,nx,ny in out for o in [-.02 if r==0 else rng.uniform(-bulge,bulge*.15)]]))
    for a,b in zip(rings,rings[1:]): bridge(m,a,b,slot)
    cap(m,rings[0],slot,fill=True)
    cap(m,rings[-1],slot,up=False,fill=True)

@piece('Snow',Snow='IceSnow')
def snow(m,rng):
    for i in range(32):
        ico(m,(-21.94,i-15.5,-.45),(.16,.7,.42),'Snow',rnd=rng,jitter=.05)
    return slab(m,-22,0,-16,16,'Snow')

@piece('Ice',Ice='IceSheet',Side='IceBerg')
def ice(m,rng):
    for i in range(42):
        x,y=rng.uniform(0,30),rng.uniform(-15,15)
        m.face(add_ring(m,[(x,y,.002),(x+1.5,y+.4,.002),(x+.6,y+.2,.002)]),'Side')
    curtain(m,rng,29.5,31.98,-15.98,15.98,-.9,-3.45,'Side')
    return slab(m,0,32,-16,16,'Ice','Side')

@piece('Strip',Snow='IceSnow',Ice='IceSheet',Side='IceBerg')
def strip(m,rng):
    slab(m,-22,0,0,6,'Snow')
    slab(m,0,32,0,6,'Ice','Side')
    curtain(m,rng,29.5,31.98,.02,5.98,-.9,-3.45,'Side')
    return [((54,6,1),(5,3,-.5))]

@piece('Floe',Ice='IceSheet',Crack='CandyRed',Band='Gold',Side='IceBerg')
def floe(m,rng):
    # wandering red crack along the near edge, no straight dashes
    pts=[(rng.uniform(.03,.2),-16+i) for i in range(33)]
    for (a,y),(b,z) in zip(pts,pts[1:]):
        m.face(add_ring(m,[(a-.03,y,.026),(a+.09,y,.026),(b+.09,z,.026),(b-.03,z,.026)]),'Crack')
    rect(m,3.86,4,-16,16,.024,'Band')
    curtain(m,rng,.02,3.99,-15.99,15.99,-.9,-3.45,'Side')
    return slab(m,0,4,-16,16,'Ice','Side')

def overlay(short):
    @piece('BandsShort' if short else 'BandsLong',Line='CandyRed',B1='IceBand1',B2='IceBand2',
           B3='IceBand3',B5='Gold',Num='MilkWhite')
    def paint(m,rng):
        rect(m,-.2,.2,-16,16,.012,'Line')
        edges=EDGES[short]
        for n,a,b in zip((1,2,3,5),edges,edges[1:]):
            rect(m,a,b,-16,16,.012,'B'+str(n))
            for j in range({2:1,3:2}.get(n,0)):
                rect(m,a+.1+j*.17,a+.17+j*.17,-16,16,.02,'Num')
            for y in range(-12,13,6):
                x=(a+b)/2
                if n==1:
                    rect(m,x-1.02,x+1.34,y-.2,y+.2,.022,'Num')
                    rect(m,x-1.34,x-1.02,y-.74,y+.74,.022,'Num')
                    m.face(add_ring(m,[(x+.53,y+.72,.022),(x+.98,y+.72,.022),
                                       (x+1.34,y+.2,.022),(x+.86,y+.2,.022)][::-1]),'Num')
                    continue
                for k in {2:'abged',3:'abgcd',5:'afgcd'}[n]:
                    if k in 'agd':
                        u=x+1.18*(1-'agd'.index(k))
                        rect(m,u-.16,u+.16,y-.77,y+.77,.022,'Num')
                    else:
                        u=x+(.59 if k in 'bf' else -.59)
                        v=y+(-.61 if k in 'bc' else .61)
                        rect(m,u-.43,u+.43,v-.16,v+.16,.022,'Num')
overlay(False)
overlay(True)

@piece('Bank',Snow='IceSnow',Ice='IceBerg')
def bank(m,rng):
    """4 m of soft snow ridge on a deep ice wall. Both ends are the same shape, so pieces join without a seam.
    The inner foot stays at .92 (17 cm over the ice) and the ridge is under 1.2 m high."""
    prof=[(-.92,-.02),(-.8,.34),(-.52,.8),(-.12,1.02),(.3,.95),(.68,.62),(.9,.1)]     # (y, z), inner to outer
    deep=[(.98,-.55),(1.05,-1.7),(.9,-3.45),(-.75,-3.45)]                                             # ice, outer face only
    N=6
    def row(i):
        r=random.Random(91+(i%N))
        a=[(y+(r.uniform(-.07,.07) if 0<k<6 else 0),z+(r.uniform(-.13,.13) if 0<k<6 else 0)) for k,(y,z) in enumerate(prof)]
        b=[(y+(r.uniform(-.2,.12) if k<3 else 0),z+r.uniform(-.12,.12)*(k<2)) for k,(y,z) in enumerate(deep)]
        x=-2+4*i/N
        return add_ring(m,[(x+(r.uniform(-.12,.12) if 0<i<N else 0),y*side,z) for y,z in a+b])
    side=1
    rows=[row(i) for i in range(N+1)]
    for a,b in zip(rows,rows[1:]):
        for k in range(len(a)-1): m.face((a[k],b[k],b[k+1],a[k+1]),'Snow' if k<6 else 'Ice')
        m.face((a[-1],b[-1],b[0],a[0]),'Ice')
    for r in (rows[0],rows[-1]): cap(m,r,'Snow',fill=True)

@piece('FlagPole',Wood='DockWood')
def pole(m,rng):
    chamfer_box(m,(0,0,2),(.13,.13,4),.025,'Wood')

@piece('Pennant',Cloth='CandyRed',Trim='Cream')
def flag(m,rng):
    for i in range(6):
        def row(j):
            return [(j*.2,[0,.09,.12,.05,-.06,-.09,0][j]+dy,-.4+dz*max(.025,1-j/6)) for dy,dz in ((-.015,-.4),(.015,-.4),(.015,.4),(-.015,.4))]
        a,b=add_ring(m,row(i)),add_ring(m,row(i+1))
        bridge(m,a,b,'Trim' if i in (1,3) else 'Cloth')
        if not i: cap(m,a,'Cloth',up=False)
        if i==5: cap(m,b,'Cloth')

@piece('Chunk',Ice='IceBerg')
def chunk(m,rng):
    """Flat broken plate of ice."""
    n=8
    k=[rng.uniform(.82,1.12) for _ in range(n)]
    def ring(s,z): return add_ring(m,[(1.55*s*k[i]*math.cos(math.tau*i/n),1.3*s*k[i]*math.sin(math.tau*i/n),z+rng.uniform(-.03,.03)) for i in range(n)])
    rs=[ring(.72,-.55),ring(1,-.05),ring(.97,.32),ring(.8,.5)]
    cap(m,rs[0],'Ice',up=False,fill=True)
    for a,b in zip(rs,rs[1:]): bridge(m,a,b,'Ice')
    cap(m,rs[-1],'Ice',fill=True)

@piece('Stone',Rock='IceRock',Trim='MilkWhite',Cap='MilkWhite')
def stone(m,rng):
    """Curling stone, 0.8 m wide, 0.47 m high. 'Cap' is tinted with its owner's colour in the game."""
    n=20
    def ring(r,z): return add_ring(m,[(r*math.cos(math.tau*i/n),r*math.sin(math.tau*i/n),z) for i in range(n)])
    prof=[(.30,0,'Rock'),(.375,.035,'Rock'),(.40,.085,'Rock'),(.40,.125,'Trim'),(.40,.165,'Rock'),(.375,.215,'Rock'),(.335,.24,'Cap'),(.325,.275,'Cap'),(.30,.29,'Cap')]
    rs=[ring(r,z) for r,z,_ in prof]
    cap(m,rs[0],'Rock',up=False)
    for i,(a,b) in enumerate(zip(rs,rs[1:])): bridge(m,a,b,prof[i][2])
    cap(m,rs[-1],'Cap')
    # handle: a post at the back and a chunky grip running forward
    chamfer_box(m,(-.13,0,.33),(.09,.09,.12),.02,'Cap')
    chamfer_box(m,(.02,0,.42),(.40,.10,.10),.03,'Cap')

@piece('Berg',Berg='IceBerg')
def berg(m,rng):
    """Broad iceberg: a leaning peak, a shoulder and a low shelf."""
    crag(m,rng,.5,.2,2.9,2.5,[(3.4,.93,.12),(7.2,.62,.1),(9.7,.3,0)],'Berg','Berg',n=8,tilt=.3)
    crag(m,rng,-1.7,-1.1,2.1,2.0,[(2.6,.92,.15),(4.9,.6,0)],'Berg','Berg',n=7,tilt=.3)
    crag(m,rng,.2,1.7,3.2,2.0,[(.9,1.02,.1),(1.5,.8,0)],'Berg','Berg',n=9,tilt=.05)

@piece('Cliff',Rock='IceRock',Snow='IceSnow')
def cliff(m,rng):
    """60 m of fjord wall, a snowy shore along its foot (+X). Shore top is 4.0 m above the foot."""
    for cy,cx,rx,ry,h in ((-23,-1.5,8,9.5,17),(-11.5,-3,9,10,27),(1,-1,8,8.5,20),(11,-3.5,9.5,10,30),(23,-1.5,8,10,21)):
        a,b=rng.uniform(.36,.46),rng.uniform(.68,.8)
        crag(m,rng,cx,cy,rx,ry,[(h*a,.95,.16),(h*b,.78,.14),(h,.6,.12)],'Rock','Snow',n=9)
    for cy,cx,rx,ry,h in ((-17,5,4,5,9),(6,5.5,4.5,4.5,11),(18,4.5,4,5.5,7.5)):
        crag(m,rng,cx,cy,rx,ry,[(h*.6,.93,.14),(h,.7,0)],'Rock','Snow',n=7)
    for cy,rx,ry in ((-20,15.5,13),(-1,17.5,14),(19,15,13)):
        crag(m,rng,0,cy,rx,ry,[(3.1,1.,.03),(4.0,.95,0)],'Rock','Snow',n=12,tilt=.0)

@piece('Sea',Water='IceSea')
def sea(m,rng):
    cap(m,add_ring(m,poly_ring(64,150,150,0)),'Water',fill=True)


