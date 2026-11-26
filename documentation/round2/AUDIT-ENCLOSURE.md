# AUDIT — ENCLOSURE (adversarial mechanical audit)

**Auditor:** AGENT ENCLOSURE (subagent) · **Date:** 2026-10-14
**Scope (owned parts):** `enclosure`, `lid`, `nameplate`, `vent_boss`, `gland_pos`, `gland_neg`
**Artefact audited:** `/home/mitaoe/agri-grid-3d/out/agri-grid-node.blend` (Blender 4.2.9 LTS, `Read blend` 2,840,580 bytes) and `out/agri-grid-node-exploded.blend`
**Repo truth sources read this session:** `documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md`, `documentation/round2/AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md`, `AGRI-GRID-3D-MODEL-PROMPT.md`, `frontend/src/three/Enclosure.jsx`, `frontend/src/three/hardware.js`
**All scene units are MILLIMETRES. Nothing below is scaled by 1000.** Every number in sections 1–3 was produced by Blender scripts in this session; the scripts are archived at `~/agri-grid-3d/out/audit-enclosure/s{1,2,4,5,6,7,8,9}*.py`.

> **Mandate correction, stated up front.** The brief handed to me asserted *"the enclosure is a closed solid box in the model — a real enclosure must be a SHELL. Verify: is it solid or hollow? This is the single most important finding."*
> **[EVIDENCE] That assertion is FALSE.** The `enclosure` mesh is a single connected 2-manifold face-shell of 12 faces with 0 boundary edges and 0 non-manifold edges: a correct open-top tub with 2.5 mm walls and a 1,179,938 mm³ cavity. It is not solid. I report what I measured, not what I was told to find.

---

## 0. Method (what "measured" means here)

| Method | What it proves |
|---|---|
| `matrix_world @ v.co` per vertex, min/max | true world AABB in mm (no `dimensions`, which is pre-rotation) |
| bmesh `calc_volume(signed=True)` after baking `matrix_world` | material volume in mm³; also the solid/void test (inner shells carry inverted normals and subtract) |
| Connected-component analysis over face adjacency | number of face-shells → open tub (1) vs outer skin + sealed internal void (2) |
| Blender `BOOLEAN` modifier, solver `EXACT`, transforms baked, volumes re-verified post-`transform_apply` | **true** intersection volume; AABB overlap alone is reported separately because it is misleading here |
| Raw `mesh.vertices` / `polygons` dump | primitive identity, local bbox, face normals, coplanarity |
| `bpy.data.texts`, `obj.keys()`, collection membership, FONT `.body` | provenance and coverage |
| Cycles, 32 samples, 8 threads, `nice -n 10` | the two renders in section 5 |

---

## 1. Verdict table

Positions are world mm. Sizes are world AABB `W×D×H`.

| part | exists | position (mm) | size (mm) | polys / tris | material volume (mm³) | verdict | one-line defect |
|---|---|---|---|---|---|---|---|
| `enclosure` | YES | centre (0, 0, 600) | 160 × 110 × 75 | 12 / 28 | 140,063 | **FAIL** | 2.5 mm rim land vs F3's 8 mm minimum; zero bosses, zero screw holes, zero gland holes, zero mast hole. |
| `lid` | YES | centre (0, 0, 637.5) | 166 × 116 × 11 | 12 / 24 | 59,912 | **FAIL** | drives its 2.5 mm base slab clean through the full 2.5 mm enclosure wall (3,312.5 mm³); 92.8 % of its top face is a z-fighting coplanar pair rendering **black**. |
| `nameplate` | YES | centre (0, 0, 649) | 46 × 1 × 15 | 6 / 12 | 690 | **FAIL** | wrong axis: built as a 46 × 15 card standing on edge with 1 mm thickness across the box mid-plane; 13.5 mm proud of the lid, **0.0 mm³ contact** with it. |
| `vent_boss` | YES | centre (50, 0, 637.5) | 8 × 8 × 2 | 34 / 68 | 100 | **FAIL** | floats in mid-air inside the lid's sealed void — **0.0 mm³ contact with any material**; wrong axis (barrel across the face, not through it); sits in the sealing plane. |
| `gland_pos` | YES | centre (+48, 0, 559.5) | 8 × 8 × 6 | 34 / 68 | 300 | **FAIL** | Ø8 stub = 50 % of the F6 M16 thread; no panel hole; **0.00 mm engagement** (tangent), axis across the underside not through it. |
| `gland_neg` | YES | centre (−48, 0, 559.5) | 8 × 8 × 6 | 34 / 68 | 300 | **FAIL** | as `gland_pos`. Genuinely mirrored in X (PASS on that one sub-test). |

**`PARTS CLEAN: 0/6`.** The only sub-assertion in my scope that passes is that `gland_neg` is a true mirror of `gland_pos` (x = −48.000 vs +48.000, `|x_pos + x_neg| < 1e-9`).

### 1a. Coverage against the master table

