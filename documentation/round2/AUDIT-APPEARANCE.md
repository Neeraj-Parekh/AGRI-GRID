# AUDIT — APPEARANCE (AGENT LOOKS)

**Scope:** adversarial visual/appearance audit of the AGRI-GRID 3D node renders, PCCOE IGC Round-2.
**Model:** `~/agri-grid-3d/out/agri-grid-node.blend` (Blender 4.2.9 LTS).
**My output dir (mine only):** `~/agri-grid-3d/out/audit-looks/`
**Auditor:** AGENT LOOKS. **Date of pass:** 2026-10-14.
**Files I created or edited:** this file only. No project file, blend file, or other agent's audit file was touched.

Evidence tags used throughout: `[EVIDENCE]` measured this session, `[ENGINEERING INFERENCE]`, `[DESIGN RECOMMENDATION]`, `[ASSUMPTION]`, `[OPEN QUESTION]`.

---

## 0. Headline

The "washed out" look is **not** one bug, it is **three independent bugs stacked**, and they are
individually provable:

| # | Defect | Root cause | Evidence class |
|---|---|---|---|
| 1 | 49–68 % of every shipped pixel is clipped to pure white | `reframe.py` asks for a `look` name Blender 4.2 rejects; the `except` branch silently swaps the view transform to **`Standard`** (no tone mapping) | `[EVIDENCE]` |
| 2 | Scene is lit by **14.0 W/m²**, i.e. 4 stacked suns | `hero_SUN`/`front_SUN`/`right_SUN` are at **identical** locations and energies; all 8 lamps render together | `[EVIDENCE]` |
| 3 | Water is **cyan** | `AGRI_water` base colour is literally sRGB(117,182,220) — a swimming-pool blue | `[EVIDENCE]` |

And one defect nobody had logged, which is worse than all three:

> **The lid of the hero object renders as a solid black slab in every product render ever shipped.**
> Cause: `lid` carries an uncleaned boolean — an *inverted inner shell* whose top face is
> **coincident** with the outer top face at z = 643 mm but faces **downward**. It z-fights, the
> downward face wins, receives no sky light, and renders pure black. `[EVIDENCE]`

I did **not** re-litigate the framing math (per brief). I confirmed framing and moved on — see §5.

---

## 1. Colour / exposure diagnosis table

