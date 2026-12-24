"""The Crater. Metres, Blender axes. Run from project root for checks and plan."""
import math
import random
from collections import Counter

from pathlib import Path

import magma_layout as M
from magma_layout import SPACING, CORRIDOR, SEA, coast, noise, to_ue, _smooth, _seg_dist

GROUND, LAND, LAVA = 2, 3.0, 8
JAR_KINDS = "BREYWX"     # a jar may stand on these; its space waits until the jar has gone (24 December 2026)
# Junctions and authored intermediate stops. Long edges carry a structure.
NODES = dict(A=(-38,-39,2), B=(1,-51,2), C=(48,-27,6), D=(54,15,20),
             E=(18,46,20), F=(-26,50,31), G=(-60,9,6), H=(-24,4,12),
             I=(6,-19,12), J=(23,11,12))
# name, zone, prompt, intermediate kinds, intermediate positions
LANES = [
 ("AB","ASH SHORE","ASH SHORE","ERSBYE",[(-34,-44,2),(-29,-48,2),(-23,-51,2),(-17,-53,2),(-11,-54,2),(-5,-53,2)]),
 ("BC","VENTS","VENTS","EGYRYX",[(7,-54,2),(14,-55,2),(21,-54,2),(27,-53,2),(39,-42,6),(44,-36,6)]),
 ("CD","WORKS","EAST STEPS","BYXE",[(55,-25,6),(60,-20,6),(60,4,20),(57,10,20)]),
 ("DE","WORKS","FURNACE","WRBXER",[(54,22,20),(50,28,20),(44,31,20),(38,34,20),(32,38,20),(26,43,20)]),
 ("EF","RIDGE","LOOKOUT","BEYW",[(12,49,20),(5,50,20),(-15,57,31),(-22,56,31)]),
 ("FG","GROTTO","MINE RUN","EY",[(-37,51,31),(-61,16,6)]),
 ("GA","GROTTO","CAVE","RYEYEX",[(-65,4,6),(-67,-3,6),(-64,-15,6),(-59,-20,6),(-48,-30,2),(-43,-35,2)]),
 ("HI","CRATER","SOUTH RIM","RBYE",[(-24,-3,12),(-20,-10,12),(-14,-15,12),(-7,-19,12)]),
 ("IJ","CRATER","LAVA BRIDGE","ERY",[(13,-19,12),(19,-15,12),(24,4,12)]),
 ("JH","CRATER","UNDERPASS","EBWYX",[(17,8,12),(11,6,12),(5,5,12),(-1,5,12),(-14,4,12)]),
 ("AG","GROTTO","CRYSTALS","YRYXWE",[(-36,-32,2),(-37,-25,2),(-46,-12,6),(-51,-7,6),(-55,-1,6),(-57,4,6)]),
 ("BA","ASH SHORE","EMBER DOCK","YEX",[(-5,-46,2),(-10,-42,2),(-31,-38,2)]),
 ("CJ","CRATER","WEST RAMP","EXR",[(41,-25,6),(36,-20,6),(29,8,12)]),
 ("DC","WORKS","SLAG CHUTE","CY",[(49,10,20),(44,-21,6)]),
 ("ED","WORKS","IRON YARD","EYEY",[(19,39,20),(23,33,20),(29,28,20),(47,15,20)]),
 ("FI","RIDGE","SKY SLIDE","YB",[(-19,47,31),(0,-15,12)]),
 ("GH","GROTTO","CALDERA","BWE",[(-54,12,6),(-48,9,6),(-30,6,12)]),
 ("HF","RIDGE","HIGH PASS","REXEG",[(-26,11,12),(-34,16,12),(-34,31,22),(-26,31,22),(-26,45,31)]),
 ("IB","ASH SHORE","CINDER COVE","RYW",[(9,-25,12),(5,-40,2),(4,-46,2)]),
 ("JE","WORKS","SMELTER","WYX",[(19,16,12),(13,34,20),(14,40,20)])]