| master row | my part | in the .blend? | row status in master table | gap |
|---|---|---|---|---|
| E1 enclosure W×H×D 180 × 200 × 140 ABS IP67 | `enclosure` | yes, at **160 × 110 × 75 grey** | `DERIVED` | model does not implement E1 at all |
| E2 wall 3.0 mm (2.0–4.0) | `enclosure`, `lid` | yes, at **2.50 mm** | `PARTIAL` | 83 % of nominal |
| F1 lid gasket, continuous 70-shore silicone | *(none)* | **ABSENT from the .blend** | `DERIVED` | no gasket object exists in either .blend |
| F2 O-ring groove depth/width | *(none)* | **ABSENT** | `OPEN` | — |
| F3 gasket land 8 / **10** / 14 mm | `enclosure` rim | **2.50 mm** | `OPEN` | **4.0× too narrow** |
| F4 M3 SS304 fastener + brass insert | *(none)* | **ABSENT** | `DERIVED` | no boss, no hole, no insert |
| F5 max unsupported gasket span ≤ 150 mm | *(none)* | seal run is **160 mm** | `OPEN` | 10 mm over |
| F6 M16 nylon IP67 cable gland | `gland_pos/neg` | **Ø8 × 6 mm** | `DERIVED` | wrong size class |
| F7 gland panel-hole Ø / body length | *(none)* | **no hole exists** | `OPEN` | — |
| F8 one round top-mounted ePTFE vent, ≥30 mm from lid edge | `vent_boss` | Ø8 × 2, **4.5 mm below lid top** | `DERIVED` | not top-mounted, no hole |
| F9 vent membrane area | *(none)* | not modelled | `OPEN` | — |
| F11 sealing stack-up drawing | *(none)* | not modelled | `OPEN` | — |

### 1b. `AGRI_DIMENSIONS` / embedded provenance — CONFIRMED as absent

- `[EVIDENCE]` `bpy.data.collections["AGRI_DIMENSIONS"]` has **48 members, all `dim_*` FONT/leader objects**. **None of my 6 parts is in it.**
- `[EVIDENCE]` `enclosure` and `lid` do have annotation objects (`dim_enclosure`, `dim_lid` + h/v leaders). `nameplate`, `vent_boss`, `gland_pos`, `gland_neg` have **no dimension annotation at all**.
- `[EVIDENCE]` `len(bpy.data.texts) == 0` — **confirmed empty**. The value→source mapping is **not embedded in the .blend**.
- `[EVIDENCE]` `obj.keys()` returns `[]` on all 6 parts — **no custom properties**. `bpy.data.libraries == []`, `bpy.data.images` holds only `Render Result`. **No external datasheet link exists.**
- The only provenance in the whole file is two human-readable strings:
  - `dim_enclosure` → `'IP65 junction box   160.0 x 75.0 x 110.0 mm'`
  - `dim_lid` → `'Lid  (+3 mm overhang)   166.0 x 11.0 x 116.0 mm'`

  **[DESIGN RECOMMENDATION]** The model *self-declares IP65*. Any judge-facing slide that calls this IP67 contradicts the artefact's own annotation string.

---

## 2. Position & orientation (all measured)

| part | world AABB x | y | z | rotation | scale | notes |
|---|---|---|---|---|---|---|
| `enclosure` | −80.00 … 80.00 | −55.00 … 55.00 | 562.50 … 637.50 | (1.571, 0, 0) | (160, 75, 110) | cavity 565.00 … 637.50 → **open at the top** |
| `lid` | −83.00 … 83.00 | −58.00 … 58.00 | 632.00 … 643.00 | (1.571, 0, 0) | (166, 11, 116) | 2 connected face-shells (6 + 6) |
| `nameplate` | −23.00 … 23.00 | −0.50 … 0.50 | 641.50 … 656.50 | (1.571, 0, 0) | (46, 15, 1) | thin axis is **Y**, not Z |
| `vent_boss` | 46.00 … 54.00 | −4.00 … 4.00 | 636.50 … 638.50 | (1.571, 0, 0) | (1, 1, 1) | thin axis is **Y** |
| `gland_pos` | 44.00 … 52.00 | −4.00 … 4.00 | 556.50 … 562.50 | (1.571, 0, 0) | (1, 1, 1) | barrel axis **Y** |
| `gland_neg` | −52.00 … −44.00 | −4.00 … 4.00 | 556.50 … 562.50 | (1.571, 0, 0) | (1, 1, 1) | barrel axis **Y** |

- **Is the lid above the enclosure? YES.** `lid` bottom 632.00 vs `enclosure` rim 637.50 — it is above by centre, and overhangs 3.00 mm/side in X and Y. **But it is not *on* it — see section 3.**
- **Glands on opposite faces? NO — opposite ends of the *same* face.** Both sit at z 556.50…562.50, i.e. wholly on the **underside**. `gland_neg` **is** genuinely mirrored (x = −48.000 vs +48.000). Centre spacing 96.00 mm, face-to-face gap 88.00 mm, edge-to-wall 28.00 mm. F6's ≥12 mm gland-to-gland spacing **PASSES**.
  - `[ENGINEERING INFERENCE]` Two glands on one face is defensible (one trunk, one spare), but the prompt that generated the model (`AGRI-GRID-3D-MODEL-PROMPT.md` §4.8) asked for exactly this, so the model is faithful to a weak prompt line, not to F6's intent.
