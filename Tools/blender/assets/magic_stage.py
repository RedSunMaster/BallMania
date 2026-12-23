"""Hey Presto. Metres, +Y faces the audience before FBX conversion."""
from math import sin, cos, tau
from kit_lib import Asset, Mesh, chamfer_box, collision_hulls

TUNE = dict(facets=32, hole=1.5)
EXTRA_COLOURS = {
    'StageBoards': ((.78,.66,.5),.12,0,.65),
    'StageVelvet': ((.4,.03,.06),.04,.2,.9),
    'StageWater': ((.1,.55,.6),.04,.3,.3),
    'StageRim': ((.2,.9,.85),0,2,.4),
    'StageSpot': ((1,.92,.6),0,1.5,.4),
    'StageWand': ((.03,.03,.04),0,0,.3),
    'StageSparkle': ((1,.8,.25),0,4,.4),
    'StagePuff': ((.85,.8,.95),0,.4,.6)}
VARIATION_SCALE = {'StageBoards':250}
NO_COLLISION = ['SM_Stage_TrapRim','SM_Stage_Water','SM_Stage_Water12','SM_Stage_Curtain',
 'SM_Stage_Leg','SM_Stage_Proscenium','SM_Stage_Footlight','SM_Stage_Spot','SM_Stage_Wand',
 'SM_Stage_Sparkle','SM_Stage_Hat','SM_Stage_Seats']
ASSETS = []

