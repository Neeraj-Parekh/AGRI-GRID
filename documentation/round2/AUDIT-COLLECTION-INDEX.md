# AGRI-GRID — Round 2 Audit Collection Index

Owner: integrator. This file is the single entry point for the 13 adversarial audit reports
produced in the Round-2 pass of the PCCOE IGC AGRI-GRID node. Every number in any row below is
quoted from the corresponding audit file and was measured or run by the owner of that file in
the stated session. **Never reproduce a number into a judge-facing document without rechecking it
against the owning audit file and, for scalars, against `guard_round2.py`.**

## Score snapshot (this session)

- `score_round2.py` reported **88/100**, components `A=28 B=20 C=15 D=20 E=0`, verdict
  `infrastructure only – no physical validation yet`.
- `guard_round2.py` → `PASS`. Score is gameable: all 100 points obtainable without hardware.
  `E_ROWS_WITH_MEASUREMENT = 0`.

## Index (read in this order)

| # | Agent | File | Verdict | Parts clean | Runs/internals |
|---|---|---|---|---|---|
| 1 | SENSORS | `AUDIT-SENSORS.md` | geometry well-posed but water channel **non-functional** | 0/8 | `jsn_face ∩ stillTube` = 168.81 mm³ = 100 % |
| 2 | ENCLOSURE | `AUDIT-ENCLOSURE.md` | 2.5 mm tub with no mechanism to IP67; lid is inverted and z-fights | 0/6 | lid 92.8 % black; `vent_boss`, `nameplate` touch 0 mm³ |
| 3 | MOUNT | `AUDIT-MOUNT-STRUCTURE.md` | centre of gravity 14.15 mm outside its own base at 0 N | 0/7 | self-tip 0.446 N·m; prior 2.34 N·m figure false ×3.3–3.8 |
| 4 | ELECTRONICS | `AUDIT-ELECTRONICS.md` | `cell 0/1` interpenetrate 6.40 mm; SX1262 modelled 5.4× oversize | 0/47 | pitch exactly 2.54 mm but *not* dual row; `ds18b20_boot` 467.5 mm afloat |
| 5 | EXPORT-INTEGRITY | `AUDIT-EXPORT-INTEGRITY.md` | GLB/FBX silent 1000× unit error; 38 non-manifold edges; enclosure sealed shell | — | 102 meshes; 19 `NOT FOUND` fields in `COMPONENT-SIZES.json` |
| 6 | APPEARANCE | `AUDIT-APPEARANCE.md` | copper lid is z-fighting; sun doubled; water is pool-blue; 7.5/10 after fixes | — | 68.08 % white-clip hero; four 3.5-W suns |
| 7 | INTEGRATOR | `AUDIT-CROSS-ASSEMBLY.md` | mast through 9 of 68 parts; enclosure 44 % of specified volume | 59/68 | self-corrected enclosure "solid" claim → watertight tube, t ≈ 2.0 mm |
| 8 | ELECTRICAL | `AUDIT-ELECTRICAL-POWER.md` | 689 days but charge path unprotected (8.4 V Voc vs 8.0 V abs-max) | — | energy non-issue; XC6206 qi never specified |
| 9 | BACKEND-SAR | `AUDIT-BACKEND-SAR.md` | circularity migrated to `_weather_sim`; 0.3817 in no-model payload | — | 192/192 SPACE; 46/46 verify; guard PASS; gameable |
| 10 | FRONTEND | `AUDIT-FRONTEND.md` | physics 37 no test runner; lint 0/36 (5/33); 3.24 MB chunk | — | 0 THREE hits entry, but `Environment` fires >500 kB warning |
| 11 | PROVENANCE | `AUDIT-PROVENANCE.md` | 27/46 sampled traced; 17 untraceable | — | score 100 % paper-gamable; 0.3817 cited 53× |
| 12 | RESEARCH-COVERAGE | `AUDIT-RESEARCH-COVERAGE.md` | five-envelope rule is grep not application; 6-row closure over-claimed | — | 16 % real application; 10 of 11 `NOT STARTED` rows don't reach a U-id |
| 13 | INTEGRATOR-II | `AUDIT-CROSS-ASSEMBLY.md` (addendum) | matrix says mast "< 10 MPa", corrections say 274.8 MPa | — | never reconciled |

