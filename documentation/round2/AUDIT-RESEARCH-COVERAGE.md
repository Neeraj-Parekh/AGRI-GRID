# AGRI-GRID V2 — Audit of the research-coverage process artefacts

Auditor: AGENT RESEARCH-COVERAGE. Scope: files listed in the task; every number below comes from a command run this session, and is shown with that command. No number is asserted from prose.

Evidence tags: `[EVIDENCE]` (counted/parsed this session), `[ENGINEERING INFERENCE]`, `[DESIGN RECOMMENDATION]`, `[ASSUMPTION]`, `[OPEN QUESTION]`.

## 1. Counting table (real numbers)

| Artefact | Claim in docs | Counted this session | Command (executed) | Result |
|---|---|---:|---|---|
| AGRI-GRID-V2-RESEARCH-COVERAGE-MATRIX.md question rows | "106 question rows" | **106** | Python parse of lines starting `\|`, not header/separator, with exactly 10 cells (`DOMAIN … STATUS`) | matches claim |
| Matrix status vocabulary used | 7 | **7 distinct** | same parse, last cell | matches |
| Matrix rows with illegal status | 0 implied | **0** | same parse | matches |
| Matrix rows with any blank cell | none implied | **0** | same parse | matches |
| Matrix NOT STARTED rows | "11 NOT STARTED" | **11** | same parse | matches |
| Dim master table taxonomy groups | A–Q | **17 groups (A…Q)** | regex `^\|\s*([A-Z])(\d+)` | matches "A→Q" |
| Dimension rows total | (not stated) | **160** | same regex | — |
| Main dimension rows with 5-envelope columns (13/14-col layout) | "every row has five envelope columns" | **99** have that layout; **16/99 (16%) have all 5 non-empty**; **28/99 (28%) have all 5 empty** | parse of 14-col and 13-col rows; envelope cols = MI/CE/IT/SR/EE (indices 8–12) | rule not applied |
| Dimension rows with no envelope columns at all | "every row has five envelope columns" | **61 of 160** (J, L, M, N, O, P, Q layouts plus H7, K1 short rows) | count rows where cell count ≠ 14 | rule not applied |
| Dimension status values | `OPEN · PARTIAL · DERIVED · MEASURED · —` | **OPEN 62, PARTIAL 43, DERIVED 21, REQUIRES TEST 11, PROVISIONAL 9, FROZEN 8 (5 bold + 3 unbold), VERIFIED 2, VERIFIED (corrected) 2** (sum 160) | parse last cell by row layout | vocab drift |
| Dimension "NOT STARTED" occurrences | "NOT STARTED" sections | **17** | `grep -c "NOT STARTED" AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md` | — |
| Dimension "NOT FOUND" occurrences | (none claimed) | **0** | `grep -c "NOT FOUND"` on the file | — |
| Decisions file decision rows | "20-item decision log" | **20 `DD-xx` rows**, all with 5 non-empty fields | regex `\| DD-(\d+)\s*\|…\|` | matches |
| DD-ids with zero incoming references outside the decisions file | (implied traceable) | **7 of 20** (DD-04, -10, -11, -12, -13, -15, -16) | `grep -rl "DD-xx" …` excluding `DECISIONS-AND-CORRECTIONS.md` | traceability gap |
| Unknown register rows | "15-item unknown register" | **15 `U-xx` rows** (P1 7, P2 5, P3 3) | regex `^\|\s*U-\d+` | matches |
| STOP SEARCHING marker | present | **1 occurrence**, one marker line listing 11 U-ids | `grep -c "STOP SEARCHING"` | matches "has a marker" |
| Unknown register with physical-test YES | (bench-marked) | **11 / 15** | column-6 `YES\|NO` parse | — |
| Fabrication questionnaire sections/questions | A printer, B routes, C site, D inventory, E SAR | **5 sections, 37 questions** (A10, B5, C7, D9, E6) | regex `^##\s+([A-Z])\.` plus `^\|\s*([A-E]\d+)` | section count matches |
| Questionnaire answered | (template to fill "tomorrow") | **0 / 37** answered; **0 "TBD"** answers | answer column (last cell) | all blank, as intended |
| Structural-closure claimed closures | "6 NOT STARTED rows closed: P4–P8, E6" | File claims 6 closed; dimension table still shows **P4, P5, P6, P7, P8, E6** as `NOT STARTED`/`OPEN` | `grep "^| P[45678] \|^| E6 "` | closure not applied to master table |
| COMPONENT-SIZES.json parts | "26 parts" | **26 top-level keys** | `json.load` then `len(d)` | matches |
| COMPONENT-SIZES.json fields tagged NOT FOUND | "many fields honestly NOT FOUND" | **19 occurrences** | `str.count("NOT FOUND")` | — |
| DOWNLOAD-MANIFEST.md | "280 lines; 19 datasheets; 17+13 CAD" | **280 lines** (`wc -l`), **19 PDFs**, **23 STEP + 7 STL + 30 TXT** on disk | `wc -l`, `os.listdir` counts | manifest totals line (23 STEP + 7 STL) matches reality; "17+13" describes the split, not the totals |
| AGRI-GRID-3D-MODEL-GAPS.md gaps still open | "X gaps" | **3 explicitly "still open"** (gasket bead/nameplate, PCB mounting detail, no fillets); 2 done + 2 fixed in the progress table | `grep -n "still open\|done\|fixed"` | — |
| 3D gaps file git attribution | commit direction claimed | file is **untracked** (`git status`) → no commit direction can be verified | `git ls-files` / `git status` | evolution cannot be traced in git |
| PLAN-CYCLE5-REALITY-LOGIC.md | §6 says "the 11 `NOT STARTED` research rows" | **11 `NOT STARTED` rows in the matrix** (matches) | matrix parse | matches |
| Score run | `score_round2.py` | **88 / 100** (A28+B20+C15+D20+E0+F5); guard **PASS** | `python3 score_round2.py ; python3 guard_round2.py` | — |

