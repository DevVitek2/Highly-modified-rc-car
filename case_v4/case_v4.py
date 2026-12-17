import bpy
import bmesh
import math
import os
from mathutils import Matrix

# =========================================================
# RC CAR TESTING PLATFORM: CASE v4 (side pods, mount v5) + BUMPER v2
#
#   pod_L / pod_R  two PETG side pods that hang on the hole strip.
#                  Each pod has 2 tongues that slide UNDER the strip; one M4 x 12
#                  button head per tongue goes down through a strip hole into a
#                  nut trapped in the tongue. The strip top stays free.
#                  v5 (2026-12-13): the tongues used to hang off the bare 2 mm edge of the
#                  top skin through a 3.5 mm fin (Vojta: "weirdly connected"). Each tongue
#                  now sits on a solid 6.5 mm bracket that bonds 1 mm deep into the skin,
#                  plus a gusset that tapers out across the skin to y = 34.
#   bumper_v2      low TPU bumper with a honeycomb crush core. The mount (rear tab +
#                  block) is cut straight out of bumper_nose_v1.stl, so it fits the
#                  stock bumper mount exactly like before.
#
# Axes (car frame):  X = length (+X = front), Y = width (+Y = left), Z = height
#   Pods:   z = 0 is the TOP of the hole strip, y = 0 is the car centre line,
#           x = 0 is halfway between the tail-mount bolt rows (bolts at x = +-70).
#   Bumper: frame of bumper_nose_v1 (z = 0 bumper bottom, x = 0 back of the tab).
# Units: everything below is in mm.
#
# Run:  blender -b --python case_v4/case_v4.py
# Out:  case_v4/stl/*.stl (mm, print orientation) + case_v4/case_v4.blend
# =========================================================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in globals() \
    else "/home/vit/projects/Highly-modified-rc-car"
OLD_BUMPER = os.path.join(ROOT, "stl_not_in_use", "bumper_nose_v1.stl")
OUT_DIR = os.path.join(ROOT, "case_v4")

# ---------------------------------------------------------
# HOLE STRIP (existing part; its STL is not in the repo, so MEASURE these)
# ---------------------------------------------------------
# Measured from images/car_top.jpg + car_side.jpg, using the 16 mm hole spacing as the scale:
#   width 27.7 mm, thickness ~5 mm, holes ~5 mm, rows 9.8-10 mm apart.
# x = 0 is halfway between the two tail-mount bolt rows (bolts at x = +-70).
# The tail-mount pads sit UNDER the strip from |x| = 55.5 to 74.5 (y = +-15), so nothing
# of the pods may go under the strip there.
strip_half_w = 14.0      # strip width 27.7 mm, rounded up
strip_t      = 5.0       # strip thickness
hole_col_y   = 8.0       # hole columns at y = +-8 (16 mm apart, from tail-mount pads + case v3)
hole_pitch   = 10.0      # rows every 10 mm, in line with the tail-mount bolts at x = +-70
pad_inner_x  = 55.5      # tail-mount pads under the strip start here (|x|)

# ---------------------------------------------------------
# POD SHAPE: cross-sections (y, z) at stations along x, left pod (y > 0)
#   A = inner top edge (next to the strip)   B = top shoulder
#   C = outer top corner                     D = outer bottom corner
#   E = bottom inner edge (rests outside the sidewall lip)
# z is measured from the strip top (negative = below). MEASURE: strip top above
# the sidewall top sets how deep E goes (here 52 mm), and the front tyre at full
# lock sets how narrow the stations from x = 58 on must be.
# ---------------------------------------------------------
STATIONS = [
    (-84, [(17, -14), (30,  -8), (42, -14), (44, -44), (38, -52)]),   # tail, kicked shoulder
    (-66, [(17,  -4), (34,  -4), (48, -14), (50, -44), (40, -52)]),
    (-48, [(15.5, -2), (38,  -4), (58, -14), (58, -42), (42, -52)]),   # full width
    ( 40, [(15.5, -2), (38,  -4), (58, -14), (58, -42), (42, -52)]),
    ( 58, [(15.5, -3), (36,  -6), (50, -16), (48, -44), (40, -52)]),   # narrows for steering
    ( 84, [(17, -16), (26, -18), (36, -26), (38, -46), (34, -52)]),   # nose
]
wall = 2.0               # shell thickness

