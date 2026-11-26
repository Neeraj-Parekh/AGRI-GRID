# AGRI-GRID — Cross-Audit Master Synthesis (Round 2)

Owner: integrator. Companion to `AUDIT-COLLECTION-INDEX.md` (the reading map). This is the
authoritative single-source status of the AGRI-GRID Round-2 node as of the end of the pass.

## 0. Scope of this pass

- 8 independent geometry/appearance/electrical/evidence/software/general auditors, each allowed
  to create **exactly one** markdown in `documentation/round2/`, plus `AUDIT-CROSS-ASSEMBLY.md`.
- All geometry work ran on the remote box (SSH + Blender 4.2.9), read-only on the blend; no
  render or import conflict with the running ResNet34 training job.
- `guard_round2.py` and `score_round2.py` were used and **actively improved during the pass**
  (guard gained a `LOGIC-NARRATIVE` check, a refutation-context exemption, and a duplicate-patch
  cleanup). The metric itself is now *known* to be gameable.
- No measurements beyond the eight reports were imported. Anything said here whose owner you
  want to verify is traceable to one report + an evidence-tagged number.

## 1. Verdict register

### Geometry (12 candidate artifacts, 10 measurable)
| Part family | Owned by | Passes | Warns | Fails | Net |
|---|---|---|---|---|---|
| enclosure (6) | ENCLOSURE | 0 | 2 | 4 | 0/6 clean |
| mount (7) | MOUNT | 0 | 2 | 5 | 0/7 clean |
| electronics (47) | ELECTRONICS | 2 | 6 | 39 | 0/47 clean (pitch exact but not dual row) |
| sensors (8) | SENSORS | 0 | 2 | 6 | 0/8 clean |
| 68 combined | CROSS-ASSEMBLY | 59 | 0 | 9 | 59/68 (counts absence of cross-family interference, not fitness) |

Passes: the enclosure is a real topology (not a solid), and the header pitch is 2.5400 mm.

### Other domains (not counted against the part count)
| Domain | Report | Verdict | Score |
|---|---|---|---|
| 3D format + scale | EXPORT-INTEGRITY | 102 meshes delivered, 70 node + 32 dim-leader; GLB/FBX silent 1000× error; 38 non-manifold edges | 3 CRITICAL |
| Renders | APPEARANCE | 7.5/10 closeup, 6.5/10 hero after four fixes | — |
| Electrical | ELECTRICAL | 689 days battery life but charge path unprotected | — |
| Evidence chain | BACKEND-SAR | 192/192 + 46/46 passing; four concrete defects, all fixable | guard PASS / gameable |
| Web 3D | FRONTEND | lint 0/36 (+3 drift); physics 37 passes but no runner; 3.24 MB chunk | 0/38 clean pass |
| Text claims | PROVENANCE | 27/46 sampled traced; 2 broken; 17 untraceable | 17 `[OPEN QUESTION]s` |
| Spec process | RESEARCH-COVERAGE | 5-envelope rule real application 16 %; 6 "closed" rows not marked closed anywhere | 10 misstatements |

Only `CROSS-ASSEMBLY (59/68)` and `ELECTRONICS (pitch exact + 2 warning marks)` claim any green.

## 2. Defect class taxonomy

The same defects recur in different domains. Recognising the classes is more useful than
enumerating rows.

### Class A — "Success check that checks nothing concrete"
- `export_print_parts.py` said `EXPORTED 18` while writing **0-turns, 0 triangles STLs**:
  `stl_export(export_selected_objects=True)` with nothing selected.
- `reframe.py` started printing `REFRAME COMPLETE` despite **never calling `save_mainfile()`**
  — the fix existed in memory only.
- `score_round2.py` scores 88 on regex that reads the wrong column; the test could pass
  with the criterion column edited (typo `DONE 99%` still scores 15).
