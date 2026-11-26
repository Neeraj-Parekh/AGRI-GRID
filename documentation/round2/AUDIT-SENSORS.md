# AUDIT — SENSORS (AGENT SENSORS)

Adversarial sensing-geometry audit of the AGRI-GRID 3D model.
Parts owned: `jsn_module`, `jsn_head`, `jsn_face`, `soil_block`, `soil_tine_1`, `soil_tine_-1`, `soil_pad_1`, `soil_pad_-1`.
Excluded by instruction (AGENT ELECTRONICS owns them, not audited here): `ds18b20_probe`, `ds18b20_boot`.

- Model: `~/agri-grid-3d/out/agri-grid-node.blend` on the Blender box, Blender 4.2.9 LTS `[EVIDENCE]`
- Date of measurement: this session. All numbers below are **millimetres and degrees**, scene units are mm (`scale_length = 1.0`, `length_unit = METERS`) `[EVIDENCE]`
- Measurement method: world-space AABB from transformed vertices; exact solid overlaps via Blender `BOOLEAN/INTERSECT` + `EXACT` solver, volume by `bmesh.calc_volume` on the evaluated result.

> **Volume-units caveat I had to correct mid-audit** `[EVIDENCE]`: `jsn_module`, `soil_block`, `soil_tine_*` and `soil_pad_*` are unit cubes (±0.5 local) carrying non-unit `object.scale`. Any volume computed from the raw mesh datablock is therefore in the 1 mm³ local frame, not world. All volumes in this report are **world mm³**. I initially read the "1.00 mm³" returns as a degenerate mesh and re-verified: all 8 meshes are in fact watertight and manifold (12/12 or 96/96 manifold edges, 0 boundary edges, 0 loose verts, `is_valid=True`). **There is no mesh-integrity defect. I am not reporting one.**

---

## 1. Verdict table

| part | exists | position (mm) | rotation (deg) | verdict | one-line defect |
|---|---|---|---|---|---|
| `jsn_module` | yes | (42.0, 0.0, 244.0) | (90, 0, 0) | **FAIL** | Floats 5.5 mm off the pole face with no bracket, and is 130.29 mm from its own probe head — no cable, no clip, nothing modelled. |
| `jsn_head` | yes | (−108.0, 0.0, 306.0) | (−90, 0, 0) | **FAIL** | 100 % of its volume (4910.03 mm³) is inside solid `stillTube` **and** solid `stillTube_collar`. Size is an unverified assumption. |
| `jsn_face` | yes | (−108.0, 0.0, 299.5) | (−90, 0, 0) | **FAIL** | 100 % inside two solids; 50 % of itself inside `jsn_head`; 0.5 mm thick and exported to the print-parts directory. |
| `soil_block` | yes | (170.0, −25.0, −49.0) | (90, 0, 0) | **FAIL** | Cantilevered 150.53 mm from the pole with zero intervening geometry. Nothing holds it. |
| `soil_tine_1` | yes | (115.0, −35.0, −49.0) | (90, 0, 0) | **FAIL** | Sits 41.5 mm *below the underside of the soil solid* — it is not inserted into soil at all. |
| `soil_tine_-1` | yes | (115.0, −15.0, −49.0) | (90, 0, 0) | **FAIL** | Same 41.5 mm void below the soil solid. Also: both tines are at the *same* depth, so the D6/D7 two-depth profile is not modelled. |
| `soil_pad_1` | yes | (115.0, −32.6, −49.0) | (90, 0, 0) | **FAIL** | 0.5 mm thick → below FDM minimum; embedded 2.1 mm into its tine; stops 9.0 mm short of `soil_block`. |
| `soil_pad_-1` | yes | (115.0, −17.4, −49.0) | (90, 0, 0) | **FAIL** | Mirror of the above. |

**World bounding boxes** `[EVIDENCE]`:

