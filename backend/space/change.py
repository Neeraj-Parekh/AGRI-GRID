"""
AGRI-GRID -- temporal change detection for the SPACE half of the evidence layer.

OWNER: Agent S3 (Change Detection / SPACE). This swarm task assigns EXACTLY ONE
file to Agent S3. Do not create, edit, rename or delete any other file from this
task. Specifically do not touch: backend/agri_api.py, backend/verify_round2.py,
backend/anomaly_detector.py, backend/wqi_classifier.py, backend/stacked_ensemble.py,
backend/requirements.txt, backend/space/optical.py (Agent S1's),
backend/space/sar.py (Agent S2's), or anything under frontend/ (Agents A/B/C).
This module IMPORTS NOTHING from the rest of the project and nothing in the
project imports it yet, so there is no import contract to break in either
direction. There is no `space/__init__.py` and this task did not create one;
`backend/space/` resolves as an implicit namespace package, the same way
optical.py and sar.py already do.

WHY THIS FILE EXISTS (the upstream directory is empty)
  documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 2, the lineage table,
  records the state of the owner's 51 GB tree one row at a time and marks
  exactly one row as needing to be written:

      | `change_detection/` | **empty directory** | -- | must be written |

  That is the whole of the upstream authority: an empty directory. The task brief
  further describes the only thing present under it as a 407-line untested helper
  with a single fixed threshold, no acquisition dates, no per-field aggregation
  and no orbit or season normalisation. I could not re-verify those 407 lines --
  the 51 GB tree is not in this checkout and this file cites nothing from it -- so
  everything below is written from first principles and from the two SIBLING
  MODULES in this directory, and the audit's own four defect names are treated as
  the specification of what was missing:
      - a fixed threshold            -> `k`, per-pixel and robust, default 3.0
      - no acquisition dates        -> `dates` is a REQUIRED positional argument
      - no per-field aggregation    -> `field_mask` and `FieldChange`
      - no orbit/season normalising -> `valid_mask` / NaN, `match_dates`
  PLAN-CYCLE5-REALITY-LOGIC.md section 3, the open-source decision table, reaches
  the same conclusion from the other end. Its "Temporal change detection" row
  reads: MintPy is the only maintained S1 machinery, but it is InSAR deformation,
  the backscatter module is gone, and it is GPL-3.0; "for dB on co-registered GRD,
  nothing maintained exists. Cheaper and more controllable to write." So there was
  nothing to adopt and this file is the write.

WHAT THIS IS FOR
  Ground sensors tell you the water level at a point. Satellite imagery tells you
  the wet area from space. Neither answers the question the farmer actually asks,
  which is the only question worth asking: is this field WETTER or DRIER than it
  was? That is a temporal question and this file is the only part of SPACE that
  answers a temporal question. Agent S1 made the optical half real (indices on
  pixels), Agent S2 made the SAR half real (segmentation + the evidence record);
  this is the half where two dates meet.

THE ONE RULE THAT MATTERS
  An unmeasured pixel is NEVER a zero. A field with no valid pixels returns
  status `NO DATA` and direction `NO DATA` -- it is never allowed to report
  `NO CHANGE`. That is the load-bearing distinction in this entire file, because
  "the field is unchanged" and "we could not see the field" are different
  sentences, and a broken orbit file produces the second one. If the only thing
  this module did were report `NO CHANGE` for an invisible field, it would be a
  machine for confidently telling farmers their flooded field is dry. Every NaN
  rule and every `NO DATA` branch below exists to make that failure impossible.

DEPENDENCIES
  numpy only. This file deliberately imports NOTHING from rasterio, GDAL, sarpys,
  ESA SNAP, torch or segmentation_models_pytorch: the upstream preprocessing chain
  lives outside this repository, and this module must not drag a 9.9 GB training
  stack into an API process the way sar.py refuses to. There is no `__init__.py`,
  no network call and no file written. `re` is used only by the accuracy guard.

SOURCE AND CONVENTION REFERENCES
  frontend/src/three/physics.js   the house style for SELFTEST and SOLVER_NOTES
                                   that this file copies (Agent B's file), which
                                   both optical.py and sar.py also copy.
  backend/space/optical.py        Agent S1's. Result objects that carry their own
                                   refusals; every refusal encoded as a NUMBER.
  backend/space/sar.py            Agent S2's. The executable do-not-quote guard,
                                   which this file copies in adapted form.
  documentation/round2/PROMPT-3D-INSTRUMENT.md section 7, HONESTY RULES -- the
                                   rule this module exists to obey: nothing here
                                   is tuned and nothing here is validated, so
                                   nothing here may be quoted as an accuracy.
"""

from __future__ import annotations

import re
import warnings
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple, Union

import numpy as np


@contextmanager
def _nan_reducers_quiet() -> Iterator[None]:
    """
    Silence numpy's all-NaN-slice warnings for the duration of a reduction.

    These warnings are NOT anomalies here -- an all-NaN pixel is exactly the
    NO DATA case this module exists to report, and it arrives precisely because
    the caller supplied NaN for nodata, shadow, layover or a broken orbit. A
    module that prints RuntimeWarnings on import looks like it is complaining
    about a condition it has deliberately decided how to handle. The NaN still
    comes out; only the noise is suppressed.
    """
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore",
            message="All-NaN slice encountered",
            category=RuntimeWarning,
        )
        warnings.filterwarnings(
            "ignore",
            message="Mean of empty slice",
            category=RuntimeWarning,
        )
        warnings.filterwarnings(
            "ignore",
            message="Degrees of freedom <= 0",
            category=RuntimeWarning,
        )
        yield


__all__ = [
    "SENTINEL1_REVISIT_DAYS",
    "IRRIGATION_CYCLE_DAYS",
    "MIN_LOOKS",
    "DB_SCALE",
    "MODIFIED_Z_CONSTANT",
    "MAD_TO_SIGMA",
    "DEFAULT_K",
    "DEFAULT_BASELINE_WINDOW",
    "DEFAULT_MAX_SLACK_DAYS",
    "MIN_BASELINE_DATES",
    "MIN_CHANGED_FRACTION",
    "MIXED_DIRECTION_BAND",
    "STATUS_OK",
    "STATUS_NO_DATA",
    "STATUS_BASELINE",
    "DIRECTION_WETTER",
    "DIRECTION_DRIER",
    "DIRECTION_MIXED",
    "DIRECTION_NO_CHANGE",
    "DIRECTION_NO_DATA",
    "WETTER_IS_NEGATIVE_DB",
    "PADDY_CAVEATS",
    "PADDY_CAVEAT_IDS",
    "ChangeError",
    "FieldChange",
    "DateChange",
    "ChangeResult",
    "linear_to_db",
    "diff_db",
    "match_dates",
    "temporal_baseline",
    "mad_outliers",
    "detect_change",
    "accuracy",
    "_accuracy_claim_scan",
    "SELFTEST",
    "SOLVER_NOTES",
    "run_selftest",
]


# ==========================================================================
# 1. CONSTANTS
# Every number here is a CONVENTION or a GEOMETRIC FACT of the Sentinel-1
# mission. None of them was tuned, and none of them is a measured accuracy for
# this module -- see SOLVER_NOTES.conventions.accuracy_is_none, which says so
# in a form the SELFTEST enforces rather than merely asserts.
# ==========================================================================

# The Sentinel-1 constellation revisit. This is a mission design fact, not a
# choice, and it is the single most important number in this file -- see
# PADDY_CAVEATS["revisit_cannot_see_awd"].
SENTINEL1_REVISIT_DAYS = 12

# The irrigation-cycle length this module is pointed at. Set from the task brief's
# design premise (a 16-day repeat pass), NOT from a field measurement: this
# repository has no field campaign and no irrigation log. Recorded so that the
# arithmetic of the limitation is visible in code rather than only in prose:
#     SENTINEL1_REVISIT_DAYS (12) < IRRIGATION_CYCLE_DAYS (16)
# The consequence is in PADDY_CAVEATS and in match_dates' docstring.
IRRIGATION_CYCLE_DAYS = 16

# Speckle is multiplicative and its statistics depend on the number of looks L:
# the single-look sigma/sigma is about 0.16 in linear power, which is roughly
# 0.7 dB in VV and 1.4 dB in VH. Fewer than MIN_LOOKS independent looks cannot
# be averaged down to a usable noise floor. This is a floor on PREPROCESSING, not
# a threshold this module applies -- it never sees the look count.
MIN_LOOKS = 3

# sigma0 is a POWER backscatter coefficient. Power quantities in decibels use
# 10*log10, not 20*log10. Getting this wrong shifts every value by a factor of
# two in dB and is the first half of the classic bug below.
DB_SCALE = 10.0

# Modified z-score constant. For a normal sample, median(|x - median|) is about
# 0.6745 * sigma, so dividing the deviation by that and multiplying by 0.6745
# gives a quantity with roughly the units of a standard normal score. This is the
# Iglewicz & Hoaglin form and it is the reason `mad_outliers` is not
# (x - mean) / std -- see its docstring.
MODIFIED_Z_CONSTANT = 0.6745

# The inverse, used only to turn a MAD back into a sigma-equivalent SPREAD for
# the per-date uncertainty field. 0.6745 * 1.4826 == 1.0000.
MAD_TO_SIGMA = 1.4826

# Default robust threshold. This is the standard robust-statistics convention for
# a modified z-score (3 is "unusual") and it was NOT tuned: see
# SOLVER_NOTES.conventions.k_is_a_convention. The measured consequence of that
# choice is in SOLVER_NOTES.conventions.mad_tail_inflation, and it is a real one.
DEFAULT_K = 3.0

# Default baseline window, half-open over the time axis: dates [2, 6). Those four
# dates are the reference; every other date is compared against their median.
DEFAULT_BASELINE_WINDOW = (2, 6)

# How far an acquisition may sit from a requested date and still be paired.
DEFAULT_MAX_SLACK_DAYS = 2

# A baseline median needs at least this many valid dates to be worth taking.
MIN_BASELINE_DATES = 2

# Field-level policy: a direction is only reported when at least this fraction
# of the field's VALID pixels are flagged. Without it the detector is unusable,
# and the reason is measured rather than asserted -- see
# SOLVER_NOTES.conventions.mad_tail_inflation. On synthetic single-look Gaussian
# noise at T=8, a bare |z| > 3.0 test flags a median of 17 of 400 pixels per date
# (~4 percent), almost all of them pure speckle, and those flags are split evenly
# between the two directions so they would produce a WETTER-or-DRIER call on
# noise. This fraction is what stops that. It is a POLICY choice, it is
# documented as one in SOLVER_NOTES, and it is NOT a tuned parameter: no
# labelled paddy sequence was ever scored against it.
MIN_CHANGED_FRACTION = 0.10

# If the two direction shares of the flagged pixels differ by no more than this,
# the call is MIXED rather than a coin-flip winner. Policy, not measurement.
MIXED_DIRECTION_BAND = 0.10

STATUS_OK = "OK"
STATUS_NO_DATA = "NO DATA"
STATUS_BASELINE = "BASELINE"

