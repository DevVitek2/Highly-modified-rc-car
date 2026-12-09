import bpy
import bmesh
import math
from mathutils import Matrix

# =========================================================
# RC CAR TESTING PLATFORM — BUMPER NOSE v1
#
# Takes the old bumper (3D_testing_platform/Bumper.STL) and replaces its small tilted
# lip (centre of the front beam, 53° lean, 20 mm tall) with a tall nose blade:
#   - same lean as the old lip, stretched up to the shock tower height
#   - V-shaped front (sharp ridge in the middle) that splits the air
#   - tapers towards the top, the V gets sharper towards the top
#   - two vent slots (air to the front of the car, less weight)
#   - spine rib behind it, braced on the bumper mount block, so a hit doesn't snap it
#
# Axes:  X = length (+X = front),  Y = width (0 = centre),  Z = height (z = 0 is the bumper bottom)
# Units: Blender meters, values typed as  mm * MM
# =========================================================

MM = 0.001
SRC  = "/home/vit/RC_car/3D_testing_platform/Bumper.STL"
OUT  = "/home/vit/RC_car/3D_testing_platform2/bumper_nose_v1"

# ---------------------------------------------------------
# MAIN VARIABLES
# ---------------------------------------------------------
nose_height  = 45.0 * MM   # top of the nose above the bumper bottom = top of the front shock tower (MEASURE)
lean         = 53.0        # deg from horizontal (old lip = 53°; bigger = more upright, top less far back)
thickness    =  3.0 * MM   # blade thickness (old lip was 2 mm)
base_half    = 30.0 * MM   # half width at the bottom (covers the old lip)
top_half     = 14.0 * MM   # half width at the top
base_sweep   =  6.0        # deg, V of the front at the bottom (follows the bumper arc)
top_sweep    = 20.0        # deg, V of the front at the top (sharper = more "blade")
nose_x0      = 37.3 * MM   # front ridge at the bottom (bumper front is at 37.4)
lip_cut_z    = 10.05 * MM  # old lip is removed above this height (rest of the bumper is 10 mm tall)

slot_y       =  8.0 * MM   # vent slots at y = +-8 mm
slot_length  = 14.0 * MM   # along the slope
slot_width   =  4.0 * MM
slot_pos     =  0.45       # slot centre, 0 = nose bottom, 1 = nose top (along the slope)

rib_width    =  4.0 * MM   # spine rib behind the nose
rib_x        = (12.0 * MM, 22.0 * MM)   # sits on the mount block (block is x 10..20, z 0..10)

# ---------------------------------------------------------
# SETUP
# ---------------------------------------------------------
if bpy.ops.object.mode_set.poll():
    bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for old in list(bpy.data.meshes):
    if old.users == 0:
        bpy.data.meshes.remove(old)
bpy.context.scene.unit_settings.length_unit = 'MILLIMETERS'

cot = 1.0 / math.tan(math.radians(lean))
H = nose_height
th = thickness / math.sin(math.radians(lean))    # horizontal thickness of the leaning blade


def x_front(z):
    """Front ridge of the blade at height z (vertical below z = 10 mm, leaning above)."""
    return nose_x0 - max(0.0, z - 10.0 * MM) * cot