| part | X | Y | Z | size (X×Y×Z) | note |
|---|---|---|---|---|---|
| `jsn_module` | 21.5 … 62.5 | −14.5 … 14.5 | 238.0 … 250.0 | 41.0 × 29.0 × 12.0 | matches JSN-SR04T-**3.0** board |
| `jsn_head` | −119.0 … −97.0 | −11.0 … 11.0 | 299.5 … 312.5 | Ø22.0 × 13.0 | 32-gon prism |
| `jsn_face` | −118.4 … −97.6 | −10.4 … 10.4 | 299.25 … 299.75 | Ø20.8 × 0.5 | 32-gon disc |
| `soil_block` | 164.0 … 176.0 | −38.0 … −12.0 | −60.5 … −37.5 | 12.0 × 26.0 × 23.0 | |
| `soil_tine_1` | 66.0 … 164.0 | −37.5 … −32.5 | −60.5 … −37.5 | 98.0 × 5.0 × 23.0 | |
| `soil_tine_-1` | 66.0 … 164.0 | −17.5 … −12.5 | −60.5 … −37.5 | 98.0 × 5.0 × 23.0 | |
| `soil_pad_1` | 75.0 … 155.0 | −34.6 … −30.6 | −49.25 … −48.75 | 80.0 × 4.0 × **0.5** | |
| `soil_pad_-1` | 75.0 … 155.0 | −19.4 … −15.4 | −49.25 … −48.75 | 80.0 × 4.0 × **0.5** | |

### Orientation of the transducer face — the specific thing I was told to check

`jsn_face` has two dominant face normals of **equal area 337.62 mm² each**: `(0, 0, −1)` and `(0, 0, +1)` `[EVIDENCE]`. Because the mesh is a symmetric disc it cannot distinguish aperture from back by normal alone, so I resolved it against the head's extent: `jsn_head` occupies Z 299.5 → 312.5, i.e. entirely **above** the face (Z 299.25 → 299.75).

**Conclusion `[EVIDENCE]`: the face IS aimed DOWN (−Z).** The `(0,0,−1)` face is the exposed acoustic aperture; the `(0,0,+1)` face is the back, buried against the head.

**And it is emphatically NOT buried in the soil.** Face bottom Z = 299.25; mud line Z = 44.0; water surface Z = 46.0. The face is **253.25 mm above the water** `[EVIDENCE]`.

**But the face is buried in solid plastic**, which is worse — see §2 and §5.

### Symmetry — measured, and it is genuinely good `[EVIDENCE]`

| check | measured | verdict |
|---|---|---|
| `soil_block` centre vs mean of the two tine centres | error **0.000 mm** | PASS — perfectly centred |
| mean of the two pad centres vs `soil_block` centre | error **0.000 mm** | PASS |
| tine centroid separation | 20.00 mm | symmetric |
| pad centroid separation | 15.20 mm | symmetric |
| `jsn_head` axis vs `stillTube` axis | coaxial error **0.000 mm** | PASS — dead centre |
| `soil_block` centre X vs pole centre X | offset **170.00 mm** | see §4 — unsupported cantilever |

One asymmetry worth recording `[EVIDENCE]`: each pad is offset **2.40 mm outward** from its own tine centre (pad_1 centre Y = −32.6 vs tine_1 centre Y = −35.0; pad_-1 centre Y = −17.4 vs tine_-1 centre Y = −15.0). The *pair* is symmetric, but pad-on-tine alignment is not. Pad is 4.0 mm wide on a 5.0 mm tine → embeds 2.1 mm into the tine and protrudes only 1.9 mm.

---

## 2. Interference table

Exact world-space intersection volumes `[EVIDENCE]`. "penetration" is the overlap depth on the shallowest axis.

| part A | part B | overlap mm³ | penetration mm | comment |
|---|---|---|---|---|
| `jsn_head` | `stillTube` | **4910.03 (100.0 %)** | 13.0 (full height) | **CRITICAL** — head entirely inside a solid |
| `jsn_head` | `stillTube_collar` | **4910.03 (100.0 %)** | 13.0 (full height) | **CRITICAL** — and again, inside a second solid |
| `jsn_face` | `stillTube` | **168.81 (100.0 %)** | 0.5 (full thickness) | **CRITICAL** — the entire aperture is enclosed |
| `jsn_face` | `stillTube_collar` | **168.81 (100.0 %)** | 0.5 (full thickness) | **CRITICAL** |
| `jsn_head` | `jsn_face` | 84.4 (50.0 % of `jsn_face`) | 0.25 | upper half of the disc is inside the head |
| `soil_tine_1` | `soil_pad_1` | 84.0 | 2.1 (Y) | pad embedded in its own tine |
| `soil_tine_-1` | `soil_pad_-1` | 84.0 | 2.1 (Y) | pad embedded in its own tine |
| `jsn_head` | `dimlead_v_jsn_head` | 1.63 | 0.5 | cosmetic: annotation rod pokes into the part |
| `jsn_face` | `dimlead_v_jsn_head` | 0.13 | 0.5 | cosmetic |