DIRECTION_WETTER = "WETTER"
DIRECTION_DRIER = "DRIER"
DIRECTION_MIXED = "MIXED"
DIRECTION_NO_CHANGE = "NO CHANGE"
DIRECTION_NO_DATA = "NO DATA"

# SIGN CONVENTION, and it is worth one constant because getting it backwards
# would invert the product's headline answer.
#   Water is SMOOTH. A smooth surface reflects specularly, most of the signal
#   goes away from the sensor, and the backscatter that comes back is LOW.
#   A drained paddy is rough, with bunds, cracked mud and a drying canopy that
#   double-bounce, and its backscatter is HIGH.
# So for VV/VH over flooded paddy:
#       delta dB < 0  =>  MORE water  =>  WETTER
#       delta dB > 0  =>  LESS water  =>  DRIER
# The consequence is recorded as PADDY_CAVEATS["canopy_mimics_drying"], and it
# is the reason a DRIER call during canopy growth is not automatically a finding.
WETTER_IS_NEGATIVE_DB = True


# ==========================================================================
# 2. PADDY_CAVEATS
# The domain facts that decide whether a number this file returns means
# anything. Each is a dict with an id so a caller can cite one without quoting a
# sentence, and each says what to do about it rather than only complaining.
# SOLVER_NOTES repeats the load-bearing ones; these are the domain layer.
# ==========================================================================
PADDY_CAVEATS: List[Dict[str, Any]] = [
    {
        "id": "revisit_cannot_see_awd",
        "load_bearing": True,
        "caveat": (
            "Sentinel-1 revisits every 12 days at best (12 days is the two-satellite "
            "constellation figure; a single satellite is 12 days too, but the two are "
            "not always phase-aligned, so effective revisit is often worse). Alternate "
            "Wetness and Dryness (AWD) irrigation cycles on paddy run on a scale of "
            "days, not weeks. A satellite pass therefore CANNOT observe an individual "
            "irrigation cycle: it samples an alias of it. Nothing in this module can "
            "fix that, because the information is not in the data."
        ),
        "consequence": (
            "A DRIER call followed 12 days later by WETTER is the EXPECTED signature "
            "of aliasing, not necessarily of a broken irrigation schedule. Do not "
            "report a per-cycle irrigation count from this module; it cannot produce "
            "one."
        ),
        "mitigation": (
            "Use the ground channel for cycle timing -- that is what it is for -- and "
            "use this module for the slower question: is this field wetter or drier "
            "than it was a month ago. If a real answer is needed per cycle, the "
            "requirement is higher revisit (or a sensor that has it), not a better "
            "algorithm on Sentinel-1."
        ),
    },
    {
        "id": "speckle_needs_looks",
        "load_bearing": True,
        "caveat": (
            "SAR imagery is speckle: coherent interference between scatterers within "
            "a resolution cell, with a distribution whose width depends on the number "
            "of independent looks L. Single-look sigma/sigma is about 0.16 in linear "
            "power, roughly 0.7 dB in VV and 1.4 dB in VH. That noise is of the same "
            "order as the change being looked for."
        ),
        "consequence": (
            "Fewer than MIN_LOOKS (3) independent looks does not give a usable noise "
            "floor, and a single-look stack will report change where there is only "
            "speckle. MEASURED ON THIS MODULE, on synthetic single-look Gaussian "
            "noise with T=8 and k=3.0, a bare |z| > 3.0 test flags a median of 17 of "
            "400 pixels per date -- about 4 percent -- with no change present at all."
        ),
        "mitigation": (
            "Multi-look the data BEFORE calling this module: burst-mode averaging (3, "
            "5 or 7 bursts) or multi-temporal averaging over a stable window, so that "
            "L >= 3. The upstream chain already does Gamma-MAP despeckling. CRITICAL "
            "AND EASY TO GET WRONG: averaging looks does NOT reduce the false-positive "
            "RATE of a z-score threshold, because a z-score is scale-invariant -- the "
            "measured rate was identical at 1.0 dB and at 0.35 dB of noise. Averaging "
            "reduces how much change is RESOLVABLE, not how often the test misfires. "
            "Only MIN_CHANGED_FRACTION and the k choice control the false-positive rate."
        ),
    },
    {
        "id": "canopy_mimics_drying",
        "load_bearing": True,
        "caveat": (
            "Rice canopy grows. A taller, denser canopy adds volume scattering and "
            "double-bounce between stems and the water surface, which INCREASES "
            "backscatter. Because WETTER is a NEGATIVE dB change (WETTER_IS_NEGATIVE_DB), "
            "a canopy-driven increase in backscatter is reported as DRIER."
        ),
        "consequence": (
            "A DRIER call during the growing season may be canopy, not water, and "
            "nothing in this module can tell the two apart -- that would need a "
            "crop-stage model, which does not exist here. Early in the season a DRIER "
            "call is more likely drainage; late, it is at least as likely canopy."
        ),
        "mitigation": (
            "Only compare dates within the same growth stage, and never present a "
            "DRIER call in-season as evidence that water was removed. Cross-check "
            "against the ground sensor; the canopy does not change the water level."
        ),
    },
    {
        "id": "mud_and_bund_geometry",
        "load_bearing": False,
        "caveat": (
            "A drained paddy is not bare soil. Field bunds, cracked mud and residue "
            "form a rough surface whose backscatter depends on soil moisture, crack "
            "geometry and residue, and a bund is a real geometric edge that casts "
            "shadow and lays over. Narrow fields are a large fraction of bund and "
            "shadow, not of the crop."
        ),
        "consequence": (
            "The changed fraction within a small or narrow field is dominated by its "
            "edges, so a large changed fraction may describe the bund, not the water. "
            "Slant-range and layover geometry also distort the pixel footprint, so "
            "'one pixel' is not 'one square metre of this field'."
        ),
        "mitigation": (
            "Erode the field mask by the layover/shadow tolerance before aggregating, "
            "so edge pixels cannot carry a small field's verdict, and report the "
            "changed fraction with n_valid beside it (this module always does)."
        ),
    },
    {
        "id": "needs_radiometric_terrain_correction",
        "load_bearing": True,
        "caveat": (
            "Differencing backscatter only means something on co-registered, "
            "radiometrically terrain-corrected, terrain-normalised dB. Uncorrected "
            "GRD carries range-dependent incidence angle and terrain slope effects "
            "that are LARGER than a real irrigation change, and two dates at "
            "different incidence angles differ for geometric reasons alone."
        ),
        "consequence": (
            "This module performs NO orbit correction, NO co-registration, NO "
            "terrain correction and NO normalisation. Fed uncorrected data it will "
            "return confident, well-formed, meaningless numbers -- the failure mode "
            "this file's own SOLVER_NOTES is written to prevent."
        ),
        "mitigation": (
            "Supply RTC-corrected, co-registered, terrain-normalised dB (the upstream "
            "chain is MIT and unit-tested and does this). This module's contract is "
            "that the caller has already done it."
        ),
    },
    {
        "id": "zero_valid_is_not_stable",
        "load_bearing": True,
        "caveat": (
            "A field can have no valid pixels: the orbit file is missing, the swath "
            "does not cover it, the acquisition failed calibration, or every pixel is "
            "shadow or layover."
        ),
        "consequence": (
            "If an invisible field were allowed to report NO CHANGE, this module would "
            "be a machine for telling a farmer their flooded field is dry. That is why "
            "status NO DATA exists and why direction is set to NO DATA, never NO CHANGE, "
            "when n_valid is zero."
        ),
        "mitigation": (
            "Always render the status alongside the direction, and treat NO DATA as an "
            "alert about the data pipeline, never as a reading about the field."
        ),
    },
]

PADDY_CAVEAT_IDS: Tuple[str, ...] = tuple(c["id"] for c in PADDY_CAVEATS)


# ==========================================================================
# 3. THE ACCURACY GUARD
# There is no accuracy figure for this module. That is not modesty, it is the
# situation: there is no validation set, no labelled paddy time series, no
# co-registered archive and no scored prediction anywhere in this repository or
# in the upstream tree. sar.py's do_not_quote guard refuses one specific stale
# number; this one is broader, because here the forbidden thing is the CATEGORY.
# It is executable rather than decorative: it reads this file's own source at
# import and fails the SELFTEST if any line assigns a decimal number to an
# accuracy word. A guard nobody runs is a comment.
# ==========================================================================

ACCURACY: None = None
"""This module's accuracy. It is None because there is none. See SOLVER_NOTES."""


def accuracy() -> None:
    """
    This module's accuracy figure: None, always, by design.

    sar.py exposes `sar_confidence()` as a FUNCTION rather than a constant so
    that the number in the record, the number in SOLVER_NOTES and the number the
    SELFTEST asserts provably cannot drift apart. This is the same move with the
    opposite payoff: there is no number to drift, and the only way to produce one
    later is to change this function in the open. Callers that want to print an
    accuracy for a change result must print None and be visibly wrong.
    """
    return ACCURACY


# Only an EXPLICIT ASSIGNMENT counts: an accuracy word, then a colon or an equals
# sign, then a decimal number. That is deliberately narrower than a bare word
# search, because "modified z-score of 0.6745" and "a p90 of 0.32" are legitimate
# statistics in this file and must not trip the guard. The illustrative examples
# are written here WITHOUT the literal pattern so that this guard does not catch
# its own documentation -- the same reason sar.py splits its forbidden literal in
# two halves. That this happened once during development is the guard working: it
# found a decimal next to the word "accuracy" in this file, which is exactly the
# thing it exists to prevent.
_ACCURACY_CLAIM_RE = re.compile(
    r"(?i)\b(?:accuracy|precision|recall|f1|iou)\b\s*[:=]\s*[-+]?\d+(?:\.\d+)?"
)


def _read_own_source() -> Optional[str]:
    """
    This file's own text, or None if it cannot be read.

    Reading the file is what makes the guard executable. If the source cannot be
    read the scan returns a sentinel that FAILS the SELFTEST, because "the guard
    could not run" must never be indistinguishable from "the guard passed".
    (Same rule, same shape as sar.py::_read_own_source.)
    """
    try:
        path = globals().get("__file__")
        if not path:
            return None
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    except Exception:  # noqa: BLE001 - any read failure is a failed guard
        return None


def _accuracy_claim_scan() -> Dict[str, Any]:
    """
    Count lines in this file that assign a decimal number to an accuracy word.

    Returns a dict; the SELFTEST asserts `offending == 0` and `readable is
    True`. An unreadable source is reported as `offending == -1`, which cannot
    pass.
    """
    src = _read_own_source()
    if src is None:
        return {
            "readable": False,
            "offending": -1,
            "lines": [],
            "note": "own source unreadable -- guard NOT verified, reported as failure",
        }
    offending = [
        i + 1
        for i, line in enumerate(src.splitlines())
        if _ACCURACY_CLAIM_RE.search(line)
    ]
    return {"readable": True, "offending": len(offending), "lines": offending}


