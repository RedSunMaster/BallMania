"""Compare the old and new silhouettes at board camera elevation."""
import bpy, os, sys, math
from mathutils import Vector
here=os.path.dirname(__file__)
sys.path[:0]=[here,os.path.join(here,"assets")]
import biscuit,magma,kit_lib
kit_lib.reset_scene()
old=magma.build_cookie_jar()[0]
body=biscuit.body()[0]
lid=biscuit.lid()[0]
old.location.y=-1.4
body.location.y=lid.location.y=1.4
lid.location.z=1.68
biscuit.filling()[0].location.y=1.4
# Cut away the front window in the opaque workbench preview.
import bmesh
bm=bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index==list(biscuit.SLOTS).index("Glass") and f.calc_center_median().x>0],context="FACES")
bm.to_mesh(body.data)
bm.free()
palette=dict(GlassBelly=(.6,.8,1),Cream=(.98,.87,.66),Berry=(.9,.018,.05),Honey=(1,.56,.025),Dough=(.59,.26,.05),
             Cocoa=(.075,.022,.012),Milk=(1,1,1),Glass=(.42,.68,.8),GlassDark=(.2,.4,.5),
             Lid=(.9,.03,.035),Band=(1,.6,.02),Cookie=(.55,.3,.09),Chip=(.06,.03,.02))
for m in bpy.data.materials:
    if m.name in palette:m.diffuse_color=(*palette[m.name],1)
scene=bpy.context.scene
bpy.ops.object.camera_add(location=(7,0,5))
cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=5.9
scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_cavity=True
scene.render.resolution_x,scene.render.resolution_y=960,520
scene.render.resolution_percentage=100
scene.render.filepath=os.path.join(kit_lib.ROOT,'Saved','JarReview',sys.argv[-1]+'.png')
bpy.ops.render.render(write_still=True)