def piece(key, **slots):
    def build():
        name = 'SM_Stage_'+key
        m = Mesh(name,slots,10)
        hulls = []
        def box(s,x,y,z,w,d,h,c=.035):
            chamfer_box(m,(x,y,z),(w,d,h),min(c,w*.2,d*.2,h*.2),s)
        def prism(s,pts,z,h,solid=False,vertical=False):
            rings = [[(x,t,y) if vertical else (x,y,t) for x,y in pts] for t in (z,z+h)]
            if solid:
                hulls.append(sum(rings,[]))
            a,b = [[m.bm.verts.new(p) for p in r] for r in rings]
            m.face(a,s)
            m.face(b[::-1],s)
            for i in range(len(a)):
                m.face([a[i-1],a[i],b[i],b[i-1]],s)
        def circle(r,x=0,y=0,n=32,star=False):
            return [(x+cos(i*tau/n)*r*f,y+sin(i*tau/n)*r*f)
                    for i in range(n) for f in [(.32 if star is True else star) if star and i%2 else 1]]
        def band(s,a,b,z,h,solid=False):
            for i in range(len(a)):
                prism(s,[a[i-1],a[i],b[i],b[i-1]],z,h,solid)
        if key in ('Floor','Wing'):
            def board(l,r,b,t):
                prism('Boards',[(l,b),(r,b),(r,t),(l,t)],-1.5,1.5,True)
            if key=='Floor':
                board(-18,18,-11,-4)
                board(-18,18,0,11)
                for l,r in [(-18,-12),(-8,8),(12,18)]:
                    board(l,r,-4,0)
                for x in [-10,10]:
                    outer=[(x+2*u/max(abs(u),abs(v)),-2+2*v/max(abs(u),abs(v)))
                           for u,v in circle(1,n=TUNE['facets'])]
                    band('Boards',circle(TUNE['hole'],x,-2,TUNE['facets']),outer,-1.5,1.5,True)
                x,w=0,36
            else:
                board(0,6,-11,11)
                x,w=3,6
            for i in range(1,22):
                box('Trim',x,i-11,.001,w,.012,.002)
            for z in [-.12,-1.32]:
                box('Trim',x,11,z,w,.06,.1)
        elif key=='TrapRim':
            band('Rim',circle(1.5),circle(1.8),0,.02)
        elif key=='Tank':
            prism('Glass',[(-18,5.9),(18,5.9),(18,6),(-18,6)],-2.5,2.5,True)
            for side in [-1,1]:
                box('Glass',side*17.95,3,-1.25,.1,6,2.5)
            for i in range(-18,19,4):
                box('Frame',i,5.95,-1.25,.15,.2,2.5)
            for z in [-.08,-2.42]:
                box('Frame',0,5.95,z,36,.2,.16)
        elif key.startswith('Water'):
            w=36 if key=='Water' else 12
            box('Water',0,0,-.05,w,6,.1)
            for i in range(w*2):
                x,y=m.rnd.uniform(1-w/2,w/2-1),m.rnd.uniform(-2.7,2.7)
                prism('Water',[(x-.6,y),(x,y+.13),(x+.68,y),(x,y-.14)],-.01,m.rnd.uniform(.03,.09))
        elif key in ('Curtain','Leg'):
            w=40 if key=='Curtain' else 3
            for i in range(w*2):
                x=i*.5-w/2+.25
                prism('Velvet',[(x+.34*u,.42*v) for u,v in circle(1,n=10)],0,14)
                if key=='Curtain':
                    box('Fringe',x,.41,12.6-.5*cos(tau*x/8),.53,.1,.24)
        elif key=='Proscenium':
            for x in [-21.25,21.25]:
                box('Gold',x,0,8,1.5,1.5,16,.2)
                box('Velvet',x,.76,8,.8,.1,14)
            box('Gold',0,0,14.7,44,1.5,1.2,.18)
            prism('Gold',circle(1.5,0,14.5,24,True),.76,.25,vertical=True)
        elif key=='Footlight':
            for x in [-1.5,-.5,.5,1.5]:
                prism('Brass',circle(.36,x,0,10),0,.18)
                prism('Lamp',circle(.24,x,0,10),.18,.19)
        elif key=='Spot':
            for s,r,z in [('Rim',1.5,.01),('Spot',1.44,.012)]:
                m.one_sided([(x,y,z) for x,y in circle(r)],s,(0,0,1))
            prism('Rim',circle(.65,n=10,star=True),.013,.001)
        elif key=='Wand':
            for x,w,s in [(0,4.6,'Wand'),(-2.65,.7,'Tip'),(2.65,.7,'Tip')]:
                box(s,x,0,0,w,.4,.4,.09)
            prism('Star',[(3.35+u,v) for u,v in circle(.95,n=10,star=.45)],-.12,.24,vertical=True)
        elif key=='Sparkle':
            prism('Sparkle',circle(.1,n=8,star=True),-.01,.02,vertical=True)
        elif key=='Hat':
            for s,r,z,h in [('Wand',2,0,.25),('Wand',1.35,.25,2.15),('Velvet',1.4,.3,.55)]:
                prism(s,circle(r),z,h)
            for sign in [-1,1]:
                prism('Ear',[(sign*(.52+.33*x+.22*y),3+.99*y) for x,y in circle(1,n=16)],0,.35,vertical=True)
        elif key=='Seats':
            for row in range(2):
                for x in range(-6,6):
                    box('Wood',x+.5,row*1.2,.25+row*.4,.85,.8,.5)
                    box('Velvet',x+.5,row*1.2+.4,.9+row*.4,.95,.26,1.3,.1)
                    box('Velvet',x+.5,row*1.2,.6+row*.4,.94,.82,.23)
        return [m.finish(triangulate=True)]+collision_hulls(name,hulls)
    ASSETS.append(Asset('SM_Stage_'+key,build,{s:'/Game/BallMania/Art/Stylised/Kit/MI_Kit_'+v for s,v in slots.items()}))

for k in ['Floor','Wing']:
    piece(k,Boards='StageBoards',Trim='Gold')
piece('TrapRim',Rim='StageRim')
piece('Tank',Glass='Glass',Frame='Brass')
for k in ['Water','Water12']:
    piece(k,Water='StageWater')
piece('Curtain',Velvet='StageVelvet',Fringe='Gold')
piece('Leg',Velvet='StageVelvet')
piece('Proscenium',Gold='Gold',Velvet='StageVelvet')
piece('Footlight',Brass='Brass',Lamp='StageSpot')
piece('Spot',Spot='StageSpot',Rim='Cream')
piece('Wand',Wand='StageWand',Tip='Cream',Star='Gold')
piece('Sparkle',Sparkle='StageSparkle')
piece('Hat',Wand='StageWand',Velvet='StageVelvet',Ear='Cream')
piece('Seats',Velvet='StageVelvet',Wood='DockWoodDark')

