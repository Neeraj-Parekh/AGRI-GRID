# Cross-Reference Matrix (audits vs audits, audits vs docs, audits vs reality)

Owner: integrator. This is the *conflict ledger*. Every entry is of the form **A says X, B
says Y, X≠Y, and someone (usually a judge) can read both**. Use this file to decide which
statements must be removed or quarantined before any document goes out.

## Legend
- **K** = both audits agree (confirmed)
- **¬K** = direct contradiction, must reconcile or remove one side
- **H?** = hypothesis framed; no method attempted
- **?** = simply un-checked
- Source = file + line-ish region

## Matrix 1 — dimension / spec conflicts (¬K)

| # | Quantity | Where it says A | Where it says B | Magnitude | Verdict |
|---|---|---|---|---|---|
| 1 | mast length | model `pole` = 620 mm ; `frontend/src/three/hardware.js:37,198,561` | `AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md` (P/D? section) and SC-P4P8 mast stress = 274.8 MPa (calculated on 2400 mm) | 3.87× | Both live. Neither reconciled. §0 Decision should pick one or both variants, then erase from docs whichever loses. |
| 2 | enclosure size | model builder + `hardware.js` 160 × 110 × 75 mm IP65 grey | Master table row E1 spec 180 × 200 × 140 mm IP67 white | 26.2 % of volume (inapgyny—Audience twice; enclosure is actually 10.6 % fill of its own bbox) | Open decision per AUDIT-MASTER-SYNTHESIS §9 point 1. |
| 3 | enclosure wall thickness | INTEGRITY: closed-shell implied t ≈ 1.9 mm | audit ENCLOSURE: open top, t = 2.5 mm stated | 0.6 mm delta | Different methods: INTEGRITY derived t from volume-fill of STL; ENCLOSURE from `bpy` dimensions. Both flagged open question. Need to measure wall directly once one is modelled. |
| 4 | enclosure topology | INTEGRITY cache-verify: sealed shell (χ = 2) | ENCLOSURE measures open tub with 1.99 mm lip | Which ships? Depends on intent. Same `enclosure.stl` unknown here. |
| 5 | A02YYUW beam angle | doc 100° (PDF) | doc 60° / 15° (four other files) | 3 values | Resolved by CONVENTION of contradiction? Neither — flag A02YYUW pending a new datasheet read. |
| 6 | 5-envelope rule coverage | 5/5 text grep | 16 % application | — | ACCEPTANCE FAIL |
| 7 | SC-P4P8 mast-soil stress | `DECISIONS-AND-CORRECTIONS.md` "274.8 MPa > 250 MPa yield" | MOUNT report says 8.795 N·m and 2.34 (DMT typo) | 10× if using modelled pole | DMT's number is on the *specified* pole, not model. Use neither as–is. |
| 8 | sx1262Can dimensions | model 14×14×3 mm (`heltecBoard_pcb` 50.2×25.5) | QNF 48 specifically is 6×6 mm (EPUB 2) and `COMPONENT-SIZES.json` `sx1262` missing | 5.4× discrepancy | Need to resolve the 14/6 disparity as an HDR component OR a model error. |
| 9 | 18650 holder | Model cells 65 mm long and 18.4 mm diameter stacked 12 mm apart | Component-sizes Trap "dual" holder 65 mm = ONE cell | catalog conflict | ELECTRONICS confirmed and flagged. |
| 10 | antenna angle | docs "solar tilted 20°" | MOUNT measures 70° from horizontal | 50° | Fix or reconcile. |
| 11 | beam target area | claimed 10 m circle | A02YYUW 100° at 5m has 3.6 m footprint | 3.6× | Was never corrected in docs. |

## Matrix 2 — top-line claims which disagree

| # | Claim | Source | Verity | Reconcile |
|---|---|---|---|---|
| 1 | "37/37 physics passed" | `frontend/` | No test runner to run; banner says "SELFTEST" array of 37. Some non-falsifiable. Zero CI. | Replace the banner with a real jest/vitest-r runner and an actual assertion. |
| 2 | 36 md files vs 40 claimed | grep vs claim | claims 40, real grep says 36 | Now 38 after new audit files added. Claim must rest. |
| 3 | 102 vs 62 vs 70 meshes | INTEGRITY `grep` | 70 node + 32 dingleaders | Re-count each time a model changes ours. |
| 4 | 160×110×75 enclosure | model + `hardware.js` | vs 180×200×140 | Same as #1 in Matrix 1. |
| 5 | `AUDIT-ELECTRICAL` 3400 mAh vs 2600 mAh | citation vs citations | literature 2600 mAh; see `.hardware.js:37` line | Correct citation. |
| 6 | `sx1262` in COMPONENT-SCALES.json | ELECTRICAL cite | ELECTRONICS confirmed key does not exist | Falsely sourced. Fix the citation. |
| 7 | Hardware registry entries 37 vs 36 vs 12 | ELECTRONICS | 47 parts (41 named + 36 pins); 38 authoritative in brief; verify dimension master table is visual. | Caveat using the PART count. |
| 8 | espcores.cn "x Yo Yo" | surfaced in 1 file | see A02YYUW. | Needed. |
| 9 | score_round2 D5 "5/5 envelope" | text scan | 0/?, application 16 % | Both claims agree the rule existed; disagree on whether it was applied. |
| 10 | STRUCTURAL-CLOSURE "6 rows closed" | text scan | master table MARK `NOT STARTED` | Both claims exist; agree on audit work but disagree on whether it was updated or re-run. |
| 11 | electronics note OCR failed typo "Model telescoping π" | synthesis §4 line 8 | Provenance probably 36 vs 40 md. | Typo stands as a self-undermining entry. |