def new_object(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def boolean(target, cutter, op):
    m = target.modifiers.new("b", 'BOOLEAN')
    m.object = cutter
    m.operation = op
    m.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    target.modifiers.remove(m)
    old = target.data
    target.data = new
    if old.users == 0:
        bpy.data.meshes.remove(old)
    me = cutter.data
    bpy.data.objects.remove(cutter, do_unlink=True)
    bpy.data.meshes.remove(me)


# ---------------------------------------------------------
# STEP 1: IMPORT THE OLD BUMPER, turn it so Z is up, centre it in Y
#   STL axes: X = front, Y = height, Z = width (0..115)
# ---------------------------------------------------------
bpy.ops.import_mesh.stl(filepath=SRC, global_scale=MM)
bumper = bpy.context.selected_objects[0]
bumper.name = "Bumper_nose"
bumper.data.transform(Matrix.Translation((0, 57.5 * MM, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X'))

# ---------------------------------------------------------
# STEP 2: REMOVE THE OLD TILTED LIP (everything above 10 mm) and close the cut
# ---------------------------------------------------------
bm = bmesh.new()
bm.from_mesh(bumper.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                       plane_co=(0, 0, lip_cut_z), plane_no=(0, 0, 1), clear_outer=True)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary])
bm.to_mesh(bumper.data)
bm.free()

# ---------------------------------------------------------
# STEP 3: NOSE BLADE — horizontal V-shaped sections lofted from z = 9 mm to the top
# ---------------------------------------------------------
def section(z):
    t = max(0.0, (z - 10.0 * MM) / (H - 10.0 * MM))
    hw = base_half + (top_half - base_half) * t
    back = hw * math.tan(math.radians(base_sweep + (top_sweep - base_sweep) * t))
    xf = x_front(z)
    return [(xf, 0.0), (xf - back, -hw), (xf - back - th, -hw),
            (xf - th, 0.0), (xf - back - th, hw), (xf - back, hw)]

bm = bmesh.new()
levels = [9.0 * MM, 10.0 * MM, H]
rings = [[bm.verts.new((x, y, z)) for x, y in section(z)] for z in levels]
for a, b in zip(rings, rings[1:]):
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((a[i], a[j], b[j], b[i]))
bm.faces.new(rings[0])
bm.faces.new(rings[-1])
nose = new_object("nose", bm)

# ---------------------------------------------------------
# STEP 4: SPINE RIB — from the mount block up into the back of the blade
# ---------------------------------------------------------
def z_back(x):
    """Height where the back of the blade passes x."""
    return 10.0 * MM + (nose_x0 - th - x) / cot

x0, x1 = rib_x
rib_pts = [(x0, 9.0 * MM), (x1, 9.0 * MM), (x1, z_back(x1) + 1.0 * MM), (x0, min(z_back(x0) + 1.0 * MM, H - 2.0 * MM))]
bm = bmesh.new()
a = [bm.verts.new((x, -rib_width / 2, z)) for x, z in rib_pts]
b = [bm.verts.new((x,  rib_width / 2, z)) for x, z in rib_pts]
for i in range(4):
    j = (i + 1) % 4
    bm.faces.new((a[i], a[j], b[j], b[i]))
bm.faces.new(a[::-1])
bm.faces.new(b)
rib = new_object("rib", bm)

boolean(bumper, nose, 'UNION')
boolean(bumper, rib, 'UNION')

# ---------------------------------------------------------
# STEP 5: VENT SLOTS through the blade (rounded slots running along the slope)
# ---------------------------------------------------------
up  = (-cot, 0.0, 1.0)                                   # along the slope, upwards
ln  = math.sqrt(cot * cot + 1.0)
up  = tuple(c / ln for c in up)
nrm = (math.sin(math.radians(lean)), 0.0, math.cos(math.radians(lean)))   # blade normal, forwards
s_len = (H - 10.0 * MM) * ln                             # slope length of the blade
zc = 10.0 * MM + slot_pos * (H - 10.0 * MM)
r = slot_width / 2
outline = []
for side, a0 in ((1, -90), (-1, 90)):                    # two half circles = rounded slot (u along slope, v across)
    cu = side * (slot_length / 2 - r)
    outline += [(cu + r * math.cos(math.radians(a0 + 180 * i / 12)), r * math.sin(math.radians(a0 + 180 * i / 12)))
                for i in range(13)]
bm = bmesh.new()
for sy in (1, -1):
    c = (x_front(zc), sy * slot_y, zc)
    a = [bm.verts.new(tuple(c[k] + u * up[k] + v * (k == 1) - 8 * MM * nrm[k] for k in range(3))) for u, v in outline]
    b = [bm.verts.new(tuple(c[k] + u * up[k] + v * (k == 1) + 4 * MM * nrm[k] for k in range(3))) for u, v in outline]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(a[::-1])
    bm.faces.new(b)
boolean(bumper, new_object("slots", bm), 'DIFFERENCE')

# ---------------------------------------------------------
# EXPORT + REPORT
# ---------------------------------------------------------
bpy.ops.object.select_all(action='DESELECT')
bumper.select_set(True)
bpy.context.view_layer.objects.active = bumper
bpy.ops.export_mesh.stl(filepath=OUT + ".stl", use_selection=True, global_scale=1000)
bpy.ops.wm.save_as_mainfile(filepath=OUT + ".blend")

bm = bmesh.new()
bm.from_mesh(bumper.data)
nm = sum(1 for e in bm.edges if not e.is_manifold)
V, E, F = len(bm.verts), len(bm.edges), len(bm.faces)
bm.free()
dims = bumper.dimensions
print(f"Bumper nose v1: {dims.x / MM:.1f} x {dims.y / MM:.1f} x {dims.z / MM:.1f} mm, nose top {H / MM:.0f} mm, "
      f"lean {lean:.0f}°, top front edge at x = {x_front(H) / MM:.1f} mm (bumper mount face x = 0), "
      f"slope length {s_len / MM:.0f} mm, non-manifold edges: {nm}, genus {(2 - (V - E + F)) // 2}")
