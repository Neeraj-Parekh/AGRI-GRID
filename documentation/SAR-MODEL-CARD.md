# Model card: AGRI-GRID Sentinel-1 SAR water segmentation

Prepared for the PCCOE IGC 2026 finals (20-21 January 2027). Format follows Mitchell et al.,
"Model Cards for Model Reporting" (FAT* 2019). Every number below is taken from the repository;
the source file is named next to it. Nothing here was re-measured for this card.

Primary sources: `backend/space/sar.py` (`SAR_ACCURACY`, `do_not_quote`, `cross_check`),
`documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md` section 2 (the owner's SAR audit),
`documentation/round2/AUDIT-BACKEND-SAR.md`, and `documentation/round2/assets/sar/README.md`.

## 1. Model details

| Field | Value | Source |
|---|---|---|
| Architecture | U-Net with a ResNet-34 encoder, `segmentation_models_pytorch` | sar.py `SAR_ACCURACY["model"]["spec"]` |
| Input | Sentinel-1 GRD backscatter in dB: VV, VH (see note on PR below) | sar.py; assets/sar/README.md |
| Tile size | 512 x 512 pixels | sar.py |
| Output | One channel, sigmoid, binary water mask at threshold 0.50 | assets/sar/README.md |
| Loss | BCE + Dice | sar.py |
| Training data | Sen1Floods11: 4,384 weakly labelled + 431 hand-labelled chips | sar.py; PLAN-CYCLE5 section 2 |
| Lineage | Gujarat 2026, `quick_report/gujarat_2026/`, marked LIVE in the audit | sar.py |
| Checkpoint sha256 | `83c24334657a794854808b7f804b5b31f8a060269716a841734dce9389d32a1f` | assets/sar/README.md |
| Preprocessing (owner chain) | RTC, Gamma-MAP despeckle, PR derivation, LOS to ESRD, WorldCover and WorldPop masks | PLAN-CYCLE5 section 2 |

Note on input channels. The audit and `sar.py` record the input as `[VV_dB, VH_dB, PR = VV_dB - VH_dB]`.
The checkpoint that was reloaded on 8 November 2026 to make the published triptych is built with
`in_channels=2` (`[VV_dB, VH_dB]`, `make_triptych.py` line 38), and its hash matches the run that
produced 0.3817. PR is a linear function of VV and VH. Treat the 2-channel checkpoint as the
authoritative description of the evaluated model until the spec in `sar.py` is reconciled.

The weights are not in this repository. They live on the owner's external data disk, recorded
in `assets/sar/README.md`. `backend/requirements.txt` has no torch or `segmentation_models_pytorch`.

## 2. Intended use

- Estimate the wet fraction of one paddy field (share of field pixels classified as water) from a
  Sentinel-1 scene, as an independent SPACE channel.
- Cross-check that fraction against the GROUND channel (a stilling-well depth reading in cm) for
  Alternate Wetting and Drying (AWD) verification, flagging disagreement for human review.
- Users: the AGRI-GRID evidence layer and the reviewer who reads its DISCREPANCY flags.

## 3. Out-of-scope uses

- Flood disaster mapping or emergency response. The model was trained on flood events, but this
  deployment has not been evaluated for that purpose and makes no claim there.
- Yield, crop type, crop health or paddy classification. It is a flood-water segmenter, not a
  paddy classifier (assets/sar/README.md).
- Measuring water depth. The output is an area fraction; no depth-to-fraction conversion exists
  in the project (sar.py `cross_check` limitation).
- Certifying AWD or carbon credits on its own. A single channel is a reading, not evidence.
- Any per-pixel probability claim. No calibration curve exists (sar.py `SOLVER_NOTES`).

## 4. Data

- Training and evaluation: Sen1Floods11 (Bonafilia et al., 2020), Sentinel-1 chips with weak
  labels (4,384) and hand labels (431).
- Leak recorded by the owner's self-audit: 3,626 of 4,384 weak chips (82.7%) share a flood event
  with the validation or test split. The audit estimates this inflates validation mIoU by about
  0.036 (sar.py `weak_label_event_overlap`).
- Sen1Floods11 itself is not in this repository, so no figure here can be re-measured from the tree.
- There are no paddy-field labels, no AWD labels and no labels from Maharashtra in training.

## 5. Evaluation protocol

- Metric for the headline: per-chip mIoU (mean over chips of the per-chip IoU).
- Test set: the official Sen1Floods11 90-chip test split, with the Bolivia event withheld from
  training, validation and threshold selection. 89 of the 90 chips load in the evaluator (one is
  unreadable), so 0.3817 is a mean over 89 chips and 10 flood events (assets/sar/README.md).
- Threshold: 0.50, fixed at the validation optimum and never revisited against test.
- Seeds: three seeds for the validation band.
- Bolivia: 15 chips, held out as an out-of-distribution check.

## 6. Results

| Figure | Value | What it is | Quote it? |
|---|---|---|---|
| Official test, per-chip mIoU | **0.3817** | 89 loaded chips of the 90-chip test, Bolivia withheld, threshold fixed on validation | **Yes. This is the headline.** |
| 3-seed validation band | 0.4050 to 0.4192, mean 0.4122 +/- 0.0071 | Validation, three seeds; about 0.036 of it is the recorded leak | Yes, labelled as validation |
| Single seed (seed 43) | 0.4192 | Top of the band, one run | Only to reproduce the audit table |
| Bolivia OOD | 0.4382 (n = 15) | Different continent, season and geometry; uncertainty wider than its gap to 0.3817 | Only as "does not collapse off-distribution" |
| Global pixel-wise | 0.5923 to 0.6507 | Pooled over all pixels; answers a different question | No. Never as field-level accuracy |
| Metrics card, pooled water class | IoU 0.6209, precision 0.6927, recall 0.8569 | Pooled over the 89 test chips | Context only; recall above precision means water is over-predicted |

Why 0.3817 is lower than the validation mean: the test threshold was not tuned on test, and the
validation mean carries the recorded leak. A clean protocol is expected to score lower.

The evidence layer reports a per-pixel confidence of **0.3762**: the minimum of 0.3817,
0.4122 - 0.036, 0.4050, 0.4382 and 0.5923 (sar.py `sar_confidence`). It is below 0.5 on purpose.

## 7. How it is used in AGRI-GRID

`predict(infer_fn=...)` is the pluggable boundary. It runs a caller-injected model and returns
the mask unchanged. With no model, a model that raises, or a model that returns None, it returns
`mask = None` with status `UNAVAILABLE` or `MODEL ERROR`. It never synthesises a mask.
`sar_evidence()` turns that into the SPACE record; with no model, water fraction and confidence
are null and the record says UNAVAILABLE.

`cross_check(ground_water_cm, sar_water_fraction)` compares the two channels only at the extremes:

| Constant | Value | Kind |
|---|---|---|
| `DRY_CM` | 0.0 cm | policy: ground at or below this is dry |
| `WET_CM` | 3.0 cm | house rule shared with `backend/agri_api.py` |
| `DRY_MAX_FRACTION` | 0.05 | policy, not measured |
| `WET_MIN_FRACTION` | 0.20 | policy, not measured |
| `EXTENT_HIGH_FRACTION` | 0.60 | display bucket only |

| Status | When |
|---|---|
| `CONSISTENT` | ground dry and fraction at most 0.05, or ground wet and fraction at least 0.20 |
| `DISCREPANCY` | ground dry and fraction above 0.05, or ground wet and fraction below 0.20; review required |
| `INDETERMINATE` | ground depth strictly between 0 and 3 cm; no comparison is made; review required |
| `NO SPACE OBSERVATION` | no SAR fraction (the current state, since no model is injected) |
| `INVALID GROUND OBSERVATION` | ground depth not a finite number |
| `INVALID SPACE OBSERVATION` | fraction outside 0 to 1 |

Extent labels from `water_extent_class`: DRY, PATCHY, PARTIAL, EXTENSIVE, or UNKNOWN when no
fraction exists. The two fraction thresholds are conservative policy choices and have not been
tuned on field data.

## 8. Limitations and failure modes

These are known Sentinel-1 failure modes. None has been measured on AGRI-GRID fields.

- Speckle. Single-scene backscatter is noisy; the owner chain applies Gamma-MAP despeckling, and
  this module does no preprocessing of its own.
- Wind-roughened water. Wind raises backscatter from open water, so a flooded field can read as dry.
- Double bounce in tall rice. Once the canopy is tall, standing water under it returns strong
  backscatter instead of the dark signature of open water, so late-season flooded paddy can be missed.
- Revisit gaps. Sentinel-1 revisits roughly every 12 days at one site. The audit notes this cannot
  resolve AWD wetting and drying cycles that are faster than that (PLAN-CYCLE5 section 3).
- Mixed pixels. At about 10 m pixel spacing, bunds, channels and field edges mix with water in small
  fields; a 200 x 200 m field is about 400 pixels.
- Domain shift. Trained on flood events in Sen1Floods11, not on Maharashtra paddy under AWD.
- No Indian paddy labels. Nothing in training is an Indian paddy or AWD label.
- Depth versus area. The model gives area, the sensor gives depth at one point. The middle band
  is therefore INDETERMINATE by design.
- Calibration. mIoU is a biased proxy for per-pixel reliability, and no calibration curve exists.

## 9. Numbers we refuse to quote

| Item | Why |
|---|---|
| The older Pune `UNet6ChRobust` headline | Retired, not quoted. It is a training-set figure for a stale model whose transfer performance collapsed. |
| Any figure in `ABLATION_*.md` | Projections marked "Expected", with no results file. Unmeasured. |
| The label-gain figure in the self-audit | Marked CONFOUNDED by the owner's own audit. |
| The external rice-irrigation-mapping F1 | A plot-level classifier from another project; usable only as independent prior evidence. |
| Global pixel-wise 0.5923 to 0.6507 as accuracy | Different metric; about 1.57 times more flattering than per-chip mIoU. |
| One chip's IoU (Spain, 0.6136) | One chip above the mean; the triptych is the chip, the card is the mean. |

The retired Pune figure is guarded in code: `sar.py` holds it exactly once, inside `do_not_quote`,
and `_forbidden_scan()` fails the self-test if it appears anywhere else in that file.

## 10. Reproducibility

- Code: `backend/space/sar.py`. Standard library plus optional numpy; no torch, no network calls.
- Self-test, from `backend/`:

  ```
  python3 -m space.sar
  ```

  or equivalently
  `python3 -c "import sys; sys.path.insert(0,'.'); import runpy; runpy.run_module('space.sar', run_name='__main__')"`.
  Result on 11 December 2026: `SELFTEST: 70/70 passed, 0 failed`, numpy available, confidence
  0.3762, forbidden scan inside 1, outside 0. Exit code 0.
- The test-set figure was regenerated from the checkpoint by
  `documentation/round2/assets/sar/make_triptych.py`, which needs the external checkpoint and the
  Sen1Floods11 sample and cannot run from this repository alone.
- Outstanding: re-run the evaluation with the dataset present and commit the results file.

## 11. Citation and attribution

- Bonafilia, D., Tellman, B., Anderson, T., and Issenberg, E. (2020). Sen1Floods11: A georeferenced
  dataset to train and test deep learning flood algorithms for Sentinel-1. Proceedings of the
  IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) Workshops, 210-211.
- Contains modified Copernicus Sentinel data (years of acquisition as listed in Sen1Floods11). Sentinel-1 data are
  provided by the European Space Agency under the Copernicus programme.
- Mitchell, M., et al. (2019). Model Cards for Model Reporting. Proceedings of the Conference on
  Fairness, Accountability, and Transparency (FAT* 2019), 220-229.
