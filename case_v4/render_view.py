import bpy
import os
from mathutils import Vector

# =========================================================
# Renders the view assembly.blend opens on (3/4 from the front left, solid
# shading in the material colours) to case_v4/renders/assembly_v5.png.
#
# Run:  blender -b case_v4/assembly.blend --python case_v4/render_view.py
# =========================================================

C4 = os.path.dirname(bpy.data.filepath)
OUT = os.path.join(C4, "renders", "assembly_v5.png")

sc = bpy.data.scenes["Car"] if "Car" in bpy.data.scenes else bpy.context.scene

# same direction as the saved viewport (from (300, 240, 170)), a bit lower so the bumper fits
target = Vector((0, -8, -22))
eye = Vector((300, 240, 170))
eye = target + (eye - target).normalized() * 390

cam_data = bpy.data.cameras.new("view_cam")
cam_data.lens = 50
cam_data.sensor_width = 72          # the 3D viewport uses a 72 mm sensor for its lens
cam_data.clip_start, cam_data.clip_end = 0.5, 20000
cam = bpy.data.objects.new("view_cam", cam_data)
sc.collection.objects.link(cam)
cam.location = eye
cam.rotation_euler = (target - eye).to_track_quat('-Z', 'Y').to_euler()
sc.camera = cam

r = sc.render
r.engine = 'BLENDER_WORKBENCH'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
r.film_transparent = False
r.image_settings.file_format = 'PNG'
r.filepath = OUT

d = sc.display
d.render_aa = '32'
s = d.shading
s.light = 'STUDIO'
s.color_type = 'MATERIAL'
s.show_cavity = True
s.cavity_type = 'BOTH'
s.show_object_outline = True
s.object_outline_color = (0.05, 0.05, 0.05)
s.show_specular_highlight = True
s.background_type = 'VIEWPORT'
s.background_color = (0.045, 0.048, 0.052)

if sc.world is None:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.045, 0.048, 0.052)

bpy.ops.render.render(write_still=True)
print("Saved", OUT)
