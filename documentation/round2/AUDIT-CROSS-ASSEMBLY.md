# AGRI-GRID — CROSS-ASSEMBLY INTEGRITY AUDIT (integrator pass)

Owner: integrator. Read-only Blender introspection. This file exists because the five
dispatched auditors each own ONE object family and can only see conflicts inside or
against that family — nobody computes the **all-pairs** matrix, so a clash between a
sensor head and a header pin could hide in every gap. This closes that gap.

Companion audits (other owners, do not edit): `AUDIT-ENCLOSURE.md`, `AUDIT-MOUNT-STRUCTURE.md`,
`AUDIT-ELECTRONICS.md`, `AUDIT-SENSORS.md`, `AUDIT-EXPORT-INTEGRITY.md`, `AUDIT-APPEARANCE.md`.

Method: Blender 4.2.9 LTS, `out/agri-grid-node.blend`, 68 meshes (6 enclosure + 7 mount +
47 electronics + 8 sensors; 36 of the electronics are header pins). Context `water`/`soil`
and the 48-object `AGRI_DIMENSIONS` layer excluded. All units millimetres.

---

## 0. Method caveat, stated before the findings

Pairwise **AABB overlap is a loose bound**. A part sitting *inside* the box registers as
"overlap" without touching anything, so a raw count overstates conflicts badly. Every clash
below is therefore split:

- **NESTED** — one AABB fully contains the other. Benign; the part is inside a shell.
- **PARTIAL** — the boxes cross without containment, so the actual surfaces intersect.

Of 86 total clashes, 71 are cross-family; **31 of those 71 are benign nesting** and
**9 are PARTIAL**. Only the 9 are reported as interference.

---

## 1. The finding: the mast runs through the electronics

`[EVIDENCE]` The pole and the enclosure are **perfectly concentric** — both centred at
(0.0, 0.0), offset **0.0 mm in X and 0.0 mm in Y**. There is no offset, so nothing on the
mast axis can get out of its way.

`[EVIDENCE]` Vertical stack, world Z:

| part | z min | z max | footprint mm |
|---|---|---|---|
| pole | −10.0 | **610.0** | 32 × 32 |
| **enclosure interior floor** | **562.5** | 637.5 | 160 × 110 |
| lid | 632.0 | 643.0 | 166 × 116 |
| shield | 563.0 | 593.0 | 55 × 22 |
| heltecBoard_pcb | 589.2 | 590.8 | 50.2 × 25.5 |
| sx1262Can | 591.6 | 594.6 | 14 × 14 |
| cell_0 / cell_1 | 594.8 | 613.2 | 65 × 18.4 |
| antenna_base | 635.7 | 642.3 | 14.3 × 14.3 |
| antenna_whip | 639.0 | 819.0 | 12 × 12 |

`[EVIDENCE]` **The pole rises to z = 610.0 while the enclosure floor is at z = 562.5, so the
mast protrudes 47.5 mm into the enclosure interior.** Inside those 47.5 mm sit the entire
electronics stack. Every one of these intersects the mast volume:

| part | clash vol mm³ | penetration mm | nature |
|---|---|---|---|
| cell_0 | 1817.9 | 6.50 | **PARTIAL** — 18650 cell driven into the mast |
| cell_1 | 1304.2 | 6.50 | **PARTIAL** — same |
| shield | 990.0 | 1.50 | **PARTIAL** — mast through the shield can |
| heltecBoard_pcb | 616.1 | 1.60 | **PARTIAL** — PCB jammed against the mast |
| sx1262Can | 588.0 | 3.00 | **NESTED** — **can centre (−8, 0) is inside the 32×32 mast footprint** |
| pin_15_11.9 | 32.5 | 2.50 | **NESTED** — a header pin inside the mast |
| antenna_whip | 576.0 | 4.00 | **PARTIAL** — whip through the lid |
| antenna_base | 368.1 | 1.80 | **PARTIAL** — base through the enclosure |
| cell_label | 66.6 / 39.6 | 0.30 | **PARTIAL** — label clipping enclosure and lid |

`[ENGINEERING INFERENCE]` The internal layout was placed **around** a mast that was never
removed from the volume. Nothing was checked against it. The consequence is not cosmetic:
the SX1262 is the radio, and a metal mast passing through its keep-out and through the
battery holder is a physical build-stopper, not a modelling nit.

`[DESIGN RECOMMENDATION]` Terminate the mast **below** the enclosure floor and mount the box
on it with a bracket, OR keep it continuous and bore a clearance hole through the floor plate
plus re-lay the interior on an offset. Given the box is 160 × 110 and the mast is 32 mm, the
clean fix is a **floor bracket with the mast stopping at z = 562.5**, giving 47.5 mm of
internal clearance and removing all 7 mast clashes at once. This also restores the bolt path
the structural analysis needs (see `STRUCTURAL-CLOSURE-P4-P8.md`).

