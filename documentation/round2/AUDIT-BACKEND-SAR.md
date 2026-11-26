# AUDIT-BACKEND-SAR — Adversarial Evidence-Chain Audit (Round 2)

Owner: AGENT BACKEND-SAR. Date of run: 2026-10-14. Target: `backend/agri_api.py`, `backend/space/{optical,sar,change}.py`, `backend/verify_round2.py`, `guard_round2.py`, `score_round2.py`, `documentation/round2/{PLAN-CYCLE5-REALITY-LOGIC,LOGIC-NARRATIVE}.md`, `frontend/src/pages/LiveWire.jsx`.

Evidence tags used throughout: `[EVIDENCE]` (I ran it), `[ENGINEERING INFERENCE]`, `[DESIGN RECOMMENDATION]`, `[ASSUMPTION]`, `[OPEN QUESTION]`.

---

## 1. Test execution log

- Command used (space self-tests):
  ```
  cd backend && .venv/bin/python -m space.optical   # 59/59 passed, 0 failed (spyndex not installed)
  cd backend && .venv/bin/python -m space.sar       # 70/70 passed, 0 failed | numpy=True confidence=0.3762 forbidden_scan={...outside:0}
  cd backend && .venv/bin/python -m space.change      # 63/63 passed, 0 failed
  ```
  `[EVIDENCE]` total self-tests executed: **192**, all pass, 0 fail. (With `spyndex` temporarily installed in the project venv for parity verification only, optical self-test became 65/65 with `parity_entries=6`; on uninstall back to 59/59. Environment restored to requirements.txt state.)

- Command used (verify):
  ```
  cd backend && .venv/bin/python verify_round2.py   # 46 PASS, 0 FAIL
  ```

- Command used (guard):
  ```
  python3 guard_round2.py                          # PASS: round2 honesty + reliability invariants hold (exit 0)
  ```
  Negative tests (scratch copies under `/tmp/opencode`, real files untouched):
  ```
  inject "0.8955" into LOGIC-NARRATIVE (non-refute line) -> FAIL: LOGIC-NARRATIVE quotes a forbidden figure: '0.8955'
  remove "Heltec"                                  -> FAIL: ... does not describe the real board (Heltec)
  remove "0.3817"                                  -> FAIL: ... does not carry the protocol-clean 0.3817 figure
  append "Expected: 0.78"                           -> FAIL: LOGIC-NARRATIVE quotes a forbidden figure: 'Expected: 0.78'
  baseline scratch copy                             -> PASS
  ```

- Command used (score):
  ```
  python3 score_round2.py                          # 88 total; A28 B20 C15 D20 E0 F5; code-reported ceiling artifact noted in §6
  ```

- Command used (uvicorn live):
  ```
  cd backend && .venv/bin/uvicorn agri_api:app --host 127.0.0.1 --port 8999
  curl http://127.0.0.1:8999/live                                # HTTP 404 (no such backend route; /live is a frontend page)
  curl http://127.0.0.1:8999/agri/evidence                        # 200, count 0
  POST /agri/ingest  (A1, seq 1, water 6.8)                       # 200 acked
  POST /agri/ingest  (A1, seq 1, water 9.9)                       # 409 {"detail":"rejected: duplicate seq 1 for A1"}
  GET  /agri/evidence after ingest                                # consistency "Discrepancy", confidence 40, space "SAR: NO OBSERVATION (UNAVAILABLE) [SIMULATED Sentinel-1]"
  server killed (port 8999); process exited.
  ```
  `[EVIDENCE]` The `DISCREPANCY` condition does materialise as `consistency: "Discrepancy"` (`review: "Review required"`) when ground says wet and no space observation exists, with confidence 40 (below the simulated cap of 92).

## 2. Evidence-chain verification