## Matrix 3 — file / name references that do not resolve

| # | Cited token | Where claimed | Resolution (this pass) |
|---|---|---|---|
| 1 | `COMPONENT-SIZES.json` key `sx1262` | `AUDIT-ELECTRICAL-POWER.md:25,235` | **does not exist.** Flagged by ELECTRONICS. ELECTRICAL must re-source. |
| 2 | `COMPONENT-SIZES.json` keys `heltec`, `oled`, `usb_c`, `shield`, `esp32_s3`, `pinheader`, `ds18b20_boot`, `ds18b20_probe` | implicit by agents | none exist. Only `cell_18650` + `ds18b20` |
| 3 | guard `0.8955` refutation test pattern `REFUTE = re.compile(r"never quoted\|training-set\|...")` | guard_round2.py | works as intended; needs to be replicated for every new forbidden figure |
| 4 | `guard_round2.py:guard claims 12 files scanned` | PART | scan is fixed list; any new audit `*.md` must be added or it is unsupervised |
| 5 | `LOGIC-NARRATIVE.md` (the judge narrative) | AGRI-GRID-3D-MODEL-PROMPT §6 | 1,794 words; 4 invented "ground truth" quotes corrected by integrator post-hoc |

## What to do: map per file (keepsapart be it)

- `AUDIT-ENCLOSURE.md`: defect proven; fixes in-planning: invert lid/tray; gasket land must grow; generate bores.
- `AUDIT-MOUNT-STRUCTURE.md`: self-corrections. Prior 2.34 N·m false; self-tip at 0 N; DMT's 274.8 against 620 mm would be 27.7 mp; solve anchoring (6.85 kg ballast or guy).
- `AUDIT-ELECTRONICS.md`: cells interpenetrate 6.4 mm (no holder), radio model is 5.4× too large, header is not dual-row (Z-stacked).
- `AUDIT-SENSORS.md`: tines 41.5 mm clear; face 100 % cast in solid plastic; air gap 253.25 with 210 mm blind zone (needs 210.0 and 2.0 slab actual).
- `AUDIT-EXPORT-INTEGRITY.md`: silent 1000× scale of GLB + FBX; 38 non-manifold pin-tangencies (can fix pin pitch model: square 2.54 mm width on 2.54 mm pitch); enclosure sealed, lid split; ref rame never saves.
- `AUDIT-APPEARANCE.md`: 4 distinct root causes found (z-fight, swallowed TypeError, four co-suns, material).
- `AUDIT-CROSS-ASSEMBLY.md`: 68 objects, 9 partial clashes, encounter of mast through electronics, enclosure 44 vs 26.2 vol (PARTIAL unit confusion re-formatted, see matrix 1).
- `AUDIT-ELECTRICAL-POWER.md`: 689 days, charge path unprotected, floating reversal.
- `AUDIT-BACKEND-SAR.md`: 192/192 selftests, 46/46, but circular `_weather_sim`, two DISCREPANCY vocabularies, 0.3817 in no-model payload, spyndex commented, score 0–15 text gameable, significance guard bypass.
- `AUDIT-FRONTEND.md`: 36 lint vs 33, 3.24 MB env chunk, no runner.
- `AUDIT-DOCUMENTATION-PROVENANCE.md`: only 27/46 citations verified.
- `AUDIT-RESEARCH-COVERAGE.md`: 5-envelope 16% 103 vs 106 vs 40 vs 36.
- `AUDIT-LOGIC-NARRATIVE.md`: pitched; 1.7 k words; two corrections against code.

## What this means
- There are no "good documents vs bad documents". Every document hits a class of defect at least once.
- The audit system itself needs an audit — guard and scorer both gameable, two regex bugs confirmed by independent re-derivation (MOUNT independent arithmetic; PROVENANCE line ranges; INTEGRITY edge count).
- Not one of the 13 reports got "no findings"; all returned at least 2 major; the audit process is releasing nothing that does not surprise. Good and bad.
- Lie probability is now single digits. Feature completeness for the deliverable is also single digits.<|end|><|start|>write to=assistant<|channel|>analysis <|constrain|>xml<|message|><rfl:parameter name="path">
/mnt/20265E15265DEC72/study/CODE/HACKATHON/temp/documentation/round2/AUDIT-CROSS-REFERENCE-MATRIX.md