Headline: the matrix's self-count (106) is accurate `[EVIDENCE]`. The dimension master table's self-claim about the 5-envelope rule is not.

Command snippet for the dimension groups and envelope counts:

    python3 against AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md
    groups: A 12, B 12, C 10, D 17, E 8, F 11, G 9, H 7, I 7, J 6, K 8, L 8, M 9, N 6, O 10, P 11, Q 9  (160 total)
    main rows (14/13 cols) envelope completeness: 0 non-empty = 28, 1 = 13, 2 = 16, 3 = 10, 4 = 16, 5 = 16
    empty envelope cells: MI 52, CE 46, IT 72, SR 62, EE 44  (of 99 main rows)
    rows with zero envelope columns at all: 61 of 160

`[ENGINEERING INFERENCE]` "5-envelope complete" describes only 16% of the rows that even have the columns, and 0% of the 61 rows in the J/L/M/N/O/P/Q layouts. The table is honest about being incomplete, but its "every row has five envelope columns" sentence overstates the mechanical reality of the file.

## 2. Artefact × automated-coverage matrix

| Artefact | Scored by `score_round2.py`? | Guarded by `guard_round2.py`? | Notes |
|---|---|---|---|
| AGRI-GRID-V2-RESEARCH-COVERAGE-MATRIX.md | Yes (block A: rows, statuses, vocab, 12 domains) | Indirectly (honesty markers in the package) | Score gives 28/30 despite 11 `NOT STARTED` rows because credit is `12 × answered/100` with `answered=106`. Silent risk: a judge dividing 11/106 is not represented. |
| AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md | Yes (block B: 20 rows, field completeness) | Partially (supersession note) | B is 20/20 on field completeness only; **no check that DD-ids are referenced from any other doc**. 7 of 20 are orphans `[EVIDENCE]`. |
| AGRI-GRID-V2-UNKNOWN-REGISTER.md | Yes (block C: 15 rows, priority, test YES/NO, `STOP SEARCHING`) | Yes (marker presence) | Score 15/15; but the matrix's 11 `NOT STARTED` rows are linked to a U-id in only 1 case (U-12). No cross-link check exists. |
| AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md | Partial (block D: presence of the 5 envelope phrases plus 4 traceability labels in file text) | No | The score's `D_five_envelope_rule: 5/5` is a **text-presence** check, not an application check. A 0/5 actual application still scores full marks `[EVIDENCE]`. |
| AGRI-GRID-V2-SOURCING-BOM-CAD.md | Partially (F: file exists + "FreeCAD"/"Inventor" strings) | No | No check of price-field completeness, `NOT FOUND` counts, or the 17+13 CAD split claim. |
| COMPONENT-SIZES.json | No | No | 26-part structure and 19 `NOT FOUND` fields are unguarded. |
| DOWNLOAD-MANIFEST.md | No | No | 19/23/7/30 counts are unguarded (they happen to match). |
| AGRI-GRID-3D-MODEL-GAPS.md | No | No | Gap-count evolution unguarded; file untracked in git. |
| STRUCTURAL-CLOSURE-P4-P8.md | No | No | No machine check that the six claimed closures appear in the master table. They do not `[EVIDENCE]`. |
| QUESTIONNAIRE-FABRICATION.md | No | No | 0/37 answered is honest and unguarded. |
| PLAN-CYCLE5-REALITY-LOGIC.md | No | No | §6/§7 trap tables are unverified prose. |