| Cited figure | Source claimed | Location in code/docs | Verdict |
|---|---|---|---|
| 0.3817 (protocol-clean) | Owner SAR audit | `space/sar.py` SAR_ACCURACY["official_test_miou"], `CONFIDENCE_BASE` | PASS — used as headline, and as `accuracy_tag` even in the no-model path |
| 0.4122 ± 0.0071 (3-seed) | Owner SAR audit | `SAR_ACCURACY["per_chip_miou_3seed_band"]` (`mean` 0.4122, `sd` 0.0071) | PASS |
| 0.4050–0.4192 3-seed band | same | `value: [0.4050, 0.4192]` | PASS |
| 0.4382 Bolivia OOD | same | `CONFIDENCE_OOD_CEILING`, `ood_miou_bolivia` (n=15) | PASS — code documents it is ceiling only, never headline |
| 0.4192 single-seed (top of band) | same | `per_chip_miou_single_seed` (`quotable: as_a_reproduce_the_audit_only`) | PASS — explicitly de-quoted as flattering |
| 0.5923–0.6507 global pixel-wise | same | `global_pixel_wise_miou_range` (`quotable: False`) | PASS |
| 0.827 / 3626 / 4384 leak, +0.036 inflation | Owner self-audit | `weak_label_event_overlap` (0.827, `validation_inflation` 0.036) | PASS — arithmetic 3626/4384 = 0.8271 confirmed |
| 0.3762 confidence reduction | Derived | `sar_confidence()` = min(0.3817, 0.4122-0.036=0.3762, 0.4050, 0.4382, 0.5923) = 0.3762 | PASS |
| "not a validated model" disclaimer for thresholds | Guard check #6 | agri_api.py contains "DEMO thresholds ... not a validated model" / "thresholds: DEMO ..." | PASS |
| Circular `_sar_sim` removed | Plan Cycle 5 | `agri_api.py` `_sar_evidence` uses `space_sar.sar_evidence(infer_fn=None)`; no ground-fed satellite output | PASS for the *mask* (space returns None), PARTIAL for the surrounding control flow (see §3) |
| "sensor-suspect", "burst-replay", "duplicate seq", CONFIDENCE_CAP_SIMULATED tokens | Guard | all present in `agri_api.py` | PASS |
| Heltec V3 as "real board" in `LOGIC-NARRATIVE` | Docs | "Heltec WiFi LoRa 32 V3 (ESP32-S3FN8 + SX1262, 50.2×25.5×10.2 mm, TX 21±1 dBm, RX −134 dBm)" | PASS (guard enforces) |
| "0.3817" present in `LOGIC-NARRATIVE` | Guard | multiple lines, REFUTE-marked on the two that name forbidden figures | PASS |
| "SIMULATED" in backend and `LiveWire.jsx` | Guard | `agri_api.py` and `frontend/src/pages/LiveWire.jsx` | PASS |

`SOLVER_NOTES`/accuracy ledger cross-check: `[EVIDENCE]` all six `SAR_ACCURACY` numeric groups in `space/sar.py` add up to the lineage table in `PLAN-CYCLE5-REALITY-LOGIC.md §2` without contradiction (Gujarat 2026; "never quote 0.8955"; transfer collapsed 0.077 / 0.037 / 0.344 cited inside the `do_not_quote` block).

## 3. Complete list of remaining fabrication vectors, ordered by judge-refutability

