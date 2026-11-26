# AGRI-GRID V2 — AUDIT: MOUNT STRUCTURE (Agent MOUNT)

**Scope:** `pole`, `stillTube`, `stillTube_collar`, `solar_bracket`, `solar_panel`,
`antenna_base`, `antenna_whip` — 7 parts, measured this session.

**Source of truth for geometry:** `~/agri-grid-3d/out/agri-grid-node.blend`,
Blender 4.2.9 LTS, queried over SSH on 2026-10-14. All scene units are **millimetres**.
No value below is estimated unless it is explicitly tagged.

**Evidence tags:** `[EVIDENCE]` measured this session · `[ENGINEERING INFERENCE]` ·
`[DESIGN RECOMMENDATION]` · `[PROTOTYPE ASSUMPTION]` · `[OPEN QUESTION]` / `NOT MEASURED`.

**Citation files:**
`documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md` (cited below as **DMT**),
`documentation/round2/STRUCTURAL-CLOSURE-P4-P8.md` (cited as **SC-P4P8**).

---

## 0. METHOD — and why the obvious method is wrong on this file

Before any number below is believable, this needs stating, because **three different
naive interference methods give three different answers on this model.**

| Method | Control case | Result | Error |
|---|---|---|---|
| Blender `BOOLEAN`/`EXACT`, non-uniform scale unapplied | `pole ∩ enclosure` | 1,997.7 mm³ | **−94.7 %** |
| Blender `BOOLEAN`/`EXACT`, world transform baked into mesh | `stillTube ∩ stillTube_collar` | 44,870.8 mm³ | **−0.005 %** ✅ |
| World-axis AABB overlap box | `solar_bracket ∩ solar_panel` | 10,805 mm³ | **FALSE POSITIVE** (they do not touch) |
| `BVHTree.FromObject` + ray parity point-in-solid | `pole @ (0,0,300)` | "outside" | **WRONG** |
| `BVHTree.FromPolygons` (world-space) + vertex↔surface distance | `stillTube_collar ↔ pole` | 58.250 mm | exact ✅ |

**Root causes found `[EVIDENCE]`:**

1. **`BVHTree.FromObject()` builds the tree in LOCAL space and does not apply
   `matrix_world`.** Proved by probing the `lid` tree at world point `(0,0,643)` →
   `d = 0.0`, and at `(-80,-55,562.5)` → `d = 570.206` while the returned nearest point was
   the local-space `(-0.5,-0.5,0.5)`. Every "surface gap" number anyone computes with the
   default idiom on this model is meaningless. **All gaps in this report use a
   `BVHTree.FromPolygons` built from world-transformed vertices.**
2. **`BVHTree.FromPolygons` + `ray_cast` parity is not reliable on n-gon caps.** A 32-gon
   prism returns `True/False` incorrectly inside. Discarded as a method.
3. **The `enclosure` mesh has a self-intersecting (bow-tie) n-gon face** — 16 verts, 12 faces,
   one face of 8 vertices ordered `10,4,5,11,15,13,12,14`, which zig-zags the four outer
   corners of the top face instead of tracing a cycle. This is what made the exact boolean
   return 1,997.7 mm³ instead of 37,957 mm³. **Flagged to whoever owns the enclosure.**
4. **The `lid` is two nested boxes, not a shell** — outer `166×116×11` at z 632–643, inner
   `161×111×8.5` at z 634.5–643. Divergence-theorem volume is **59,912.5 mm³** against an
   AABB volume of 211,816 mm³. It also interpenetrates the enclosure: lid z-range 632–643
   vs enclosure top 637.5 → **5.5 mm of overlap**. **Flagged to whoever owns the lid.**
5. **AABB overlap of two TILTED plates is systematically wrong.** World AABBs of inclined
   geometry are far larger than the solids. This produced a 10,805 mm³ phantom overlap
   between the panel and its own bracket.

**Consequence:** the interference table in §3 is computed **analytically** (area × overlap),
from divergence-theorem volumes measured on closed watertight prisms, and cross-checked
against the transform-baked boolean where both operands are clean. **Polygon-area
validation `[EVIDENCE]`:** every tubular part measures a cross-section/circle-area ratio of
**0.99359**, against the exact regular-32-gon factor `0.5·n·sin(2π/n)/π = 0.993587`. The
generator really is a 32-sided prism and the analytic areas are sound.

---

## 1. COVERAGE

### 1.1 Do all 7 parts exist? — **YES, 7/7** `[EVIDENCE]`

| Part | Exists | Mesh topology | Watertight |
|---|---|---|---|
| `pole` | ✅ | 64 v / 34 f (32 quads + 2×32-gon caps) | ✅ 0 boundary edges |
| `stillTube` | ✅ | 64 v / 34 f | ✅ |
| `stillTube_collar` | ✅ | 64 v / 34 f | ✅ |
| `solar_bracket` | ✅ | 8 v / 6 f — **a plain cuboid** | ✅ |
| `solar_panel` | ✅ | 8 v / 6 f — **a plain cuboid** | ✅ |
| `antenna_base` | ✅ | 64 v / 34 f | ✅ |
| `antenna_whip` | ✅ | 64 v / 34 f | ✅ |

### 1.2 Does each appear in the DMT with a stated source? — **NO, and the mapping is broken**

