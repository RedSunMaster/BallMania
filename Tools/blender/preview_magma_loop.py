"""blender --background --python Tools/blender/preview_magma_loop.py"""
import ast
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE/"assets")]
import kit_lib
import magma_loop as loop
import magma as kit
import magma_loop_layout as L

kit_lib.reset_scene()
assert not L.check(), L.check()
scene = bpy.context.scene
assets = {a.name:a for a in kit.ASSETS+loop.ASSETS}
palette = next(ast.literal_eval(t.value) for t in ast.parse((HERE.parent/"magma_import.py").read_text(
    encoding="utf-8-sig")).body if isinstance(t,ast.Assign) and getattr(t.targets[0],"id",None)=="COLOURS")
cache = {}


def place(name, pos, yaw=0, scale=1):
    if name in cache:
        ob = cache[name].copy()
        scene.collection.objects.link(ob)
    else:
        a = assets[name]
        ob,*collision = a.build()
        for c in collision:
            bpy.data.objects.remove(c,do_unlink=True)
        cache[name] = ob
        for k,slot in enumerate(list(ob.data.materials)):
            key = a.slots[slot.name].split("/")[-1].removeprefix("MI_Kit_")
            mat = bpy.data.materials.get("loop_"+key)
            if not mat:
                mat = bpy.data.materials.new("loop_"+key)
                mat.use_nodes = True
                shader = mat.node_tree.nodes.get("Principled BSDF").inputs
                rgb,_,power,rough,*glow = palette.get(key,((1,.41,.025),0,1,.8))
                shader["Base Color"].default_value = (*rgb,1)
                shader["Roughness"].default_value = rough
                shader["Emission Color"].default_value = (*(glow or [rgb])[0],1)
                shader["Emission Strength"].default_value = power
            ob.data.materials[k] = mat
    ob.location = pos
    ob.rotation_euler.z = math.radians(yaw)
    ob.scale = scale if isinstance(scale,tuple) else (scale,)*3
    return ob


for a in loop.ASSETS[:5]:
    ob = place(a.name,(0,0,0))
    if a.name.endswith("Slides"):
        continue
    assert min(f.normal.z for f in ob.data.polygons)>0, a.name
mesh = cache[loop.PREFIX+"Terrain"].data
bvh = BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])


def ground(x,y,r):
    heights = [bvh.ray_cast((x+dx,y+dy,60),(0,0,-1))[0] for dx,dy in
               [(0,0)]+[L.polar(.7*r,i*45) for i in range(8)]]
    if None in heights:
        return None
    zs = [p.z for p in heights]
    return min(zs),max(zs),zs[0]


for a,b in L.SEGS:
    if a[2]==b[2]:
        for k in range(25):
            x,y,z = L.mix(a,b,k/24)
            assert abs(ground(x,y,0)[0]-z)<.1, (x,y,z)
for x,y,r,q,_ in L.POOLS:
    assert ground(x,y,min(r,q))[1]<L.LAVA
for s in L.SPACES:
    if s["kind"]=="Start":
        continue
    else:
        x,y,_,dx,dy=L.SIGHT[s["id"]]
        face="Loss" if s["kind"]=="R" else L.MESH[s["kind"]]
        place("SM_Board_Space_"+face,s["position"],math.degrees(math.atan2(-dy,-dx)))
for kind,a,b in L.BRIDGES+[("Stairs",*p) for p in L.STAIRS]:
    length = math.dist(a[:2],b[:2])
    run = length-2*L.LAND
    yaw = math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))-90
    start = (*L.mix(a,b,L.LAND/length)[:2],a[2])
    pos = start if kind in ("RopeBridge","Stairs") else L.mix(a,b,.5)
    scale = {"RopeBridge":(1.4,run/10,1),"StoneBridge":(1,run/10,1),
             "IronBridge":(1,run/12,1),"Stairs":(4.4,run,b[2]-a[2])}[kind]
    place("SM_Magma_"+kind,pos,yaw,scale)
a,b = L.TUNNEL
place("SM_Magma_TunnelArch",L.mix(a,b,.5),math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))-90,(1.16,.77,1.04))
for kind,x,y,yaw,s,r,h in L.LANDMARKS:
    place(L.detail_mesh(kind),(x,y,ground(x,y,r*s)[0]),yaw,s)
details=list(L.dressing(ground))
for kind,x,y,z,yaw,s,r in details:
    offset={"Gear_Large":1.14,"Gear_Small":.68}.get(kind,0)*s
    if L.detail_mesh(kind) in assets:
        place(L.detail_mesh(kind),(x,y,z+offset),yaw,s)
for kind,pts in L.scatter(ground=ground,exclude=details).items():
    for i,(x,y,z,yaw,s,r) in enumerate(pts):
        place(loop.PREFIX+L.COVER[kind] if kind in L.COVER else "SM_Magma_"+("Rock_"+"ABC"[i%3] if kind=="Rock" else kind),(x,y,z),yaw,s)

# Validate the actual assembled sightlines including deck, tunnel, props and arch.
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
blocked = []
for i,(x,y,z,u,v) in enumerate(L.SIGHT):
    target = Vector((x,y,z+.8))
    def occluded(out,up):
        ray = Vector((out*u,out*v,up))
        return scene.ray_cast(deps,target,ray.normalized(),distance=ray.length)[0]
    if occluded(21,14.7):
        blocked.append(i)
        assert not occluded(6.3,25.2),i
print("Assembled camera fallback",blocked,flush=True)
if "--check" in sys.argv:
    sys.exit(0)

scene.world = bpy.data.worlds.new("Dusk")
scene.world.color = (.32,.27,.45)
bpy.ops.object.light_add(type="SUN",location=(0,0,50))
sun = bpy.context.object
sun.rotation_euler = (.68,-.65,-.2)
sun.data.energy = 3
sun.data.color = (1,.72,.5)
sun.data.angle = .16
for x,y,rx,ry,_ in L.POOLS:
    bpy.ops.object.light_add(type="POINT",location=(x,y,10))
    light = bpy.context.object.data
    light.energy,light.color,light.shadow_soft_size = rx*190,(1,.13,.01),rx*.55
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
scene.render.engine = "CYCLES"
scene.cycles.samples = 3
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.resolution_x,scene.render.resolution_y = 1000,750
scene.view_settings.view_transform = "Khronos PBR Neutral"
scene.render.image_settings.file_format = "PNG"
for name,eye,target,width in [
        ("Overview",(-48,-178,135),(-2,0,8),216),
        ("Top",(0,0,190),(0,0,0),200),
        ("Side",(-140,-115,63),(-5,0,12),182),
        ("Overpass",(10,9,17),(-6,5,15),0),
        ("Tunnel",(-64,-24,10),(-65,-9,8),0),
        ("Drop",(-54,64,49),(-25,44,26),0)]:
    if "--" in sys.argv and name not in sys.argv[sys.argv.index("--")+1:]:
        continue
    cam.location = eye
    cam.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat("-Z","Y").to_euler()
    if name=="Top":
        cam.rotation_euler = (0,0,0)
    cam.data.type = "ORTHO" if width else "PERSP"
    cam.data.ortho_scale = width or 1
    cam.data.lens = 31
    cam.data.clip_end = 1000
    scene.render.filepath = str(HERE.parents[1]/"Saved"/("MagmaLoop"+name+".png"))
    bpy.ops.render.render(write_still=True)