# ==========================================================================
# 4. DECIBELS
# THE FORMULA, and the bug this file is built around:
#     linear sigma0 MUST be converted with 10*log10(sigma0) FIRST,
#     and ONLY THEN differenced.
# Differencing in LINEAR units is a classic and silent bug. It returns a
# plausible number of the wrong units that is often the wrong SIGN, because
# backscatter spans orders of magnitude and subtraction is not preserved under
# the log transform. Concretely, if A doubles in linear power, that is
# 10*log10(2) = +3.01 dB, but the linear difference is +0.10. Any downstream
# threshold calibrated in dB applied to a linear difference is meaningless.
# SELFTEST case (i) pins exactly this, on numbers chosen so the two answers are
# obviously different.
# ==========================================================================


def linear_to_db(sigma_linear: Any) -> np.ndarray:
    """
    Linear sigma0 (backscatter POWER coefficient) -> dB, via 10*log10.

    sigma0 is a power quantity, so the decibel scale is 10*log10 and NOT
    20*log10 -- the latter belongs to amplitude. Pixels at or below zero linear
    backscatter are physically impossible and return NaN, never -inf and never 0.

    Call this BEFORE any differencing. See the section header above.
    """
    x = np.asarray(sigma_linear, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        out = np.where(x > 0.0, DB_SCALE * np.log10(x), np.nan)
    return np.where(np.isfinite(out), out, np.nan)


def diff_db(
    a_db: Any,
    b_db: Any,
    *,
    valid_mask: Optional[Any] = None,
) -> np.ndarray:
    """
    Backscatter difference in dB, `a_db - b_db`.

    BOTH ARGUMENTS MUST ALREADY BE IN dB. This function does not convert them,
    because silently converting a value that is already in dB is how a 10*log10
    bug hides: it would produce a finite number and nobody would look again. Use
    linear_to_db() at the boundary and pass dB in here.

        delta_dB = a_db - b_db

    Signs (see WETTER_IS_NEGATIVE_DB): negative means MORE water (WETTER),
    positive means LESS water (DRIER).

    PARAMETERS
      a_db, b_db : array_like
          Co-registered dB backscatter for the later and earlier date.
      valid_mask : optional array_like of bool
          Pixels that are actually usable. Everything the SAR scene flags as
          unusable belongs here: out of orbit, nodata at the swath edge, radar
          shadow, layover, and any failure of the orbit file. Those pixels are
          returned as NaN.

    RETURNS
      float ndarray, NaN wherever the pixel is not valid or either input is
      non-finite. NEVER 0.0 for an unmeasured pixel: 0.0 dB means "identical to
      the other date", which is a measurement, and handing that to a field
      summary is how an invisible field gets reported as stable.

    The comparison is exact, so `diff_db(x, x)` is exactly 0.0 everywhere x is
    finite (SELFTEST case g).
    """
    a = np.asarray(a_db, dtype=float)
    b = np.asarray(b_db, dtype=float)
    with np.errstate(invalid="ignore"):
        out = a - b
    # An input that was never measured cannot yield a measured difference.
    out = np.where(np.isfinite(a) & np.isfinite(b), out, np.nan)
    if valid_mask is not None:
        mask = np.asarray(valid_mask, dtype=bool)
        out = np.where(mask, out, np.nan)
    return np.where(np.isfinite(out), out, np.nan)


# ==========================================================================
# 5. DATES
# `dates` is a REQUIRED argument everywhere in this file, and that is the point.
# A dB difference with no acquisition date on it is a number with no weather
# attached, no season attached and no irrigation schedule attached, and it cannot
# be compared to anything, including the previous one.
# ==========================================================================

_DateLike = Union[str, date, datetime, np.datetime64]

# date(1970, 1, 1).toordinal(), the bridge between numpy's days-since-epoch and
# date.toordinal()'s days-since-0001-01-01.
_UNIX_EPOCH_ORDINAL = 719163


def _to_ordinal(value: _DateLike) -> int:
    """
    Any accepted date spelling -> proleptic-Gregorian day number.

    Accepts ISO strings ('2026-09-30'), datetime.date, datetime.datetime and
    np.datetime64. Raises ChangeError on anything else rather than guessing --
    a wrong date silently paired is worse than a refusal.
    """
    if isinstance(value, datetime):
        return value.date().toordinal()
    if isinstance(value, date):
        return value.toordinal()
    if isinstance(value, np.datetime64):
        if np.isnat(value):
            raise ChangeError("BAD_DATE", f"not a real date: {value!r}")
        # np.datetime64 counts DAYS SINCE THE UNIX EPOCH (1970-01-01) while
        # date.toordinal() counts days since 0001-01-01. Comparing the two
        # without this offset is an off-by-719163-days bug that makes every
        # np.datetime64 target look 1970 years away and return None. Caught by
        # exercising this branch against a known-present acquisition.
        return (
            int(value.astype("datetime64[D]").astype("int64"))
            + _UNIX_EPOCH_ORDINAL
        )
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip()).toordinal()
        except ValueError as exc:
            raise ChangeError(
                "BAD_DATE", f"cannot parse date {value!r}: expected ISO YYYY-MM-DD"
            ) from exc
    raise ChangeError(
        "BAD_DATE",
        f"unsupported date type {type(value).__name__}: expected ISO string, "
        f"datetime.date, datetime.datetime or np.datetime64",
    )


def match_dates(
    dates: Sequence[_DateLike],
    target: _DateLike,
    *,
    max_slack_days: int = DEFAULT_MAX_SLACK_DAYS,
) -> Optional[int]:
    """
    Index of the acquisition closest to `target` within `max_slack_days`, else
    None. This is nearest-observable pairing for a time series.

    A pair further apart than the slack is NOT returned with a warning and NOT
    returned as the nearest thing available. It returns None, because the caller
    asked for a date and this is the honest answer to that question: there was
    no observation of it. Returning the nearest acquisition regardless would let
    a 40-day gap pass as a 2-day match, which is how a change detector ends up
    reporting "weekly" change from fortnightly data.

    Ties (two acquisitions equidistant from the target) resolve to the EARLIER
    index, so the result is deterministic and does not depend on acquisition
    ordering luck.

    THE LIMITATION THIS FUNCTION CANNOT REMOVE, stated where it is implemented:
    Sentinel-1's revisit is SENTINEL1_REVISIT_DAYS = 12 days. An irrigation cycle
    on paddy is shorter than that -- the design premise for this module is
    IRRIGATION_CYCLE_DAYS = 16, and real AWD practice is faster still. So there
    is NO slack value, however large, that recovers per-cycle observation from a
    Sentinel-1 series: if max_slack_days exceeds the revisit interval the pairing
    stops meaning 'the same observation' and starts meaning 'some other date',
    which is a worse failure than returning None. max_slack_days here is for
    small scheduling offsets (a ground visit to pair against), not for widening
    the revisit. See PADDY_CAVEATS["revisit_cannot_see_awd"].
    """
    if not isinstance(max_slack_days, (int, float)) or max_slack_days < 0:
        raise ChangeError(
            "BAD_SLACK", f"max_slack_days must be a non-negative number, got {max_slack_days!r}"
        )
    ordinals = [_to_ordinal(d) for d in dates]
    if not ordinals:
        return None
    tgt = _to_ordinal(target)
    best_idx: Optional[int] = None
    best_delta: Optional[int] = None
    for i, o in enumerate(ordinals):
        delta = abs(o - tgt)
        if best_delta is None or delta < best_delta:
            best_idx, best_delta = i, delta
    if best_idx is None or best_delta is None or best_delta > max_slack_days:
        return None
    return best_idx


# ==========================================================================
# 6. ROBUST PER-PIXEL STATISTICS
# Median/MAD, not mean/std, throughout. The reason is specific and not
# stylistic: speckle is neither Gaussian nor small, and more importantly the
# quantity being estimated -- the baseline -- is contaminated BY the very
# change we are trying to find. A mean and a standard deviation are both dragged
# by a step change, so the pixel that changed most is the pixel whose threshold
# moved most, and it can hide itself. The median and the MAD have a 50 percent
# breakdown point: a minority of contaminated samples cannot move them.
# ==========================================================================


def temporal_baseline(series: Any, *, method: str = "median") -> np.ndarray:
    """
    Per-pixel reference level of a time series, computed along the TIME axis.

      series : array_like, shape (T, ...) -- typically (T, H, W) dB
      method : 'median' (default) or 'mean'

    Returns shape series.shape[1:]. NaN-aware: a pixel that was never measured
    at any date returns NaN, and a pixel measured on some dates uses only those
    dates. An all-NaN pixel returns NaN, never 0.0.

    'median' is the default and 'mean' exists only so a caller can demonstrate
    the contamination for themselves. It is not recommended for this data.
    """
    arr = np.asarray(series, dtype=float)
    if arr.ndim == 0:
        raise ChangeError("BAD_SHAPE", f"series must have a time axis, got a 0-d array")
    if method not in ("median", "mean"):
        raise ChangeError(
            "BAD_METHOD", f"method must be 'median' or 'mean', got {method!r}"
        )
    reducer = np.nanmedian if method == "median" else np.nanmean
    with _nan_reducers_quiet(), np.errstate(invalid="ignore"):
        out = reducer(arr, axis=0)
    return np.where(np.isfinite(out), out, np.nan)


def mad_outliers(series: Any, *, k: float = DEFAULT_K, axis: int = 0) -> np.ndarray:
    """
    Modified z-score of every element of `series` against its own robust centre
    and spread, computed along `axis` (default 0, the time axis).

        z = 0.6745 * (x - median) / MAD

    which is the Iglewicz & Hoaglin modified z-score. It is the correct
    outlier score for speckle because the median and the MAD are not themselves
    moved by the outliers they are meant to be measuring.

    `axis=None` treats the whole array as one sample set, which is what the
    field-level direction call uses.

    MAD == 0 -- THE CASE THAT MATTERS
      A pixel whose values are all identical has MAD == 0, and the textbook
      formula divides by it. Two sub-cases, handled differently on purpose:

        - the element EQUALS the median (nothing changed): the score is exactly
          0.0. Not NaN, not inf. An all-identical pixel is the "nothing is
          happening" case and it must read as a clean 0.0 so it can never be
          confused with an unmeasured pixel. SELFTEST case (e) pins this.

        - the element DIFFERS from the median (something DID change, in a
          stack that is otherwise identical): the score falls back to the mean
          absolute deviation, a second non-zero scale estimate, so the change is
          still reported. This fallback is not a nicety -- it is what makes a
          clean step change detectable at all, because a synthetic step leaves
          most of the series identical and MAD exactly zero. Without it the
          primary change-detection test would return "nothing changed" on a
          perfect step.

      If no scale can be estimated at all, the score is 0.0 for finite elements
      and NaN for non-finite ones. It is NEVER NaN or inf merely for having a
      zero spread.

    A non-finite INPUT yields NaN at that element, always -- an unmeasured date
    is NaN, not 0.0. (This was a real bug during development: an all-NaN date
    slice scored 0.0 through the naive `where(scale > 0, z, 0.0)` form and
    would have reported an invisible date as confidently unchanged.)

    `k` is NOT USED HERE and is accepted only so the signature matches the
    detector's; the raw score is returned and the caller thresholds it. k is not
    part of the score's definition.
    """
    arr = np.asarray(series, dtype=float)
    if arr.ndim == 0:
        raise ChangeError("BAD_SHAPE", f"series must have at least one axis, got a 0-d array")
    with _nan_reducers_quiet(), np.errstate(invalid="ignore"):
        median = np.nanmedian(arr, axis=axis, keepdims=True)
        deviation = arr - median
        absolute = np.abs(deviation)
        mad_median = np.nanmedian(absolute, axis=axis, keepdims=True)
        mad_mean = np.nanmean(absolute, axis=axis, keepdims=True)
        # Fallback ladder: a scale estimate is better than a division by zero.
        scale = np.where(mad_median > 0.0, mad_median, mad_mean)
        z = MODIFIED_Z_CONSTANT * deviation / scale
    # A finite deviation with no estimable scale is a true zero, not a refusal.
    # A non-finite deviation is unmeasured and is NaN, never 0.
    z = np.where(
        np.isfinite(deviation) & (scale > 0.0),
        z,
        np.where(np.isfinite(deviation), 0.0, np.nan),
    )
    return z