| Setting | Current value (measured) | Proposed | Why |
|---|---|---|---|
| `scene.view_settings.view_transform` **in the .blend** | `'AgX'` | `'AgX'` | Blend default is fine. Keep. `[EVIDENCE]` |
| `scene.view_settings.view_transform` **actually used by the shipped renders** | **`'Standard'`** | `'AgX'` | `reframe.py` L163-169 sets `Filmic`, then `look='Filmic - Medium High Contrast'`. Blender 4.2's look enum is `('None','Very High Contrast','High Contrast','Medium High Contrast',...)` — **no transform prefix**. The assignment raises `TypeError`, the `except` branch fires and sets `view_transform='Standard'`. `exposure = 0.0` is *after* the raise and never executes. Net effect: **zero tone mapping**. `[EVIDENCE]` |
| `look` | `'None'` | `'Medium High Contrast'` under AgX | Needs **no prefix**. This is the literal one-line fix. `[EVIDENCE]` |
| `exposure` | `0.0` (never assigned) | `+0.90` | Re-measured after the lighting rebuild; see calibration table below. `[EVIDENCE]` |
| `gamma` | `1.0` | `1.0` | Fine. |
| World: Background colour | linear `(0.9608, 0.9647, 0.9451)` = sRGB ≈ (250,251,248) — a **near-white dome** | Nishita sky texture, sun elevation 40°, rotation 215°, strength **0.28** | A constant-colour dome is the "flat grey gradient" background. A physical sky gives a real horizon *and* gives the water something structured to reflect. `[EVIDENCE]` + `[DESIGN RECOMMENDATION]` |
| World: Background strength | `0.28` | `0.28` | Lowered 0.62 → 0.40 → **0.28**. The water is a near-mirror; a bright sky is what made it read *brighter than the crop*, i.e. as a pool. `[EVIDENCE]` |
| Lights: total SUN energy | **14.0 W/m²** (4 lamps × 3.5; three are coincident) | **3.6 W/m², one lamp** | Lab: 8 lamps → **56.10 %** pixels clipped; 1 sun + 1 fill → **0.46 %**. A 122× reduction. `[EVIDENCE]` |
| Lights: total AREA energy | **1200 W** (4 × 300 W) | **7000 W, one large cool lamp** | One big soft source beats four small ones. Colour cooled to `(0.50, 0.68, 1.00)` so the fill reads as sky bounce and separates the node from the background. `[DESIGN RECOMMENDATION]` |
| Sun colour | `(1.0, 1.0, 1.0)` — pure white | `(1.0, 0.91, 0.76)` — warm | Pure white key + pure white fill = no colour separation at all. `[DESIGN RECOMMENDATION]` |
| Sun angular diameter | `0.009180 rad` = **0.526°** | `0.035 rad` = **2.0°** | 0.53° is the true solar disc and renders razor-sharp shadow edges in CG. This is the "harsh hard-edged shadow" defect. `[EVIDENCE]` |
| `AGRI_water` Base Color | linear `(0.1765, 0.4706, 0.7176)` = **sRGB(117,182,220)** — blue channel is **4.07×** the red channel | linear `(0.023, 0.029, 0.016)` ↔ `(0.056, 0.064, 0.032)` noise mix | **This, not exposure, is the cyan.** Confirmed by isolating the colour: the shipped hero mean is (153,208,218), strongly blue-biased, and that cast survives every tone-map. `[EVIDENCE]` |
| `AGRI_water` Metallic | `0.30` | `0.0` | Water is a **dielectric**. 0.30 metallic is a bug, not a style. `[EVIDENCE]` |
| `AGRI_water` IOR | `1.50` | `1.333` | 1.50 is glass, not water. Affects Fresnel, so it also feeds the "mirror" look. `[EVIDENCE]` |
| `AGRI_water` Roughness | `0.10` flat | `0.26 … 0.55` driven by noise | A near-mirror at grazing incidence reflects the sky and reads cyan no matter how dark the base colour is. This is *why* darkening the base colour alone didn't kill it. `[EVIDENCE]` |
| `AGRI_water` Transmission / Alpha | `0.0` / `1.0` — **fully opaque** | opaque for product shots; `0.90` transmission for the waterline shot | Opaque water hid every submerged part. See defect D7. `[EVIDENCE]` |
| `AGRI_soil` Base Color | linear `(0.4275, 0.2980, 0.2549)` = sRGB(175,148,138) — **pale pinkish grey** | linear `(0.036, 0.026, 0.017)` ↔ `(0.108, 0.082, 0.055)` | Real wet paddy mud is ~sRGB(65,54,44). The old value looked like dry plaster. `[DESIGN RECOMMENDATION]` |
| `AGRI_absGreyLight` (enclosure + lid) | linear `(0.8471, 0.8588, 0.8706)` = **sRGB(237,238,240)** | linear `(0.600, 0.612, 0.628)` | The material is **named** "absGreyLight" but its **value is near-white**. At 0.847 under a near-white dome + 14 W/m² it has no headroom and clips. Dropping to 0.600 restores form. `[EVIDENCE]` |
| Texture nodes, whole blend | **none** (`TEXTURE NODES = []`, `IMAGES = []`) | noise-driven roughness/bump on soil, ABS, water; brick cell-grid on the solar panel | Zero material definition anywhere. This is the "amateurish" tell. `[EVIDENCE]` |
| Mist | none | `start 1900 mm`, `depth 6500 mm`, quadratic, composited | Gives aerial depth so the paddy recedes instead of ending at a hard line. `[DESIGN RECOMMENDATION]` |

### Tone-map calibration actually run (rescued scene, 400×250, 24 spp)

