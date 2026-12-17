# Highly-modified-rc-car

A heavily upgraded **WLtoys 144001** (1/14 4WD) used as a ground test vehicle
for our avionics boards (PCB 2 "RODIAS"). Most of the drivetrain and
suspension uses metal upgrade parts. The car runs on a 2S LiPo, uses a
6-channel 2.4 GHz radio and has active motor cooling.

<p align="center">
  <img src="images/car_side.jpg" width="49%" alt="Side view">
  <img src="images/car_angle.jpg" width="49%" alt="Three-quarter view">
  <img src="images/car_top.jpg" width="49%" alt="Top view">
  <img src="images/car_end.jpg" width="49%" alt="End view">
</p>

The photos show the car **without the case**, so the electronics are exposed.
The new case, bumper and rear wing are designed (see
[Case v4 + rear wing](#case-v4--rear-wing-case_v4)) and are being printed.

<p align="center">
  <img src="images/core_parts_blender.png" width="90%" alt="Core 3D-printed parts in Blender">
</p>
<p align="center"><em>Core 3D-printed parts in Blender: middle plate, two sidewalls and the two tail mounts.</em></p>

## Base vehicle

- **WLtoys 144001**: the chassis, motor, ESC and the remaining stock parts
  come from this kit.

## Components (current setup)

All parts were bought on AliExpress. The **Paid** column is the order total,
including shipping and VAT. Two parts are not in the order history, so their
price is the current listing price, marked with \*.

| # | Part | Variant | Item price | Paid | Link |
|---|------|---------|-----------:|-----:|------|
| 1 | Metal front + rear shock tower plate | Purple | 263.89 Kč | 263.89 Kč\* | [link](https://www.aliexpress.com/item/1005008757339455.html) |
| 2 | Metal drive shafts, 4 pcs | Black | 131.89 Kč | 131.89 Kč\* | [link](https://www.aliexpress.com/item/1005005312257510.html) |
| 3 | NEEBRC 36 mm metal motor heatsink | Red | 65.95 Kč | 65.95 Kč | [link](https://www.aliexpress.com/item/1005007605056935.html) |
| 4 | Motor cooling fan 25×25 mm, 5–12 V | 25×25 mm | 85.55 Kč | 85.55 Kč | [link](https://www.aliexpress.com/item/1005006103073146.html) |
| 5 | PVC fan dust filter mesh, 5 pcs | 40 mm, black | 43.05 Kč | 43.05 Kč | [link](https://www.aliexpress.com/item/33019940618.html) |
| 6 | DSPOWER 21 g micro digital steering servo | 21 g, JST 1.25, 3-wire | 220.84 Kč | 220.84 Kč | [link](https://www.aliexpress.com/item/1005010052159073.html) |
| 7 | DumboRC X6 6-ch 2.4 GHz transmitter | with X6DCG receiver | 749.33 Kč | 920.06 Kč | [link](https://www.aliexpress.com/item/1005009611285485.html) |
| 8 | TERANTY 2S LiPo 7.4 V | 3000 mAh 45C, T-plug | 311.34 Kč | 346.79 Kč | [link](https://www.aliexpress.com/item/1005009194983989.html) |
| 9 | Front/rear tie rod + servo link set, 7 pcs | variant C | 116.93 Kč | 165.97 Kč | [link](https://www.aliexpress.com/item/1005010674265125.html) |
| 10 | Front/rear tie rod + servo link set | variant A | 68.50 Kč | 117.54 Kč | [link](https://www.aliexpress.com/item/1005010684409292.html) |
| 11 | WLtoys 144001 2S LiPo 7.4 V (upgraded) | 3500 mAh | 302.72 Kč | 398.16 Kč | [link](https://www.aliexpress.com/item/1005001447017282.html) |
| 12 | Metal oil-filled shock absorbers, 4 pcs | Red | 194.24 Kč | 194.24 Kč | [link](https://www.aliexpress.com/item/1005004918562703.html) |
| 13 | Metal gearbox / differential housing, 2 pcs | Red | 156.19 Kč | 199.37 Kč | [link](https://www.aliexpress.com/item/1005008006074870.html) |
| 14 | Metal swing arms, steering cups + bearings, 6-pack | Red | 345.98 Kč | 345.98 Kč | [link](https://www.aliexpress.com/item/1005005908257297.html) |

## Cost

| | Amount |
|---|---:|
| Upgrade parts, item prices only | 3,056.40 Kč |
| Shipping + VAT | 442.88 Kč |
| **Upgrade parts, total paid** | **3,499.28 Kč** (≈ €140) |
| WLtoys 144001 base car | 2,700.00 Kč |
| 3D-printed parts (filament only) | negligible |
| **Total (base car + upgrades)** | **6,199.28 Kč** (≈ €250) |

The total covers the base car and the upgrade parts listed above. It does not
include the avionics boards under test. Upgrade prices are from orders placed
between Feb 2025 and Apr 2026.

## Custom 3D-printed parts

The batteries and electronics did not fit inside the stock body shell and
the stock inner plastic parts. These parts were therefore redesigned and
3D printed:

- **Body / case**: replaces the stock body shell (not used on the current model)
- **Middle plate**: the main inner plate, raised to make room for the battery
- **Front and rear L-brackets (tail mounts)**: mount the platform to the shock towers
- **Sidewalls**: left and right
- **Bumper / nose**: not used on the current model; will be redone together with the case

### Core parts (latest versions)

| Part | File | Size (mm) |
|---|---|---|
| Middle plate v3 | `stl/middle_v3.stl` | 166 × 72 × 9 |
| Sidewall left (low) | `stl/Sidewall_L_low.stl` | 156 × 35 × 15 |
| Sidewall right (low) | `stl/Sidewall_R_low.stl` | 141 × 24 × 15 |
| Tail mount v3, front | `stl/tail_mount_v3_front.stl` | 34 × 30 × 40 |
| Tail mount v3, rear | `stl/tail_mount_v3_rear.stl` | 34 × 30 × 40 |

- **Tail mounts:** the tower face has 2 holes, spaced 13.5 mm on the front
  mount and 18 mm on the rear one.

### Case v4 + rear wing (`case_v4/`)

<p align="center">
  <img src="case_v4/renders/assembly_v5.png" width="90%" alt="Case v4 assembly with bumper and rear wing">
</p>
<p align="center"><em>Two side pods, the TPU bumper and the adjustable rear wing on the middle strip (Blender, solid view).</em></p>

The case is two side pods that hang from the middle strip, so the strip stays
free for the electronics. Every part is generated by a Blender Python script.

| Part | File | Material | Qty | Size (mm) |
|---|---|---|---:|---|
| Side pod, left v5 | `case_v4/stl/pod_L_v5.stl` | PETG | 1 | 168 × 55.5 × 50 |
| Side pod, right v5 | `case_v4/stl/pod_R_v5.stl` | PETG | 1 | 168 × 55.5 × 50 |
| Bumper v2 | `case_v4/stl/bumper_v2.stl` | TPU | 1 | 116 × 46 × 22 |
| Wing base | `case_v4/stl/wing_base.stl` | PETG | 1 | 52 × 22 × 14 |
| Wing strut, left / right | `case_v4/stl/wing_strut_L.stl`, `wing_strut_R.stl` | TPU | 1 + 1 | 42 × 31 × 8 |
| Wing blade | `case_v4/stl/wing_blade.stl` | PETG | 1 | 150 × 40 × 4.8 |
| Wing endplate, left / right | `case_v4/stl/wing_endplate_L.stl`, `wing_endplate_R.stl` | PETG | 1 + 1 | 48 × 32 × 3 |
| Wing saddle 0° / 6° / 12° | `case_v4/stl/wing_saddle_0.stl`, `_6`, `_12` | PETG | 2 each | 26 × 8 × 3–6.7 |

- **Pods:** print standing on the tail. The v5 mounting tabs sit on solid
  brackets with gussets instead of the bare 2 mm skin of v4.
- **Wing:** the saddles set the wing angle (0°, 6° or 12°). The struts are
  solid fins with blind M3 nut slots.
- **Scripts:** run `case_v4.py` and `wing_v1.py` to rebuild the STLs, then
  `assembly.py` to build `assembly.blend` (all parts on the car plus a print
  layout, with an overlap check). `render_view.py` renders the picture above.
  Run each one with `blender -b --python <script>` from the repo root
  (`render_view.py` with `blender -b case_v4/assembly.blend --python case_v4/render_view.py`).

### Not in use (`stl_not_in_use/`)

Earlier designs that are **not used on the current model**. They are kept for
reference and as inspiration for the new case and bumper.

| Part | File | Size (mm) |
|---|---|---|
| Case v3 | `stl_not_in_use/case_v3.stl` | 210 × 117 × 60 |
| Bumper nose v1 | `stl_not_in_use/bumper_nose_v1.stl` | 37 × 115 × 45 |

- `stl_not_in_use/bumper_nose.py` builds the bumper nose in Blender from the
  original bumper STL, which is not in this repo. Change `SRC` / `OUT` to your
  own paths before running it.

### Other files

- `all_parts.blend`: the five core parts and the old bumper in one Blender file.