**All other pairs are clean.** Specifically verified zero-overlap `[EVIDENCE]`: every one of my 8 parts against `pole`, `soil`, `water`, and every my-part-vs-my-part pair not listed above. In particular `jsn_face` does **not** touch `soil_block` or the soil.

### The root cause of the four CRITICAL rows

`stillTube` and `stillTube_collar` are **solid cylinders with no bore** `[EVIDENCE]`:

| object | verts | faces | distinct vertex radii about its axis | signed volume |
|---|---|---|---|---|
| `stillTube` | 64 | 34 | **one only: 25.00 mm** | 585 270.93 mm³ |
| `stillTube_collar` | 64 | 34 | **one only: 33.75 mm** | 92 443.5 mm³ |

64 verts / 34 faces = 32 side quads + 2 end caps. A hollow tube would carry **two** distinct radii (outer and inner wall) and 68 faces. One radius ⇒ **no inner wall ⇒ solid**.

So `stillTube` is not a stilling well. It is a **solid plastic rod** with the ultrasonic probe cast into its middle. The device cannot return a water echo; it will return an echo off solid plastic at a range far inside its own 200–210 mm blind zone `[ENGINEERING INFERENCE]`.

`stillTube` is not one of my parts and I have not audited it as a part — but it is the direct cause of the worst defect on my parts, so I am reporting the interface.

---

## 3. Sensing geometry table

| quantity | modelled value | required | verdict |
|---|---|---|---|
| `jsn_face` normal direction | `(0,0,−1)`, −Z | down | **PASS** |
| `jsn_face` coaxiality with `stillTube` | 0.000 mm | centred | **PASS** |
| **Air gap, face → modelled water surface** | **253.25 mm** (face Z 299.25, water top Z 46.0) | > 210 mm | PASS, margin 43.25 mm |
| **Air gap, face → water if depth were really 45 mm** | **210.25 mm** (surface Z = 44 + 45 = 89) | > 210 mm (3.0) | **WARN — margin 0.25 mm (0.12 %)** |
| Same, against JSN-SR04T-**2.0** (200 mm blind) | 210.25 mm | > 200 mm | **FAIL — margin 10.25 mm, and 0 at 40 mm depth** |
| **Modelled standing-water depth** | **2.0 mm** (water slab Z 44 → 46) | 45 mm assumed | **FAIL — the water body is a 2 mm slab, not 45 mm** |
| Minimum readable water depth (3.0) | 43.25 mm | must be < site minimum depth | **FAIL — unknown site minimum; survey is `NOT STARTED`** |
| Minimum readable water depth (2.0) | 53.25 mm | must be < site minimum depth | **FAIL** |
| Max readable depth | 6000 mm | ≤ ~450 mm design range | PASS |
| **Beam footprint Ø at the water (as-modelled gap)** | **388.7 mm** | must fit inside the well bore | **FAIL** |
| **Beam footprint Ø at the water (45 mm intent)** | **322.6 mm** | must fit inside the well bore | **FAIL** |
| Bore actually available | **0 mm (solid)** | — | **FAIL — the critical one** |
| Bore if `stillTube` were fixed to spec (Ø100 OD, ~92 bore) | 92 mm | ≥ 322.6 mm | **FAIL** |
| **Beam energy fraction reaching water (as-modelled)** | **0 % (fully enclosed)** | — | **FAIL** |
| Beam area fraction reaching water if Ø50 bore existed | 1.655 % | — | FAIL |
| Beam area fraction reaching water if Ø92 bore existed | 5.60 % | — | FAIL |
| **Tine insertion depth below mud line** | blade spans **81.5 → 104.5 mm**; electrode centroid **93.0 mm** | D6 = 100 mm ±10 | **PASS (−7.0 mm, inside tolerance)** |
| **Tine position relative to the soil solid** | **41.5 mm BELOW the soil slab underside** | in contact / embedded | **FAIL — not inserted** |
| Second soil depth (D7, 250–300 mm) | **absent** — both tines at 93.0 mm | one depth 250–300 mm | **FAIL** |
| Pad-to-block attachment | 9.0 mm short | contact | **FAIL** |
| Ultrasonic beam path to water | **blocked by solid, 100 %** | clear | **FAIL** |

### Beam arithmetic `[EVIDENCE]`