| Part | DMT row | DMT value + basis | Modelled value | Match |
|---|---|---|---|---|
| `pole` | A2 / B1 / B2 / B6 | **2400 mm deployed**, Ø32 **GI Class B, t 2.6**, 3 sections 2000/1200/800 | **620 mm**, Ø32 **SOLID**, 1 section, **aluminium** | ❌ 3.87× too short, ❌ not hollow, ❌ no telescoping, ❌ wrong material |
| `stillTube` | D14 | **Ø100 × 1200 mm** HDPE 40 mm class `[DIRECT SOURCE: USGS/USBR]` | **Ø50 × 300 mm SOLID PVC** | ❌ Ø 0.50×, ❌ height 0.25×, ❌ solid |
| `stillTube_collar` | C3 | "Lock collar height **30**", clamps B3 (Ø25) to B1 (Ø32), Al/POM | **Ø67.5 × 26 SOLID**, on the stilling tube | ❌ height, ❌ **fitted to the wrong part** |
| `solar_bracket` | I3 | "Bracket width / thickness **40 / 3**" | **60 × 30 × 4** | ❌ width, ❌ thickness |
| `solar_panel` | I1 / I2 | **260 × 170 × 18 mm** `[DIRECT SOURCE: blueprint]`, tilt **20° ±2°** | **84 × 70 × 3**, tilt **70° from horizontal** | ❌ 7.52× too small in area, ❌ 6× too thin, ❌ **50° tilt error** |
| `antenna_base` | H1 (implicit) | "SMA in top cap" | **Ø14 × 3 mm solid disc**, no hole, no connector | ❌ not an SMA bulkhead |
| `antenna_whip` | H1 / H2 | telescopic whip; basis "λ/4 at 866 MHz ≈ **87 mm**", ≤2–3 dBi | **180 mm × Ø12 FIXED** | ❌ 2.08× the cited λ/4 derivation |

**Seven parts, seven mismatches. `[EVIDENCE]`** My parts match the **MODEL**, not the
master table.

### 1.3 THE 2400 vs 620 CONFLICT — resolved

**DMT row A2 states deployed height 2400 mm.** The model's pole is **620 mm** `[EVIDENCE]`.
My parts are consistent with the 620 mm model and **contradict DMT A2, B1, B2 and B6**.
This is a live, unreconciled conflict in the project, not a modelling error I can adjudicate.
See fix list item #1.

### 1.4 Provenance embedded in the .blend — **CONFIRMED ABSENT** `[EVIDENCE]`

- `len(bpy.data.texts) = 0` — **the text block is empty, as reported.** There is no
  embedded value→source mapping.
- Scene custom properties: `{cycles: <id prop>}` only.
- **All 81 materials carry zero custom properties** (`props={}`), and every
  `diffuse_color` is `(0.8, 0.8, 0.8, 1.0)`. No density, no material ID, no datasheet tag.

**Conclusion `[EVIDENCE]`:** the `.blend` is a shape file with zero provenance. Every
dimension in it is an untagged float. If it is shown to a judge, nothing in the file
distinguishes a measured value from an invented one.

### 1.5 Rows in the DMT with NO corresponding geometry anywhere in the model `[EVIDENCE]`

| DMT row | What it calls for | Present in model? |
|---|---|---|
| **B7** | anchor insertion depth **300 mm** | ❌ pole buried **54 mm**; no anchor object |
| **B9 / B10** | helical anchor; foot / base plate | ❌ **no anchor object exists at all** |
| **J3** | "Concept C — cross-foot / base plate" | ❌ nothing |
| **C6** | anti-rotation: "non-circular section (triangular/**pentagonal**) `[DIRECT SOURCE]`" | ❌ pole is a **32-gon circle** — round. No pentagon, no keyway, nothing |
| **C9** | guy line 1.5 m to a 2nd anchor; SC-P4P8 calls it **"mandatory"** | ❌ **no guy line object exists** |
| **C5 / C7** | M4 bolt, 5 mm split pin through the collar | ❌ no fastener, no pin, no modelled hole |
| **I1** | "4× M4 bolt pattern" on the panel | ❌ panel is a 6-face box; **zero holes** |

The full object list is 130 objects. I read all of them. The only ground-context objects
are `soil`, `soil_block`, `soil_pad_±1`, `soil_tine_±1`, `water` — all soil/context geometry,
none of which is a structural anchor `[EVIDENCE]`.

---

## 2. POSITION & ORIENTATION `[EVIDENCE]`

All positions are the object origin in world mm. Ground datum (soil top) = **z 44.0**,
water surface = **z 46.0**.

| Part | Origin (mm) | Rotation (deg, XYZ Euler) | World AABB size (mm) | z-span (mm) |
|---|---|---|---|---|
| `pole` | (0, 0, 300) | (90.000, 0.000, 0.000) | 32.0 × 32.0 × 620.0 | **−10.0 → 610.0** |
| `stillTube` | (−108, 0, 170) | (90.000, 0.000, 0.000) | 50.0 × 50.0 × 300.0 | 20.0 → 320.0 |
| `stillTube_collar` | (−108, 0, 310) | (90.000, 0.000, 0.000) | 67.5 × 67.5 × 26.0 | 297.0 → 323.0 |
| `solar_bracket` | (0, 71, 670) | (**70.000**, 0.000, 0.000) | 60.0 × 14.02 × 29.56 | 655.22 → 684.78 |
| `solar_panel` | (0, 85, 690) | (**70.000**, 0.000, 0.000) | 84.0 × 26.76 × 66.81 | 656.60 → 723.40 |
| `antenna_base` | (66, −26, 639) | (**78.000, −9.000**, 0.000) | 14.29 × 14.32 × 6.51 | 635.75 → 642.25 |
| `antenna_whip` | (66, −28, 729) | (90.000, 0.000, 0.000) | 12.0 × 12.0 × 180.0 | 639.0 → 819.0 |

**Verticality — measured from cap-face centroids, NOT from AABB diagonals.**
`[EVIDENCE]` An AABB diagonal gives a spurious 4.17° / 13.26° / 5.39° "tilt" on a 32-gon
prism; that is a tessellation artefact and I discarded it. The true axis:

| Part | Cap centroids | Axis | **Tilt from vertical** |
|---|---|---|---|
| `pole` | (0, 0, 610) & (0, 0, −10) | (0, 0, 1) | **0.0000°** ✅ |
| `stillTube` | (−108, 0, 320) & (−108, 0, 20) | (0, 0, 1) | **0.0000°** ✅ |
| `stillTube_collar` | (−108, 0, 323) & (−108, 0, 297) | (0, 0, 1) | **0.0000°** ✅ |
| `antenna_whip` | (66, −28, 819) & (66, −28, 639) | (0, 0, 1) | **0.0000°** ✅ |
| `antenna_base` | (65.77, −25.69, 640.45) & (66.23, −26.31, 637.55) | (−0.153, 0.208, 0.966) | **14.96° off its own normal** |

