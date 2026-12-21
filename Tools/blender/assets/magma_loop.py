"""Layout-specific sheets for The Crater. All four share the world origin."""
import math
import magma as kit
import magma_loop_layout as L
from kit_lib import Asset, Mesh

PREFIX = "SM_MagmaLoop_"
SLOTS = {a.name[9:]: a.slots for a in kit.ASSETS if a.name.startswith("SM_Magma_")}


SLOTS["Terrain"] = {k:v for k,v in SLOTS["Terrain"].items() if k in ("Basalt","Ash","Scorch","Path")}


def terrain():
    m = Mesh(PREFIX+"Terrain", SLOTS["Terrain"], seed=671)
    # One metre under the game, two along the outer slopes. Shared rows at seams.
    axis = list(range(-112,-70,2))+list(range(-70,71))+list(range(72,113,2))
    # Sample both deck abutments exactly. The old metre grid rounded the
    # break in slope off by up to 11 cm on diagonal approaches.
    for a,b in L.BRIDGE_SEGS + L.STAIRS + [L.segment("CJ",2)]:
        t = L.LAND/math.dist(a[:2],b[:2])
        for u in (t,1-t):
            for v in L.mix(a,b,u)[:2]:
                if min(abs(v-x) for x in axis) > .025:
                    axis.append(v)
    axis.sort()
    jitter = {v:.22*min(1,v-lo,hi-v) for lo,v,hi in zip([-114]+axis,axis,axis[1:]+[114])}
    # Split only the triangles crossed by a path boundary. Cache the shared
    # edge vertex so the material seam is watertight even along diagonals.
    cuts, dist = {}, {}

    def paint(tri, slot, path):
        inside, outside = [], []
        for p,q in zip(tri,tri[1:]+tri[:1]):
            (inside if dist[p]<0 else outside).append(p)
            if (dist[p]<0) != (dist[q]<0):
                key = frozenset((p,q))
                if key not in cuts:
                    cuts[key] = m.bm.verts.new(p.co.lerp(q.co,dist[p]/(dist[p]-dist[q])))
                inside.append(cuts[key])
                outside.append(cuts[key])
        if inside:
            m.face(inside,path)
        if outside:
            m.face(outside,slot)

    prev = []
    for y in axis:
        row = []
        for x in axis:
            j = min(jitter[x],jitter[y]) if L.route_dist(x,y)>5 and L.lava_dist(x,y)>2 else 0
            u, v = x+m.rnd.uniform(-j,j), y+m.rnd.uniform(-j,j)
            row.append(m.bm.verts.new((u,v,L.height(u,v))))
            dist[row[-1]] = min(L.route_dist(u,v,False,False)-2.63,
                                math.dist((u,v),L.PLAZAS[0][:2])-5.1)
        if prev:
            for a,b,c,d in zip(prev,prev[1:],row[1:],row):
                if max(p.co.z for p in (a,b,c,d)) < L.SEA-2:
                    continue
                tris = ((a,b,c),(a,c,d)) if abs(a.co.z-c.co.z)<abs(b.co.z-d.co.z) else ((a,b,d),(b,c,d))
                for p,q,r in tris:
                    u,v,h = (p.co+q.co+r.co)/3
                    slope=(q.co-p.co).cross(r.co-p.co).normalized().z
                    slot="Scorch" if L.lava_dist(u,v)<2 else "Basalt" if slope<.7 or h<1 else "Ash"
                    paint([p,q,r],slot,"Path")
        prev = row
    return [m.finish(triangulate=True,recalc=False)]


