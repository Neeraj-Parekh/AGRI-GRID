# AGRI-GRID 3D node — Blender build + MCP setup

Everything in this folder is the **non-web** half of the node model. The React
scene in `frontend/src/three/` is what visitors see on the site; this folder is
where the same node is built in Blender, checked against the registry, and
exported as CAD-format files.

**Nothing here runs on a laptop.** Blender, Cycles, the renders and the exports
all happen on the `mitaoe` Linux box over SSH. The files in `out/` are the result
of that run.

---

## 1. What is on the box

| Thing | Where |
|---|---|
| Blender 4.2.9 LTS | `~/blender/blender-4.2.9-linux-x64/blender` |
| Blender MCP server (djeada, 27 tools) | `~/agri-grid-3d/mcp/djeada-blender-mcp-server` |
| Python env (3.10.12) | `~/agri-grid-3d/.venv` |
| Build scripts | `~/agri-grid-3d/build_agri_grid_node.py`, `meshkit.py`, `validate_contract.py` |
| Shared numbers | `~/agri-grid-3d/mechanical-contract.json`, `part-bindings.json` |
| Bridge launcher | `~/agri-grid-3d/start-blender-bridge.sh` |
| Bridge logs | `~/agri-grid-3d/blender_mcp_logs/bridge.log` |

Box: `mitaoe@100.69.215.63`, 28 cores, 15 GB RAM, NVIDIA T1000 8 GB, Ubuntu 22.04.
Passwordless sudo. **Cycles renders on CPU**, not the GPU — CUDA is never used
here, so a driver change on the box cannot break the build.

---

## 2. Why there are two ways to drive Blender

The MCP server has two transports and both matter:

**`transport="headless"`** spawns a fresh `blender -b` per call. Needs no GUI.
Good for one-off scripts and for the initial build, but it means every call
re-opens the file, and the higher-level tools (`blender_object_create`,
`blender_material_assign`, `blender_render_still`, `blender_export_gltf`, …) go
through the **bridge**, not the headless transport, so they are unusable on their
own.

**the bridge** is a socket server *inside a running Blender*, on
`127.0.0.1:9876`. This is what all 27 tools actually call. A desktop install runs
it from Blender's GUI. This box is headless, so
`~/agri-grid-3d/blender_bridge_server.py` stands in for the GUI.

### Starting the bridge

```bash
ssh mitaoe@100.69.215.63
~/agri-grid-3d/start-blender-bridge.sh start     # or stop | restart | status
```

`bpy.app.timers` does **not** fire in background Blender once the startup script
returns, so the bridge script drains the request queue itself and also runs the
async `JobManager` on the main thread. Without that drain loop, requests queue up
forever and every tool call hangs.

### From a client (this is what the `blender` MCP entry does)

`~/.config/opencode/opencode.json` registers the box as a local MCP server:

```json
"blender": {
  "type": "local",
  "command": [
    "/usr/bin/sshpass", "-p", "mitaoe", "ssh",
    "-o", "StrictHostKeyChecking=no",
    "-o", "ServerAliveInterval=30", "-o", "ServerAliveCountMax=6",
    "-o", "PubkeyAuthentication=no", "-o", "PreferredAuthentications=password",
    "mitaoe@100.69.215.63", "~/agri-grid-3d/run-blender-mcp.sh"
  ],
  "enabled": true
}
```

`mcp_call.py` in this folder is a thin client that reaches the same server over
the same pipe, for use in a session that started before that entry existed.

**Password auth is forced on purpose.** Public-key auth *looks* like it works —
the server sends `Server accepts key` — and then the connection stalls and never
completes. Not worth chasing: `~/agri-grid-3d/.ssh/authorized_keys` holds one
key that behaves this way. Use `-o PubkeyAuthentication=no
-o PreferredAuthentications=password`.

---

## 3. The build

