import bpy
import bmesh
import math
import os
from mathutils import Matrix

# =========================================================
# RC CAR TESTING PLATFORM: REAR WING v1 (option A, strip-tail mount)
#
#   wing_base      PETG block on the 2 strip rows behind the rear tail mount (x = -80, -90).
#                  4 holes; use 2 diagonal M4 x 16 (or all 4) into nuts under the strip.
#   wing_strut_L/R solid raked fin, 8 mm thick, one of each (2026-12-13: replaces the thin bent bar,
#                  whose cut ends left notches at the pad). Foot plugs into the base, held by
#                  an M3 pin; the fin top is the pad the saddle and wing sit on.
#   wing_saddle_0 / _6 / _12   shim between the flat strut pad and the curved underside of
#                  the blade; it sets the wing angle. Print 2 of the angle you want.
#   wing_blade     PETG, inverted Clark-Y (flat top = print side), 150 x 40 mm.
#                  2 x M3 per strut from the top: blade -> saddle -> fin, into an M3 nut pushed
#                  into a blind slot from the fin's inner face (the outer face stays solid).
#   wing_endplate  PETG, L + R, the blade ends glue into a 1.5 mm airfoil pocket.
#
# Same car frame as case_v4.py: X = length (+X front), Y = left, Z up,
# z = 0 strip top, x = 0 halfway between the tail-mount bolt rows (bolts at x = +-70).
# Units: mm.
#
# Run:  blender -b --python case_v4/wing_v1.py
# Out:  case_v4/stl/wing_*.stl (print orientation) + case_v4/wing_v1.blend (car frame)
# =========================================================

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if "__file__" in globals() \
    else "/home/vit/projects/Highly-modified-rc-car"
OUT_DIR = os.path.join(ROOT, "case_v4")

# ---------------------------------------------------------
# BASE: on strip rows x = -80 and -90 (rear overhang, past the tail-mount pad at -74.5)
# ---------------------------------------------------------
base_x       = (-97.0, -75.0)    # tail-mount bolt heads end at -73.8
base_half_w  = 26.0
base_h       = 6.0
screw_rows   = (-90.0, -80.0)
hole_col_y   = 8.0
m4_clear     = 4.5
tower_x      = (-91.0, -77.0)    # socket towers for the strut feet (top flat = fin bottom)
tower_y      = (14.0, 26.0)
tower_h      = 14.0
socket_floor = 2.0
fit          = 0.2               # clearance around the TPU foot
pin_z        = 8.0               # M3 pin through tower + foot, along y
m3_clear     = 3.3
m3_pilot     = 2.6               # M3 screw self-taps into the inner tower wall

# ---------------------------------------------------------
# STRUTS: one solid raked fin per side, outline in the x-z plane, thickness in y
# ---------------------------------------------------------
neck_y       = 20.0              # strut centre planes at y = +-20
neck_t       = 8.0               # fin thickness (y)
foot_x       = (-88.0, -80.0)    # 8 x 8 foot in the base socket
pad_top      = 44.0              # flat top of the fin (the saddle sits on it)
pad_h        = 4.0
pad_x        = (-110.0, -84.0)   # inside the chord
pad_holes_x  = (-104.0, -89.0)   # M3, blade -> saddle -> fin
nut_slot     = (6.6, 2.7, 4.5)   # M3 nut slot: width (corners, flats face y), height (2.4 nut), centre below pad_top
FIN = [(-89, tower_h), (-79, tower_h), (-84, pad_top - pad_h), (-84, pad_top),     # sits on the tower top,
       (-110, pad_top), (-110, pad_top - 7)]                                       # rakes back to the pad