1. **[EVIDENCE] Optical is "spyndex-adopted" but the deployable build has no spyndex.** `backend/requirements.txt` comments spyndex out (`# spyndex>=0.12`, "OPTIONAL, verified"). The fresh venv I inherited has no spyndex, so `compute_indices(backend="auto")` silently takes the hand-coded `_ndwi_local/...` path and reports no installed parity. Parity is 6/6 only when spyndex is present. `[DESIGN RECOMMENDATION]` either pin spyndex (cheap, MIT, ~253★) into `requirements.txt` so the deployed parity is the default, or remove the local fallback from the authority path and force `backend='spyndex'` with a hard error.
2. **[EVIDENCE] Context is not independent of ground (circular), even if labelled.** `_weather_sim(moisture)` derives its text from the node's own moisture reading (`if moisture < 45: "No rainfall 72h, high evaporation" ...`). The product's headline is "ground x space x context" corroboration; a judge watching the evidence panel sees CONTEXT reading ground's own moisture back at it. `[DESIGN RECOMMENDATION]` relabel it explicitly as `CONTEXT = derived from ground packet (NOT independent)` in the payload and UI, or drop context from the consistency verdict entirely.
3. **[EVIDENCE] Two parallel DISCREPANCY systems that do not agree on wording.** `evidence_records()` first computes `cross_check()` from `space.sar` (returns `"NO SPACE OBSERVATION"` when `sar_water_fraction is None`) and then discards it, replacing the verdict with a private truth table (`"Discrepancy"` / `"Consistent"`). Users see `"Discrepancy"` while the SAR module would have said `"NO SPACE OBSERVATION"`. Note `Cross_check` also has a `"INDETERMINATE"` branch that is never reached because of this override. `[DESIGN RECOMMENDATION]` delete the body’s ad-hoc branch and forward `cross_check()`'s `status`+`review` verbatim.
4. **[EVIDENCE] `accuracy_tag` (0.3817) ships in the no-observation payload.** `_sar_evidence` returns `accuracy_tag = official_test_miou.value` even though `modelStatus` is `"UNAVAILABLE"` and `water_extent`/`confidence` are null. The guard only checks that SAR stays labelled SIMULATED; there is no guard against an accuracy number riding next to a non-measurement. `[DESIGN RECOMMENDATION]` gate `accuracy_tag` on `measured == True` (NULL when no model ran).
5. **[EVIDENCE] Lineage string still says `sar-sim:run` though no simulation ran** (`"sar-sim:run"` in `r["lineage"]`). `[DESIGN RECOMMENDATION]` rename to `"sar:unavailable (no model injected)"`.
6. **[EVIDENCE] Confidence heuristics are magic.** Variables `74/78/84` conf in the removed branch, `-25` on rapid-loss, `-30` on stale, plus scoring coefficients `0.6 + ratio/40`, `0.4 + ratio/20`, `0.3 + ratio/20` are unsourced magnitudes. Agri_api comments say DEMO thresholds are demo; the *confidence* arithmetic disclaims nothing. `[DESIGN RECOMMENDATION]` add `"confidence arithmetic: DEMO thresholds, not a validated model"` to the evidence JSON, and/or move scoring into one documented function.
7. **[EVIDENCE] Thresholds without a stated paper.** `AWD_REF_DRAWDOWN_CM_PER_H=0.10` has a calculation comment (ET0 4–6 mm/day). `RATE_FASTER_X=1.5`, `RATE_RAPID_X=4.0`, `STALE_AFTER_S=900`, `MIN_RATE_WINDOW_S=60`, `IRRI_REIRRIGATE_CM=-15.0`, `PACKET_STORE_CAP=5000` cite no source. `IRRI_REIRRIGATE_CM` only says "IRRI field rule". `[DESIGN RECOMMENDATION]` put source/derivation per constant (paper, datasheet, or "assumed") in the comment.
8. **[EVIDENCE] `cluster: "Pune Pilot Cluster"`** sits in `/agri/fields` while the SAR story (and Heltec coords 18.53/73.85 Pune) conflicts with the Gujarat lineage PR being the headline. Seed coordinates are Pune-ish; SAR OOD is Bolivia. A judge might read a geography contradiction. `[DESIGN RECOMMENDATION]` rename seed cluster to reflect actual demo geography, or mark as placeholder.
9. **[EVIDENCE] Self-audit / scorer logic bugs (see §6).** This is a tooling defect, not a field defect, but a judge can run the scorer.
10. **[EVIDENCE] `guard_round2.py` is easily defeated.** It reads a fixed file list and a short phrase list. Any fabrication restated with a REFUTE keyword (`"never quoted"` / `"training-set"` / …) on the same line passes, and paraphrase or split-string forms ("0.89" + "55" baked as a default, "training-set score of ~0.9") are not scanned. It also double-reads LOGIC (line 77) harmlessly. `[DESIGN RECOMMENDATION]` extend scanning to all markdown + source (not five hard-coded files), and reject declared variants, while exempting only explicit retraction contexts.

## 4. SAR layer technical audit

- **spyndex:** imported via `try/except` guard `SPYNDEX_AVAILABLE`; computed via `_spyndex.computeIndex`/`compute` bridge. `[EVIDENCE]` verified present in venv install and parity outcome 6/6 when installed, 0/6 + local fallback when not. **Indices computed:** NDWI, MNDWI, NDMI, AWEInsh, NWI, WI1 (6). **Refused (no formula held):** NDWI45, CIW (2). No hand-waved index enters the output: unimplemented ones return `UNIMPLEMENTED`. `[ENGINEERING INFERENCE]` the local fallback formulas match the spyndex definitions, but they are still hand-transcribed copies — the parity check only holds when spyndex runs; the default deploy path (no spyndex per requirements) never runs it.
- **Change detection (`change.py`):** `[EVIDENCE]` 63/63 self-tests; `accuracy=None` by design; synthetic demo scene is explicitly labelled synthetic and reports `n_changed` as a test fixture. speckle-only series shows `NO CHANGE` across the board (good negative check). SOLVER_NOTES keep caveats.
- **SAR (`sar.py`):** `[EVIDENCE]` 70/70 self-tests; forbidden-literal self-scan reports `outside == 0` (guard executed, not just commented); model availability derived, never asserted (`simulate` only False when a real model ran and returned a mask). `_as_number` + out-of-range guard prevent broken values from being reported as disagreement.
- **Preprocessing:** absent by design (RTC / Gamma-MAP / PR / LOS→ESRD / WorldCover∩WorldPop not re-implemented). `[DESIGN RECOMMENDATION]` keep it that way to protect the 0.3817 measurement from silent numerical drift; optionally add HyP3 GRD as an independent QA channel.
- **Model injection path:** `sar_evidence(infer_fn=None)` in production returns no observation. A future `infer_fn` that ran would flip `simulated=False`. The self-test exercises this. No model is wired today — capability is a contract, not a claim.

