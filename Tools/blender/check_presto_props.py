"""Do any props, crates or ropes cut into each other, the columns, pillars or curtains? Crates resting on crates are lifted 1 cm first, so touching isn't a cut.
    blender --background --python Tools/blender/check_presto_props.py"""
import sys,os,math
R=os.path.dirname(os.path.abspath(__file__))
sys.path[:0]=[R,os.path.join(R,'assets'),os.path.dirname(R)]
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import kit_lib as K,presto_stage as S,presto_house as H,props_gear as G,hey_presto_set as T
B={a.name:a for m in(S,H,G) for a in m.ASSETS}
for wings in(False,True):
    out=[]
    cache={}
    for i,p in enumerate(T.placements(S.LAY,wings)):
        near=p['mesh'][10:] in('Column','Pillar','Drape_L','Drape_R','Backdrop','Balustrade')
        if not(p['group'] in('Dressing','Ropes') or near) or (wings and p['tag']=='NoExtension'): continue
        if p['mesh'] not in cache:
            o=B[p['mesh']].build()[0]
            cache[p['mesh']]=([v.co.copy() for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
        vs,fs=cache[p['mesh']]
        s=p['scale'] if isinstance(p['scale'],(tuple,list)) else (p['scale'],)*3
        M=Matrix.Translation((p['x']/100,-p['y']/100,p['z']/100+(0.01 if p['z']>50 else 0)))@Matrix.Rotation(-math.radians(p['yaw']),4,'Z')@Matrix.Diagonal((*s,1))
        out.append((p['mesh'][3:],p['x'],p['y'],BVHTree.FromPolygons([M@v for v in vs],fs)))
    hit=[(a[:3],b[:3]) for i,a in enumerate(out) for b in out[:i] if not all(any(k in q[0] for k in('Rope',)) for q in(a,b)) and not all(any(k in q[0] for k in('Column','Pillar','Drape','Backdrop','Balustrade')) for q in(a,b)) and a[3].overlap(b[3])]
    print('CROSS',wings,hit or 'none')