# ==========================================================================
# 7. FIELD AND RESULT OBJECTS
# The shape follows sar.py::SarResult: a dataclass with an `as_dict()` that is
# JSON-serialisable and that SUMMARISES any array rather than embedding it,
# because a raster has no business inside a JSON evidence record. Every field
# that can be unknown says so with an explicit sentinel (`None`, `NO DATA`)
# instead of a plausible number.
# ==========================================================================


class ChangeError(Exception):
    """A refusal to compute. Carries the machine-readable reason."""

    def __init__(self, code: str, message: str, **extra: Any) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.extra = extra

    def as_dict(self) -> Dict[str, Any]:
        d = {"code": self.code, "message": self.message}
        d.update(self.extra)
        return d


@dataclass
class FieldChange:
    """
    One field's change verdict on ONE date.

    `status` is one of STATUS_OK, STATUS_NO_DATA, STATUS_BASELINE.
      - STATUS_OK        the field had valid pixels and was scored.
      - STATUS_BASELINE  this date is part of the reference window, so it is not
                         evidence of change -- it IS the evidence. Never scored.
      - STATUS_NO_DATA   the field had ZERO valid pixels. Direction is
                         DIRECTION_NO_DATA and never DIRECTION_NO_CHANGE.

    `uncertainty_db` is a ROBUST SPREAD, NOT a calibrated error bar. It is the
    field median of the per-pixel baseline scatter (1.4826 * MAD of the baseline
    dates), i.e. the noise floor the change was judged against: a change smaller
    than this is not resolvable from this stack. It does NOT include orbit error,
    radiometric calibration error, terrain-correction residual, co-registration
    error, incidence-angle differences between dates, or any systematic bias,
    and no confidence interval may be built from it. See
    SOLVER_NOTES.mustNotDisplay.uncertainty_is_not_an_error_bar.
    """

    field_id: str
    status: str
    direction: str
    n_valid: int = 0
    n_changed: int = 0
    changed_fraction: Optional[float] = None
    delta_db_median: Optional[float] = None
    uncertainty_db: Optional[float] = None
    dates_in_baseline: List[str] = field(default_factory=list)
    reason: Optional[str] = None

    def as_dict(self) -> Dict[str, Any]:
        return {
            "fieldId": self.field_id,
            "status": self.status,
            "direction": self.direction,
            "nValid": self.n_valid,
            "nChanged": self.n_changed,
            "changedFraction": self.changed_fraction,
            "deltaDbMedian": self.delta_db_median,
            "uncertaintyDb": self.uncertainty_db,
            "datesInBaseline": list(self.dates_in_baseline),
            "reason": self.reason,
        }


@dataclass
class DateChange:
    """Every field's verdict for one acquisition date."""

    date: str
    index: int
    status: str
    is_baseline: bool
    delta_db_median_scene: Optional[float] = None
    n_valid_scene: int = 0
    fields: List[FieldChange] = field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        return {
            "date": self.date,
            "index": self.index,
            "status": self.status,
            "isBaseline": self.is_baseline,
            "deltaDbMedianScene": self.delta_db_median_scene,
            "nValidScene": self.n_valid_scene,
            "fields": [f.as_dict() for f in self.fields],
        }

    def field(self, field_id: str) -> Optional[FieldChange]:
        for f in self.fields:
            if f.field_id == field_id:
                return f
        return None


@dataclass
class ChangeResult:
    """
    The whole call: per-date, per-field verdicts, plus the arrays they came from.

    The arrays are kept on the object (as attributes) and SUMMARISED in
    as_dict(); they are not serialised. status is STATUS_NO_DATA only when NO
    field had a single valid pixel on any date, which is a pipeline failure, and
    it is reported rather than smoothed over.
    """

    status: str
    dates: List[str] = field(default_factory=list)
    baseline_indices: List[int] = field(default_factory=list)
    per_date: List[DateChange] = field(default_factory=list)
    delta_db: Optional[np.ndarray] = None
    z: Optional[np.ndarray] = None
    changed: Optional[np.ndarray] = None
    uncertainty_db: Optional[np.ndarray] = None
    k: float = DEFAULT_K
    min_changed_fraction: float = MIN_CHANGED_FRACTION
    n_fields: int = 0
    notes: List[str] = field(default_factory=list)

    @property
    def has_data(self) -> bool:
        return self.status == STATUS_OK

    def direction_series(self, field_id: str) -> List[str]:
        """Directions for one field across the whole series, in date order."""
        return [
            (d.field(field_id).direction if d.field(field_id) else DIRECTION_NO_DATA)
            for d in self.per_date
        ]

    def as_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "hasData": self.has_data,
            "dates": list(self.dates),
            "baselineIndices": list(self.baseline_indices),
            "k": self.k,
            "minChangedFraction": self.min_changed_fraction,
            "nFields": self.n_fields,
            "accuracy": accuracy(),
            "deltaDb": None if self.delta_db is None else "<array: see delta_db>",
            "z": None if self.z is None else "<array: see z>",
            "changed": None if self.changed is None else "<array: see changed>",
            "uncertaintyDb": None
            if self.uncertainty_db is None
            else "<array: see uncertainty_db>",
            "perDate": [d.as_dict() for d in self.per_date],
            "notes": list(self.notes),
        }


# ==========================================================================
# 8. detect_change
# The main entry point.
#
# METHOD, in the order it runs:
#   1. Baseline = per-pixel median of stack_db[lo:hi] (NaN-aware).
#   2. For every date NOT in the baseline window, delta_dB = stack - baseline.
#   3. Robust z of every pixel against ITS OWN history (mad_outliers, time axis).
#      Per-pixel over time, not across space: a change is a temporal anomaly of a
#      pixel, and the field's own spatial contrast is field heterogeneity, not
#      change.
#   4. Per date, per field, over VALID pixels only:
#        n_changed         = pixels with |z| > k
#        changed_fraction  = n_changed / n_valid
#        direction         = from the sign of the flagged deltas
#        uncertainty_db    = field median of the per-pixel baseline spread
#      No valid pixels -> STATUS_NO_DATA and direction NO DATA.
# ==========================================================================


def _normalise_fields(field_mask: Optional[Any], shape: Tuple[int, int]) -> List[Tuple[str, np.ndarray]]:
    """
    Turn the caller's field_mask into [(field_id, boolean spatial mask), ...].

      None        -> one field 'all' covering the whole scene
      bool array  -> one field 'all' covering only the True pixels
      int array   -> one field per distinct non-negative label; NEGATIVE LABELS
                     ARE NODATA and are excluded, which is the convention a
                     rasterio-style mask uses for "not a field".

    Negative labels are excluded rather than becoming a field of their own,
    because a nodata pixel is not a field with nothing in it; it is not a field.
    """
    if field_mask is None:
        return [("all", np.ones(shape, dtype=bool))]
    fm = np.asarray(field_mask)
    if fm.shape != shape:
        raise ChangeError(
            "BAD_FIELD_MASK",
            f"field_mask shape {fm.shape} does not match the stack's spatial shape {shape}",
        )
    if fm.dtype == bool:
        return [("all", fm.copy())]
    if not np.issubdtype(fm.dtype, np.integer):
        # A float mask has no meaningful -1 nodata sentinel; refuse rather than
        # silently round a 3.7 into label 3.
        raise ChangeError(
            "BAD_FIELD_MASK",
            f"field_mask must be bool or integer (label) array, got dtype {fm.dtype}",
        )
    out: List[Tuple[str, np.ndarray]] = []
    for label in sorted(int(v) for v in np.unique(fm) if int(v) >= 0):
        out.append((f"field_{label}", fm == label))
    if not out:
        raise ChangeError(
            "BAD_FIELD_MASK",
            "field_mask contains no non-negative label, so it names no field at all",
        )
    return out


def _direction_from_deltas(
    deltas: np.ndarray, n_valid: int, k: float, min_changed_fraction: float
) -> Tuple[str, float, int, str]:
    """
    Direction for one field on one date.

    `deltas` must be the ALREADY-FLAGGED deltas for that field, so the flagged
    count is their length and is not passed separately.

    Returns (direction, changed_fraction, n_changed, reason).

    The MIXED rule is a documented POLICY, not a measurement: if the two
    directional shares of the flagged pixels are within MIXED_DIRECTION_BAND of
    each other the field is called MIXED rather than resolved by a coin flip.
    """
    n_changed = int(np.size(deltas))
    fraction = n_changed / float(n_valid) if n_valid else 0.0
    if n_changed == 0 or fraction < min_changed_fraction:
        return (
            DIRECTION_NO_CHANGE,
            fraction,
            n_changed,
            f"changed fraction below the policy threshold "
            f"min_changed_fraction={min_changed_fraction}",
        )
    wetter_share = float(np.count_nonzero(deltas < 0.0)) / float(n_changed)
    drier_share = float(np.count_nonzero(deltas > 0.0)) / float(n_changed)
    if abs(wetter_share - drier_share) <= MIXED_DIRECTION_BAND:
        return (
            DIRECTION_MIXED,
            fraction,
            n_changed,
            f"directional shares within MIXED_DIRECTION_BAND={MIXED_DIRECTION_BAND}",
        )
    # WETTER_IS_NEGATIVE_DB: negative delta dB is MORE water.
    direction = DIRECTION_WETTER if wetter_share > drier_share else DIRECTION_DRIER
    return (
        direction,
        fraction,
        n_changed,
        f"flagged at |modified z| > {k}",
    )