# ---------------------------------------------------------
# TONGUES (mount): one per pod per row; both pods use the same rows
# ---------------------------------------------------------
#   (nut row x, tongue x0, tongue x1, gusset x range). The tongue is full width from x0 to x1;
#   towards -x it has a 45 deg print chamfer (the pods print standing on their tail).
TABS = [
    (-30.0, -36.0, -21.0, (-36.0, -21.0)),   # rear: chamfers must stay clear of the tail-mount pad at -55.5
    ( 40.0,  34.0,  49.0, ( 43.0,  54.0)),   # front: gusset starts past the motor vent slots
]
tongue_t     = 5.0             # thickness under the strip (needs this much free space under it)
tongue_y_in  = 2.5             # inner end (the other pod's tongue ends at -2.5)
block_w      = 6.5             # solid bracket under the skin edge, from the skin edge A outwards
block_bottom = -10.0           # bracket bottom = tongue bottom (no deeper than v4's web)
gusset_y_end = 34.0            # gusset tapers from the bracket to the skin here
skin_bite    = 1.0             # how far bracket + gusset go into the 2 mm top skin
screw_d      = 4.5             # M4 clearance
nut_af       = 7.3             # M4 nut 7.0 AF + clearance
nut_depth    = 3.4             # plain M4 nut is 3.2 thick

# ---------------------------------------------------------
# VENTS
# ---------------------------------------------------------
motor_slots_x  = (10, 18, 26, 34)        # left pod top, over the motor fan
motor_slots_y  = (24, 38)                 # moved out from 19..35 to clear the v5 bracket
motor_louvre_x = (2, 10, 18, 26, 34)     # left pod side
esc_slots_x    = (-13, -5, 3, 11)        # right pod top, over the ESC fan (1 mm back to clear the bracket)
cable_port     = (-60.0, -34.0, 22.0, 12.0)   # right pod side: x centre, z centre, length, height

# ---------------------------------------------------------
# BUMPER v2 (TPU)
# ---------------------------------------------------------
b_front   = 42.0     # front of the beam at the centre (old bumper front was 37.4)
b_sweep   = 12.0     # how far the beam ends sweep back
b_half    = 58.0     # half width (old bumper 57.5)
b_depth   = 14.0     # beam depth front to back
b_height  = 22.0     # beam height (old nose was 45)
b_lip     = 4.0      # splitter lip in front of the beam
b_lip_t   = 1.6
cell_r    = 4.4      # honeycomb cell, circumradius (vertex up = prints without support)
cell_rows = ((6.2, 11.0), (16.2, 6.0))    # (z, y offset); cells every 10 mm in y
mount_screw_y, mount_screw_z = 11.0, 5.0  # the old block's screws, kept reachable from the front


# =========================================================
# HELPERS
# =========================================================
def clear_scene():
    if bpy.ops.object.mode_set.poll():
        bpy.ops.object.mode_set(mode='OBJECT')
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)


def mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def loft(name, rings):
    """Closed solid through equal-length closed rings of 3D points, capped at both ends."""
    n, k = len(rings[0]), len(rings)
    verts = [p for r in rings for p in r]
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)
             for i in range(k - 1) for j in range(n)]
    faces += [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
    return mesh_obj(name, verts, faces)


def prism(name, poly, axis, a0, a1):
    """2D polygon extruded along an axis. z: poly=(x,y)  x: poly=(y,z)  y: poly=(x,z)."""
    def p3(u, v, a):
        return {'z': (u, v, a), 'x': (a, u, v), 'y': (u, a, v)}[axis]
    return loft(name, [[p3(u, v, a) for u, v in poly] for a in (a0, a1)])


def box(name, x0, x1, y0, y1, z0, z1):
    return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'z', z0, z1)