- **Their barrel axis is wrong.** The base mesh cylinder's local +Z maps to world **Y** for every rotated part. A gland on the underside must have its axis along **−Z**. As built, each gland is a Ø8 cylinder lying *across* the underside with its flat end caps facing ±Y — it cannot pass a cable through anything.
- **`vent_boss` is on no face at all.** (50, 0, 637.5) is 28 mm inboard of the +X outer wall and directly above the cavity — i.e. over open air in the rim plane. It is 29.0 mm from the lid's X edge (F8 asks ≥30 mm; 1 mm short) and 54.0 mm from the Y edge.
- **Is `vent_boss` on a face with no other feature? In plan, yes.** Its 46–54 × ±4 footprint clears `nameplate` (x ±23) and `antenna_base` (x 58.86…73.14, y −33.16…−18.84) with ≥4.9 mm and ≥14.9 mm respectively. The placement decision is sound; the geometry is not.

---

## 3. Interference table

### 3a. AABB overlap among my 6 parts

| A | B | AABB overlap box (mm) | AABB volume (mm³) | penetration depth per axis (mm) | **TRUE boolean intersection (mm³)** |
|---|---|---|---|---|---|
| `enclosure` | `lid` | 160.00 × 110.00 × 5.50 | 96,800 | x 160.00 · y 110.00 · z **5.50** | **3,312.50** |
| `lid` | `vent_boss` | 8.00 × 8.00 × 2.00 | 128 | x 8.00 · y 8.00 · z 2.00 | **0.00** |
| `enclosure` | `vent_boss` | 8.00 × 8.00 × 1.00 | 64 | x 8.00 · y 8.00 · z 1.00 | **0.00** |
| `lid` | `nameplate` | 46.00 × 1.00 × 1.50 | 69 | x 46.00 · y 1.00 · z 1.50 | **0.00** |
| `enclosure` | `gland_pos` | — | 0 | coincident on **z** (0.00) | **0.00** |
| `enclosure` | `gland_neg` | — | 0 | coincident on **z** (0.00) | **0.00** |
| `nameplate` | `vent_boss` | — | 0 | separated (z gap −3.00) | 0.00 |
| `nameplate` | `enclosure` | — | 0 | separated (z gap −4.00) | 0.00 |
| `lid` | `gland_pos` | — | 0 | separated (z gap −69.50) | 0.00 |
| `lid` | `gland_neg` | — | 0 | separated (z gap −69.50) | 0.00 |
| `gland_pos` | `gland_neg` | — | 0 | separated (x gap 88.00) | 0.00 |

**The AABB column is not the defect list.** For `vent_boss` and `nameplate` the AABB lies inside the lid's *sealed void*, so the true intersection is **zero** — they touch nothing at all. Only `lid` × `enclosure` is a real clash.

### 3b. The one real interference, exactly

`[EVIDENCE]` **`lid` ∩ `enclosure` = 3,312.50 mm³.**

- Cross-check: enclosure wall ring cross-section = 160×110 − 155×105 = **1,325 mm²**; the lid's 2.5 mm base slab bites **2.5 mm** into it → 1,325 × 2.5 = **3,312.5 mm³**. Exact.
- **Penetration depth: 2.5 mm into a 2.5 mm wall = 100 % of wall thickness**, i.e. a full-thickness slot cut right around the rim, located **5.50 mm below the enclosure's rim plane** (lid underside z = 632.00, rim z = 637.50).
- **There is no gap and no seat.** Section 6 measures the fit explicitly.

### 3c. Clashes with objects outside my ownership (reported, not fixed)

| my part | other object | true intersection (mm³) | reading |
|---|---|---|---|
| `enclosure` | `pole` (Ø32 mast) | **1,997.70** | 32-gon area 799.1 mm² × 2.5 mm — the mast passes straight through the floor. **No mast clearance hole exists.** |
| `enclosure` | `shield` (battery shield 55×22×30) | **2,420.00** | 55 × 22 × 2.0 — the battery shield is driven 2 mm through the cavity floor. |
| `lid` | `antenna_whip` | **449.50** | whip base z 639.00 is inside the lid slab. |
| `lid` | `cell_label` | **39.60** | — |
| `enclosure`/`lid` | 8 × `dimlead_*` planes | 0.60 each | annotation leader lines buried in the geometry they annotate; they z-fight in the dimensions render. Cosmetic only. |

---

## 4. Interlock / mechanical integrity — proven by measurement

### 4a. Lid seating: gap or interference?