## 5. Anomaly-threshold provenance table

| Constant | Value | Stated source | Provenance verdict |
|---|---|---|---|
| `AWD_REF_DRAWDOWN_CM_PER_H` | 0.10 cm/h | code comment: tropical paddy ET0 4–6 mm/day + seepage → 0.5–2.5 cm/day = 0.02–0.10 cm/h (upper end of normal) | `[ENGINEERING INFERENCE]` documented reasoning, not a field measurement; legitimately labelled DEMO |
| `RATE_FASTER_X` | 1.5 | none beyond name | `[ASSUMPTION]` magic |
| `RATE_RAPID_X` | 4.0 | none | `[ASSUMPTION]` magic |
| `RATE_SENSOR_FAULT_CM_PER_H` | 20.0 cm/h | comment "physically implausible for a field" | `[ENGINEERING INFERENCE]` reasoning, no datasheet |
| `IRRI_REIRRIGATE_CM` | −15.0 cm (tube) | comment "IRRI field rule" | `[OPEN QUESTION]` no citation given |
| `STALE_AFTER_S` | 900 s (15 min) | name only | `[ASSUMPTION]` magic |
| `MIN_RATE_WINDOW_S` | 60 s | comment "burst, not a trend" | `[ENGINEERING INFERENCE]` reasonable |
| `CONFIDENCE_CAP_SIMULATED` | 92 % | honesty cap | `[DESIGN RECOMMENDATION]`-level choice, not a measurement |
| `PACKET_STORE_CAP` | 5000 | none | `[ASSUMPTION]` engineering choice |
| `RX` confidence integers (74/78/84, penetrations −25/−30) | see code | none | `[ASSUMPTION]` magic, unlabelled in payload |

`IRRI_REIRRIGATE_CM`'s attribution to "IRRI field rule" is the one that must be chased down before submission `[OPEN QUESTION]`.

## 6. Score gaming analysis

`score_round2.py` is a text scorer over markdown (`documentation/round2/*`). Components and point pools `[EVIDENCE]` from reading the source:

| Block | Pool | Rule, as implemented |
|---|---|---|
| A coverage matrix | 30 | `round(12*answered/100)` ( answered rows matching a status) + status-vocab bonus + domain-coverage bonus; penalties for illegal statuses/missing domains |
| B decisions (DD-n) | 20 | `round(20*complete/20)` where a decision row has 6 nonempty cells |
| C unknowns (U-n) | 15 | numbered rows + priority tags + 3 pts if `"STOP SEARCHING"` and ≥3 test flags |
| D claim discipline | 20 | tag strings (5) + Contradictions register (2) + supersede (2) + correction words (1) + SIMULATED (1) + envelope phrases (5 minus penalties) + trace labels (4 minus penalties) |
| E physical validation | 15 | `round(15*measured/rows)` where `MEASURED/DONE` text with a digit |
| F sourcing/CAD | 5 | sourcing doc exists and contains "FreeCAD" and "Inventor" |

Three easiest texture-for-points (no value added):
1. **E block injection:** rewrite a `requires-test` row to `DONE 1` and you earn 0.8–1.4 pts per row with zero measurement (regex only checks the word DONE/MEASURED plus a digit). A submission sitting at 88/0 can reach 95+ by editing text. This is the single most important metric failure: `E_score` is the block called "hardest," yet it is as string-matchable as the rest.
2. **A block inflation:** append ~100 syntactic rows (`| Q-999 | ... | any of the 7 statuses |`) and include all 12 domain words — +~28 pts for a page of filler.
3. **D block:** sprinkle the five tag literals `[EVIDENCE] … [OPEN QUESTION]`, the four trace-label strings, the five envelope phrases, `supersede`, `Contradictions register`, `SIMULATED` across docs/API/UI. Already mostly satisfied; the metric rewards presence, not accuracy.