def circle(cx, cy, r, n=32, rot=0.0):
    return [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]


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


def mirror_y(ob):
    ob.data.transform(Matrix.Scale(-1, 4, (0, 1, 0)))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def report(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=False)
    bm.free()
    d = ob.dimensions
    print(f"  {ob.name:10s} {d.x:6.1f} x {d.y:6.1f} x {d.z:6.1f} mm   volume {vol / 1000:5.1f} cm3   "
          f"non-manifold edges: {nm}")


# =========================================================
# POD
# =========================================================
def section(x):
    """Outer section at x, interpolated between the stations."""
    for (xa, a), (xb, b) in zip(STATIONS, STATIONS[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            return [(pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t) for pa, pb in zip(a, b)]
    raise ValueError(x)


def inner(sec, t):
    """Offset the open polyline A..E by t towards the inside of the pod (mitred corners)."""
    nrm = []
    for (y0, z0), (y1, z1) in zip(sec, sec[1:]):
        l = math.hypot(y1 - y0, z1 - z0)
        nrm.append(((z1 - z0) / l, -(y1 - y0) / l))     # points into the pod
    out = []
    for i, (y, z) in enumerate(sec):
        if i == 0:
            n = nrm[0]; s = 1.0
        elif i == len(sec) - 1:
            n = nrm[-1]; s = 1.0
        else:
            a, b = nrm[i - 1], nrm[i]
            n = (a[0] + b[0], a[1] + b[1]); s = 1.0 / (1.0 + a[0] * b[0] + a[1] * b[1])
        out.append((y + t * n[0] * s, z + t * n[1] * s))
    return out


def cutter_ring(x):
    a, b, c, d, e = inner(section(x), wall)
    far = -40.0                                          # opens the inner side of the pod
    return [(x, y, z) for y, z in (a, b, c, d, e, (far, e[1]), (far, a[1]))]


def skin_pts(x):
    """A (skin edge, outer), a, b (inner surface line) and the y where the slanted edge
    face meets the inner surface, at station x."""
    sec = section(x)
    a, b = inner(sec, wall)[:2]
    A, E = sec[0], sec[4]
    k = (E[0] - A[0]) / (A[1] - E[1])          # edge face: y = A_y + k (A_z - z)
    yc = A[0]
    for _ in range(20):
        yc = A[0] + k * (A[1] - skin_z(a, b, yc))
    return A, a, b, yc


def skin_z(a, b, y):
    """z of the skin's inner surface at y (on the line a-b, flat before a)."""
    t = min(1.0, max(0.0, (y - a[0]) / (b[0] - a[0])))
    return a[1] + t * (b[1] - a[1])


def hanger(name, x0, x1, profile):
    """Solid hanging under the top skin, full from x0 to x1, with a 45 deg print chamfer
    towards -x. profile(x) -> list of (y, z_top, z_bottom); z_top is in (or just under)
    the skin. In the chamfer each section shrinks towards a 1 mm sliver at the skin, so no
    point is more than 45 deg unsupported when printing standing on the tail."""
    def ring(x, s):
        pr = profile(x)
        top = [(x, y, zt) for y, zt, zb in pr]
        bot = [(x, y, (zt - 1.0) + s * (zb - (zt - 1.0))) for y, zt, zb in reversed(pr)]
        return top + bot
    depth = max((zt - 1.0) - zb for _, zt, zb in profile(x0))
    xs = [x0 - depth, x0] + [x0 + (x1 - x0) * i / 6 for i in range(1, 7)]
    return loft(name, [ring(x, 0.0 if i == 0 else 1.0) for i, x in enumerate(xs)])


def block_profile(x):
    A, a, b, yc = skin_pts(x)
    z = lambda y: skin_z(a, b, y)
    # the inner face runs up flush with the skin edge (buries the skin's slanted edge face,
    # so no thin lip overhangs it), then the top bites 1 mm into the skin
    pts = [(A[0], A[1] - 0.1), (yc, None)]
    y_end = A[0] + block_w
    pts += [(yc + (y_end - yc) * i / 4, None) for i in range(1, 5)]
    return [(y, zt if zt is not None else z(y) + skin_bite, block_bottom) for y, zt in pts]


def gusset_profile(x):
    A, a, b, yc = skin_pts(x)
    y0 = A[0] + block_w - 0.5
    tip = skin_z(a, b, gusset_y_end)
    out = []
    for i in range(6):
        y = y0 + (gusset_y_end - y0) * i / 5
        zb = (block_bottom + 0.05) + (tip - block_bottom - 0.05) * i / 5
        out.append((y, skin_z(a, b, y) + skin_bite, zb))
    return out


def tab_extent(x0):
    """x where the tongue's print chamfer starts at its root (the bracket face)."""
    return x0 - (section(x0)[0][0] - tongue_y_in)


def build_pod(name, side):
    x0, x1 = STATIONS[0][0], STATIONS[-1][0]
    pod = loft(name, [[(x, y, z) for y, z in sec] for x, sec in STATIONS])
    xs = [x0 + wall] + [x for x, _ in STATIONS[1:-1]] + [x1 - wall]
    boolean(pod, loft("cut", [cutter_ring(x) for x in xs]), 'DIFFERENCE')

    # mount v5: bracket + gusset under the skin edge, tongue under the strip; all with
    # 45 deg chamfers towards -x so the pod prints standing on its tail
    zb = -strip_t
    for xc, x0, x1, (g0, g1) in TABS:
        xr = tab_extent(x0)                      # tongue root starts here, so the bracket is full from here
        boolean(pod, hanger("bracket", xr, max(x1, g1), block_profile), 'UNION')
        boolean(pod, hanger("gusset", g0, g1, gusset_profile), 'UNION')
        root = section(x0)[0][0]
        t = prism("tongue", [(x1, tongue_y_in), (x1, root + 1.0), (xr, root + 1.0), (xr, root), (x0, tongue_y_in)],
                  'z', zb - tongue_t, zb)
        boolean(pod, t, 'UNION')
        boolean(pod, prism("hole", circle(xc, hole_col_y, screw_d / 2), 'z', zb - tongue_t - 1, 1), 'DIFFERENCE')
        nut = circle(xc, hole_col_y, nut_af / math.sqrt(3), n=6, rot=0.0)   # vertex points +x (up when printing)
        boolean(pod, prism("nut", nut, 'z', zb - tongue_t - 1, zb - tongue_t + nut_depth), 'DIFFERENCE')

    if side == 'L':
        for c in motor_slots_x:
            boolean(pod, box("slot", c - 2.5, c + 2.5, motor_slots_y[0], motor_slots_y[1], -12, 3), 'DIFFERENCE')
        s = 10 * math.tan(math.radians(20))
        for c in motor_louvre_x:
            par = [(c - 1.6 - s, -40), (c + 1.6 - s, -40), (c + 1.6 + s, -20), (c - 1.6 + s, -20)]
            boolean(pod, prism("louvre", par, 'y', 52, 64), 'DIFFERENCE')
    else:
        mirror_y(pod)
        for c in esc_slots_x:
            boolean(pod, box("slot", c - 2.5, c + 2.5, -35, -19, -12, 3), 'DIFFERENCE')
        px, pz, pl, ph = cable_port
        boolean(pod, box("port", px - pl / 2, px + pl / 2, -66, -40, pz - ph / 2, pz + ph / 2), 'DIFFERENCE')
    return pod


# =========================================================
# BUMPER
# =========================================================
def xf(y):
    return b_front - b_sweep * (y / b_half) ** 2


def build_bumper():
    bpy.ops.wm.stl_import(filepath=OLD_BUMPER)
    old = bpy.context.selected_objects[0]
    old.name = "bumper_v2"
    # keep only the mount: rear tab (x 0..10, z 0..2.5) + block (x 10..20, z 0..10)
    keep = box("keep", -1, 10.0, -9.5, 9.5, -1, 2.5)
    boolean(keep, box("k2", 9.99, 20.0, -14.5, 14.5, -1, 10.0), 'UNION')
    boolean(old, keep, 'INTERSECT')
    bump = old

    # beam: sections across y, profile in (x, z) follows the swept front
    rings = []
    n = 24
    for i in range(n + 1):
        y = -b_half + 2 * b_half * i / n
        f = xf(y); bk = f - b_depth
        prof = [(bk, 0), (f + b_lip, 0), (f + b_lip, b_lip_t), (f, b_lip_t), (f, 14), (f - 6, b_height), (bk, b_height)]
        rings.append([(x, y, z) for x, z in prof])
    boolean(bump, loft("beam", rings), 'UNION')
    boolean(bump, box("neck", 19.0, xf(14) - b_depth + 1, -14, 14, 0, 14), 'UNION')
    for m in (1, -1):
        rib = prism("rib", [(19, m * 11), (19, m * 14), (xf(34) - b_depth + 1, m * 36), (xf(34) - b_depth + 1, m * 32)],
                    'z', 0, 10)
        boolean(bump, rib, 'UNION')

    # honeycomb cells along x (vertex up); row 1 at y = +-11 doubles as screwdriver access
    for z, off in cell_rows:
        ys = []
        y = off
        while y <= b_half - 9:
            ys += [y, -y]
            y += 10
        for y in ys:
            x_back = 20.0 if (abs(abs(y) - mount_screw_y) < 0.01 and z == cell_rows[0][0]) else xf(y) - b_depth - 1
            hexa = circle(y, z, cell_r, n=6, rot=math.pi / 2)
            boolean(bump, prism("cell", hexa, 'x', x_back, xf(y) + 0.6), 'DIFFERENCE')
    return bump


# =========================================================
# BUILD, EXPORT
# =========================================================
clear_scene()
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

print("CASE v4 / mount v5: building pods ...")
pod_l = build_pod("pod_L", 'L')
pod_r = build_pod("pod_R", 'R')
print("BUMPER v2: building ...")
bumper = build_bumper()

os.makedirs(os.path.join(OUT_DIR, "stl"), exist_ok=True)


def export(ob, fname, mat):
    """Export a copy in print orientation, resting on z = 0 and centred on x, y."""
    me = ob.data.copy()
    me.transform(mat)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    me.transform(Matrix.Translation((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -min(zs))))
    tmp = bpy.data.objects.new(fname, me)
    sc.collection.objects.link(tmp)
    bpy.ops.object.select_all(action='DESELECT')
    tmp.select_set(True)
    bpy.context.view_layer.objects.active = tmp
    bpy.ops.wm.stl_export(filepath=os.path.join(OUT_DIR, "stl", fname + ".stl"),
                          export_selected_objects=True, global_scale=1.0, use_scene_unit=False)
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.meshes.remove(me)


stand = Matrix.Rotation(math.radians(-90), 4, 'Y')        # car +x -> print +z: pod stands on its tail
export(pod_l, "pod_L_v5", stand)
export(pod_r, "pod_R_v5", stand)
export(bumper, "bumper_v2", Matrix.Identity(4))

# place the bumper roughly in front of the pods for the preview (its real position is
# set by the stock bumper mount, not by this file)
bumper.location = (STATIONS[-1][0] + 6, 0, -62)
rear = TABS[0]
xr = tab_extent(rear[1])
d = max((zt - 1.0) - zb for _, zt, zb in block_profile(xr))
print(f"Fit: rear tongue root starts at x = {xr:.1f}, bracket chamfer ends at {xr - d:.1f} "
      f"(tail-mount pad at {-pad_inner_x:.1f}); front tongue ends at {TABS[1][2]:.1f} "
      f"(pad at {pad_inner_x:.1f}); bracket to strip edge {section(0)[0][0] - strip_half_w:.1f} mm")
print("Parts (car orientation):")
for ob in (pod_l, pod_r, bumper):
    report(ob)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "case_v4.blend"))
print("Saved to", OUT_DIR)