```bash
ssh mitaoe@100.69.215.63
cd ~/agri-grid-3d
~/blender/blender-4.2.9-linux-x64/blender --background \
    --python build_agri_grid_node.py -- ~/agri-grid-3d/out \
    --export                                    # geometry + manifest

# the exploded view is a SECOND run, and the only way to get it
~/blender/blender-4.2.9-linux-x64/blender --background \
    --python build_agri_grid_node.py -- ~/agri-grid-3d/out --explode

# iterate on geometry or lighting at this rate instead
AGRI_VIEWS=hero,interior ~/blender/blender-4.2.9-linux-x64/blender \
    --background --python build_agri_grid_node.py -- /tmp/agrid --preview
```

One assembled run produces, in `out/`:

* `agri-grid-node-{hero,front,right,back,interior,sensors,field}.png` — the seven
  assembled views
* `agri-grid-node.blend`, `.glb`, `.obj` (+`.mtl`), `.stl` — geometry only
* `export-manifest.json` — every object's world-space bounding box, measured
  from the mesh, which is what `validate_contract.py` checks

and the `--explode` run adds `agri-grid-node-exploded.png`.

Both variants are built from the **same numbers** the web scene reads
(`frontend/src/three/mechanicalContract.js` re-exports the contract and
`hardware.js` takes its sizes from it), so a judge who opens either one sees the
same geometry. Scene units are **millimetres**.

**The exploded view cannot share a run with the assembled views.** `build()`
creates the objects, so calling it a second time in one process duplicates the
node rather than separating it, and `apply_explode()` moves what is already
there. `render_views()` enforces the pairing from both sides — an `--explode` run
renders `exploded` and nothing else, an assembled run cannot render it — because
the failure mode of getting that wrong is a picture labelled "exploded" that is
not.

### Per-view resolution is a framing decision, not cosmetics

The node is 641 mm tall above ground and 246 mm wide (the mast carries another
200 mm below the ground line, which the camera bound clamps at z = -12). In a
1.45:1 landscape frame it fills the
height and leaves a third of the width as empty backdrop, so the four whole-node
views shoot 4:5 portrait and the three detail views stay landscape. The fit
solver reads the aspect off the scene, so the framing follows the `res` without a
second set of numbers.

### Lighting

A studio cyclorama, four suns (key, rim, fill, bounce), one large AREA for the
specular shape a bare sun cannot give, and a world.

There is one non-obvious rule in it. **The cyclorama is set
`visible_diffuse = False` / `visible_glossy = False`, so it is camera-only.** A
sweep that participates in light transport is an integrating sphere — it wraps
the subject, it is the largest surface in the scene, and every bounce off it
returns off the subject and comes back. Three attempts at tuning it as a
reflector landed the box's lid at 1.02, then 0.94, then 0.91 of the background,
because once the bowl lights the room the subject's value is set by the bowl and
no key setting moves it. As a camera-only surface it keeps everything a sweep is
for (seamless wall, receives light, takes the contact shadow) and loses the one
thing it was never meant to be, which is the light source. The room is then lit
by the world and the four lamps, so those numbers mean what light-rig numbers
normally mean.

`AGRI_SWEEP` (default 0.40) and `AGRI_EXPOSURE` (default 0.0) are overridable
because they are judged by eye against the customer's own panels rather than
derived from anything. Nothing else in the rig is.

### The interior needs its own exposure

An open box in a bright studio is brightly lit inside by construction: all four
suns and the environment see the cavity directly through the open lid and nothing
occludes them. The interior view therefore carries `ev: -0.20` against the 0.0
base, which brings the cavity's white mouldings back to a readable grey without
touching the exterior shots. The view also suppresses `SOL_` — the panel hangs
over the box and no camera framing can separate them, so taking it off is the
same move as taking the door off.

---

## 4. The dimension layer

`dimension_pass.py` is the part that addresses "the model is incomplete in
dimensions". It is **not** called by the main build any more — the annotated view
was dropped when the render set was rebuilt around the eight sheet panels — but
the module is still importable and still the place to re-enter from.

It **measures** each part's world-space bounding box out of the finished scene and
compares it with its own `REGISTRY` table; a mismatch is printed and the run still
completes.

