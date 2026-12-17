import bpy
import bmesh
import math
import os
from mathutils import Matrix, Vector

# =========================================================
# ASSEMBLY: every printed part on the car, plus a print layout.
#
#   Scene "Car"          all parts in the car frame (x forward, y left, z up,
#                        z = 0 is the strip top), with the strip, the real
#                        tail mounts and the screws. Collections:
#                          New parts  pods v5, bumper v2, rear wing
#                          On the car strip (measured proxy), tail mounts v3
#                          Hardware   M4 screws + nuts
#   Scene "Print layout" every STL from case_v4/stl that is current, in print
#                        orientation, laid out side by side.
#
# Also checks that no new part overlaps the strip, the tail mounts or the screws.
#
# Run:  blender -b --python case_v4/assembly.py      (after case_v4.py and wing_v1.py)
# Out:  case_v4/assembly.blend
# =========================================================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in globals() \
    else "/home/vit/projects/Highly-modified-rc-car"
C4 = os.path.join(ROOT, "case_v4")

bpy.ops.wm.read_factory_settings(use_empty=True)
car = bpy.context.scene
car.name = "Car"
for sc in (car,):
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.001
    sc.unit_settings.length_unit = 'MILLIMETERS'


def lin(h):
    return tuple(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4))


def mat(name, hexcol, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    col = lin(hexcol)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*col, 1)          # solid-mode viewport colour
    m.roughness = rough
    m.metallic = metal
    return m


PETG = mat("PETG black", "26282c", 0.35)
TPU = mat("TPU orange", "ff6a13", 0.75)
PLA = mat("PLA orange (on the car)", "ff5a0a", 0.55)
STEEL = mat("Steel", "c8c8cc", 0.25, 1.0)


def coll(name, parent):
    c = bpy.data.collections.new(name)
    parent.children.link(c)
    return c


NEW = coll("New parts", car.collection)
OLD = coll("On the car", car.collection)
HW = coll("Hardware", car.collection)


def put(ob, c, m):
    for u in list(ob.users_collection):
        u.objects.unlink(ob)
    c.objects.link(ob)
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def mesh_from_bm(name, bm, c, m):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    c.objects.link(ob)
    return put(ob, c, m)


def link_from(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    return {o.name: o for o in dst.objects}


# ---------------------------------------------------------------- new parts
case = link_from(os.path.join(C4, "case_v4.blend"), ["pod_L", "pod_R", "bumper_v2"])
pods = [put(case["pod_L"], NEW, PETG), put(case["pod_R"], NEW, PETG)]
bumper = put(case["bumper_v2"], NEW, TPU)
case["pod_L"].name, case["pod_R"].name = "pod_L_v5", "pod_R_v5"

wing_names = ["wing_base", "wing_strut", "wing_strut_R", "wing_blade", "wing_endplate_L",
              "wing_endplate_R", "wing_saddle_6", "wing_saddle_6_R"]
wing = link_from(os.path.join(C4, "wing_v1.blend"), wing_names)
for n, o in wing.items():
    put(o, NEW, TPU if "strut" in n else PETG)

# ---------------------------------------------------------------- strip (measured proxy)
bm = bmesh.new()
pts = []
for cx, cy, a0 in ((79 - 4, 13.85 - 4, 0), (-98 + 4, 13.85 - 4, 90), (-98 + 4, -13.85 + 4, 180), (79 - 4, -13.85 + 4, 270)):
    for i in range(9):
        a = math.radians(a0 + 90 * i / 8)
        pts.append((cx + 4 * math.cos(a), cy + 4 * math.sin(a)))
f = bm.faces.new([bm.verts.new((x, y, -5)) for x, y in pts])
r = bmesh.ops.extrude_face_region(bm, geom=[f])
for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
    v.co.z = 0
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
strip = mesh_from_bm("strip (measured proxy)", bm, OLD, PLA)
bm = bmesh.new()
for k in range(17):
    for y in (-8, 8):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=2.5, radius2=2.5, depth=12,
                              matrix=Matrix.Translation((70 - 10 * k, y, -2.5)))
holes = bpy.data.objects.new("holes", bpy.data.meshes.new("holes"))
bm.to_mesh(holes.data)
bm.free()
car.collection.objects.link(holes)
m = strip.modifiers.new("holes", 'BOOLEAN')
m.object = holes
m.solver = 'EXACT'
dg = bpy.context.evaluated_depsgraph_get()
strip.data = bpy.data.meshes.new_from_object(strip.evaluated_get(dg))
strip.modifiers.clear()
bpy.data.objects.remove(holes)
strip.data.materials.clear()
strip.data.materials.append(PLA)

# ---------------------------------------------------------------- tail mounts (repo STLs)
mounts = []
for name, front in (("tail_mount_v3_rear", False), ("tail_mount_v3_front", True)):
    bpy.ops.wm.stl_import(filepath=os.path.join(ROOT, "stl", name + ".stl"))
    o = bpy.context.selected_objects[0]
    o.data.transform(Matrix.Rotation(math.pi, 4, 'X'))                   # pad up
    o.data.transform(Matrix.Translation((10.25, 0.23, -5 + 13.12)))       # pad top -> strip bottom, bolt at x = -70
    if front:
        o.data.transform(Matrix.Rotation(math.pi, 4, 'Z'))
    mounts.append(put(o, OLD, PLA))