**Answers to the specific questions asked:**

- **Is `stillTube` vertical?** ✅ **Yes, exactly. 0.0000°.** It sits **108.00 mm off the pole
  axis** (axis at x = −108, pole at x = 0). `stillTube`↔`pole` surface gap **67.000 mm**.
- **Is `antenna_whip` vertical and concentric with the pole, or offset?**
  **Vertical: yes, 0.0000°. Concentric: NO.** Its axis is at (66, −28), radial offset from
  the pole axis = `√(66² + 28²)` = **71.69 mm**. `antenna_whip`↔`pole` gap **57.538 mm**.
  It is a free-standing mast beside the pole, mounted on the enclosure lid — not on the pole.
- **Is `solar_panel` tilted toward the sun or flat? At what angle?**
  `[EVIDENCE]` Plate normal in world = **(0, −0.9397, 0.3420)**. The angle between the normal
  and world +Z is `acos(0.3420)` = **70.00°**, so the plate is **70.00° from horizontal =
  20.00° from vertical**. It is nearly standing on end.
  **DMT I2 requires 20° from horizontal ±2°. The error is 50°** — it looks as though the
  complement of the tilt was applied about the wrong axis: a 70 mm-wide panel at the correct
  20° would project 65.8 mm in Y and rise 23.9 mm in Z; the model does the exact reverse
  (23.94 mm in Y, 65.78 mm in Z) `[EVIDENCE]`.
  Incidence against the scene's own `hero_SUN` (direction-to-sun = (0.379, −0.5307, 0.7581)):
  `acos(0.7580)` = **40.72°** off normal.

---

## 3. INTERFERENCE — my 7 against the WHOLE assembly `[EVIDENCE]`

Read the complete 130-object list; nothing was excluded except the 60+ `dim_*` / `dimlead_*`
annotation objects, which are text/leaders, not hardware.

### 3.1 Among my 7

| Part A | Part B | Overlap mm³ | Penetration mm | Verdict |
|---|---|---|---|---|
| `stillTube` | `stillTube_collar` | **44,871** | **23.00** | ❌ 48.5 % of the collar's own volume is inside the stilling tube — solid interpenetration, no bore |
| `antenna_base` | `antenna_whip` | **189** | **3.25** | ⚠️ 41 % of the base is inside the whip. A press/plug fit with no thread, no SMA, no nut |
| `solar_bracket` | `solar_panel` | **0** | **−2.82 (GAP)** | ❌ **Do not touch.** AABB reports 10,805 mm³ — that is a FALSE POSITIVE |

### 3.2 My 7 against the rest of the node

| Part A | Part B | Overlap mm³ | Penetration mm | Verdict |
|---|---|---|---|---|
| `pole` | `enclosure` | **37,957** | **47.50** | ❌ The pole is driven **47.5 mm into the sealed electronics box** |
| `pole` | `sx1262Can` | **585** | 3.00 | ❌ **99.5 % of the LoRa radio can is inside the mast** |
| `pole` | `heltecBoard_pcb` | **536** | 1.60 | ❌ 26.2 % of the MCU board is inside the mast |
| `pole` | `cell_0` | **1,335** | 6.50 | ❌ 7.8 % of a 18650 cell is inside the mast |
| `pole` | `cell_1` | **477** | 6.50 | ❌ 2.8 % of the second cell is inside the mast |
| `pole` | `shield` | **389** | 1.50 | ❌ MCU shield can is inside the mast |
| `pole` | `pin_13…17` (10 header pins) | **323** (32.3 each) | 2.54 | ❌ mast through the pin header |
| `stillTube` | `jsn_head` | **4,910** | **13.00** | ❌ **100 % of the ultrasonic head is buried in the stilling tube** |
| `stillTube_collar` | `jsn_head` | **4,910** | **13.00** | ❌ **100 % of the head is also buried in the collar** |
| `antenna_base` | `lid` | **459** | 0.747 below lid top | ❌ **100 % of the antenna base is embedded in the lid.** No hole is cut |
| `antenna_whip` | `lid` | **449** | **4.00** | ❌ the whip's first 4 mm are inside the lid. No hole is cut |
| `antenna_base` | `enclosure` | ≤359 (AABB upper bound) | 1.75 | ❌ the base's lowest 1.75 mm is inside the box body |
| `pole` | `soil` (context) | 43,151 | **54.00** | ⚠️ embedment is **54 mm**, not DMT B7's 300 mm |

**Total pole↔electronics interference: ≈ 41,606 mm³.** The mast passes through the battery
holder, the MCU board, the radio can, the shield can and ten header pins.

### 3.3 The three gaps that were specifically asked about

**Q: Does `solar_bracket` connect the panel to the pole, or is there a gap?**
**There is a gap to BOTH, and it connects to nothing at all.** `[EVIDENCE]`

| Pair | Min surface gap |
|---|---|
| `solar_bracket` ↔ `pole` | **66.885 mm** |
| `solar_bracket` ↔ `solar_panel` | **2.815 mm** |
| `solar_bracket` ↔ `lid` | 14.850 mm |
| `solar_bracket` ↔ `enclosure` | 21.100 mm |

The 2.815 mm panel gap is confirmed analytically in the bracket's own tilted frame: the panel
centre lies at (0, **23.582**, **−6.315**) mm in that frame, so the panel spans normal-direction
[−7.815, −4.815] while the 4 mm bracket spans [−2.000, +2.000] → separation
`−2.000 − (−4.815)` = **2.815 mm** `[EVIDENCE]`.

**Q: Does `antenna_base` touch the enclosure lid or float?**
**Neither — it is fully embedded INSIDE the lid, with no hole.** `[EVIDENCE]`
The base's AABB is x 58.86–73.14, y −33.16…−18.84, z 635.75–642.25. The lid's outer box is
x ±83, y ±58, z 632–643. The base is contained in all three, so **100 % (459 mm³) is inside
the lid solid.** Its highest point is 0.747 mm below the lid's top face. `antenna_base`↔
`enclosure` gap is 4.505 mm; `antenna_base`↔`lid` "gap" is the 0.747 mm *penetration* depth,
not clearance.