**It is stale since the rebuild, and this is the honest state of it.** The
`REGISTRY` is keyed on the pre-rebuild part names (`enclosure`, `heltecBoard_pcb`,
`stillTube`, ...), so every lookup would miss and it would measure nothing. The
direction of travel — and what the module's design wants — is for the table to be
object name → contract path, the same shape as `part-bindings.json`, so the
numbers are read from `mechanical-contract.json` rather than typed a second time.
That has not been done, which is why the annotated plan is not in the render set
and the last one it produced is in `out/superseded-pre-rebuild/`. The gap register
(`AGRI-GRID-3D-MODEL-GAPS.md`, §3.3) tracks it.

Labels sit on the paddy floor in two concentric rings (340 mm and 470 mm) rather
than just outside each part. Placing them per-part put the PCB, the radio can, the
OLED, both cells and the battery shield within ~60 mm of each other and the
labels collided into an unreadable pile. The ring keeps each part's **angle** —
measured from the node centre, so leader lines never cross — and shares the ring
between them.

### Exports exclude the dimension layer

The labels are `FONT` curves with no mesh data. Handing them to a glTF / STL /
OBJ / FBX exporter is at best skipped and at worst a hard failure, and they are
annotations rather than product geometry. `export_all()` therefore selects only
the model meshes and exports with `use_selection`. A CAD or slicing consumer gets
the node alone; the labels live in the renders, where they can be read.

Labels sit on the paddy floor in two concentric rings (340 mm and 470 mm) rather
than just outside each part. Placing them per-part put the PCB, the SX1262 can,
the OLED, both cells and the battery shield within ~60 mm of each other and the
labels collided into an unreadable pile. The ring keeps each part's **angle** —
measured from the node centre, so leader lines never cross — and shares the ring
between them.

The `dimensions` render is framed on the labels alone, because framing on the
model plus labels at once shrinks both and makes the node a speck.

### Exports exclude the dimension layer

The labels are `FONT` curves with no mesh data. Handing them to a glTF / STL /
OBJ / FBX exporter is at best skipped and at worst a hard failure, and they are
annotations rather than product geometry. `export_all()` therefore selects only
the model meshes and exports with `use_selection`. A CAD or slicing consumer gets
the node alone; the labels live in the renders, where they can be read.

---

## 5. Bugs that were already solved — do not re-debug these

Each of these produced a render that looked like a *different* problem, which is
why the list is long. All are fixed in the committed scripts.

