"""Button It. Metres, Z up, court surface at zero. No random mesh displacement."""
from math import sin, cos, pi, tau, tan
from mathutils import Vector, Matrix
import kit_lib as K

TUNE = {"Court": (18,32), "CourtLarge": (24,40), "strand_groups":6, "wraps":4}
KIT="/Game/BallMania/Art/Stylised/Kit/MI_Kit_"
EXTRA_COLOURS={
    "SewingFelt": ((.84,.66,.42),.12,0.,.93),
    "SewingFeltPale": ((.94,.81,.54),.04,0.,.93),
    "SewingStitch": ((.95,.9,.8),.04,0.,.93),
    "SewingTape": ((1,.78,.2),.04,0.,.93),
    "SewingYarn": ((.95,.88,.75),.04,0.,.93),
    "SewingYarnDark": ((.57,.528,.45),.04,0.,.93),
    "SewingGold": ((1,.75,.15),.04,1.2,.93),
    "SewingCushion": ((.8,.15,.1),.04,0.,.93),
    "SewingLining": ((.54,.27,.15),.04,.3,.93),
    "SewingWicker": ((.65,.45,.25),.25,0.,.93),
}
VARIATION_SCALE={"SewingFelt":120., "SewingWicker":60.}
NO_COLLISION=["SM_Sewing_Yarn","SM_Sewing_Button","SM_Sewing_Spool","SM_Sewing_Thimble",
              "SM_Sewing_Pincushion","SM_Sewing_Pin","SM_Sewing_Scissors","SM_Sewing_BoxWall"]
ASSETS=[]

def register(name,slots,make,solid=False):
    full="SM_Sewing_"+name
    def build():
        m=K.Mesh(full,slots,12)
        hulls=make(m) or []
        return [m.finish(triangulate=True)]+hulls
    ASSETS.append(K.Asset(full,build,{k:KIT+v for k,v in slots.items()}))
    assert solid == (full not in NO_COLLISION)

def xyz(r,a,z): return Vector((r*cos(a),r*sin(a),z))

def lathe(m,slot,profile,n=24,centre=(0,0,0),closed=False,warp=lambda v,a:v):
    rows=[K.add_ring(m,[Vector(centre)+warp(xyz(r,tau*i/n,z),tau*i/n) for i in range(n)]) for r,z in profile]
    for a,b in zip(rows,rows[1:]): K.bridge(m,a,b,slot)
    if closed: K.bridge(m,rows[-1],rows[0],slot)
    else:
        K.cap(m,rows[0],slot,False)
        K.cap(m,rows[-1],slot)

def block(m,slot,o,size,angle=0):
    mat=Matrix.Rotation(angle,3,'Z')
    rings=[K.add_ring(m,[Vector(o)+mat@Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2))
                         for x,y in ((1,1),(-1,1),(-1,-1),(1,-1))]) for z in (-1,1)]
    K.bridge(m,*rings,slot)
    for row in rings: m.face(row,slot)

def orb(m,slot,r,h,o,n=16,warp=lambda v,a:v):
    lathe(m,slot,[(r*cos(i*pi/12),h*sin(i*pi/12)) for i in range(-5,6)],n,o,warp=warp)

def floor(m,r):
    lathe(m,'Felt',[(r+.6,-.6),(r+.6,0)],96)
    lathe(m,'Pale',[(5,.001),(5,.007)],64)
    for i in range(128):
        a=tau*i/128
        block(m,'Stitch',xyz(12,a,.008),(.065,.38,.016),a)
    return [K.collision_box(m.name,(2*r+1.2,2*r+1.2,.6),(0,0,-.3))]

def rim(m,r,n):
    # Radius is the apothem. Collision uses the very same facets as the tin.
    R=r/cos(pi/n)
    lathe(m,'Tin',[(R,0),(R+.4,0),(R+.4,2.89),(R+.32,3),(R+.03,3),(R-.03,2.9),(R,2.77)],n,closed=True)
    lathe(m,'Tape',[(R-.012,2.13),(R-.012,2.7),(R+.01,2.7),(R+.01,2.13)],n,closed=True)
    hulls=[]
    for i in range(n):
        a=(i+.5)*tau/n
        hulls.append([xyz(rad,tau*j/n,z) for rad in (R,R+.4) for j in (i,i+1) for z in (0,3)])
        for j in range(8):
            height=.38 if j%4==0 else .18
            block(m,'Tin',xyz(r-.025,a,2.68-height/2)+xyz((j-4)*r*tan(pi/n)/4,a+pi/2,0),(.024,.055,height),a)
    return K.collision_hulls(m.name,hulls)

