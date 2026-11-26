# AUDIT — EXPORT & FILE INTEGRITY

**Auditor:** AGENT INTEGRITY (adversarial export/file-integrity audit)
**Date:** 2026-10-14
**Scope:** `frontend/public/blender/out/*`, `frontend/public/blender/print-parts-BLOCKOUT/*`,
`build_agri_grid_node.py`, `reframe.py`, `export_print_parts.py`, `dimension_pass.py`,
`cad_pipeline.py`, `mcp_call.py`, `documentation/round2/COMPONENT-SIZES.json`,
`DOWNLOAD-MANIFEST.md`.
**Model under audit:** `~/agri-grid-3d/out/agri-grid-node.blend` (Blender 4.2.9 LTS) on the render box.

Evidence tags used throughout: `[EVIDENCE]` measured this session, `[ENGINEERING INFERENCE]`,
`[DESIGN RECOMMENDATION]`, `[ASSUMPTION]`, `[OPEN QUESTION]`.

---

## 0. Method and provenance

- Every binary STL was parsed byte-exactly (80-byte header + `uint32` count + 50 bytes/facet) and
  the declared triangle count was checked against file length. Every file is **length-exact**
  (`84 + 50n == filesize` for all 20 STLs) `[EVIDENCE]`.
- OBJ, MTL and GLB were parsed directly from disk (GLB: JSON chunk decoded, all POSITION
  accessors read, node TRS re-applied to obtain true world bounds).
- The `.blend` was introspected **read-only** headless (`blender -b ... --python`) at `nice -n 10`.
  **No render was executed.** Scratch scripts live only in `~/agri-grid-3d/out/audit-integrity/`.
- **Local files are byte-identical to the remote originals** — md5 of all 18 per-part STLs and all
  6 assembly exports compared local vs `~/agri-grid-3d/out/`: `IDENTICAL` `[EVIDENCE]`. Local
  measurements are therefore valid evidence about the delivered artefacts.

### Correction to the brief

The brief stated "62 meshes". Measured: the `.blend` holds **102 MESH objects** plus 4 CAMERA,
8 LIGHT and 16 FONT objects (130 total). 102 = **70 node/context meshes + 32 dimension-leader
meshes**; the `AGRI_DIMENSIONS` collection holds **48 objects** (32 mesh leaders + 16 FONT
labels). There are not 62 meshes. This matters because it is the denominator for the
completeness check in §4 `[EVIDENCE]`.

---

## 1. File inventory

### 1a. Assembly exports

| file | bytes | tris / entities | bbox mm (X×Y×Z) | unit convention actually on disk | sliceable? |
|---|---|---|---|---|---|
| `out/agri-grid-node.stl` | 323,484 | 6,468 tris (binary; 80-byte header is **all zeros**) | 5000 × 879.5 × 5000 | unitless; values are **mm** | **NO** |
| `out/agri-grid-node-exploded.stl` | 323,484 | 6,468 tris | 5000 × 1095.5 × 5000 | unitless; values are **mm** | **NO** |
| `out/agri-grid-node.obj` | 450,782 | 3,376 `v` / 1,820 `vn` / 6,790 `vt` / 1,832 `f` (70 `o`, 70 `usemtl`) → **6,468 tris** | 5000 × 879.5 × 5000 | unitless; values are **mm** | **NO** (untriangulated n-gons) |
| `out/agri-grid-node-exploded.obj` | 451,075 | identical entity counts | 5000 × 1095.5 × 5000 | unitless; values are **mm** | **NO** |
| `out/agri-grid-node.mtl` | 3,966 | 21 materials | — | — | — |
| `out/agri-grid-node-exploded.mtl` | 3,975 | 21 materials | — | — | — |
| `out/agri-grid-node.glb` | 383,008 | 70 nodes / 70 meshes / 6,468 tris / 21 materials / **0 images** | 5000 × 879.5 × 5000.001 | **glTF spec = metres; values are mm → 1000× error** | **NO** |
| `out/agri-grid-node-exploded.glb` | 383,016 | identical | 5000 × 1095.5 × 5000.001 | same 1000× error | **NO** |
| `out/exploded/agri-grid-node-assembled-{front,hero,right}.png` | 1,377,707 / 1,355,475 / 1,376,902 | — | — | — | **misfiled — see D9** |

Triangle reconciliation `[EVIDENCE]`: OBJ face-arity histogram is 1,731 quads + 100 32-gons +
1 8-gon → `1731×2 + 100×30 + 1×6 = 6468`, which exactly equals the STL and GLB triangle counts.
**All three formats carry identical topology.** The OBJ is simply not triangulated (slicers
tessellate, so this is a compatibility note, not a geometry error).

### 1b. Per-part print STLs (`print-parts-BLOCKOUT/`, 18 files)