KIND = dict(S="Start", F="Fork")
COL = dict(B="#b9b2a6", R="#f34449", Y="#ffd127", E="#ba67f7", W="#ff881b",
           X="#16121c", G="#4defec", C="#843b28", Fork="#35e679", Start="white")
MESH = dict(B="Blank", R="Red", Y="Yellow", E="Purple", W="Orange", X="Charcoal",
            G="Cyan", C="Brown", Fork="Green")


def polar(radius, degrees):
    a = math.radians(degrees)
    return radius * math.cos(a), radius * math.sin(a)


def mix(a, b, t):
    return tuple(x + (y-x)*t for x, y in zip(a, b))


def network():
    points, paths, labels = {}, {}, {}
    for name,zone,label,codes,pts in LANES:
        u,v = name
        labels.setdefault(u,[]).append(label)
        assert len(pts)==len(codes)
        path = paths[name] = [u]+[name+str(i) for i in range(len(pts))]+[v]
        for key,xyz,code in zip(path,[NODES[u]]+pts,"F"+codes):
            points.setdefault(key,dict(x=xyz[0],y=xyz[1],z=xyz[2],position=xyz,kind=KIND.get(code,code),
                           zone=zone,route=name,jar_ok=code in JAR_KINDS,all_prevs=[],alt_next=None))
    keys = sorted(points,key=lambda k:points[k]["kind"]!="Start")
    routes = {name:[keys.index(k) for k in path] for name,path in paths.items()}
    sp = [points[k] for k in keys]
    for path in routes.values():
        for u,v in zip(path,path[1:]):
            sp[u]["alt_next" if "next" in sp[u] else "next"] = v
            sp[v]["all_prevs"].append(u)
    for i,s in enumerate(sp):
        t = sp[s["next"]]
        s.update(id=i,index=i,labels=tuple(labels.get(keys[i],())),prev=s["all_prevs"][0],
                 yaw=math.degrees(math.atan2(t["y"]-s["y"],t["x"]-s["x"])))
    return sp,routes


SPACES, ROUTES = network()


def spaces():
    return SPACES


def exits(s):
    return [s["next"]] + ([] if s["alt_next"] is None else [s["alt_next"]])


def distances(origin, blocked=None):
    d = {origin: 0}
    queue = [origin]
    for u in queue:
        for v in exits(SPACES[u]):
            if v not in d and (u, v) != blocked:
                d[v] = d[u]+1
                queue.append(v)
    return d


DIST = [distances(s["id"]) for s in SPACES]
JARS = [s["id"] for s in SPACES if s["jar_ok"]]