`[DESIGN RECOMMENDATION]` The largest single silent risk is that block D of the score is a text grep, not a measurement: it certifies the envelope rule and §44 traceability because the words appear somewhere in the file. Fix: replace presence checks with row-level checks (count rows where all 5 envelope cells are non-dash, and rows carrying one of the 4 traceability labels).

## 3. Cross-document contradiction table

| Theme | Fork A (old / web model) | Fork B (V2 research spec) | Docs that stay silent or stale |
|---|---|---|---|
| Enclosure | `frontend/src/three/hardware.js`: `160 × 110 × 75 mm` grey IP65 (its `enclosureRevision` note admits this) | Dim table E1: `180 × 200 × 140 mm` white IP67 (₹620, Argt, Pune) | `AGRI-GRID-V2-HARDWARE-PACKAGE.md` still quotes the 180×80×100 / 280×200×140 pair from the sourcing file |
| Mast deployed height | web model plus a `620 mm` guide (the token appears 26× across 14 files) | Dim table A2: `2400 mm` max; structural closure uses CG at 1223 mm | `STRUCTURAL-CLOSURE-P4-P8.md` does not reconcile 620 with 2400 explicitly |
| Whip antenna length | `87 mm` as the quarter-wave (dim H1, 2.15 dBi) | Prompt/Blender docs use a `180 mm` whip export length | `DOWNLOAD-MANIFEST.md` counts 87 mm whip exports; the A02YYUW sourcing note uses 100° cone |
| A02YYUW beam angle | Matrix row: **15°** (distributor) vs **60°** (DFRobot datasheet), status `CONTRADICTORY` | Sourcing BOM: "datasheet says 60°, reseller 15°"; `COMPONENT-SIZES.json`: "datasheet spec table says **100°**"; PLAN-CYCLE5 §4: "datasheet says **100°**" | Four incompatible values across four files; no single authoritative number — now a **triple-value trap** |
| Structural conclusion | Matrix row "Mechanical/Structural": "**No** — all 9 load cases <10 MPa …" | Corrections §3: case D is **274.8 MPa** and exceeds yield; structural closure: assembly **topples at 2 N** on a bare base plate | Matrix row still publishes the pre-correction verdict; P2/P10 in the dim table carry the corrected rows, unreconciled into the matrix |
| Condensation box volume | Matrix/power rows use "200 cm³ box" | Structural closure: real enclosure ~5040 cm³ external, 25× larger, and the condensation number **does not transfer** | Research matrix row still cites 0.1–0.3 g per cycle for "a 200 cm³" box (U-03 remains `REQUIRES TEST`) |