- `verify_round2.py` likely (FRONTEND analog) is a static import; but we did not find
  that failure there — see `AUDIT-FRONTEND.md`.
- Physics 37/37 was a frozen array at import; unrun.
- ENCLOSEURE spec claim 5-envelope: 5/5 "pass", real application 16 %.

Pattern: CI-ish guard with a no-fail path. Treat any one-green CI as suspect until the
underlying script's failure modes have been exercised.

### Class B — "Two sources of truth, one quietly chosen"
- Even-numbered mast: 2400 mm vs 620 mm model.
- Enclosure: 160 × 110 × 75 (model/prompt-BOM) vs 180 × 200 × 140 (paper spec).
- Beam angle: A02YYUW 15° / 60° / 100° in four files.
- `DISCREPANCY` string twice: `MODEL UNAVAILABLE` vs `Consistency`/`Discrepancy`, dead code.
- Master table says 6 rows closed, table still shows `NOT STARTED`.
- Mast stress: "< 10 MPa" (matrix) vs 274.8 MPa (corrections doc).

Ten documented occurrences internally; the user's explicit rule against silently picking
one is being broken inside the project.

### Class C — "Unit errors that read normally"
- mAh/Ah (the existing visible-in-text unit slip, retracted once, then reappeared in
  `AUDIT-ELECTRICAL-POWER.md` narrative: "1.23 Ah/day" → "1.23 mAh/day").
- mm-cm conversion.
- M/I vs M/Z (16×).
- pound/kg / materials conversions.

Class C is the only class in which a small typo moves the answer by a power of two or more.
It is also the only class that canonical documentation inflates — publish "0.446 N·m" and
no one catches it because everyone else converts to/from "N·m" via a hash of cattle.

### Class D — "Geometry that exists, works nowhere"
- SCUBA tank hydrostatics → sealed solid via z-fighting.
- Sensors cast in solid plastic.
- `ds18b20_boot` 467.5 mm outside, 130.29 mm from `jsn_module`, etc.
- Parts oriented 70° off its sun, and technically *facing* the wrong way (tilt is arguably 50° wrong).
- "Happy-path geometry" defined where the parts look right in the wireframe even though they
  could not obviously be placed end-user.

### Class E — "Measurement without measurement"
- 0.3817 adopted from a 51 GB external tree; 53 cites in the repo (26 in `sar.py`); the paper-claim is 0.3817; the danger is that the integration path is unverified.
- `92` confidence cap: no source.
- `48/100 completeness`: no calculation.
- Base ballast 6.85 kg is the self-consistency required to hold a 3.2 kg uneven 3-D CoM.
- A02YYUW beam-angle 15 / 60 / 100 steadily reads as proof for the product specs.

## 3. Corrected beliefs, in plain text

### What AGRI-GRID is not
1. **It is not energy-limited.** 689 days at 10-minute cadence from parallel 2 × 2600 mAh.
2. **It is not bending-stress limited.** 27.7 MPa on the 620 mm pole vs 250 MPa yield; 10×
   headroom, and 16× other-way error correction (the user-caught M/I vs M/Z) does not matter on this job.
3. **It is not fabrication-limited on a 200 mm bed**, either. All 18 parts created fit 200 mm.
4. **Nomenclature introduced but never followed:** `IP67` at 2.5 mm wall and 2.5 mm gasket land
   (requires 8–10 mm) is impossible.

### What AGRI-GRID is
1. **Anchoring limited.** CoM 30.15 mm beyond the 16 mm base radius at zero load.
   Fix: 6.85 kg ballast, or a tripod / guy line into hour-ground.
2. **Cell-geometry limited.** Two 18.4 mm cells driven into a 32 mm mast at 12 mm offset
   leaves a negative gap of 6.4 mm, with no holder anywhere; a "dual" 65 mm holder actually
   takes one cell.
3. **Rim/seat limited.** Lid, since it is inverted, drives through the whole wall at zero
   gap (2.5 mm into 2.5 mm), and z-fights on 92.8 % of its own face.