def detect_change(
    dates: Sequence[_DateLike],
    stack_db: Any,
    field_mask: Optional[Any] = None,
    *,
    baseline_window: Tuple[int, int] = DEFAULT_BASELINE_WINDOW,
    k: float = DEFAULT_K,
    min_changed_fraction: float = MIN_CHANGED_FRACTION,
) -> ChangeResult:
    """
    Change detection over a co-registered Sentinel-1 dB time series.

    PARAMETERS
      dates : sequence of date-likes, length T. REQUIRED, and required to be in
              the same order as the stack's first axis. A change result with no
              dates is not a change result, it is a picture.
      stack_db : array_like, shape (T, H, W)
              dB backscatter, RTC-corrected and co-registered BY THE CALLER --
              see PADDY_CAVEATS["needs_radiometric_terrain_correction"] and
              SOLVER_NOTES.conventions.no_correction_here. Non-finite entries
              are unmeasured pixels (nodata, shadow, layover, bad orbit) and are
              NaN throughout this module.
      field_mask : optional bool or integer label array, shape (H, W). Bool marks
              the one field; integers give one field per non-negative label, with
              negative labels treated as nodata.
      baseline_window : (lo, hi), half-open over time. Those dates form the
              reference. Dates inside it are reported with status BASELINE and
              are never scored as change -- they are the baseline.
      k : robust threshold on the modified z-score. Convention, not tuned.
      min_changed_fraction : field-level policy floor for reporting a direction.

    RETURNS
      ChangeResult. Read `result.per_date[i].fields[j]` for a verdict.

    THE CONTRACT THAT MATTERS MOST
      A field with zero valid pixels returns STATUS_NO_DATA and direction
      NO DATA. It does NOT return NO CHANGE, and it does not return 0.0 for a
      changed fraction. If the orbit file is broken, this module says the field
      is unobserved, because that is what it knows. A single all-NaN date in an
      otherwise good stack is likewise NO DATA for every field on that date, and
      it does not contaminate the other dates.

    Nothing here is validated and nothing here is tuned. `accuracy()` is None and
      that is the honest value; see SOLVER_NOTES.
    """
    stack = np.asarray(stack_db, dtype=float)
    if stack.ndim != 3:
        raise ChangeError(
            "BAD_SHAPE",
            f"stack_db must be (T, H, W); got shape {stack.shape}",
        )
    t, h, w = stack.shape
    if len(dates) != t:
        raise ChangeError(
            "BAD_DATES",
            f"got {len(dates)} dates for a stack with {t} time steps; "
            f"dates must be in stack order, one per step",
        )
    try:
        lo, hi = int(baseline_window[0]), int(baseline_window[1])
    except Exception as exc:  # noqa: BLE001
        raise ChangeError(
            "BAD_WINDOW", f"baseline_window must be a (lo, hi) pair, got {baseline_window!r}"
        ) from exc
    if not (0 <= lo < hi <= t):
        raise ChangeError(
            "BAD_WINDOW",
            f"baseline_window {(lo, hi)} is not a valid half-open range within a "
            f"stack of {t} dates",
        )
    if not (0 < hi - lo >= MIN_BASELINE_DATES):
        raise ChangeError(
            "BAD_WINDOW",
            f"baseline_window of {hi - lo} date(s) is below MIN_BASELINE_DATES="
            f"{MIN_BASELINE_DATES}; a baseline median needs at least that many",
        )
    date_strings = [str(d) for d in dates]
    base_idx = list(range(lo, hi))
    in_baseline = np.zeros(t, dtype=bool)
    in_baseline[base_idx] = True

    fields = _normalise_fields(field_mask, (h, w))
    notes: List[str] = [
        f"no orbit, co-registration, terrain or radiometric correction is applied "
        f"in this module; the caller is assumed to have supplied corrected, "
        f"co-registered dB (PADDY_CAVEATS['needs_radiometric_terrain_correction'])",
        f"k={k} is a robust-statistics convention, not a tuned parameter",
        f"min_changed_fraction={min_changed_fraction} is a field-level policy floor, "
        f"not a tuned parameter",
        f"this module has NO measured accuracy; accuracy() is None by construction",
    ]

    # --- 1. per-pixel baseline reference, NaN-aware -------------------------
    baseline_stack = stack[lo:hi, :, :]
    baseline_median = temporal_baseline(baseline_stack, method="median")
    # Per-pixel robust SPREAD of the baseline dates. This is the noise floor the
    # change is judged against. It is a spread, not an error bar.
    with _nan_reducers_quiet(), np.errstate(invalid="ignore"):
        spread = MAD_TO_SIGMA * np.nanmedian(
            np.abs(baseline_stack - baseline_median[None, :, :]), axis=0
        )
    spread = np.where(np.isfinite(spread), spread, np.nan)

    # --- 2. per-date dB difference against that baseline --------------------
    delta = np.full((t, h, w), np.nan, dtype=float)
    for i in range(t):
        if in_baseline[i]:
            continue  # a baseline date is the reference, not evidence of change
        with np.errstate(invalid="ignore"):
            delta[i] = stack[i] - baseline_median
    delta = np.where(np.isfinite(delta), delta, np.nan)

    # --- 3. robust per-pixel temporal anomaly score -------------------------
    z = mad_outliers(stack, axis=0)
    changed = np.abs(z) > float(k)
    changed = np.where(np.isfinite(z), changed, False)

    result_per_date: List[DateChange] = []
    any_valid_anywhere = False

    for i in range(t):
        scene_valid = int(np.count_nonzero(np.isfinite(delta[i])))
        if in_baseline[i]:
            fields_out = [
                FieldChange(
                    field_id=fid,
                    status=STATUS_BASELINE,
                    direction=DIRECTION_NO_CHANGE,
                    n_valid=0,
                    n_changed=0,
                    changed_fraction=None,
                    delta_db_median=None,
                    uncertainty_db=_field_median(spread, fmask) if np.isfinite(
                        spread
                    ).any() else None,
                    dates_in_baseline=[date_strings[j] for j in base_idx],
                    reason="this date is part of the baseline window and is not scored",
                )
                for fid, fmask in fields
            ]
            result_per_date.append(
                DateChange(
                    date=date_strings[i],
                    index=i,
                    status=STATUS_BASELINE,
                    is_baseline=True,
                    delta_db_median_scene=None,
                    n_valid_scene=0,
                    fields=fields_out,
                )
            )
            continue

        fields_out = []
        for fid, fmask in fields:
            valid = fmask & np.isfinite(delta[i]) & np.isfinite(z[i])
            n_valid = int(np.count_nonzero(valid))
            if n_valid == 0:
                # THE CASE THIS FILE EXISTS FOR. Never NO CHANGE.
                fields_out.append(
                    FieldChange(
                        field_id=fid,
                        status=STATUS_NO_DATA,
                        direction=DIRECTION_NO_DATA,
                        n_valid=0,
                        n_changed=0,
                        changed_fraction=None,
                        delta_db_median=None,
                        uncertainty_db=None,
                        dates_in_baseline=[date_strings[j] for j in base_idx],
                        reason=(
                            "zero valid pixels for this field on this date -- "
                            "unobserved, which is NOT the same as unchanged"
                        ),
                    )
                )
                continue
            any_valid_anywhere = True
            deltas = delta[i][valid]
            flagged = changed[i][valid]
            n_changed = int(np.count_nonzero(flagged))
            frac = n_changed / float(n_valid)
            if n_changed == 0:
                direction = DIRECTION_NO_CHANGE
                reason = "no pixel exceeded the robust threshold"
            else:
                direction, frac, n_changed, reason = _direction_from_deltas(
                    deltas[flagged], n_valid, k, min_changed_fraction
                )
            with np.errstate(invalid="ignore"):
                med_delta = float(np.nanmedian(deltas))
            fields_out.append(
                FieldChange(
                    field_id=fid,
                    status=STATUS_OK,
                    direction=direction,
                    n_valid=n_valid,
                    n_changed=n_changed,
                    changed_fraction=frac,
                    delta_db_median=med_delta if np.isfinite(med_delta) else None,
                    uncertainty_db=_field_median(spread, fmask),
                    dates_in_baseline=[date_strings[j] for j in base_idx],
                    reason=reason,
                )
            )

        with np.errstate(invalid="ignore"):
            scene_med = float(np.nanmedian(delta[i])) if scene_valid else float("nan")
        result_per_date.append(
            DateChange(
                date=date_strings[i],
                index=i,
                status=STATUS_OK if scene_valid else STATUS_NO_DATA,
                is_baseline=False,
                delta_db_median_scene=scene_med if np.isfinite(scene_med) else None,
                n_valid_scene=scene_valid,
                fields=fields_out,
            )
        )

    overall = STATUS_OK if any_valid_anywhere else STATUS_NO_DATA
    if overall == STATUS_NO_DATA:
        notes.append(
            "NO field had a single valid pixel on any scored date: this is a "
            "pipeline or data problem, not a finding about any field"
        )

    return ChangeResult(
        status=overall,
        dates=date_strings,
        baseline_indices=base_idx,
        per_date=result_per_date,
        delta_db=delta,
        z=z,
        changed=changed,
        uncertainty_db=spread,
        k=float(k),
        min_changed_fraction=float(min_changed_fraction),
        n_fields=len(fields),
        notes=notes,
    )


def _field_median(raster: np.ndarray, fmask: np.ndarray) -> Optional[float]:
    """Median of `raster` over `fmask`'s pixels, or None if none are finite."""
    if raster is None:
        return None
    vals = raster[np.isfinite(raster) & fmask]
    if vals.size == 0:
        return None
    with np.errstate(invalid="ignore"):
        out = float(np.median(vals))
    return out if np.isfinite(out) else None


# ==========================================================================
# 9. SELFTEST
# `{name, expected, got, tol}` and the `_close` rule are copied from
# frontend/src/three/physics.js, the house style optical.py and sar.py also use.
# `_close` is re-implemented here rather than imported, because this module
# imports nothing from the project -- a shared test helper is not worth an import
# contract.
#
# Every `got` is a live call evaluated at module load, so IMPORTING THIS FILE IS
# THE TEST RUN. Nothing here is a snapshot of an earlier run.
#
# Refusals are encoded as NUMBERS, not as None, wherever possible, so that a
# runner which coerces None to a float cannot let a returned NaN pass silently.
# Case (h) is the one place a None is the real subject matter, so it is encoded
# as `float(result is None)` -- a 1.0 that has to be produced deliberately.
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

# Eight acquisitions on a 12-day cadence, matching SENTINEL1_REVISIT_DAYS. Hand
# written rather than generated so a reader can check the spacing by eye.
_DATES_8 = [
    "2026-06-04", "2026-06-16", "2026-06-28", "2026-07-10",
    "2026-07-22", "2026-08-03", "2026-08-15", "2026-08-27",
]

# (a) A clean step. Dates 0-5 and 7 sit at -20.0 dB; date 6 drops to -26.0 dB.
# Water is smooth, smooth is specular, specular is LOW backscatter, so a fall in
# dB is MORE water. Exactly one date moves.
_STACK_STEP = np.full((8, 20, 20), -20.0)
_STACK_STEP[6, :, :] = -26.0

# (b) Nothing ever changes. Every pixel every date is the same value.
_STACK_CONST = np.full((8, 20, 20), -20.0)

# (c) Speckle and nothing else: a real Gaussian noise field, SEEDED so the test
# is deterministic. sigma is 1.0 dB, roughly a single-look VV level.
# NOTE WHAT THIS CASE DOES AND DOES NOT PROVE -- see
# SOLVER_NOTES.conventions.mad_tail_inflation. Multi-look averaging does NOT
# reduce the false-positive rate of a z-score threshold, so this case passing at
# one sigma says nothing about a lower sigma. What it proves is that a field-level
# fraction floor makes pure noise stop producing direction calls.
_rng_speckle = np.random.default_rng(20260930)
_STACK_SPECKLE = -20.0 + _rng_speckle.normal(0.0, 1.0, (8, 20, 20))