| measurement | value |
|---|---|
| enclosure rim plane | z = **637.50** |
| lid underside plane | z = **632.00** |
| **seating gap** | **−5.50 mm (negative ⇒ there is no gap; the parts interpenetrate)** |
| lid overhang | 3.00 mm/side in X, 3.00 mm/side in Y |
| lid outer skirt inner face | x = ±80.50 / y = ±55.50 (1.00 mm radial clearance off the box walls) |

`[EVIDENCE]` **There is no lip, no spigot, no rebate, no tongue-and-groove, and no seating face.** The lid is a 2.5 mm slab whose bottom plane sits 5.5 mm *below* the rim it is supposed to land on, and it shears through the enclosure's entire wall thickness all the way round.

### 4b. Missing features — each with the measurement that proves absence

| feature required for an IP67 box a farmer can open with one screwdriver | present? | proof |
|---|---|---|
| Screw bosses (4× M3, F4) | **NO** | enclosure is 12 faces: 5 outer walls + 1 rim annulus + 5 inner cavity walls + 1 rim strip. Zero bosses. |
| Brass M3 inserts (F4) | **NO** | same; 0 features between x ±77.5 |
| Screw holes / counterbores | **NO** | enclosure is a closed 2-manifold with 0 boundary edges; a hole would create a boundary or a separate shell. Both absent. |
| O-ring groove (F1/F2) | **NO** | no gasket object in either .blend; lid face census has no groove faces |
| Gasket land ≥ 8 mm (F3) | **NO** — 2.50 mm | rim annulus = 160×110 − 155×105 = **1,325 mm²** total, split across 4 sides ⇒ **2.50 mm land** |
| Gland panel holes (F7) | **NO** | gland ∩ enclosure = **0.00 mm³** and the gland top face is *exactly* coincident with the enclosure floor plane z = 562.50 |
| Mast clearance hole (Ø32 + clearance) | **NO** | `enclosure` ∩ `pole` = **1,997.70 mm³** |
| Vent hole in lid | **NO** | `lid` ∩ `vent_boss` = **0.00 mm³**; the boss never touches the lid skin |
| Lid lip / plug | **NO** | lid skirt is a 2.5 mm rim with 1.00 mm radial clearance, i.e. a cap that falls off |
| Separate battery compartment (E1 rationale) | **NO** | cavity is one undivided 155 × 105 × 72.5 mm void |

**Poly budget:** my 6 parts total **132 polygons**. A real IP67 ABS enclosure with 4 bosses, 4 tapped holes, a continuous O-ring groove, 2 gland holes, a vent hole and a mast hole is **>1,500 polygons** `[ENGINEERING INFERENCE]`. The model is at ~9 % of the topology required.

### 4c. The gasket cannot physically fit — arithmetic

`[EVIDENCE + ENGINEERING RANGE]`

- Rim mid-line is 157.5 × 107.5 mm ⇒ seal-run perimeter **P = 530.0 mm** (square corners).
- For cord Ø *d*: groove depth ≈ **0.75 d** (≈25 % squeeze on a 70-shore ring) and groove width ≈ **0.95 d** `[ENGINEERING RANGE — ISO 3601 / AS568 practice; I did not read a ring datasheet this session]`.

| cord | required groove depth | required groove width | fits a 2.50 mm land? |
|---|---|---|---|
| Ø3.0 | 2.25 mm | 2.85 mm | no — **0.35 mm short** |
| Ø3.5 | 2.62 mm | 3.32 mm | no — **0.82 mm short** |
| Ø4.0 | 3.00 mm | 3.80 mm | no — **1.30 mm short**, and 0.50 mm deeper than the whole rim |
| Ø5.0 | 3.75 mm | 4.75 mm | no — **2.25 mm short** |

- Nearest standard ring to P = 530 mm is **Ø168 × 4.0 cord** (P = 527.8 mm).
- **F3 nominal land 10 mm ⇒ the modelled rim is 7.5 mm short on every side.**
- **F5 max unsupported span ≤ 150 mm ⇒ the modelled seal run is 160 mm, i.e. 10 mm over**, with no bosses to interrupt it.
- A 3.0 mm groove cannot be cut into a 2.5 mm rim without breaking through the top of the wall.

**Conclusion: even if a silicone ring were magically placed on this rim, there is nowhere for it to go. The seal cannot be designed onto this geometry.**

---

## 5. IP67 feasibility — can this geometry ever reach IP67?

### Short answer: **NO, not as modelled, and not without adding seven absent features.**

### 5a. Provenance of the conflict — which revision my parts match

`[EVIDENCE]` **My parts match the 160 × 110 × 75 mm grey IP65 prompt BOM, not master-table E1.**

