# FARM-WORLD-NOTES — AGRI-GRID V2 paddy environment

`farm_world.py` builds the farm; `farm-world.json` is the only number source
(no inline constants; `--selftest` audits every leaf — 839 paths, complete).
Geometry is authored in the JS millimetre frame (x, y=up, z) and parented to
the root object the caller passes in. `preview_farm.py` renders the farm ALONE.
`build_agri_grid_node.py` calls `farm_world.build_environment(root, mk, M,
CONTRACT)` from `build_context` and GATES its old inline environment (soil disc,
water disc, 420 blades, panicles, far bank) behind an early return, so nothing
double-builds. The farm hangs under one `ctx_farm` root; `set_context_mode`,
`model_bounds` and `product_objects` treat children of a `ctx_` root as scenery
(studio shots hide the farm, the field camera frames the NODE, export skips it).

## Verify / deploy / render

- Local: `python3 farm_world.py --selftest` → 17,208 objects, 1,371,668 tris
  (budget 1.5 M), leaf coverage complete (1028 paths read), EXIT 0.
- Deploy: `scp -q farm_world.py farm-world.json build_agri_grid_node.py preview_farm.py mechanical-contract.json mitaoe:~/agri-grid-3d/`
  (`mechanical-contract.json` must ride along, or the node build dies with
  `KeyError: 'submergeMm'`).
- Farm previews (900x620): `... blender --background --python-exit-code 1 --python preview_farm.py -- /tmp/farmprev` → `farm-hero.png farm-wide.png farm-closeup-paddy.png farm-awd-patch.png farm-bund-grass.png`
- Production field view (1600x1100, 160 spp): `AGRI_VIEWS=field ... blender --background --python-exit-code 1 --python build_agri_grid_node.py -- /tmp/agrifield` → `agri-grid-node-field.png` (prints `FARM-STATS` and node-only `BOUNDS`).

## Parameter sources (`$` comment in farm-world.json)

| Group | Source |
| --- | --- |
| `world` footprint/noise | PROXY — blockout's 16x13 m ground scaled to a 96x72 m farm |
| `water.levelMm` | `mechanical-contract.json` `siteContext.waterLevel` = 90 mm (M01/F01 shallow ponding); flat sheets, ripples are material rings at the tube spots |
| `bunds` | M07 raised packed soil; 16 segments incl. the NODE BUND crossing plot A through the origin so the node stands ON a bund (reference photo) |
| `plots` | 4 bunded plots; A flooded (node), B AWD dry-down (F02/S03), C/D far LOD; crop clears every bund by baseMm/2 + 60 mm |
| `crop` | S01/S02 20x15 cm transplant spacing, 2–3 seedlings per hill (C01); leaf sizes PROXY vs M08/M09; blade counts densified in pass 7 (early 6–10, tillering 7–10) so the rows read planted with water BETWEEN rows |
| `awd.tube` | M28/TNAU lowland water tube 40 cm x Ø15 cm, holes 2 cm pitch — PROXY fabrication |
| `awd.footprints`, `weeds` | M29 footprints 0.2–0.35 m; M12 weeds bund-biased + stolon strips (reference: roots exposed) |
| `path`, `channel` | M29/F05 path; channel from the blockout, PROXY sizes |
| `horizon` vegetation | M30 backdrop. INSTANCED prototypes: palm = curved ringed trunk + 16–20 leaflet fronds; tree = limbed trunk + layered clumps; scrub = leafy bushes 0.8–2 m; a channel-side palm line is the field camera's near background. Sizes PROXY |
| `materials.*` cracks | reference photos: Voronoi distance-to-edge crevices on bund and AWD bed (`farm_bundSoil`, `farm_mudDamp`); the flat terrain stays uncracked |
| `waterMaterials.*` | turbidity ramp + `transmission` 0.92/0.90 + warm `specTint` (pass 7: the 0.3-rough version read as a pale blue-grey sky mirror at the field camera's grazing angle); `water.bladeWetline` darkens blade bases at the ponding level; chop/ring per README |
| `views` | PROXY composition; judged by render |

## Known proxies

Farm footprint, plot layout, channel/path dimensions, view compositions,
vegetation sizes, algae counts, blade/panicle dimensions, walk-line footprints.
All marked PROXY in the JSON; a field photo or survey replaces them one-for-one.

## Fixed across the bpy passes

1. Noise `inputs["W"]` is a conditional socket — guarded, 4D first.
2. Water materials lack `variation`/`haze` — `.get` defaults in `_make_materials`.
3. `mk.place(parent=)` wants a rigid MATRIX — `_rigid_mx()` normalizes.
4. Farm parented to the root object (world transform preserved).
5. AWD tube/cutters: bmesh normals before the EXACT boolean; `_closed_volume`
   gate (`meshkit.volume()` lies on post-boolean n-gons).
6. Carve blend clamped >= 0 (bbox y-min −552 → −480).
7. Scrub scatter rejects plot/channel/path + margin (blobs were landing in crop).
8. Pass 2 (reference photos): terrain moved OFF the cracked material (honeycomb
   read as graph paper on flats) and the AWD bed ONTO it; scrub/tree/palm
   rebuilt as instanced prototypes; weeds widened + densified (blades were
   sub-pixel — only their shadows showed); palm leaflets widened, trunks
   darkened; pass 3 calmed the bund cracks (basket-weave read at range) and
   tightened the shrub fringe onto its mound (spiky-star read from above).
9. Passes 4-6: blade ribbons per M08/M09 widths; field camera re-framed
   (32 mm, waterline ~94 %H, ripple ring placed on `farm_waterPond.ring`
   only); stilling-tube hardware (boom, window ring, strut, service loop)
   verified against the contract numbers.
10. Field pass 7: near bunds (`bunds.near*`: 16 m radius, 45 mm stations,
    17-point profile, 90 mm clod-lump octave) + fused clod clusters
    (`satShare`) + deeper clods + wider/darker bundSoil cracks; crop density
    up (early 6-10 / tillering 7-10 blades per hill, `mergedBladesMm` 5);
    water warmed (base hex, rough 0.5, warm `specTint`, transmission 0.92/0.9)
    with blade bases darkened at the wetline (`water.bladeWetline`, applied by
    copying the reused blade materials); palm fronds switched to two-sided
    (backHex) + translucent materials instead of the shared canopy tones.

## Render verdict (what a field photo should replace)

- Node-on-bund field frame works: node on the crown, flooded rows around, palm
  line and channel behind. Bund now reads packed cloddy mud at 1-4 m (fused
  clods, crack network, broken waterline edge); water is warm brown-grey with
  blade bases visible at and just under the surface; palm crowns read
  mid-green with dark undersides only. Still open: the crack network only
  reads within a few metres; water goes pale sky-mirror past ~15 m (physical
  at this sun, but a reference photo of standing water would calibrate it);
  blade colour remains fairly uniform mint vs the reference's yellowing tips;
  trunk rings are geometry-only. A ruler photo of a bund cross-section, a near
  palm crown and the AWD crust would close these one-for-one.