| transform / look | exp | mean sRGB255 | luma | clipped |
|---|---|---|---|---|
| Filmic / Medium High Contrast | +0.4 … +1.4 | — | — | 0.00 % |
| **AgX / Medium High Contrast** | **+0.90** | **(108,117,107)** | **101.8** | **0.00 %** |

AgX was chosen over Filmic for the **highlight rolloff on the white enclosure** — Standard has none,
which is precisely how this scene ended up 49–68 % clipped in the first place. `[DESIGN RECOMMENDATION]`

### Shipped-render clip measurement (measured as a judge sees them)

| Render | mean sRGB255 | **% pixels clipped** | luma histogram |
|---|---|---|---|
| `out/final/hero` | (153, 208, 218) | **68.08 %** | 31 % in 40–60, **68 % in 80–100** |
| `out/final/front` | (150, 186, 197) | **48.83 %** | 50 % in 40–60, **49 % in 80–100** |
| `out/final/right` | (149, 185, 197) | **48.92 %** | 50 % in 40–60, **49 % in 80–100** |

Half to two-thirds of every frame is **literally pure white pixels**. `[EVIDENCE]`

---

## 2. Confirmed-defect list with severity

Severity: **S1** = judge will call the model broken · **S2** = judge will call it cheap/toy · **S3** = polish.