| Symptom | Actual cause | Fix |
|---|---|---|
| Nothing renders at all, pure background | Camera `matrix_world` stayed at (0,0,0) after setting `.location` | `scene.frame_set(scene.frame_current)` before every render |
| Nothing renders, but the geometry is there | Default `camera.data.clip_end` is **1000**, and the scene is in millimetres — everything past a metre was clipped | `clip_start=1`, `clip_end=100000` |
| Whole image washed out, looks empty | `Background` node at strength 1.0 is **emissive**, so it is a giant softbox, and an AREA fill at energy 300 over a model-sized disc | World background 0.28; SUN 3.0, fill 45 |
| Model built upside-down underground, water above | Root roll sign: −90° maps JS +Y to Blender **−Z** | `ROOT_M = Matrix.Rotation(radians(90), 4, 'X')` |
| Node is a speck on an empty field | Context planes 1800 mm wide | 5000 mm, sized to the label ring |
| Lid lands 600 mm below the box | `localTo` children parented to the root instead of their parent | parent to the real parent (board, enclosure) |
| Lid 160× too large, camera framing explodes to 14 m | Child transforms composed on a parent whose **scale** was already baked into its `matrix_world`, so scales multiplied | parents pass down rigid (rotation+translation) matrices only |
| Pole, cells, antenna, stilling tube all lie flat on the ground | **Blender's default cylinder axis is +Z, not +Y** — Three.js is +Y | bake a −90° roll into the cylinder mesh |
| Ground plane is a vertical wall hiding the node | A plane is thin along JS +Y (up), written as thin along JS +Z | `(w, t, d)` = `(1800, 2, 1800)` |
| Public-key SSH stalls after "Server accepts key" | sshd accepts then never completes | force password auth |
| MCP `script_path` rejected | The bridge only runs `.py` from approved roots (the `.blend`'s directory) | pass inline `code` that does `exec(open(path).read())` |
| Boolean "applied" but the box stayed solid | `modifier_apply` silently no-ops unless the object is **selected** as well as active. Exit code stays 0 | `select_set(True)` + `objects.active`, then assert on the operator's return value |
| Boolean check fired on a *correct* hollow box | A hollow open-top box is 12 polygons — the same count as the "unchanged" cube | verify by enclosed volume, never by face count |
| "Boolean removed no material" on a good cut | "before" volume was read from the **evaluated** mesh, which already contains the unapplied modifier's effect | read the raw mesh for "before", the evaluated mesh for "after" |
| Solar panel measured 66.8 mm instead of 70 mm | measuring the **axis-aligned bounding box** of a 20°-tilted slab — that is its projection, not its size | measure local mesh extent x `matrix_world` scale |
| Enclosure stood 110 tall / 75 deep instead of 75 / 110 | the two axis values were transposed, and nothing caught it because the check compared only the largest axis | full sorted-tuple comparison; `Enclosure.jsx` is the authority on which axis is vertical |
| "Labels" button does nothing | ProductViewer held `labels` state but never passed it to LabelLayer | pass `labels={labels}` |
| Assembled 3D view shows no dimensions | LabelLayer returned `null` when assembled, and `nodeAnchors` returned `{}` | label `PARTS[].extern` parts at explode 0 |
| Closed enclosure measured 80 mm against a contract that says 75 | The rim cutter removed a 5 mm slab — a cutter WIDER than the part cannot leave a rebate, only a shorter part — and the lid was then placed at `d/2 + shell/2`, beyond the rim | cut `shell_t + 2` deep from `d/2 - shell_t/2`; lid at `d/2 - shell_t/2`; the check measures the COMBINED extent, not the sum of two spans |
| Every hex nut 13 % too small | `meshkit.hexagon(dia)` takes the CIRCUMSCRIBED diameter, and an across-flats figure was being passed straight in | `NUT_AF` table for ISO 4032 + `hex_across_flats()` |
| Portrait frames solve ~20 % too close | `sensor_fit = 'AUTO'` maps `sensor_width` onto the LONG edge, so a 4:5 frame was solved against its height | `sensor_fit = 'HORIZONTAL'` |
| Two small marks on the solar panel's face in every frame | The pivot bolt was placed at the array's own mid-plane, so an 8 mm bolt crossed a 4 mm slab and stood 2 mm proud on both sides | bolt moved behind the panel, through the back lugs |
| Second small mark, same panel | The mount's side plates stood up through the array — a solid box crossing a tilted slab | panel pivots on the plate's top-front corner, the one point they can share |
| Solar panel stood 22° off VERTICAL | `tiltDeg` is the angle of the array's FACE from the ground (sourced to "20 deg for the Indian latitude band"), and the build applied it as a rotation of −22° to a panel that started on edge | rotate by `-(90 - tilt)` |
| Right-hand view read the world gradient instead of the backdrop | The sweep's −x wall faces away from the key, so it was receiving nothing but the environment | the sweep carries its own emission |
| Sweep made bright → whole scene washed out | An emissive cyclorama that participates in light transport is an integrating sphere | `visible_diffuse = False`, `visible_glossy = False` |
| Battery read as a dark cabinet with two blue windows | Two per-cell slots at 86 % of a cell's diameter leave 30 % of the frame's front face standing between and beside them | one window across both cells |
| LoRa / ESP32 shield cans rendered dark grey in a bright cavity | A fully metallic surface is a mirror of what is around it; inside a cavity walled in dark green FR4 an 0.30-roughness metal renders the shadow it reflects | `shieldCan`, metalness 0.40 |
| Stilling tube 456 mm against a contract that says 430 | `tube_bottom_y` was pinned to a hardcoded −80 floor instead of being derived from the rim and the length | `tube_bottom_y = tube_rim_y - stillingTube.length` |
| Array sat 82 mm past the mast and 17 mm high, pivot bolt hanging in clear air in front of the bracket, lugs under the middle of the array | `P(obj, parent, offset, rot)` composed the offset as `parent @ R(rot) @ T(offset)` — the translation landed INSIDE the child's own rotated frame. Identical to the docstring for the 358 parts with no rotation, so nothing showed; the panel and the enclosure's four boss ribs are the only two that have one | `P` is `mk.place(obj, offset, rot, parent=parent)` — offset in the parent's frame, as documented |
| Second small mark, same panel, again | The pivot was defined on the plate's top-front corner and then applied to the panel's MID-plane, so the plate's top edge stood 2.2 mm up into the underside over its last 5 mm | the pivot is the point where the underside rides on the bracket's corner; the panel's box is placed `d/2` along its own normal from there |
| Pole stood 17 mm through the array at its front rim | The bracket's height was a picked number (the collar sat 56 mm below the pole's top). The array's plane rises at `tiltDeg` from the pivot, so the closest approach is the pole's top rim on the LOW side, `od/2` forward of the axis | height solved: `pivot_h = mast.length + ARRAY_CLEAR - (pivot_z - od/2)·tan(tilt)`. `ARRAY_CLEAR` (6 mm) is the one owned figure in it |
| Both mount plates floated 24 mm off the collar, and the gussets meant to brace them were coplanar with the plates and touching nothing | `pivotX` puts the plates 52 mm off the pole's axis; the collar's outer radius is 27.6 mm. Nothing in the assembly crossed that gap | a tapered saddle per side, 1 mm INTO the collar's wall (a weld is material, not a gap) out to the plate's inner face |
| Arc bolt heads stood 1.5 mm proud of the plates' inner faces | They were centred in the plate, so `plateThick + 3` put them through both faces — and the new saddle is against the inner one | heads outboard: `plateThick + 2` long, offset +2 off the plate's centre |
| Stilling tube rendered with a 34 mm NECK — a pipe that looks snapped and glued back together, clearest in the exploded view | The two ingress slots were cut `od * 0.55` (41 mm) wide at +/- `od / 2`, i.e. boxes whose outer edge is 20 mm past the rim. Between them they removed every scrap of wall for \|x\| > 17 over a 34 mm band | each slot is 18 mm wide at `od / 4`, leaving 10 mm of shell outboard of it; the silhouette stays round |
| Lid window, bezel, rating pad, gasket and lip all sat 2.5 mm out along the lid's own axis — the pad floated above the face and the lip hung inside the lid | All five took their z from the rim plane while building it as `±d/2` offsets, so the whole group inherited the same `+shell_t/2` bias. It survived because the hinges and latches were measured from the rim plane and were right, and no check compared a lid part to the face it belongs to | every one of them now takes its z from `land_geometry()`, which names the FACE the part hangs on, and `check_lid.py` measures each against that face |
| The lid's internal mouth ledge did not exist, and the land cutter had been "working" for weeks | `cut_land` subtracted a cutter that lay entirely in air — the boolean ran, returned FINISHED and removed nothing, and the check only asserted that it ran | the land is UNIONed into `ENC_body` from `land_geometry()` with `LEDGE_OVERLAP` / `LEDGE_RECESS`; the gasket ring and the lip both read the same function, so the seat cannot drift from the part that sits in it |
| Every baked texture came out flat: the normal map exactly (128,128,255), the roughness exactly the material's base value, and one PNG per resolution byte-identical for all materials | The bake copy's cleanup pass dropped the build's coordinate nodes with an `n is not tex` identity test. bpy node wrappers do not survive node creation, so the test failed and deleted the TexCoord the feed had just made — the SeparXYZ was left unlinked and every noise node evaluated at UV (0,0) | remove the build's TexCoord/Mapping nodes FIRST, then create the feed's own UV source; compare nodes with `==`, never `is` (§8) |
| Baked tile seam measured ~3.3× the interior difference | the seam metric ran on the WRAPPED array, where the outer 8 px have been replaced by values 15 px away, and compared that step against 1 px interior neighbours — it was measuring autocorrelation, not a seam | measure the seam on the raw bake: adjacent across the wrap vs adjacent inside it |
| `--textures-dir` run died on a missing `absBlack_normal.png` | the reuse branch typed its own filename pattern (`<key>_normal.png`) while the bake writes `AGRI_bake_<key>_normal.png` | one `stem` string feeds the bake, the reuse and the report |