**Q: Does `stillTube_collar` grip the pole or the tube?**
**It grips NEITHER.** Proof below in §4.

---

## 4. JOINT / INTERLOCK — measured `[EVIDENCE]`

| # | Joint | How it connects (as modelled) | Gap mm | Adequate? |
|---|---|---|---|---|
| J1 | pole → enclosure | **none.** Pole buried 47.5 mm into the sealed box. No saddle, U-bolt, clamp or bracket object exists | −47.5 (interference) | ❌ **NO JOINT** |
| J2 | pole → ground | **none.** Bare Ø32 tube in 54 mm of soil | — | ❌ **NO ANCHOR** |
| J3 | solar_bracket → pole | **none.** Free-floating plate | **66.885** | ❌ **NO JOINT** |
| J4 | solar_bracket → solar_panel | **none.** 2.815 mm of air between two parallel plates | **2.815** | ❌ **NO JOINT.** Bracket has no lip, no clamp, no bolt hole (6-face box) |
| J5 | solar_bracket → lid / enclosure | none | 14.850 / 21.100 | ❌ **NO JOINT** |
| J6 | antenna_base → lid | **none.** Solid slug inside a hole-less lid | −0.747 (interference) | ❌ **NO JOINT** |
| J7 | antenna_whip → antenna_base | Solid interpenetration, 41 % of base consumed | −3.25 | ⚠️ **press fit only**, no thread / SMA / retaining nut |
| J8 | antenna_whip → pole | none | 57.538 | ❌ **NO JOINT** |
| J9 | stillTube_collar → stillTube | Solid interpenetration, 44,871 mm³ | −23.00 | ❌ **NO BORE** |
| J10 | stillTube_collar → pole | **none** | **58.250** | ❌ **NO JOINT** |
| J11 | stillTube → ground | **none.** Tube bottom z = 20.0, soil top z = 44.0 — the tube **floats 24 mm above the mud** | 24.0 above mudline | ❌ **NO JOINT** |

**There is no clamp, no set screw, no split pin, no lanyard, no snap fit and no bolt
anywhere in this sub-assembly.** Every part is either floating in air or intersecting
something it should be bolted to.

### 4.1 The collar question, proven numerically

> *"Is a 67.5 mm collar even consistent with gripping a 50 mm tube AND a 32 mm pole?"*

**No. Proven `[EVIDENCE]`:**

| Quantity | Value |
|---|---|
| `stillTube_collar` outer diameter (measured) | **67.5 mm** |
| `stillTube_collar` axis | (−108, 0) |
| `pole` outer diameter (measured) | **32.0 mm**, axis (0, 0) |
| **Centre-to-centre distance** | **108.000 mm** |
| Collar radius 33.75 + pole radius 16.00 | 49.75 mm |
| **Surface-to-surface gap** | **58.250 mm** (BVH) / 58.250 mm (analytic) — exact agreement |

**One rigid collar gripping both members needs an envelope of at least
`108 + 25 + 16 = 149.0 mm`.** The modelled collar is 67.5 mm — **2.21× too small**, and it
would need a ≥108 mm cantilever arm to bridge the gap. `[ENGINEERING INFERENCE]`

**Worse: it has no bore.** `[EVIDENCE]` The mesh is a 64-vert / 34-face closed prism with two
32-gon caps and **zero boundary edges**. Measured volume 92,443.5 mm³; a solid Ø67.5 × 26 mm
cylinder is 93,027 mm³ and a 32-gon is 0.99359 × that = **92,444 mm³ — an exact match.**
There is no hole. It is a solid slug of aluminium. It cannot clamp anything; it can only
interfere.

**And it is on the wrong part.** DMT C3 defines the lock collar as the part that "**clamps B3
to B1**" — a Ø25 aluminium inner section into a Ø32 GI outer section, i.e. the *telescopic mast
lock*. In the model there is no Ø25 and no telescoping. The collar has been put on the PVC
stilling tube, 108 mm from the pole it was designed to lock. `[ENGINEERING INFERENCE]`

---

## 5. STRUCTURAL — my own arithmetic, from the modelled geometry

### 5.1 Mass breakdown `[EVIDENCE]` volumes · densities with sources stated

Densities are stated per line. **No density is stored in the .blend** (§1.4).

| Part | Volume mm³ | ρ kg/m³ | Source of ρ | Mass kg | CoM x,y,z (mm) |
|---|---|---|---|---|---|
| `pole` | 495,435.8 | 2700 | Al 6063 — DMT B3 names Al 6063. **Model assigns `AGRI_alu`** | 1.3377 | (0, 0, 300) |
| `stillTube` | 585,270.9 | 1400 | rigid PVC — DMT J5 "PVC/HDPE" | 0.8194 | (−108, 0, 170) |
| `stillTube_collar` | 92,443.5 | 2700 | DMT C3 "Al/POM" | 0.2496 | (−108, 0, 310) |
| `solar_panel` | 17,640.1 | 2500 | `[PROTOTYPE ASSUMPTION]` module laminate 2.4–2.6 g/cm³ | 0.0441 | (0, 85, 690) |
| `antenna_whip` | 20,227.0 | 1250 | `[PROTOTYPE ASSUMPTION]` fibreglass+elastomer; DMT H1 says fiberglass (~1600) | 0.0253 | (66, −28, 729) |
| `solar_bracket` | 7,200.0 | 2700 | DMT I3 "Al + nylon" | 0.0194 | (0, 71, 670) |
| `antenna_base` | 459.0 | 8900 | nickel-plated brass SMA bulkhead (DMT H1) | 0.0041 | (66, −26, 639) |
| **Subtotal — my 7** | | | | **2.4996** | (−45.41, 1.73, 273.04) |
| Non-mine hardware (enclosure, lid, shield, cells, boards, glands…) | | 1400–8500, stated per line | `[PROTOTYPE ASSUMPTION]` for shields/batteries | 0.7132 | |
| **TOTAL ASSEMBLY** | | | | **3.2127 kg** | **(−30.15, 1.18, 340.99)** |