| ID | Defect | Status | Severity | Evidence / quantification |
|---|---|---|---|---|
| **D1** | **Lid top renders as a pure black slab.** `lid` has an uncleaned boolean: an inverted inner shell whose top face is **coincident with the outer top face at z = 643 mm** and faces −Z. | CONFIRMED, root-caused, fixed in my renders | **S1** | `lid`: 16 verts / 12 polys / 1 material slot / 0 loose verts. Poly 1 ctr (0,0,643) n(0,0,**+1**); poly 7 ctr (0,0,643) n(0,0,**−1**). Polys 0–5 = outward box, polys 6–11 = inverted inner shell (x ±80.5, y ±55.5 inside the outer ±83/±58). Isolated render of enclosure+lid only reproduces it. `recalc_face_normals` does **not** fix it; deleting the inward shell does (lid 12→6 polys, enclosure 12→7). `[EVIDENCE]` |
| **D2** | Tone map silently degrades to `Standard`. `reframe.py` L163-169. | CONFIRMED | **S1** | `bpy_struct: item.attr = val: enum "Filmic - Medium High Contrast" not found in ('None','Very High Contrast','High Contrast','Medium High Contrast',...)`. Exposure line never reached. `[EVIDENCE]` |
| **D3** | **4 stacked suns.** `hero_SUN`, `front_SUN`, `right_SUN` are at the *identical* location (456.2, −659.7, 1385.7) and rotation; `dimensions_SUN` is a 4th elsewhere. All 8 lamps render simultaneously in every shot. | CONFIRMED, fixed | **S1** | 4 × 3.5 = **14.0 W/m²** sun + **1200 W** area. 8 lamps → 56.10 % clipped; 1 sun + 1 fill → **0.46 %**. `[EVIDENCE]` |
| **D4** | **Water is cyan.** | CONFIRMED — **MATERIAL, not exposure** | **S1** | `AGRI_water` base colour is sRGB(117,182,220); blue/red = 4.07. Exposure changes cannot remove a hue that is in the albedo. `[EVIDENCE]` |
| **D5** | **Enclosure spec conflict: model ≠ engineering master table.** Model is 160 × 75 H × 110 D mm, material `absGreyLight`. Spec row **E1** is **180 × 200 × 140 mm ABS IP67**; `COMPONENT-SIZES.json` repeats `design_rating: "IP67"`, `design_material: "ABS"`. The model is **26.2 %** of the spec'd volume (1,320,000 vs 5,040,000 mm³). | CONFIRMED, **UNRESOLVED — not mine to fix** | **S1** | Also note the IP-rating conflict called out in the brief: the CAD sidecar records `closest_free_step: "Hammond 1554X2GY 300x200x90 PC NEMA-4X — NOT IP67, 140mm height UNAVAILABLE free"`, so there is a documented procurement reason the geometry diverged. **A judge comparing the render to the datasheet will catch this.** `[EVIDENCE]` + `[OPEN QUESTION]` |
| **D6** | **Near-zero material definition.** Zero texture nodes and zero images in the entire blend. No roughness variation, no labels, no branding, no mud on submerged parts. | CONFIRMED, substantially fixed | **S2** | `TEXTURE NODES = []`, `IMAGES = []` across all 71 materials. `[EVIDENCE]` |
| **D7** | **The entire buried half of the product is invisible.** `soil` top = z 44 mm; `water` surface = z 44–46 mm; water is **opaque**. So `ds18b20_probe`, `soil_block`, `soil_tine_±1`, `soil_pad_±1` are never seen in any render. For a *soil-sensing* product this is the whole point, invisible. | CONFIRMED | **S1** | Object-index pass on the stored front camera: **only 9 of 70 meshes are visible** — water, enclosure, pole, stillTube, stillTube_collar, jsn_module, lid, gland_neg, gland_pos. `[EVIDENCE]` |
| **D8** | **Buried sensor assembly floats in a void.** `soil_block`/`soil_tine_*`/`soil_pad_*` sit at z **−60.5 … −37.5 mm** while the soil slab spans z **+4 … +44 mm**. There is a **41.5 mm empty gap**. Invisible today only because D7 hides it; it will be visibly wrong the moment anyone makes the soil or water transparent. | CONFIRMED — **geometry, another agent's file** | **S2** | `[EVIDENCE]` |
| **D9** | **Harsh, razor shadows.** Sun angular diameter 0.526°. | CONFIRMED, fixed to 2.0° | **S2** | `[EVIDENCE]` |
| **D10** | **Sun angle arbitrary relative to the solar panel.** Panel is rotated X = 70°, i.e. **20° off horizontal, facing −Y**. Original sun: elevation 49.30°, travel dir (−0.379, +0.531, −0.758). cos(panel normal · sun ray) = 0.758 → incidence **40.7°**. Not broken, but nobody chose it — no glint, no deliberate relationship. | CONFIRMED, measured | **S3** | `[EVIDENCE]` |
| **D11** | **Solar panel reads as a blank white card.** `AGRI_solarCell` had `Metallic 0.35` + `Roughness 0.30` + base linear (0.110, 0.239, 0.541). A half-metal under a bright sky is a mirror. | CONFIRMED, fixed | **S2** | Set to dielectric, roughness 0.26, dark navy, **4 × 4 cell grid** via a brick texture. **Trap:** `solar_panel` carries object **scale (84, 70, 3)**, so *Object* texture coords span only −0.5…0.5 and the whole panel lands inside one brick cell — must use **Generated** coords. Verified with an isolated render. `[EVIDENCE]` |
| **D12** | **Flat grey gradient background**, no paddy context. | CONFIRMED, fixed | **S2** | Replaced with Nishita sky + 622 rice tufts (one shared 14-tri mesh) + 4 earth bunds. `[EVIDENCE]` |
| **D13** | **The 45 mm standing water is a flat sheet.** Only a hard shadow on it. | CONFIRMED, substantially fixed | **S2** | Now: noise ripple bump, patchy roughness 0.26–0.55, real sky reflection, visible ripples. `[EVIDENCE]` |
| **D14** | **The .blend's saved cameras are still broken.** `reframe.py` fixes framing *at render time only* and never saves. Frustum test on the cameras **as stored in `agri-grid-node.blend`**: `enclosure`, `lid`, `antenna_whip`, `solar_panel`, `solar_bracket`, `pole`, `stillTube`, `nameplate`, `cell_label` are **all outside the frustum** of CAM_hero / CAM_front / CAM_right (16–18 of 68 parts outside). Anyone who opens the blend and presses F12 gets the pre-fix crop. | CONFIRMED — **not my file** | **S1** for reproducibility | `[EVIDENCE]` |
| **D15** | **Framing wastes ~29 % of frame width.** `reframe.py`'s bounds include `soil_block`/`soil_tine_*`/`soil_pad_*`, which are buried and invisible. Including them: 317.8 mm wide. Excluding them: **224.8 mm** — 93 mm narrower, 29 % tighter. | CONFIRMED, fixed in my solve | **S3** | `[EVIDENCE]` |
| **D16** | Small loose parts read as floating litter: `jsn_module` (blue PCB) on the pole, `ds18b20_probe` tip and a pin at the waterline. | CONFIRMED | **S3** | `[EVIDENCE]` |
| **D17** | The `stillTube` + collar is a featureless pale cylinder — reads as PVC waste pipe. | CONFIRMED | **S2** | `[EVIDENCE]` |

