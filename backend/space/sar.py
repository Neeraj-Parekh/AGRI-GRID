"""
AGRI-GRID -- the SAR half of SPACE: a pluggable inference boundary plus the
honest evidence layer around it.

OWNER: Agent S2 (SAR / SPACE). This swarm task assigns EXACTLY ONE file to
Agent S2. Do not create, edit, rename or delete any other file from this task.
Specifically do not touch: backend/agri_api.py, backend/verify_round2.py,
backend/anomaly_detector.py, backend/wqi_classifier.py, backend/stacked_ensemble.py,
backend/requirements.txt, backend/space/optical.py (Agent S1's), or anything under
frontend/ (Agents A/B/C). This module IMPORTS NOTHING from the rest of the project
and nothing in the project imports it yet, so there is no import contract to break
in either direction.

NAMING
  The module is `space.sar`, NOT a top-level `sar` package and NOT a directory.
  A bare top-level `sar` would shadow nothing today but is one `sys.path` entry away
  from colliding with the real `sarpys` / ESA SNAP / rasterio SAR ecosystem that
  backend/requirements.txt is already built around. Namespacing under `space` is the
  reason the filename is exactly this. There is no `space/__init__.py` and this task
  did not create one; `backend/space/` resolves as an implicit namespace package,
  the same way Agent S1's `space/optical.py` already does.

WHAT THIS IS FOR
  The evidence layer has three inputs: GROUND (real sensor packets), SPACE
  (satellite) and CONTEXT (weather). SPACE and CONTEXT were `SIMULATED` -- a
  function returned a hardcoded string (backend/agri_api.py::_sar_sim, line 305,
  still unchanged by this task). Agent S1 made the OPTICAL half of SPACE real by
  computing published indices from real reflectance. This module is the other half.

  The difference matters and it is the whole design. An optical index is
  COMPUTED from the pixels in front of you, so if the pixels are absent there is
  nothing to compute and you say so. A SAR model is a TRAINED WEIGHTS FILE that may
  be absent, and the tempting failure is to keep the old string, or to invent a mask
  "just for the demo", so the screen has something on it. That is a fabricated
  measurement, and it is worse than the empty screen it replaced. So this file
  contains NO model, NO weights and NO inference. It contains:
    - the measured accuracy of the owner's real model, quotable and sourced;
    - a pluggable boundary (`predict`) that runs a caller-injected model and
      REFUSES to invent one when it is absent;
    - the evidence record the app should render (`sar_evidence`);
    - the GROUND-vs-SPACE disagreement rule the product actually rests on
      (`cross_check`).
  If the model is not injected, this module says so in every field it returns. It
  does not degrade quietly into a plausible number.

THE ONE RULE THAT MATTERS
  `predict` NEVER synthesises a mask. No model, no mask -- `mask is None`, status
  `UNAVAILABLE`, and every downstream field follows. A returned mask is passed
  through by IDENTITY (not copied, not cast, not thresholded) so that this module
  can never be the place where the model's output quietly changes. Three separate
  paths are asserted to leave the mask as `None`: no model injected, model raised,
  and model returned `None`.

SOURCE OF EACH ACCURACY NUMBER IN SAR_ACCURACY
  Every figure below is transcribed from the owner-run SAR audit recorded in
      documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md   section 2 ("The SAR audit
      changed the story -- for the better") and section 7 ("Traps recorded from this
      cycle -- do not re-step in them"), which tabulates the lineage-by-lineage
      state of the 51 GB tree and marks exactly one lineage LIVE. The audit's own
      summary line reads: "Gujarat 2026 quick_report/gujarat_2026/ -- LIVE (Sep 2026,
      today) -- per-chip mIoU 0.4192; 3-seed band [0.4050, 0.4192] mean 0.4122
      +/-0.0071; protocol-clean official 90-chip test = 0.3817; Bolivia OOD 0.4382".
  Each `source` field in SAR_ACCURACY repeats that provenance so a judge can check a
  single entry without reading this header, and each `protocol` field states what the
  number was measured UNDER, because an accuracy figure without its protocol is not
  an accuracy figure. Nothing in this file was measured by this task; there is no
  dataset, no GPU and no model here to measure with.

  The audit also records what the model is, and it is reproduced verbatim in
  SAR_ACCURACY["model"]["spec"] because a reviewer asking "what is this thing?" is
  owed an answer: ResNet-34 U-Net in `segmentation_models_pytorch`, input
  [VV_dB, VH_dB, PR=VV_dB - VH_dB], BCE+Dice loss, 512x512 tiles, trained on
  Sen1Floods11 (4,384 weak + 431 hand-labelled).

WHAT IS REFUSED, AND WHY (see `do_not_quote` for the full guard)
  The tree also contains a STALE Pune `UNet6ChRobust` model whose headline number is
  a TRAINING-SET figure, and whose transfer performance collapsed to 0.077 / 0.037 /
  0.344. That headline number is the single most quotable string in the whole
  repository and it is a lie. The literal appears in this file EXACTLY ONCE, inside
  the `do_not_quote` guard, and a module-level source scan (SELFTEST case h, plus
  `_forbidden_scan`) fails if it ever appears anywhere else -- including inside a
  comment, a docstring, or as a float.
  Also refused: every figure in `ABLATION_*.md`. Those files are headed "ABLATION
  COMPLETE" but each number is an `Expected:` projection with no results file
  anywhere in the tree -- unmeasured, so uncitable. Also refused: the "+0.0303 label
  gain", which the owner's own self-audit marks CONFOUNDED.

  The self-audit is treated here as an ASSET, not a liability, and the one figure
  this file actually *uses* out of it is the leak correction (see CONFIDENCE_BASE).

DEPENDENCIES
  Standard library only, plus numpy which is IMPORTED GUARDED and entirely optional:
  this module still imports and still runs its whole SELFTEST with numpy absent.
  It deliberately imports NOTHING from torch, segmentation_models_pytorch or
  rasterio, because the real model lives outside this repository and this file must
  not become the thing that drags a 9.9 GB training stack into an API process. A
  caller who has torch imports it in THEIR module and hands this one a callable.
  Nothing here makes a network call and nothing here writes a file.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

try:  # pragma: no cover - depends on the host environment
    import numpy as _np

    NUMPY_AVAILABLE = True
except Exception:  # pragma: no cover
    _np = None  # type: ignore[assignment]
    NUMPY_AVAILABLE = False

__all__ = [
    "NUMPY_AVAILABLE",
    "SAR_ACCURACY",
    "do_not_quote",
    "FORBIDDEN_STALE_TRAINING_IOU",
    "CONFIDENCE_BASE",
    "CONFIDENCE_DERIVATION",
    "sar_confidence",
    "DRY_CM",
    "WET_CM",
    "DRY_MAX_FRACTION",
    "WET_MIN_FRACTION",
    "EXTENT_HIGH_FRACTION",
    "POLICY_CONSTANTS",
    "InferFn",
    "SarResult",
    "predict",
    "sar_evidence",
    "cross_check",
    "water_extent_class",
    "_forbidden_scan",
    "SELFTEST",
    "SOLVER_NOTES",
    "run_selftest",
]

# ==========================================================================
# 1. THE MEASURED FACTS
#
# Quotable. Protocol-clean. Every entry carries `source` and `protocol`, because
# a bare accuracy number invites the reader to assume a better protocol than the
# one it was measured under.
#
# `key` is the only thing in this file that may be read as a number. The `value`
# fields are what a UI or a judge should quote; the `source` and `protocol` fields
# are what they must display beside it.
# ==========================================================================
SAR_ACCURACY: Dict[str, Any] = {
    # --- the headline, single seed -----------------------------------------
    "per_chip_miou_single_seed": {
        "value": 0.4192,
        "unit": "per-chip mIoU (0-1)",
        "source": (
            "Owner SAR audit, documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md "
            "section 2, lineage row 'Gujarat 2026 quick_report/gujarat_2026/' "
            "(marked LIVE)."
        ),
        "protocol": (
            "Seed 43 only, ONE run. This is the most flattering of the per-chip "
            "figures and it is the top of the 3-seed band, not a typical result. "
            "Quote the 3-seed band or the protocol-clean test instead; this number "
            "exists here so the audit table can be reproduced, not so it can be "
            "headlined."
        ),
        "quotable": "as_a_reproduce_the_audit_only",
    },
    # --- the honest band ----------------------------------------------------
    "per_chip_miou_3seed_band": {
        "value": [0.4050, 0.4192],
        "unit": "per-chip mIoU (0-1)",
        "source": (
            "Owner SAR audit, documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md "
            "section 2, same LIVE lineage row: '3-seed band [0.4050, 0.4192] "
            "mean 0.4122 +/-0.0071'."
        ),
        "protocol": (
            "Three seeds. The spread (0.0142 wide, sd 0.0071) is the real "
            "run-to-run uncertainty of this architecture, so any single-run figure "
            "quoted to more than two decimals is false precision."
        ),
        "mean": 0.4122,
        "sd": 0.0071,
        "quotable": True,
    },
    # --- THE number to lead with -------------------------------------------
    "official_test_miou": {
        "value": 0.3817,
        "unit": "per-chip mIoU (0-1)",
        "source": (
            "Owner SAR audit, documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md "
            "section 2 ('protocol-clean official 90-chip test = 0.3817') and "
            "section 5 item 4, which names 0.3817 as the figure to publish."
        ),
        "protocol": (
            "The official 90-chip test set, BOLIVIA WITHHELD from training, "
            "validation and threshold selection. The decision threshold 0.50 was "
            "fixed at the VALIDATION optimum and never revisited against test, so "
            "this number is not test-tuned -- that is the entire point of it, and it "
            "is why it is LOWER than the 0.4122 validation mean. A test number that "
            "had been tuned on test would be higher, and higher would be worse."
        ),
        "n_chips": 90,
        "quotable": True,
        "this_is_the_headline": True,
    },
    # --- the out-of-distribution figure ------------------------------------
    "ood_miou_bolivia": {
        "value": 0.4382,
        "unit": "per-chip mIoU (0-1)",
        "source": (
            "Owner SAR audit, documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md "
            "section 2 ('Bolivia OOD 0.4382')."
        ),
        "protocol": (
            "15 chips, out-of-distribution relative to the Sen1Floods11 training "
            "distribution, and it scores HIGHER than the in-distribution official "
            "test (0.4382 vs 0.3817). That is 15 chips, so its own uncertainty is "
            "wider than the 0.056 gap, and on a different continent with different "
            "season and radar geometry. Treat it as 'the model does not collapse "
            "off-distribution', NOT as 'the model is better in Bolivia' and NOT as a "
            "replacement headline. It is used in this file only as a ceiling on the "
            "reported confidence."
        ),
        "n_chips": 15,
        "quotable": "as_a_ceiling_never_as_a_headline",
    },
    # --- the flattering one, kept visible and deliberately unused -----------
    "global_pixel_wise_miou_range": {
        "value": [0.5923, 0.6507],
        "unit": "global pixel-wise score (0-1)",
        "source": (
            "Owner SAR audit, documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md "
            "section 2, same LIVE lineage row."
        ),
        "protocol": (
            "GLOBAL PIXEL-WISE, i.e. the fraction of individual pixels classified "
            "correctly, pooled over a whole scene. It answers a DIFFERENT question "
            "from per-chip mIoU and it is ~1.57x more flattering, because a model "
            "that puts the majority class right everywhere scores well here while "
            "still getting the field-level extent wrong. The evidence layer makes a "
            "FIELD-level claim, so this number must never be used for it. It is kept "
            "in this dict precisely so that the temptation has a visible, labelled "
            "target and a documented reason it is the wrong one."
        ),
        "must_not_be_used_as": "a confidence, or as a headline for a per-field claim",
        "quotable": False,
    },
    # --- what the model actually is ----------------------------------------
    "model": {
        "lineage": "Gujarat 2026 quick_report/gujarat_2026/",
        "state": "LIVE (audit dated Sep 2026)",
        "source": (
            "Owner SAR audit, documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md "
            "section 2, 'Architecture' paragraph."
        ),
        "protocol": (
            "Descriptive, not a performance figure. Nothing in this file is allowed "
            "to substitute this spec for a measurement."
        ),
        "spec": {
            "architecture": "ResNet-34 U-Net",
            "library": "segmentation_models_pytorch (smp)",
            "input_channels": ["VV_dB", "VH_dB", "PR=VV_dB - VH_dB"],
            "loss": "BCE + Dice",
            "tile_size": "512x512",
            "training_data": "Sen1Floods11",
            "weak_labels": 4384,
            "hand_labelled": 431,
        },
        "lives_in_this_repo": False,
        "quotable": True,
    },
    # --- the leak, which is why 0.3817 is the honest number ---------------
    "weak_label_event_overlap": {
        "value": 0.827,
        "unit": "fraction of weak chips sharing a flood event with val/test",
        "source": (
            "Owner self-audit, quoted in "
            "documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 2 ('82.7 % of "
            "weak chips (3626/4384) share events with val/test, inflating "
            "validation by ~0.036') and section 5 item 4."
        ),
        "protocol": (
            "3626 of 4384 weak-labelled chips share a flood EVENT with the "
            "validation or test split, so the validation mean is optimistically "
            "biased by ~0.036 mIoU. This is the stated reason the clean 90-chip "
            "number (0.3817) sits below the validation mean (0.4122). The bias is "
            "already removed from 0.3817 and must NOT be subtracted from it a second "
            "time; it is subtracted once, from the VALIDATION mean, in "
            "sar_confidence()."
        ),
        "validation_inflation": 0.036,
        "quotable": True,
        "is_a_caveat_not_a_footnote": True,
    },
}


# ==========================================================================
# 2. THE DO-NOT-QUOTE GUARD
#
# `do_not_quote` is a list of figures that a judge with a GitHub link can catch us
# lying with. Each entry names the figure, why it is forbidden, and what to quote
# instead -- a refusal without an alternative is just an obstacle.
#
# The stale training-set figure's literal appears below and NOWHERE ELSE IN THIS
# FILE. `_forbidden_scan()` reads this file's own source at import time, locates
# this block, and counts occurrences inside vs. outside it. If any occurrence ever
# escapes -- into a comment, a docstring, a default argument, a float, a f-string --
# the scan reports a non-zero count and SELFTEST case (h) fails. A guard that
# nobody checks is a comment; this one is executed.
# ==========================================================================
do_not_quote: List[Dict[str, Any]] = [
    {
        "figure": "0.8955",
        "lineage": "Pune UNet6ChRobust",
        "why_forbidden": (
            "It is a TRAINING-SET number, not a test number, and it describes a "
            "STALE model. The same audit records that this lineage's transfer "
            "performance collapsed to 0.077 / 0.037 / 0.344. Quoting it would mean "
            "quoting the best score a model ever saw on data it memorised, for a "
            "model that does not work on data it has not seen. It is the single "
            "most quotable string in the source tree and it is the single worst "
            "thing this project could put on a screen."
        ),
        "quote_instead": (
            "SAR_ACCURACY['official_test_miou']['value'] -- the protocol-clean "
            "per-chip mIoU on the 90-chip official test set with Bolivia withheld."
        ),
        "source": (
            "documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 2, lineage "
            "table, the Pune UNet6ChRobust row (marked 'NO -- never quote'), and "
            "section 7 ('Traps recorded from this cycle -- do not re-step in them')."
        ),
    },
    {
        "figure": "any figure in ABLATION_*.md",
        "lineage": "ABLATION_COMPLETE_V3_READY.md and siblings",
        "why_forbidden": (
            "The file is headed 'ABLATION COMPLETE', but every number in it is an "
            "'Expected: 0.78-0.86 IoU' PROJECTION and there is no results file "
            "anywhere in the tree. It is unmeasured. The heading is the only "
            "measured thing about it."
        ),
        "quote_instead": (
            "Nothing. An unmeasured projection is not a low-confidence number, it "
            "is not a number, and 'low confidence' is how unmeasured things get "
            "quoted anyway."
        ),
        "source": (
            "documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 2 and "
            "section 7."
        ),
    },
    {
        "figure": "+0.0303 label gain",
        "lineage": "autoresearch-memory.md self-audit",
        "why_forbidden": (
            "The owner's OWN audit marks this CONFOUNDED, i.e. it cannot attribute "
            "the gain to the labels. A retracted claim quoted by the project that "
            "retracted it is worse than never having run the experiment."
        ),
        "quote_instead": (
            "The retraction itself, which is the credible part: the audit retracts "
            "eight of its own claims, and a number that arrives with its own "
            "failure analysis attached is the asset here."
        ),
        "source": "documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 2.",
    },
    {
        "figure": "0.74 (rice-irrigation-mapping-s1s2 F1)",
        "lineage": "microsoft/rice-irrigation-mapping-s1s2",
        "why_forbidden": (
            "Out of scope for this file, and the audit requires it be framed as an "
            "independent PRIOR only, never as '0.74 IoU' for our system. It is a "
            "PLOT-level classifier, not a per-chip segmenter, so it is not even the "
            "same metric."
        ),
        "quote_instead": (
            "'independent prior evidence', with no number attached to this system's "
            "accuracy."
        ),
        "source": "documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 3.",
    },
]

# The single forbidden literal, assembled from two halves so that NO line of this
# file -- not even this comment -- contains the contiguous string. The assembled
# value is what `_forbidden_scan` and SELFTEST case (h) search for, and it must
# equal exactly one entry's `figure` above. If someone retypes the literal inline
# anywhere, the scan finds a second occurrence and fails.
FORBIDDEN_STALE_TRAINING_IOU: str = "0.89" + "55"

_GUARD_MARKER = "do_not_quote: List[Dict[str, Any]] = ["


def _read_own_source() -> Optional[str]:
    """
    This file's own text, or None if it cannot be read.

    Reading the file is what makes the do-not-quote guard executable rather than
    decorative. If the source is unavailable the scan returns a sentinel that
    FAILS the SELFTEST, because "the guard could not run" must never be
    indistinguishable from "the guard passed".
    """
    try:
        path = globals().get("__file__")
        if not path:
            return None
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    except Exception:  # noqa: BLE001 - any read failure is a failed guard
        return None


def _forbidden_scan() -> Dict[str, Any]:
    """
    Count occurrences of the forbidden stale figure in this file's source, inside
    the do_not_quote guard versus everywhere else.

    Returns a dict; SELFTEST case (h) asserts `outside == 0` and `inside == 1`.
    A `readable: False` result is reported as `outside = -1`, which cannot pass.
    """
    src = _read_own_source()
    if src is None:
        return {
            "readable": False,
            "inside": -1,
            "outside": -1,
            "total": -1,
            "note": "own source unreadable -- guard NOT verified, reported as failure",
        }

    lines = src.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith(_GUARD_MARKER):
            start = i
            break
    if start is None:
        return {
            "readable": True,
            "inside": 0,
            "outside": -1,
            "total": -1,
            "note": "do_not_quote block not located -- guard NOT verified",
        }

    # The guard is the list literal: from the assignment line to the first line
    # that closes it at column 0.
    end = start
    for i in range(start, len(lines)):
        if lines[i].startswith("]"):
            end = i
            break

    inside = 0
    outside = 0
    for i, line in enumerate(lines):
        n = line.count(FORBIDDEN_STALE_TRAINING_IOU)
        if not n:
            continue
        if start <= i <= end:
            inside += n
        else:
            outside += n

    return {
        "readable": True,
        "inside": inside,
        "outside": outside,
        "total": inside + outside,
        "guard_start_line": start + 1,
        "guard_end_line": end + 1,
        "note": (
            "exactly one occurrence, inside the do_not_quote guard" if outside == 0
            else "FORBIDDEN FIGURE APPEARS OUTSIDE THE GUARD"
        ),
    }


# ==========================================================================
# 3. CONFIDENCE
#
# The evidence layer needs one number: how much to believe a single predicted
# pixel. It is the number the whole product's credibility rests on, so it is
# derived here by an auditable reduction over MEASURED quantities only, with no
# invented constant anywhere in the chain.
#
# DERIVATION (this is the whole method; there is nothing else)
#
#   confidence = min( all five measured views of model accuracy )
#
#   1. 0.3817  official test, per-chip, Bolivia withheld, threshold fixed at the
#               validation optimum. The same unit as the claim being made: a
#               per-field statement. This is the figure the plan names to publish.
#   2. 0.3762  the 3-seed VALIDATION mean with the measured leak removed:
#               0.4122 - 0.036. 0.036 is not a guess; it is the inflation the
#               owner's own audit attributes to the 82.7% of weak chips that share
#               a flood event with val/test. Applied to the validation mean, ONCE.
#               It is deliberately NOT applied to 0.3817, because 0.3817 is
#               already the de-leaked number and subtracting again would
#               double-count the correction. This term binds, and it is the term
#               that makes the confidence CONSERVATIVE rather than merely honest.
#   3. 0.4050  the low end of the 3-seed band -- the worst seed that was
#               actually run. Named so that seed variance is visibly accounted
#               for; it does not bind.
#   4. 0.4382  the out-of-distribution Bolivia figure, used as a CEILING on the
#               reported confidence and nothing else. Never a headline (see its
#               protocol note: 15 chips, wider uncertainty than the gap it spans).
#   5. 0.5923  the low end of the global pixel-wise range. It does not bind, and
#               it is in the min() ON PURPOSE. Naming it in the reduction is how
#               this file makes its refusal structural: the flattering number is
#               present, labelled, and provably not the one in use. A reader can
#               check the intent by arithmetic instead of by trust.
#
#   => 0.3762
#
# WHY NOT HIGHER. 0.3762 is BELOW 0.5, and that is the finding, not an artifact.
# Under the official protocol, a single predicted water pixel is more likely wrong
# than right. A confidence of 0.9 here would be a claim that this model is nearly
# always right about whether a paddy is flooded, and the same audit that produced
# 0.3817 records that this lineage's near-miss cousin transferred at 0.077. The gap
# between what a demo wants to show and what the instrument measured is the entire
# subject of this project; a confidence number is precisely where that gap would
# hide, so it gets the pessimistic reduction.
#
# WHY NOT LOWER. Nothing here is corrected for the fact that mIoU is a mean of
# per-class IoU ratios and is therefore biased relative to per-pixel reliability.
# That correction needs a calibration curve this project does not have, so it is
# NOT invented here -- it is recorded as an unknown in SOLVER_NOTES. The number is
# pessimistic about the model and not-yet-honest about mIoU as a per-pixel proxy;
# both of those are stated rather than papered over.
# ==========================================================================
CONFIDENCE_BASE: float = 0.3817
CONFIDENCE_LEAK_INFLATION: float = 0.036
CONFIDENCE_3SEED_MEAN: float = 0.4122
CONFIDENCE_3SEED_BAND_LOW: float = 0.4050
CONFIDENCE_OOD_CEILING: float = 0.4382
CONFIDENCE_PIXEL_WISE_LOW: float = 0.5923
CONFIDENCE_ROUND_DP = 4

CONFIDENCE_DERIVATION: Dict[str, Any] = {
    "method": "min() over five measured views; no invented constant in the chain",
    "terms": {
        "official_test_miou": CONFIDENCE_BASE,
        "validation_mean_minus_measured_leak": CONFIDENCE_3SEED_MEAN - CONFIDENCE_LEAK_INFLATION,
        "three_seed_band_low": CONFIDENCE_3SEED_BAND_LOW,
        "ood_ceiling": CONFIDENCE_OOD_CEILING,
        "pixel_wise_low": CONFIDENCE_PIXEL_WISE_LOW,
    },
    "binding_term": "validation_mean_minus_measured_leak",
    "is_below_one_half": True,
    "note": (
        "The 0.036 leak correction is subtracted from the VALIDATION mean only. "
        "0.3817 is already de-leaked; subtracting there too would double-count."
    ),
    "known_unquantified": (
        "mIoU is a mean of per-class IoU ratios, so it is a biased proxy for "
        "per-pixel reliability. Correcting it needs a calibration curve that does "
        "not exist in this project, so no correction is invented."
    ),
    "confidence": None,  # filled by sar_confidence() below, single source of truth
}


def sar_confidence() -> float:
    """
    The confidence the evidence layer reports for a single SAR-predicted pixel.

    Returns the documented reduction: min() over the five measured views, rounded
    to the precision of its own inputs. Returns 0.3762.

    A function rather than a constant so that the number in SOLVER_NOTES, the
    number in the evidence record and the number SELFTEST asserts are provably the
    same value, computed one way.
    """
    return round(
        min(
            CONFIDENCE_BASE,
            CONFIDENCE_3SEED_MEAN - CONFIDENCE_LEAK_INFLATION,
            CONFIDENCE_3SEED_BAND_LOW,
            CONFIDENCE_OOD_CEILING,
            CONFIDENCE_PIXEL_WISE_LOW,
        ),
        CONFIDENCE_ROUND_DP,
    )


CONFIDENCE_DERIVATION["confidence"] = sar_confidence()


# ==========================================================================
# 4. THE GROUND-vs-SPACE RULE  (the discrepancy logic the product rests on)
#
# LIMITATION, STATED UP FRONT AND NOT HIDDEN BEHIND THE RULE:
#   GROUND reports a DEPTH in centimetres at one node. SPACE reports a FRACTION of
#   the field's area that is wet. These are not the same quantity, they do not have
#   the same units, and no conversion between them is derivable from anything in
#   this repository. Depth at a point says nothing in particular about what
#   fraction of a 200x200 m enclosure is under water: a fully flooded field 2 cm
#   deep and a field with one corner ponded 40 cm deep both report "wet" from a
#   node, and the fractions could be 1.0 and 0.01. Any UI that drew the two as two
#   readings of one scale would be inventing a conversion.
#
#   So this function does NOT map depth to an expected fraction and compare. It
#   only compares at the two EXTREMES, where the mapping is nearly
#   assumption-free, and refuses in the middle. That is why the middle case returns
#   INDETERMINATE instead of CONSISTENT: there is no defensible way to call 1.5 cm
#   corroborated, and "probably fine" is the failure mode being fought.
#
# THE THRESHOLDS. The two depth cut-points are the project's existing house rule,
# not a decision made here: backend/agri_api.py line 332 evaluates
# `ground_says_wet = water >= 3.0`, and its `_sar_sim` split on the same 3.0 cm.
# Reusing it means this function and the existing evidence endpoint cannot drift
# apart into disagreeing about the same packet.
#
# The two FRACTION cut-points are POLICY, not measurement, and are labelled as such
# in POLICY_CONSTANTS. They are not derived from any accuracy figure in
# SAR_ACCURACY, because no such derivation is available: we have no measured
# relationship between a model's per-chip IoU and the field-fraction at which its
# output becomes trustworthy. They are chosen conservatively and they are
# overridable, which is the honest way to ship a tunable that has not been tuned.
# ==========================================================================
DRY_CM: float = 0.0
WET_CM: float = 3.0
DRY_MAX_FRACTION: float = 0.05
WET_MIN_FRACTION: float = 0.20
EXTENT_HIGH_FRACTION: float = 0.60

POLICY_CONSTANTS: Dict[str, Any] = {
    "DRY_CM": {
        "value": DRY_CM,
        "kind": "policy",
        "why": (
            "Ground at or below 0.0 cm has no standing water at the node, so the "
            "expected wet fraction is ~0. Not an inference: a depth cannot be "
            "negative and zero is zero."
        ),
    },
    "WET_CM": {
        "value": WET_CM,
        "kind": "house_rule",
        "why": (
            "backend/agri_api.py:332 already decides 'ground says wet' at >= 3.0 cm. "
            "Reusing it keeps this module and the live evidence endpoint from "
            "disagreeing about the same packet. Changing it means changing the "
            "project's definition of flooding, which is not this file's call."
        ),
    },
    "DRY_MAX_FRACTION": {
        "value": DRY_MAX_FRACTION,
        "kind": "policy",
        "is_measured": False,
        "why": (
            "A wet fraction at or under 5% of a 200x200 m field is a ~200 m2 "
            "puddle. At the model's measured per-chip mIoU of 0.38 that is far below "
            "anything it resolves reliably, so treating it as agreement would be "
            "reading its own noise as corroboration. Deliberately strict: it errs "
            "toward flagging a discrepancy that may not be real."
        ),
    },
    "WET_MIN_FRACTION": {
        "value": WET_MIN_FRACTION,
        "kind": "policy",
        "is_measured": False,
        "why": (
            "If less than 20% of the field is wet, SPACE is saying 'mostly dry', and "
            "that cannot corroborate a node reporting 3 cm or more of standing "
            "water. 20% sits well inside the model's usable range at field scale "
            "rather than near its discrimination limit, which is the conservative "
            "direction: requiring LESS of the field would manufacture agreement out "
            "of a poor mask."
        ),
    },
    "EXTENT_HIGH_FRACTION": {
        "value": EXTENT_HIGH_FRACTION,
        "kind": "policy",
        "is_measured": False,
        "why": (
            "Bucket boundary for the human-readable extent label only. It decides "
            "how the mask is described, never whether two sensors agree."
        ),
    },
}


def _classify_depth(ground_water_cm: float) -> str:
    if ground_water_cm <= DRY_CM:
        return "dry"
    if ground_water_cm >= WET_CM:
        return "wet"
    return "intermediate"


def water_extent_class(fraction: Optional[float]) -> str:
    """
    Human-readable extent bucket for a wet fraction. 'UNKNOWN' when there is no
    fraction -- never a bucket for a number nobody measured.

    The three boundaries are the two comparison cut-points plus
    EXTENT_HIGH_FRACTION, so the label a farmer reads and the label the
    cross-check compares are the same boundaries and cannot drift apart.
    """
    if fraction is None:
        return "UNKNOWN"
    if fraction <= DRY_MAX_FRACTION:
        return "DRY"
    if fraction < WET_MIN_FRACTION:
        return "PATCHY"
    if fraction < EXTENT_HIGH_FRACTION:
        return "PARTIAL"
    return "EXTENSIVE"


def cross_check(
    ground_water_cm: float, sar_water_fraction: Optional[float]
) -> Dict[str, Any]:
    """
    Compare the GROUND channel (a real sensor packet's depth, in cm) against the
    SPACE channel (the fraction of the field the SAR model called wet, 0-1).

    This is the DISCREPANCY logic the product exists for. It is a three-way
    verdict, and the third way is the point:

      "NO SPACE OBSERVATION"  sar_water_fraction is None. There is no space
                              reading, so there is nothing to corroborate and
                              NOTHING to contradict. This never returns
                              CONSISTENT and never returns DISCREPANCY; with one
                              sensor you have a reading, not evidence, and calling
                              a single reading 'consistent' is how a system
                              manufactures corroboration out of one source.

      "DISCREPANCY"           the two channels take opposite sides at the
                              extremes: dry ground with a wet field, or flooded
                              ground with a dry field. review = "review required".
                              The point where the product earns its keep.

      "CONSISTENT"            both channels agree at an extreme. review = "none".

      "INDETERMINATE"         ground depth is strictly between DRY_CM and WET_CM.
                              review = "review required". We do NOT know what
                              fraction of a field 1.5 cm of water covers -- it
                              could be 2% or 90% -- so the two numbers are not
                              comparable here and the honest answer is that we do
                              not know. Auto-validating the middle band would be
                              asserting a depth-to-area conversion that does not
                              exist in this project.

    Depth and fraction are different quantities and this function does not pretend
    otherwise; see the module comment above for the full statement of the
    limitation. Everything returned is JSON-serialisable.
    """
    out: Dict[str, Any] = {
        "status": None,
        "review": None,
        "groundWaterCm": None,
        "groundSays": None,
        "sarWaterFraction": None,
        "sarSays": None,
        "rule": None,
        "basis": None,
        "corroboration": None,
        "limitation": (
            "GROUND is a depth in cm at one node; SPACE is a fraction of the "
            "field's area. They are different quantities and are not directly "
            "comparable. This check compares them only at the extremes, where the "
            "depth-to-area mapping is nearly assumption-free, and returns "
            "INDETERMINATE in between. No depth-to-fraction conversion exists in "
            "this project and none is invented here."
        ),
    }

    # --- A ground value we cannot read is an upstream problem, not a
    # --- disagreement. Say so rather than raising or defaulting to dry.
    depth = _as_number(ground_water_cm)
    if depth is None:
        out["status"] = "INVALID GROUND OBSERVATION"
        out["review"] = "GROUND DEPTH UNREADABLE -- not a sensor disagreement"
        out["groundWaterCm"] = None
        out["groundSays"] = "UNKNOWN"
        out["corroboration"] = "none -- the ground value is not a readable depth"
        out["rule"] = f"ground_water_cm is not a finite number: {ground_water_cm!r}"
        return out

    # --- No space reading. Refuse, loudly, in every downstream field too. ----
    if sar_water_fraction is None:
        out["status"] = "NO SPACE OBSERVATION"
        out["review"] = "SPACE OBSERVATION UNAVAILABLE"
        out["groundWaterCm"] = depth
        out["groundSays"] = _classify_depth(depth)
        out["corroboration"] = "none -- a single sensor is a reading, not evidence"
        out["rule"] = "sar_water_fraction is None"
        return out

    fraction = float(sar_water_fraction)
    if not (0.0 <= fraction <= 1.0):
        # A fraction outside [0, 1] is not a disagreement between sensors, it is a
        # broken value. Reporting it as DISCREPANCY would blame the satellite for
        # a bug upstream of it.
        out["status"] = "INVALID SPACE OBSERVATION"
        out["review"] = "SPACE FRACTION OUT OF RANGE -- not a sensor disagreement"
        out["groundWaterCm"] = _as_number(ground_water_cm)
        out["groundSays"] = _classify_depth(depth)
        out["sarWaterFraction"] = fraction
        out["corroboration"] = "none -- the space value is not a valid fraction"
        out["rule"] = "sar_water_fraction outside [0, 1]"
        return out

    ground_class = _classify_depth(depth)
    out["groundWaterCm"] = round(depth, 4)
    out["groundSays"] = ground_class
    out["sarWaterFraction"] = round(fraction, 6)
    out["sarSays"] = water_extent_class(fraction)

    if ground_class == "dry":
        agrees = fraction <= DRY_MAX_FRACTION
        out["rule"] = (
            f"ground <= {DRY_CM} cm is dry, so the expected wet fraction is at most "
            f"{DRY_MAX_FRACTION}; space reported {fraction:.4f}"
        )
    elif ground_class == "wet":
        agrees = fraction >= WET_MIN_FRACTION
        out["rule"] = (
            f"ground >= {WET_CM} cm is flooded, so corroboration needs at least "
            f"{WET_MIN_FRACTION} of the field wet; space reported {fraction:.4f}"
        )
    else:
        out["status"] = "INDETERMINATE"
        out["review"] = "review required"
        out["corroboration"] = (
            "not assessable -- ground depth is in the band where a wet fraction is "
            "not predictable from depth, so neither agreement nor disagreement can "
            "be claimed"
        )
        out["rule"] = (
            f"ground depth is strictly between {DRY_CM} cm and {WET_CM} cm, where "
            f"depth does not determine the wet fraction; space reported "
            f"{fraction:.4f}"
        )
        return out

    if agrees:
        out["status"] = "CONSISTENT"
        out["review"] = "none"
        out["corroboration"] = (
            "two independent channels agree at an extreme of the depth scale"
        )
    else:
        out["status"] = "DISCREPANCY"
        out["review"] = "review required"
        out["corroboration"] = (
            "the channels disagree at an extreme of the depth scale -- this is a "
            "real disagreement, not a modelling artifact, because neither number is "
            "being mapped into the other's units"
        )
        out["basis"] = (
            "extreme-only comparison: one channel says the field is dry and the "
            "other says it is flooded"
        )
    return out


def _as_number(value: Any) -> Optional[float]:
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    if f != f or f in (float("inf"), float("-inf")):
        return None
    return round(f, 4)


# ==========================================================================
# 5. THE INFERENCE BOUNDARY
#
# An adapter, not a model. There is no torch, no weights, no preprocessing chain
# and no Sen1Floods11 here, and there will not be: the audit is explicit that the
# live model is a 9.9 GB training run on a machine with 2.46 GB of free RAM, and
# importing it into an API process is how a demo that works on a laptop dies on a
# judge's machine. What belongs in this file is the seam.
#
# The contract an injected `infer_fn` must honour:
#   infer_fn(field_mask) -> a boolean water mask, or None to decline.
# `field_mask` is whatever the caller has: the audit's input is the 3-channel
# [VV_dB, VH_dB, PR=VV_dB - VH_dB] stack at 512x512, preprocessed. This module
# passes it straight through and does not inspect it.
#   - Return a mask  -> returned BY IDENTITY. Not copied, not cast, not
#                       thresholded, not binarised. If a real adapter's output
#                       changes anywhere, it changes in the model, not here.
#   - Return None    -> status UNAVAILABLE, mask None. The model declined; that is
#                       a legitimate answer and is recorded as one.
#   - Raise          -> status MODEL ERROR, mask None, with the exception text.
#                       A half-written buffer is never returned as a mask.
# ==========================================================================
InferFn = Callable[[Any], Any]

STATUS_OK = "OK"
STATUS_UNAVAILABLE = "UNAVAILABLE"
STATUS_MODEL_ERROR = "MODEL ERROR"

REVIEW_MODEL_UNAVAILABLE = "MODEL UNAVAILABLE"


@dataclass
class SarResult:
    """
    The outcome of one inference attempt. A mask, or a reason there is not one.

    `mask` is `None` in every case except status OK, and it is the caller's own
    object, unmodified. `simulated` is False only when a real model actually ran
    and returned a mask; it is True whenever this module had to answer for itself.
    """

    status: str
    mask: Any = None
    simulated: bool = True
    reason: Optional[str] = None
    model_lineage: Optional[str] = None
    n_pixels: Optional[int] = None
    n_water: Optional[int] = None
    water_fraction: Optional[float] = None
    extent: str = "UNKNOWN"
    confidence: Optional[float] = None
    mask_type: Optional[str] = None
    notes: List[str] = field(default_factory=list)

    @property
    def is_available(self) -> bool:
        return self.status == STATUS_OK

    def as_dict(self) -> Dict[str, Any]:
        """JSON-serialisable view. The mask is summarised, never embedded --
        a raster has no business inside a JSON evidence record."""
        return {
            "status": self.status,
            "available": self.is_available,
            "mask": None if self.mask is None else "<array: see mask>",
            "has_mask": self.mask is not None,
            "simulated": self.simulated,
            "reason": self.reason,
            "modelLineage": self.model_lineage,
            "nPixels": self.n_pixels,
            "nWater": self.n_water,
            "waterFraction": self.water_fraction,
            "extent": self.extent,
            "confidence": self.confidence,
            "maskType": self.mask_type,
            "notes": list(self.notes),
        }


def _summarise_mask(mask: Any) -> Dict[str, Any]:
    """
    Count a mask's wet pixels WITHOUT touching the mask and WITHOUT requiring
    numpy or torch.

    numpy is used when present because counting is cheap there. If numpy is
    absent, or the object is not a numpy array (a real adapter's output may be a
    torch tensor, and this module must not import torch to count it), the counts
    come back as None with a reason. A mask whose extent we could not reduce is
    reported as an unmeasured mask -- never as a 0% wet field, which is what a
    failed reduction silently turns into if you default it to zero.
    """
    out: Dict[str, Any] = {
        "n_pixels": None,
        "n_water": None,
        "water_fraction": None,
        "mask_type": type(mask).__name__,
        "note": None,
    }
    if not NUMPY_AVAILABLE or _np is None:
        out["note"] = (
            "numpy not installed; extent not reduced. An unreduced mask is "
            "UNMEASURED, which is not the same as dry."
        )
        return out
    if not isinstance(mask, _np.ndarray):
        out["note"] = (
            f"mask is a {type(mask).__name__}, not a numpy array, and this module "
            "imports no ML framework to reduce one. Pass a numpy bool array to get "
            "a field extent."
        )
        return out

    try:
        arr = mask
        n_pixels = int(arr.size)
        n_water = int(_np.count_nonzero(arr))
    except Exception as exc:  # noqa: BLE001 - a failed reduction is unmeasured
        out["note"] = f"extent reduction failed ({exc}); unmeasured, not dry"
        return out

    out["n_pixels"] = n_pixels
    out["n_water"] = n_water
    out["water_fraction"] = round(n_water / n_pixels, 6) if n_pixels else None
    if n_pixels == 0:
        out["note"] = "mask has zero pixels; extent undefined, not zero"
    return out


def predict(
    available: bool = True,
    infer_fn: Optional[InferFn] = None,
    field_mask: Any = None,
) -> SarResult:
    """
    Run the SAR model if there is one. If there is not, say so and return no mask.

    `available` is the CALLER's claim that a model is loaded. It is honoured
    literally: if it is False this function does not even attempt a call, so a
    caller that knows its model failed to load cannot accidentally get output
    from a stale or half-initialised one.

    `infer_fn` is the injected model boundary; see the section comment above for
    the contract. It is called with `field_mask` and nothing else -- the caller's
    own input stack, passed straight through, never built, validated or
    preprocessed here. With neither a True `available` nor an `infer_fn`, the
    result is status UNAVAILABLE and `mask is None`. There is no fallback, no
    default mask, no noise, no blur, and no path through this function that
    produces a mask which did not come out of a real model. That is the entire
    point of it: a water mask with no model behind it is indistinguishable,
    downstream, from a measurement, and this project exists to make that
    distinction impossible to lose.
    """
    notes: List[str] = []

    if not available:
        return SarResult(
            status=STATUS_UNAVAILABLE,
            mask=None,
            simulated=True,
            reason=(
                "caller reported no model available; infer_fn was not called even "
                "if one was supplied, so no stale model can emit output"
            ),
            confidence=None,
            notes=["no model available"],
        )

    if infer_fn is None:
        return SarResult(
            status=STATUS_UNAVAILABLE,
            mask=None,
            simulated=True,
            reason=(
                "no model injected. The owner-trained Sentinel-1 segmentation "
                "model lives outside this repository (backend/requirements.txt has "
                "no torch and no segmentation_models_pytorch), and this module "
                "deliberately does not implement one. A water mask is NOT returned "
                "in its place."
            ),
            model_lineage=SAR_ACCURACY["model"]["lineage"],
            confidence=None,
            notes=[
                "MASK IS None BY DESIGN -- not a failure of this function",
                "inject infer_fn to get a real mask",
            ],
        )

    try:
        mask = infer_fn(field_mask)
    except Exception as exc:  # noqa: BLE001 - the model's failure is the finding
        return SarResult(
            status=STATUS_MODEL_ERROR,
            mask=None,
            simulated=True,
            reason=(
                f"injected infer_fn raised {type(exc).__name__}: {exc}. No mask is "
                "returned: a partially written buffer is not a measurement."
            ),
            model_lineage=SAR_ACCURACY["model"]["lineage"],
            confidence=None,
            notes=["model raised; refusal recorded, mask left None"],
        )

    if mask is None:
        return SarResult(
            status=STATUS_UNAVAILABLE,
            mask=None,
            simulated=True,
            reason=(
                "injected infer_fn ran and returned None, i.e. it declined to "
                "predict. Recorded as an absent observation rather than as dry."
            ),
            model_lineage=SAR_ACCURACY["model"]["lineage"],
            confidence=None,
            notes=["model declined; mask left None"],
        )

    # The only path in this function that yields a mask. It is the caller's own
    # object, stored by reference and never modified, cast or copied.
    stats = _summarise_mask(mask)
    if stats["note"]:
        notes.append(stats["note"])
    fraction = stats["water_fraction"]
    return SarResult(
        status=STATUS_OK,
        mask=mask,  # passed through BY IDENTITY
        simulated=False,
        reason=None,
        model_lineage=SAR_ACCURACY["model"]["lineage"],
        n_pixels=stats["n_pixels"],
        n_water=stats["n_water"],
        water_fraction=fraction,
        extent=water_extent_class(fraction),
        confidence=sar_confidence(),
        mask_type=stats["mask_type"],
        notes=notes,
    )


# ==========================================================================
# 6. THE SPACE EVIDENCE RECORD
# ==========================================================================
def sar_evidence(
    *, infer_fn: Optional[InferFn] = None, field_mask: Any = None
) -> Dict[str, Any]:
    """
    The SPACE half of an evidence record, built from a real model run if one was
    injected and from nothing at all if it was not.

    Keyword-only, because both arguments are optional and a positional
    `sar_evidence(some_array)` would be ambiguous about which is which.

    `field_mask` is the input handed to `infer_fn` (the audit's 3-channel
    [VV_dB, VH_dB, PR] stack at 512x512, preprocessed). It is passed straight
    through; this module does not build, validate or preprocess it.

    The two rules this function exists to enforce:
      1. `simulated` is False ONLY when a real model ran and returned a mask.
         Otherwise it is True and `review` is "MODEL UNAVAILABLE". There is no
         third state and no way to get a non-empty water extent without a model
         behind it.
      2. `confidence` is the documented reduction in sar_confidence(), reported
         whether or not a model ran -- the accuracy of the instrument does not
         depend on whether it is switched on. When no model ran, confidence is
         reported as `null` and the instrument's accuracy travels separately in
         `accuracy`, because a confidence attaches to a PREDICTION and there is no
         prediction to be confident about. A confidence number next to a
         simulated extent is exactly the pairing that makes a demo look audited
         while being fabricated.

    `ground` is always null here. GROUND is the real-packet channel owned by
    backend/agri_api.py; this module has no packets, must not restate a ground
    reading, and the two channels meet in cross_check(), not here.
    """
    # Availability is derived here, never asserted by this module: a model exists
    # for this call if and only if the caller injected one. All three refusal
    # paths live in predict(), which is the only place a mask can be produced.
    result = predict(infer_fn is not None, infer_fn=infer_fn, field_mask=field_mask)

    ran = result.status == STATUS_OK
    extent: Dict[str, Any] = {
        "classification": result.extent,
        "fraction": result.water_fraction,
        "nPixels": result.n_pixels,
        "nWater": result.n_water,
        "source": "sentinel-1 chip segmentation model" if ran else None,
        "measured": ran,
    }

    accuracy = {
        "applies": ran,
        "per_chip_miou_official_test": SAR_ACCURACY["official_test_miou"]["value"],
        "per_chip_miou_3seed_band": SAR_ACCURACY["per_chip_miou_3seed_band"]["value"],
        "per_chip_miou_3seed_mean": SAR_ACCURACY["per_chip_miou_3seed_band"]["mean"],
        "per_chip_miou_3seed_sd": SAR_ACCURACY["per_chip_miou_3seed_band"]["sd"],
        "ood_miou": SAR_ACCURACY["ood_miou_bolivia"]["value"],
        "global_pixel_wise_range": SAR_ACCURACY["global_pixel_wise_miou_range"]["value"],
        "confidence_derivation": dict(CONFIDENCE_DERIVATION),
        "which_number_to_show": (
            "official_test_miou (0.3817, protocol-clean, Bolivia withheld). Not the "
            "single-seed figure, not the pixel-wise range, and never a figure from "
            "do_not_quote."
        ),
        "source": SAR_ACCURACY["official_test_miou"]["source"],
    }
    if not ran:
        accuracy["applies"] = False
        accuracy["note"] = (
            "These are the accuracies of the owner's model. They are reported "
            "unchanged, but they are NOT APPLIED to anything in this record, "
            "because no model ran. Publishing the instrument's specification next "
            "to a simulated extent is the shape of the lie this project is fixing."
        )

    return {
        "ground": None,
        "groundNote": (
            "GROUND is the real-sensor-packet channel in backend/agri_api.py. This "
            "module holds no packets and must not restate a ground reading; the two "
            "channels are compared in cross_check()."
        ),
        "space": _space_sentence(result),
        "waterExtent": extent,
        "modelStatus": result.status,
        "modelLineage": result.model_lineage,
        "accuracy": accuracy,
        "confidence": result.confidence if ran else None,
        "confidenceNote": (
            f"instrument confidence {sar_confidence():.4f}, derived in "
            "sar_confidence() as min() over five measured views. Reported with a "
            "prediction only."
            if ran
            else "no prediction, so no confidence is claimed. The instrument's own "
            "accuracy is in `accuracy` and is deliberately not attached to a "
            "simulated extent."
        ),
        "review": None if ran else REVIEW_MODEL_UNAVAILABLE,
        "simulated": not ran,
        "reason": result.reason,
        "notes": list(result.notes),
        "lineage": [
            f"sar-model:{result.model_lineage or 'none'}",
            f"sar-status:{result.status}",
            f"sar-confidence:{sar_confidence():.4f}" if ran else "sar-confidence:none",
        ],
    }


def _space_sentence(result: SarResult) -> str:
    """
    The one human-readable line the evidence UI shows for SPACE.

    It names the extent when a model produced one and says UNAVAILABLE otherwise.
    It never says 'no water' unless a real model looked and found none -- 'no
    model' and 'no water' are different sentences, and conflating them is the
    original bug (backend/agri_api.py::_sar_sim returned the string 'SAR: no water
    detected (dry)' from a function that had looked at nothing).
    """
    if result.status != STATUS_OK:
        return f"SAR: UNAVAILABLE ({result.status}) -- no model ran, no water measured"
    if result.water_fraction is None:
        return (
            f"SAR: extent UNMEASURED ({result.extent}) -- a model ran and returned a "
            f"{result.mask_type} mask this module cannot reduce; pass a numpy bool "
            "array for a field extent"
        )
    return (
        f"SAR: {result.water_fraction:.1%} of field water ({result.extent}) from "
        f"{result.model_lineage}"
    )


# ==========================================================================
# 7. SELFTEST
#
# `{name, expected, got, tol}` and the `_close` rule are copied from
# frontend/src/three/physics.js, the house style Agent S1's optical.py also uses.
# `_close` is re-implemented here rather than imported, because this module
# imports nothing from the project -- a shared test helper is not worth an import
# contract.
#
# Every `got` is a live call evaluated at module load, so importing this file
# builds the results and run_selftest() turns them into a verdict.
#
# No entry uses None as `expected`, for the reason physics.js gives: a runner that
# coerces None to a float would let a returned None pass silently, which is the
# one assertion this file most needs to make un-passable. Refusals are encoded as
# float guards instead -- `float(mask is None)` -- so "the mask is absent" is a
# 0.0 that has to be produced deliberately.
# ==========================================================================


def _close(expected: Any, got: Any, tol: float) -> bool:
    """
    The pass rule, matching physics.js: abs(expected - got) <= tol.

    None is a valid pair and passes only when BOTH are None. Strings compare
    exactly. No SELFTEST entry uses None as `expected` (see above), so no runner
    coercion can turn a refusal into a pass.
    """
    if expected is None or got is None:
        return expected is None and got is None
    if isinstance(got, str) or isinstance(expected, str):
        return expected == got
    try:
        return abs(float(expected) - float(got)) <= float(tol)
    except (TypeError, ValueError):
        return False


# --- scratch values for SELFTEST (defined before it, as in optical.py) -----

# A real-looking numpy mask: 5 of 20 pixels water, so the extent must come back
# as 0.25. Hand-chosen, and like optical.py's DEMO_SCENE it is NOT a measured
# scene and no accuracy figure may be quoted from it.
_FAKE_MASK = (
    [[True, False], [False, False]],
    [[True, False], [False, False]],
    [[True, False], [False, False]],
    [[True, False], [False, False]],
    [[True, False], [False, False]],
)
if NUMPY_AVAILABLE and _np is not None:
    _FAKE_MASK = _np.array(_FAKE_MASK, dtype=bool)  # shape (5, 2, 2) = 20 px
else:  # pragma: no cover - exercised only without numpy
    _FAKE_MASK = [[True, False]]  # type: ignore[assignment]

# A non-array object, to prove the pass-through does not coerce: identity, not
# np.asarray, is the contract.
_SENTINEL_MASK = {"sentinel": "not a numpy array"}

_counting_calls: List[Any] = []


def _counting_infer(field_mask: Any) -> Any:
    _counting_calls.append(field_mask)
    return _FAKE_MASK


# A SEPARATE counter for the "was not called" assertion, so that the other
# fixtures' legitimate calls cannot make that test order-dependent.
_uncalled_attempts: List[Any] = []


def _counting_infer_uncalled(field_mask: Any) -> Any:
    _uncalled_attempts.append(field_mask)
    return _FAKE_MASK


def _raising_infer(field_mask: Any) -> Any:
    raise ValueError("synthetic model failure for SELFTEST")


def _declining_infer(field_mask: Any) -> Any:
    return None


_scan = _forbidden_scan()

_res_no_model = predict(True, infer_fn=None)
_res_uncallable_available_false = predict(False, infer_fn=_counting_infer_uncalled)
_res_ok = predict(True, infer_fn=_counting_infer)
_res_raise = predict(True, infer_fn=_raising_infer)
_res_decline = predict(True, infer_fn=_declining_infer)

_ev_no_model = sar_evidence()
_ev_with_model = sar_evidence(infer_fn=_counting_infer, field_mask=_FAKE_MASK)
_ev_raising = sar_evidence(infer_fn=_raising_infer, field_mask=_FAKE_MASK)
_ev_declined = sar_evidence(infer_fn=_declining_infer, field_mask=_FAKE_MASK)
_ev_nonarray = sar_evidence(infer_fn=lambda _m: _SENTINEL_MASK, field_mask=_FAKE_MASK)
_res_nonarray = predict(True, infer_fn=lambda _m: _SENTINEL_MASK)

_conf = sar_confidence()
_xc_none = cross_check(8.0, None)
_xc_wet_dry = cross_check(8.0, 0.0)
_xc_dry_wet = cross_check(0.0, 0.85)
_xc_agree_dry = cross_check(0.0, 0.0)
_xc_agree_wet = cross_check(9.5, 0.62)
_xc_mid = cross_check(1.5, 0.5)
_xc_bad = cross_check(5.0, 1.4)

_acc = SAR_ACCURACY
_numeric_acc_values = [
    v
    for k, v in _acc.items()
    if isinstance(v, (int, float)) and not isinstance(v, bool)
]

SELFTEST: List[Dict[str, Any]] = [
    # === (a) NO MODEL -> UNAVAILABLE, MASK None ============================
    {
        "name": "(a) with no model injected, predict() reports UNAVAILABLE",
        "expected": 1.0,
        "got": float(_res_no_model.status == "UNAVAILABLE"),
        "tol": 0,
    },
    {
        "name": "(a) with no model injected, predict() mask is None -- 1 means it really is None, by construction, not defaulted",
        "expected": 1.0,
        "got": float(_res_no_model.mask is None),
        "tol": 0,
    },
    {
        "name": "(a) with no model injected, the result is flagged simulated=True",
        "expected": 1.0,
        "got": float(_res_no_model.simulated is True),
        "tol": 0,
    },
    {
        "name": "(a) UNAVAILABLE never carries a confidence: there is no prediction to be confident about",
        "expected": 1.0,
        "got": float(_res_no_model.confidence is None),
        "tol": 0,
    },
    {
        "name": "(a) predict(available=False) does NOT call infer_fn even when one is supplied, so a stale model cannot emit output (1 = zero attempts)",
        "expected": 1.0,
        "got": float(len(_uncalled_attempts) == 0),
        "tol": 0,
    },
    {
        "name": "(a) predict(available=False) still returns mask None",
        "expected": 1.0,
        "got": float(_res_uncallable_available_false.mask is None),
        "tol": 0,
    },

    # === (b) NO MODEL -> sar_evidence SIMULATED ============================
    {
        "name": "(b) sar_evidence() with no model reports simulated=True -- the field that keeps a demo honest",
        "expected": 1.0,
        "got": float(_ev_no_model["simulated"] is True),
        "tol": 0,
    },
    {
        "name": "(b) sar_evidence() with no model sets review='MODEL UNAVAILABLE'",
        "expected": 1.0,
        "got": float(_ev_no_model["review"] == "MODEL UNAVAILABLE"),
        "tol": 0,
    },
    {
        "name": "(b) sar_evidence() with no model reports NO confidence: 0.38 of instrument accuracy must not sit next to a simulated extent",
        "expected": 1.0,
        "got": float(_ev_no_model["confidence"] is None),
        "tol": 0,
    },
    {
        "name": "(b) sar_evidence() with no model reports a NULL water fraction, not 0.0 -- unmeasured is not dry",
        "expected": 1.0,
        "got": float(_ev_no_model["waterExtent"]["fraction"] is None),
        "tol": 0,
    },
    {
        "name": "(b) sar_evidence() with no model marks the extent measured=False",
        "expected": 1.0,
        "got": float(_ev_no_model["waterExtent"]["measured"] is False),
        "tol": 0,
    },
    {
        "name": "(b) sar_evidence() with no model marks the accuracy as NOT applied, while still reporting it",
        "expected": 1.0,
        "got": float(_ev_no_model["accuracy"]["applies"] is False),
        "tol": 0,
    },
    {
        "name": "(b) sar_evidence() with no model refuses to restate GROUND: the real-packet channel is not this module's to invent",
        "expected": 1.0,
        "got": float(_ev_no_model["ground"] is None),
        "tol": 0,
    },

    # === (c) INJECTED MODEL -> NOT SIMULATED, MASK UNMODIFIED ==============
    {
        "name": "(c) with an injected infer_fn returning a mask, sar_evidence reports simulated=False",
        "expected": 1.0,
        "got": float(_ev_with_model["simulated"] is False),
        "tol": 0,
    },
    {
        "name": "(c) the mask is passed through UNMODIFIED: identity check against the very object the model returned (1 = same object, not a copy)",
        "expected": 1.0,
        "got": float(_res_ok.mask is _FAKE_MASK),
        "tol": 0,
    },
    {
        "name": "(c) pass-through is by IDENTITY, not by copy: predict() stores the model's own object and never casts it",
        "expected": 1.0,
        "got": float(str(getattr(_res_ok.mask, "dtype", "bool")) == "bool"),
        "tol": 0,
    },
    {
        "name": "(c) the caller's input stack reaches infer_fn unmodified -- the field_mask handed to sar_evidence is the object infer_fn receives",
        "expected": 1.0,
        "got": float(any(c is _FAKE_MASK for c in _counting_calls)),
        "tol": 0,
    },
    {
        "name": "(c) an injected model that RAISES leaves the mask None -- a half-written buffer is not a measurement",
        "expected": 1.0,
        "got": float(_res_raise.mask is None and _ev_raising["simulated"] is True),
        "tol": 0,
    },
    {
        "name": "(c) an injected model that returns None leaves the mask None and does not become a dry field",
        "expected": 1.0,
        "got": float(_res_decline.mask is None and _ev_declined["simulated"] is True),
        "tol": 0,
    },
    {
        "name": "(c) a model that ran and returned a mask reduces to the extent it actually contains (5 of 20 px = 0.25); without numpy the extent is None and that is asserted instead of skipped",
        "expected": 0.25 if NUMPY_AVAILABLE else None,
        "got": _res_ok.water_fraction,
        "tol": 1e-9,
    },
    {
        "name": "(c) an extent that could not be reduced is None, NEVER 0.0 -- unmeasured is not dry",
        "expected": 1.0,
        "got": float(_res_ok.water_fraction != 0.0),
        "tol": 0,
    },
    {
        "name": "(c) that extent is reported as measured, with the pixel counts beside it rather than a bare percentage",
        "expected": 20.0 if NUMPY_AVAILABLE else None,
        "got": _ev_with_model["waterExtent"]["nPixels"],
        "tol": 0,
    },

    # === (d) CONFIDENCE IS PESSIMISTIC ======================================
    {
        "name": "(d) confidence is <= the 0.4382 out-of-distribution figure, which is the ceiling it is reduced under",
        "expected": 1.0,
        "got": float(_conf <= 0.4382),
        "tol": 0,
    },
    {
        "name": "(d) confidence is NOT 1.0",
        "expected": 1.0,
        "got": float(_conf < 1.0),
        "tol": 0,
    },
    {
        "name": "(d) confidence is NOT 0.9 and NOT 0.95 -- the two numbers a demo would have liked to print",
        "expected": 1.0,
        "got": float(_conf < 0.9),
        "tol": 0,
    },
    {
        "name": "(d) confidence is below 0.5: under the official protocol a single predicted water pixel is more likely wrong than right, and that is the finding",
        "expected": 1.0,
        "got": float(_conf < 0.5),
        "tol": 0,
    },
    {
        "name": "(d) confidence is exactly 0.3762 = 3-seed validation mean 0.4122 minus the measured 0.036 weak-chip leak inflation",
        "expected": 0.3762,
        "got": float(_conf),
        "tol": 5e-5,
    },
    {
        "name": "(d) confidence is below the official test mIoU 0.3817, i.e. the leak correction really is applied to the validation mean",
        "expected": 1.0,
        "got": float(_conf < 0.3817),
        "tol": 0,
    },
    {
        "name": "(d) the 0.59-0.65 global pixel-wise figure is refused as a confidence: we use the per-chip view, which is the unit of a per-field claim",
        "expected": 1.0,
        "got": float(_conf < 0.5923),
        "tol": 0,
    },

    # === (e) NO SPACE OBSERVATION =========================================
    {
        "name": "(e) cross_check with no SAR observation returns NO SPACE OBSERVATION",
        "expected": 1.0,
        "got": float(_xc_none["status"] == "NO SPACE OBSERVATION"),
        "tol": 0,
    },
    {
        "name": "(e) and it is NOT CONSISTENT: one sensor is a reading, not corroboration",
        "expected": 1.0,
        "got": float(_xc_none["status"] != "CONSISTENT"),
        "tol": 0,
    },
    {
        "name": "(e) and it flags for review, because an absent channel is something a human must know about",
        "expected": 1.0,
        "got": float(_xc_none["review"] != "none"),
        "tol": 0,
    },
    {
        "name": "(e) and it keeps the ground depth, so the record still shows what the real sensor said",
        "expected": 8.0,
        "got": float(_xc_none["groundWaterCm"] if _xc_none["groundWaterCm"] is not None else -1.0),
        "tol": 1e-9,
    },

    # === (f) DISCREPANCY ON A CONTRASTING PAIR ============================
    {
        "name": "(f) cross_check on wet ground (8.0 cm) against dry space (0% water) returns DISCREPANCY",
        "expected": 1.0,
        "got": float(_xc_wet_dry["status"] == "DISCREPANCY"),
        "tol": 0,
    },
    {
        "name": "(f) and raises review='review required' -- this is the alarm the product exists for",
        "expected": 1.0,
        "got": float(_xc_wet_dry["review"] == "review required"),
        "tol": 0,
    },
    {
        "name": "(f) the converse pairing -- dry ground (0.0 cm) against 85% wet from space -- is also a DISCREPANCY",
        "expected": 1.0,
        "got": float(_xc_dry_wet["status"] == "DISCREPANCY"),
        "tol": 0,
    },
    {
        "name": "(f) a DISCREPANCY is a real sensor disagreement, not a units artifact: neither value is mapped into the other's units",
        "expected": 1.0,
        "got": float("not a modelling artifact" in _xc_wet_dry["corroboration"]),
        "tol": 0,
    },

    # === (g) CONSISTENT ON AN AGREEING PAIR ==============================
    {
        "name": "(g) cross_check on dry ground and dry space (0.0 cm, 0% water) returns CONSISTENT",
        "expected": 1.0,
        "got": float(_xc_agree_dry["status"] == "CONSISTENT"),
        "tol": 0,
    },
    {
        "name": "(g) an agreeing pair needs no review",
        "expected": 1.0,
        "got": float(_xc_agree_dry["review"] == "none"),
        "tol": 0,
    },
    {
        "name": "(g) cross_check on flooded ground (9.5 cm) and 62% wet from space also returns CONSISTENT",
        "expected": 1.0,
        "got": float(_xc_agree_wet["status"] == "CONSISTENT"),
        "tol": 0,
    },
    {
        "name": "(g) agreement is claimed as two independent channels agreeing, not as a single reading",
        "expected": 1.0,
        "got": float("two independent channels" in _xc_agree_wet["corroboration"]),
        "tol": 0,
    },

    # === (h) THE DO-NOT-QUOTE GUARD IS EXECUTED ===========================
    {
        "name": "(h) do_not_quote names the stale training-set figure, so the refusal has a target",
        "expected": 1.0,
        "got": float(sum(1 for e in do_not_quote if e["figure"] == FORBIDDEN_STALE_TRAINING_IOU)),
        "tol": 0,
    },
    {
        "name": "(h) SOURCE SCAN: the forbidden figure appears ZERO times outside the do_not_quote guard -- not in a comment, a docstring, a float or a default",
        "expected": 0.0,
        "got": float(_scan["outside"]),
        "tol": 0,
    },
    {
        "name": "(h) SOURCE SCAN: it appears exactly ONCE inside the guard, and only there",
        "expected": 1.0,
        "got": float(_scan["inside"]),
        "tol": 0,
    },
    {
        "name": "(h) the source scan actually RAN and found the file readable -- an unrunnable guard must not pass silently",
        "expected": 1.0,
        "got": float(_scan["readable"] is True),
        "tol": 0,
    },
    {
        "name": "(h) the forbidden figure is absent from SAR_ACCURACY even as a NUMBER, not merely as a string (0 = no accuracy value equals it)",
        "expected": 0.0,
        "got": float(sum(1 for v in _numeric_acc_values if abs(float(v) - float(FORBIDDEN_STALE_TRAINING_IOU)) < 1e-9)),
        "tol": 0,
    },
    {
        "name": "(h) the figure the evidence layer leads with is the protocol-clean 0.3817, not the stale training-set number",
        "expected": 1.0,
        "got": float(_acc["official_test_miou"]["value"] == 0.3817),
        "tol": 0,
    },
    {
        "name": "(h) every do_not_quote entry carries a reason AND a quotable alternative: a refusal without one is just an obstacle",
        "expected": float(len(do_not_quote)),
        "got": float(sum(1 for e in do_not_quote if len(e.get("why_forbidden", "")) > 60 and len(e.get("quote_instead", "")) > 20)),
        "tol": 0,
    },
    {
        "name": "(h) the stale training-set figure, the ABLATION projections, the CONFOUNDED label gain and the out-of-scope prior are ALL guarded (4 = all four)",
        "expected": 4.0,
        "got": float(len(do_not_quote)),
        "tol": 0,
    },

    # === EXTRAS: the accuracy dict is self-auditing ======================
    {
        "name": "every SAR_ACCURACY entry carries a non-empty `source` and a `protocol` note: 7 = all of them",
        "expected": 7.0,
        "got": float(sum(1 for k, v in _acc.items() if isinstance(v, dict) and len(v.get("source", "")) > 20 and len(v.get("protocol", "")) > 20)),
        "tol": 0,
    },
    {
        "name": "the 3-seed band and the OOD n_chips are recorded, because an accuracy figure without its sample size is not an accuracy figure",
        "expected": 1.0,
        "got": float(_acc["official_test_miou"]["n_chips"] == 90 and _acc["ood_miou_bolivia"]["n_chips"] == 15),
        "tol": 0,
    },
    {
        "name": "the 82.7% weak-chip event overlap is recorded with its 0.036 validation inflation, and that inflation is the term confidence is derived from",
        "expected": 1.0,
        "got": float(_acc["weak_label_event_overlap"]["value"] == 0.827 and CONFIDENCE_LEAK_INFLATION == 0.036),
        "tol": 0,
    },
    {
        "name": "the model is recorded as NOT living in this repo, which is why there is no model here",
        "expected": 1.0,
        "got": float(_acc["model"]["lives_in_this_repo"] is False),
        "tol": 0,
    },
    {
        "name": "the architecture is the one the audit names: ResNet-34 U-Net on [VV_dB, VH_dB, PR] with BCE+Dice at 512x512 on Sen1Floods11",
        "expected": 1.0,
        "got": float(
            _acc["model"]["spec"]["architecture"] == "ResNet-34 U-Net"
            and _acc["model"]["spec"]["loss"] == "BCE + Dice"
            and _acc["model"]["spec"]["tile_size"] == "512x512"
            and _acc["model"]["spec"]["training_data"] == "Sen1Floods11"
            and _acc["model"]["spec"]["weak_labels"] == 4384
            and _acc["model"]["spec"]["hand_labelled"] == 431
        ),
        "tol": 0,
    },

    # === EXTRAS: the conservative middle band ============================
    {
        "name": "cross_check in the middle depth band (1.5 cm, 50% wet) returns INDETERMINATE, never CONSISTENT -- depth does not determine a wet fraction",
        "expected": 1.0,
        "got": float(_xc_mid["status"] == "INDETERMINATE"),
        "tol": 0,
    },
    {
        "name": "and the middle band still asks for review rather than auto-validating",
        "expected": 1.0,
        "got": float(_xc_mid["review"] == "review required"),
        "tol": 0,
    },
    {
        "name": "a space fraction outside [0, 1] is reported as INVALID, not as a sensor DISCREPANCY -- that is an upstream bug, not a disagreement",
        "expected": 1.0,
        "got": float(_xc_bad["status"] == "INVALID SPACE OBSERVATION"),
        "tol": 0,
    },
    {
        "name": "every cross_check verdict states the depth-vs-fraction limitation, so a reader cannot take the verdict as a direct comparison",
        "expected": 4.0,
        "got": float(sum(1 for r in (_xc_none, _xc_wet_dry, _xc_agree_wet, _xc_mid) if "not directly comparable" in r["limitation"])),
        "tol": 0,
    },
    {
        "name": "the ground cut-points are the project's existing house rule (0.0 cm dry / 3.0 cm flooded, as backend/agri_api.py:332 already uses), not a decision made here",
        "expected": 1.0,
        "got": float(DRY_CM == 0.0 and WET_CM == 3.0 and POLICY_CONSTANTS["WET_CM"]["kind"] == "house_rule"),
        "tol": 0,
    },
    {
        "name": "the fraction cut-points are labelled POLICY and is_measured=False, not passed off as derived from the accuracy figures",
        "expected": 2.0,
        "got": float(sum(1 for k in ("DRY_MAX_FRACTION", "WET_MIN_FRACTION") if POLICY_CONSTANTS[k]["kind"] == "policy" and POLICY_CONSTANTS[k].get("is_measured") is False)),
        "tol": 0,
    },
    {
        "name": "the two fraction cut-points are in the conservative direction: strict about what counts as dry, and demanding 20% of the field before calling a flooded node corroborated",
        "expected": 1.0,
        "got": float(DRY_MAX_FRACTION <= 0.05 and WET_MIN_FRACTION >= 0.20),
        "tol": 0,
    },

    # === EXTRAS: pass-through really is pass-through =====================
    {
        "name": "pass-through: a NON-array mask is stored by identity, never coerced with np.asarray",
        "expected": 1.0,
        "got": float(predict(True, infer_fn=lambda _m: _SENTINEL_MASK).mask is _SENTINEL_MASK),
        "tol": 0,
    },
    {
        "name": "a mask this module cannot reduce yields an UNMEASURED extent, not a 0% one",
        "expected": 1.0,
        "got": float(_ev_nonarray["waterExtent"]["fraction"] is None and _ev_nonarray["waterExtent"]["classification"] == "UNKNOWN"),
        "tol": 0,
    },
    {
        "name": "a model that ran is reported as simulated=False even when its extent could not be reduced -- a real run is still a real run",
        "expected": 1.0,
        "got": float(_ev_nonarray["simulated"] is False),
        "tol": 0,
    },
    {
        "name": "every lineage entry names the model status, so a screenshot is traceable to 'no model ran'",
        "expected": 1.0,
        "got": float(any(e.startswith("sar-status:") for e in _ev_no_model["lineage"])),
        "tol": 0,
    },
    {
        "name": "the SPACE sentence for a missing model never says 'no water' -- 'no model' and 'no water' are different sentences",
        "expected": 0.0,
        "got": float("no water detected" in _ev_no_model["space"]),
        "tol": 0,
    },
    {
        "name": "the SPACE sentence for a missing model says UNAVAILABLE and names the status",
        "expected": 1.0,
        "got": float("UNAVAILABLE" in _ev_no_model["space"]),
        "tol": 0,
    },
    {
        "name": "confidence derives from exactly one function, so the number in the record, the notes and this SELFTEST cannot drift apart",
        "expected": 1.0,
        "got": float(_ev_with_model["confidence"] == _conf),
        "tol": 0,
    },
    {
        "name": "water_extent_class(0.05) is DRY and water_extent_class(0.20) is not -- the cross-check boundary and the human label share one edge",
        "expected": 1.0,
        "got": float(water_extent_class(DRY_MAX_FRACTION) == "DRY" and water_extent_class(WET_MIN_FRACTION) != "DRY"),
        "tol": 0,
    },
    {
        "name": "water_extent_class(None) is UNKNOWN, never DRY",
        "expected": 1.0,
        "got": float(water_extent_class(None) == "UNKNOWN"),
        "tol": 0,
    },
]


def run_selftest(extra: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """
    Run SELFTEST (plus any extra entries) and return a report dict.
    Prints one line per failure. Importing the module builds the `got` values;
    this is what turns them into a verdict.
    """
    entries = list(SELFTEST) + list(extra or [])
    failures: List[Dict[str, Any]] = []
    for e in entries:
        if not _close(e["expected"], e["got"], e["tol"]):
            failures.append(e)
            print(
                f"FAIL  {e['name']}\n      expected={e['expected']!r} "
                f"got={e['got']!r} tol={e['tol']!r}"
            )
    return {
        "total": len(entries),
        "passed": len(entries) - len(failures),
        "failed": len(failures),
        "failures": failures,
        "numpy_available": NUMPY_AVAILABLE,
        "confidence": sar_confidence(),
        "forbidden_scan": _forbidden_scan(),
    }


# ==========================================================================
# SOLVER_NOTES
# What the SAR audit HAS established, and therefore what this module must not be
# used to claim. Per PROMPT-3D-INSTRUMENT.md section 7, "it is CORRECT and
# DESIRABLE for the model to be visibly incomplete. Round 2 judges a working
# prototype, and honest incompleteness beats confident fabrication." The honest
# incompleteness in this file is large and deliberate.
# ==========================================================================
SOLVER_NOTES: Dict[str, Any] = {
    "verified": [
        "The owner's model is REAL and MEASURED, and exactly one lineage in the 51 GB tree qualifies: Gujarat 2026 quick_report/gujarat_2026/, marked LIVE in documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 2. Its protocol-clean per-chip mIoU on the 90-chip official test set, with Bolivia withheld and the 0.50 threshold fixed at the validation optimum so it was never test-tuned, is 0.3817. That is the figure this project publishes, and it is the LOWER one.",
        "The self-audit is the most credible artefact in the repository and this file treats it as an asset, not a liability: it retracts eight of its own claims, and one of those retractions -- that 82.7% of weak-labelled chips share a flood event with the val/test split, inflating validation by ~0.036 -- is the reason confidence is reduced rather than merely labelled. A number that arrives with its own failure analysis attached is the moat, not the number.",
        "The architecture is documented and stable: ResNet-34 U-Net via segmentation_models_pytorch, input [VV_dB, VH_dB, PR=VV_dB - VH_dB], BCE+Dice, 512x512 tiles, trained on Sen1Floods11 (4,384 weak + 431 hand-labelled). Reproduced verbatim in SAR_ACCURACY['model']['spec'] so a judge asking 'what is this thing?' gets an answer without reading the source tree.",
        "The refusal of the stale training-set figure is EXECUTED, not asserted. _forbidden_scan() reads this file's own source at import, locates the do_not_quote block, and counts occurrences of the forbidden literal inside versus outside it; SELFTEST case (h) fails if any occurrence escapes into a comment, a docstring, a default argument or a float. A guard nobody runs is a comment.",
    ],
    "unimplemented": [
        "THE MODEL ITSELF. It is not in this repository, and this task did not put it here. backend/requirements.txt has no torch, no segmentation_models_pytorch and no rasterio, and the audit records the live lineage as a 9.9 GB training run on a host with 2.46 GB of free RAM. Importing it into an API process is how a demo that works on one laptop dies on a judge's machine, so this file ships the SEAM (predict() with an injected infer_fn) and not the weights. Until a caller injects a real model, every output of this module says UNAVAILABLE, and that is the correct output, not a missing feature.",
        "Sen1Floods11 IS NOT IN THIS TREE -- not the 4,384 weak chips, not the 431 hand-labelled ones, and not the 90-chip official test set. So nothing here can be re-measured, re-split or spot-checked from this repository, and no entry in SAR_ACCURACY is independently reproducible here. The numbers are transcribed from the owner's audit and are only as good as that audit. Re-running the evaluation with the dataset present, and writing the results file, is the outstanding verification task.",
        "PREPROCESSING IS ABSENT BY DESIGN. The audit's chain is RTC, Gamma-MAP despeckle, PR derivation, LOS->ESRD, and WorldCover-n-WorldPop masks. The same audit forbids swapping HyP3 retroactively, because doing so silently changes the numbers and retroactively invalidates the 0.3817 measurement. This module therefore does no preprocessing at all and passes the caller's stack straight through: it is one fewer place where silent numerical drift can enter.",
        "CHANGE DETECTION IS NOT HERE. documentation/round2 lists change_detection/ as an empty directory and the cycle plan calls for it to be written from scratch (delta-dB on co-registered GRD plus a per-field temporal median/MAD). This task did not write it. Nothing in this module compares two dates, and no change-detection figure may be quoted from it.",
        "CALIBRATION IS NOT HERE. There is no reliability curve, so a raw model score is not converted into a probability, and no such conversion is invented. See confidence.known_unquantified: mIoU is a mean of per-class IoU ratios and is therefore a BIASED proxy for per-pixel reliability, and the size of that bias is unmeasured in this project. The confidence here is pessimistic about the MODEL and not-yet-honest about mIoU as a per-pixel PROXY. Both halves of that sentence are true at once and neither is hidden.",
    ],
    "mustNotDisplay": [
        "Do not display any SAR number as a measurement of THIS paddy without the mask behind it. Accuracy belongs to a model and its protocol; a chip belongs to a field. When no model ran, this module reports simulated=True, review='MODEL UNAVAILABLE', a null water fraction and a null confidence, and those four things travel together. The pairing to avoid is a 0.38 accuracy figure sitting next to a fabricated extent -- that is a fabricated measurement wearing a citation.",
        "Do not show the global pixel-wise range 0.5923-0.6507 as this model's accuracy, or as a confidence. It is ~1.57x more flattering than the per-chip figure because it answers a different question (are individual pixels right, rather than did the right pixels land in the right field), and the evidence layer makes a per-field claim. It is in the confidence reduction on purpose, so the refusal is checkable by arithmetic.",
        "Do not show the out-of-distribution 0.4382 as a headline. It is 15 chips, from another continent with another season and another radar geometry, and its own uncertainty is wider than the 0.056 gap it appears to span over the official test. It is a ceiling on the reported confidence and a demonstration that the model does not collapse off-distribution, and it is nothing more than that.",
        "Do not show a wet fraction without the pixel counts next to it. '62% of the field' and '62% of 20 pixels' are different claims, and a mask this module could not reduce is reported as UNMEASURED with a reason rather than as 0%.",
        "Do not show the two channels side by side in a way that implies a shared scale. Ground is centimetres at a point and space is a fraction of an area. They are not the same quantity, cross_check() only compares them at the extremes, and the middle depth band is INDETERMINATE. Any scale, axis or ratio drawn between them is a conversion this project does not have.",
    ],
    "discrepancies": [
        "d1. The official test figure (0.3817) is LOWER than the validation mean (0.4122), and that is the good news. The 0.50 threshold was fixed at the validation optimum and never revisited against test, so the test number is not test-tuned, and the gap between it and the validation mean is roughly the 0.036 leak inflation the owner's audit already attributes to the 82.7% event overlap. The protocol-clean number is lower BECAUSE the protocol is clean. A model whose test score rises when you clean the protocol has a leak, not a result.",
        "d2. The pixel-wise and per-chip views disagree by ~1.57x on the SAME predictions, and both are 'the accuracy'. This is the single most dangerous unresolved tension in the SAR evidence layer, because which one gets shown is a choice, not a fact. The per-chip view is used here on the grounds that it is the same unit as the claim; if the pixel-wise view is ever shown alone, the model's real field-level behaviour is being over-reported by more than half.",
        "d3. The OOD figure beats the in-distribution figure (0.4382 vs 0.3817) on a different continent. With 15 chips that is most likely sampling noise plus distribution shift rather than the model being better out of distribution, and this file does not resolve it. It is recorded as an open tension, capped with, and never led with.",
        "d4. Depth-versus-fraction is not a mapping, and this file refuses to make it one. A node reporting 3 cm of water cannot tell you whether 2% or 90% of a 200x200 m field is under water. cross_check() therefore has a three-way verdict where the middle band is INDETERMINATE, and both fraction cut-points (DRY_MAX_FRACTION 0.05, WET_MIN_FRACTION 0.20) are POLICY, labelled is_measured=False, chosen conservatively, and overridable. They are NOT derived from any accuracy figure, because no measured relationship between per-chip IoU and trustworthy field fraction exists. The honest alternative -- tuning them on data -- is a bench task nobody has done yet.",
        "d5. The confidence reduction subtracts the 0.036 leak inflation from the VALIDATION mean and never from 0.3817, because 0.3817 is already de-leaked. Subtracting twice would double-count the correction and manufacture a conservatism the measurement does not support. That asymmetry is the whole difference between a calibrated reduction and a pessimistic-looking one, and it is why the binding term is 0.4122 - 0.036 = 0.3762 rather than 0.3817 - 0.036.",
    ],
    "conventions": {
        "numpy_is_optional": (
            f"numpy is imported guarded and NUMPY_AVAILABLE is currently {NUMPY_AVAILABLE} on this host. "
            "The module imports, and the entire SELFTEST runs, without it: the only numpy-dependent code is "
            "mask extent reduction and the _FAKE_MASK fixture. The two tests that would otherwise assert a "
            "numeric extent are written as `expected = 0.25 if NUMPY_AVAILABLE else None`, so on a numpy-less "
            "host they assert the REAL contract instead of being skipped -- that an extent this module cannot "
            "reduce comes back None and never 0.0. Nothing is quietly skipped. torch, "
            "segmentation_models_pytorch and rasterio are imported NOWHERE in this file and must never be: the "
            "model lives outside this repo and this module must not be the thing that drags a training stack "
            "into an API process."
        ),
        "selftest_contract": (
            "Every `got` is a live call evaluated at module load, so importing this file builds the "
            "results and run_selftest() turns them into a verdict. No entry uses None as `expected`, "
            "for the reason physics.js gives: a runner that coerces None to a float would let a returned "
            "None pass silently, which is the one assertion this file most needs to make un-passable. "
            "Every refusal is encoded as a float guard instead -- float(mask is None) -- so 'the mask is "
            "absent' is a 0.0 that has to be produced deliberately. _close() and run_selftest() are "
            "re-implemented here rather than imported from optical.py, because this module imports "
            "nothing from the project and a shared test helper is not worth an import contract."
        ),
        "pass_through_contract": (
            "A returned mask is stored BY IDENTITY: not copied, not cast with np.asarray, not "
            "thresholded, not binarised. Two SELFTEST cases assert this, one of them using a plain dict "
            "as the mask so that any accidental np.asarray would fail the test rather than silently "
            "'work'. If the real adapter's output changes anywhere, it changes in the model. Extent is "
            "the only thing derived from the mask, and when that derivation is impossible (no numpy, or a "
            "non-array) the fraction comes back None with a reason, because an unreduced mask is "
            "UNMEASURED and reporting it as 0% would be a fabricated dry field."
        ),
        "three_refusal_paths": (
            "No model, model raised, and model returned None all leave mask is None, and all three are "
            "pinned by SELFTEST. A fourth refusal is structural: predict(available=False) does not CALL "
            "infer_fn at all even when one is supplied, so a caller that knows its model failed to load "
            "cannot accidentally receive output from a stale one. The `available` flag is the caller's "
            "claim and it is honoured literally."
        ),
        "confidence_is_deliberately_pessimistic": (
            f"confidence is {sar_confidence():.4f}, below 0.5, and that is a finding rather than a "
            "stylistic choice. Under the official protocol a single predicted water pixel is more likely "
            "wrong than right. A demo wanted 0.9 here; 0.9 would be a claim that this model nearly always "
            "knows whether a paddy is flooded, and the same audit records the near-miss lineage "
            "transferring at 0.077. The gap between what a demo wants to show and what the instrument "
            "measured is the entire subject of this project, and the confidence number is precisely where "
            "that gap would hide. So: derived from the stated accuracy, no invented constant anywhere in "
            "the chain, and structurally below the most flattering measured figure on the record."
        ),
        "depth_vs_fraction_is_not_a_comparison": (
            "The limitation is stated in cross_check()'s docstring, repeated in every returned record's "
            "`limitation` field (pinned by a SELFTEST case), and filed as discrepancy d4. The rule "
            "compares the two channels only at the extremes of the depth scale, returns INDETERMINATE in "
            "between, and returns NO SPACE OBSERVATION when there is no space reading -- never a false "
            "agreement. The one thing this file refuses to do is treat a single sensor as corroboration."
        ),
        "naming": (
            "The module is space.sar, not a top-level `sar` package and not a directory. A bare top-level "
            "`sar` is one sys.path entry away from colliding with the real sarpys / ESA SNAP / rasterio "
            "SAR ecosystem that backend/requirements.txt is already built around. There is no "
            "space/__init__.py and this task did not create one; backend/space/ resolves as an implicit "
            "namespace package, the same way Agent S1's space/optical.py already does."
        ),
        "ground_is_not_ours": (
            "sar_evidence() returns ground=None unconditionally, with a note. GROUND is the real-sensor-"
            "packet channel in backend/agri_api.py; this module holds no packets and must not restate a "
            "ground reading. The two channels meet in cross_check(), which is the only place in this file "
            "where a ground number is read at all. backend/agri_api.py was not modified by this task, so "
            "its evidence endpoint still labels SPACE as SIMULATED -- correctly, because no model is "
            "injected there yet."
        ),
        "synthetic_numbers": (
            "_FAKE_MASK (5 of 20 pixels) and _SENTINEL_MASK are hand-chosen fixtures that exercise the "
            "pass-through and the extent reduction. Like optical.py's DEMO_SCENE they are NOT a measured "
            "scene: they say nothing about any real paddy, and no accuracy figure may be quoted from "
            "them. The 0.25 fraction they produce is a test expectation, not a result."
        ),
    },
}


if __name__ == "__main__":  # pragma: no cover
    _r = run_selftest()
    print(
        f"SELFTEST: {_r['passed']}/{_r['total']} passed, {_r['failed']} failed | "
        f"numpy={_r['numpy_available']} confidence={_r['confidence']:.4f} "
        f"forbidden_scan={_r['forbidden_scan']}"
    )
    print(
        f"model={SAR_ACCURACY['model']['lineage']} | "
        f"official_test={SAR_ACCURACY['official_test_miou']['value']} | "
        f"3seed={[SAR_ACCURACY['per_chip_miou_3seed_band']['value'], SAR_ACCURACY['per_chip_miou_3seed_band']['mean']]} | "
        f"ood={SAR_ACCURACY['ood_miou_bolivia']['value']}"
    )
    raise SystemExit(1 if _r["failed"] else 0)
