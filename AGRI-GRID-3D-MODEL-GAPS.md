# AGRI-GRID 3D model — gap assessment

**Date:** 2026-10-16 · **Scope:** the Field Node model in both its homes — the
Blender build (`frontend/public/blender/`) and the three.js scene
(`frontend/src/three/`) · **Status:** post-rebuild register

The 2026-10-10 version of this document listed what the model was missing and
the 2026-10-11 audit listed what could not be sourced. Both were written against
the pre-rebuild model, which was a coarse primitive approximation. The model was
then rebuilt in Blender on the `mitaoe` box against the customer's engineering
sheet. **This file replaces both lists with what is true of the rebuilt model.**

---

## 1. What the rebuild changed

| | Before | Now |
|---|---|---|
| Authoring | 79 blockout primitives | 355 objects, 69,680 triangles |
| Enclosure | 660 cm³ solid brick, no walls | hollow shell, 2.5 mm walls, 5 mm lid shell |
| Detail | no fillets, no booleans | 53 bevel sites, 12 boolean cuts |
| Source of truth | dimensions typed into two files | one `mechanical-contract.json`, read by the build, the validator and the web viewer |
| Verification | a build-time dimension print | `validate_contract.py`: **368 checks, 0 fail** |
| Output | 4 exports | `.blend` / `.glb` / `.obj`+`.mtl` / `.stl` + `export-manifest.json` + 8 renders |

The build now derives its layout instead of typing it: the tube's rim, the
enclosure's height, the board stack, the cell position and the solar bracket's
height are all solved from the contract at run time, so a change to a contract
number propagates instead of leaving a stale second copy.

## 1b. What the materials, markings and environment pass added

| | Before | Now |
|---|---|---|
| Geometry | 355 objects, 69,680 triangles (node only) | 364 exported objects, 243,968 triangles including the field context |
| Materials | colour, roughness and metalness only | `finishes` in the contract: 35 materials carry specular, coat, coat roughness, sheen and anisotropy, read by name from `FINISH_INPUTS` — a material the contract does not name is a build abort, not a silently defaulted surface |
| Surfaces | one noise bump per material | `surfaces` in the contract: 12 families, each with a fine stage, a coarse stage, a roughness spread and an optional axial stretch (draw lines, veins, crystal grain); `surfaceGrime` adds field dust to upward faces by world normal and height. The calibration that makes it visible is in the README — physically true micrometres are optically invisible at this framing |
| Engravings | none | `markings` in the contract: 9 legends (nameplate wordmark, rating pad, unit serial, CE/UKCA marks, three board silkscreens) placed by named anchors that each return the **exact surface** the legend belongs to, with `kind` deciding which side of it the ink sits on |
| Text | n/a | `meshkit.text()`, curve-to-mesh at `resolution_u = 6` — the default 12 cost 6,000 triangles for one 1.3 mm silkscreen |
| Environment | a grey plane and a world gradient | paddy: 420 flat blades in two greens at per-instance headings, 90 panicles of stalk + head, a water disc with wind chop, a hazy far bank, and a Nishita sky whose sun is shared with the sun lamp through `FIELD_SUN_*` |
| Lid stack | window, bezel, pad, gasket and lip sat 2.5 mm off the lid's face; the mouth ledge did not exist | see 3.1 — closed |

---

## 2. Closed — everything the old lists named

| Old gap | State now |
|---|---|
| 3.1 No wall thickness anywhere | **closed.** 2.5 mm walls, 5 mm lid, ribs, bosses, rails; the enclosure reads as a box, not a brick |
| 3.2 Glands, vent, gasket bead, tube window, ingress slots, collar, nameplate missing from Blender | **closed.** All built; the sheet's "Before → After" panel is the checklist and every row of it is in the model |
| 3.3 The PCB is 12 triangles | **closed.** 134 objects on the board — laminate, traces, pours, SMD passives, 2×18 headers, the OLED with its glass, the SX1262 can, the ESP32 module, standoffs, the USB-C envelope |
| 3.4 No fillets or chamfers | **closed.** Every box that would be moulded or machined carries a bevel |
| 3.5 Neither model is a shell | **closed for Blender.** The enclosure, lid and stilling tube are shells with real wall thickness |
| Blender has no linear dimensions | **closed.** The build asserts its own clearances; the validator checks the contract's part sizes against the exported manifest |

---

## 3. What is still open

### 3.1 The lid's gasket does not seal anything

Three numbers have to agree for a lid gasket to work, and none of the three do:

- the bead is drawn at y −102.7…−100.7 — **inside** the lid shell, which spans
  −105.2…−100.2, so the bead ends 0.5 mm short of the lid's sealing face and is
  completely buried in the shell;
- the body's gasket land (`cut_land`) removes **nothing**: its 5 mm band lands at
  JS z 32.5…37.5, and the rim cut it is meant to cut into already ends at
  z 32.5, so the cutter works entirely in air;