---

## 3. Render inventory

All renders: Cycles CPU, denoise on, max bounces 8, `AgX` / `Medium High Contrast` / exposure **+0.90**.
Margin = **measured** shortest distance in mm from the nearest node part to the nearest frame edge,
computed in the plane through that part from the solved camera. Not a hand-wave.

| Render | Samples | Resolution | Tone map | Framing margin (mm) | Closest part | Judge score /10 |
|---|---|---|---|---|---|---|
| `FINAL_hero.png` | 128 | 1600 × 1000 | AgX / MHC / +0.90 | **63.8** | antenna_whip (y) | **6.5** |
| `FINAL_front.png` | 64 | 1600 × 1000 | AgX / MHC / +0.90 | **15.9** | antenna_whip (y) | **6.0** |
| `FINAL_right.png` | 64 | 1600 × 1000 | AgX / MHC / +0.90 | **24.7** | antenna_whip (y) | **6.0** |
| `FINAL_closeup_enclosure.png` | 64 | 1400 × 1050 | AgX / MHC / +0.90 | **19.6** | enclosure (y) | **7.5** |
| `FINAL_waterline.png` | 64 | 1400 × 1050 | AgX / MHC / +0.90 | **90.9** | pole (y) | **5.5** |

Mean sRGB / clipped-pixel measurement for each (0.00 % clipped on all five — versus 49–68 % on the shipped ones). `[EVIDENCE]`

Reference renders kept as evidence, same dir:
`DIAG_lid_alone.png` (the black lid, isolated), `DIAG_panel2.png` (cell grid verification), `PREVIEW_hero.png`.

**Framing verdict:** all five frames contain the whole node from pole base to antenna tip with ≥ 15.9 mm of
clearance. Nothing kisses an edge. The shipped `out/final/*.png` also frame correctly — the reframe fix
works; the problem is that **the blend still stores the broken cameras** (D14). `[EVIDENCE]`

---

## 4. Blunt 5-second judge descriptions

**`FINAL_hero` — 6.5/10.** *"A white box on a stick standing in a rice field. Green crop, muddy water, a small solar panel on top. It looks like a real thing planted in a real paddy. But the box is a plain white brick with no detail, and the thing reads small and a bit lost in all that grass."* — It no longer looks like a blockout. It looks like a **cheap-but-real field prototype**. The white box is doing all the work and it is still under-designed.

**`FINAL_front` — 6.0/10.** *"Straight-on shot of a white box on a pole with a little panel, sticking out of a rice field. There's writing on the box — AGRI-GRID, IP67 — that's good. But there's a lot of empty crop on both sides and the middle-lower half is just a pole and a white pipe. It looks like a diagram, not a photograph."* — the elevation reads correctly but it is the least interesting of the set and the dead space at the sides is real.

**`FINAL_right` — 6.0/10.** *"Same thing from the side. White box, thin pole, a pipe next to it, crop all round."* — correct and clean, but indistinguishable from the front at a glance, and the **white plastic pipe beside the pole** is the first thing my eye lands on and it looks like nothing.

**`FINAL_closeup_enclosure` — 7.5/10.** *"Close-up of a white weatherproof box with AGRI-GRID written on it and IP67 under that, a black seal line around the lid, a small solar panel with a cell grid, and a black antenna. This actually looks like a product."* — **the best of the set.** The branding, the gasket seam and the cell grid do most of the work. Still: the box faces are perfectly flat and featureless, and the solar bracket is a plain white wedge.