| file | bytes | tris | bbox mm (X×Y×Z) | unit | sliceable? |
|---|---|---|---|---|---|
| `antenna_base.stl` | 6,284 | 124 | 14.287 × 14.318 × 6.506 | mm | yes (but 34 % solid) |
| `ds18b20_boot.stl` | 6,284 | 124 | 6.8 × 6.8 × 6.0 | mm | yes |
| `ds18b20_probe.stl` | 6,284 | 124 | 6.0 × 6.0 × 50.0 | mm | yes |
| `enclosure.stl` | 1,484 | 28 | 160 × 110 × 75 | mm | **NO — sealed, see D3** |
| `gland_neg.stl` | 6,284 | 124 | 8 × 8 × 6 | mm | yes |
| `gland_pos.stl` | 6,284 | 124 | 8 × 8 × 6 | mm | yes |
| `jsn_face.stl` | 6,284 | 124 | 20.8 × 20.8 × **0.5** | mm | **NO — 0.5 mm** |
| `jsn_head.stl` | 6,284 | 124 | 22 × 22 × 13 | mm | yes |
| `lid.stl` | 1,284 | 24 | 166 × 116 × 11 | mm | **NO — 2 disjoint shells, see D4** |
| `nameplate.stl` | 684 | 12 | 46 × **1.0** × 15 | mm | marginal (2 layers @0.4) |
| `soil_block.stl` | 684 | 12 | 12 × 26 × 23 | mm | yes |
| `soil_pad_-1.stl` | 684 | 12 | 80 × 4 × **0.5** | mm | **NO — 0.5 mm** |
| `soil_pad_1.stl` | 684 | 12 | 80 × 4 × **0.5** | mm | **NO — 0.5 mm** |
| `soil_tine_-1.stl` | 684 | 12 | 98 × 5 × 23 | mm | yes |
| `soil_tine_1.stl` | 684 | 12 | 98 × 5 × 23 | mm | yes |
| `solar_bracket.stl` | 684 | 12 | 60 × 14.019 × 29.559 | mm | yes (solid 60×4×30 plate) |
| `stillTube_collar.stl` | 6,284 | 124 | 67.5 × 67.5 × 26 | mm | yes (78 % solid) |
| `vent_boss.stl` | 6,284 | 124 | 8 × 8 × 2 | mm | yes |

**Prior bugs verified as genuinely fixed `[EVIDENCE]`:**

- **Fix (a) — the empty-file selection bug.** All 18 files are non-empty (12–124 triangles,
  684–6,284 bytes). No 84-byte zero-triangle file exists. `export_print_parts.py:82-86`
  deselects, selects the target, and sets it active before calling
  `bpy.ops.wm.stl_export(export_selected_objects=True)`. **CONFIRMED CORRECT.**
- **Fix (b) — the `bound_box` 0.7 mm float bug.** Measured Z-min of every one of the 18 parts:
  all are `0.0000` (or `-0.0000`) to within 1e-4 mm, and all are centred on X/Y
  (symmetric ±half-extents). `export_print_parts.py:65` computes from real
  `matrix_world @ v.co` vertices. **CONFIRMED CORRECT.** The 0.7 mm float is gone.
- **`build_agri_grid_node.py:918-920` does select** before `export_selected_objects=True` /
  `use_selection=True`, so it does not share the empty-file bug. **CONFIRMED CORRECT.**
  Its exports are verifiably non-empty (§1a).

---

## 2. Unit / scale verdict

The scene is authored in millimetres (1 Blender unit = 1 mm). Remote introspection reports
`unit_settings.system = METRIC`, `scale_length = 1.0`, **`length_unit = METERS`**, and
**no script in the repository ever assigns `scene.unit_settings`** (`grep unit_settings *.py`
returns nothing) `[EVIDENCE]`. Blender therefore believes the node is 160 **metres** wide while
the numbers on disk are 160 **millimetres**.

| format | convention on disk | verdict |
|---|---|---|
| **STL** (assembly + 18 parts) | unitless by spec. Emitted floats equal the authored mm values (`enclosure.stl` min/max = −80.0 … +80.0 exactly; `stillTube_collar.stl` = ±33.75). No multiplier applied. | **CORRECT.** PrusaSlicer/Cura/Bambu all assume mm for STL. No scale error. |
| **OBJ** | unitless by spec. `v -51.099998 589.200012 12.749955` — same mm values, no multiplier. | **CORRECT.** Same slicer assumption. |
| **GLB** | **glTF 2.0 mandates metres.** Blender emitted mm. | **WRONG BY 1000×.** |
| **FBX** (produced by the same `export_all`, ships to remote only) | `UnitScaleFactor = 1.0`, `OriginalUnitScaleFactor = 1.0` (doubles, parsed from the binary FBX header) → declares 1 unit = 1 m. | **WRONG BY 1000×.** |

### Arithmetic for the GLB

Measured GLB world bounds after re-applying every node TRS: min `[−2500, −60.5, −2500]`,
max `[2500, 819, 2500]` → **5000 × 879.5 × 5000 units** `[EVIDENCE]`. Identical to the OBJ and
STL, so Blender applied **no** unit conversion. Node translations are in mm, e.g.
`heltecBoard_pcb translation [-26, 590, -0.00004]` `[EVIDENCE]`.

| part | true size | value in GLB | a conformant viewer reads | error |
|---|---|---|---|---|
| `enclosure` | 0.160 m | 160 | **160 m** | **1000× too large** |
| `lid` | 0.166 m | 166 | 166 m | 1000× |
| `water` plane | 5.0 m | 5000 | 5 m | coincidentally correct |
| `soil` plane | 5.0 m | 5000 | 5 m | coincidentally correct |

The context planes being 5 m makes the model *look* plausible in a viewer; the node itself
appears 1000× oversized `[EVIDENCE + ENGINEERING INFERENCE]`. The GLB carries **no** unit
metadata: `asset = {"generator":"Khronos glTF Blender I/O v4.2.83","version":"2.0"}`, no
`extras`, no extensions `[EVIDENCE]`. A viewer has no way to detect or correct this.