# ---------------------------------------------------------------- hardware
def screw(x, y, z_head, length, name):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=8, radius=3.8,
                              matrix=Matrix.Translation((x, y, z_head)) @ Matrix.Scale(0.58, 4, (0, 0, 1)))
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, y, z_head),
                           plane_no=(0, 0, -1), clear_outer=True)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=1.95, radius2=1.95, depth=length,
                          matrix=Matrix.Translation((x, y, z_head - length / 2)))
    return mesh_from_bm(name, bm, HW, STEEL)


def nut(x, y, z_top, name):
    bm = bmesh.new()                            # corners along x, like the pocket in the tongue
    r = 7.0 / math.sqrt(3)
    ring = [(x + r * math.cos(k * math.pi / 3), y + r * math.sin(k * math.pi / 3)) for k in range(6)]
    f = bm.faces.new([bm.verts.new((u, v, z_top - 3.2)) for u, v in ring])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = z_top
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return mesh_from_bm(name, bm, HW, STEEL)


hw = []
for xc in (-30.0, 40.0):                       # pods: M4 x 12 down through the strip into the tongue nut
    for y in (8.0, -8.0):
        hw.append(screw(xc, y, 0.0, 12, f"M4x12 pod {xc:+.0f}"))
        hw.append(nut(xc, y, -6.6, f"M4 nut pod {xc:+.0f}"))
for x, y in ((-90.0, 8.0), (-80.0, -8.0)):    # wing base: M4 x 16 through base + strip, nut under the strip
    hw.append(screw(x, y, 6.0, 16, "M4x16 wing base"))
    hw.append(nut(x, y, -5.0, "M4 nut wing base"))


# ---------------------------------------------------------------- overlap check
def volume(o):
    bm = bmesh.new()
    bm.from_object(o, bpy.context.evaluated_depsgraph_get())
    bm.transform(o.matrix_world)
    v = bm.calc_volume(signed=False)
    bm.free()
    return v


def overlap(a, b):
    t = a.copy()
    t.data = a.data.copy()
    car.collection.objects.link(t)
    m = t.modifiers.new("i", 'BOOLEAN')
    m.object = b
    m.operation = 'INTERSECT'
    m.solver = 'EXACT'
    bpy.context.view_layer.update()
    v = volume(t)
    bpy.data.objects.remove(t)
    return v


new_parts = pods + [wing[n] for n in wing_names]
others = [strip] + mounts + hw
print("OVERLAP CHECK (mm3, should all be ~0):")
worst = 0.0
for a in new_parts:
    for b in others + [p for p in new_parts if p is not a]:
        v = overlap(a, b)
        worst = max(worst, v)
        if v > 0.01:
            print(f"  {a.name} x {b.name}: {v:.2f}")
sanity = pods[0].location.y
pods[0].location.y -= 12                        # left pod is at +y: -y pushes it into the strip
print(f"  sanity (pod_L moved 12 mm into the strip): {overlap(pods[0], strip):.0f} mm3 (must be > 0)")
pods[0].location.y = sanity
print(f"  worst overlap of a new part: {worst:.2f} mm3")

# ---------------------------------------------------------------- print layout scene
lay = bpy.data.scenes.new("Print layout")
lay.unit_settings.system = 'METRIC'
lay.unit_settings.scale_length = 0.001
lay.unit_settings.length_unit = 'MILLIMETERS'
files = [("pod_L_v5", PETG, 1), ("pod_R_v5", PETG, 1), ("bumper_v2", TPU, 1), ("wing_base", PETG, 1),
         ("wing_blade", PETG, 1), ("wing_strut_L", TPU, 1), ("wing_strut_R", TPU, 1), ("wing_endplate_L", PETG, 1),
         ("wing_endplate_R", PETG, 1), ("wing_saddle_0", PETG, 2), ("wing_saddle_6", PETG, 2),
         ("wing_saddle_12", PETG, 2)]
x = 0.0
for name, m, count in files:
    for i in range(count):
        bpy.ops.wm.stl_import(filepath=os.path.join(C4, "stl", name + ".stl"))
        o = bpy.context.selected_objects[0]
        for u in list(o.users_collection):
            u.objects.unlink(o)
        lay.collection.objects.link(o)
        o.name = name if count == 1 else f"{name} ({i + 1})"
        o.data.materials.clear()
        o.data.materials.append(m)
        bb = [Vector(c) for c in o.bound_box]
        w = max(v.x for v in bb) - min(v.x for v in bb)
        o.location.x = x - min(v.x for v in bb)
        x += w + 12
bpy.ops.mesh.primitive_plane_add(size=1, location=(x / 2 - 6, 0, -0.05))
bed = bpy.context.object
bed.name = "print bed (reference)"
bed.scale = (x + 20, 220, 1)
for u in list(bed.users_collection):
    u.objects.unlink(bed)
lay.collection.objects.link(bed)
bed.data.materials.append(mat("Bed", "3a3d42", 0.4))

# ---------------------------------------------------------------- tidy + save
for o in bpy.data.objects:
    if o.type == 'MESH':
        for p in o.data.polygons:
            p.use_smooth = False
# open on the car: 3/4 view from the front left, solid shading in the material colours
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type != 'VIEW_3D':
            continue
        sp = area.spaces[0]
        sp.clip_start, sp.clip_end = 0.5, 20000
        sp.shading.type = 'SOLID'
        sp.shading.color_type = 'MATERIAL'
        sp.shading.show_cavity = True
        sp.overlay.grid_scale = 10
        r3 = sp.region_3d
        r3.view_perspective = 'PERSP'
        r3.view_location = (0, 0, -15)
        r3.view_distance = 420
        r3.view_rotation = (Vector((0, 0, -15)) - Vector((300, 240, 170))).to_track_quat('-Z', 'Y')
out = os.path.join(C4, "assembly.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("Saved", out)