| source | what it says | file path |
|---|---|---|
| Original prompt BOM | `IP65 junction box — Grey ABS 160 × 110 × 75 mm, lid + gasket + 2 cable glands` | `AGRI-GRID-3D-MODEL-PROMPT.md:90` |
| Prompt component table row 12 | `IP65 waterproof junction box · Enclosure.jsx · 160 × 110 × 75 · Grey ABS` | `AGRI-GRID-3D-MODEL-PROMPT.md:107` |
| Prompt §4.8 | `Box 160 × 110 × 75, grey ABS #D8DBDE` | `AGRI-GRID-3D-MODEL-PROMPT.md:188` |
| Web model registry | `id:'enclosure', name:'IP65 junction box', dims:{w:160,h:110,d:75}, source: SOURCES.prompt` | `frontend/src/three/hardware.js:195-202` |
| The .blend itself | `dim_enclosure` FONT = `'IP65 junction box 160.0 x 75.0 x 110.0 mm'` | measured |
| Master table E1 | `Enclosure external W×H×D — 180 × 200 × 140 — ABS IP67 — DERIVED` | `documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md:104` |

The repo already logs this as a known live conflict and declares the prompt the authority for what is *modelled* (`frontend/src/three/hardware.js:561-562`: *"Two live revisions… the smaller grey box is drawn and the white IP67 box is NOT."*). I confirm that is accurate. **[EVIDENCE]** E1's 180 × 200 × 140 appears **nowhere** in the .blend.

### 5b. What breaks if E1 is the right answer (quantified)

| quantity | modelled 160 × 110 × 75 | E1 180 × 200 × 140 | delta |
|---|---|---|---|
| outer volume | 1,320,000 mm³ | 5,040,000 mm³ | **3.82×** |
| cavity at 3.0 mm walls | 1,105,104 mm³ (1,105 cm³) | 4,523,304 mm³ (4,523 cm³) | **4.09×** |
| cavity as actually built (2.5 mm walls) | 1,099,000 mm³ (1,099 cm³) | — | — |
| lid footprint | 166 × 116 mm | 186 × 206 mm at the modelled 3 mm overhang | **206 > 200 mm ⇒ does NOT fit a 200 mm bed** |
| print height / layers @0.2 mm | 75 mm / **375 layers** | 140 mm / **700 layers** | +87 % |
| shell material | 140,063 mm³ | ≈ 516,700 mm³ | **3.69×** |
| gland size class | Ø8 stub | M16 nylon IP67 (F6) | 2× |
| colour | grey, base colour linear (0.847, 0.859, 0.871) | **white** per DD-05, absorptance 0.14 | frozen thermal decision broken |
| IP claim | **IP65** (3-bar spray) | **IP67** (30-min immersion) | different test, different product |

`[DESIGN RECOMMENDATION]` The single hardest consequence is the **print bed**: a 180 × 200 mm box plus any lid overhang exceeds 200 mm in the 206 mm direction. E1 and a 200 mm FDM printer are mutually exclusive without splitting the box or specifying a ≥250 mm bed.

`[DESIGN RECOMMENDATION]` E1's *reason* — a separate battery compartment — is unachievable in the modelled tub: a bulkhead costs 2 × 2.5 mm of wall plus a sealing interface, leaving 67.5 mm of the 72.5 mm cavity height for two Ø18 × 65 mm cells laid horizontally. Tight, not impossible, but it must be drawn, not assumed.

### 5c. What breaks if the modelled IP65 box is the right answer

DD-05 (white enclosure), DD-06 (IP67 ePTFE breather + desiccant) and every row E1/E2/F1–F11 become **unbuildable without redesign**. A grey IP65 ABS box that passes a 3-bar spray jet cannot be described as IP67 in front of a judge, and the .blend's own annotation string says `IP65`.

### 5d. Geometric proof that IP67 is unreachable

IP67 requires a **continuous compressed seal** plus **every discontinuity closed**. Against the measured geometry:

| IP67 requirement | measured state | verdict |
|---|---|---|
| continuous gasket groove | absent | **FAIL** |
| land ≥ 8 mm (F3) | 2.50 mm | **FAIL, 4.0× short** |
| groove ≥ 3.0 mm deep for a Ø4 ring | 0 mm groove, 2.50 mm rim | **FAIL** |
| fastener preload to hold the lid down (F4) | 0 fasteners | **FAIL** |
| lid spigot that centres and compresses | none; 5.50 mm interpenetration | **FAIL** |
| cable entries sealed by glands | glands touch the wall with **0.00 mm engagement**, no hole, Ø8 vs M16 | **FAIL** |
| vent is itself IP67-rated, top-mounted | Ø8 × 2 disc floating, 0.0 mm³ contact, barrel axis sideways, in the sealing plane | **FAIL** |
| unsupported span ≤ 150 mm (F5) | 160 mm | **FAIL** |
| mast penetration sealed | Ø32 pole straight through the floor, 1,997.7 mm³ | **FAIL** |
| wall 3.0 mm (E2) | 2.50 mm | **WARN** |

**Nine of eleven fail outright. There is no gasket, no compression source, no fastener, and no sealed cable entry. This geometry has no path to IP67.**