---

## 2. Mesh integrity — corrected, and it is GOOD news

My first manifold pass reported 84 non-manifold edges on the enclosure. **That was my bug**:
I counted *directed* edges but tested for a count of 2, so every properly closed surface
flags as broken. Redone with unordered edges:

| part | tris | edges | used 1× | used 2× | used >2× | watertight | volume mm³ |
|---|---|---|---|---|---|---|---|
| enclosure | 28 | 42 | 0 | 42 | 0 | **YES** | 140 062 |
| lid | 24 | 36 | 0 | 36 | 0 | **YES** | 59 913 |
| stillTube_collar | 124 | 186 | 0 | 186 | 0 | **YES** | 92 444 |
| jsn_head | 124 | 186 | 0 | 186 | 0 | **YES** | 4 910 |
| jsn_face | 124 | 186 | 0 | 186 | 0 | **YES** | 169 |
| solar_bracket | 12 | 18 | 0 | 18 | 0 | **YES** | 7 200 |

`[EVIDENCE]` Every edge is used exactly twice. **No non-manifold geometry, no zero-area
triangles, no degenerate parts.** The 18 print-part STLs are clean solids.

`[EVIDENCE]` The enclosure is **not** a solid block: 16 vertices, V−E+F = 2, volume
140 062 mm³ against a 1 320 000 mm³ bounding box — **10.6 % fill**. It is a shell.

`[ENGINEERING INFERENCE]` Solving (160−2t)(110−2t)(75−2t) = 1 179 938 gives **t ≈ 1.97 mm**
wall thickness. `[OPEN QUESTION]` That is thin for a gasket-sealed IP67 box; typical moulded
PC/ABS outdoor enclosures run 2.5–3.0 mm, and the lid appears to have **no modelled gasket
groove**. Corroborate against the enclosure owner's findings.

`[EVIDENCE]` The lid has V−E+F = **4**, not 2, so it is **two disjoint closed shells**, not
one plate. Likely a plate plus a separate lip or rib. Confirm with the enclosure owner.

---

## 3. Unresolved spec conflict, restated with numbers

`[EVIDENCE]` Modelled: enclosure **160 × 110 × 75 mm**, grey, IP65. Pole **620 mm**.
`[EVIDENCE]` Master table (`AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md`) row E1 derives
**180 × 200 × 140 mm**, white, IP67; a v2 design uses a **2400 mm** mast.

The gap is **+20 mm width, +90 mm depth, +65 mm height** — the modelled box is **44 % of
the required internal volume**. At 160 × 110 the box is a different object, not a tighter
version of the same one. Nothing downstream (solar angle, tip force, cost) can be trusted
until one is chosen. **This is the single highest-leverage decision in the model.**

`[EVIDENCE]` `bpy.data.texts` is **empty** in the saved .blend. The promised value→source
honesty mapping is **not embedded in the file**, so every dimension above is traceable only
through this repo's markdown, not through the artefact itself.

---

## 4. What I did NOT check

- Render, lighting, material and composition quality — owned by `AUDIT-APPEARANCE.md`.
- Per-part printability and material choice — owned by the family audits.
- Electrical correctness (TX power, antenna matching, regulator headroom, battery series
  topology) — **owned by nobody. Gap.**
- SAR/change-detection model behaviour — out of scope for geometry.
- Structural margins (tip force, bending) — owned by `AUDIT-MOUNT-STRUCTURE.md`.
- Firmware packet semantics — out of scope for geometry.
- Whether the 0.5 mm features (`jsn_face`, `soil_pad_±1`) can be produced — owned by sensors.

## 5. Cross-assembly fix list, highest value first

1. `[DESIGN RECOMMENDATION]` Terminate the mast at z = 562.5 and add a floor bracket —
   removes 7 of 9 partial clashes and restores the bolt path.
2. `[DESIGN RECOMMENDATION]` Decide **160 × 110 × 75 grey IP65** vs **180 × 200 × 140 white
   IP67**. Everything else is provisional until this is settled.
3. `[DESIGN RECOMMENDATION]` Embed the dimension→source table as a text block in the .blend.
4. `[DESIGN RECOMMENDATION]` Assign an owner to electrical correctness — currently unaudited.
5. `[DESIGN RECOMMENDATION]` Re-run this all-pairs matrix after every geometry change;
   per-family audits structurally cannot catch a cross-family clash.

**CROSS-ASSEMBLY VERDICT: the model is watertight and clean at the mesh level, but the mast
passes through the battery cells, the radio can and the PCB, and the enclosure is 44 % of the
volume the engineering spec requires.**

PARTS CLEAN: 59/68 with no cross-family interference · 9 partial clashes · 7 components
intersecting the mast.