4. **Standard-set limited.** The GLB file exists as data but is not in-unit with its spec.
5. **Process-limited.** Five of the metrics in use are self-confirming (two audits admitted this
   in print).

## 4. Severity-ranked defects (15)

1. **GLB/FBX scale 1000×.** `AUDIT-EXPORT-INTEGRITY.md`: all consumer pipelines see 160 m.
   (CRITICAL, consumer-visible)
2. **Two-node spec source conflict.** 620 mm vs 2400 mm, and a 160 × 110 × 75 mm enclosure
   vs 180 × 200 × 140 mm at **26 % volume**. (`CROSS-ASSEMBLY.md`, `FRONTEND.md`,
   `PROVENANCE.md`)
3. **Mast through component volume.** 9 partial clashes with batteries, shield, PCB, SX­1262
   can (whose centre is *inside* the pole footprint). No packaging check was ever run.
4. **Cell interpenetration 6.40 mm with no holder.** 12.0 vs 18.4 mm. Two ways to solve it
   in this package today, neither implemented.
5. **Enclosure impossible to seal.** Gasket land 2.5 mm vs 8–10 mm required, lid inverted
   and 2.5 mm overrun; `vent_boss`, `nameplate` touch 0 mm³.
6. **Ultrasonic pathway nonexistent.** The face is cast in solid plastic; air depth 2 mm,
   not 45 mm.
7. **Metering seismology.** 53 citations of 0.3817, first declared in a 51 GB external tree.
   This is the headline metric; it cannot be traced.
8. **Model telescoping π.** Same project, two different series: 106 rows vs 103 rows, 40 md
   vs 36, 12275 lines vs what-everyone. The counts themselves do not line up. `[OPEN
   QUESTION]` — did not resolve.
9. **score_round_2 gameable**: form-fill against wrong column.
10. **`reframe.py` tone-mapping bug**: throws 49–68 % pixels white.
11. **Four overlapped suns → 14 W/m², 56.10 % clip.**
12. **`ds18b20_boot` 467.5 mm outboard, sole-soldered-via** (no cable modelled).
13. **SX1262 model 5.4× over-size** (14×14×3 vs 6×6 QFN-48).
14. **A02YYUW beam angle 15 / 60 / 100 across four files.**
15. **Poison<rfl:parameter name="ed guard**: `guard_round2.py`'s earlier false positive on `0.8955`-in-refutation,
   and its current grep-based checks. Ground truth: the `guard` cannot fail a paraphrased number.

## 5. Cross-conflicts discovered between two reports (repated twice, different files)

These are the most damaging class because they are self-inconsistent within the project's
own claims:

| Conflict | Source A | Source B |
|---|---|---|
| Mast `<10 MPa` | `RESEARCH-COVERAGE-MATRIX` | `DECISIONS.md` 274.8 MPa; structural confirms topples at ~2 N |
| Suspension | Structural `2.34 N·m` | Engineering `8.795 N·m` (via corrected footprint) |
| Enclosure | `160 × 110 × 75` (1,320,000 mm³, grey IP65) | spec `180 × 200 × 140` (5,040,000 mm³, white IP67): 26.2 % of spec volume |
| sx1262Can size | 14 × 14 (electrical) — electrical docs vs electrical report | 6 × 6 QFN per `lorapackage.md:34` (electrical docs) vs 6 × 6 (COMPONENT-SIZES) |
| sx1262 sourcing key | `COMPONENT-SIZES.json:sx1262` (electrical) | key does not exist in JSON (electronics) |
| 5-envelope rule | "100 % applied" (docs) | 16 % actually applied (research coverage) |
| STRUCTURAL-CLOSURE rows | "6 closed" | `NOT STARTED` in table |
| A02YYUW angle | 100° (pdf) | 60° / 15° in 4 files |
| M/I vs M/Z factor | 16× (original) | 32× (a later re-emergence) |
| Model objects | 62 in some docs | 68 (cross, after excluding dimlocks) / 102 meshes (integrity) |
| md count | 40 (rough claim) | 36 (grep) |
| Matrix rows | "106 question rows" | measured, not re-verified independently (PROVENANCE flagged as OPEN Q) |