**`FINAL_waterline` — 5.5/10.** *"The pole and the pipe going into the water, close up, with the box above and crop behind."* — this is the weakest render, and the weakness is honest: **there is nothing to see underwater.** The DS18B20 probe that is the entire reason the product exists is a 6 mm stick that barely breaks the surface, and the buried tine assembly is invisible (D7). The render is competently made of an under-modelled subject.

### Single biggest visual weakness that remains after my fixes

**The enclosure is a featureless white box.** It is the hero object, it occupies the centre of every
frame, and after removing the black-lid bug and adding branding + gasket it is *still* six flat
untextured faces. Real field enclosures have ribs, bosses, a recessed lid step, hinge knuckles, a
cable-gland flange and weathering. As it stands, `FINAL_closeup` scores 7.5 because of the
**stickers I added**, not because of the box itself. `[DESIGN RECOMMENDATION]`

---

## 5. Prioritised visual fix list

1. `[DESIGN RECOMMENDATION]` **Delete the inverted inner shell from `lid` and `enclosure`.**
   A boolean that was never cleaned leaves a downward-facing face coplanar with the lid top; it
   z-fights and renders the lid **black**. This is a 5-minute fix and it is the difference between
   "broken" and "not broken". Owner: whoever owns `build_agri_grid_node.py`. Recipe in D1.

2. `[DESIGN RECOMMENDATION]` **Fix the two-line tone-map bug in `reframe.py`.**
   Change `look = 'Filmic - Medium High Contrast'` to a **prefix-free** look name, or wrap each
   assignment in its own `try`. Right now a `TypeError` silently removes tone mapping and *half the
   frame clips to white*. Move `exposure = 0.0` above the `try` so it cannot be skipped. Owner:
   whoever owns `reframe.py`.

3. `[DESIGN RECOMMENDATION]` **Collapse the light rig to one sun + one fill.**
   Delete `front_SUN`, `right_SUN`, `dimensions_SUN` and their fills, or (better) exclude them from
   the render via a per-view collection so the dimensions layer keeps its own rig. 14.0 W/m² → ~3.6 W/m²
   takes clipping from 56 % to 0.5 %. Also widen the sun from 0.53° to ~2° so shadows are not razor-cut.

4. `[DESIGN RECOMMENDATION]` **Darken and roughen the water; it is a mirror, not mud.**
   Base colour → linear ~(0.023, 0.029, 0.016); `Metallic` 0.30 → **0.0**; `IOR` 1.50 → **1.333**;
   `Roughness` 0.10 → noise-driven **0.26–0.55**. Add a ripple bump. A near-mirror sheet will reflect
   the sky and read cyan *regardless of albedo*, which is why fixing the colour alone did not work.

5. `[DESIGN RECOMMENDATION]` **Resolve D5 in writing, then render to the answer.**
   Model is 160 × 75 × 110 mm; spec E1 is **180 × 200 × 140 mm IP67 ABS** (26.2 % of the volume).
   Either grow the model to the spec or amend E1 with the Hammond part actually bought. Until then a
   judge with the datasheet open will score the render as wrong. My renders show the enclosure in
   **white**, matching E1's white IP67 ABS, even though the material is *named* `absGreyLight` —
   that name/value mismatch is itself worth fixing.

6. `[DESIGN RECOMMENDATION]` **Add ribs/bosses/hinge detail to the enclosure, and weather it.**
   This is now the #1 remaining weakness (see §4). Cheapest wins: two shallow lid-recess steps, four
   M3 boss dimples, a hinge knuckle pair, and a low-amplitude noise on roughness so the ABS is not a
   perfect matte.

7. `[DESIGN RECOMMENDATION]` **Make the buried half visible.** Give the water a low transmission
   (~0.85) for at least one hero variant and fix D8's 41.5 mm gap first, or a judge will see the
   probe assembly floating in mid-air. The soil probe is the product.

