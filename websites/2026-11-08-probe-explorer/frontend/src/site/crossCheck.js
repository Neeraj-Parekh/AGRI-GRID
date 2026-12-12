// Ground-vs-space cross-check, ported line for line from backend/space/sar.py
// (cross_check, water_extent_class, _classify_depth). Keep the constants in step
// with that file: src/site/crossCheck.test.mjs compares this port against a table
// the Python module produced.
export const DRY_CM = 0.0;            // ground at or below the soil surface = dry
export const WET_CM = 3.0;            // 3 cm or more of standing water = flooded
export const DRY_MAX_FRACTION = 0.05; // a dry field may show at most 5% wet area
export const WET_MIN_FRACTION = 0.2;  // a flooded field needs at least 20% wet area
export const EXTENT_HIGH_FRACTION = 0.6;

export function classifyDepth(cm) {
  if (cm <= DRY_CM) return 'dry';
  if (cm >= WET_CM) return 'wet';
  return 'intermediate';
}

export function extentClass(fraction) {
  if (fraction == null) return 'UNKNOWN';
  if (fraction <= DRY_MAX_FRACTION) return 'DRY';
  if (fraction < WET_MIN_FRACTION) return 'PATCHY';
  if (fraction < EXTENT_HIGH_FRACTION) return 'PARTIAL';
  return 'EXTENSIVE';
}

/** groundCm: water level at the node, cm (+ above soil, − below). fraction: SAR wet fraction 0–1, or null when no pass. */
export function crossCheck(groundCm, fraction) {
  if (typeof groundCm !== 'number' || !Number.isFinite(groundCm)) {
    return { status: 'INVALID GROUND OBSERVATION', review: 'GROUND DEPTH UNREADABLE -- not a sensor disagreement', groundSays: 'UNKNOWN', sarSays: null };
  }
  groundCm = Math.round(groundCm * 1e4) / 1e4; // sar.py _as_number rounds to 4 places
  if (fraction == null) {
    return { status: 'NO SPACE OBSERVATION', review: 'SPACE OBSERVATION UNAVAILABLE', groundSays: classifyDepth(groundCm), sarSays: null };
  }
  if (!(fraction >= 0 && fraction <= 1)) {
    return { status: 'INVALID SPACE OBSERVATION', review: 'SPACE FRACTION OUT OF RANGE -- not a sensor disagreement', groundSays: classifyDepth(groundCm), sarSays: null };
  }
  const groundSays = classifyDepth(groundCm);
  const sarSays = extentClass(fraction);
  if (groundSays === 'intermediate') return { status: 'INDETERMINATE', review: 'review required', groundSays, sarSays };
  const agrees = groundSays === 'dry' ? fraction <= DRY_MAX_FRACTION : fraction >= WET_MIN_FRACTION;
  return agrees
    ? { status: 'CONSISTENT', review: 'none', groundSays, sarSays }
    : { status: 'DISCREPANCY', review: 'review required', groundSays, sarSays };
}
