"""Gate Crashers. X along bridge, metres. All gate parts visual only."""
from kit_lib import Asset, Mesh, chamfer_box, collision_box
from props_castle import tube, link, extrude
from math import sin, cos, pi
from props_palette import mi

TUNE = dict(planks=16, links=25, facets=12)
PALETTE = dict(Stone='CastleStone', Dark='CastleStoneDark', Roof='CastleRoof',
               Trim='CastleTrim', Rim='Sun', Wood='DockWoodDark', Light='DockWood',
               Frame='DockWoodDark', Body='DockWoodDark', Spike='Iron', Iron='Iron', Water='CastleMoat',
               Grass='IslandGrass', Earth='IslandGrassDark', Blue='DuelBlue', Red='DuelRed')
ASSETS = []
NO_COLLISION = []


def piece(key, slots, hull=None):
    name = 'SM_GC_' + key
    colours = {s: mi(PALETTE[s]) for s in slots.split()}
    if not hull:
        NO_COLLISION.append(name)

    def register(draw):
        def build():
            m = Mesh(name, list(colours), seed=805)
            def box(slot, x, y, z, a, b, c):
                chamfer_box(m, (x,y,z), (a,b,c), min(.035,a*.18,b*.18,c*.18), slot)
            draw(m, box)
            return [m.finish()] + ([collision_box(name, *hull)] if hull else [])
        ASSETS.append(Asset(name, build, colours))
        return draw
    return register


@piece('BridgeDeck','Wood Light Frame Iron', ((4,12,.22),(0,0,-.11)))
def deck(m,b):
    d = 4/TUNE['planks']
    for i in range(TUNE['planks']):
        b('Light' if i in (3,10) else 'Wood',-2+d*(i+.5),0,-.11,d,12,.22)
    for s in (-1,1):
        b('Frame',0,s*4,-.46,4,.48,.5)
        for x in (-1.5,1.5):
            b('Iron',x,s*4,-.46,.18,.52,.54)


@piece('Parapet','Stone Dark', ((4,.4,.6),(0,0,.3)))
def parapet(m,b):
    b('Dark',0,0,.09,4,.39,.18)
    for i in range(5):
        b('Stone',i*.8-1.6,0,.39,.798,.4,.42)


def tower(m,b,y,r,h,colour,foot=0):
    tube(m,TUNE['facets'],[(r*1.12,foot,'Dark'),(r*1.12,foot*.12,'Dark')]*(foot<0)+[(r,0,'Dark'),(r,.08*h,'Stone'),(.91*r,.65*h,'Dark'),
        (r,.68*h,'Stone'),(r,.74*h,'Roof'),(.04,h,'Roof')],(0,y))
    for s in (-1,1):
        b(colour,s*r*.96,y,h*.48,.07,r*.82,h*.28)
        b('Dark',s*r,y,h*.62,.13,r,.14)
        b('Stone',s*r,y,h*.49,.05,r*.16,h*.15)
        b('Stone',s*r,y,h*.51,.06,r*.52,.14)


def house(key,r,h,col):
    @piece(key,'Stone Dark Roof '+col)
    def build(m,b):
        for s in (-1,1):
            tower(m,b,s*(6.5+r),r,h,col,-5.35)
        # Abutment under the deck end: nothing hangs in the air above the moat
        b('Dark',0,0,-3.1,1.5,2*(6.5+r),4.6)
        b('Stone',0,0,6.85,1,13.2,1.7)
        b('Dark',0,0,6.15,1.12,13,.3)
        for i in range(-6,7):
            b('Stone',0,i,8,1,.56,.6)
            b('Dark',0,i,7,1.03,.27,.58)
house('Gatehouse',.75,12,'Blue')
house('Barbican',.25,10,'Red')


@piece('Tower','Stone Dark Roof Red')
def outer(m,b):
    tower(m,b,0,3,15,'Red')


@piece('Curtain','Stone Dark')
def curtain(m,b):
    b('Stone',0,0,4,1,20,8)
    b('Dark',0,0,7.8,1.2,20,.4)
    for i in range(16):
        b('Stone',0,(i-7.5)*1.25,8.5,1,.7,1)
        b('Dark',0,(i-7.5)*1.25,6.5,1.04,.24,.76)


