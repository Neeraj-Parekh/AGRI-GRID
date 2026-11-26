# AGRI-GRID — Submission Evidence & Fabrication Package

**Status date:** 27 October 2026  
**Purpose:** one judge-facing project brief and a traceable index to the supporting engineering files.  
**Evidence rule:** proposed CAD, literature precedent, software checks, and physical test results are different kinds of evidence. This package does not present an unprinted design as a built device.

## 1. Project in brief

AGRI-GRID is a proposed field-monitoring and decision-support system for paddy water management. Its intended workflow combines field-node measurements, communications, and contextual remote-sensing evidence to help identify spatial and temporal differences in field conditions. The central engineering goal is not merely to display a sensor value, but to associate observations with their source, time, location, and uncertainty so that a user can inspect the evidence behind an alert.

The project contains **two hardware tracks**. They are related conceptually but are not one assembly or one BOM:

1. **V2 / P1 field-station track:** the larger station concept and its P1 printed enclosure. P1 is a parametric CAD replacement for the Fibox enclosure, with printable shells and a carrier. It is not yet physically printed or fit-tested.
2. **Prototype hero-node track:** a separate small prototype based on a classic 30-pin ESP32 DevKit V1, two parallel 18650 cells, TP4056 + DW01 charging/protection module, HT7833 regulator, perfboard, and a developmental printed probe. The available parts/models still need actual-variant inspection and fit verification. Do not combine its battery/electronics BOM with the V2 station BOM.

## 2. Submission-safe status

| Area | What is supported now | What is not yet demonstrated |
|---|---|---|
| System/software | Repository contains the web application, backend, evidence/SAR-related code, and audit/test documentation. See `AUDIT-MASTER-SYNTHESIS.md` and the software-specific audits. | A passing static guard or an attractive UI is not proof of a deployed, live field system. Use only run logs and data sources that can be reproduced for the demo. |
| V2 station | Engineering package, model/audit history, sourcing work, and open-issue registers exist. | The V2 master assembly contains unresolved geometry, sourcing, power, RF, environmental, and evidence issues. Do not describe it as production-ready or IP-rated. |
| P1 printed module | FreeCAD 1.1.4 parametric CAD, FCStd, STEP, print-oriented STL, drawings, renders, and checksum index are present in `cad/printed/`. The CAD checks and model-based fit checks are documented. | Not physically printed, assembled, or fit-tested; no ingress, thermal, structural, or outdoor test. Not an IP67 enclosure. |
| Hero-node enclosure | `cad/hero-node-enclosure/` now has a complete parametric V1 shell built on YAPP_Box (MIT): 114 × 94 × 60.1 mm closed, 110 × 90 mm interior, 70 × 90 board on four corner shoulders, two-cell tray, M12 gland and vent, USB slot, four M3 heat-set inserts. Source, base/lid STLs, checksums and five renders are in that folder. Checks: CGAL simple, 0 non-manifold edges, openings verified by ray-casting the exported STL. | Not printed, not fit-tested; component dimensions are still PROXY (ESP32, holder, TP4056, INA219). No ingress test, so no IP claim. See `cad/hero-node-enclosure/README.md` for the DIRECT / DERIVED / PROXY table. |
| Printed multi-depth probe | Build-sheet concept and a dimensioned design baseline are available. | No calibrated sensor, validated moisture measurement, repeatability, field durability, or validated printed probe is claimed. |

### Recommended demo framing

For the submission, lead with the strongest reproducible existing data/software path and the engineering design process. Present the P1 enclosure as a **CAD prototype** and the custom probe as an **experimental development concept**. Do not make the November demonstration depend on the new probe. Label simulated, example, remotely sensed, and live data separately in the UI/video.

## 3. Hardware and CAD tracks

### 3.1 V2 / P1 field module

P1 v1.4 is a two-shell PETG clamshell that substitutes for the Fibox enclosure in the V2 concept. Its design documentation reports a 246 × 182 × 153.5 mm assembled envelope, print orientations, fit coupon, fastener/gasket/port references, and print advice. These are **CAD design values**, not measurements of a printed part. Consult `cad/printed/PRINTED-MODULE-P1.md` for the complete specification and `cad/printed/README.md` for files/checksums.

The P1 package includes FreeCAD source (`v1_printed.py`, FCStd), STEP exports, print-oriented and local-coordinate STL files, PDF/PNG/SVG drawings, and renders. Recommended sequence is fit coupon first, then base and cover; carrier and mast adapter are optional depending on the build. Physical fit and sealing remain unverified.