---

## 6. Rebuilding something in `out/` only

The bridge has a live `.blend` open. A **headless** run (section 3) writes a new
file on disk but does not touch that process, so the bridge keeps serving the old
scene until it is restarted. After a rebuild:

```bash
~/agri-grid-3d/start-blender-bridge.sh restart
```

Rebuilding through the bridge instead is possible but resets
`bpy.context.scene` mid-run and drops the MCP connection, so the headless path is
the one to use.

### What lands in `out/`

The web page (`frontend/src/pages/Hardware.jsx`) downloads from
`public/blender/out/`, so the names there are an interface. Two runs fill it:

```bash
AGRI_VIEWS=hero,front,right,back,interior,sensors,field \
  blender --background --python build_agri_grid_node.py -- /tmp/prod --export
AGRI_VIEWS=none blender --background --python build_agri_grid_node.py \
  -- /tmp/prodx --explode --export
```

```
agri-grid-node.glb / .obj + .mtl / .stl     assembled; geometry + materials
agri-grid-node-exploded.glb                 the --explode run's geometry
agri-grid-node-assembled-{hero,front,right,back}.png
agri-grid-node-{interior,sensors,field}.png
agri-grid-node-exploded-hero.png
superseded-pre-rebuild/                     cutters-and-paste history: what the
                                            rebuild replaced, kept rather than
                                            deleted so a link never 404s
superseded-flat-materials/                  the pre-bake GLBs (flat base colour,
                                            metallic and roughness factors only),
                                            kept for the same reason
```

