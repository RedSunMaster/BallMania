"""Fast look at the Clockwork Square with its towers part way through their cycle (no engine).
blender --background --python Tools/blender/preview_square.py   -> Saved/LightningRod/square/blend_*.png"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "assets")]
import bpy
from mathutils import Vector
import kit_lib as K, props_palette as P, clockwork_square as C
K.reset_scene()
def paint(o):
    for i, m in enumerate(o.data.materials):
        x = bpy.data.materials.new("p_" + m.name); x.diffuse_color = (*P.preview_colour(C.SLOT[m.name], C.EXTRA_COLOURS), 1); o.data.materials[i] = x
paint(C.build_arena()[0])
for a, z in zip(C.TOWER_DEGS, (7.4, 5.0, 5.0, 6.4)):
    t = C.build_tower()[0]; paint(t); t.location = C.pt(C.TOWER_AT, a, z)
def ball(x, y, z, c=(1, .25, .55, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.25, location=(x, y, z + .25)); m = bpy.data.materials.new("b"); m.diffuse_color = c; bpy.context.object.data.materials.append(m)
for r, d in ((1, 10), (5, 80), (8.4, 170), (11.5, 250), (12, 330)): ball(*C.pt(r, d, C.height(r, d)))
sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = 1400, 850
sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_backface_culling = True; sh.show_object_outline = True
sh.show_shadows = True; sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 1000
for n, e, t, f in (("top", (0, -20, 31), (0, -0.5, 1), 28), ("player", (3, -13, 8.4), (-1, 3, 2), 22), ("low", (-1.5, 1, 2.6), (12, -4, 5), 20)):
    cam.location = e; cam.rotation_euler = (Vector(t) - Vector(e)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = f
    sc.render.filepath = os.path.join(K.ROOT, "Saved", "LightningRod", "square", "blend_%s.png" % n); bpy.ops.render.render(write_still=True)