**Per-format verdict, unambiguous:**

- **STL — correct. Unitless, millimetre values, no hidden 1000× error. Safe to slice.**
- **OBJ — correct. Unitless, millimetre values, no hidden 1000× error. Safe to slice.**
- **GLB — incorrect. Written in millimetres into a metres-defined format: every dimension
  reads 1000× too large in any spec-conformant viewer.**
- **FBX — incorrect, same 1000× error, declared via `UnitScaleFactor = 1.0`.**

---

## 3. Manifold / watertight audit

Edge-manifoldness computed by welding vertices at a 1e-5 mm tolerance and counting how many
triangles share each undirected edge. Zero-area threshold 1e-9 mm². Shells = connected
components of the welded-vertex graph. All figures `[EVIDENCE]`.

| file | total edges | non-manifold edges | % | open (used ×1) | over (used >2) | zero-area tris | shells | watertight? |
|---|---|---|---|---|---|---|---|---|
| `agri-grid-node.stl` | 9,664 | **38** | 0.393 % | 0 | 38 | 0 | **36** | **NO** |
| `agri-grid-node-exploded.stl` | 9,664 | **38** | 0.393 % | 0 | 38 | 0 | **36** | **NO** |
| `antenna_base.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `ds18b20_boot.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `ds18b20_probe.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `enclosure.stl` | 42 | 0 | 0 % | 0 | 0 | 0 | 1 | yes (but sealed — §6 D3) |
| `gland_neg.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `gland_pos.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `jsn_face.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `jsn_head.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `lid.stl` | 36 | 0 | 0 % | 0 | 0 | 0 | **2** | yes, but 2 bodies |
| `nameplate.stl` | 18 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `soil_block.stl` | 18 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `soil_pad_-1.stl` | 18 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `soil_pad_1.stl` | 18 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `soil_tine_-1.stl` | 18 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `soil_tine_1.stl` | 18 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `solar_bracket.stl` | 18 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `stillTube_collar.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |
| `vent_boss.stl` | 186 | 0 | 0 % | 0 | 0 | 0 | 1 | yes |

**Zero-area triangles: 0 in every file. Degenerate/duplicate-vertex triangles: 0 in every file.
Every STL's declared triangle count matches its file length exactly. All 18 per-part files are
fully manifold, closed, single-body solids `[EVIDENCE]`.**

### Localising the 38 non-manifold edges

Welded all 70 exported meshes in the `.blend` and found exactly **72 coincident vertex positions**
across 38 object pairs `[EVIDENCE]`:

- **34 pairs among the 36 header pins** (each adjacent pair shares 2 vertices → 1 shared edge):
  `pin_00+pin_01`, `pin_01+pin_02`, … `pin_16+pin_17`, for both the `_4.6` and `_11.9` rows.
- **1 pair `soil` + `water`** sharing 4 vertices.

34 + 4 = **38**, matching the measured non-manifold edge count exactly. The cause is D2 below:
the pins are 2.54 mm diameter on a 2.54 mm pitch, so adjacent pins are exactly tangent and
share an edge `[EVIDENCE + ENGINEERING INFERENCE]`.

### Shell count vs object count

**36 shells for 70 objects.** Not a drop — the deficit is caused by the 38 coincident pairs
welded into single components. Crucially, **no object was lost**: the OBJ and GLB both carry
all 70 named objects (§4). STL simply cannot represent object identity `[EVIDENCE]`.

### Important limitation of this audit

Edge-manifoldness **cannot** detect self-intersection or mutual interpenetration between
disjoint shells. I therefore ran an explicit AABB interference pass over measured centres and
dimensions: **59 object pairs have overlapping axis-aligned boxes** `[EVIDENCE]`. Most are
benign (a PCB legitimately sits inside the enclosure; AABBs of rotated boxes are conservative).
One is a confirmed real interference — see D1, which the manifold test would never have caught.

---

## 4. Completeness vs the model

| object set | in `.blend` | in STL | in OBJ | in GLB | note |
|---|---|---|---|---|---|
| **Node / context meshes** | **70** | 70 (welded to 36 shells) | **70** (`o` lines) | **70** (nodes) | complete in all three `[EVIDENCE]` |
| `AGRI_DIMENSIONS` mesh leaders (`dimlead_v_*`, `dimlead_h_*`) | **32** | absent | absent | absent | **correctly excluded** |
| `AGRI_DIMENSIONS` FONT labels (`dim_*`) | **16** | n/a (not meshes) | absent | absent | **correctly excluded** |
| Cameras | 4 | absent | absent | absent | correct |
| Lights | 8 | absent | absent | absent | correct |
| **Total objects** | **130** | — | 70 | 70 | — |

**The dimension layer is genuinely excluded from STL, OBJ and GLB `[EVIDENCE]`.**
`build_agri_grid_node.py:919` filters on `obj.name not in dim_coll.objects`. The 70 exported
names match the 70 non-dimension mesh names **exactly, with no omissions and no additions** —
verified by set comparison between the remote introspection list and both the OBJ `o` lines and
the GLB node names. The per-part list is a deliberate subset (`PRINTABLE`, 18 of 70); the
36 header pins, 2 cells, PCB, SX1262 can, OLED, USB-C, ESP32-S3 block, JSN module, shield,
solar panel, pole, stilling tube and antenna whip are correctly excluded as bought parts or
context `[ENGINEERING INFERENCE]`.