Datasheet measuring angle is **75°** `[DIRECT SOURCE: documentation/round2/datasheets/jsn-sr04t-2.0-manorshi.pdf p1 "Measuring angle 75 degree"; jsn-sr04t-3.0-manorshi.pdf p1 "Measuring angle 75 degrees"]`. Treating that as the full cone angle, half-angle 37.5°, tan = 0.7673:

- R = d · tan(37.5°)
- d = 253.25 mm → R = 194.3 mm → **Ø 388.7 mm**
- d = 210.25 mm → R = 161.3 mm → **Ø 322.6 mm**

For the beam to land entirely on water inside a stilling tube, the tube bore would need to be **≥ 389 mm**, i.e. a ~400 mm pipe `[ENGINEERING INFERENCE]`. Even at the extreme limit of the part's range the number is silly. The 75° cone and any plausible well diameter are geometrically incompatible — this is a property of the sensor, not of the modeller.

> **Flagged honestly:** whether "75 degree" is the *full* cone or the *half* angle is not stated in either PDF `[OPEN QUESTION]`. If 75° is a half-angle, the footprint is Ø 1 337 mm and the conclusion is worse, not better. Either reading fails.

### The water-depth conflict, quantified

- Datasheet near range: **200 mm (v2.0) / 210 mm (v3.0)** `[DIRECT SOURCE: jsn-sr04t-2.0-manorshi.pdf p1 "Recent range 20cm" and "Module high precision, blind (20cm)"; jsn-sr04t-3.0-manorshi.pdf p1 "Recent range 21cm"]`
- `COMPONENT-SIZES.json` agrees: `"range_near_mm":[200,210]` `[DIRECT SOURCE]`
- Minimum water depth that the sensor can see at a 253.25 mm standoff = 253.25 − 210 = **43.25 mm** (3.0) or **53.25 mm** (2.0).
- The model's own water object is a **2 mm slab**, so as-drawn the sensor is comfortably in range. But the **design intent stated to me is 45 mm standing water**, and 45 mm is only **1.75 mm above the v3.0 blind-zone cutoff**.
- A paddy under AWD is *deliberately drained*. The primary operating mode of this product drives the water depth **below** the sensor's readable floor `[ENGINEERING INFERENCE]`. A 2 mm change in level — a breeze, a leaking inlet, an animal — puts it blind.

**This is the single most consequential open number in the whole sensor chain, and it has never been surveyed** (`QUESTIONNAIRE-FABRICATION.md` §C3: *"Approximate standing-water depth in the plots available? (0–5 cm, 5–10, 10–20?)"* — answer column empty; `AGRI-GRID-V2-UNKNOWN-REGISTER.md` U-06: *"Never verified on a site"*).

---

## 4. Joint / interlock table

Every gap is a measured world-space AABB separation in mm `[EVIDENCE]`.

| joint | gap (mm) | verdict |
|---|---|---|
| `jsn_face` ↔ `jsn_head` | **−0.25 (interpenetrating)** | **FAIL** — face half-buried in head |
| `jsn_head` ↔ `stillTube` wall | **0.0, 100 % enclosed** | **FAIL** — no bore to be held in |
| `jsn_head` ↔ `stillTube_collar` | **0.0, 100 % enclosed** | **FAIL** — collar is solid, clamps nothing |
| `jsn_head` ↔ `jsn_module` | **130.29** | **FAIL** — probe and its own board unconnected |
| `jsn_module` ↔ `pole` | **5.5** | **FAIL** — floats 5.5 mm off the mast face |
| `soil_block` ↔ `pole` | **150.53** | **FAIL** — no arm, strut or bracket anywhere |
| `soil_block` ↔ nearest other solid (`ds18b20_probe`) | 140.76 | — |
| `soil_tine_*` ↔ `soil_block` | **0.0 (coplanar butt, 0 mm³ overlap)** | **WARN** — shared face, no slot, hole or fastener feature |
| `soil_pad_*` ↔ `soil_block` | **9.0** | **FAIL** — pads do not reach the block |
| `soil_pad_*` ↔ `soil_tine_*` | interpenetrating 84.0 mm³ | **WARN** — plausible as a coating, wrong if separate parts |
| `soil_tine_*` ↔ `soil` solid | **41.5** | **FAIL** — floating below the mud |