for name,(r,n) in list(TUNE.items())[:2]:
    register(name,dict(Felt='SewingFelt',Pale='SewingFeltPale',Stitch='SewingStitch'),lambda m,r=r:floor(m,r),True)
    register(name.replace('Court','Rim'),dict(Tin='DockWoodLight',Tape='SewingTape'),lambda m,r=r,n=n:rim(m,r,n),True)

def yarn(m):
    orb(m,'Yarn',1.82,1.82,(0,0,0),24)
    for i in range(TUNE['strand_groups']):
        rot=Matrix.Rotation(1.31*i,3,'Z')@Matrix.Rotation(.35+.46*i,3,'X')
        for j in range(TUNE['wraps']):
            z=(j-1.5)*.215
            r=((1.83+i*.033)**2-z*z)**.5   # each band clear of the one below, or the crossings tear
            lathe(m,'Strand',[(r-.105,z-.105),(r+.018,z-.105),(r+.018,z+.105),(r-.105,z+.105)],32,
                  closed=True,warp=lambda v,a:rot@v)
            lathe(m,'Yarn',[(r,z-.086),(r+.036,z-.07),(r+.036,z+.07),(r,z+.086)],32,
                  closed=True,warp=lambda v,a:rot@v)
    # Loose end: one tapering strand that peels off the ball and curls, instead of a stair of boxes.
    path=[]
    for k in range(13):
        t=k/12
        a=-.55+1.5*t
        r=1.97+.52*t*t
        path.append(Vector((r*cos(a),r*sin(a),-.30-.42*t+.22*sin(pi*t))))
    rings=[]
    for k,p in enumerate(path):
        fwd=(path[min(k+1,12)]-path[max(k-1,0)]).normalized()
        side=fwd.cross(Vector((0,0,1))).normalized()
        up=side.cross(fwd)
        w=.115*(1-.45*k/12)
        rings.append(K.add_ring(m,[p+side*w*cos(tau*q/6)+up*w*sin(tau*q/6) for q in range(6)]))
    for x,y in zip(rings,rings[1:]): K.bridge(m,x,y,'Strand')
    K.cap(m,rings[0],'Strand',False)
    K.cap(m,rings[-1],'Strand')

def button(m):
    # Each quarter is an annular patch around one actual through-hole.
    for j in range(4):
        rot=Matrix.Rotation(pi/2*j,3,'Z')
        border=[xyz(.31,i*pi/16,0) for i in range(9)]+[Vector((0,.155,0)),Vector((0,0,0)),Vector((.155,0,0))]
        rows=[]
        for z in (0,.068):
            ring=[rot@(p+Vector((0,0,z))) for p in border]
            c=rot@Vector((.107,.107,z))
            rows.append((K.add_ring(m,ring),K.add_ring(m,[c+(p-c).normalized()*.048 for p in ring])))
            K.bridge(m,*rows[-1],'Tint')
        K.bridge(m,rows[0][1],rows[1][1],'Trim')
    lathe(m,'Trim',[(.309,0),(.38,0),(.4,.022),(.4,.075),(.377,.1),(.33,.1),(.309,.068)],32,closed=True)

def spool(m):
    lathe(m,'Wood',[(.28,0),(1.13,0),(1.2,.08),(1.2,.28),(.73,.32),(.73,2.68),(1.2,2.72),(1.2,2.92),(1.13,3),(.28,3)],16,closed=True)
    for i in range(14):
        z=.32+i*.17
        lathe(m,'Thread',[(.72,z),(1,z),(1.04,z+.09),(1,z+.18),(.72,z+.18)],16,closed=True,
              warp=lambda v,a:v+Vector((0,0,.045*cos(a+i))))