`W = M·g = 3.2127 × 9.81 = ` **`31.516 N`**
`h_cg` above ground datum (z = 44.0) = 340.99 − 44.0 = **`296.99 mm` = 0.29699 m**

### 5.2 CHECK 1 — is the centre of gravity over the base? **NO.** `[EVIDENCE]`

```
base footprint   = the Ø32 pole at the soil line; circumradius r = 16.000 mm
CoM x-coordinate = −30.152 mm
|−30.152|  vs  r = 16.000
→ the CoM lies 14.152 mm OUTSIDE the base footprint
```

**The assembly as modelled is in unstable equilibrium before any load is applied.** The
stilling tube is the cause: 0.8194 + 0.2496 = 1.069 kg sitting 108 mm off-axis on the −x side.
`[ENGINEERING INFERENCE]`

### 5.3 CHECK 2 — self-overturning moment with NO external load `[EVIDENCE]`

```
pivot  = the −x toe of the pole at the soil line, P = (−16.0, 0, 44.0)
Δx     = x_CoM − x_P = −30.152 − (−16.0) = −14.152 mm = −0.014152 m
M_self = W · |Δx| = 31.516 × 0.014152 = 0.4460 N·m   (OVERTURNING, always present)
```

### 5.4 CHECK 3 — restoring moment *if* the CoM were moved back on-axis `[ENGINEERING INFERENCE]`

```
M_res = W · r = 31.516 × 0.0160 = 0.5043 N·m
```

### 5.5 CHECK 4 — the applied force at which it tips `[ENGINEERING INFERENCE]`

With the CoM artificially on-axis:

```
F_tip = M_res / h_cg = 0.5043 / 0.29699 = 1.698 N   →  ≈ 1.70 N
```

**As modelled, the true answer is 0 N** (§5.2). The 1.70 N figure is the number you get only
after the CoM offset is removed.

### 5.6 CHECK 5 — wind on the model as built `[EVIDENCE]`

```
panel 84 × 70 mm        A      = 0.00588 m²
plate at 70° from horiz  A_proj = 0.00588 × sin(70°) = 0.005525 m²
q at 16.7 m/s, ρ_air 1.225   = ½ × 1.225 × 16.7² = 170.82 N/m²
F       = 170.82 × 0.005525 = 0.9438 N
h_cp    = 690.0 − 44.0 = 646.0 mm
M_over  = 0.9438 × 0.646 = 0.6097 N·m
margin  = 0.5043 / 0.6097 = 0.827
```

**Margin 0.83 → the node topples in a 16.7 m/s breeze even with the CoM on-axis.**
Adding the self-tipping moment: demand 0.6097 + 0.4460 = 1.0557 N·m vs restoring 0.5043 N·m
→ **margin 0.478**.

### 5.7 CHECK 6 — wind with the *specified* panel `[ENGINEERING INFERENCE]`

```
DMT I1 panel 260 × 170 mm   A = 0.04420 m²
at the specified 20° tilt    A_proj = 0.04420 × cos(20°) = 0.04153 m²
F      = 170.82 × 0.04153 = 7.095 N
M_over = 7.095 × 0.646 = 4.583 N·m
margin = 0.5043 / 4.583 = 0.110
```

**The model is 7.52× too small in panel area (0.1330 of spec).** Using the real panel makes
the toppling margin 8× worse, not better.

### 5.8 CHECK 7 — the prior "~2 N" claim, re-derived and **REFUTED**

`SC-P4P8` §4 claims restoring = 2.34 N·m and "push needed to tip ≈ 2 N", using
`W = 5.297 kg`, `h = 1223 mm`, footprint `0.090 m²`. Back-solving their lever arm:

```
M_res stated  = 2.34 N·m
W             = 5.297 × 9.81 = 51.964 N
implied lever = 2.34 / 51.964 = 0.04503 m = 45.03 mm
their tip F   = 2.34 / 1.223 = 1.913 N  → matches their stated "≈ 2 N"  ✅ arithmetic reproduces
```

**But the 45.03 mm lever is irreconcilable with the stated 0.090 m² footprint:**

| Footprint interpretation | Lever | M_res | Tip force |
|---|---|---|---|
| Circular, A = 0.090 m² | r = **169.3 mm** | 8.795 N·m | **7.19 N** |
| Square, A = 0.090 m² | half = **150.0 mm** | 7.795 N·m | **6.37 N** |
| What 2.34 N·m actually implies | 45.03 mm | 2.34 N·m | 1.91 N |
| → implied area `π(0.04503)²` | | **0.006371 m² = 6.37 cm²** | |

**The 45.03 mm lever corresponds to a Ø90 mm disc, which is 14.13× smaller than the 0.090 m²
they cite.** `SC-P4P8` §1 itself admits the "0.090 m² anchor-head footprint is itself a
placeholder" — but it then uses a lever that is *even smaller than any reading of that
placeholder*.

> **⚠️ LOUD CONTRADICTION.** The "~2 N" tip force is **not reproducible from the stated
> inputs.** Using the cited 0.090 m² footprint consistently gives **6.4–7.2 N**, a factor of
> **3.3–3.8×** higher. The number 2 N survives only by accident of an unexplained 45 mm lever.
> **The *conclusion* (anchoring governs, bending does not) is independently confirmed by me.**
> **The *number* (2 N) is wrong, and the same author's "~2.34 N·m restoring" is wrong.**

### 5.9 CHECK 8 — bending. **I used section modulus Z, not I.** `[EVIDENCE]`