**Material integrity:** the MTL defines 21 materials; the OBJ references 21; used-but-undefined =
0, defined-but-unused = 0 `[EVIDENCE]`. The GLB carries 21 materials and **zero textures** —
all shading is flat PBR base colour `[EVIDENCE]`.

### One object that exists in source but not in the model

`build_agri_grid_node.py:676-678` imports `pinheader_1x18.stl` as `pinheader_strip`. **No such
object exists in the `.blend` and none appears in any export** `[EVIDENCE]`. See D2.

---

## 5. Script defect list

### `export_print_parts.py`

| # | Line | Sev | Defect |
|---|---|---|---|
| E1 | 89-90 | MINOR | `bpy.ops.wm.stl_export(...)` passes no `global_scale`. Correct today only because the scene `scale_length` is 1.0. If anyone "fixes" the unit bug by setting `scale_length = 0.001`, every part silently becomes 1000× smaller with no error `[ENGINEERING INFERENCE]`. |
| E2 | 94-100 | MINOR | Verification only asserts `ntri != 0`. It never checks that `ntri` equals the expected triangulated polygon count, nor that the written bbox matches `size`, nor manifoldness. A partial export would still pass. |
| E3 | 109, 120-122 | MAJOR | Bed-size overflow only **prints** `EXCEEDS_200MM_BED` and sets a `report` flag; the script still reports `PRINT-EXPORT COMPLETE` and exits 0. A part that cannot print does not fail the run. `BED_MM = 200.0` is a hard-coded guess (the real printer is, per its own docstring, still unknown). |
| E4 | 114 | MINOR | `ob.location = ob.location - delta` restores without a following `view_layer.update()`. The restored `matrix_world` is stale for the remainder of the loop. Harmless today only because each object is visited once and never re-read. |
| E5 | 75 / 114 | MINOR | The recentre/restore round-trips through float32 `ob.location`. Verified benign for all 18 current parts (all Z-min = 0.0000), but it is a lossy round-trip with no tolerance check on restore. |
| E6 | 17 (docstring) | MINOR | The docstring claims the parts "are correct in SIZE **and POSITION**". The files are deliberately dropped to the origin, so position is **not** preserved. `soil_pad_-1.stl` and `soil_pad_1.stl` are byte-identical (`b58fa2e1…`), as are `soil_tine_-1.stl` / `soil_tine_1.stl` (`936e741c…`) `[EVIDENCE]`. The docstring overstates the artefact. |
| E7 | 34-42 | MAJOR | `PRINTABLE` omits the **battery holder / cell cradle entirely**. The model contains two 18650 cells and `holder_18650` has 4 resolved numeric fields in `COMPONENT-SIZES.json`, but no holder object was ever modelled and none is exported. The cells are unrestrained inside the enclosure. |

### `build_agri_grid_node.py`