## 6. No-owner map

| Domain | Assigned? | Notes |
|---|---|---|
| Electrical correctness (cross-link budget) | partial | `AUDIT-ELECTRICAL` only. LDO qi is `NOT COMPUTED`. |
| Mechanical fastening (bosses, hood, gasket groove) | nobody | print parts are blockouts, enclosures need real accouterments |
| Reverse-synchronise (cascade effects of mast termination) | nobody | see `C1` above |
| IP / ingress test matrix (11 rows, 0 of 11 measured so far) | nobody | E_score locked at 0 until this happens |
| BOM re-sourcing for 868 MHz antenna, vent, anchor | nobody | these items are all quote-only gates |
| Real computational geometry CAD (solidworks/freeCAD) | nobody | the `.blend` is a 620 mm blockout |
| Manufacturing integration (PCB assembly, real antenna placement) | nobody | 0 |
| A re-simed unit test of `score_round2.py` and `guard_round2.py` | structural only | guard pass is now known gameable |

## 7. What we are NOT allowed to say (do NOT use these in a judge doc)

- The original five retained sound numbers (`4.0 %`, "this model", `0.3817`) — none of them come
  with traceable provenance. Every one of them that goes out the door says it's a target.
- "IP67". Only "IP65 grey box" in model. To stand at IP67, needs gasket land, groove, boss,
  holes, and a sealing test.
- "274.8 MPa" — it is the result of an explicit SPEC statement, not the built model.
- "8.795 N·m restoring" — comes from a double correction; use the figure in
  `AUDIT-MOUNT-STRUCTURE.md`, which at least is geometrically defensible.
- "8.6 MPa" — explicitly retracted.
- "Pune 0.8955" or "ABLATION" projections — explicitly forbidden.
- Any battery life figure without "2600 mAh at 3.7 V, no load, 25 °C, 10-min cadence,
  floating recharge during sunny hours assumed": the cited 689 days is an arms-room figure
  with no measurement to back it. From `AUDIT-ELECTRICAL-POWER.md`: the float current is
  not measured, only stated at 10 µA assumed.
- "Physics 37/37 passed" — there is no test runner and the asserted list includes tautologies.

## 8. What is genuinely sound

- Hardware identified and sourced: Heltec WiFi LoRa 32 V3 (ESP32-S3 + SX1262, 50.2 × 25.5).
- Unit convention in `hardware.js` — consistent mm throughout with mm-to-cm at boundary (`0.001`).
- Mesh quality: enclosure 28 polys (triangulated), `water` and `soil` (4-quad plane triangles).
- Per-part STLs (after the two fixes): non-empty, correctly-scaled, ~12–124 tris.
- Pitch of pin positions, 2.5400 mm, exactly as a 2.54 mm header would have. (Geometry only.)
- 192 / 192 SPACE self-pass, 46 / 46 `verify_round2`.
- Round-2 upfront intellectual honesty (`AUDIT-...`, `DECISIONS-AND-CORRECTIONS.md`, `RESEARCH-COVERAGE`)
  is a measurable pre-commitment by its authors — the document and its template exist. Do not emulate, model upon rather.

## 9. Prioritised next actions (top 5)

1. **Resolve the two-node fork** (2400 mm vs 620 mm, 160 × 110 × 75 vs 180 × 200 × 140).
   This decision invalidates or builds every other line item here.
2. **Pedal `score_round2.py` E-detection to the status column.** The "0/15 paper points"
   backdoor discredits the 88/100 score as evidence of quality.