**Is there a modelled bracket for any of my parts? No** `[EVIDENCE]`. I searched every object name in the scene for `brack / mount / arm / clip / standoff / strut / cable / wire / hose / holder / clamp`. Exactly two matches exist: `solar_bracket` (solar panel, not mine) and `stillTube_collar`. **The entire sensor sub-assembly — 8 parts, three separate sub-assemblies — has zero modelled attachment to the structure.** There is no cable between `jsn_head` and `jsn_module`, no arm between the pole and `soil_block`, and no clip holding the probe in the well.

That is a structural finding, not a cosmetic one: the assembly as modelled is a set of parts floating in space at defined coordinates, not a device.

---

## 5. Printability

Leading with every sub-1 mm feature, as instructed.

| part | min dimension (mm) | volume (mm³) | in print-parts export? | verdict |
|---|---|---|---|---|
| **`soil_pad_1`** | **0.5** | 160.0 | **yes** — `out/print-parts-BLOCKOUT/soil_pad_1.stl` | **FAIL — unprintable on FDM** |
| **`soil_pad_-1`** | **0.5** | 160.0 | **yes** — `soil_pad_-1.stl` | **FAIL — unprintable on FDM** |
| **`jsn_face`** | **0.5** | 168.81 | **yes** — `jsn_face.stl` | **FAIL — unprintable on FDM, and should not be printed at all** |
| `soil_tine_1` | 5.0 | 11 270.0 | yes | PASS for FDM |
| `soil_tine_-1` | 5.0 | 11 270.0 | yes | PASS for FDM |
| `soil_block` | 12.0 | 7 176.0 | yes | PASS for FDM |
| `jsn_head` | 13.0 | 4 910.03 | yes | **N/A — bought part, see below** |
| `jsn_module` | 12.0 | 14 268.0 | no | **N/A — bought part** |

**0.5 mm is below any sane FDM floor** `[ENGINEERING INFERENCE]`. Standard practice on a 0.4 mm nozzle is 2–3 perimeters ⇒ 0.8–1.2 mm minimum wall, and 3–4 perimeters is 1.2–1.6 mm. At 0.5 mm the part is one extrusion wide plus a partial one, with no overlap between adjacent walls — it delaminates along the layer line and has essentially zero bending stiffness in its own plane. At 0.5 mm height it is also one 0.4 mm layer, i.e. a single-layer decal laid on the bed.

These three parts need **SLA/resin** (which resolves 0.5 mm cleanly) **or a thicker redesign**. `[DESIGN RECOMMENDATION]`

**But the more important point is that two of the three should not be printed at all** `[ENGINEERING INFERENCE]`:

- `jsn_face` is the **transducer aperture of a bought JSN-SR04T**. You cannot print a working 40 kHz piezoelectric face. It exists in the model as a **visual proxy** — it is assigned the `AGRI_silver` material, and `jsn_head` the `AGRI_greenResin` "green resin head". Printing either is meaningless, yet **both `jsn_head.stl` and `jsn_face.stl` are in `out/print-parts-BLOCKOUT/`** `[EVIDENCE]`. The export list in `export_print_parts.py` (lines 37, 39) includes `'jsn_head', 'jsn_face'` and `'soil_pad_1', 'soil_pad_-1'`. **Bought parts are being presented as printable parts.** That inflates the apparent "printable part count" and will mislead the fabrication plan.
- `soil_pad_±1` are the capacitive electrodes. A real capacitive soil probe uses a conductive trace or plated/copper-foil layer on an epoxy-potted blade — the electrode is **0.03–0.1 mm**, not a 0.5 mm printed slab in a gold material. Printing an insulating plastic plate in "gold" and calling it an electrode models the wrong physics.

---

## 6. Prioritised fixes

1. **`[DESIGN RECOMMENDATION]` Give `stillTube` and `stillTube_collar` a bore, or delete them.** As modelled they are solid and they enclose 100 % of `jsn_head` and `jsn_face`. Minimum fix: boolean-subtract a Ø50 axial bore through `stillTube` and a matching Ø50 bore through `stillTube_collar`. Without this the water sensor cannot function in any geometry and no other fix matters. **This is the one blocking defect.**