| # | Line | Sev | Defect |
|---|---|---|---|
| B1 | — (global) | **CRITICAL** | **`scene.unit_settings` is never set anywhere.** Defaults to METRIC / scale_length 1.0 / length_unit METRES while geometry is authored in mm. This is the root cause of the GLB and FBX 1000× errors (§2) and also makes Blender's own UI report the node as 160 m wide. |
| B2 | 619 | **CRITICAL** | `set_js_transform(c1, [cpos[0], cpos[1], cpos[2] + 12], [0, 0, 90])`. The 12 mm offset places `cell_1` **12.0 mm** from `cell_0`, but both cells are **18.4 mm diameter** cylinders (`cell` registry entry at line 59: radius 9.2). Minimum non-interpenetrating spacing is 18.4 mm. **The two cells interpenetrate by 6.4 mm** (measured centres `(42, 0, 604)` and `(42, −12, 604)`). Physically impossible. |
| B3 | 55, 550-552 | **CRITICAL** | `'headerPins': (2.54, 5.0, 2.54)` and `x = (col_i - 8.5) * 2.54`. The pins are modelled as **2.54 mm diameter** cylinders on a **2.54 mm pitch** — adjacent pins are exactly tangent with **zero solder gap**, which is precisely what produces the 38 non-manifold edges in the assembly STL. A real 0.64 mm square-pin header is modelled 4× oversize in cross-section. Additionally the layout is **2 rows × 18** (two levels 7.3 mm apart), while line 676's own comment describes a "Real 1 × 18 header". |
| B4 | 676-678 | **CRITICAL** | The `pinheader_strip` CAD import silently produced nothing. The build resolves CAD files against `CAD = os.path.join(_HERE, 'out')` (line 641) — i.e. the **local** `frontend/public/blender/out/`, which contains **none** of the 8 required STL inputs (`qfn_48`, `c_0805`, `r_0603`, `usb_microb`, `oled_module`, `chip_antenna`, `pinheader_1x18`, `test_dip` are all **MISSING locally**; they exist only in the remote `out/`) `[EVIDENCE]`. `_use()` swallows the failure into `_cad_bad` and returns `None`, and the build proceeds and "succeeds". **The model is not reproducible from the repository as committed.** |
| B5 | 726, 736 | **CRITICAL** | `hollow_open_top('enclosure', …)` is documented as leaving the top open; the delivered geometry is **sealed**. See §6 D3 — measured: 0 boundary edges, Euler χ = 2, and a ray cast at the top-face centre hits a solid face with +Z normal. |
| B6 | 736 | MAJOR | `hollow_tray('lid', …)` is documented as producing a single tray; `lid.stl` contains **2 disjoint closed shells**. See §6 D4. |
| B7 | 938 | MAJOR | `print('EXPORTED', fn, 'objects=%d' % len(sel))` reports the count of objects **intended** to be selected, never the count actually written. This is the same class of success-message-does-not-imply-output defect that caused the empty-file bug in `export_print_parts.py` (now fixed there, still live here). There is no post-export verification in `export_all()` at all — no file size, no triangle count, no object-name readback. |
| B8 | 917-920 | MAJOR | Selection is done with `obj.select_set(True)` but there is no `bpy.context.view_layer.update()` and no handling for objects in excluded collections. `select_set` on an object in an excluded layer collection raises; on a hidden one it silently selects nothing. |
| B9 | 934-935 | MAJOR | `bpy.ops.export_scene.gltf(...)` is called with no unit-conversion option and no post-export assertion of world bounds, so the 1000× error passes silently. |
| B10 | 930 | MINOR | `bpy.ops.wm.stl_export(...)` is called without `apply_modifiers=True`, unlike `export_print_parts.py:90`. Currently harmless (no live modifiers — `boolean_cut` bakes them and the introspection found `mods = []` on every object), but the two exporters disagree. |
| B11 | 1082 | MAJOR | `save_as_mainfile` is called **before** `export_all()`, so the saved `.blend` reflects pre-export selection state. Minor in itself, but combined with reframe.py (R1) it means no post-processing state is ever persisted. |
| B12 | 672 | MINOR | `usb_microb.stp'.replace('.stp', '.stl')` — an obfuscated way to write `'usb_microb.stl'`. Confusing and hides a real `.stp`/`.stl` extension decision. |
| B13 | 55-62, 695-776 | MAJOR | **Every component dimension is hard-coded** (`'cell': (18.4, 65.0, 18.0)`, `'enclosure': (160.0, 110.0, 75.0)`, `5000.0` planes, 2.54 pitch…). `grep` confirms **no script reads `COMPONENT-SIZES.json`** — `json.load` appears only in `mcp_call.py` for tool I/O. The dimension table and the model can drift silently. |
| B14 | 37 | MINOR | `except ImportError` sets `run_dimension_pass = None`; `main()` then skips the entire dimension layer and still prints `BUILD COMPLETE`. A missing file yields a valid-looking but annotation-free model. |
| B15 | 37 | MINOR | The `except ImportError` has **no diagnostic message**. A typo in the module name is indistinguishable from a missing file. |
| B16 | 416 | MINOR | `if evaluated and mesh_owner is not None and me != obj.data: mesh_owner.to_mesh_clear() if hasattr(...) else None` — a conditional expression used as a statement, with an implicit no-op `else`. |

### `reframe.py`

| # | Line | Sev | Defect |
|---|---|---|---|
| R1 | 147-234 | **MAJOR** | **`main()` never calls `bpy.ops.wm.save_mainfile()`.** The solved camera positions and the `hide_render` flags set at lines 183-184 exist only in the in-memory session used for rendering. Measured: the cameras stored in `out/agri-grid-node.blend` are at 1,087 / 1,118 / 1,072 mm from target and frame **0 of 8** bounding-box corners (NDC y spans −0.68…+1.47 for hero, −0.74…+1.56 for right). The script's own algorithm, run headless on the same `.blend`, yields **8/8 corners inside** at 2,380 / 2,253 / 2,387 mm. **The fix works but was never persisted** `[EVIDENCE]`. |
| R2 | 136-139 | MINOR (latent) | `need = max(val − z_now)` is **correct** — each point carries its own depth, so the tight one-sided bound is `max_i(r_i − z_i)`, not `max_i(r_i) − min_i(z_i)`. Verified empirically at 8/8 corners in frame at 97.2 % / 97.2 % / 94.7 % fill. **No sign error and no inverted comparison.** The `max(need, 0.0)` clamp is likewise benign here. However: because the solve is one-sided, if the provisional placement at line 211 is already generous the camera can never move **closer**, and the clamp silently returns 0. Latent, not currently firing. |
| R3 | 120-129 | MINOR | The `VERTICAL` branch reads only `cam.data.sensor_width` and **never reads `cam.data.sensor_height`**, even though Blender exposes it (currently 24.0 on all four cameras). The `AUTO` branch is correct for `res_x > res_y`: `sensor_w = 36`, `sensor_h = 36 × 1000/1600 = 22.5`, `tan_h = 18/55 = 0.3273`, `tan_v = 11.25/55 = 0.2045` — matching the docstring exactly `[EVIDENCE]`. `resolution_percentage` is correctly irrelevant (it does not change aspect). |
| R4 | 84 | MINOR | Uses `ob.bound_box` — the exact pattern that caused the 0.7 mm export bug in `export_print_parts.py`. For framing this is conservative (over-estimates → camera further → safe), but it is an unexplained inconsistency between two scripts written on the same day. |
| R5 | 58-59, 67 | MINOR | `CONTEXT_SPAN = 2000.0` is a hard-coded magic number in assumed-millimetre Blender units, not derived from the dimension table, and the mm assumption lives only in a comment (lines 55-57). Any legitimately large printed part > 2000 mm would be silently dropped from framing. |
| R6 | 65 | MINOR | `startswith(('dimlead','dim','label','anno'))` — the prefix `dim` would also swallow a legitimate part named e.g. `dimmer_plate`. |
| R7 | 163-168 | MAJOR | `except Exception:` around the view-transform block silently falls back to `Standard` with **no message**. A failure here changes the look of every render and nothing is reported. This is the `except: pass` pattern the brief asked about, in `except`-swallowing form. |
| R8 | 228 | MINOR | `bpy.ops.render.render(write_still=True)` is inside the framing loop and is not guarded; one camera failure aborts the remaining views with no per-view try. |