```
MODELLED pole — SOLID 32-gon, D = 32 mm
  I ≈ πD⁴/64 = 51,472 mm⁴ ;  c = 16 mm ;  Z = I/c = 3,217 mm³
  Case D on the model (300 N at the CoM height 297.0 mm):
      M = 300 × 297.0 = 89,098 N·mm
      σ = M/Z = 89,098 / 3,217 = 27.70 MPa                    ✅ nowhere near yield
      σ with the OLD M/I error = 89,098 / 51,472 = 1.73 MPa
      ratio Z/I = 1/c = 1/16 = 0.0625  → the documented 16× error, confirmed

SPECIFIED 2400 mm mast (DMT P1b, Z = 1,637.5 mm³)
  Case D: M = 300 N × 1,500 mm = 450,000 N·mm
      σ = M/Z = 450,000 / 1,637.5 = 274.8 MPa   ← DMT P2's figure, reproduced exactly ✅
      σ with M/I (I = 2.615×10⁴) = 17.2 MPa
```

**This resolves a live conflict in the project. `[ENGINEERING INFERENCE]`**
DMT P2's headline "274.8 MPa exceeds yield" is **correct for the specified 2400 mm mast** and
**inapplicable to the modelled 620 mm pole**, where the same load gives **27.7 MPa — 10×
lower.** A judge who checks the model and the table together will find they describe two
different machines.

### 5.10 The anchor that does not exist, and the well that would sink it

```
B7 requires 300 mm of embedment.   Model has 54 mm.        → 18% of the specified depth
B9/B10/J3 anchor + base plate.     Model has NOTHING.       → governing member absent
```

`[ENGINEERING INFERENCE]` **DMT D14's specified stilling well (Ø100 × 1200 mm HDPE 40-class)
weighs 3.223 kg** (`A = π/4(100²−80²) = 2827.4 mm²`, `V = 3.393 L`, at 950 kg/m³). That is
**1.00× the mass of the entire modelled node**, sitting 150 mm off-axis (DMT D5), generating
**4.743 N·m of self-overturning on its own**. Shrinking the well to the modelled Ø50 × 300 does
not fix stability — it makes the well non-functional, because D14's own stated reason for
Ø100 is "a 100 mm well forces the 60° beam to reflect off the wall", and Ø50 is half the stated
minimum. `[DESIGN RECOMMENDATION]` **The well must move onto the pole axis, or the anchor must
grow. There is no third option.**

`[PROTOTYPE ASSUMPTION]` The modelled `stillTube` has **no bore**: 585,270.9 mm³ of solid PVC
= 0.8194 kg, versus **0.2015 kg** for a real Ø50 × 300 HDPE 40-class pipe — **4.07× overweight**.

### 5.11 Why you cannot ballast your way out `[ENGINEERING INFERENCE]`

To pull the CoM back inside the Ø32 footprint you need to move it 14.152 mm inboard. A
counterweight at the base (z = 44) needs:

```
m_b × 0.014152 = 3.2127 × 0.030152   →   m_b = 6.85 kg
```

**6.85 kg of dead weight at the base.** That is the proof that a Ø32 pole with a 108 mm-offset
stilling tube is not stabilisable by mass. For reference, resisting the *specified* panel in an
16.7 m/s gust with SF 2 needs a base half-width of **0.291 m**; resisting a 300 N farmer push at
the CoM needs **4.24 m**. `[DESIGN RECOMMENDATION]` **This confirms SC-P4P8's conclusion that
the anchor — not the mast — is the governing structural member, and strengthens it: the model
contains no anchor at all.**

---

## 6. PRINTABILITY / FABRICATION

DMT M6 states a **200 × 200 mm print bed and "all printed parts fit"** — status `DERIVED`.

| Part | Max dimension | vs 200 mm bed | Verdict |
|---|---|---|---|
| `pole` | **620.0 mm** | **3.10×** | ❌ **cannot be printed** |
| `stillTube` | **300.0 mm** | **1.50×** | ❌ **cannot be printed** |
| `antenna_whip` | 180.0 mm | 0.90× | ⚠️ fits laid down, 20 mm margin |
| `solar_panel` | 84.0 mm | 0.42× | ✅ (bought, not printed) |
| `stillTube_collar` | 67.5 mm | 0.34× | ✅ |
| `solar_bracket` | 60.0 mm | 0.30× | ✅ |
| `antenna_base` | 14.0 mm | 0.07× | ✅ |

**`[EVIDENCE]` M6's claim "all printed parts fit" is FALSE for 2 of my 7 parts.**

`[ENGINEERING INFERENCE]` DMT M8 says the manufacturing route is "3D-printed POM collars/bushes
+ **cut GI/Al tube**", so the pole and tube are *supposed* to be bought and cut. That resolves
fabrication but **not the model**: a cut tube is hollow. The modelled pole is a **solid**
32-gon (495,436 mm³) and the modelled stilling tube is a **solid** prism. A Ø32 GI tube at
t 2.6 (DMT B1/B2) would be 148,899 mm³ — the model is **3.33× the volume** and has **1.96× the
section modulus** (Z = 3,217 vs 1,637.5 mm³). **The model cannot be used for any bending or
buckling conclusion, because the member is the wrong section.**

### 6.1 Are the small parts strong enough for the moments they carry? `[ENGINEERING INFERENCE]`

**`solar_bracket`** — 60 × 30 × 4 mm aluminium plate, 7,200 mm³, 0.0194 kg. It would be
adequate for its intended load. **The question is moot: it is attached to nothing.** A 4 mm Al
plate cantilevered 30 mm from a clamp carrying a 0.7 kg `[PROTOTYPE ASSUMPTION]` panel would
be fine. It is not cantilevered from anything.

**`antenna_base`** — Ø14 × 3 mm nickel-plated brass disc, 459 mm³, **4.1 g**. Carries the whip:

```
whip mass 0.02528 kg, CoM 90.04 mm above the base centre
  M = 0.02528 × 9.81 × 0.09004 = 0.02232 N·m
  Z of a Ø12 section = πd³/32 = 169.65 mm³
  σ = 22.32 / 169.65 = 0.132 MPa                     ← negligible
whip wind: A_proj = 0.180 × 0.012 = 0.00216 m²
  F = 170.82 × 0.00216 = 0.3690 N at 90 mm → M = 0.0332 N·m → σ = 0.196 MPa  ← negligible
```