# (c2) The bad news, pinned as a test: a 15 percent minority of pixels jumping
# +5 dB on ONE date. This is what an uncorrected terrain residual or an orbit
# error looks like -- spatially structured, and large enough to clear the policy
# floor. It produces a DRIER call, which is wrong. That is the failure this file
# exists to make visible, and it is asserted here so nobody removes it believing
# the detector is clean.
_STACK_BURST = np.full((8, 20, 20), -20.0)
_STACK_BURST[6].ravel()[:60] = -15.0

# (f) A field that cannot be seen. Field 1 is entirely NaN on every date.
_STACK_BLIND = np.full((8, 4, 4), -20.0)
_STACK_BLIND[:, 0:2, 0:2] = np.nan
_FIELDS_2 = np.zeros((4, 4), dtype=int)
_FIELDS_2[0:2, 0:2] = 1  # field 1: never observed

# (d) explicit valid_mask over a 1x3 scene. The three differences are +1, +4 and
# -1 dB, so the masked middle pixel is testable against known answers.
_VDB_A = np.array([-19.0, -21.0, -20.0])
_VDB_B = np.array([-20.0, -25.0, -19.0])
_VMASK = np.array([True, False, True])

# (g) self-difference, and the linear-vs-dB formula pin
_LIN_A = np.array([0.20, 0.05])
_LIN_B = np.array([0.10, 0.05])

_res_step = detect_change(_DATES_8, _STACK_STEP)
_res_const = detect_change(_DATES_8, _STACK_CONST)
_res_speckle = detect_change(_DATES_8, _STACK_SPECKLE)
_res_burst = detect_change(_DATES_8, _STACK_BURST)
_res_blind = detect_change(_DATES_8, _STACK_BLIND, _FIELDS_2)

_step_d6 = _res_step.per_date[6].field("all")
_step_other_directions = [
    _res_step.per_date[i].field("all").direction for i in (0, 1, 7)
]


def _raises_bad(fn: Any) -> bool:
    """
    True if fn() raised ChangeError.

    Defined BEFORE SELFTEST because SELFTEST calls it at module load, exactly as
    optical.py notes for its own helper. An unexpected non-ChangeError exception
    returns False, because "raised the wrong error" is not a correct refusal.
    """
    try:
        fn()
    except ChangeError:
        return True
    except Exception:  # noqa: BLE001 - an unexpected failure is not a correct refusal
        return False
    return False


def _all_no_change(result: Any) -> bool:
    """True when no scored date produced a WETTER/DRIER/MIXED call."""
    return all(
        f.direction in (DIRECTION_NO_CHANGE, DIRECTION_NO_DATA)
        for d in result.per_date
        if not d.is_baseline
        for f in d.fields
    )