The two GLBs above are the BAKED ones (§8): their materials carry the build's
surfaces as embedded normal and ORM maps plus per-vertex grime. The OBJ, MTL and
STL are still the build's own geometry-only exports.

The `.blend` master is deliberately not copied into `out/`: it is ~10 MB and no
page fetches it. It stays with the build on the box.

---

## 7. The mechanical contract, and the validator that holds it

`mechanical-contract.json` is the single source of truth for the node's
dimensions and positions. Two consumers read it:

* `build_agri_grid_node.py` — the Blender build, through `CONTRACT['revisions'][rev]`
* `frontend/src/three/mechanicalContract.js` — the web viewer, which re-exports
  the contract and applies the bound values to the `hardware.js` registry

It is split by revision (`rev1`, `v2`) because the Rev 1 node and the V2 node are
different products that share a component set.

### Layout is DERIVED, not typed

Nothing in the build types a position that can be computed. `tube_rim_y` comes
out of the blanking geometry, `tube_bottom_y` out of the rim and the cut length,
`enc_y` out of the soil probe's buried depth, `pcbstack_x` and `batt_x` out of the
cavity's inner width and the part count. The build prints a `LAYOUT` line every
run so a change in any of those is visible as a change in the numbers that depend
on it.

Where a value is genuinely geometric rather than a free parameter — the lid face
has four corners — the build ASSERTS against the contract instead of consuming
it, so a contract that says five bosses fails the build rather than adding one.

### Surfaces, and why the first two passes failed

`finishes` is a material's personality (coat, sheen, specular, anisotropy). `surfaces`
is its roughness STRUCTURE, one entry per material family, and `surfaceGrime` is the
field dust. Both are read by `surface_stochastic()` and `surface_grime()`.

The first pass had one noise bump per material, which is a texture and not a surface:
a real moulding is rough at three scales at once, and its roughness wanders between
them. The second pass failed the other way. It used physically honest numbers — mould
flow really is 10 to 30 µm — and rendered as nothing at all. At 2000 px per metre a
12 µm bump is a fraction of a degree of normal perturbation, and the eye reads surface
structure through the specular, which needs tens to hundreds of microns of apparent
relief. So the contract holds the CALIBRATED numbers, and the calibration is:

* **Features under about half a millimetre are sub-pixel at this framing.** The fine
  stage runs 0.3–0.8 mm, the coarse stage 2–30 mm. Both are about an order of
  magnitude above the physical truth, and they are what the render needs.