`[ENGINEERING INFERENCE]` The dominant fork is **Rev1 (160×110×75, 620 mm) vs V2 (180×200×140, 2400 mm)**. It appears in at least 26 citations of "620", 17 of "2400", 4 of "180×200×140" and 30 of "87 mm" across docs/code. The web model and hardware registry disagree with the V2 dimension table, and neither file names the canonical revision.

## 4. Self-inflation check (docs claim vs. counts)

| Doc claim | Reality (counted) | Verdict |
|---|---|---|
| Matrix "106 question rows" | 106 | true |
| Matrix status distribution `PARTIALLY 34 · REQUIRES TEST 24 · VERIFIED 22 · FROZEN 14 · NOT STARTED 11 · CONTRADICTORY 1 · SEARCHING 0` | exactly those counts | true |
| Matrix "0 illegal status rows" | 0 illegal | true |
| Dim table "every row has five envelope columns and an empty envelope column is NOT complete" | 28/99 main rows have all five empty; 61/160 rows have none; no row is labelled `INCOMPLETE` | not applied |
| Dim table statuses are `OPEN · PARTIAL · DERIVED · MEASURED · —` | also in use: `REQUIRES TEST 11, PROVISIONAL 9, FROZEN 8, VERIFIED (corrected) 2` | vocab drift |
| "rows still at NOT FOUND (COMPONENT-SIZES)" | 19 `NOT FOUND` fields across 26 parts | true, unguarded |
| COMPONENT-SIZES "26 parts" | 26 top-level keys | true |
| DOWNLOAD-MANIFEST "19 datasheets, 17+13 CAD models" | 19 PDFs; 23 STEP + 7 STL + 30 TXT on disk | totals (23+7) consistent with the manifest's own total line; "17+13" describes the split, not the totals |
| UNKNOWN REGISTER "15-item unknown register" | 15 U-rows | true |
| DECISION LOG "20-item decision log" | 20 DD-rows, all complete | true |
| "6 NOT STARTED rows closed: P4–P8, E6" | None of those rows changed status in the master table | documented, not applied |
| Score D `5/5` envelope rule and `4/4` traceability | presence of words in the file, not application | over-credited |
| Overall research completeness `48/100` | arithmetic of the scorecard table | not re-verified here (out of scope) |

`[ENGINEERING INFERENCE]` The honest headline: the claims checkable by row count (106 matrix rows, 20 DDs, 15 U-ids, 26 parts, 19/23/7/30 files) are accurate. The one procedural rule that is supposed to be mechanical (the 5-envelope rule) is the thing not actually exercised. Accuracy of the process metadata is not the same as accuracy of the process.

## 5. Gap-closure analysis

- `STRUCTURAL-CLOSURE-P4-P8.md` publishes arithmetic for P4 buckling, P5 CG, P6 tipping, P7 anchor, P8 natural frequency and E6 free volume, and declares them `DERIVED`. The master table's rows still carry `NOT STARTED` in the basis column and `OPEN`/`REQUIRES TEST` in the status column. The two artefacts disagree; the master table — the one supposed to be authoritative — is the stale one.
- P4/P5/P6/P7/P8 are dimension rows, not coverage-matrix rows, so they do not appear in the 11 `NOT STARTED` matrix rows. The closure claim is therefore about a different (and smaller) population than the "11 unstarted" headline. That scope confusion is never flagged.
- The unknown register (15 U-ids, 11 bench-testable, 1 `STOP SEARCHING` marker) is in good shape, but 10 of the matrix's 11 `NOT STARTED` research rows do not cite any `U-xx` id (only the "pouch size" row cites U-12). The register is not, in practice, the index the matrix points at.
- The overall completeness self-score `48/100` is consistent with its own component scores (mechanical 55 … CAD 15); not re-verified here.