- the lid's lip stops 2.9 mm short of the body's inner wall, against a contract
  `lidLipClearance` of 0.4 mm.

Invisible in every render — it is a bead 2 mm thick behind a closed lid — and a
real fit bug the moment anything is printed. Fixing it is one coherent pass: put
the groove in the body's mouth wall (or the rim face), size it from
`gasketDepth`/`gasketWidth`, and place the lip from `lidLipClearance`.

### 3.2 The antenna whip is in the contract and not in the model

`topology.antenna` states a Ø11 × 168 mm whip with a quarter-wave rationale, and
the validator checks it (rule G13: longer than a quarter wave, shorter than a
full wave). The build draws the SMA bulkhead, its nut and centre pin — and no
whip. The customer's own realistic view shows no whip either, so the honest
reading is that the whip is a **field-fitted option** and the contract should say
so, rather than the build drawing a part the sheet does not show.

### 3.3 The dimension layer is not in the render set

`dimension_pass.py` is no longer called by the main build (the annotated view was
dropped when the render set was rebuilt around the eight sheet panels), and its
cross-check table is keyed on the pre-rebuild part names, so it would measure
nothing if it were called. The last annotated render is kept in
`frontend/public/blender/out/superseded-pre-rebuild/`.

Re-entering is a small job — the table wants to be object name → contract path,
the same shape as `part-bindings.json` — but it has not been done, and the
README's claim that the module "compares against the contract" describes where it
is going, not where it is.

### 3.4 Nothing here is a printable enclosure yet

`export_print_parts.py` exports 9 parts with a fatal missing-name check and a
material sanity check, so a rename cannot silently empty the set again. Two
limits remain, both honest:

- each file is one object, so a composite part exports as its shell only — the
  enclosure body's bosses, ribs and rails are separate objects and are not in the
  body's STL;
- `BED_MM = 200` is a guess. No printer has been chosen, so "does it fit the bed"
  is answered against a placeholder bed.

### 3.5 The web viewer's parity has flipped

The old assessment's complaint was that the web scene was detailed and the
Blender build was coarse. It is now the reverse. `hardware.js` applies the
contract to the parts it knows, so sizes arrive correctly, but three components
still draw pre-rebuild **shapes**: `SoilMoisture.jsx` (two tines at 98 × 23 × 5,
15 mm apart), `SolarPanel.jsx` and `StillTube.jsx`. They are the parts of the web
scene that no longer match the CAD.

### 3.6 Parameters with no source behind them

Carried and labelled, not hidden. These are the model's remaining guesses:

| Part | Value | Why it is still a guess |
|---|---|---|
| JSN-SR04T probe head | Ø24 × 42 | the datasheet gives the PCB module only |
| DS18B20 probe | Ø6 × 50 | the Maxim datasheet covers the bare chip, not the probe assembly |
| USB-C receptacle | 9 × 7 × 3 | no source for the V3 board's specific receptacle |
| SMA bulkhead | Ø9.5 × 20 | generic part proportions |
| Solar panel outline | 200 × 125 × 4 | our own choice; the sheet asks for a placeholder |
| Enclosure | 160 × 110 × 75 | the sheet states it; wall, fillets and gasket are ours |
| Stilling tube | Ø75 × 430 | our engineering choice for the JSN head and its beam |
| Cell holder clips | 3.2 mm bars | no sourced holder |

### 3.7 Smaller knowns

- `enc_c` (the interior camera) still aims at the enclosure's mid-depth while the
  lid is now flush, so the interior view is centred about 7 mm low. Cosmetic; the
  framing is correct.
- The stilling tube's below-ground length (54 mm) and the mast's buried 200 mm
  are drawn and visible in the studio views, because the cyclorama is
  camera-only. That is the convention for a product shoot: the buried geometry is
  part of the part.

---

## 4. Verdict

**For presenting and judging:** this is now CAD-grade for a hand-built model. The
assembly is coherent — the array sits on a solved bracket, the pivot bolt passes
through both lugs and both plates, the tube is a tube, the enclosure opens — and
every dimension that the sheet states is read from one file and checked by a
validator that fails loudly.

**For printing a working enclosure:** the box and lid print; the lid will not
seal (3.1) and the accessory exports are blockout (3.4). The gap between "prints"
and "seals" is the one real mechanical task left.

---

## 5. Recommended sequence

1. **Fix the lid seal as one pass** (3.1) — groove in the mouth, lip on the
   clearance, bead in the groove. Three numbers, one decision.
2. **Settle the antenna** (3.2) — either draw the whip or retire its contract
   leaves and record it as field-fitted.
3. **Re-derive the dimension layer** (3.3) against the contract, and put the
   annotated plan back in the render set.
4. **Re-author the three web components** (3.5) from the contract, so the viewer
   and the CAD are the same object again.
5. **Pick a printer and a bed** (3.4), then replace `BED_MM` and split the
   composite parts into per-print files.