> The project's own DECISIONS doc states *"IP67 is a 30-minute cold-water dip under a 2 kPa vacuum"* (`AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md:269`). I did **not** perform any ingress test — `NOT MEASURED`. I am asserting only that the *geometry* provides no sealing mechanism, which is provable from the mesh alone.

### 5e. The two models also disagree with each other

`[EVIDENCE]` The web model has things the .blend lacks and vice-versa:

| feature | `.blend` | `Enclosure.jsx` (web) |
|---|---|---|
| gasket | **absent** | **present** — `boxGeometry args={[W*1.004, cm(RENDER.lidSeamMm), DEPTH*1.004]}`, `matProps('silicone')`, commented *"gasket bead at the seam: the IP65 seal. F2 groove geometry is NOT STARTED."* |
| body | open-top shell, 2.5 mm walls | `boxGeometry` — a **solid** box, made see-through by a `shell` opacity prop |
| vent placement | rim plane, 4.5 mm under the lid | `[D.w/2 − ventInsetMm, H/2 − lidSeamMm, 0]` — on the top face |
| gland placement | y-axis barrels, tangent | `rotation={[Math.PI/2,0,0]}` on the bottom face |

The prompt required a gasket (`AGRI-GRID-3D-MODEL-PROMPT.md:190`: *"Gasket: a thin torus-ish ridge around the lid seam"*). **The .blend silently dropped it; the web model kept it.** Two artefacts claiming to be the same node disagree about whether the product has a seal.

---

## 6. Printability

### 6a. Is the enclosure solid or hollow? (the brief's headline question)

`[EVIDENCE]` **It is a SHELL — a correct open-top tub.**

- Connected face-shells: **1** (12 faces). A closed solid would be 1 shell with no annulus; a solid-plus-encapsulated-void would be 2.
- World Z planes present: `562.5, 565.0, 637.5` — outer floor 562.5, inner floor **565.0**, rim at 637.5. The cavity is **565.0 → 637.5**, open to atmosphere.
- Material volume 140,063 mm³ vs outer envelope 1,320,000 mm³ ⇒ cavity **1,179,938 mm³ = 1,180 cm³**.
- Walls: X 2.50 / 2.50 mm, Y 2.50 / 2.50 mm, floor 2.50 mm, no ceiling. 0 boundary edges, 0 non-manifold edges.

**The lid is the opposite case and it is broken.** `[EVIDENCE]` `lid` has **2** connected face-shells (6 + 6 faces) = outer skin + a *separate* internal void. The face census:

```
centre=( 0.00, 0.00, 632.000) normal=(0,0,-1)   <- outer underside
centre=( 0.00, 0.00, 634.500) normal=(0,0,+1)   <- void floor  (= lid's only real "skin" above the slab)
centre=(-83.00,0.00, 637.500) normal=(-1,0,0)   perimeter skirt
centre=( 0.00, 0.00, 643.000) normal=(0,0,+1)   <- OUTER TOP SKIN
centre=( 0.00, 0.00, 643.000) normal=(0,0,-1)   <- VOID CEILING, SAME PLANE
```

**Two coplanar, oppositely-facing faces occupy the identical plane z = 643.000.** Coincident area = 161 × 111 = 17,871 mm² of the lid's 19,256 mm² top face = **92.8 %**. That is the black rectangle in R1. Consequences: it z-fights, it renders black, and it is a degenerate zero-thickness region no slicer handles predictably.

### 6b. Numbers

| part | Z height | layers @0.2 mm | material volume | ABS mass `[PROTOTYPE ASSUMPTION ρ=1.04 g/cm³]` | bed |
|---|---|---|---|---|---|
| `enclosure` | 75.00 mm | **375** | 140,063 mm³ (140.1 cm³) | ≈ 146 g | 160 × 110 — fits 200 mm |
| `lid` | 11.00 mm | **55** | 59,912 mm³ (59.9 cm³) | ≈ 62 g | 166 × 116 — fits 200 mm |
| `nameplate` | 15.00 mm | 75 | 690 mm³ | ≈ 0.7 g | fits |
| `vent_boss` | 2.00 mm | 10 | 100 mm³ | ≈ 0.1 g | fits |
| `gland_pos` | 6.00 mm | 30 | 300 mm³ | ≈ 0.3 g | fits |
| `gland_neg` | 6.00 mm | 30 | 300 mm³ | ≈ 0.3 g | fits |

`[EVIDENCE]` 2.5 mm wall = **6.25 extrusion widths** at a 0.4 mm nozzle (4.17 at 0.6 mm). `[ENGINEERING INFERENCE]` A 6-perimeter wall prints watertight on a well-tuned machine, so the **tub itself is print-viable** — its problem is sealing, not printing. `[ASSUMPTION]` Print time: **NOT MEASURED**; I did not run a slicer.