### `dimension_pass.py`

| # | Line | Sev | Defect |
|---|---|---|---|
| D1p | 402-406 | MINOR | `DIMENSION_PASS_COMPLETE labels=%d mismatches=%d` **prints** the mismatch count but does not raise. A dimension mismatch between the registry and the built geometry produces a passing build. |
| D2p | 193 | MINOR | `except KeyError: pass` on the Principled `Emission Strength` input — documented and intentional, genuinely a nicety. **Acceptable.** |

### `cad_pipeline.py`

| # | Line | Sev | Defect |
|---|---|---|---|
| C1 | 113-117, 144 | MINOR | `FETCHED %d` / `CONVERTED %d, FAILED %d` print counts and continue on failure. No non-zero exit on any failure, so a CI step would pass with zero CAD downloaded. |
| C2 | 152 | MINOR | `print("no STL in", OUT_DIR)` and returns; no error signalled. |
| C3 | 99, 130 | MINOR | `subprocess.run` calls; `check=` behaviour not asserted in the audit path. |

### `mcp_call.py`

| # | Line | Sev | Defect |
|---|---|---|---|
| M1 | 104 | MINOR | `timeout=3600` on a bridge call that drives a full `blender -b` render; a hung Blender occupies the box for an hour with no intermediate progress. |
| M2 | 123 | MINOR | `except json.JSONDecodeError:` on a stream line — acceptable for a line-oriented protocol, but partial lines on timeout are swallowed with no report. |

---

## 6. Physical / printability defects found in the delivered geometry

### D1 — `cell_0` and `cell_1` interpenetrate by 6.4 mm `[EVIDENCE]`

Measured centres `(42, 0, 604)` and `(42, −12, 604)`; both are 18.4 mm ⌀ × 65 mm cylinders with
parallel axes along X. Centre spacing 12.0 mm < 18.4 mm diameter → **6.4 mm of mutual
interpenetration**. Source: `build_agri_grid_node.py:619`. Not detectable by manifold testing.

This is a *second, independent* confirmation of the header-pitch trap family: the brief's lead #5
notes the "dual" 18650 holder STEP is 65.00 × 26.22 × 6.90 mm and holds only one cell
(`DOWNLOAD-MANIFEST.md:134-135` already records this). The Blender model does not import that
holder at all — it places two bare cylinders 12 mm apart, which is geometrically impossible.

### D2 — header pins are tangent, and the real header never imported `[EVIDENCE]`

36 pins, each **2.54 mm ⌀ × 5.0 mm**, on a **2.54 mm pitch**, in two levels 7.3 mm apart.
Adjacent pins share exactly one edge (diameter == pitch). This is the direct source of all
38 non-manifold edges in the assembly STL. `pinheader_strip` is absent from the model because
`pinheader_1x18.stl` is not present in the local `out/` the build reads from (B4).

### D3 — the enclosure is a **sealed** hollow shell, not an open-top box `[EVIDENCE]`

- `enclosure`: 16 verts, 12 polys (11 quads + **1 octagon**), 26 edges, **every edge used exactly
  twice, zero boundary edges, Euler χ = 2**, one shell.
- Ray cast down the local −Z from above the top-face centre **hits a solid face at local z = +0.5
  with normal (0,0,+1)**. A ray from above the corner region misses (outside the footprint), and a
  ray from below hits the closed bottom at local z = −0.5 with normal (0,0,−1).
- Volume: 140,062 mm³ against a 1,320,000 mm³ bounding box = **10.61 % solid**, so material *was*
  removed — the cavity exists but is capped at the top.

`hollow_open_top()` documents "opening the top … The top is left open because the lid is the sixth
face" and `boolean_cut()` verifies only that volume dropped, which this result satisfies. The
function's stated contract is **not** met in the delivered file `[ENGINEERING INFERENCE]`.

Consequence: printing `enclosure.stl` produces a **closed hollow balloon** with an enclosed void,
no access, no cable-gland holes cut through, and no way to install the electronics.

Implied wall thickness: solving `160·110·75 − (160−2t)(110−2t)(75−2t) = 140,062` gives
**t ≈ 1.9 mm**, against `COMPONENT-SIZES.json → enclosure.wall_mm = 3.0` `[ENGINEERING INFERENCE]`.

### D4 — the lid is two disjoint bodies `[EVIDENCE]`

`lid.stl`: 24 triangles, 16 unique vertices, 36 edges, **2 closed shells** (Euler χ = 4, which no
single closed orientable surface can have). The `.blend` mesh confirms 12 quads / 16 verts / 24
edges / χ = 4. `hollow_tray()` documents "a shallow tray"; two disjoint boxes is not a tray.

### D5 — sub-1 mm parts `[EVIDENCE]`