def lava():
    m = Mesh(PREFIX+"Lava", SLOTS["Lava"], seed=92)
    for x,y,rx,ry,a in L.POOLS:
        # Flat closed basins. Extend into the bank beyond the grid interpolation.
        step = 1.9 if rx>10 else .85
        size = math.ceil((max(rx,ry)+3)/step)
        prev = []
        for j in range(-size,size+1):
            row = []
            for i in range(-size,size+1):
                u = x+step*(i+m.rnd.uniform(-.22,.22))
                v = y+step*(j+m.rnd.uniform(-.22,.22))
                row.append(m.bm.verts.new((u,v,L.LAVA)))
            for p,q,r,t in zip(prev,prev[1:],row[1:],row):
                if min(L.pool_distance(v.co.x,v.co.y,(x,y,rx,ry,a)) for v in (p,q,r,t))<1.1:
                    for tri in ((p,q,r),(p,r,t)):
                        m.face(tri,"LavaHot" if m.rnd.random()<.29 else "Lava")
            prev = row
    for v in list(m.bm.verts):
        if not v.link_faces:
            m.bm.verts.remove(v)
    plates = []
    for _ in range(130):
        x,y = L.polar(m.rnd.uniform(1,14.5),m.rnd.randrange(360))
        if L.lava_dist(x,y)>-1.4:
            continue
        r = m.rnd.uniform(.35,1.2)
        if any(math.hypot(x-u,y-v)<r+w for u,v,w in plates):
            continue
        plates.append((x,y,r))
        ring = [m.bm.verts.new((x+dx,y+dy,L.LAVA+.055)) for dx,dy in
                (L.polar(r*m.rnd.uniform(.6,1),i*60) for i in range(6))]
        m.face(ring,"Crust")
    return [m.finish(triangulate=True,recalc=False)]


def sea():
    ob, = kit.build_sea()  # coast, sea datum and island extents shared
    # At the horizon the two jittered bands can cross (300 and 320 m).
    for face in ob.data.polygons:
        if face.normal.z < 0:
            face.flip()
    ob.data.update()
    ob.name = ob.data.name = PREFIX+"Sea"
    return [ob]


def foam():
    m = Mesh(PREFIX+"Foam", SLOTS["Foam"], seed=16)
    rows = []
    for i in range(420):
        u,v = L.polar(1,360*i/420)
        cx,cy = L.M.ISLAND_C
        lo,hi = 50,112
        for _ in range(12):
            t = (lo+hi)/2
            if L.height(cx+t*u,cy+t*v)>L.SEA:
                lo = t
            else:
                hi = t
        rows.append([m.bm.verts.new((cx+r*u,cy+r*v,L.SEA+.2))
                     for r in (lo-1,hi+m.rnd.uniform(1,2.6))])
    for a,b in zip(rows,rows[1:]+rows[:1]):
        m.face([a[0],a[1],b[1],b[0]],"Foam")
    return [m.finish(triangulate=True,recalc=False)]


ASSETS = [Asset(PREFIX+k,fn,SLOTS[k]) for k,fn in
          (("Terrain",terrain),("Lava",lava),("Sea",sea),("Foam",foam))]

# Shared world origin. Movement samples the same deck() profile at runtime.
SLIDE = dict(Iron=kit.mi("MagmaIron"), Dark=kit.mi("MagmaIronDark"),
             Lip=kit.mi("MagmaBasalt"), Crust=kit.mi("MagmaCrust"),
             Wood=kit.mi("MagmaWood"), Ember=kit.mi("MagmaLava"), Rail=kit.mi("MagmaSinterDark"))


def slides():
    from mathutils import Vector
    m = Mesh(PREFIX+"Slides",SLIDE)
    for name,(a,b) in L.DROPS.items():
        run = math.dist(a[:2],b[:2])
        side = Vector((b[1]-a[1],a[0]-b[0],0)).normalized()
        def point(d):
            return Vector((*L.mix(a,b,d/run)[:2],L.deck(a,b,d/run)))
        if name=="FG":
            start,end=point(L.LAND),point(run-L.LAND)
            along=(end-start).normalized()
            up=side.cross(along)
            mid=(start+end)/2
            length=(end-start).length
            # Narrow continuous runner under the ball. Daylight through the ties.
            kit.obox(m,mid-up*.19,side,along,(.92,length+.04,.38),"Dark")
            for sign in (-1,1):
                rail=mid+side*(sign*1.04)
                kit.obox(m,rail-up*.31,side,along,(.37,length,.42),"Iron")
                kit.obox(m,rail+up*.09,side,along,(.12,length,.17),"Dark")
                kit.obox(m,rail+up*.18,side,along,(.21,length,.09),"Rail")
            ties=round(length/.89)
            for i in range(ties):
                tie=start+along*((.5+i)*length/ties)
                kit.obox(m,tie-up*.047,side,along,(3.38,.37,.18),"Wood")
                for sign in (-1,1):
                    kit.obox(m,tie+side*(sign*1.35)+up*.06,side,along,(.15,.15,.075),"Iron")
            continue

        # Closed, faceted concave section. The seam is set into the inner wall.
        # Keep the cross section vertical so all rings share the same abutment.
        half=[(.53,0,"Iron"),(1.04,.09,"Iron"),(1.48,.34,"Dark"),
              (1.67,.59,"Crust"),(1.71,.65,"Ember"),(1.87,1.04,"Lip"),
              (2.09,1.17,"Iron"),(2.29,1.07,"Lip"),(2.19,.35,"Dark"),
              (1.81,-.14,"Lip"),(1.1,-.38,"Dark")]
        profile=[(-x,z) for x,z,_ in reversed(half)]+[(x,z) for x,z,_ in half]
        materials=[mat for _,_,mat in reversed(half[1:])]+["Iron"]+[mat for _,_,mat in half[1:]]+["Dark"]
        offsets=[L.LAND,L.LAND+2,run-L.LAND-2,run-L.LAND]
        if name=="FI":
            offsets.insert(2,L.LAND+.18*(run-2*L.LAND))
        rings=[]
        for d in offsets:
            taper=.12 if d in (offsets[0],offsets[-1]) else 1
            rings.append([m.bm.verts.new(point(d)+side*x+Vector((0,0,z*taper if z>0 else z)))
                          for x,z in profile])
        for left,right in zip(rings,rings[1:]):
            for i,slot in enumerate(materials):
                j=(i+1)%len(profile)
                m.face([left[i],left[j],right[j],right[i]],slot)
        m.face(rings[0][::-1],"Dark")
        m.face(rings[-1],"Dark")
    return [m.finish(triangulate=True)]