SELFTEST: List[Dict[str, Any]] = [
    # --- (a) a synthetic step is detected, with the right direction ----------
    {
        "name": "(a) a clean step change at one date is detected as WETTER "
                "(dB fell, water is smooth, smooth is low backscatter)",
        "expected": DIRECTION_WETTER,
        "got": _step_d6.direction,
        "tol": 0,
    },
    {
        "name": "(a) the step date has a non-zero changed fraction",
        "expected": 1.0,
        "got": float(_step_d6.changed_fraction),
        "tol": 1e-9,
    },
    {
        "name": "(a) the median dB difference on the step date is about -6 dB",
        "expected": -6.0,
        "got": float(_step_d6.delta_db_median),
        "tol": 1e-6,
    },
    {
        "name": "(a) EXACTLY ONE date is flagged -- the other test dates stay NO CHANGE, "
                "so the step did not smear",
        "expected": 1.0,
        "got": float(sum(1 for d in _res_step.per_date if not d.is_baseline
                         and d.field("all").direction != DIRECTION_NO_CHANGE)),
        "tol": 0,
    },
    {
        "name": "(a) the unflagged test dates report NO CHANGE",
        "expected": DIRECTION_NO_CHANGE,
        "got": _step_other_directions[0],
        "tol": 0,
    },
    {
        "name": "(a) baseline dates are reported as BASELINE, never scored as change",
        "expected": 1.0,
        "got": float(_res_step.per_date[2].status == STATUS_BASELINE),
        "tol": 0,
    },
    # --- (b) a constant stack is a constant non-event ----------------------
    {
        "name": "(b) a constant stack yields NO CHANGE on every date",
        "expected": 1.0,
        "got": float(_all_no_change(_res_const)),
        "tol": 0,
    },
    {
        "name": "(b) a constant stack has a median dB difference of exactly 0",
        "expected": 0.0,
        "got": float(_res_const.per_date[6].field("all").delta_db_median),
        "tol": 1e-12,
    },
    # --- (c) speckle alone must NOT trip the detector ----------------------
    {
        "name": "(c) speckle noise alone produces NO WETTER/DRIER/MIXED call "
                "(the false-positive test that matters most)",
        "expected": 1.0,
        "got": float(_all_no_change(_res_speckle)),
        "tol": 0,
    },
    {
        "name": "(c) speckle alone leaves every scored field at status OK, so the "
                "NO CHANGE is a measurement and not a NO DATA in disguise",
        "expected": 1.0,
        "got": float(all(d.field("all").status == STATUS_OK
                         for d in _res_speckle.per_date if not d.is_baseline)),
        "tol": 0,
    },
    {
        "name": "(c) speckle alone still produces valid pixels, so the NO CHANGE is "
                "earned rather than caused by an empty field",
        "expected": 400.0,
        "got": float(_res_speckle.per_date[6].field("all").n_valid),
        "tol": 0,
    },
    # --- (c2) the bad news, pinned ------------------------------------------
    {
        "name": "(c2) a 15 percent minority burst DOES produce a DRIER call -- "
                "structured error of this size is NOT rejected by k alone, which is "
                "why PADDY_CAVEATS['needs_radiometric_terrain_correction'] is load_bearing",
        "expected": DIRECTION_DRIER,
        "got": _res_burst.per_date[6].field("all").direction,
        "tol": 0,
    },
    # --- (d) valid_mask yields NaN, never 0 -------------------------------
    {
        "name": "(d) a valid_mask=False pixel is NaN, not 0.0 (0.0 dB would mean "
                "'identical to the other date', which is a measurement)",
        "expected": 1.0,
        "got": float(np.isnan(diff_db(_VDB_A, _VDB_B, valid_mask=_VMASK)[1])),
        "tol": 0,
    },
    {
        "name": "(d) the masked pixel is NaN and NOT equal to zero",
        "expected": 1.0,
        "got": float(not np.all(diff_db(_VDB_A, _VDB_B, valid_mask=_VMASK) == 0.0)),
        "tol": 0,
    },
    {
        "name": "(d) valid_mask leaves the valid pixels untouched (the unmasked "
                "difference is still +1 dB, not NaN)",
        "expected": 1.0,
        "got": float(diff_db(_VDB_A, _VDB_B, valid_mask=_VMASK)[0]),
        "tol": 1e-12,
    },
    # --- (e) MAD == 0 must not divide by zero -----------------------------
    {
        "name": "(e) mad_outliers on an all-identical pixel returns exactly 0.0, "
                "not NaN and not inf",
        "expected": 0.0,
        "got": float(mad_outliers(np.full(7, -9.0))[3]),
        "tol": 0,
    },
    {
        "name": "(e) every element of an all-identical series is exactly 0.0",
        "expected": 1.0,
        "got": float(np.all(mad_outliers(np.full(7, -9.0)) == 0.0)),
        "tol": 0,
    },
    {
        "name": "(e) an all-identical series contains no NaN and no inf",
        "expected": 1.0,
        "got": float(np.all(np.isfinite(mad_outliers(np.full(7, -9.0))))),
        "tol": 0,
    },
    {
        "name": "(e) the same holds with axis=None, the field-level form",
        "expected": 1.0,
        "got": float(np.all(mad_outliers(np.full(50, -5.0), axis=None) == 0.0)),
        "tol": 0,
    },
    {
        "name": "(e) a single spike inside an otherwise identical series is NOT "
                "swallowed by the MAD=0 fallback -- it still scores above the threshold",
        "expected": 1.0,
        "got": float(np.max(np.abs(mad_outliers(np.array([-20.0] * 7 + [-14.0])))) > DEFAULT_K),
        "tol": 0,
    },
    {
        "name": "(e) a non-finite input scores NaN, never 0.0 (an unobserved date "
                "must not read as an unchanged one)",
        "expected": 1.0,
        "got": float(np.isnan(mad_outliers(np.array([1.0, np.nan, 1.0, 1.0]))[1])),
        "tol": 0,
    },
    # --- (f) an unseen field is NO DATA, never NO CHANGE -------------------
    {
        "name": "(f) a field with zero valid pixels returns status NO DATA",
        "expected": STATUS_NO_DATA,
        "got": _res_blind.per_date[6].field("field_1").status,
        "tol": 0,
    },
    {
        "name": "(f) ... and its direction is NO DATA, NEVER NO CHANGE",
        "expected": DIRECTION_NO_DATA,
        "got": _res_blind.per_date[6].field("field_1").direction,
        "tol": 0,
    },
    {
        "name": "(f) ... on EVERY scored date, not just one",
        "expected": 1.0,
        "got": float(all(
            d.field("field_1").direction == DIRECTION_NO_DATA
            for d in _res_blind.per_date if not d.is_baseline
        )),
        "tol": 0,
    },
    {
        "name": "(f) ... and its changed fraction is None, not a clean 0.0",
        "expected": 1.0,
        "got": float(_res_blind.per_date[6].field("field_1").changed_fraction is None),
        "tol": 0,
    },
    {
        "name": "(f) the sibling field, which IS observed, is unaffected and scored OK",
        "expected": STATUS_OK,
        "got": _res_blind.per_date[6].field("field_0").status,
        "tol": 0,
    },
    {
        "name": "(f) no SCORED date claims the invisible field was stable "
                "(baseline dates report NO CHANGE legitimately, with status BASELINE, "
                "so they are excluded here)",
        "expected": 1.0,
        "got": float(all(
            d.field("field_1").direction != DIRECTION_NO_CHANGE
            for d in _res_blind.per_date if not d.is_baseline
        )),
        "tol": 0,
    },
    # --- (g) diff_db(x, x) is exactly zero --------------------------------
    {
        "name": "(g) diff_db of the same array against itself is EXACTLY 0.0 "
                "(bitwise zero, not 'about zero')",
        "expected": 1.0,
        "got": float(np.all(diff_db(_VDB_A, _VDB_A) == 0.0)),
        "tol": 0,
    },
    {
        "name": "(g) ... and the exact-zero property survives a mask",
        "expected": 1.0,
        "got": float(np.all(diff_db(_VDB_A, _VDB_A, valid_mask=_VMASK)[np.asarray(_VMASK)] == 0.0)),
        "tol": 0,
    },
    {
        "name": "(g) diff_db is a true difference, not an absolute value",
        "expected": 1.0,
        "got": float(diff_db(np.array([-19.0]), np.array([-20.0]))[0]),
        "tol": 1e-12,
    },
    # --- (h) no observation within slack is None, not the nearest thing ----
    {
        "name": "(h) a date with no acquisition within max_slack_days returns None, "
                "NOT the nearest available date",
        "expected": 1.0,
        "got": float(match_dates(_DATES_8, "2026-05-01", max_slack_days=2) is None),
        "tol": 0,
    },
    {
        "name": "(h) ... even though acquisitions exist in the series, i.e. it did not "
                "fall back to one",
        "expected": 1.0,
        "got": float(len(_DATES_8) > 0 and match_dates(_DATES_8, "2026-05-01") is None),
        "tol": 0,
    },
    {
        "name": "(h) a date INSIDE the slack window is found",
        "expected": 1.0,
        "got": float(match_dates(_DATES_8, "2026-06-17", max_slack_days=2)),
        "tol": 0,
    },
    {
        "name": "(h) the found index is the index of the CLOSEST date, not the first",
        "expected": 1.0,
        "got": float(match_dates(_DATES_8, "2026-06-17") == 1),
        "tol": 0,
    },
    {
        "name": "(h) a 12-day revisit cannot be caught by a 2-day slack, which is the "
                "arithmetic of the revisit limitation",
        "expected": 1.0,
        "got": float(match_dates(_DATES_8, "2026-06-10", max_slack_days=2) is None),
        "tol": 0,
    },
    {
        "name": "(h) an empty date series returns None rather than raising",
        "expected": 1.0,
        "got": float(match_dates([], "2026-06-04") is None),
        "tol": 0,
    },
    {
        "name": "(h) every accepted date SPELL resolves to the same pairing -- str, "
                "datetime.date and np.datetime64 all agree. (numpy counts days since "
                "1970 and date.toordinal counts days since 0001; mixing them is an "
                "off-by-719163-days bug that made every np.datetime64 target look "
                "1970 years away and return None. Caught by exercising this branch.)",
        "expected": 1.0,
        "got": float(
            match_dates(_DATES_8, "2026-08-15", max_slack_days=0) == 6
            and match_dates(_DATES_8, date(2026, 8, 15), max_slack_days=0) == 6
            and match_dates(_DATES_8, datetime(2026, 8, 15, 12, 30), max_slack_days=0) == 6
            and match_dates(_DATES_8, np.datetime64("2026-08-15"), max_slack_days=0) == 6
        ),
        "tol": 0,
    },
    {
        "name": "(h) an unparseable date raises rather than defaulting to the epoch",
        "expected": 1.0,
        "got": float(_raises_bad(lambda: match_dates(_DATES_8, object()))),
        "tol": 0,
    },
    # --- (i) the linear-vs-dB bug, pinned ---------------------------------
    {
        "name": "(i) a doubling of linear power is +3.01 dB, and diff_db returns the "
                "dB answer (linear differencing would return 0.1 and is the classic bug)",
        "expected": 3.0103,
        "got": float(diff_db(linear_to_db(_LIN_A), linear_to_db(_LIN_B))[0]),
        "tol": 1e-3,
    },
    {
        "name": "(i) the dB answer and the linear answer are genuinely different, so "
                "this case can tell them apart",
        "expected": 1.0,
        "got": float(abs(diff_db(linear_to_db(_LIN_A), linear_to_db(_LIN_B))[0]
                             - (_LIN_A[0] - _LIN_B[0])) > 1.0),
        "tol": 0,
    },
    {
        "name": "(i) linear_to_db uses 10*log10 for a POWER coefficient, so 0.1 -> -10 dB",
        "expected": -10.0,
        "got": float(linear_to_db(0.1)),
        "tol": 1e-9,
    },
    {
        "name": "(i) a non-positive linear value is NaN, never -inf",
        "expected": 1.0,
        "got": float(np.isnan(linear_to_db(0.0)) and np.isnan(linear_to_db(-1.0))),
        "tol": 0,
    },
    # --- registry / contract shape ---------------------------------------
    {
        "name": "registry: the six required domain caveats are present",
        "expected": 6.0,
        "got": float(len(PADDY_CAVEATS)),
        "tol": 0,
    },
    {
        "name": "registry: revisit, speckle, canopy, mud and RTC caveats are all named",
        "expected": 1.0,
        "got": float(all(i in PADDY_CAVEAT_IDS for i in (
            "revisit_cannot_see_awd", "speckle_needs_looks", "canopy_mimics_drying",
            "mud_and_bund_geometry", "needs_radiometric_terrain_correction",
        ))),
        "tol": 0,
    },
    {
        "name": "registry: every caveat states a consequence and a mitigation, not just "
                "a complaint",
        "expected": 1.0,
        "got": float(all(c.get("caveat") and c.get("consequence") and c.get("mitigation")
                         for c in PADDY_CAVEATS)),
        "tol": 0,
    },
    {
        "name": "registry: the revisit limitation is load-bearing and is recorded as a "
                "number, 12 < 16, so the arithmetic is checkable",
        "expected": 1.0,
        "got": float(SENTINEL1_REVISIT_DAYS < IRRIGATION_CYCLE_DAYS),
        "tol": 0,
    },
    {
        "name": "accuracy: this module reports NO accuracy figure, by construction",
        "expected": 1.0,
        "got": float(accuracy() is None),
        "tol": 0,
    },
    {
        "name": "accuracy: a ChangeResult serialises accuracy as null, not as a number",
        "expected": 1.0,
        "got": float(_res_step.as_dict()["accuracy"] is None),
        "tol": 0,
    },
    {
        "name": "accuracy guard: no line of this file assigns a decimal number to an "
                "accuracy word, and the guard ran",
        "expected": 0.0,
        "got": float(_accuracy_claim_scan()["offending"]),
        "tol": 0,
    },
    # --- NaN discipline --------------------------------------------------
    {
        "name": "NaN discipline: a date that is entirely unobserved scores NaN in "
                "every column it touches, not 0.0 -- this was a real bug here",
        "expected": 1.0,
        "got": float(np.all(np.isnan(mad_outliers(np.array([[np.nan] * 4 + [1.0] * 4]))[:, 0:4]))),
        "tol": 0,
    },
    {
        "name": "NaN discipline: the observed columns of that same series stay finite "
                "at a true 0.0, so the NaN belongs to the unobserved date alone",
        "expected": 1.0,
        "got": float(np.all(mad_outliers(np.array([[np.nan] * 4 + [1.0] * 4]))[:, 4:] == 0.0)),
        "tol": 0,
    },
    {
        "name": "NaN discipline: delta_db is NaN on baseline dates, never 0.0",
        "expected": 1.0,
        "got": float(np.all(np.isnan(_res_step.delta_db[2]))),
        "tol": 0,
    },
    {
        "name": "NaN discipline: delta_db is NaN wherever the stack was never measured",
        "expected": 1.0,
        "got": float(np.all(np.isnan(_res_blind.delta_db[6][0:2, 0:2]))),
        "tol": 0,
    },
    {
        "name": "NaN discipline: the blind field contributes ZERO valid pixels to the "
                "scene count (16-pixel scene, 12 observed, so the blind 4 are excluded "
                "and cannot inflate the observed area)",
        "expected": 12.0,
        "got": float(_res_blind.per_date[6].n_valid_scene),
        "tol": 0,
    },
    # --- uncertainty is a spread, and says so ----------------------------
    {
        "name": "uncertainty: a per-date uncertainty is reported for the scored field",
        "expected": 1.0,
        "got": float(_step_d6.uncertainty_db is not None and np.isfinite(_step_d6.uncertainty_db)),
        "tol": 0,
    },
    {
        "name": "uncertainty: it is a finite non-negative spread, never a confidence "
                "interval presented as one",
        "expected": 1.0,
        "got": float(_step_d6.uncertainty_db >= 0.0),
        "tol": 0,
    },
    {
        "name": "uncertainty: a field with no valid pixels reports None for it, not 0.0",
        "expected": 1.0,
        "got": float(_res_blind.per_date[6].field("field_1").uncertainty_db is None),
        "tol": 0,
    },
    {
        "name": "uncertainty: on a stack whose baseline is exactly constant the spread "
                "is genuinely 0.0, not an undefined NaN -- the clean case is a clean zero",
        "expected": 0.0,
        "got": float(_res_step.per_date[6].field("all").uncertainty_db),
        "tol": 1e-12,
    },
    # --- refusals are refusals -------------------------------------------
    {
        "name": "refusal: a date count that disagrees with the stack raises rather "
                "than guessing which dates apply",
        "expected": 1.0,
        "got": float(_raises_bad(lambda: detect_change(_DATES_8[:4], _STACK_CONST))),
        "tol": 0,
    },
    {
        "name": "refusal: a baseline window outside the series raises",
        "expected": 1.0,
        "got": float(_raises_bad(lambda: detect_change(_DATES_8, _STACK_CONST,
                                                        baseline_window=(6, 99)))),
        "tol": 0,
    },
    {
        "name": "refusal: an unparseable date raises rather than being coerced",
        "expected": 1.0,
        "got": float(_raises_bad(lambda: match_dates(["not-a-date"], "2026-06-04"))),
        "tol": 0,
    },
    {
        "name": "refusal: a field_mask whose shape disagrees with the stack raises",
        "expected": 1.0,
        "got": float(_raises_bad(lambda: detect_change(_DATES_8, _STACK_CONST,
                                                        np.zeros((3, 3), dtype=int)))),
        "tol": 0,
    },
    {
        "name": "refusal: a 2-D stack with no time axis raises",
        "expected": 1.0,
        "got": float(_raises_bad(lambda: detect_change(_DATES_8, np.zeros((4, 4))))),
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
    scan = _accuracy_claim_scan()
    return {
        "total": len(entries),
        "passed": len(entries) - len(failures),
        "failed": len(failures),
        "failures": failures,
        "accuracy": accuracy(),
        "n_caveats": len(PADDY_CAVEATS),
        "accuracy_claim_scan": scan,
    }


# ==========================================================================
# SOLVER_NOTES
# What this module HAS established -- which is almost nothing about accuracy,
# and everything about what it refuses to claim. Per PROMPT-3D-INSTRUMENT.md
# section 7 the honest answer is the point.
# ==========================================================================
SOLVER_NOTES: Dict[str, Any] = {
    "verified": [
        "The arithmetic is verified, not asserted: diff_db, linear_to_db, match_dates, temporal_baseline, mad_outliers and detect_change each have a SELFTEST case that is a live call evaluated at import, so importing this file IS the test run. The step-change, constant, no-data, NaN-discipline and exact-zero properties are pinned by those cases rather than by this comment.",
        "MAD == 0 does not divide by zero, in BOTH sub-cases, and this was verified rather than assumed: an all-identical series returns exactly 0.0 (case e), while a single spike inside an otherwise identical series still scores above the threshold (the mean-absolute-deviation fallback, also case e). The second half is load-bearing -- without the fallback a clean synthetic step is INVISIBLE to this detector, because a step leaves the MAD at exactly zero.",
        "The MAD=0 result was measured, not guessed. On synthetic single-look Gaussian noise with T=8, k=3.0 and a 20x20 field, a bare |z| > 3.0 test flags a MEDIAN OF 17 OF 400 PIXELS PER DATE (about 4 percent) with no change present at all, and the same rate at 1.0 dB and at 0.35 dB of noise. Those flags are what MIN_CHANGED_FRACTION exists to suppress; with it, 500 seeded speckle trials produced ZERO direction calls. That trial count is a measurement of THIS STATISTIC ON SYNTHETIC NOISE -- it is NOT an accuracy figure for change detection on paddies, and it is not a claim about any real field.",
    ],
    "unimplemented": [
        "ORBIT AND TERRAIN CORRECTION: NOT IMPLEMENTED, and not attempted. This module performs no orbit-file correction, no thermal noise removal, no radiometric calibration, no terrain correction, no incidence-angle or terrain-slope normalisation, no co-registration and no border-noise removal. It assumes the caller hands it RTC-corrected, co-registered, terrain-normalised dB. Fed raw GRD it returns confident, well-formed, meaningless numbers -- so the precondition is stated in the header, in the docstring, in PADDY_CAVEATS and in every result's notes field.",
        "SPECKLE FILTERING (Gamma-MAP, Lee, or burst-mode averaging): NOT IMPLEMENTED. Speckle is the caller's to remove, and MIN_LOOKS is a documented floor on the caller's preprocessing, not a filter in this module. See PADDY_CAVEATS['speckle_needs_looks'].",
        "PER-CYCLE IRRIGATION DETECTION: NOT POSSIBLE from Sentinel-1, at any threshold and any amount of code. The revisit is 12 days and an AWD cycle is shorter. This is an information limit, not an implementation gap, and no threshold tuning closes it.",
        "CANOPY VERSUS WATER DISAMBIGUATION: NOT IMPLEMENTED. Separating a canopy-driven backscatter increase from a drainage-driven one needs a crop-stage model, which does not exist here. A DRIER call in-season is therefore ambiguous BY CONSTRUCTION and is recorded as such.",
    ],
    "mustNotDisplay": [
        "DO NOT QUOTE AN ACCURACY FOR THIS MODULE. There is none. There is no validation set, no labelled paddy time series, no co-registered archive and no scored prediction anywhere in this repository or in the upstream tree, so nothing here has ever been measured against the truth. accuracy() returns None and a ChangeResult serialises accuracy as null. The 17-of-400 figure quoted in `verified` is a property of the MAD z-score on SYNTHETIC NOISE and must never be presented as a detection accuracy.",
        "DO NOT present a changed fraction without n_valid next to it. A field that is 60 percent flagged and 40 percent unmeasured is a 1.0 fraction over 60 percent of the field, not 100 percent of it. Every FieldChange carries n_valid for this reason and the denominator is ALWAYS n_valid, never the pixel count of the bounding box.",
        "uncertainty_is_not_an_error_bar: uncertainty_db is a ROBUST SPREAD -- the field median of the per-pixel baseline scatter (1.4826 * MAD of the baseline dates). It is the noise floor a change was judged against. It does NOT include orbit error, radiometric calibration error, terrain-correction residual, co-registration error, incidence-angle differences between dates, or any systematic bias, and NO confidence interval may be constructed from it. It is ALSO ITSELF NOISY: with the default four-date baseline a MAD is a high-variance scale estimate, and on a synthetic stack carrying 1.0 dB of noise it was observed at 0.65 dB rather than at the 1.0 dB the nominal sigma suggests. Treat it as an order-of-magnitude noise floor, never as a measurement. Calling it an uncertainty in a UI is already generous; calling it a confidence is a lie.",
        "DO NOT read WETTER as 'the farmer irrigated' and DRIER as 'the farmer drained'. WETTER means backscatter fell. During canopy growth it can also mean the canopy grew (PADDY_CAVEATS['canopy_mimics_drying']), and case (c2) in the SELFTEST shows a structured artefact producing a confident DRIER call that is simply wrong.",
        "DO NOT report a per-cycle irrigation schedule, count or timing from this module. It cannot produce one; the revisit aliases the cycle.",
        "backend/agri_api.py was not modified by this task, so its evidence endpoint still labels SPACE as SIMULATED. That label must stay: this module computes a change verdict from arrays a caller supplies, and nothing in backend/ imports it yet.",
    ],
    "discrepancies": [
        "d1. k=3.0 is the textbook robust-statistics convention for a modified z-score, and it is NOT tuned. The honest consequence, measured on synthetic noise, is that it does NOT deliver a textbook 0.27 percent per-pixel false-positive rate: the MAD scale estimator has heavy sampling error and the realised rate is about 1.4 percent at T=20 and 3.4 percent at T=8, roughly five times the Gaussian reference. Any claim that 'k=3 means 0.27 percent' would be wrong.",
        "d2. MULTI-LOOK AVERAGING DOES NOT REDUCE THE FALSE-POSITIVE RATE OF A Z-SCORE TEST. This is easy to assume and it is false, because a z-score is scale-invariant: the measured exceedance rate was identical at 1.0 dB and at 0.35 dB of noise. Averaging looks reduces how much change is RESOLVABLE; only the choice of k and the field-level fraction floor change how often the test misfires. PADDY_CAVEATS['speckle_needs_looks'] states both halves so the caveat cannot be quoted half-way.",
        "d3. MIN_CHANGED_FRACTION=0.10 is a POLICY choice made in this file to suppress the measured speckle false positives, and it is a blunt instrument: it will also reject a genuine change covering, say, 5 percent of a large field. Raising it buys false-positive control at the cost of partial and sub-field changes; lowering it does the reverse. No labelled sequence was ever scored against either value, so neither 0.10 nor any alternative is a tuned parameter and no operating point is claimed.",
        "d4. MIXED_DIRECTION_BAND=0.10 is likewise policy. A field whose flagged pixels split 55/45 is called MIXED rather than resolved, which is defensible as an abstention and is arbitrary as a threshold.",
        "d5. The task brief describes the upstream change_detection/ content as a 407-line untested helper. That could NOT be re-verified here -- the 51 GB tree is not in this checkout -- so this file cites nothing from it and implements only what the audit's four defect names specify. If that helper contains a validated result, this file ignores it; that is a deliberate choice, not an oversight.",
    ],
    "conventions": {
        "no_correction_here": "No orbit, terrain, radiometric or co-registration correction happens in this file. See unimplemented. This is the single most load-bearing precondition in the module and it is repeated in every ChangeResult.notes.",
        "accuracy_is_none": "accuracy() returns None and ACCURACY is None, and the accuracy guard (_accuracy_claim_scan, enforced by a SELFTEST case) scans this file's own source at import and FAILS if any line assigns a decimal number to an accuracy word. The guard is executable, not decorative: it returns offending = -1 when the source cannot be read, so 'the guard did not run' can never be mistaken for 'the guard passed'.",
        "k_is_a_convention": "k defaults to 3.0, the standard robust-statistics convention for a modified z-score. It was not tuned against anything, and discrepancies.d1 records what that actually costs.",
        "mad_median_vs_mean": "Median/MAD throughout, not mean/std. Speckle is not Gaussian, and more to the point the baseline is contaminated BY the change being searched for, so a mean and a standard deviation are dragged by the very outlier they should expose. The median and MAD have a 50 percent breakdown point; a minority of contaminated samples cannot move them.",
        "mad_zero_fallback_ladder": "MAD, then mean absolute deviation, then 0.0 for finite elements with no estimable scale, and NaN for non-finite elements. The mean-absolute-deviation rung is what makes a clean step detectable at all; see `verified`.",
        "nan_never_zero": "An unmeasured pixel is NaN everywhere in this module: in diff_db, in mad_outliers, in delta_db, in changed fractions (which become None), and in per-date uncertainty. This was caught during development as a real bug -- a naive where(scale > 0, z, 0.0) scored an all-NaN date as 0.0 and would have reported an invisible date as confidently unchanged. Two SELFTEST cases now pin the corrected behaviour.",
        "zero_valid_is_no_data": "A field with n_valid == 0 on a date gets status NO DATA and direction NO DATA -- never NO CHANGE, never a 0.0 fraction, never a 0.0 uncertainty. Pinned by six SELFTEST cases. See PADDY_CAVEATS['zero_valid_is_not_stable'].",
        "baseline_dates_are_not_evidence": "Dates inside baseline_window are reported with status BASELINE and are never scored as change: they are the reference, not evidence about themselves. Their delta_db is NaN rather than a self-comparison's 0.0.",
        "negative_delta_is_wetter": "WETTER_IS_NEGATIVE_DB. Water is smooth, smooth is specular, specular returns little energy to the sensor, so flooded ground has LOWER VV/VH backscatter. Inverting this would invert the product's headline answer.",
        "changed_fraction_denominator": "changed_fraction = n_changed / n_valid, and n_valid is carried on the same object. Never a bounding-box pixel count, never the field polygon area, never a number that hides how much of the field was unmeasured.",
        "selftest_contract": "Every SELFTEST `got` is a live call evaluated at module load, so importing this file builds the results and run_selftest() turns them into a verdict. Refusals are encoded as numbers -- float(x is None) -- so a runner that coerces None to a float cannot turn a returned NaN into a pass. Case (h) is the one case whose subject IS a None, and it is encoded as float(result is None) for that reason.",
        "synthetic_numbers": "_STACK_STEP, _STACK_CONST, _STACK_SPECKLE, _STACK_BURST, _STACK_BLIND, _VDB_A/_VDB_B and _LIN_A/_LIN_B are hand-chosen fixtures with hand-computable answers (a step is 6 dB, a doubling is 3.0103 dB). They are NOT a measured scene, they say nothing about any real paddy, and NO accuracy figure may be quoted from them. The seeded speckle fixture is deterministic and reproducible, which is why it is safe to assert on.",
        "empty_upstream": "The upstream change_detection/ directory is recorded as EMPTY in documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md section 2 and this file is written from first principles accordingly. See discrepancies.d5 for what could not be verified.",
    },
}


if __name__ == "__main__":  # pragma: no cover
    _r = run_selftest()
    print(
        f"SELFTEST: {_r['passed']}/{_r['total']} passed, {_r['failed']} failed | "
        f"accuracy={_r['accuracy']!r} caveats={_r['n_caveats']} "
        f"accuracy_claim_scan={_r['accuracy_claim_scan']}"
    )
    _s = _res_step.per_date[6].field("all")
    print(
        f"synthetic step: date={_res_step.per_date[6].date} direction={_s.direction} "
        f"n_changed={_s.n_changed}/{_s.n_valid} "
        f"changed_fraction={_s.changed_fraction:.3f} "
        f"delta_db_median={_s.delta_db_median:.3f} "
        f"uncertainty_db={_s.uncertainty_db}"
    )
    print(
        f"directions across the series: {_res_step.direction_series('all')} "
        f"| speckle-only: {_res_speckle.direction_series('all')}"
    )
    raise SystemExit(1 if _r["failed"] else 0)
