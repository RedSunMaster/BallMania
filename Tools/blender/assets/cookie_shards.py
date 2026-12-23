"""Standalone board currency export. Run with Blender -b -P as described in HANDOVER.md."""
from pathlib import Path
from math import sin, cos, tau
import json, sys, subprocess, tempfile

ASSETS = []  # Standalone export, excluded from the shared kit manifest.
HERE = Path(__file__).resolve()
OUT = HERE.parents[3] / "Imports/Board/Shards"
PALETTE = dict(Dough="ffb745", Toast="c05a20", Break="ffda83", Chocolate="401b24", Glaze="874036")
# Profiles run around the crust first, then across the snapped edge. Units are cm.
PIECES = [
    ("A", 8, [(-13,-4),(-12,1),(-9,6),(-5,9),(0,10),(5,9),(9,6),(12,2),(13,-2),
              (8,-3),(7,-6),(3,-5),(0,-10),(-3,-6),(-7,-7),(-6,-4)],
     [(-7,1,2.35),(0,5,2.1),(6,1,2.55),(-1,-3,1.85)]),
    ("B", 6, [(-11,7),(-6,10),(0,11),(6,10),(11,6),(13,1),(13,-5),
              (8,-4),(5,-8),(2,-6),(-1,-11),(-4,-5),(-3,-2),(-8,-1),(-7,3)],
     [(-4,5,2.2),(4,6,1.9),(8,0,2.2),(1,-2,2.55)]),
    ("C", 6, [(-12,-6),(-13,0),(-11,5),(-7,9),(-2,11),(3,11),(8,9),
              (5,5),(10,3),(6,-1),(9,-6),(3,-5),(0,-10),(-5,-5),(-8,-8)],
     [(-7,2,2.5),(-1,6,2.2),(3,0,2.1),(-2,-3,1.65)]),
    ("Crumb", 3, [(-5,0),(-3,3),(1,4),(5,1),(2,-3),(-1,-2),(-3,-4)], [])]


def build(piece):
    suffix, arc, outline, chips = piece
    m = kit.Mesh("SM_Board_CookieShard_" + suffix, list(PALETTE)[:5 if chips else 3])
    def ring(points, z):
        return kit.add_ring(m, [(x/100,y/100,z/100) for x,y in points])
    h = 3 if chips else 2
    rings = []
    for scale,z in [(.89,-h),(1,-h+.85),(1,h-1.35),(.9,h)]:
        rings.append(ring([(scale*x, scale*y) for x,y in outline],z))
    kit.cap(m,rings[0],"Toast",up=False)
    kit.cap(m,rings[-1],"Dough")
    for k,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(len(a)):
            j=(i+1)%len(a)
            slot = ("Toast" if k<2 else "Dough") if i<arc else ("Break" if k else "Toast")
            m.face([a[i],a[j],b[j],b[i]],slot)
    for n,(x,y,r) in enumerate(chips):
        def chip(scale,z):
            return ring([(x+r*scale*cos(tau*i/7+n),y+r*scale*.91*sin(tau*i/7+n)) for i in range(7)],z)
        base,mid,top=chip(1,h-.45),chip(.95,h+.48),chip(.61,h+1.05)
        kit.cap(m,base,"Chocolate",up=False)
        kit.bridge(m,base,mid,"Chocolate")
        kit.bridge(m,mid,top,"Chocolate")
        kit.cap(m,top,"Glaze")
    if chips:
        freckles = {"A":[(-4,5),(3,2),(9,-1),(-5,-2),(2,-4)],
                    "B":[(-7,6),(0,3),(6,-3),(9,4),(-2,1)],
                    "C":[(-9,-2),(-5,6),(3,7),(5,-3),(-2,1)]}
        for i,(x,y) in enumerate(freckles[suffix]):
            r=.54 if i%2 else .78
            foot=ring([(x-r,y),(x+.2,y-r*.7),(x+r,y+.3),(x,y+r*.8)],h-.09)
            peak=m.bm.verts.new((x/100,y/100,(h+.22)/100))
            kit.cap(m,foot,"Toast",up=False)
            for j in range(4):
                m.face([foot[j-1],foot[j],peak],"Toast")
    return m.finish(triangulate=True)


def export():
    kit.reset_scene()
    kit.FBX_DIR = str(OUT)
    data=[]
    for piece in PIECES:
        obj=build(piece)
        kit.export_fbx(obj.name,[obj])
        me=obj.data
        data.append([([list(me.vertices[i].co) for i in t.vertices],me.materials[t.material_index].name)
                     for t in me.loop_triangles])
        print(obj.name,len(data[-1]),flush=True)
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/"triangles.json"
        path.write_text(json.dumps(data))
        subprocess.run(["python",str(HERE),str(path)],check=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    if "bpy" in sys.modules or "--background" in sys.argv or "-b" in sys.argv:
        sys.path.insert(0,str(HERE.parents[1]))
        import kit_lib as kit
        export()
    else:
        sys.path.insert(0,str(HERE.parents[1]))
        from shard_sheet import draw
        draw(json.loads(Path(sys.argv[1]).read_text()),PALETTE,OUT)