def place_jar(rng, pieces, last=None, buyer=None, left=0, rolled=(), ranks=None):
    """Where a new cookie jar goes: BP_Board_GM MoveJar, RateSite and DrawSites (24 December 2026). pieces: everyone's
    space. buyer: who just bought, with `left` moves still to go. rolled: who has rolled this round. ranks: standing,
    0 the leader. The full economy model is Saved/playtest24/board/model.py."""
    n = len(pieces)
    near = max(2, 8-n//2)
    ranks = ranks or range(n)
    rows = []
    for j in JARS:
        if j in pieces or last is not None and SPACES[j]["zone"] == SPACES[last]["zone"]:
            continue
        cost = [max(DIST[p][j]-(left if i==buyer else 0),0)+4*(i in rolled) for i,p in enumerate(pieces)]
        rival = min([c for i,c in enumerate(cost) if i!=buyer] or cost)
        score = 2*max(near-rival,rival-near-5,0)
        if n > 1:
            first,second = sorted(cost)[:2]
            half = n//2
            front = sum(c for c,r in zip(cost,ranks) if r<half)
            back = sum(c for c,r in zip(cost,ranks) if r>=n-half)
            score += 6*max(second-first-1,0)+max(sum(cost)/n-first-4,0)+2*max((back-front)/half,0)
            if buyer is not None and cost[buyer]+(3 if n==2 else 0) <= rival:
                score += 200+rival-cost[buyer]
        rows.append((score,j))
    cut = min(rows)[0]+2.001      # a hair over 2, so rounding never decides a tie
    while cut < 199 and sum(s<=cut for s,_ in rows) < 4:
        cut += 1
    return rng.choice([j for s,j in rows if s<=cut])


def segment(name, k):
    return tuple(SPACES[i]["position"] for i in ROUTES[name][k:k+2])


BRIDGES = [(kind,*segment(name,k)) for kind,name,k in
           [("RopeBridge","IJ",2),("IronBridge","BA",2),("IronBridge","ED",3)]]
DROPS = {name:segment(name,1) for name in ("FI","FG","DC")}
TUNNEL = segment("GA",2)
# Keep the north side of the JH underpass open to the radial camera.
PIERS = {"FI": (7,15,23,31,50,57), "FG": (7,15,23,31), "DC": (7,15,23)}
BRIDGE_SEGS = [(a,b) for _,a,b in BRIDGES]+list(DROPS.values())
SEGS = [segment(name,k) for name,path in ROUTES.items() for k in range(len(path)-1)
        if segment(name,k) not in BRIDGE_SEGS]
STAIRS = [tuple(sorted((a,b),key=lambda p:p[2])) for a,b in SEGS if a[2]!=b[2] and (a,b)!=segment("CJ",2)]
PLAZAS = [(*SPACES[0]["position"],5.6),(55,40,20,4),(-56,-13,6,3),(23,-43,2,3)]
POOLS = [(-1,-5,10,5,0),(21,-5,5,4,0)]


def pool_distance(x, y, pool):
    cx, cy, rx, ry, a = pool
    u, v = x-cx, y-cy
    c, s = math.cos(a), math.sin(a)
    wobble = .85*math.sin(5*math.atan2(v,u)) + .46*math.sin(9*math.atan2(v,u)) if rx>10 else 0
    return wobble + (math.hypot((u*c+v*s)/rx, (v*c-u*s)/ry)-1)*min(rx, ry)


def lava_dist(x, y):
    return min(pool_distance(x, y, p) for p in POOLS)


# Spatial index keeps terrain sampling independent of graph size.
CELLS = {}
for a, b in SEGS:
    for ix in range(math.floor((min(a[0], b[0])-12)/10), math.floor((max(a[0], b[0])+12)/10)+1):
        for iy in range(math.floor((min(a[1], b[1])-12)/10), math.floor((max(a[1], b[1])+12)/10)+1):
            CELLS.setdefault((ix, iy), []).append((a, b))


def route_dist(x, y, plazas=True, bridges=True):
    d = min((_seg_dist(x, y, a, b)[0] for a, b in CELLS.get((x//10, y//10), ())), default=100)
    if plazas:
        for px, py, _, r in PLAZAS:
            d = min(d, max(0, math.hypot(x-px, y-py)-r))
    if bridges:
        for a, b in BRIDGE_SEGS:
            d = min(d, _seg_dist(x, y, a, b)[0])
    return d


def deck(a,b,t):
    if a[2]==b[2]:
        return a[2]
    run = math.dist(a[:2],b[:2])
    f = max(0,min(1,(t*run-LAND)/(run-2*LAND)))
    if a==DROPS["FI"][0]:
        f = max(0,(f-.18)/.82)
    return a[2]+f*(b[2]-a[2])


def stair_path(a,b):
    """Ground waypoints in travel order. Add SpaceZ (76 cm) for the rolling centre.

    Bound all 24 nosings by a plane, then offset it by a sphere radius along
    the normal. Start climbing before the first riser, level off at the top.
    """
    if a[2]>b[2]:
        return stair_path(b,a)[::-1]
    length = math.dist(a[:2],b[:2])
    rise = b[2]-a[2]
    grade = rise/(length-2*LAND)
    lift = max(0,rise/24+.48*math.hypot(1,grade)-.76)
    inset = LAND-lift/grade
    return [a,(*mix(a,b,inset/length)[:2],a[2]),
            (*mix(a,b,(inset+length-2*LAND)/length)[:2],b[2]),b]


def height(x,y):
    c = coast(x,y)
    if c>=1.04:
        return SEA-3
    # Blend neighbouring terraces beyond the shoulders, preserving exact landings.
    samples = []
    for a,b in CELLS.get((x//10,y//10),()):
        d,t = _seg_dist(x,y,a,b)
        if d<12:
            samples.append((d,deck(a,b,t)))
    samples.extend((max(0,math.hypot(x-u,y-v)-r),z) for u,v,z,r in PLAZAS)
    d,h = min(samples)
    rough = noise(x,y,8,1)*4+noise(x,y,3,2)*1.5
    base = max(1,32-.65*math.hypot(x+19,y-49),21-.55*math.hypot(x-31,y-28),
               13-.46*math.hypot(x+60,y+8),12-.32*math.hypot(x,y))
    if d>3.2:
        weights = [(max(0,12-r)**2,z) for r,z in samples]
        soft = (sum(w*z for w,z in weights)+20*base)/(20+sum(w for w,z in weights))
        h = M._lerp(h,soft+rough-1.4,_smooth(3.2,10,d))
    for a,b in BRIDGE_SEGS:
        db,t = _seg_dist(x,y,a,b)
        end = min(t,1-t)*math.dist(a[:2],b[:2])
        cut = deck(a,b,t)-min(3,a[2]-1)*_smooth(LAND,LAND+4,end)
        h = min(h,M._lerp(cut,h,_smooth(2.8,6,db)))
    ld = lava_dist(x,y)
    if ld<3:
        h = M._lerp(h,LAVA-1,(1-_smooth(0,3,ld))*_smooth(3.2,5,d))
    return M._lerp(h,SEA-3,_smooth(.92,1.04,c)*_smooth(3.2,6,d))


def sight(s):
    x, y, z = s["position"]
    dx, dy = x-M.CAM_CENTRE[0], y-M.CAM_CENTRE[1]
    length = math.hypot(dx, dy)
    return x, y, z, dx/length, dy/length


SIGHT = list(map(sight, SPACES))


# (mesh suffix, x, y, yaw, scale, footprint, conservative height before scaling)
# Bind the race camera helpers to this layout without mutating the shared module.
from types import FunctionType
camera_env = dict(vars(M),height=height,_sightlines=lambda:SIGHT,_FEATURE_CACHE={})
fallback = camera_env["_fallback_eyes"] = FunctionType(M._fallback_eyes.__code__,camera_env)
blocks_camera = FunctionType(M.blocks_camera.__code__,camera_env)
LANDMARKS = [("SM_MagmaLoop_OreCart",-33.5,46,-124,.81,1.7,2.2),("Smelter",55,40,-120,.64,4.3,12.2),("CrystalBig",-56,-13,0,.7,3,7),
             ("SM_MagmaLoop_Fumarole",26,-42,0,.7,2.6,8),("SM_MagmaLoop_SpatterCone",20,-42,0,.5,2.6,8),
             ("Ingots",51,40,30,.75,1.6,1.6),("CrystalBlue",-53,-16,40,.8,1.4,3)]
COUNTS = dict(Columns=25, Rock=90, Tree=39, Totem=6, Vent=10, Brazier=6,
              Fern=155, Grass=275, Shrub=68, Pebbles=85)


def ground_ring(x, y, r):
    zs = [height(x, y)] + [height(x+u, y+v) for u, v in (polar(r*.7, i*45) for i in range(8))]
    return min(zs), max(zs), zs[0]


# Local landmarks take priority over incidental ground cover. Sizes and
# camera clearances are in metres, before scaling.
COVER = {"Fern":"EmberClump","Shrub":"AshTwig","Grass":"CoalSpray"}


def detail_mesh(kind):
    return kind if kind.startswith("SM_") else "SM_Magma_"+kind


def cluster(bounds,*items):
    return bounds,[("SM_MagmaLoop_"+k,n,r,h,size) for k,n,r,h,size in items]


DRESS = [
    cluster((-70,-29,-42,12),("ObsidianCrown",3,2.2,6,1),("OreCart",3,1.7,2.1,.94),("Buffer",3,1.7,2,1),("PickRack",4,1.7,2.2,1),("OreVein",5,1.8,2.6,.82)),
    ((-70,-29,-42,12), [("CrystalBig",5,2.8,7,.72),("CrystalBlue",22,1.3,3,1.22)]),
    cluster((-39,39,-13,63),("Beacon",1,1.8,8.3,1.15),("RuinGate",2,2.5,5,1),("Sentinel",3,1.3,5.5,1),("SignalFire",6,1,3.5,.9)),
    cluster((21,21,60,47),("Kiln",3,1.45,5,1.35),("Anvil",4,2,2.2,1),("Bellows",3,2,1.9,1),("QuenchTank",4,1.65,1.4,1),("IngotPallet",5,1.6,1.3,1)),
    ((21,21,60,47), [("Crucible",2,3,6,.6),("SM_Foundry_Chimney",3,2,10,.7),("Gear_Small",6,1.3,3,1)]),
    cluster((39,-28,69,13),("OrganPipes",5,1.9,6,1.2),("SlagHeap",9,2.1,2.5,1.15),("OreVein",5,1.85,2.6,1)),
    ((39,-28,69,13), [("Gear_Large",6,2.1,4,1),("Rock_C",9,1.6,3,1.3)]),
    cluster((-28,-24,29,14),("SignalFire",8,1,3.5,1),("CrackedPlate",13,1.6,.5,1),("RopeLava",8,1.95,.7,.8)),
    cluster((10,-61,38,-34),("Fumarole",4,2.2,3,1.2),("SpatterCone",5,2.2,2,1),("CinderPool",4,2.2,1,1),("RopeLava",8,1.95,.7,.8)),
    cluster((-44,-63,9,-36),("Breakwater",6,1.8,1.6,1.2),("Mooring",8,1.2,2,1),("IronLantern",9,.62,4,1),("OrganPipes",5,1.9,6,.78)),
    ((-44,-63,9,-36), [("CrystalBlue",4,1.3,3,.72)])]


def dressing(ground):
    used = [(x,y,r*s) for _,x,y,_,s,r,_ in LANDMARKS]
    rng = random.Random(253)
    for (x0,y0,x1,y1),items in DRESS:
        for name,n,r,h,size in items:
            for _ in range(450):
                if n==0:
                    break
                x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
                scale = rng.uniform(.75,1.1)*size
                rad = scale*r
                if coast(x,y)>.9 or route_dist(x,y)<CORRIDOR+rad+.25 or lava_dist(x,y)<rad+.45:
                    continue
                if any(math.hypot(x-u,y-v)<rad+q+.25 for u,v,q in used):
                    continue
                g = ground(x,y,rad)
                if not g or g[0]<.4 or g[1]-g[0]>1.5 or blocks_camera(x,y,g[0],rad,h*scale):
                    continue
                used.append((x,y,rad))
                yield (name,x,y,g[0],rng.uniform(0,360),scale,rad)
                n-=1


def scatter(kind_counts=COUNTS, seed=73, ground=ground_ring, exclude=()):
    result, used = {}, [(x,y,z,angle,scale,r) for _,x,y,z,angle,scale,r in exclude]
    for kind, count in kind_counts.items():
        rng = random.Random(f"{seed}-{kind}")
        lo, hi, floor, gap, scales, slope = M.RULES[kind]
        pts = result[kind] = []
        for _ in range(7500):
            if len(pts) == count:
                break
            x, y = rng.uniform(-88, 90), rng.uniform(-80, 78)
            scale = rng.uniform(*scales)
            r = scale*M.PROP_R[kind]
            if coast(x,y) > .84 or lava_dist(x,y) < 2+r:
                continue
            clearance = route_dist(x,y)-CORRIDOR-r
            if not lo <= clearance <= hi or any(math.hypot(x-p[0],y-p[1]) < r+p[5]+.2 for p in used):
                continue
            if any(math.hypot(x-p[0],y-p[1]) < gap for p in pts):
                continue
            g = ground(x, y, M.PROP_FOOT[kind]*scale)
            if not g or g[0] < floor or g[1]-g[0] > slope:
                continue
            z = (g[0]+g[2])/2 if kind in M.SMALL else g[0]
            if blocks_camera(x,y,z,r,scale*M.PROP_H.get(kind, 3 if kind not in M.SMALL else 1)):
                continue
            broad = ground(x,y,r/.7)
            if not broad or broad[0] < max(SEA+.2,z-.5):
                continue
            pts.append((x,y,z,rng.uniform(0,360),scale,r))
            used.append(pts[-1])
    return result


def independent():
    # Directed edge Menger: two paths iff deleting any one arc preserves reachability.
    # Only forks have two outgoing AND two incoming edges here.
    forks = {s["id"] for s in SPACES if s["labels"]}
    edges = [(s["id"], v) for s in SPACES for v in exits(s)]
    return sum(len(set.intersection(forks-{u}, *(set(distances(u,e)) for e in edges))) for u in forks)


def check():
    bad = []
    n = len(SPACES)
    if not (70 <= n <= 90 and SPACES[0]["kind"] == "Start" and
            sum(s["kind"]=="Start" for s in SPACES)==1):
        bad.append("size or start")
    for i,s in enumerate(SPACES):
        preds = [j for j,p in enumerate(SPACES) if i in exits(p)]
        if (s["id"] != i or len(DIST[i]) != n or s["prev"] not in preds
                or sorted(s["all_prevs"]) != preds or s["kind"] not in COL
                or len(set(exits(s))) != 1+(s["kind"]=="Fork")
                or len(set(s["labels"])) != 2*(s["kind"]=="Fork")
                or s["jar_ok"] != (s["kind"] in JAR_KINDS)):
            bad.append(f"links or kind at {i}")
        if any(math.dist(s["position"],p["position"]) < 4.5 for p in SPACES[:i]):
            bad.append(f"crowded stop {i}")
    forks = sum(s["kind"]=="Fork" for s in SPACES)
    if not 10 <= forks <= 14 or independent() != forks*(forks-1):
        bad.append("junction connectivity")
    for name,path in ROUTES.items():
        if not (3 <= len(path)-1 <= 8 and SPACES[path[0]]["labels"] and SPACES[path[-1]]["labels"]
                and all(not SPACES[i]["labels"] for i in path[1:-1])):
            bad.append(name)
    zones = Counter(SPACES[j]["zone"] for j in JARS)
    if min(zones.values()) < 3 or zones.keys() != {s["zone"] for s in SPACES} or len(JARS)-max(zones.values()) <= 12:
        bad.append("jar coverage")
    for target,eye in fallback():
        if any(height(x,y)>z for x,y,z in (mix(target,eye,k/32) for k in range(1,33))):
            bad.append(f"fallback blocked at {target}")
    for name,x,y,_,s,r,h in LANDMARKS:
        low,high,_ = ground_ring(x,y,r*s/.7)
        if (route_dist(x,y,False)<CORRIDOR+r*s or lava_dist(x,y)<2+r*s or low<=SEA+.2
                or high-low>.3 or blocks_camera(x,y,low,r*s,h*s)):
            bad.append(f"{name} {x} {y}")
    for i,(x,y,z,r) in enumerate(PLAZAS):
        low,high,_ = ground_ring(x,y,r/.7)
        if low < z-.05 or high > z+.05:
            bad.append(f"plaza {i}")
    for i,(_,x,y,_,s,r,_) in enumerate(LANDMARKS):
        if any(math.hypot(x-u,y-v)<s*r+t*q for _,u,v,_,t,q,_ in LANDMARKS[:i]):
            bad.append(f"landmark overlap {i}")
    for i,(x,y,r,q,_) in enumerate(POOLS):
        if min(r,q)<1.5 or any(math.hypot(x-u,y-v)<max(r,q)+max(a,b)+2 for u,v,a,b,_ in POOLS[:i]):
            bad.append(f"pool {i}")
        for dx,dy in (polar(.85*min(r,q), k*15) for k in range(24)):
            if not SEA+.2 < height(x+dx,y+dy) < LAVA-.05:
                bad.append(f"lava bed {i}")
    for a,b in SEGS+BRIDGE_SEGS:
        length = math.dist(a[:2],b[:2])
        if a[2]!=b[2] and abs(a[2]-b[2])> 1.2*(length-2*LAND):
            bad.append(f"slope {a} {b}")
        for k in range(33):
            x,y,_ = mix(a,b,k/32)
            z = deck(a,b,k/32)
            for off in (-2.9,-1.6,0,1.6,2.9):
                h = height(x+off*(b[1]-a[1])/length,y-off*(b[0]-a[0])/length)
                bridge = (a,b) in BRIDGE_SEGS
                if h<=SEA+.2 or h>z+.15 or (not bridge and h<z-.15):
                    bad.append(f"support {a} {b} at {k} {off}: {h:.2f} vs {z:.2f}")
                    break
            else:
                continue
            break
    for name,(a,b) in DROPS.items():
        if a[2]<=b[2] or any(deck(a,b,k/100)>deck(a,b,(k-1)/100) for k in range(1,101)):
            bad.append(name)
    for a,b in BRIDGE_SEGS:
        for t in (LAND/math.dist(a[:2],b[:2]),1-LAND/math.dist(a[:2],b[:2])):
            if abs(height(*mix(a,b,t)[:2])-deck(a,b,t))>.15:
                bad.append(f"floating landing {a} {b}")
    if clearance()<4 or {s["z"] for s in SPACES}!={SPACES[j]["z"] for j in JARS}:
        bad.append("overpass or tier coverage")
    return bad


def clearance():
    a,b = DROPS["FI"]
    t = M._cross(a,b,*segment("JH",4))
    # Low edge of the entire crossing, including the 45 cm deck.
    return deck(a,b,t+3.6/math.dist(a[:2],b[:2]))-.45-12


def plan(path="Saved/MagmaLoopPlan.png"):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB",(1440,1120),"#102030")
    d = ImageDraw.Draw(img)
    def pt(x,y):
        return (550+7*x,558-7*y)
    def font(size):
        for name in ("arialbd.ttf","DejaVuSans-Bold.ttf"):
            try:
                return ImageFont.truetype(name,size)
            except OSError:
                pass
        return ImageFont.load_default()
    def label(x,y,s,size=18,col="#fff2ce",anchor="mm"):
        d.text((x,y),s,font=font(size),anchor=anchor,
               fill=col,stroke_width=2,stroke_fill="#231e2a")
    for i in range(0,1100,3):
        for j in range(0,1120,3):
            x,y = (i-550)/7,(558-j)/7
            h = height(x,y)
            c = int(44+3*h)
            color = "#ef6433" if h<LAVA and lava_dist(x,y)<1 else (c,c-5,c+4)
            if h<SEA:
                color = "#174456"
            elif route_dist(x,y,False)<2.3:
                color = (c+40,c+25,c+15)
            d.rectangle((i,j,i+2,j+2),color)
    for name,ids in sorted(ROUTES.items(),key=lambda item:item[0] in DROPS):
        color = "#ffe09c" if name.startswith("cut") else "#fcf5ed"
        for u,v in zip(ids,ids[1:]):
            a,b = [pt(*SPACES[p]["position"][:2]) for p in (u,v)]
            edge = (SPACES[u]["position"],SPACES[v]["position"])
            color = "#ff734e" if edge in DROPS.values() else "#56d9ff" if edge==TUNNEL else "#ffda76" if edge in BRIDGE_SEGS else "#fcf5ed"
            d.line([a,b],"#322532",9)
            d.line([a,b],color,4)
            x,y = mix(a,b,.5)
            angle = math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
            d.polygon([(x+dx,y+dy) for dx,dy in (polar(9,angle+t) for t in (0,135,225))],color)
    row = 0
    label(1120,56,"THE CRATER",34,anchor="lm")
    label(1120,103,"NEXT  /  ALT",17,"#edbd70","lm")
    for s in SPACES:
        x,y = pt(s["x"],s["y"])
        r = 14 if s["labels"] else 9
        d.ellipse((x-r,y-r,x+r,y+r),COL[s["kind"]],"#ffdd73" if s["jar_ok"] else "white",3 if s["jar_ok"] else 1)
        if s["labels"]:
            row+=1
            label(x,y,str(row),15)
            label(1120,130+row*54,f"{row:02}    {'  /  '.join(s['labels'])}",16,anchor="lm")
    for x,y,title in [(-28,63,"LOOKOUT 31 m"),(-44,29,"MINE RUN"),(-18,26,"22 m"),(-59,-26,"GROTTO 6 m"),
                      (-26,-59,"START • ASH SHORE 2 m"),(31,-61,"VENTS"),(47,45,"FOUNDRY 20 m"),
                      (10,-10,"LAKE 8 m"),(-8,-25,"RIM 12 m"),(0,11,"OVERPASS"),(68,-5,"SLAG"),(-69,-9,"CAVE")]:
        label(*pt(x,y),title,15)
    for k,(code,color) in enumerate(COL.items()):
        x,y = 1128+141*(k%2),760+53*(k//2)
        d.ellipse((x-9,y-9,x+9,y+9),color,"#ffdd73" if code in JAR_KINDS else "white",2)
        label(x+18,y,dict(B="Plain",R="Lose 3",Y="+3 steps",E="Chance",W="Swap",X="Eruption",
                          G="+8 steps",C="-8 steps").get(code,code),16,anchor="lm")
    label(1120,1030,"Gold ring: the jar can stand here",16,"#ffe09c","lm")
    label(1120,1060,"Gold bridge   Red slide   Blue tunnel",16,"#ffe09c","lm")
    Path(path).parent.mkdir(exist_ok=True)
    img.save(path)
    return path


if __name__ == "__main__":
    ds = [v for d in DIST for v in d.values() if v]
    print(len(SPACES),Counter(s["kind"] for s in SPACES))
    print("jar sites",len(JARS),Counter(SPACES[j]["zone"] for j in JARS))
    print("diameter",max(ds),"mean",sum(ds)/len(ds),"within 18",sum(v<=18 for v in ds)/len(ds))
    pairs = independent()
    forks = sum(s["kind"]=="Fork" for s in SPACES)
    print(f"two edge-disjoint paths {pairs}/{len(ds)} = {pairs/len(ds):.2%}, "
          f"fork pairs {pairs/(forks*(forks-1)):.2%}")
    print("fork gaps",Counter(len(p)-1 for p in ROUTES.values()))
    jars = [d[j] for d in DIST for j in JARS if d[j]]
    print(f"to jar sites mean {sum(jars)/len(jars):.2f} max {max(jars)}")
    flat = [math.dist(a,b) for a,b in SEGS if math.dist(a,b)<10]
    print("ordinary spacing",sum(flat)/len(flat),"all ground",sum(math.dist(a,b) for a,b in SEGS)/len(SEGS))
    print("terrain fallback",fallback(),"clearance",clearance())
    for loop in ("ABCDEFGA","HIJH","ABA","DED","CDC","HFIJH","AGA","HFGH"):
        if all(u+v in ROUTES for u,v in zip(loop,loop[1:])):
            print(loop,sum(len(ROUTES[u+v])-1 for u,v in zip(loop,loop[1:])))
    print(plan())
    errors = check()
    if errors:
        raise SystemExit("\n".join(errors))
    print("check OK")
