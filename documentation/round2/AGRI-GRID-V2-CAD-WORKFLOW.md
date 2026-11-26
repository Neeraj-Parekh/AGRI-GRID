# AGRI-GRID V2 — FreeCAD + MCP CAD workflow

Written 19 Oct 2026, after setting the CAD side up end to end. This is the
operating manual for the mechanical CAD work: what runs where, how it is
reached, and the rules the models follow.

## What is installed on the GPU box (mitaoe@100.69.215.63)

| Piece | Location | Version |
| --- | --- | --- |
| FreeCAD (extracted AppImage) | `~/freecad-1.1/squashfs-root/usr/bin/freecad` | 1.1.4 (stable, Oct 2026) |
| freecad-mcp addon (in FreeCAD) | `~/.local/share/FreeCAD/v1-1/Mod/FreeCADMCP` | 0.1.27 |
| Addon auto-start setting | `~/.local/share/FreeCAD/v1-1/freecad_mcp_settings.json` (`auto_start_rpc: true`) | — |
| uv (tool manager, fetches Py 3.12) | `~/.local/bin/uv` | 0.13.1 |
| MCP server (stdio, external) | `~/.local/bin/freecad-mcp` (uv tool install from the cloned repo `~/freecad-mcp`) | 0.1.27 |
| Restart helper | `~/agri-grid-3d/cad-work/v2/start_freecad.sh` | — |
| Reboot hook | crontab `@reboot` line (launches the GUI under Xvfb) | — |

The RPC server listens on `127.0.0.1:9875` **inside the box only**
(`remote_enabled: false`). FreeCAD runs GUI-mode under Xvfb (`-screen 0
1280x900x24`) because the addon needs the GUI app; where it lives is
headless-irrelevant.

The old system FreeCAD 0.19 is still installed. It is NOT used: the addon
requires PySide6-era APIs (0.19 ships PySide2 and the QtWidgets import fails).
Do not point the MCP addon at 0.19.

### Restart / recovery

```sh
# on the box:
~/agri-grid-3d/cad-work/v2/start_freecad.sh
# then verify (from anywhere via the MCP, or on the box):
python3 -c "import xmlrpc.client; s=xmlrpc.client.ServerProxy('http://127.0.0.1:9875'); print(s.ping())"
```

A reboot recovers automatically (cron @reboot hook + auto-start setting).

### How the agent reaches it

OpenCode (this machine) has a global MCP server entry named `freecad`
(`~/.config/opencode/opencode.json`) whose command is:

```
sshpass -p *** ssh -T -o StrictHostKeyChecking=no -o PubkeyAuthentication=no \
  -o PreferredAuthentications=password mitaoe@100.69.215.63 \
  /home/mitaoe/.local/bin/freecad-mcp --only-text-feedback
```

so the MCP tools (`freecad_*`, exposed through Code Mode as `tools.freecad.*`)
work from the agent directly. The same RPC can be driven by plain
`xmlrpc.client` scripts over SSH when needed (used before the MCP wiring
existed).

## CAD project layout

Box working copy (live): `~/agri-grid-3d/cad-work/v2/`

- `fibox.step` — official Fibox PC 200/150 HG (P/N 6011329) STEP
- `miv200.step` — official Fibox MIV 200 (P/N 5514080) mounting plate STEP
- `AGRI-GRID-V2.FCStd` — the live project document (Name is sanitized to
  `AGRI_GRID_V2` internally; Label keeps the hyphen)
- `preview*.png` — screenshots saved via FreeCAD's `saveImage`
- `start_freecad.sh`, `fc_*.py` — helpers

Repo mirror (persistent, survives box resets): `documentation/round2/cad/`

- `6011329-fibox-mnx-pc-200-150-hg.step` + `.txt` sidecar (URL, licence, kernel check)
- `5514080-fibox-miv200.step` + `.txt` sidecar
- `AGRI-GRID-V2.FCStd` — project snapshots
- `previews/` — review screenshots

Scratch directories (`/tmp/opencode/...`) are periodically wiped — nothing
lives only there.

## Rules the models follow