## 6. Prioritised fix list

1. `[DESIGN RECOMMENDATION]` Make the 5-envelope rule enforceable: add a sixth column `ENVELOPE COMPLETE = MI && CE && IT && SR && EE non-empty`, backfill the 61 row layouts that lack the five columns (J/L/M/N/O/P/Q and H7/K1), and re-label rows with any empty cell `INCOMPLETE` as the file's own rule promises. Replace the score's text-grep with a row count.
2. `[DESIGN RECOMMENDATION]` Apply `STRUCTURAL-CLOSURE-P4-P8.md` into `AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md`: update P4/P5/P6/P8 to `DERIVED`, P7 to `REQUIRES TEST (governing)`, E6 to `DERIVED`, and cite the closure file plus commit so a reader cannot tell which is authoritative. Add one line stating that dimension closure ≠ coverage-matrix closure.
3. `[DESIGN RECOMMENDATION]` Resolve the A02YYUW beam-angle trap into one authoritative value before printing: cite DFRobot's PDF p1 spec table (100°), its product page (60°) and the reseller (15°) in one place with a decided modelling value tagged `PROTOTYPE ASSUMPTION`. Never let four files carry four numbers.
4. `[DESIGN RECOMMENDATION]` Link each of the 11 `NOT STARTED` matrix rows to a U-id (or create the missing ones), and re-run the score with a cross-link check: no `NOT STARTED` row may be left without a register entry. This closes the gap between the unknown register and the research matrix.
5. `[DESIGN RECOMMENDATION]` Propagate the structural corrections into the matrix row "Mechanical/Structural — Does the mast fail structurally?" (currently "No … all <10 MPa"): replace it with the corrected statement (bending safe except 300 N case D; assembly topples at ≈2 N on a bare base plate). Keep the original wording in the corrections file. Add a guard check that forbids the stale phrase as an assertion.

## 7. What I did NOT check / remains open

- I did not open or verify any of the 19 datasheet PDFs, the 23 STEP / 7 STL files, or the `COMPONENT-SIZES.json` dimensional values against their cited sources; only counts were verified.
- I did not read the PCCOE brief §3 / §38 / §44 text; all "per brief" claims were taken as stated in the artefacts.
- I did not re-check the arithmetic of the structural-closure tables (P4/P5/P6/P7/P8/E6) or the unknown-register / scorecard self-scores; I treated them as internal claims.
- I did not verify whether "2 decisions were overturned" maps to specific `DD-xx` or correction rows; the regulatory correction is §1.2 (tagged `[EVIDENCE]`) and the structural one is §3 / `VERIFIED (corrected)`. Whether a single `DD-xx` row was explicitly retired is `[OPEN QUESTION]` — I found no `DD-xx` row whose status reads "superseded".
- I did not run any 3D measurement tool; the 15/15 part-dimension agreement claim in `AGRI-GRID-3D-MODEL-GAPS.md` is unverified.
- I did not check AUTORESEARCH / SAR figures except where quoted in `PLAN-CYCLE5-REALITY-LOGIC.md`.
- Git history for the gaps file and the round2 docs: all round2 files and the gaps file are **untracked**, so commit-direction claims cannot be verified.

## Final

RESEARCH-COVERAGE VERDICT: The research metadata is accurate (106 rows, 20 decisions, 15 unknowns, 26 parts, 19/23/7/30 downloads all check out), but the one procedurally load-bearing rule — the 5-envelope rule — is applied to only 16 % of the rows that have the columns and is certified by the scorer on a text grep, and the "6 rows closed" are documented in a closure file but not reflected in the master table, so the process artefacts describe a discipline they are not yet enforcing.