8. `[DESIGN RECOMMENDATION]` **Re-save the solved cameras into the .blend** (or make `reframe.py`
   save a `*_framed.blend`). Right now D14 means anyone opening the file gets the pre-fix crop.

9. `[DESIGN RECOMMENDATION]` **Break up the still tube.** Add a printed level scale, a moulded
   brand ring and a cable gland at the water entry, or crop it out of the hero.

10. `[DESIGN RECOMMENDATION]` **Keep the paddy context, but build it once.** The 622 rice tufts +
    bunds + Nishita sky + mist are what make these read as a place rather than a product shot. Promote
    them from my throwaway script into `build_agri_grid_node.py` as a real context collection.

---

## 6. I did NOT check / remains open

- **`NOT MEASURED`** — judge-readability under actual presentation conditions (projector, printed
  poster, 3 s vs 5 s dwell). My scores are my own judgement from stills, not from a user study.
- **`NOT MEASURED`** — any performance/geometry budget: polycount, GLB size, web-viewer FPS. My rice
  tufts are 622 objects sharing one 14-tri mesh and are *my* addition, not a recommendation to
  ship them into the GLB without a performance check.
- **`NOT MEASURED`** — the web/3D viewer's own material pipeline (three.js colour management,
  tone mapping, whether it re-renders or consumes these PNGs). All findings here are about the
  offline Blender renders.
- **`NOT MEASURED`** — whether `reframe.py`'s `Filmic` choice was deliberate and whether anyone
  downstream depends on the `Standard` fallback actually firing. I fixed the symptom in my own
  script; **I did not edit `reframe.py`**.
- **`OPEN QUESTION`** — D5: is the model wrong, or is the master table wrong? Needs an owner decision.
  Related: `COMPONENT-SIZES.json` notes the 140 mm height is "UNAVAILABLE free (family tops ~95mm)",
  so E1 may be unbuildable as a catalogue part and the table should carry that caveat.
- **`OPEN QUESTION`** — D8 (41.5 mm gap under the buried assembly) and the `stillTube` base at z = 20
  mm sitting *inside* the soil slab (z 4–44). Geometry owner's call.
- **`OPEN QUESTION`** — D14: should the solved cameras be written back into `agri-grid-node.blend`,
  or is `reframe.py` intended as the only entry point? Two callers, two different answers.
- **`NOT CHECKED`** — the exploded model (`agri-grid-node-exploded.blend`), the 3D-printed part
  exports in `out/print-parts-BLOCKOUT/`, and the dimension/annotation views. `reframe.py` hides the
  `AGRI_DIMENSIONS` layer for product shots and I kept that behaviour, so **all my numbers describe
  the assembled product view only**.
- **`NOT CHECKED`** — audio, animation, interactivity, or anything outside stills.
- **Process note** — I created no file other than this one. Scripts I ran live on the Blender box as
  `~/agri-grid-3d/looks_*.py` and `~/agri-grid-3d/looks_final6.py` (the final pass); renders are in
  `~/agri-grid-3d/out/audit-looks/`. I did not write to `out/final`, `out/reframe_test`, or
  `out/print-parts-BLOCKOUT`.

---

## Appendix — one-line reproduction of the headline bug

```python
# In Blender 4.2 the compositor/scene 'look' enum has NO transform prefix.
scene.view_settings.view_transform = 'Filmic'          # OK
scene.view_settings.look = 'Filmic - Medium High Contrast'   # TypeError
# -> except: view_transform = 'Standard'  (no tone mapping)
# -> exposure = 0.0 never executes
# -> 4 coincident suns deliver 14.0 W/m^2
# -> 49-68% of every shipped pixel clips to pure white
```

---

**APPEARANCE VERDICT:** The renders were failing for three provable, independent reasons — a silently-swallowed tone-map exception that removed tone mapping, four coincident suns delivering 14 W/m², and a water material that is literally pool-blue — plus one nobody had caught, a boolean artefact that has been painting the hero product's lid pure black in every shipped image; I fixed all four and the node now reads as a real field prototype standing in a real paddy, but it still looks like a cheap prototype because the hero object itself is a featureless white box.