**`antenna_base` is structurally amply strong enough.** Its problem is that it is embedded in a
hole-less lid with no fastener. `[ENGINEERING INFERENCE]`

---

## 7. WHAT IT LOOKS LIKE

Rendered at **32 samples**, Cycles, mount sub-assembly alone (all 7 parts, all 95 other mesh
objects hidden; annotation text hidden; a ground datum plane added at z = 44 mm). Files:

```
~/agri-grid-3d/out/audit-mount/MOUNT-A-full.png            (820×1400)
~/agri-grid-3d/out/audit-mount/MOUNT-B-topcluster.png     (1250×1000)
~/agri-grid-3d/out/audit-mount/MOUNT-D-gap-detail.png     (1250×1000)
~/agri-grid-3d/out/audit-mount/MOUNT-E-collar.png         (1250×1000)
~/agri-grid-3d/out/audit-mount/MOUNT-F-base.png           (1250×1000)
```

**Description `[EVIDENCE]`:** The assembly reads as **two disconnected objects plus three
floating parts**. A slender grey Ø32 pole stands from the mud (where it simply enters the
ground — no base plate, no flange, no anchor) and **stops dead in mid-air well below the top
of the assembly**. To its left a white PVC stilling tube rises out of the mud with a plain grey
disc balanced on top of it. Neither tube touches the other. High above and to the right, a
blue solar panel leans back steeply with a flat grey plate hovering 2.8 mm beneath it and not
touching. Farther right, a black antenna rod floats by itself. In the close-up the bracket is
visibly a **plain rectangular plate with no lip, no clamp and no holes**, narrower and shorter
than the panel it is supposed to hold. The base close-up shows the pole entering bare soil.

**Nothing in the render is attached to anything.** The visual impression is not "a node on a
mast"; it is "a set of components placed in space near one another."

---

## 8. VERDICT TABLE

| Part | Exists | Position (mm) | Rotation (deg) | Verdict | One-line defect |
|---|---|---|---|---|---|
| `pole` | ✅ | (0, 0, 300), z −10→610 | (90, 0, 0), **0.0000° off vertical** | **FAIL** | Bare Ø32 **solid** bar buried **54 mm** (spec B7: 300 mm), driven **47.5 mm into the sealed enclosure** and through the cells, MCU board, radio can, shield and 10 header pins; **620 mm vs DMT A2's 2400 mm**; **round, so DMT C6's pentagonal anti-rotation does not exist**; no anchor anywhere |
| `stillTube` | ✅ | (−108, 0, 170), z 20→320 | (90, 0, 0), **0.0000°** | **FAIL** | **Ø50 × 300 solid** vs DMT D14 **Ø100 × 1200 HDPE** (0.50× Ø, 0.25× H); **no bore**, 4.07× overweight; bottom floats **24 mm above the mudline**; 100 % swallows the JSN head |
| `stillTube_collar` | ✅ | (−108, 0, 310), z 297→323 | (90, 0, 0), **0.0000°** | **FAIL** | **Solid slug, no bore** (volume matches a solid Ø67.5 × 26 exactly); 48.5 % of itself is inside the stilling tube; **58.25 mm from the pole**; a collar gripping both members needs 149 mm — this is 2.21× too small; fitted to the wrong part (DMT C3 = mast lock) |
| `solar_bracket` | ✅ | (0, 71, 670) | (70, 0, 0) | **FAIL** | **Connects to nothing**: 66.885 mm from the pole, 2.815 mm from the panel, 14.850 mm from the lid. A featureless 6-face plate with no lip, no clamp and no bolt hole, and **smaller than the panel it carries** (60×30 vs 84×70) |
| `solar_panel` | ✅ | (0, 85, 690) | (70, 0, 0) | **FAIL** | Tilted **70° from horizontal** — the complement of DMT I2's 20°, a **50° error**; **40.72° off the scene's own sun**; **84 × 70 × 3 mm vs I1's 260 × 170 × 18**, i.e. **7.52× too small in area**; no bolt pattern; floats 2.82 mm above its own bracket |
| `antenna_base` | ✅ | (66, −26, 639) | (78, −9, 0) | **FAIL** | **100 % embedded in the `lid` with no hole cut** (459 mm³ inside a hole-less box); 4.505 mm above the enclosure top; tilted 14.96° off its own axis; not an SMA bulkhead as H1 requires |
| `antenna_whip` | ✅ | (66, −28, 729) | (90, 0, 0), **0.0000°** | **FAIL** | Exactly vertical ✅ but **71.69 mm off the pole axis** and mounted on the lid, not the pole; first **4 mm is inside the `lid`** with no hole; **180 mm = 2.08× the λ/4 ≈ 87 mm that H1 derives**; the lid counterpoise extends only **17 / 30 / 86 / 149 mm** on its four sides against λ/4 = 86.55 mm — **clears λ/4 on one side only**; violates H4's 150 mm panel clearance by 53.5 mm |

**`PARTS CLEAN: 0/7`** — every part exists, is closed, watertight and correctly placed
axis-wise, but every part has at least one hard FAIL.

---

## 9. PRIORITISED FIX LIST

**1. `[DESIGN RECOMMENDATION]` Reconcile 620 mm vs 2400 mm BEFORE anything else.**
`documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md` A2/B1/B2/B6 say a 2400 mm,
3-section, Ø32 **GI t 2.6** telescopic mast. The model is a 620 mm **solid aluminium** rod.
Every structural number in the project (SC-P4P8 P5–P8, the 274.8 MPa case-D result, the 2 N
tip force) belongs to the 2400 mm machine. **Pick one. A judge will check the model against
the table, and right now they describe different products.**

**2. `[DESIGN RECOMMENDATION]` Put the stilling well on the pole axis, or grow the anchor.**
`[EVIDENCE]` The CoM is **14.15 mm outside a Ø32 base — the assembly is unstable at 0 N.**
Fixing this with base ballast needs **6.85 kg** (§5.11). The well at DMT D5's 150 mm offset
weighs 3.22 kg and alone applies 4.74 N·m. **Move the well to the axis; if it must stay
off-axis for the beam, then the anchor is not a 54 mm embedment — it is a base plate, and it
needs to be drawn, costed and load-tested.**