ASSETS.append(Asset(PREFIX+"Slides",slides,SLIDE))

# All details are closed solids. Bury the foot so sloping ash doesn't expose a gap.
DETAIL = dict(kit.ROCK, Iron=kit.mi("MagmaIron"), Char=kit.mi("MagmaWoodDark"),
              Coal=kit.mi("MagmaCrust"), Hot=kit.mi("MagmaLava"), Brass=kit.mi("Gold"))


def detail(name):
    m = Mesh(PREFIX+name, DETAIL, seed=47)
    def box(p,size,mat="Iron"):
        kit.chamfer_box(m,p,size,min(.06,min(size)*.19),mat)
    def rod(a,b,r,mat="Iron"):
        kit.beam(m,a,b,r,mat)
    def lathe(*bands,x=0,y=0,n=8):
        kit.loft(m,n,bands,(x,y))
    def coals(z,r):
        for i in range(13):
            x,y=L.polar(r*.65*(i%4)/3,i*137)
            a=r*m.rnd.uniform(.15,.34)
            kit.hull(m,kit.blob(m.rnd,(x,y,z+a*.35),(a,a,a),12),"Hot" if i%4==0 else "Coal")
    if name in ("Fumarole","SpatterCone","CinderPool"):
        h={"Fumarole":2.6,"SpatterCone":1.45,"CinderPool":.39}[name]
        r=1.8 if name=="CinderPool" else .62
        lathe((2,-.55,"BasaltDark"),(2.1,.15,"Basalt"),(r+.28,h*.86,"Coal"),
              (r+.14,h,"BasaltDark"),(r,h*.96,"Hot"),(.9*r,h*.77,"Hot"),n=11)
        coals(h*.78,r)
        if name=="Fumarole":
            for i in range(3):
                x,y=L.polar(1.28,120*i)
                lathe((.55,-.2,"BasaltDark"),(.36,1+i*.28,"Coal"),(.27,1.1+i*.28,"Hot"),x=x,y=y,n=6)
        elif name=="SpatterCone":
            for i in range(7):
                x,y=L.polar(1.15,360*i/7)
                rod((x*.68,y*.68,h*.82),(x*1.7,y*1.7,.18),.074,"Hot")
    elif name in ("OrganPipes","ObsidianCrown","OreVein"):
        for i in range(7):
            x,y=L.polar(1.1 if i else 0,60*i)
            h=(5.8 if not i else 2.3+.44*i)*(.43 if name=="OreVein" else 1)
            if name=="ObsidianCrown":
                kit.limb(m,[(x,y,-.35),(x*1.2,y*1.2,h*.62),(x*1.6,y*1.6,h)],[.72,.5,.025],"BasaltDark",n=5)
            else:
                lathe((.65,-.4,"BasaltDark"),(.62,h*.74,"Hot" if name=="OreVein" else "Basalt"),
                      (.61,h*.8,"Basalt"),(.58,h,"Ash"),x=x,y=y,n=6)
    elif name in ("CrackedPlate","SlagHeap","RopeLava"):
        if name=="RopeLava":
            for i in range(7):
                x=i*.42-1.26
                kit.limb(m,[(x,-.92,-.22),(x+.22,0,.38),(x,.92,-.2)],[.25,.25,.25],"Coal" if i%3 else "BasaltDark")
        elif name=="CrackedPlate":
            lathe((1.51,-.25,"BasaltDark"),(1.47,.21,"Hot"))
            for i in range(6):
                p,q=[L.polar(1.53,60*i+a) for a in (1,59)]
                kit.prism(m,[(0,0),p,q],.185,.25+.04*(i%3),"Basalt")
        else:
            lathe((1.8,-.4,"Basalt"),(1.65,.38,"Coal"),(.5,1.53,"Coal"))
            for i in range(22):
                a=i/22
                x,y=L.polar(a*1.47,i*137)
                kit.hull(m,kit.blob(m.rnd,(x,y,1.55-a),( .5,.49,.45),11),"BasaltDark" if i%3 else "Iron")
    elif name in ("AshTwig","CoalSpray","EmberClump"):
        if name=="CoalSpray":
            coals(.012,.53)
        else:
            for i in range(7):
                x,y=L.polar(.42,i*137)
                h=.29+.08*(i%5)
                if name=="AshTwig":
                    rod((0,0,-.14),(x,y,h),.05,"Char")
                    rod((x*.6,y*.6,h*.54),(x*.45,y*.45,h*.93),.032,"Coal")
                else:
                    kit.limb(m,[(x*.5,y*.5,-.15),(x,y,h*.72),(x*1.2,y*1.2,h)],[.14,.1,.02],"Coal" if i%4 else "Basalt",n=5)
    elif name in ("Beacon","SignalFire","IronLantern","Kiln"):
        h,r={"Beacon":(6,1.2),"SignalFire":(1,.85),"IronLantern":(2.2,.45),"Kiln":(3.3,1.3)}[name]
        lathe((r,-.4,"Basalt"),(r,.3,"Iron"),(.64*r,.48,"BasaltDark"),(.51*r,h,"Brass"),
              (r,h+.13,"Iron"),(r,h+.32,"Hot"),(.72*r,h+.43,"Hot"))
        if name in ("Kiln","IronLantern"):
            lathe((.67*r,h+.4,"Hot"),(.67*r,h+1,"Iron"),(r,h+1.05,"Iron"),(.3*r,h+1.48,"Coal"))
            for i in range(6):
                x,y=L.polar(.76*r,60*i)
                rod((x,y,h+.25),(x,y,h+1.1),.081)
        else:
            for i in range(5):
                x,y=L.polar(.39*r,i*72)
                kit.limb(m,[(x,y,h+.35),(x*.7,y*.7,h+.75),(x+.27,y,h+1+i*.22)],[r*.32,r*.25,.02],"Hot",n=5)
        if name=="Beacon":
            for i in range(4):
                x,y=L.polar(1.4,i*90)
                rod((x,y,-.3),(x*.47,y*.47,h),.21)
    elif name=="Anvil":
        lathe((1,-.35,"Char"),(.89,1,"Iron"),(.64,1.26,"Iron"),(.38,1.68,"Iron"))
        box((0,0,1.84),(2,.97,.48))
        kit.limb(m,[(.92,0,1.84),(1.9,0,2.02)],[.43,.02],"Iron")
    elif name in ("QuenchTank","OreCart","IngotPallet","Bellows"):
        cart=name=="OreCart"
        z=.66 if cart else .13
        for x in (-.84,.84):
            if cart:
                for y in (-.72,.72):
                    rod((x,y-.18,.31),(x,y+.18,.31),.39)
            else:
                box((x,0,-.08),(.45,1.48,.45),"Char")
        box((0,0,z),(2.72,1.54,.23),"Char")
        if name in ("QuenchTank","OreCart"):
            for sign in (-1,1):
                box((0,sign*.74,z+.51),(2.78,.15,1))
                box((sign*1.3,0,z+.51),(.16,1.45,1))
            box((0,0,z+.8),(2.5,1.4,.12),"Coal" if cart else "Hot")
            if cart:
                coals(z+1,1.2)
        elif name=="IngotPallet":
            for i in range(3):
                for j in range(4-i):
                    box(((j-1.5+i*.5)*.62,0,z+.28+.32*i),(.59,1.26,.31),"Brass" if i==2 else "Iron")
        else:
            for i in range(6):
                box((0,0,z+.19+i*.18),(2.4-.15*i,1.34-.1*i,.19),"Char" if i%2 else "Iron")
            rod((0,0,z+1.3),(1.93,0,z+1.46),.12,"Char")
    elif name in ("Buffer","PickRack","Breakwater","Mooring"):
        if name=="Mooring":
            lathe((.7,-.4,"Iron"),(.68,.18,"Char"),(.48,1.53,"Iron"),(.66,1.8,"Brass"))
            rod((-1,0,1.23),(1,0,1.23),.16)
        elif name=="Breakwater":
            for i in range(5):
                rod((i*.62-1.24,0,-.42),(i*.62-1.24,0,.93+i%2*.47),.33,"Basalt")
            rod((-1.68,-.32,.68),(1.68,-.32,.68),.12)
        else:
            for x in (-1,1):
                box((x,0,.67),(.26,.34,2),"Char")
                rod((x,1,-.23),(x,0,1.43),.14)
            box((0,0,1.27),(2.83,.45,.51))
            if name=="PickRack":
                for x in (-.78,0,.78):
                    rod((x,-.55,0),(x,-.24,1.98),.07,"Char")
                    rod((x-.35,-.24,1.87),(x+.35,-.24,1.87),.11)
            else:
                for x in (-.83,.83):
                    rod((x,0,1.3),(x,-.52,1.3),.32,"Coal")
    elif name=="RuinGate":
        for x in (-1.45,1.45):
            lathe((.73,-.4,"Basalt"),(.69,3.54,"Coal"),(.83,3.9,"Ash"),x=x,n=6)
        box((0,0,4.08),(4.6,1.41,.69),"BasaltDark")
        box((0,0,4.44),(.94,1.55,.55),"Coal")
    elif name=="Sentinel":
        lathe((1.2,-.32,"Basalt"),(.78,2.63,"Brass"),(.93,2.87,"BasaltDark"))
        box((0,0,3.58),(1.87,1.69,1.64),"Basalt")
        for x in (-.46,.46):
            box((x,-.86,3.66),(.62,.18,.19),"Hot")
            rod((x,0,4.1),(x*2,0,5.2),.22,"Iron")
    else:
        raise ValueError(name)
    return [m.finish(triangulate=True)]