### 3.2 Prototype hero node (separate fork)

Current build-sheet intent: classic ESP32 DevKit V1 (30-pin), two 18650 cells in parallel, TP4056 + DW01 module, HT7833, 70 × 90 mm perfboard, and a custom multi-depth printed probe. The build-sheet pin allocation includes E1 GPIO32, E2 GPIO33, E3 GPIO27, E4 GPIO14, water strip GPIO13, and DS18B20 GPIO25. Confirm the physical ESP32 version, holder, protection/charging wiring, module dimensions, USB access, and thermal clearances before fixing the enclosure geometry.

Local candidate sources include `cad_models/extracted/esp-32-dev-board-1.snapshot.2/ESP-32-DEV Assembly.stp` and holder models under `documentation/round2/cad/`. Some holder candidates have suspect or solder-tail-inflated bounding boxes. In particular, do not treat a model named “dual” as a valid two-cell holder until the actual geometry is inspected; the audit has identified a “dual” STEP whose 65 mm length corresponds to one cell. A bare 3D-printed cradle is not electrical protection: use suitable cell contacts and a correctly rated protection/charging design. Never print or substitute battery cells.

The enclosure for this fork is `cad/hero-node-enclosure/hero_node_box_v1.scad` (YAPP_Box v3, MIT), with print STLs, checksums, renders and a dimension-evidence table in that folder. It is a **CAD prototype**: the openings and the screw stack are checked on the exported mesh, but nothing has been printed or fitted, and the ESP32, 18650 holder, TP4056 and INA219 envelopes are still assumed rather than measured.

### 3.3 Experimental multi-depth probe

The prototype build sheet establishes the following **design baseline only**: PETG clamshell, nominal Ø25 mm outside diameter, 1.6 mm wall, 20 mm tip, 230 mm lower section plus 140 mm upper section, internal copper-tape electrodes/bands centered at 25/75/125/175 mm, and a water strip. The build sheet proposes two printed half-shells joined with a sleeve, internal conductors, epoxy joining, a sealed tip, and cable strain relief. These are not test-proven specifications.

ESP32 touch counts are not dielectric permittivity or volumetric water content. No Topp-equation conversion or moisture accuracy claim is permitted until the complete probe/electronics are calibrated against appropriate reference samples and the calibration is independently checked. Treat the probe as an experimental sensor; make a short fit coupon before full-length printing.

## 4. Internet model research — candidate shortlist

Search was performed on 27 October 2026. These are **discovery links**, not models downloaded, dimension-checked, licensed for redistribution, or validated in FreeCAD. Third-party repository terms and exact revisions must be checked before inclusion in a submission or redistribution. A model being “free” or downloadable does not automatically mean open-source or commercially reusable.