`jsn_face` is **0.5 mm** thick (20.8 × 20.8 × 0.5) and both `soil_pad_±1` are **0.5 mm** thick
(80 × 4 × 0.5). `nameplate` is **1.0 mm**. At a 0.4 mm nozzle these are 2, 2 and 2–3 layers
respectively — below any sane FDM minimum wall and they will not survive removal from the bed.
Confirms the brief's lead #6. Source: `build_agri_grid_node.py:607` (`(80.0, 0.5, 4.0)`).

### D6 — solid-fill parts are 100 % solid `[EVIDENCE]`

Mesh volume / bbox volume: `soil_pad_1` 100 %, `soil_block` 100 %, `soil_tine_1` 100 %,
`nameplate` 100 %. `solar_bracket` is a solid 60 × 4 × 30 mm plate (mesh volume exactly 7,200 mm³).
These are massing blocks, not printable parts with function.

### D7 — `bpy.data.texts` is empty `[EVIDENCE]`

Remote introspection: `"texts": []`, `"n_texts": 0`. **The promised value → source honesty mapping
is not embedded in the `.blend`.** Confirms lead #4. A recipient of
`agri-grid-node.blend` has no in-file record of which datasheet any dimension came from.

### D8 — 5 m context planes baked into every export `[EVIDENCE]`

Assembly bbox = **5000 × 879.5 × 5000 mm** in both STL and OBJ, and 5000 × 879.5 × 5000.001 in
GLB. The X and Z extents come entirely from `water` (5000 × 5000 × 2) and `soil`
(5000 × 5000 × 40), whose node scales are confirmed as `(5000, 5000, 2)` and `(5000, 5000, 40)`.
The 879.5 mm Y extent is the node itself. Confirms lead #1: **the assembly STL is unsliceable**,
and so are the OBJ and GLB.

### D9 — `out/exploded/` contains assembled renders `[EVIDENCE]`

`out/exploded/` holds `agri-grid-node-assembled-{front,hero,right}.png` at 1,377,707 /
1,355,475 / 1,376,902 bytes — byte-size-identical to `~/agri-grid-3d/out/final/agri-grid-node-assembled-*.png`.
The directory named `exploded` contains **assembled** imagery and no exploded renders.

---

## 7. `COMPONENT-SIZES.json`

26 parts. **19 fields across 16 parts are still `NOT FOUND`; 10 parts are fully resolved** `[EVIDENCE]`.

| part | NOT FOUND fields | count |
|---|---|---|
| `a02yyuw` | `cable`, `probe_dia_mm` | 2 |
| `ads1115` | `board_l_mm` | 1 |
| `esp12_esp8266` | `outline_mm` (part rejected in writing) | 1 |
| `esp32_c3_supermini` | `outline_mm` | 1 |
| `fastener_m3` | `head_mm`, `nut_mm` | 2 |
| `fastener_m4` | `head_mm`, `nyloc_mm` | 2 |
| `gland_m16` | `panel_hole_dia_mm` | 1 |
| `insert_brass` | `bore_pilot_design_mm` | 1 |
| `jsn_sr04t` | `probe_dia_mm` | 1 |
| `keypad_4x4` | `dims_mm` | 1 |
| `lcd_16x2` | `dims_mm` | 1 |
| `solar_panel` | `bolt_pattern` | 1 |
| `split_pin` | `dia5_source_status` | 1 |
| `tp4056` | `board_mm` | 1 |
| `washer` | `dims_mm` | 1 |
| `whip_antenna` | `sma_mm` | 1 |
| **TOTAL** | | **19** |

Fully resolved (0 `NOT FOUND`): `cell_18650`, `cnlinko_ym20`, `ds18b20`, `enclosure`,
`esp32_c3_wroom_02`, `hdpe_40`, `holder_18650`, `rfm95w`, `stilling_well`, `vent_eptfe` — 10 parts.

**Critically, 4 of the 16 unresolved parts have zero resolved numeric fields**:
`esp32_c3_supermini`, `esp12_esp8266`, `keypad_4x4`, `lcd_16x2`, and `washer` has zero as well.
`keypad_4x4` and `lcd_16x2` are also **not present in the model at all** (no matching object in
the 70), so their unresolved `dims_mm` is not currently blocking `[EVIDENCE]`.
`a02yyuw`'s missing `probe_dia_mm` is the most consequential: it is the stilling-well-relevant
dimension, and `stilling_well` is otherwise fully resolved.

**No script reads this file** (B13), so these gaps do not currently block the build — but they also
mean the table cannot be used as the single source of truth without wiring it in.

---

## 8. Prioritised fix list

1. **`[DESIGN RECOMMENDATION]` Set `scene.unit_settings` explicitly and stop shipping a
   1000×-wrong GLB.** Add `scene.unit_settings.system = 'METRIC'; scale_length = 1.0;
   length_unit = 'MILLIMETERS'` immediately after `read_factory_settings` in
   `build_agri_grid_node.py:989`, and either apply a 0.001 export scale to GLB/FBX or export a
   metre-normalised copy. Highest value: a silent 1000× error is invisible on screen and fatal in
   CAD. Add a post-export assertion that the written GLB world bbox equals the intended metres
   bbox (B1, B9, §2).

2. **`[DESIGN RECOMMENDATION]` Add real post-export verification to `export_all()` and stop
   letting Blender's success messages stand in for it.** After each of the four exports, re-open
   the file, assert a non-zero triangle/entity count, assert the object-name set equals the
   intended selection, and assert the bbox matches the scene bbox within tolerance. This is the
   exact class of bug that produced the 18 empty STLs and it is still unguarded in
   `build_agri_grid_node.py:938` (B7).