NAMES=["Fumarole","SpatterCone","CinderPool","OrganPipes","ObsidianCrown","OreVein","CrackedPlate","RopeLava","SlagHeap","AshTwig","CoalSpray","EmberClump","Beacon","SignalFire","IronLantern","Kiln","Anvil","QuenchTank","Bellows","IngotPallet","OreCart","Buffer","PickRack","Breakwater","Mooring","RuinGate","Sentinel"]
ASSETS.extend(Asset(PREFIX+n,lambda n=n: detail(n),DETAIL) for n in NAMES)

# kit_import reads these as literals without Blender.
COMPLEX = ["SM_MagmaLoop_Terrain"]
NO_COLLISION = ["SM_MagmaLoop_Lava","SM_MagmaLoop_Sea","SM_MagmaLoop_Foam","SM_MagmaLoop_Slides","SM_MagmaLoop_Fumarole","SM_MagmaLoop_SpatterCone","SM_MagmaLoop_CinderPool","SM_MagmaLoop_OrganPipes","SM_MagmaLoop_ObsidianCrown","SM_MagmaLoop_OreVein","SM_MagmaLoop_CrackedPlate","SM_MagmaLoop_RopeLava","SM_MagmaLoop_SlagHeap","SM_MagmaLoop_AshTwig","SM_MagmaLoop_CoalSpray","SM_MagmaLoop_EmberClump","SM_MagmaLoop_Beacon","SM_MagmaLoop_SignalFire","SM_MagmaLoop_IronLantern","SM_MagmaLoop_Kiln","SM_MagmaLoop_Anvil","SM_MagmaLoop_QuenchTank","SM_MagmaLoop_Bellows","SM_MagmaLoop_IngotPallet","SM_MagmaLoop_OreCart","SM_MagmaLoop_Buffer","SM_MagmaLoop_PickRack","SM_MagmaLoop_Breakwater","SM_MagmaLoop_Mooring","SM_MagmaLoop_RuinGate","SM_MagmaLoop_Sentinel"]