| Need | Candidate | Useful format / purpose | Assessment and next check |
|---|---|---|---|
| ESP32 30-pin board | [ESP32 WROOM CP2102 30pins — GrabCAD](https://grabcad.com/library/esp32-wroom-cp2102-30pins-1) | CAD model; board/mechanical reference | Promising variant description, but compare USB connector, 30-pin header rows, hole positions, and board outline against the physical board. GrabCAD user-uploaded; verify download license/terms. |
| ESP32 30-pin board | [ESP32 DevKit V1 30 Pin — Printables](https://www.printables.com/model/1362332-esp32-devkit-v1-board-30-pin/related) | STEP/F3D listed; also printable listing | STEP may be useful as CAD, despite the listing title. Inspect native geometry and stated license before use. A real board measurement takes precedence. |
| ESP32 reference | [ESP32 Dev Kit V1 — GrabCAD / Polyzon mirror](https://polyzon.org/en/model/grabcad/gc-esp32-dev-kit-v1-2) | Mechanical CAD reference | Secondary mirror of user-generated CAD; provenance and license require verification. Do not treat “high precision” in listing copy as verified accuracy. |
| 18650 dual holder | [18650 Dual (2) Battery Holder — Printables](https://www.printables.com/model/13235-18650-dual-2-battery-holder/collections) | STL, printable cradle candidate | Could supply a printable cradle concept; not a battery contact/BMS solution. Check orientation, cell spacing, retention, polarity, and whether contacts are included. STL is not parametric CAD. |
| 18650 cell holders | [18650 tag — Printables](https://www.printables.com/tag/18650) | Collection of printable holder designs | Filter to the desired parallel arrangement and inspect each design/license. Select only after checking actual cell dimensions and contacts. |
| TP4056 module | [TP4056 Charging Module — GrabCAD](https://grabcad.com/library/tp4056-charging-module-2) | CAD reference for module envelope | User-uploaded model; board revisions differ (USB-C/micro-USB, DW01 protection presence, board outline). Measure the purchased module before placing it. |
| TP4056 IC | [TP4056 — Ultra Librarian](https://app.ultralibrarian.com/details/d34c5427-3121-11ed-b159-0a34d6323d74/TPOWER/TP4056) | Component CAD/ECAD formats | IC package only, not the complete charging board. Useful for PCB-level design, not module fit. Review account/download/licensing terms. |
| Capacitive probe enclosure | [Capacitive soil moisture sensor case — Printables](https://www.printables.com/model/711483-capacitive-soil-moisture-sensor-case/related) | Printable case for a common sensor board | A housing precedent, not the AGRI-GRID multi-depth probe. The source describes indoor use and notes the case is not waterproof. Do not use as an outdoor-ready probe. |
| TP4056 project reference | [alltheworld/tp4056 — GitHub](https://github.com/alltheworld/tp4056) | KiCad schematic/footprint project | Project reference, not a verified physical module. Check repository license and circuit against the purchased board/datasheet. |

### Additional sources checked (27 October 2026)

| Need | Candidate/source | Format / observed detail | Assessment |
|---|---|---|---|
| Dual 18650 holder with contacts | [Morserino case with 18650 holder — Thingiverse](https://www.thingiverse.com/thing:5160162) | Listing describes 2 × 9 mm metal spring contacts | Useful mechanical lead, but it is part of another device enclosure/remix. Inspect polarity, cell spacing, contact retention/current path, dimensions, and license. Do not repurpose the whole case blindly. |
| Two-cell holder | [18650 holder with ON/OFF switch — Thingiverse](https://www.thingiverse.com/thing:6675466) | Listing describes two STL parts and spring plates | Candidate for an open cradle concept; verify cell orientation, contact fit, plate material, switch current rating, and license. STL is not editable source CAD. |
| Parametric 18650 holder family | [Flexing Battery Holders — Thingiverse](https://www.thingiverse.com/thing:941081) | Ready-to-print STLs; listing refers to configurable 18650 multi-cell holders | Potentially useful geometry, but a flexure holding cells is not a substitute for electrical insulation or cell protection. Verify actual source file availability and license. |
| USB-C TP4056 protected module | [3.7 V USB-C TP4056 protection module — GrabCAD](https://grabcad.com/library/3-7-v-lithium-battery-charge-module-usb-c-type-protection-circuit-tp4056-1-cell-18650-overdischarge-1) | STEP listed; described as one-cell charger/protection module | Good candidate for packaging comparison only. The prototype build sheet's exact module may differ; verify DW01/protection, connector, board dimensions, component heights, and charging current from the actual sample. |
| Alternative USB-C TP4056 model | [TP4056 Charging Module Type C — GrabCAD](https://grabcad.com/library/tp4056-charging-module-type-c-1) | STEP and Fusion 360 stated in listing | User-uploaded model; inspect which board revision it represents and measure physical hardware. |
| Alternate 30-pin ESP32 CAD | [ESP32-WROOM-32D DevKit CH340 USB-C — GrabCAD](https://grabcad.com/library/esp32-wroom-32d-devkit-ch340-usb-c-1) | CAD listing identifies 30 pins, CH340C, USB-C, FreeCAD source | Not interchangeable with a CP2102/micro-USB board. Use only if that exact variant matches the purchased board. |
| Soil probe parametric case reference | [RonMcKay/capacitive-soil-moisture-sensor — GitHub](https://github.com/RonMcKay/capacitive-soil-moisture-sensor) | OpenSCAD-generated printable case and calibration project | Repository identifies CERN-OHL-P v2 and includes editable case source; this is the clearest reusable-source lead found. However, it is a compact single-depth ATmega/NRF24 sensor, not the proposed multi-band ESP32 probe. Its README's air/water endpoint calibration is not sufficient to establish AGRI-GRID soil VWC accuracy. Preserve the license and required notices if adapting hardware files. |
| Sensor housing precedent | [Capacitive Soil Moisture Sensor v1.2 encasing — Cults3D](https://cults3d.com/en/3d-model/gadget/capacitive-soil-moisture-sensor-v1-2-encasing) | Two STL parts; page lists approximate part envelopes and PETG print orientation | Its “waterproof” description is a creator claim with suggested silicone/epoxy sealing, not a test report or ingress rating. Paid/creator terms may apply; use only as inspiration unless permission/license is confirmed. |
| CAD for cable glands | [CMP Products STEP file downloads](https://www.cmp-products.com/cable-glands/technical/step-file-downloads) | Manufacturer STEP files for its cable-gland product range | Better provenance than community gland models. Select an exact gland by cable diameter/environment, then use its official drawing/CAD. Product-specific thread and cutout still need checking. |
| Configurable cable-gland CAD | [PFLITSCH CAD component library](https://www.pflitsch.de/en/service/cad-component-library) | Manufacturer product CAD library | Potential source for exact gland geometry; confirm the selected product and cutout from its datasheet. |
| Configurable cable-gland CAD | [HELU CAD models](https://www.helu.com/de-en/service/e-business/cad-models) | Manufacturer configurator/CAD data for HELUTOP glands | Useful if a matching rated gland is sourced; not a generic M20 proxy. |

The inspected GrabCAD page itself states its models are created/managed by third-party users and are not sponsored by the real-world manufacturer; treat these as user-provided reference geometry, not manufacturer-authoritative CAD. The CAD/print listing pages for the community holder and ESP32 models did not provide sufficiently verified license text during this search. “Free” means access/download in a listing, not automatic permission to redistribute or commercialize. Record the downloaded file, author, URL, license text, access date, and model revision in the source register before importing it.

**Recommendation:** use the locally available ESP32 CAD only as a provisional envelope until the exact board is checked; use a custom, parametric printable cradle around actual cells/contacts rather than adopting an unverified holder STL; obtain exact charger/regulator board measurements from physical samples. Imported community models should be kept in a clearly named `REF_`/proxy group, never merged into the approved production geometry without a fit audit.

### Files actually obtained

The earlier downloads are sensor/battery-holder references, **not the major electronics box**. Additional editable enclosure candidates have now been downloaded under `documentation/round2/cad/external_candidates/enclosures/`:

- `hex-cell-holder/` contains the Unlicense OpenSCAD parametric cell-holder source and upstream STL fit coupons. Its default arrangement is a larger pack, so the script must be reconfigured and the correct two-cell printable part rendered. Mesh files were parsed; no actual-cell fit test has been run.
- `ronmckay-single-depth-sensor-case/` contains the upstream CERN-OHL-P v2 OpenSCAD case source and license PDF. This is a different single-depth sensor housing, useful only as a mechanical pattern/reference.
- `enclosures/freecad-parametric-box/` is a native editable FreeCAD project described upstream as a spreadsheet-driven box, lid, and optional gasket.
- `enclosures/project-boxy/` and `enclosures/enclosure-cad/` are MIT-licensed parametric OpenSCAD enclosure generators.
- `enclosures/yapp-box/` is an MIT-licensed OpenSCAD box generator with configurable PCB footprints, multi-board support, standoffs, and face cutouts; it is the most flexible option found so far for laying out the perfboard plus electronics.
- `cad/external_candidates/README.md` records provenance, licenses, file list, verification scope, mesh bounds, and SHA-256 hashes.
- `cad/external_candidates/enclosures/README.md` records the planned A1 sensors/electronics, environmental placement, actual candidate default dimensions, fit verdicts, and required redesign steps.

None of the enclosure candidates has been recomputed/measured in FreeCAD, fitted around the complete electronics, printed, or ingress-tested. They are starting points, not a selected final box. The ESP32, TP4056, HT7833, and sensor listings remain source leads; the local ESP32 STEP and other user-provided files still require exact-variant and dimension checks before fit use.

## 5. Collection index — what to open for the submission

### Core submission narrative and engineering status

- `documentation/round2/AUDIT-MASTER-SYNTHESIS.md` — cross-domain synthesis and major contradictions/risks.
- `documentation/round2/AUDIT-COLLECTION-INDEX.md` — index to the Round-2 audit set.
- `documentation/round2/AGRI-GRID-V2-HARDWARE-PACKAGE.md` — V2 architecture, evidence framing, and test plan.
- `documentation/round2/AGRI-GRID-V2-UNKNOWN-REGISTER.md` — unresolved questions and tests that require physical work.
- `documentation/round2/AGRI-GRID-V2-REFERENCE-RECONCILIATION.md` — conflicts between source sheets and specifications.
- `documentation/round2/AGRI-GRID-V2-SOURCING-BOM-CAD.md` and `AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md` — V2 sourcing and dimensions; do not reuse as the hero-node BOM.
- `documentation/round2/AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md` — decisions/corrections, with supporting audit reports.

### P1 fabrication package

- `documentation/round2/cad/printed/PRINTED-MODULE-P1.md` — complete P1 design/print/assembly notes.
- `documentation/round2/cad/printed/README.md` — deliverables and MD5 manifest.
- `documentation/round2/cad/printed/v1_printed.py` and `AGRI-GRID-PRINTED-V1.FCStd` — parametric source and editable CAD.
- `documentation/round2/cad/printed/AGRI-GRID-PRINTED-V1.step` and `AGRI-GRID-PRINTED-V1-ASSEMBLY.step` — exchange CAD.
- `documentation/round2/cad/printed/print/` — print-oriented P1 STLs; `drawings/` and `renders/` — drawings and visualization.
- `documentation/round2/cad/printed/FIT-CHECK-DOWNLOADS.md` — downloaded-model comparison; documents model mismatches and corrected GV-5 sizing.

### Prototype references

- `claude/AGRI_GRID_Prototype_Build_Sheet (5).pdf` — hero-node and related prototype build concept.
- `claude/AGRI_GRID_Prototype_Circuits (5).zip` — circuit reference package.
- `claude/hero (5).png` — wiring diagram; `claude/perfboard (5).png` — perfboard layout.
- `cad_models/` — downloaded community CAD snapshots. Treat as candidate/proxy geometry until source, variant, dimensions, validity, and license are recorded.
- External source register: `/mnt/20265E15265DEC72/Users/lenovo/Downloads/satellite/sar/AGRI_GRID_HeroNode_CAD_Source_Register.md` (not part of the submission copy unless copied with permission and provenance).

## 6. Risks, limits, and immediate verification gates

1. **Printed/field status:** P1 and the proposed hero-node enclosure have not been physically fit-tested. Rendered images are not fabrication or environmental test evidence.
2. **Hero-node components:** identify the exact cells, holder/contact arrangement, ESP32 board revision, TP4056+protection variant, and regulator board. Measure samples and validate imported CAD before enclosure design.
3. **Battery safety:** two parallel 18650 cells require matched cells, appropriate protection and charging, safe wiring, and thermal review. A printable holder is mechanical only. Do not charge the cells in an unverified enclosure.
4. **Heat/venting:** no measured dissipation or enclosure temperature data are supplied for the proposed hero node. Any heat pattern is a design feature, not proof of cooling. Vents also affect water/dust ingress and need an explicit environmental design/test.
5. **Probe performance:** no calibration or field test exists for the custom probe. Publish only as experimental until calibration, repeatability, sealing, corrosion, and soil-type effects are evaluated.
6. **V2 field readiness:** the master audit documents open structural, enclosure, sensor, sourcing, and evidence issues. Do not claim IP rating, RF range, autonomy, calibration, field validation, or regulatory compliance without corresponding test/source evidence.
7. **Internet models:** community CAD is not bill-of-materials authority. Confirm source, license, model units, solids, dimensions, physical variant, and fit before use. Keep downloaded items separate from original parametric parts.

## 7. Suggested submission package contents

Use a concise presentation/video plus this engineering appendix. Include:

- a system overview and a clearly annotated data/evidence flow;
- screenshots of the running application using reproducible data, labelled as live/demo/example as applicable;
- the P1 assembly render alongside its CAD status label (“CAD prototype; not yet printed/tested”);
- a one-page hardware split showing V2/P1 versus hero-node prototype, so their parts are not conflated;
- a short experimental probe concept image labelled “uncalibrated development prototype”;
- one slide/page for test plan and highest-priority unknowns, showing what will be measured next;
- links to the editable CAD and print files, with attribution and license notes for all third-party models.

Do not include every audit report in the main narrative. Retain the linked audits and source files as a reviewer appendix/evidence repository.

## 8. Research and local evidence references

External model discovery links are listed in §4. Internal engineering evidence is indexed in §5. Related source material already present in `claude/` includes the prototype build sheet, prototype circuits, hero wiring diagram, P1/V2 visualization, and V2 assembly exports. References in the broader audit package must be checked against their linked primary documents before converting a proposed value into a factual claim.

**No new third-party model has been imported into the CAD assembly or accepted as dimensionally correct by this document.**