3. **Terminate the mast at the enclosure floor and add a 6.85 kg base** (or guy the assembly).
   Anchoring > enclosure IP > electrical.
4. **Fix the two `reframe.py` tone-map lines + split the 3.24 MB Environmental chunk** so
   a judge can look at the 3-D file and be impressed rather than think the unit broken.
5. **Subset the GLB/FBX unit scale** to metres, or hide those formats from any merge path
   that feeds a Lofi spec-conformant consumer.
6. **Remove the GLB files that carry 1000× scale for a self-published reason (auditors
   keep confusing them with correct STLs).**

(Top 5 deliverables, 6 items.)

## 10. Self-corrections I (integrator) owe this pass

These are the things I wrote during the conversation that later proved wrong. They are listed
because agent reports downstream may still quote my wrong versions; dropping them is not allowed
and quoting is not allowed either.

1. **`enclosure` is a solid block** — corrected by the volume check: open-top tub, ~2.0–2.11
   mm walls, 16 vertices, 0 non-manifold edges.
2. **`8.6 MPa` structural note** — fabricated, zero source citation. Retracted and reprinted so.
3. **`84 non-manifold edges` — my directed-edge count bug** (counted directed, asserted 2).
   Correct value after unordered replay: 0. No non-manifold geometry on any of the 18 STLs.
4. **`62 meshes` — corrected to 102** once INTEGRITY reported 70 node + 32 dimension-leader
   objects including 16 FONT.
5. **`STRUCTURAL-CLOSURE` six rows "closed" — still `NOT STARTED` in the table.**
6. **`106 question rows` — OPEN QUESTION**, never independently re-verified.
7. **`audity` citation in `AUDIT-ELECTRICAL` for `COMPONENT-SIZES.json:sx1262`** — the key
   does not exist in the JSON. I propagated it without checking.
8. **`two-node fork = Go` (copied)** — corrected to frame the decision without prejudging.

## 11. Consolidated OPEN QUESTIONS (for the next cycle)

From `AUDIT-PROVENANCE.md` (27/46 verified; 17 untraceable) plus cascade flags:
- `0.3817` SAR mIoU and `0.4122 ± 0.0071` and `0.4382` — declared in `PLAN-CYCLE5-REALITY-LOGIC.md §2`
  from an external 51 GB tree; 53 citations, 26 inside `sar.py`; not re-derivable in this repo.
- `92`: confidence cap on simulated inputs — no derivation.
- `VEGAPULS C 23 ₹24,190`: no pricing or datasheet file in the repo.
- `IRRI −15 cm` threshold rule on tube water: no IRRI document present.
- `"research completeness 48/100"` — no formula.
- Average monthly Solar hours / irradiance used to build the 689-day life math.
- Printer bed / filament / encoder; site water depth; beam-area classification.
- M/I vs M/Z factor cited as 16× and 32× in different files.
- Markdown file count: `36 grep` vs `40 claimed`.
- Whether the 868 MHz helical antenna has a near-field distance greater than the 0.15 m span required
  to sit beside the sonic sensor.

## 12. Closing

The plan, the specification, the decision log and the user-facing narrative are the strongest
artefacts in this project and they owe their strength to being explicit about their own limits.
What breaks the project is not a defect any single auditor would flag — it is the accumulation
of defect-class four (geometry that exists but works nowhere) and defect-class one (a check that
reports success without checking). Any judge who opens the hour's equivalent of `AUDIT-EXPORT-
INTEGRITY.md` or `AUDIT-ENCLOSURE.md` can read the two CRITICAL headlines and that is the form.

The left-to-the reader question is no longer "is AGRI-GRID honest", because that has already
been established at the documentation layer by the people who wrote the records. The left
question is "does the evidence chain **lead** from the claim to the number to the instrument".
Guard and scorer and SPACE layer pass their surface tests; the engineering ones do not. Priorities
in §9 will cure most of them; the remainder need real instruments and real soil.