def thimble(m):
    lathe(m,'Silver',[(1.8,0),(1.8,.25),(1.63,.35),(1.29,3.65),(1.1,4)],18)
    for j in range(5):
        for i in range(18):
            a=(i+.5)*tau/18   # face centres of the 18-sided cone
            z=.8+j*.6
            r=(1.63-(z-.35)*(.34/3.3))*cos(pi/18)
            out=Vector((cos(a),sin(a),.103)).normalized()
            side=Vector((-sin(a),cos(a),0))
            up=out.cross(side)
            o=xyz(r,a,z)
            rows=[K.add_ring(m,[o+out*d+side*w*cos(tau*q/8)+up*w*sin(tau*q/8) for q in range(8)]) for d,w in ((-.08,.15),(.035,.13))]
            K.bridge(m,*rows,'Dimple')
            K.cap(m,rows[0],'Dimple',False)
            K.cap(m,rows[1],'Dimple')

def cushion(m):
    orb(m,'Cushion',4,2.58,(0,0,2.5),48,lambda v,a:Vector((v.x*(.954+.046*cos(8*a)),v.y*(.954+.046*cos(8*a)),v.z)))
    for i in range(8):
        a=tau*i/8
        rows=[K.add_ring(m,[xyz(r,a,z)+xyz(w,a+pi/2,0)+Vector((0,0,h)) for w,h in ((-wide,-.09),(wide,-.09),(wide,.09),(-wide,.09))])
              for r,z,wide in ((.05,5.10,.16),(.95,5.10,.40),(1.75,4.93,.30),(2.45,4.62,.05))]
        for x,y in zip(rows,rows[1:]): K.bridge(m,x,y,'Leaf')
        K.cap(m,rows[0],'Leaf',False)
        K.cap(m,rows[-1],'Leaf')
    lathe(m,'Leaf',[(.42,4.95),(.42,5.2),(.17,5.27),(.14,5.62)],8)

def pin(m):
    lathe(m,'Steel',[(.005,0),(.055,.65),(.055,5.62)],8)
    orb(m,'Head',.4,.414,(0,0,5.6),12)

def scissors(m):
    for sign in (-1,1):
        a=sign*.34
        z=.12 if sign<0 else .32
        rot=Matrix.Rotation(a,3,'Z')
        lathe(m,'Handle',[(.83,-.1),(1.21,-.1),(1.21,.1),(.83,.1)],20,xyz(-3.55,a,z),True,
              lambda v,t:rot@Vector((v.x*1.35,v.y,v.z)))
        rows=[K.add_ring(m,[rot@Vector((x,y,z+h)) for x,y in ((-2.6,-.36),(9.59,-.08),(8.6,.15),(-2.6,.36))]) for h in (-.095,.095)]
        K.bridge(m,*rows,'Blade')
        for row in rows: m.face(row,'Blade')
    lathe(m,'Blade',[(.37,.31),(.37,.51),(.28,.57)],12)

def panel(m):
    for i in range(8):
        a=(i-3.5)*pi/48
        o=xyz(40,a,0)-Vector((40,0,0))
        block(m,'Wicker',o+Vector((0,0,6)),(.52,2.65,12),a)
        # Long upholstered channels, inset piping across the top and foot.
        block(m,'Lining',o+xyz(-.35,a,6),(.64,2.64,11.55),a)
        for edge in (-1.24,1.24):
            block(m,'Wicker',o+xyz(-.70,a,6)+xyz(edge,a+pi/2,0),(.22,.17,11.45),a)
        for z in (.16,11.82):
            block(m,'Wicker',o+xyz(-.65,a,z),(.55,2.68,.45),a)

register('Yarn',dict(Yarn='SewingYarn',Strand='SewingYarnDark'),yarn)
register('Button',dict(Tint='CandyRed',Trim='SewingTape'),button)
register('Spool',dict(Wood='DockWoodLight',Thread='Mint'),spool)
register('Thimble',dict(Silver='Silver',Dimple='Iron'),thimble)
register('Pincushion',dict(Cushion='SewingCushion',Leaf='Mint'),cushion)
register('Pin',dict(Head='CandyRed',Steel='Iron'),pin)
register('Scissors',dict(Blade='Silver',Handle='CandyRed'),scissors)
register('BoxWall',dict(Lining='SewingLining',Wicker='SewingWicker'),panel)