1. **Official vendor geometry wins.** If a supplier publishes a STEP, import
   it (kernel-checked with FreeCAD) and file it with a sidecar recording URL,
   licence, units, and the measured envelope. Currently: Fibox enclosure +
   MIV 200 plate. Pololu/DevKitC/A02YYUW are pending re-acquisition.
2. **Everything else is measured or derived, and says so.** Candidate values
   are marked in the object Label (e.g. `TUB_mast 60.3x3.6x2400 (OD candidate)`).
   The mast OD is a candidate until real stock is calipered.
3. **Object naming** follows the Blender model's prefixes so the two pipelines
   cross-check: `FOX_` enclosure solids, `PLT_` plates, `TUB_` tubes, `CLP_`
   clamps, `BLT_` fasteners, plus `SEN_`, `BRK_`, `BAT_` as they come.
4. **No invented hole patterns.** Holes come from the vendor STEP (MIV 200) or
   from measured geometry; otherwise the part stays a blank with a note.
5. **Clamp band ID is mast OD + 2.0, not the model's OD + 3.4.** The Blender
   `band_clamp()` uses OD + 3.4, which needs 10.7 mm of grip travel to reach the
   mast while the lug gap is only 8 mm — it cannot close. OD + 2.0 reaches the
   mast with 6.3 mm of the 8 mm gap. Lugs, gap and bolts stay as modelled.
6. **Imported meshes carry their position in the mesh data.** See gotchas below.

## Current part status (19 Oct 2026)

| Part | State | Source / notes |
| --- | --- | --- |
| Fibox base + lid + fittings | imported, kernel-verified | official STEP; lid 50 mm, base 101.6 mm, frame matches all V2 measurements |
| MIV 200 plate | imported, kernel-verified | official STEP; 223.00 × 148.00 × 1.50 exactly |
| Mast tube | modelled v1 | AS 1074 heavy 60.3 × 3.6 × 2400, 400 buried; **OD is a candidate** |
| Mast clamp station ×4 (`CLP_station_hi/lo` +X, `CLP_boom/strut` −X) | modelled v2 | band ID 62.3 (= mast OD + 2.0) × 26 wide × 2.0 thick, lugs 11 × 26 × 24 with an 8 mm gap, 2 × M8 studs at Z ± 7.8 |
| Station fastener sets (`BLT_hi/lo/boom/strut`) | modelled v2 | 2 × M8 stud + 2 nuts + 3 washers each, all on the stud ends outside the lugs |
| Box mount plate + tab (`BRD_box_plate`) | modelled v1 | 160 × 240 × 5; 4 × Ø4.5 at Y ± 67.3, Z 1200 ± 104.8 onto the box's own moulded back-wall holes; 4 × M4 sets inside. **Plus 4 × Ø9 (axis Y) at X 39.1, Z 1102.2/1117.8/1282.2/1297.8** — found by the drawing's ray-cast hole audit, read back from the model |
| Boom saddle (`BRK_boom_U`) | modelled v1 | bent 5 mm; base 32.4 × 16 sits **under** the clamp stud line + ears 5 × 33.5 ride the stud ends; boom welds under the base so the M8 studs never cross it |
| Boom (`TUB_boom`) | modelled v1 | 26 × 20 box, 1051 long; transducer axis 1000 clear of the mast surface (carried from Rev1 `boomMm`) |
| Strut clevis (`BRK_strut_U`) + strut (`TUB_strut`) | modelled v1 | strut station at Z 938 = boom − 262 (model rule); clevis base + ears + strap + Ø8.5 pin at (−52, 942); strut 14 × 12 × 517 at 25.1° up to the boom underside |
| Sensor head plate (`BRD_sensor_plate`) | modelled v1 | 130 × 110 × 6 + level-datum pad 20 × 14 × 3.5 + 2 × Ø4.5 cable-tie holes + 2 × M6 to the boom |
| A02YYUW sensor (`SEN_a02yyuw`) | placed, **placeholder STL** | in-repo parametric envelope; native axes read by mesh slicing (see gotchas); z = 0 mount face up flush under the head plate, ears across ±Y at Z 1147.5..1153.5, transducer bosses down; 2 × M3 × 20 + 2 mm spacer + nyloc |
| Antenna station + bracket (`CLP_ant`, `BLT_ant`, `BRK_ant_L`) | modelled v1 | 5th station at Z 1900 on +X (reuses the verified clamp family); bent L-bracket: base under the lug line + ears on the stud ends + riser 3 × 53.5 outboard of the lugs + gusseted 42 × 40 × 3 table with an SMA bulkhead hole Ø6.4 |
| LoRa antenna (`ANT_whip`) | modelled v1 | C07 TE/Linx ANT-868-CW-HW-SMA: 135.5 × 10.7 whip + 8 mm SMA sleeve = 142, tip at Z 2087 (87 above the 2000 mast top); drawing-derived because the TE CAD endpoints failed [register note] |
| STEP exports (`cad/step/`) | added | one STEP per part modelled in this shop (envelope/design geometry), plus a combined machined-parts STEP. Official vendor STEPs stay as filed under `cad/` |
| Solar panel bracket | TODO | blocked on the panel SKU conflict (516×460×40 vs 485×350×22) |
| DevKitC carrier plate | TODO | blocked on the purchased board variant (DXF lost in the /tmp wipe; re-acquire) |
| Transducer face protector for the A02YYUW | TODO | **not** a stilling tube: Round 2 keeps an unobstructed beam (register §architecture, rules at lines 129/507). Needs bird/sun/leaf protection and a fouling-tolerant face; the 60° cone must clear the 1.0–1.2 m mature canopy and stay outside the 30 mm blind zone |
| Mast foot / anchor | OPEN | dimension master table B10 and J3 are unresolved — a flooded paddy favours a stake over concrete, so nothing is modelled rather than guessing |
| 2D drawing sheets (`cad/drawings/`) | **delivered** for 7 parts | headless generator (`scripts/mkdraw.py`), not TechDraw; BRD_sensor_plate, BRK_boom_U, BRK_ant_L, BRD_box_plate, PLT_miv200, TUB_mast, CLP_ant — SVG + PDF + preview PNG |