* **The roughness spread is the strongest cue.** `roughRange` 0.08–0.14 wandering
  across the face is what stops a moulding reading as clay; the bump mostly modulates
  how it catches the key.
* **The key light is tight** (3.5 deg of angular size), for the same reason. A wide
  soft source spreads one highlight across the whole feature set and undoes the work.
* **The look is per view:** `AgX - Punchy` on the sweep, `AgX - Medium Contrast` in
  the field.
* **Dust is not a texture.** `surfaceGrime` masks world normal-z against world height,
  patched by noise, mixes a dust colour into the base and raises a fine bump. The
  square root on the up component is what gives a 22 deg panel a real deposit rather
  than a third of a top face's.

**glTF carries none of it.** Base colour, metallic and roughness export as FACTORS;
procedural node trees do not. `out/*.glb` therefore shipped the flat material for as
long as the build existed, and §8 is the baking job that closed that gap for the
GLB. It does not close it for the canvas: the interactive viewer builds its own
procedural R3F geometry in `ProductViewer.jsx` and never fetches a GLB, so the bake
reaches the file a visitor downloads, not the model on the page.

### `validate_contract.py`

```bash
python3 validate_contract.py --manifest out/export-manifest.json -q
python3 validate_contract.py --manifest out/export-manifest.json --json report.json
```

Five sections: the contract's own internal consistency, the registry parity
between `hardware.js` and the contract, the export checks, the coverage of the
contract's keys by a consumer or a rule, and the binding table
(`part-bindings.json`).

**The coverage check is the point of the file.** Every leaf in the contract has to
be either read by a consumer, checked by a rule, or declared `INFORMATIONAL` with
a stated reason. A dead key reads as authoritative to anyone who opens the file
and finds a number sitting next to a `provenance` field, so a key with no consumer
is a contract defect, not a tidiness issue. Retired keys are named explicitly so
a merge cannot bring them back.

**Export expectations carry a per-row tolerance with a stated reason.** Default
0.75 mm; the solar panel's rows get 1.75 because the array is beveled 3.2 mm on a
4 mm edge and the bevel clamps against the thickness, pulling the outer face
planes in about 0.9 mm a side. A check loosened until it passes teaches nothing,
so a row that needs a looser bound has to say why in the same tuple.

## 8. `bake_for_glb.py` — the surfaces, baked into the GLB

The gap in §7 has a GLB-shaped half and this script closes it. It imports the build
from a snapshot directory holding `build_agri_grid_node.py`, `meshkit.py` and
`mechanical-contract.json` (their md5s land in the report; the script never edits
them), bakes one texture set per material, re-implements the grime and the
per-object variation as a `COLOR_0` attribute, rewrites each material the way the
exporter understands it, and exports.

```bash
blender -b --python bake_for_glb.py                    # out/agri-grid-node.glb
blender -b --python bake_for_glb.py -- --explode --textures-dir out/textures
```

The exploded node still needs its own process (§3), and that second run REUSES the
first run's PNGs instead of re-baking them — two runs that each roll their own
noise ship two GLBs whose surfaces do not match.

**Tileability, by a 4D torus.** Blender's noise is not periodic, so a card bake of
it does not wrap. Every Noise/Voronoi node in a bake copy is fed a coordinate built
from the card's UV that sweeps the tile's millimetres around a 2-torus in the
node's 4D input space (the `u` axis, radius `scale · tile / 2π`) and around a
second `stretchZ`-flattened torus in `Z, W` (the `v` axis). Any fractal of that
coordinate is periodic on the tile by construction, so the seams are structural
rather than tuned: the report measures adjacent-across-the-wrap against
adjacent-inside for all 36 textures, and the committed set runs 0.86–1.17 against a
target of 1.