@piece('FrameWall','Body Trim Iron')
def wall(m,b):
    # Only long pieces along Y: the Blueprint stretches this segment sideways
    for i in range(8):
        b('Body',0,0,.52+i*.565,.44 if i%2 else .5,1,.54)
    for z in (1.08,2.78,4.02):
        b('Iron',0,0,z,.57,1,.13)
    for z in (.11,4.88):
        b('Trim',0,0,z,.6,1,.22)


@piece('FrameCap','Spike Trim')
def cap(m,b):
    b('Trim',0,0,.08,.6,1,.16)
    for i in (-1,0,1):
        b('Spike',0,i*.33,.28,.13,.13,.3)
        tube(m,4,[(.13,.42,'Spike'),(.005,.8,'Spike')],(0,i*.33))


CROWN, RISE = 2.5, .58   # the arch's top is the 2.5 m the referee judges, not 0.58 m above it


def opening(kind,w,lo,hi):
    @piece('Frame'+kind,'Body Trim Rim')
    def frame(m,b):
        side = hi
        if kind=='Arch':
            side = CROWN-RISE
            half = [pi*j/16 for j in range(17)]
            arc = [(-cos(t),side+RISE*sin(t)) for t in half]
            axes=((0,0,0),(0,1,0),(0,0,1),(1,0,0))
            body=[(-cos(t),side+(RISE+.05)*sin(t)) for t in half]   # behind the rim, never level with it
            extrude(m,body+[(1,4.99),(-1,4.99)],*axes,-.24,.24,'Body')
            for grow,deep,slot in ((.12,.32,'Rim'),(.27,.285,'Trim')):
                band=[(-cos(t)*(1+min(grow,.12)),side+(RISE+grow)*sin(t)) for t in reversed(half)]
                extrude(m,arc+band,*axes,-deep,deep,slot)
        else:
            b('Body',0,0,(5+hi)/2+.02,.48,w,4.96-hi)
            b('Body',0,0,lo/2-.02,.48,w,lo-.04)
            b('Rim',0,0,lo-.06,.64,w+.24,.12)
            b('Rim',0,0,hi+.06,.64,w+.24,.12)
            b('Trim',0,0,.11,.6,w,.22)
        b('Trim',0,0,4.88,.6,w,.22)
        for s in (-1,1):
            b('Rim',0,s*(w/2+.06),(lo+side)/2,.64,.12,side-lo)
    @piece('Portcullis'+kind,'Iron')
    def grid(m,b):
        for i in range(6):
            y = (i-2.5)*(w-.17)/5
            b('Iron',0,y,(hi-lo+.2)/2,.1,.1,hi-lo-.2)
            tube(m,4,[(.005,0,'Iron'),(.085,.22,'Iron')],(0,y))
        for i in range(4):
            b('Iron',0,0,.38+i*.55,.14,w,.09)
opening('Arch',2,0,2.5)
opening('Window',1.6,1.4,3.6)


@piece('Chain','Iron')
def chain(m,b):
    for i in range(TUNE['links']):
        link(m,(0,0,-.25-i*9.5/(TUNE['links']-1)),.12,.215,.035,'Iron','xz' if i%2 else 'yz')


@piece('Moat','Water')
def moat(m,b):
    b('Water',0,0,-.1,60,40,.2)
    for i in range(280):
        b('Water',m.rnd.uniform(-29,29),m.rnd.uniform(-19,19),0,m.rnd.uniform(.3,1.7),.15,m.rnd.uniform(.04,.14))


@piece('Bank','Earth Grass')
def bank(m,b):
    b('Earth',0,0,1.8,40,3,3.6)
    b('Grass',0,0,3.8,40,3.1,.4)
    for i in range(100):
        h=m.rnd.uniform(.25,1)
        b('Grass',m.rnd.uniform(-19.9,19.9),-m.rnd.uniform(1.6,2),h/2,.09,.09,h)