## Verification habits

- After each modelling pass: `doc.saveAs(...FCStd)` + screenshot + scp into
  `documentation/round2/cad/`.
- Kernel checks (solids/faces/volume/bbox) are quoted in sidecars so a later
  reader can re-run and compare.
- **Never trust a computed placement without reading it back.** After placing
  anything, print the resulting `BoundBox` (or the object's actual property) and
  compare it against the expected numbers before screenshotting. A silently
  ignored placement cost a build pass (see below).
- **Deliverables are re-imported, not just written.** STEP exports in
  `cad/step/` are re-opened with `Import.insert` (see gotcha 6) and checked for
  solid count and bounding box; the recorded check lives in
  `cad/step/README.md`.

## 2D drawings: headless generator, not TechDraw

**TechDraw through the RPC is not usable in this build.** Repeated attempts
(`td4`, `td7`, `td8`, `td10`) either segfaulted the GUI, wedged the single-thread
XML-RPC server, or exported template-only sheets. What was established:

- `DrawViewPart` only computes its projection when its document is the
  **GUI-active** one, so a drawing built inside a fresh document exports empty.
- A `DrawViewDimension` whose referenced view is still empty is a likely crash
  cause, and saving/restoring a document that contains TechDraw objects wedged or
  crashed this build, so **a document with TechDraw objects is never saved**.
- The title-block fields do work via `page.Template` editable texts
  (`title, scale, date_of_issue, drawing_number, part_material,
  general_tolerances, legal_owner_1..4, creator, approval_person,
  revision_index, sheet_number, document_type, language_code`) and
  `TechDrawGui.exportPageAsPdf/AsSvg` works **after** `Gui.updateGui()` — but the
  route is too fragile to be a deliverable pipeline.
- There is no GUI-free HLR entry point in 1.1.4: `Shape.projectTo2D` does not
  exist, `Shape.project(shapeList)` projects onto a face, and
  `Shape.makeParallelProjection(shape, dir)` is an edge/wire projection.

**The working route is `scripts/mkdraw.py`, run headless with `freecadcmd`**
(no GUI, no RPC, no crashes, ~2–10 s per sheet):

```
freecadcmd scripts/mkdraw.py list                    # inventory with sizes
freecadcmd scripts/mkdraw.py BRK_boom_U              # -> drawings/BRK_boom_U.svg
inkscape --export-type=pdf --export-filename=X.pdf X.svg    # PDF (best fonts)
cairosvg X.svg -o X.png                                      # optional PNG check
```

What the generator does per sheet:

1. Opens `AGRI-GRID-V2.FCStd` and projects three views — TOP (0,0,1),
   FRONT (0,-1,0), ISO (1,1,1) — with `u = ẑ × d`, `v = d × u` (TOP special-cased
   because `ẑ × ẑ = 0`).
2. Tessellates every edge and projects the points (so circles, arcs and splines
   all work). Edges that project shorter than 0.08 mm (parallel to the view axis)
   are dropped; identical projected polylines are merged, and a merged line is
   **visible if any contributor was visible** (that is what keeps a hole rim
   visible while its hidden twin is discarded).
3. Removes hidden lines with a real ray test: from 25 %/50 %/75 % along the edge,
   `shape.common(Part.makeLine(p + d·0.08, p + d·reach))`; any intersection more
   than 0.3 mm from the sample marks the edge hidden (drawn dashed).
4. Derives every dimension from the projection: overall width/height, hole-group
   spans (X rows stacked below the view, Y spans staggered to the right, extension
   lines starting **at the hole**, not at the view centre), centre crosses, and a
   hole table of "qty × Ø, through/blind" where the through test is another ray
   along the hole axis (`common` empty = through).
5. Sizes the sheet itself: a scale is searched over standard values until TOP and
   FRONT fit either stacked or side-by-side, with the space each view needs for
   its own dimension rows reserved before the fit. The isometric view takes its own
   scale (labelled) when it differs.
6. Draws an A3 (420 × 297) ISO-5457-ish frame, a title block (project, part,
   material, tolerances, projection, scale, sheet, date) and a notes block.

**Honesty rules for drawings:** dimensions and hole callouts come from the model
(`fmt`/`through` in the script), never hand-typed, so a sheet can only show what
the model contains. A "BLIND/other" row means the axis ray hit material. Parts
with unresolved geometry (mast foot, panel bracket, DevKitC plate) have no sheet.

Sheet renderer notes: ImageMagick ignores the SVG `<style>` block (all strokes
vanish) — the generator therefore writes **inline presentation attributes only**.
`cairosvg`'s PDF output can condense digits; **use Inkscape for the PDF** and
verify with `pdftoppm` (poppler), not `convert`/`identify` thumbnails.

## Gotchas learned on this box (do not re-learn)

1. **`Mesh::Feature.Placement` is inert.** Setting `.Placement` on an imported
   mesh object silently does nothing in this build (FreeCAD 1.1.4 AppImage): the
   object renders wherever the raw mesh data puts it. Place imported meshes by
   transforming the mesh data instead:
   `m = Mesh.Mesh(path); m.transform(placement.toMatrix()); obj.Mesh = m`, and
   leave `obj.Placement` as identity. Then verify `obj.Mesh.BoundBox`.
2. **`obj.Mesh` returns an immutable copy.** Calling `obj.Mesh.transform(...)`
   raises `ReferenceError: This object is immutable`. Transform a local
   `Mesh.Mesh`, then assign it back to `obj.Mesh`.
3. **View changes animate.** A `SendMsgToActiveView('ViewTop')` (or `viewTop()`)
   issued inside an RPC call is not settled when the same call reads back, so
   `saveImage` in the same call captures the previous orientation. Set the
   orientation + `ViewSelection` (fit) in one call, then `saveImage` in the
   **next** call. Sleeping ~2 s on the box between RPC calls lets the Qt loop
   finish.
4. **`face.Surface.Axis` is a `Base.Vector`** on `Part::GeomCylinder` faces in
   this build; `.Direction` raises. Use the vector directly.
5. **Reading a mesh's axes by slicing beats eyeballing a render.** To learn an
   imported STL's real orientation, slice it at several Z planes and print each
   loop's bbox/area (`scripts/stl_slice.py`). That is how the A02YYUW envelope's
   axes were pinned down: body 63.6 (X) × 29.6 (Y) × 16.5 (Z), two Ø18 bosses
   12.5 deep on the +Z face at X ± 17, a Ø4 stub out to z = 48, and ear tabs at
   z 2..8 spanning X ± (31.8..42.3) with **no holes modelled**.
6. **Opening STEP files.** `Part.open(path)` returns `None` and
   `App.openDocument(path)` raises `Invalid project file` for STEP here. Use
   `App.newDocument(name)` + `Import.insert(path, name)`, then read
   `doc.Objects`. (`Part.insert` also works, but the document name must be a
   simple identifier — dashes in the name make the insert silently do nothing.)
7. **A document containing TechDraw objects must not be saved** in this build.
   Saving or restoring one segfaults or wedges the GUI; the working copy was
   recovered from the clean repo snapshot (`AGRI-GRID-V2.FCStd`, md5
   `ffdb2d1b0ab1b42ff4e9e5e96e86c32f`). Prefer the headless drawing generator.
8. **`freecadcmd script.py arg` leaves the script path in `sys.argv`.** Filter the
   script name out before parsing arguments, or the first argument is read as the
   script path (this cost one confusing "NO SUCH OBJECT" run).
9. **Drawing-pipeline details.** `Shape.common(line)` returns a compound of
   vertices at the intersections and is the occlusion primitive; the view basis
   must special-case `|d·ẑ| ≈ 1` (`ẑ × ẑ = 0`); and a scale formatter must handle
   values below 1 (a bare integer format printed `0:1` for the mast's 0.075).

## Master v5 — full station (21 Oct 2026)

The master was rebuilt as a landscape station that matches the five reference sheets. Two
documents, one build chain:

```sh
freecadcmd v4_internal.py     # internal/AGRI-GRID-V2-INTERNAL.FCStd + colours.json (96 parts)
freecadcmd v5_master.py       # master_v5/AGRI-GRID-V2-MASTER.FCStd (149 shapes + 1 mesh)
freecadcmd export_master_stl.py
freecadcmd export_master_step.py
blender -b -P blender_master.py
```

`v5_master.py` copies shapes by value out of three sources: the internal document, the old
`AGRI-GRID-V2.FCStd` for the mast/boom/clamps/bolts/antenna, and `fibox.step` for the lid. The
old document remains the source of the exterior parts but its enclosure and internal layout are
superseded; do not ship it as the assembly. The master is self-contained.

The station is fully parametric in `v5_master.py` (panel tilt/height, shield pitch, probe
position/lean, anchor radius). Renders come from the exported STLs, so the image and the STEP
cannot drift apart.

### New gotchas from this pass

10. **A reflection matrix in a placement inverts the normals.** The enclosure base and lid were
    placed with `(x, y, z) → (157.6 − y, z, x + 1162.55)`, determinant −1. Wireframe and the
    face-on interior render looked right, but from outside the shell rendered black because
    every face normal pointed inward. Use a proper rotation with determinant +1 and check the
    sign of the third row: `(x, y, z) → (157.6 − y, −z, x + 1162.55)`.
11. **Blender material caches keyed on a name prefix collapse every object of that prefix into
    one colour.** The first station render was all white because `mat_for` cached on
    `name.split('_')[0]`. Key materials on the full object name (93 materials is fine).
12. **`Import.insert` silently no-ops on some STEP files in this build** (exit 0, no objects,
    no traceback) even with a simple document name. For a round-trip check use
    `Part.Shape().read(path)` and assert `isValid()` + solid count + bbox; that path works
    headless every time. `Part.export` writes B-rep only, so a `Mesh::Feature` (the A02YYUW
    sensor) is absent from the STEP by design.
13. **The STL folder is a cache, not part of the model.** Rebuilding a FCStd does not refresh
    it; re-export before re-rendering or the render shows the previous geometry. The internal
    pass hit this after the shell fix.

## Printed module P1 — PETG / Bambu A1 (22 Oct 2026)

A printed replacement for the Fibox enclosure, sized to the A1 bed (246 × 180 shell,
182 overall with the gland pads).
Built in `cad/printed/v1_printed.py`; the full print pack, hardware list, assembly order
and have/need table are in `cad/printed/PRINTED-MODULE-P1.md`.

```bash
# build (FreeCAD 1.1 headless)
ssh box8 'cd ~/agri-grid-3d/cad-work/v2/printed && nice -n 19 \
  ~/freecad-1.1/squashfs-root/usr/bin/freecadcmd v1_printed.py'
# render (Blender 4.2.9, EEVEE)
ssh box8 'cd ~/agri-grid-3d/cad-work/v2/printed && nice -n 19 \
  ~/blender/blender-4.2.9-linux-x64/blender -b -P blender_printed.py'
```

Frame: X width 0…246, Y height 0…180, Z depth 0…153.5 (base 95 + gasket 1.5 + cover 57).
Parts are stored at local print coordinates; `ASM_*` copies carry the assembled position,
`REF_*` are the electronics envelopes used for the fit checks.

- `AGRI-GRID-PRINTED-V1.step` — parts, local coordinates
- `AGRI-GRID-PRINTED-V1-ASSEMBLY.step` — parts, assembled
- `AGRI-GRID-PRINTED-V1-WITH-FIT.step` — assembly + electronics envelopes
- `print/` — the five STLs to slice (the cover is pre-flipped, face on the bed), including
  `P1_coupon_print.stl`, the insert-hole-size coupon to print first
- `drawings/` — five A3 sheets (SVG/PDF/PNG): base, cover, carrier, adapter, coupon.
  Regenerate with `python3 make_mkdraw.py` then `freecadcmd mkdraw_printed.py <part>`

### New gotchas from this pass

14. **A round boss that is a horizontal cylinder is an overhang.** The first port design used
    Ø26 × 8 mm cylindrical bosses standing off the bottom wall; in the print orientation
    (back face on the bed) they are unsupported horizontal cantilevers. Flat square pads
    (30 × 30 × 3 inside, 30 × 30 × 2 outside) are vertical plates in the same orientation,
    print without support, and give the gland nut a flat bearing face.
15. **A shallow pocket on the bed face is a bridge, not a recess.** The cover had a
    126 × 40 × 0.8 mm label recess; face-down that is a 126 mm unsupported span. The recess
    was removed and the face left flat; the branding became a sticker.
16. **Port spacing must be checked, not eyeballed.** The M20 gland at x = 198 and the M12
    vent at x = 220 had overlapping bosses (15 + 11 > 22). The ports were re-spaced to
    45 / 93 / 141 / 189 with the vent at 222 and the SMA at 20, and a port-collision check
    was added to the build script so it cannot regress.
17. **`bpy.ops.wm.stl_import` on an ASCII STL works, but FreeCAD's `Shape.exportStl` writes
    ASCII** — do not parse the export as binary.
18. **A heat-set insert boss hole comes from the insert's outer diameter, never from the
    screw size.** The first printed-module draft used Ø5.2 for M4 and Ø6.2 for M5, taken
    from memory; the published boss-hole ranges are M4 **5.4–5.6** (insert OD 5.6–6.0) and
    M5 **6.2–6.5** (insert OD 6.4–7.1), hole depth = insert length + 0.5–1 mm, boss wall
    ≥ one hole radius, 0.5–1 mm lead-in chamfer. The model now uses Ø5.6 × 9.0 and
    Ø6.4 × 11.5 with chamfers, and `P1_coupon` prints a hole-size matrix so the user's own
    insert decides. Sources: brassland.com insert-installation-guide, insertguide.com
    hole-size guide, vertipress.com insert-temperature guide (PETG tip ≈ 245 °C).
19. **A gasket strip equal to the joint gap is 0 % compression and leaks.** The draft
    specified 1.5 mm silicone in a 1.5 mm joint; closed-cell sponge is used at ~25–50 %
    compression, so the strip is now 2 mm in the same 1.5 mm joint (25 %, conservative).
20. **A screw length must be computed from the counterbore floor to the insert or pilot
    floor, not guessed.** The first draft used M4 × 65 and M3 × 10. The M4 × 65 tip landed
    at world 84.5, 1.5 mm past the 9 mm insert hole floor at 86, so the cover could never
    close; the M3 × 10 tip landed 0.8 mm past the 9.2 mm standoff pilot. The model now uses
    **M4 × 60** (5.5 mm engagement) and **M3 × 8** (5.0 mm engagement), and `checks()`
    asserts both tips stay above their floors. Any change to the counterbore depth, gasket
    gap or insert depth must re-run that check.
21. **Printed clearance for a purchased fastener comes from the fastener, not from habit.**
    The cover had a Ø7.0 counterbore for a Ø7.0 M4 socket head (zero clearance, an
    interference fit after printing) and a Ø4.4 M4 clearance hole. Both are now Ø7.8 and
    Ø4.8. Rule: counterbore ≥ head Ø + 0.6, clearance ≥ shank Ø + 0.6 for printed parts.
22. **The drawing generator classifies holes from cylindrical faces, not projected
    circles.** A chamfer adds a second circle to the same hole, two coaxial holes at
    different depths (M4 and M5 in the same corner) are different faces, and a boss is a
    cylinder with material inside. The old table listed chamfer rims as separate holes,
    merged the M4/M5 pair, and called every hole through. The fix uses
    `cylinder_face`/`is_hole`/`blind_hole`; in FreeCAD 1.1 `Geom_Cylinder.Axis` is a
    `Base.Vector` and `.Center` is a point (not `Axis.Direction`/`Axis.Location`).
    Dimensions are also de-duplicated by span, or every chamfer repeats the same 162.4.

23. **A GrabCAD download is not the part until its variant and bbox match the BOM.** The
    downloaded "ESP32" was the 30-pin 48.7 × 26 board, not the 54.4 × 27.9 DevKitC V4; the
    "LiFePO4" was a single 32700 cell, not the 12.8 V 6 Ah pack; the "RS485" was a MAX485
    board, not the DFR0845; the "20 W panel" was an ECO-Worthy 456.5 × 349, not the WAAREE
    485 × 350. Measure every imported STEP (`Part.read`, bbox, solids, `isValid`) and
    compare it to the register before cutting holes. The XL4015 (51 × 26 × 18.3) and the
    potted 8–60 V → 5 V module (63.8 × 38.1 × 18.1) drove the regulator bay from 43 × 48 to
    71 × 42; the old pocket was too short for both.
24. **A concept sheet's "key dimensions" panel can be wrong; the manufacturer's STEP wins.**
    The P1 base was laid out for a 74 × 46 × 22 GV-5 from the sheet's key panel. Sunforge's
    product page and the official 1591MSFLBK STEP give **110 × 56 × 29**; the old tray
    could not take the real unit. The base was re-laid out (GV-5 rotated 56 W × 110 H, tray
    64 × 116, regulator bay 71 × 42, terminals above the battery). Check the vendor's
    official drawing/STEP before freezing a bay.
25. **`Part.Shape.read` is not a static call in FreeCAD 1.1.** `Part.Shape.read(path)`
    raises `descriptor 'read' for 'Part.Shape' objects doesn't apply to a 'str' object`.
    Use `Part.read(path)` (returns a Shape) or `s = Part.Shape(); s.read(path)`. The
    measurement script now uses `Part.read` with an `Import.insert` fallback.

### Verification state (printed module)

- `CHECK PASS 0`: one valid solid per part, battery and carrier both pass the opening,
  no port collisions, no envelope overlaps.
- Volumes: base 507.0 cm³, cover 326.0 cm³, carrier 75.4 cm³, gasket 4.3 cm³,
  adapter 264.9 cm³ (PETG density 1.27 g/cm³ → 1 154 g solid-equivalent without adapter).
- Bed fit: 246 × 182 mm footprint vs the A1's 256 × 256 mm.

### Verification state

- Internal: `CHECK PASS 0` (no part-pair overlaps, all parts inside the cavity).
- Master: group bounding-box interference pass, all overlaps intended mates; STEP round-trip
  444 solids, valid, bbox X −1110…352.5, Y −262.5…242.5, Z −400…2087.
- Printed P1: `CHECK PASS 0`, one solid per part, volumes above.
- Deliverables and md5s: `cad/master_v5/README.md`, `cad/internal/README.md`.
- Element-by-element sheet reconciliation: `AGRI-GRID-V2-REFERENCE-RECONCILIATION.md`.
- Print pack and have/need table: `cad/printed/PRINTED-MODULE-P1.md`.