**3. `[DESIGN RECOMMENDATION]` Cut the solar panel tilt from 70° to 20° and enlarge it to
260 × 170.** 70° from horizontal is a **50° error** against DMT I2 and puts the panel
**40.72° off the scene's own sun**. At 84 × 70 mm the modelled panel is **7.52× too small** —
it is not the 10 W module the table specifies. This one change fixes the tilt, the wind area
and the power budget at once.

**4. `[DESIGN RECOMMENDATION]` Model the joints, or stop claiming joints.** `[EVIDENCE]`
There are **eleven interfaces in this sub-assembly and not one of them has a fastener, a
clamp, a bore or a hole.** Specifically: (a) re-cut the pole so it *stops* at the enclosure
wall and add the missing saddle/bracket — right now it is 47.5 mm inside a sealed IP67 box and
through the batteries and radio; (b) re-cut `stillTube_collar` as a **slotted bore Ø50.2 with
a 90 mm arm to a Ø32 split clamp**, and move it onto the pole; (c) give `solar_bracket` an
upstand lip and 4 bolt holes, and bolt the panel to it; (d) cut a Ø14 hole in the lid and
fasten `antenna_base` through it.

**5. `[DESIGN RECOMMENDATION]` Publish the anchor capacity test as the project's next
experiment.** `[EVIDENCE]` The governing structural member — the anchor — **does not exist in
the model**, while SC-P4P8 has already correctly identified it as the load path and promoted
the guy line from optional to mandatory. **The guy line (DMT C9) is also absent from the
model.** A tilt/pull test on a 300 mm embedment in saturated paddy clay (U-07 / P7) is worth
more than every remaining CAD refinement in this document.

*Secondary, cheap, high value: `[DESIGN RECOMMENDATION]` add a 0.7 mm hole to the lid for the
SMA and move the whip to ≥150 mm from the panel (H4); `[DESIGN RECOMMENDATION]` give the pole
a genuine pentagonal section (DMT C6) so it can ever resist torsion; `[DESIGN RECOMMENDATION]`
add a bore to `stillTube` and to `pole` — as drawn they are 3–4× their real mass and 2× their
real stiffness, which silently invalidates any mass or buckling figure taken from the model;
`[DESIGN RECOMMENDATION]` embed the value→source mapping in the .blend (§1.4).*

---

## 10. WHAT I DID **NOT** CHECK / REMAINS OPEN

- **`NOT MEASURED`** — any physical test of any kind. No soil bearing, no pull-out, no wind
  tunnel, no print trial, no RF measurement. Everything above is geometry + arithmetic.
- **`NOT MEASURED`** — the anchor's lateral capacity in saturated paddy clay. DMT U-07 / P7.
  **This is the governing unknown and it cannot be closed from the model.**
- **`NOT CHECKED`** — torsion. I did not compute a torsion case on any joint, because no joint
  exists to twist.
- **`NOT CHECKED`** — fatigue, creep, corrosion, UV, galvanic isolation, or the ~30 wet cycles
  DMT B3 warns about. I did not verify any nylon isolation exists between the `AGRI_alu` pole
  and the `AGRI_pvcWhite` tube in this model — there is no insulator modelled at all.
- **`NOT CHECKED`** — the D-section and electronics parts, except where they physically
  intersect mine (jsn_head, cells, boards, shield, pins, glands). Their verdicts belong to
  another agent. `lid` and `enclosure` are reported here only because they corrupted my
  interference measurements (§0 items 3–4).
- **`NOT CHECKED`** — RF performance beyond geometry. The λ/4 and counterpoise statements are
  `[ENGINEERING INFERENCE]` from free-space wavelength arithmetic; no antenna simulation, no
  S11, no range test.
- **`[OPEN QUESTION]`** — is the 70° panel tilt a bug or a deliberate exploded/inspection
  pose? Nothing in the .blend records intent (`bpy.data.texts` is empty), so I cannot tell.
- **`[OPEN QUESTION]`** — which of the 620 mm model or the 2400 mm table is current? No
  document I was given says.
- **`[PROTOTYPE ASSUMPTION]`** — every density in §5.1 except those traceable to a DMT row.
  The largest single one, the 8500 kg/m³ shield at 0.309 kg, is an assumption and is the
  second-heaviest item in the model.
- **`[PROTOTYPE ASSUMPTION]`** — `antenna_whip` at 1250 kg/m³. DMT H1 says fibreglass
  (~1600). Using 1600 would add 5.7 g and move the CoM by ~0.2 mm — immaterial to every
  conclusion above, but it is still an assumption.
- **`[PROTOTYPE ASSUMPTION]`** — the modelled panel mass (0.0441 kg) is a 3 mm laminate. A
  real 260 × 170 × 18 mm framed 10 W module is ~0.7 kg. If that panel is ever modelled to
  spec, `W` rises ~20 % and the overturning moment rises far more, because its CoM is 180 mm
  off-axis (DMT I5).
- **`NOT VERIFIED`** — that the DMT's own `Z = I/c = 1637.5 mm³` (P1b) uses a correct `c`.
  I reproduced the 274.8 MPa case-D number from it, but I did not independently re-derive
  `I = 2.62×10⁴ mm⁴` for Ø32 t 2.6.
- **Not reproducible for me** — the enclosure and lid boolean results. Their meshes are
  defective (§0), so **any** interference figure involving them from another agent or a
  script should be re-checked before it is quoted.

---

**MOUNT VERDICT:** All seven mount parts exist, are watertight and are exactly vertical, but
the sub-assembly is a collection of disconnected solids — **eleven interfaces and not one
fastener, bore or hole anywhere in it** — whose centre of gravity sits **14.15 mm outside its
own Ø32 base**, so it is unstable at **0 N**, not the 2 N previously claimed (a figure that is
itself 3.3–3.8× wrong even on its own stated 0.090 m² footprint).

**PARTS CLEAN: 0/7**