# ---------------------------------------------------------
# BLADE + ENDPLATES
# ---------------------------------------------------------
le_x         = -82.0             # leading edge
chord        = 40.0
thick        = 0.12              # 12 % -> 4.8 mm max
top_z        = 44.0              # flat top as modelled; the wing is then moved onto the saddles
pivot_x      = -98.0            # 40 % chord; the wing tilts about here
half_span    = 75.0
ep_t         = 3.0
ep_pocket    = 1.5               # blade end sits this deep in the endplate
ep_fit       = 0.15
EP_OUTLINE   = [(18, -14), (4, -16), (-26, -16), (-30, -8), (-30, 12), (-22, 16), (12, 10), (18, 2)]  # rel. pivot
EP_HEXES     = [(-12, -7), (-2, -7), (-17, 1)]
saddle_angles = (0, 6, 12)       # trailing edge up = downforce
saddle_min   = 1.0               # thinnest point of a saddle


# =========================================================
# HELPERS (same as case_v4.py)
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


def smooth(pts, per=8):
    """Catmull-Rom resample of a polyline (keeps the end points)."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def band(pts, w):
    """Closed outline of a polyline thickened to width w (mitred joints)."""
    left, right = [], []
    for i, (x, z) in enumerate(pts):
        segs = []
        if i > 0:
            segs.append((x - pts[i - 1][0], z - pts[i - 1][1]))
        if i < len(pts) - 1:
            segs.append((pts[i + 1][0] - x, pts[i + 1][1] - z))
        ns = []
        for dx, dz in segs:
            l = math.hypot(dx, dz)
            ns.append((-dz / l, dx / l))
        nx, nz = sum(n[0] for n in ns), sum(n[1] for n in ns)
        dot = (ns[0][0] * ns[-1][0] + ns[0][1] * ns[-1][1])
        s = (w / 2) * (2.0 / (1.0 + dot)) / len(ns) if len(ns) == 2 else w / 2
        left.append((x + nx * s, z + nz * s))
        right.append((x - nx * s, z - nz * s))
    return left + right[::-1]


def foil_pts(scale_t=1.0, grow=0.0):
    """Inverted Clark-Y-ish section in the x-z plane: flat top at top_z, camber below."""
    top, bot = [], []
    n = 24
    for i in range(n + 1):
        s = (1 - math.cos(math.pi * i / n)) / 2
        yt = 5 * thick * scale_t * (0.2969 * math.sqrt(s) - 0.126 * s - 0.3516 * s ** 2 + 0.2843 * s ** 3 - 0.1015 * s ** 4) * chord
        x = le_x + grow - s * (chord + 2 * grow)
        top.append((x, top_z + grow))
        bot.append((x, top_z - 2 * yt - grow))
    return top + bot[::-1][1:-1]


def report(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    vol = bm.calc_volume(signed=False)
    bm.free()
    d = ob.dimensions
    print(f"  {ob.name:16s} {d.x:6.1f} x {d.y:6.1f} x {d.z:6.1f} mm   volume {vol / 1000:5.2f} cm3   "
          f"non-manifold edges: {nm}")


# =========================================================
# PARTS
# =========================================================
def build_base():
    x0, x1 = base_x
    prof = [(x0, 0), (x1, 0), (x1, base_h - 2), (x1 - 2, base_h), (x0 + 2, base_h), (x0, base_h - 2)]
    base = prism("wing_base", prof, 'y', -base_half_w, base_half_w)
    tx0, tx1 = tower_x
    tprof = [(tx0, 0), (tx1, 0), (tx1, tower_h - 2), (tx1 - 2, tower_h), (tx0 + 2, tower_h), (tx0, tower_h - 2)]
    for m in (1, -1):
        ya, yb = sorted((m * tower_y[0], m * tower_y[1]))
        boolean(base, prism("tower", tprof, 'y', ya, yb), 'UNION')
    for x in screw_rows:
        for y in (hole_col_y, -hole_col_y):
            boolean(base, prism("m4", circle(x, y, m4_clear / 2), 'z', -1, base_h + 1), 'DIFFERENCE')
    for m in (1, -1):
        fx0, fx1 = foot_x
        ya, yb = sorted((m * (neck_y - neck_t / 2 - fit), m * (neck_y + neck_t / 2 + fit)))
        boolean(base, box("socket", fx0 - fit, fx1 + fit, ya, yb, socket_floor, tower_h + 1), 'DIFFERENCE')
        px = (fx0 + fx1) / 2
        ya, yb = sorted((m * (neck_y - neck_t / 2 - fit), m * (tower_y[1] + 1)))
        boolean(base, prism("pin", circle(px, pin_z, m3_clear / 2), 'y', ya, yb), 'DIFFERENCE')
        ya, yb = sorted((m * (tower_y[0] - 1), m * (neck_y - neck_t / 2)))
        boolean(base, prism("pilot", circle(px, pin_z, m3_pilot / 2), 'y', ya, yb), 'DIFFERENCE')
    return base


def build_strut(side):
    """Solid fin: foot in the socket, flat on the tower top, full pad at the top. No cut-outs
    except the pin, the two M3 holes and their nut slots, which open only on the inner face."""
    m = 1 if side == 'L' else -1
    yc = m * neck_y
    y0, y1 = yc - neck_t / 2, yc + neck_t / 2
    strut = prism(f"wing_strut_{side}", FIN, 'y', y0, y1)
    fx0, fx1 = foot_x
    boolean(strut, box("foot", fx0, fx1, y0, y1, socket_floor, tower_h + 2), 'UNION')
    boolean(strut, prism("pin", circle((fx0 + fx1) / 2, pin_z, m3_clear / 2), 'y', y0 - 1, y1 + 1), 'DIFFERENCE')
    sw, sh, sd = nut_slot
    zc = pad_top - sd
    for x in pad_holes_x:
        boolean(strut, prism("m3", circle(x, yc, m3_clear / 2), 'z', zc - sh / 2 - 4, pad_top + 1), 'DIFFERENCE')
        ya, yb = sorted((m * (neck_y - neck_t / 2 - 1), m * (neck_y + 5.5 / 2 + 0.15)))   # inner face -> past the hole
        boolean(strut, box("nut", x - sw / 2, x + sw / 2, ya, yb, zc - sh / 2, zc + sh / 2), 'DIFFERENCE')
    return strut


def wing_matrix(deg):
    """Car-frame placement of the blade at deg: tilt about the pivot, then drop it onto the saddle."""
    rot = Matrix.Translation((pivot_x, 0, top_z)) @ Matrix.Rotation(math.radians(deg), 4, 'Y') \
        @ Matrix.Translation((-pivot_x, 0, -top_z))
    zmin = min(z for x, z in underside(rot) if pad_x[0] <= x <= pad_x[1])
    return Matrix.Translation((0, 0, pad_top + saddle_min - zmin)) @ rot


def underside(mat, n=200):
    pts = []
    for i in range(n + 1):
        s = i / n
        yt = 5 * thick * (0.2969 * math.sqrt(s) - 0.126 * s - 0.3516 * s ** 2 + 0.2843 * s ** 3 - 0.1015 * s ** 4) * chord
        v = mat @ __import__("mathutils").Vector((le_x - s * chord, 0, top_z - 2 * yt))
        pts.append((v.x, v.z))
    return sorted(pts)


def underside_z(pts, x):
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if xa <= x <= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    raise ValueError(x)


def build_blade():
    blade = prism("wing_blade", foil_pts(), 'y', -half_span, half_span)
    for x in pad_holes_x:
        for y in (neck_y, -neck_y):
            boolean(blade, prism("m3", circle(x, y, m3_clear / 2), 'z', top_z - 10, top_z + 1), 'DIFFERENCE')
    return blade


def build_endplate(side):
    m = 1 if side == 'L' else -1
    inner = half_span - ep_pocket
    ya, yb = sorted((m * inner, m * (inner + ep_t)))
    outline = [(pivot_x + x, top_z + z) for x, z in EP_OUTLINE]
    ep = prism(f"wing_endplate_{side}", outline, 'y', ya, yb)
    for cx, cz in EP_HEXES:
        hexa = circle(pivot_x + cx, top_z + cz, 3.4, n=6, rot=math.pi / 2)
        boolean(ep, prism("hex", hexa, 'y', ya - 1, yb + 1), 'DIFFERENCE')
    pa, pb = sorted((m * (inner - 1), m * (inner + ep_pocket)))
    boolean(ep, prism("pocket", foil_pts(grow=ep_fit), 'y', pa, pb), 'DIFFERENCE')
    return ep


def build_saddle(deg):
    """Flat bottom on the strut pad, top shaped to the blade underside at deg."""
    pts = underside(wing_matrix(deg))
    xa, xb = pad_x
    n = 40
    top = [(xa + (xb - xa) * i / n, underside_z(pts, xa + (xb - xa) * i / n)) for i in range(n + 1)]
    prof = [(xa, pad_top), (xb, pad_top)] + top[::-1]
    y0, y1 = neck_y - neck_t / 2, neck_y + neck_t / 2
    sd = prism(f"wing_saddle_{deg}", prof, 'y', y0, y1)
    for x in pad_holes_x:
        boolean(sd, prism("m3", circle(x, neck_y, m3_clear / 2), 'z', pad_top - 1, pad_top + 20), 'DIFFERENCE')
    return sd


# =========================================================
# BUILD, EXPORT
# =========================================================
clear_scene()
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

print("WING v1 (straight struts): building ...")
base = build_base()
strut = build_strut('L')
strut_r = build_strut('R')
blade = build_blade()
ep_l = build_endplate('L')
ep_r = build_endplate('R')
saddles = [build_saddle(d) for d in saddle_angles]
os.makedirs(os.path.join(OUT_DIR, "stl"), exist_ok=True)
for old in ("wing_neck", "wing_wedge_6", "wing_wedge_12",       # parts of the swan-neck version
            "wing_strut"):                                      # single strut, before the L/R fins
    f = os.path.join(OUT_DIR, "stl", old + ".stl")
    if os.path.exists(f):
        os.remove(f)


def export(ob, fname, mat):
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


I = Matrix.Identity(4)
export(base, "wing_base", I)                                            # on its bottom
export(strut, "wing_strut_L", Matrix.Rotation(math.radians(-90), 4, 'X'))    # flat on its outer face,
export(strut_r, "wing_strut_R", Matrix.Rotation(math.radians(90), 4, 'X'))    # nut slots open upwards
export(blade, "wing_blade", Matrix.Rotation(math.pi, 4, 'X'))           # flat top down
export(ep_l, "wing_endplate_L", Matrix.Rotation(math.radians(-90), 4, 'X'))   # pocket up
export(ep_r, "wing_endplate_R", Matrix.Rotation(math.radians(90), 4, 'X'))
for sd, d in zip(saddles, saddle_angles):
    export(sd, f"wing_saddle_{d}", I)                                   # flat bottom down, print 2

# assembled preview in the car frame at 6 deg
show = 6
strut.name, strut_r.name = "wing_strut", "wing_strut_R"     # names the assembly loads
for ob in (blade, ep_l, ep_r):
    ob.matrix_world = wing_matrix(show)
for sd, d in zip(saddles, saddle_angles):
    if d == show:
        sr = sd.copy(); sr.data = sd.data.copy(); sr.name = sd.name + "_R"; sc.collection.objects.link(sr)
        sr.data.transform(Matrix.Translation((0, -2 * neck_y, 0)))
    else:
        sd.hide_set(True); sd.hide_render = True

print("Parts:")
for ob in (base, strut, strut_r, blade, ep_l, ep_r, *saddles):
    report(ob)
for d in saddle_angles:
    from mathutils import Vector
    z = (wing_matrix(d) @ Vector((pivot_x, 0, top_z))).z
    print(f"  at {d:2d} deg the wing top (at the pivot) sits {z:.1f} mm above the strip top")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "wing_v1.blend"))
print("Saved to", OUT_DIR)