3. **`[DESIGN RECOMMENDATION]` Fix the two physical impossibilities: cell spacing and header pins.**
   Change `build_agri_grid_node.py:619` from `+ 12` to `+ 18.4` (or model a real dual holder from
   `18650-holder-*-stepparts.step`), and replace `'headerPins': (2.54, 5.0, 2.54)` at line 55 with
   a 0.64 mm square cross-section at 2.54 mm pitch in a single row (B2, B3, D1, D2). These also
   clear all 38 non-manifold edges in the assembly STL.

4. **`[DESIGN RECOMMENDATION]` Make the build reproducible.** Vendor the 8 CAD STL inputs into
   `frontend/public/blender/out/` (or a checked-in `cad/` path the build actually reads), and make
   `_use()` **raise** when a required import is missing instead of appending to `_cad_bad` and
   continuing (B4). Right now a clean checkout produces a materially different model with no
   error.

5. **`[DESIGN RECOMMENDATION]` Persist `reframe.py`'s result and stop shipping a sealed
   enclosure.** Add `bpy.ops.wm.save_mainfile()` at the end of `reframe.py:main()` (R1), and add a
   boundary-edge assertion to `export_print_parts.py` so a part whose topology says "open box" but
   whose mesh says "closed shell" fails the export instead of shipping (B5, B6, D3, D4).

---

## 9. Explicitly NOT checked / remains open

- **`NOT MEASURED`** — whether any of these files has ever been opened in a real slicer
  (PrusaSlicer / Cura / Bambu Studio). No slicer is installed in this environment. All
  "sliceable?" verdicts are `[ENGINEERING INFERENCE]` from geometry, not from a slicer run.
- **`NOT MEASURED`** — actual print time, filament mass, overhang/support requirements, or
  warping behaviour of any part.
- **`NOT MEASURED`** — whether the 6 PNG renders visually frame the node correctly. I did not
  render and did not view them; R1's framing verdict is from `world_to_camera_view` projection
  maths on the `.blend`, not from the images.
- **`NOT MEASURED`** — the 3 remaining remote directories (`audit-electronics/`,
  `audit-enclosure/`, `audit-mount/`, `audit-sensors/`), `out/reframe_test/`, and the 8 loose CAD
  STLs in remote `out/`. Other agents own those.
- **`OPEN QUESTION`** — *why* `hollow_open_top()` produced a sealed shell. The cutter is
  documented to overshoot the top face by 2.0 mm, and `boolean_cut()` verified that volume
  dropped, so the boolean applied. The 1 unexpected **octagonal** face among the 11 quads suggests
  a boolean n-gon artifact. I did not re-run the build with modifier inspection to isolate it;
  that would require executing `build_agri_grid_node.py`, which is out of scope for a read-only
  audit.
- **`OPEN QUESTION`** — whether the 5.5 mm lid-into-enclosure overlap (lid Z 632–643 vs enclosure
  top 637.5) is an intentional lip/rebate fit or an interference. Because the enclosure cavity is
  sealed (D3) the question cannot be settled from geometry alone; it depends on the intended lid
  detail.
- **`OPEN QUESTION`** — the other 43 of the 59 AABB-overlapping object pairs. I confirmed the cell
  interference (D1) by arithmetic on coaxial cylinders and classified the rest as *probably*
  benign AABB artifacts, but I did not run a proper triangle-level boolean-intersection test.
- **`OPEN QUESTION`** — whether the site actually consumes the GLB, and if so through which
  viewer. If a viewer happens to apply its own scale correction the visible error would be zero,
  which would change the severity of finding §2 but not its existence. I did not grep the
  frontend for `.glb` consumers.
- **`NOT MEASURED`** — `cad_pipeline.py` and `mcp_call.py` were reviewed by reading only. Neither
  was executed, and no network fetch or Blender MCP call was made.
- **Out of scope by instruction** — I modified no file except this report. I did not fix
  `build_agri_grid_node.py`, `reframe.py` or `export_print_parts.py`.

---

## 10. Working notes

- One self-correction during the audit: I initially computed reframe's correct distance as
  `max_i(r_i) − min_i(z_i)` and concluded from that the code under-shoots by 156–308 mm. **That was
  my arithmetic error.** Because each point carries its own depth, the tight one-sided bound is
  `max_i(r_i − z_i)`, which is exactly what `reframe.py:136-138` computes. Verified empirically:
  8/8 corners in frame at 97.2 % / 97.2 % / 94.7 % fill. reframe.py's math is **correct** and is
  **not** listed as a defect.
- A second correction: an early AABB sweep flagged 59 interpenetrating pairs. Most are false
  positives (containment, rotated-box conservatism). Only D1 is reported as a confirmed
  interference.
- Remote scratch confined to `~/agri-grid-3d/out/audit-integrity/` as instructed
  (`blend_introspect.py`, `blend_frame.py`, `verify2.py`, `pins.py`, `enc.py`, `enc2.py`).
  All local throwaway analysis in `/tmp/opencode/`. No renders executed.

---

**INTEGRITY VERDICT: The per-part print STLs are clean, correctly-scaled and fully manifold, but the assembly exports carry a silent 1000× unit error in GLB and FBX, 38 non-manifold edges, and the delivered enclosure is a sealed hollow shell whose two 18650 cells physically interpenetrate by 6.4 mm — none of which the build's own verification would catch.**