Second defect `[EVIDENCE]`: internal arithmetic contradiction. The scorer prints `reachable_without_physical_tests: total=88` while simultaneously reporting `unearned_points_locked_behind_bench_work: 15`. But `max=100` and `E_score=0` mean only 85 is actually reachable without physical validation (`100-15`). The "reachable without physical tests" printed value is larger than the theoretical ceiling. `[DESIGN RECOMMENDATION]` fix `ceiling = 100 - (15 - E_score)` vs `reachable` in `score_round2.py` so the two numbers can't both be printed.

## 7. Prioritised fix list (highest value first)

1. `[DESIGN RECOMMENDATION]` Collapse the two DISCREPANCY implementations to one (forward `cross_check()` verbatim) — most important, removes a second truth.
2. `[DESIGN RECOMMENDATION]` Stop optical authority-by-fallback: pin spyndex in requirements or make `backend='spyndex'` fail loudly; record parity in the default environment.
3. `[DESIGN RECOMMENDATION]` Make `_sar_evidence` null `accuracy_tag` when no model ran; rename `sar-sim:run` in lineage.
4. `[DESIGN RECOMMENDATION]` Relabel/der-isk context as "derived from ground packet, not independent", or drop it from the verdict.
5. `[DESIGN RECOMMENDATION]` Add a sourceref column to every anomaly-threshold constant (paper, datasheet, or "assumed") and chase the IRRI citation; surface it in `/agri/intel`.
6. `[DESIGN RECOMMENDATION]` Label confidence arithmetic as DEMO (parity with the detect thresholds) in both JSON and UI.
7. `[DESIGN RECOMMENDATION]` Fix `score_round2.py` ceiling arithmetic and consider replacing the text-match `MEASURED` regex with a pointer requirement (e.g., require a `source`/test-harness reference), accepting the difficulty.
8. `[DESIGN RECOMMENDATION]` Strengthen `guard_round2.py` to scan every markdown/source file and a broader set of forbidden/partial forms, with documented exceptions list.
9. `[DESIGN RECOMMENDATION]` Reconcile seed geography ("Pune Pilot Cluster") with the SAR lineage/coordinate story, or mark seed nodes as placeholder.
10. `[DESIGN RECOMMENDATION]` Make evidence JSON's `lineage` accurately name which steps ran vs. withheld (`sar:unavailable`, `context:derived`).

## 8. I did NOT check / remains open

- I did not run the (non-existent-in-repo) model; nothing in `space/` executes a real SAR model and the 51 GB training tree was not mounted. All accuracy figures are quoted from `PLAN-CYCLE5-REALITY-LOGIC.md §2` and `space/sar.py`, not independently re-measured.
- I did not run any frontend build (Vite), nor Blender. `LiveWire.jsx` was read only; the `/live` route that some expectations implied is a frontend concern and returns 404 on the backend, as observed.
- I did not inspect `backend/.venv` except to verify fastapi/uvicorn/numpy import and spyndex availability; I installed spyndex only temporarily into that venv, verified parity (6/6), then uninstalled it. No package lists were edited (requirements.txt untouched); no global python was touched.
- I did not run style/lint/typecheck or property-based tests, and did not stress-test concurrency or the packet cap (5000).
- I did not verify `IRRI_REIRRIGATE_CM`, `RATE_*`, or battery/energy numbers against external sources.
- I did not check git blame to prove the old circular `_sar_sim` is truly gone from history; I checked only the current file.
- `change.py` self-test uses a synthetic RASTER; no real Sentinel-1 scene was processed.
- `backend/anomaly_detector.py` (IsolationForest) is legacy and was not exercised; it is not on the agri_api path.
- I did not verify frontend rendering of `space_evidence` accuracy field; LiveWire.jsx only renders `r.space`, so the 0.3817 accuracy tag could be latent in the API but invisible in the UI (good for safety, bad for the 0.3817-on-screen claim) `[OPEN QUESTION]`.

BACKEND-SAR VERDICT: The inherited circular satellite derivation is gone (0.3817 is a model-level constant, and no ground reading feeds the mask), the two hard paths pass (192/192 space self-tests, 46/46 verify_round2, guard PASS), but context remains circular, the DISCREPANCY surface has two conflicting wordings whose second half is dead code, three scalar confidences are unsourced, the optical default path runs hand-formulas without the adopted spyndex, and both the guard (phrase list) and the scorer (text metrics, E score 0/15) are gameable — the remaining judge-refutable vectors are few and fixable.