**Watertight-looking?**
- `enclosure`: **yes** — 1 connected shell, 0 boundary edges, 0 non-manifold edges. Slicer-safe.
- `lid`: **no** — the 92.8 % coplanar face pair is degenerate. The lid is also a *tray opening upward* (its 2.5 mm slab faces down, its recess faces the sky), which is backwards for a cap on an open-top box.
- **Print order is unspecified.** The model gives no orientation metadata (`obj.keys()` empty on all 6). `[DESIGN RECOMMENDATION]` Print the tub **open-side-up** (no support) and the lid **recess-down**.

---

## 7. What a judge sees — Cycles renders

Rendered this session, **Cycles, 32 samples, denoised, 1400 × 1050, 8 threads, `nice -n 10`**, box geometry only (dimension annotations hidden for a clean read):

- **`/home/mitaoe/agri-grid-3d/out/audit-enclosure/R1_enclosure_stack_hero.png`** (1.36 MB)
- **`/home/mitaoe/agri-grid-3d/out/audit-enclosure/R2_lid_lifted_no_gasket.png`** (1.39 MB)

**R1 — lid on, assembled.** A clean light-grey box with a 3 mm lid overhang and a crisp horizontal seam. Across 92.8 % of the lid's top face there is a **solid black rectangle**. A small pale tab stands 13.5 mm proud near the far edge — that is the `nameplate`, standing on edge like a fin. **No vent is visible anywhere. No boss, no screw, no seam detail, no cable exit is visible on any face.** A judge sees a blank grey box with a black hole in its lid.

**R2 — lid lifted 60 mm.** This is the shot that ends the argument. The lid is revealed as an **upward-opening tray** whose inside is the same black coincident-face artifact. The enclosure below is a **bare, featureless tub**: flat 2.5 mm walls, a razor-thin 2.5 mm rim, **not one screw boss, no gland boss, no vent hole, no battery compartment**. The `vent_boss` appears as a small grey disc **floating in mid-air** near the far wall, ~1 mm below the rim, touching nothing. There is **no gasket** anywhere — lifting the lid reveals bare plastic against bare plastic, which is precisely what a 2.5 mm land with no groove must look like.

`[DESIGN RECOMMENDATION]` Ship R2, not R1. R1 reads as a finished product; R2 is the truth, and a judge who asks "what holds the lid down?" gets the answer in one image.

---

## 8. Prioritised fix list