**What each material gets.** NORMAL (tangent space) plus ORM (R = AO = 1, G =
roughness, B = metallic) at 1 mm/texel: 256 px for most materials, 512 px for the
four that fill the release frames (`absGrey`, `absGreyDeep`, `galvSteel`,
`pvcPipe`). The bake copy is the material the RENDER has — the build's own
`meshkit.material` and `surface_stochastic` called again with the contract's family
numbers — not a hand-rebuilt approximation of it, which is how a bake copy silently
stops matching the render. On export `roughnessFactor` and `metallicFactor` are 1
and the ORM's G/B reach the BSDF through a Separate Color node; its R reaches the
exporter as Occlusion through the `glTF Material Output` group.

**UVs are world-scale.** A per-face dominant-axis cube projection in world
millimetres divided by that material's tile, so texel density is constant across the
model and a UV seam is a 90° face turn rather than a stretch. 347 of the 366 product
meshes carry the projection; the two wire looms are CURVE objects evaluated to
meshes first (the same geometry the exporter would write) because a curve has
nowhere to put a UV layer.

**Grime and per-object variation, as vertex colour.** `COLOR_0` carries what a
factor cannot. The dust mask is `cover · sqrt(max(nz, 0)) · heightRamp(z) ·
patch(p / 1.2 mm)` on the contract's own numbers, and a variation material's tone
comes from a name-hashed stand-in for Object Info's Random. glTF MULTIPLIES
`COLOR_0` into `baseColorFactor` while the render MIXES dust into the base, so the
exported factor is raised to the component-wise `max(base, dust)` and the vertex
colour is `lerp(base, dust, mask) / factor` — the same arithmetic rearranged so a
multiply can produce a mix. 204 objects carry it.

**What is deliberately not carried.** The legend inks (their structure is below the
stroke width of the text) and the glass/polymer optics (`roughRange` 0.03), both of
which their factors already carry at the scale they are read at; and
`surface_grime`'s own 1.2 mm dust bump, which is anchored to world height and is
therefore not tileable. Those materials keep the flat surface the GLB always had.

`out/bake-report.json` records the build md5s, per material the tile, resolution,
PNG bytes and seam ratios, the vertex-colour and UV object counts, and the GLB's
sha256. `--budget-mb` (default 15) warns when the export crosses it. The committed
pair is 12.3 MB each — 6.2 MB of embedded textures and 6.1 MB of geometry — against
4.3 MB before the bake; the pre-bake files are kept in
`out/superseded-flat-materials/` rather than deleted.

---

## The V2 enclosure study (`build_v2_enclosure.py`)

Standalone on purpose: the Rev 1 node build is the release model, this is the
enclosure fit check. It imports only `meshkit`, so it runs while the node build is
being edited (and prints its arithmetic instead of trusting the eye).

    blender --background --python build_v2_enclosure.py -- /tmp/v2 [--preview] [--open] [--layout]

    (no flags)  build + fit report, a few seconds, no render
    --preview   add the render: default = closed hero; --open = lid lifted;
                --layout = orthographic top view with the lid removed, which is the
                readable one for internals because no rim can occlude the floor

Numbers, and where each came from (the script docstring repeats this):

| Value | Source |
| --- | --- |
| exterior 255 x 180 x 150 | Fibox PC 200/150 HG datasheet, P/N 6011329 |
| cavity 225 x 150 x 138 | official STEP, opposing face pairs at +-112.03 and +-74.53/+-75.58, cross-checked against the 223 x 148 MIV 200 plate, which only fits a cavity this size (1 mm per side) |
| floor 3.0, lid 10.5 | the same STEP: base outer y=101.60, inner floor y=98.60, lid face y=-50 with its structure ending at y=-39.50 |
| screw ring | CANDIDATE ONLY: a six-seat perimeter subset of the ~26 boss seats the STEP actually carries (Ø4.0 x 50, Ø2.0 x 52) |
| component sizes | the register plus manufacturer files: DevKitC DXF, Pololu STEP, EBYTE E22 drawing, Himax datasheet, DFR0845 drawing |

Proxy, and marked as such in the code: battery terminal positions, carrier outline
and standoff heights, and internal cable routing.

`tools/extract_cad.py` is how those numbers were measured: it reads STEP and DXF
without a CAD kernel by resolving the real PLANE and CYLINDRICAL_SURFACE entities,
not the bounding box - a supplier part is usually rotated in its own file frame, so
a bounding box measures nothing useful.