2. **`[DESIGN RECOMMENDATION]` Survey the site standing-water depth before committing to an ultrasonic water channel.** `QUESTIONNAIRE-FABRICATION.md` §C3 and `AGRI-GRID-V2-UNKNOWN-REGISTER.md` U-06 are both still open. Ten points with a stick, two hours (U-06's own estimate). If the answer comes back below **43 mm**, the JSN-SR04T cannot see the water during the drained phase that this product exists to demonstrate, and the water channel should move to the A02YYUW (3 cm blind zone, per `COMPONENT-SIZES.json` `a02yyuw.blind_mm = 30`) or a pressure transducer. **Deciding the sensor before measuring the water is backwards.**

3. **`[DESIGN RECOMMENDATION]` Fix the beam/well diameter contradiction explicitly, in writing.** At 75° the beam is Ø 322–389 mm at the water. Any stilling well worth building is ≤ 100 mm. Either the 75° figure is wrong, or a well is the wrong strategy, or the beam must be masked/narrowed. Record the conflict in `AGRI-GRID-V2-UNKNOWN-REGISTER.md` next to the existing JSN conflicts C1–C3 rather than leaving it implicit in the geometry.

4. **`[DESIGN RECOMMENDATION]` Add the missing structure: a bracket for `jsn_head`, a bracket for `jsn_module`, and an arm from the pole to `soil_block`.** Gaps of 0 mm (buried), 5.5 mm and 150.53 mm respectively. At minimum add standoff bosses so the parts are *touched* rather than floating; ideally add a cable from `jsn_module` to `jsn_head` across the 130.29 mm.

5. **`[DESIGN RECOMMENDATION]` Move the tines into the soil and pull `soil_pad_±1`/`jsn_face` out of the print-parts export.** The tines sit 41.5 mm below the soil slab underside — either thicken the soil solid into a proper half-space or raise the probe by 41.5 mm. Separately, remove `jsn_head.stl` and `jsn_face.stl` from `print-parts-BLOCKOUT` (they are bought parts) and either thicken the pads to ≥ 1.2 mm or delete them and represent the electrode as a material band on the tine.

---

## 7. What I did NOT check / remains open

**Did not check**
- `ds18b20_probe` and `ds18b20_boot` — explicitly excluded, AGENT ELECTRONICS owns them. `ds18b20_probe` appears in my nearest-neighbour table as a reference distance only; I made no judgement on it.
- `stillTube` and `stillTube_collar` as parts in their own right (size sourcing, wall thickness, inlet count vs `COMPONENT-SIZES.json` `stilling_well.inlet_holes = 6`, printability). I report only the interface consequence for my parts. Note for whoever owns it `[EVIDENCE]`: the model has them **solid**, Ø50 across corners × 300 mm tall, against `COMPONENT-SIZES.json` `stilling_well` = Ø100 × 1200 mm with 6 inlets — a factor ~2 in diameter and ~4 in height, plus the missing bore and the missing inlets.
- Materials/shaders, lighting, camera framing, the dimension-annotation text objects, and everything above Z = 250 except where it bore on my parts.
- Electrical: wire gauge, cable length, sealing, the M16 gland, condensation. `jsn_module` is confirmed only as a correctly-sized board envelope.
- Any claim about real-world sensor performance. I modelled geometry; I did not bench-test anything.

**Open questions**
- **Site standing-water depth: NEVER SURVEYED.** §C3 of the questionnaire is unanswered and U-06 says "Never verified on a site". The 45 mm figure I was given is an **assumption**, and the model does not even honour it (it draws 2 mm of water). `NOT MEASURED`.
- **`jsn_head` 22 × 22 × 13 mm is an UNVERIFIED ASSUMPTION with zero datasheet support.** `COMPONENT-SIZES.json` records `jsn_sr04t.probe_dia_mm` as **`"NOT FOUND in either JSN PDF - 3.0 p2 MECHANICAL DRAWING header is BLANK (no drawing)"`**. I extracted both PDFs' text this session and confirmed the only "Product Size" given is the **PCB board** — `L42*W29*H12 mm` (2.0) and `41*29*12mm` (3.0) — never the probe head. `[EVIDENCE]` **What changes if the real head is bigger:** the Ø22 → Ø20.8 relationship means the face scales with it, and a Ø30 head would give a Ø28.3 face, raising the beam footprint area by 1.85×. Height matters more for fit: the head sits at Z 299.5–312.5 with the tube rim at Z 320, so **any real head taller than 20.5 mm protrudes above the tube rim** and would need a taller collar. An industry-typical JSN-SR04T probe head is roughly Ø22 × 20–25 mm `[ASSUMPTION — datasheet is blank, NOT MEASURED]`; if that is right, the modelled 13 mm is roughly half-height and the collar is too short. **A caliper measurement of the real part is still required** (`QUESTIONNAIRE-FABRICATION.md` §D asks whether one is even owned — unanswered).
- **JSN-SR04T version ambiguity.** The model sizes the board to the **3.0** part (41×29×12); a 2.0 unit is 42×29×12. Near range differs too (200 vs 210 mm). Which version will actually be bought is not recorded.
- **Is "75 degree" a full cone or a half angle?** Not stated in either PDF. Both readings fail; the magnitude differs.
- **`bpy.data.texts` is EMPTY (0 entries) and none of my 8 objects carry a single custom property** `[EVIDENCE]`. The value→source honesty mapping is **not embedded in the .blend**. Anyone opening the file sees `jsn_head` as an unmarked Ø22×13 solid with no indication that its size is a guess and its mounting is fictional. **Recommend embedding the provenance as per-object custom properties** (`["source"]`, `["status"] = "ASSUMED|VERIFIED"`).
- **Which of my parts are still `NOT FOUND` in `COMPONENT-SIZES.json`:** the only sensor key is `jsn_sr04t`, and its `probe_dia_mm` is `NOT FOUND`. There is **no entry at all** for `soil_block`, `soil_tine_*`, `soil_pad_*` or `jsn_face` — so the entire capacitive-probe sub-assembly is undocumented in the component registry, and its dimensions (98×5×23, 80×4×0.5, 12×26×23) have **no recorded source at all** `[EVIDENCE]`.
- **Water conductivity / salinity effect on the sensors: the repo contains NO note on this.** I searched all of `documentation/round2/*.md` for `conductiv / salinity / TDS / EC / turbidity`. The only related hits are unrelated to sensing physics: `H6` is about RF metal keep-out, and the research matrix notes only that "EC captures fertiliser salinity" as a product feature argument. Nobody has written down that paddy water salinity changes the speed of sound (shifting ultrasonic calibration), or that high ionic strength raises capacitive-probe leakage and shifts its calibration curve. `[OPEN QUESTION]` — flagging it, I did not model it and `NOT MEASURED`.
- **`QUESTIONNAIRE-FABRICATION.md` §D3 asks "capacitive soil probes (how many?)"** — unanswered. Whether the real design is even a 2-tine single-depth probe is unknown.

---

## Render evidence

Cycles, **32 samples**, denoising on, `out/audit-sensors/` on the Blender box:

| file | content |
|---|---|
| `audit-sensors-01-overview.png` | both sub-assemblies, soil + water hidden |
| `audit-sensors-02-jsn-head-revealed.png` | `jsn_head` + `jsn_face` with the tube hidden, to show what exists inside |
| `audit-sensors-03-jsn-head-buried.png` | **same camera, tube + collar visible** |
| `audit-sensors-04-soil-tines.png` | tines, pads and block, soil hidden |
| `audit-sensors-05-soil-tines-vs-mudline.png` | same, with the soil slab visible |

**What they show** `[EVIDENCE]`:

- **Shot 3 is the money shot.** The camera is aimed straight at the top of the stilling tube where the probe should be, and the frame contains **one opaque pale cylinder and nothing else**. Not a hint of green resin or silver. That is what "100 % of the sensor is inside solid material" looks like — and it is also why this defect survived to the render stage: from any external viewpoint the model looks like it has a neat water sensor in a neat well.
- **Shot 2**, with the tube hidden, shows the probe exists and is correctly oriented: a small green cylinder with a silver disc on its **underside**, pointing down. The modelling intent was right. Only the enclosure is wrong.
- **Shot 4** shows the soil probe as intended: two parallel pale-green blades with a block at the outboard end. The **gold pads are almost invisible** — they are buried 2.1 mm into the 5 mm blades and protrude only 1.9 mm, so they read as a thin seam rather than as electrodes.
- **Shot 5** is the trap: with the soil slab visible, the assembly reads as "correctly buried in the field" and the 41.5 mm void is completely invisible. The defect only shows in a section, an STL slice, or the raw coordinates. **Do not trust an exterior render on this model.**

---

SENSORS VERDICT: The geometry is well-posed and symmetrically built, but the water channel is non-functional — `jsn_head` and `jsn_face` are sealed 100 % inside two solid cylinders with no bore, the 75° beam needs a ~389 mm well that no one is building, the capacitive tines float 41.5 mm below the soil rather than in it, and not one of the 8 parts has a single modelled attachment to the structure.

PARTS CLEAN: 0/8