| # | what to build | dimension | why (measured) |
|---|---|---|---|
| **1** | **Rebuild the `lid` so its coincident top faces no longer coincide — or rebuild it as a real downward cap.** | delete the void ceiling at z = 643.000; flip the lid 180° so the recess faces down | **92.8 % of the visible lid top renders black** and the geometry is degenerate. Cheapest possible fix, worst possible optics. Also removes the lid ∩ enclosure interpenetration if you add a real spigot. |
| **2** | **Cut a continuous O-ring groove and widen the gasket land.** | land **10.0 mm** (F3 nominal), groove **3.80 mm wide × 3.00 mm deep**, for a **168 × 4.0 cord** (P = 527.8 mm vs required 530.0 mm) | Modelled land is **2.50 mm — 4.0× too narrow**. A Ø4 cord needs a 3.80 mm groove; the rim cannot even hold it, let alone a 3.00 mm depth. Without this, IP67 is unreachable. |
| **3** | **Add 4 screw bosses with M3 heat-set inserts and matching clearance holes.** | bosses **Ø7.0 mm outer, 11.0 mm tall**, on a **140 × 90 mm** pattern (10 mm inboard of the walls per F4's 8 mm edge rule) | **0 bosses, 0 holes, 0 inserts exist.** A lid with no fastener is a lid that lifts off in the first monsoon wind. Also breaks the 160 mm seal run into spans under F5's 150 mm limit. |
| **4** | **Add a lid spigot / seating lip so the lid lands on the rim instead of through it.** | spigot **2.0 mm proud, 0.2 mm clearance per side**, inset **12.0 mm** from the outer wall; lid underside raised to **z = 637.50 + 0.20 clearance** | Lid underside is **5.50 mm below** the rim and cuts **2.5 mm (100 % of wall thickness)** through a 1,325 mm² ring — **3,312.5 mm³**. There is currently no seating face and no gap. |
| **5** | **Re-site and re-size the vent, and give it a hole.** | Ø**6.0 mm** through-hole in the lid top at **30 mm inboard of the lid edge**, vent boss **Ø12 × 3 mm** proud of the top face, axis **Z** | `vent_boss` has **0.0 mm³ contact with any material**, sits **4.5 mm below** the lid top, its barrel axis is **Y** (sideways), and it is at **29.0 mm** from the lid edge vs F8's 30 mm. It is currently invisible and uninstallable. |
| 6 | Size the glands to F6 and cut real panel holes. | **M16 nylon IP67**, panel hole per the gland datasheet (F7 is `OPEN` — do not invent), 96 mm spacing (keep) | Modelled Ø8 × 6 stub is **50 % of the M16 thread diameter**, engages the wall by **0.00 mm**, and has **no hole** behind it. Ø8 is the right order for an M8 gland, not the trunk F6 specifies. |
| 7 | Raise wall thickness to E2 nominal. | **3.0 mm** all round (currently 2.50) | 2.50 mm is **83 % of E2 nominal** and **0.50 mm too thin** for the 3.00 mm groove of fix #2. Also gives the mast penetration and gland bosses material to live in. |
| 8 | Cut the mast clearance hole. | **Ø34 mm** for the Ø32 pole, with a bonded gasket or a boss collar | `enclosure` ∩ `pole` = **1,997.70 mm³** — the Ø32 mast passes straight through the floor. This is an unsealed Ø32 hole in an IP67 box. |
| 9 | Resolve 160×110×75 vs 180×200×140 **in writing**, in one place. | — | Both the .blend and the web model silently implement the prompt BOM; E1 is documented but not built (`hardware.js:561-562`). **A 180 mm-wide E1 box plus a 3 mm lid overhang is 186 × 206 mm and will not fit a 200 mm bed.** Decide before any of the above is drawn. |
| 10 | Embed the value→source mapping in the .blend. | one `bpy.data.texts` block, one custom property per part | `len(bpy.data.texts) == 0`, `obj.keys() == []` on all 6 parts. **There is no machine-readable provenance in the file at all** — only two human-readable FONT strings, one of which says `IP65`. |

---

## 9. What I did NOT check / remains open

**Not measured by me:**
1. **No ingress test of any kind.** No IP65 spray, no IP67 dip, no leak check. All IP statements are geometry arguments only.
2. **No slicer run.** Print time, supports, brim, warping, and actual watertightness of a printed part: `NOT MEASURED`. Layer counts are arithmetic (Z ÷ 0.2 mm), not slicer output.
3. **ABS density 1.04 g/cm³** used for the mass column is `[PROTOTYPE ASSUMPTION]`. I did not look it up.
4. **O-ring groove depth/width factors (0.75 d, 0.95 d)** are `[ENGINEERING RANGE]` from ISO 3601 / AS568 practice. I did not read a ring datasheet or an ISO standard this session. F2 in the master table is itself `OPEN`.
5. **M16 gland envelope figures** (~20 mm thread, 24 mm hex, 22–26 mm dome) are `[ENGINEERING INFERENCE]`. F7 is `OPEN` and I did not read a gland datasheet.
6. **I did not verify that 168 × 4.0 is a stocked size.** I computed the ID that fits P = 530.0 mm and named the nearest standard-looking candidate.
7. **Solar absorptance, condensation rate, and the thermal argument behind DD-05** are outside geometry and were not modelled or measured.
8. **Gore / ePTFE vent pricing, lead time, membrane area** — F9 is `OPEN` in the master table and the vent is quote-only. I did not price it.
9. **I did not audit the solar bracket, antenna bulkhead, stilling tube, or wiring penetrations** — not my parts.
10. **Material specular/metallic/clearcoat values and the render colour pipeline** were not compared against a physical ABS sample. The black lid artefact is geometric (measured coplanar faces), not a colour-management issue — but I did not rule colour management out as a *second* contributor.
11. **I did not open `agri-grid-node.glb/.obj/.fbx/.stl`** to confirm the exporters preserved the geometry. I audited the `.blend` only. `[OPEN QUESTION]` whether the degenerate coplanar lid survives the glTF export is unverified.
12. **No concurrency check** on the `.blend` — I ran Blender read-only with `nice -n 10` and wrote only to `~/agri-grid-3d/out/audit-enclosure/`. I never saved over the source file. Whether another agent is writing to that `.blend` concurrently: `NOT CHECKED`.

**Open questions I could not resolve:**
13. **Which revision is authoritative?** `hardware.js:561-562` says "the prompt is the authority for the node being modelled" and admits "which revision ships is not documented". That is a project decision, not a measurement. I cannot settle it.
14. **Was the gasket dropped deliberately?** The prompt asked for it; the web model has it; the `.blend` does not. Nothing in the file records the decision.
15. **Is `vent_boss` intended to belong to the lid or to the enclosure?** In `agri-grid-node-exploded.blend` it drops with the enclosure (z 402 + 37.5 = 439.5) while the lid stays at 637.5 — so it is authored as an *enclosure* feature, yet F8 calls it lid-mounted. Nobody recorded the intent.
16. **Should the enclosure have been modelled hollow at all?** It is, correctly. But with 0 bosses and 0 holes, "hollow" currently buys nothing — I could not determine whether a hollow tub was a deliberate step or a leftover.

---

**ENCLOSURE VERDICT: The six parts exist and are measured, but the assembly is a 2.5 mm-walled bare tub with no gasket, no groove, no bosses, no holes and no fasteners, the lid drives 2.5 mm (its full wall thickness) through the enclosure rim with 92.8 % of its top face z-fighting to black, and the vent and nameplate float with literally 0.0 mm³ of contact — so this geometry has no mechanism by which it could ever reach IP67, and it self-declares "IP65" in its own annotation string.**

**PARTS CLEAN: 0/6**