## Foreword — why so many 0 scores

Apart from `ELECTRICAL`, every auditor was told to **find defects, not praise**, and to assume the model was wrong until measured. Four of the seven geometry auditors (sensors/mount/electronics/enclosure) returned **0 parts clean** even when individual measurements came out excellent (header pitch *exactly* 2.5400 mm, symmetries 0.000 mm, all meshes watertight, all STL/OBJ formats clean). Their scale was

- `[PASS]` = the part satisfies the physical/behavioural spec if one exists, or
- `[WARN]` = a quantified real defect on an otherwise sound part, or
- `[FAIL]` = the part could not plausibly perform its function as modelled or specified.

A geometry audit that reports 0/10 of the parts clean for a blockout model is the *expected* result, not an over-call. What would be an over-call is rounding `[FAIL]` up to `[WARN]`, which we did not do. The one exception is `CROSS-ASSEMBLY (59/68)`, which counted *absence of verified cross-family interference* rather than fitness — a different and more lenient gate.

## Where to start reading
1. `AUDIT-CROSS-ASSEMBLY.md` — the only audit that sees every part at once.
2. `AUDIT-MOUNT-STRUCTURE.md` — the self-overturning number and the corrected bending stress.
3. `AUDIT-EXPORT-INTEGRITY.md` — the two scale/unit traps that bite any judge who imports.
4. `AUDIT-APPEARANCE.md` — the four independent reasons the renders read wrong.
5. `AUDIT-BACKEND-SAR.md` — sensor-chain honesty and the dead code exposure.
6. `AUDIT-FRONTEND.md`, `AUDIT-ELECTRONICS.md`, `AUDIT-SENSORS.md`, `AUDIT-ENCLOSURE.md` — deep dives per subsystem.
7. `AUDIT-RESEARCH-COVERAGE.md`, `AUDIT-PROVENANCE.md`, `AUDIT-ELECTRICAL-POWER.md` — process and electrical depth.

## Authoritative self-corrections that invalidate older notes

- **`enclosure` is an open-top tub with ~2.0–2.11 mm walls, not a solid block.** Cross-assembly's first report said "solid block — that was suspected, not measured". The integral check (140,062 mm³ cavity volume at 10.6 % fill, 16 vertices, 0 non-manifold, Euler χ = 2) proves hollow. It needs >1,500 triangles to be a real enclosure and still has none.
- **The lid is where the model breaks, not the box.** Z-fighting on a coincident face is a degenerate solid, and the enclosure had its own lid entering it without a seat.
- **274.8 MPa bending result is for the 2400 mm DMT specimen, not the 620 mm pole actually modelled.** MOUNT confirms on the geometry shown, 27.7 MPa, 10× lower.
- **The ≈2.34 N·m restoring moment is irreproducible** from the footprint stated alongside it; the SC-P4P8 author appears to have used π(0.045)² for the lever arm.
- **Cell geometry hangs `ds18b20_boot` 467.5 mm above the unit.**
- **Electrical citation `COMPONENT-SIZES.json:sx1262` does not exist.** ELECTRICAL mentioned this key; it is absent. ELECTRICAL's energy narrative must be re-sourced.
- **`AUDIT-ELECTRICAL-POWER.md`'s 3400 mAh vs 2600 mAh citation is a mismatch** — the part-label 3400 mAh does not match any cited 2600 mAh figure in the same document.
- **Header is not dual-row.** Pins at `y = 8.25` (z-stacked `_4.6` / `_1.9`), and each pin is 2.54 mm² — pitch used as physical pin width.
- **PROVENANCE agent counted 36 `.md` files**, RESEARCH-COVERAGE counted blocks. The divergence (36 vs 40, 103 vs 106) is real and tracked as `[OPEN QUESTION]` in RESEARCH-COVERAGE.

## Evidence tagging convention used throughout

- `[EVIDENCE]` = measured in this session
- `[ENGINEERING INFERENCE]` = derived from something measurable
- `[DESIGN RECOMMENDATION]` = proposed action, not observation
- `[ASSUMPTION]` = taken as input without verification
- `[OPEN QUESTION]` = identified, not answerable from this repo right now

Any claim in a judge-facing document that lacks one of these tags has not been triaged.
0