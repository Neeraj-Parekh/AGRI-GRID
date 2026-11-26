/**
 * mechanicalContract.js -- the web side of the single source of truth.
 *
 * WHY THIS FILE EXISTS. Before it, the geometry existed twice with no link
 * between the copies: `build_agri_grid_node.py` read real dimensions from
 * `mechanical-contract.json` and produced the renders and the STLs, while
 * `hardware.js` carried its own hand-typed `dims` for the same parts. Nothing
 * compared them. The mast registry's stilling tube was d: 50 x l: 300 while the
 * Blender tube was od: 75; the soil sensor was a 98 x 23 fork board in the web
 * viewer and a three-tine sealed body in the renders. Both were "right" and the
 * pair was wrong.
 *
 * HOW IT WORKS. `BINDINGS` maps each web part's `dims` key to a path in the
 * contract. `contractParity()` walks the table and reports every value the two
 * sides disagree on; `applyContract()` then OVERWRITES the web value with the
 * contract's, so a drift can only ever be a display bug for one render, never a
 * silent fork. `CONTRACT_MM` exposes the resolved values for anything that needs
 * a dimension without going through PARTS.
 *
 * UNITS. The contract is in millimetres, which is the same unit `PARTS.dims`
 * already used. No conversion happens here; `hardware.js` converts to scene
 * units at the point of use, as it always did.
 */

import raw from '../../public/blender/mechanical-contract.json';

export const CONTRACT = raw;
export const CONTRACT_PATH = 'frontend/public/blender/mechanical-contract.json';

/** The revision the web viewer renders. The V2 mast is not modelled on the web. */
export const CONTRACT_REV = 'rev1';

export const REVISION = raw.revisions[CONTRACT_REV];
export const TOPOLOGY = raw.topology;
export const SITE = raw.siteContext;
export const RENDER_PARAMS = raw.render;

// ---------------------------------------------------------------------------
// BINDINGS: web part -> contract path. `path` is a dotted path into CONTRACT.
// `map` renames contract keys onto the part's own dims keys where the two
// vocabularies differ, which they do for anything with a diameter.
//
// The table itself is DATA, in part-bindings.json, so that
// validate_contract.py checks the same table this module executes. A table in
// JavaScript would force the validator to either re-type it -- the exact
// duplication this contract exists to remove -- or regex-parse a JS literal,
// which is fragile and would have to fail loudly to be safe.
// ---------------------------------------------------------------------------
import bindingTable from '../../public/blender/part-bindings.json';

/** `path` templates carry {rev}; resolve them against the revision this viewer
 *  renders, so a V2 binding is a data change and not a code change. */
export const BINDINGS = bindingTable.bindings.map((b) => ({
  ...b,
  path: b.path.replace('{rev}', CONTRACT_REV),
}));

/** Dotted lookup. Throws rather than returning undefined, so a renamed contract
 *  key is a build failure and not a part that silently renders at size zero. */
export function pick(path, root = CONTRACT) {
  let cur = root;
  for (const k of path.split('.')) {
    if (cur == null || !(k in cur)) {
      throw new Error(`mechanicalContract: no contract key at "${path}" (broke at "${k}")`);
    }
    cur = cur[k];
  }
  return cur;
}

const near = (a, b, tol) => Math.abs(a - b) <= tol;

/**
 * Compare the registry's own numbers against the contract.
 *
 * Returns { ok, rows, mismatches, missing, extra }. Every row is
 * { part, label, key, registry, contract, delta, agree }, so the caller can show
 * the table as well as the verdict.
 */
export function contractParity(parts, tol = 0.05) {
  const rows = [];
  const byId = new Map(parts.map((p) => [p.id, p]));
  for (const b of BINDINGS) {
    const src = pick(b.path);
    const part = byId.get(b.part);
    if (!part) {
      rows.push({ part: b.part, label: b.label, key: '(part)', registry: null,
                  contract: null, delta: null, agree: false, reason: 'part not in registry' });
      continue;
    }
    const dims = part.dims || {};
    for (const [dimKey, cKey] of Object.entries(b.map)) {
      const c = src[cKey];
      if (typeof c !== 'number') continue;
      const reg = dims[dimKey];
      if (typeof reg !== 'number') {
        rows.push({ part: b.part, label: b.label, key: dimKey, registry: null,
                    contract: c, delta: null, agree: false,
                    reason: 'registry does not carry this key' });
        continue;
      }
      rows.push({ part: b.part, label: b.label, key: dimKey, registry: reg,
                  contract: c, delta: +(reg - c).toFixed(4),
                  agree: near(reg, c, tol) || near(reg, c, tol * Math.max(1, Math.abs(c))) });
    }
  }
  const mismatches = rows.filter((r) => !r.agree);
  return { ok: mismatches.length === 0, rows, mismatches };
}

/**
 * Overwrite each bound part's dims with the contract's values, and record where
 * each number came from. Returns the same array, mutated in place, plus a
 * `contractSource` string per part for the UI's provenance readout.
 */
export function applyContract(parts, tol = 0.05) {
  const byId = new Map(parts.map((p) => [p.id, p]));
  for (const b of BINDINGS) {
    const part = byId.get(b.part);
    if (!part) continue;
    const src = pick(b.path);
    part.dims = part.dims || {};
    for (const [dimKey, cKey] of Object.entries(b.map)) {
      const c = src[cKey];
      if (typeof c !== 'number') continue;
      const before = part.dims[dimKey];
      part.dims[dimKey] = c;
      if (typeof before === 'number' && !near(before, c, tol)) {
        part.contractDrift = part.contractDrift || [];
        part.contractDrift.push(`${dimKey}: registry ${before} -> contract ${c}`);
      }
    }
    if (b.extra) {
      part.contractExtra = part.contractExtra || {};
      for (const [dimKey, cKey] of Object.entries(b.extra)) {
        if (typeof src[cKey] === 'number') part.contractExtra[dimKey] = src[cKey];
      }
    }
    // A part can be bound by MORE THAN ONE table entry -- the solar panel and
    // its mount are two contract blocks on one web part -- so the paths
    // accumulate rather than the last one winning.
    part.contractPaths = part.contractPaths || [];
    if (!part.contractPaths.includes(b.path)) part.contractPaths.push(b.path);
    part.contractPath = part.contractPaths[0];
    part.contractSource = CONTRACT_PATH;
    part.contractProvenance = src.provenance || src.headProvenance || 'unspecified';
  }
  return parts;
}

/**
 * The resolved dimensions, in millimetres, for anything that needs a number
 * without going through PARTS. Named rather than dotted so a typo is a lint
 * error instead of a runtime throw.
 */
export const CONTRACT_MM = Object.freeze({
  box: { w: pick(`revisions.${CONTRACT_REV}.enclosure.w`),
         h: pick(`revisions.${CONTRACT_REV}.enclosure.h`),
         d: pick(`revisions.${CONTRACT_REV}.enclosure.d`),
         wall: pick(`revisions.${CONTRACT_REV}.enclosure.wall`) },
  mast: { length: pick(`revisions.${CONTRACT_REV}.mast.length`),
          od: pick(`revisions.${CONTRACT_REV}.mast.od`),
          wall: pick(`revisions.${CONTRACT_REV}.mast.wall`) },
  stillTube: { od: pick(`revisions.${CONTRACT_REV}.stillingTube.od`),
               wall: pick(`revisions.${CONTRACT_REV}.stillingTube.wall`),
               length: pick(`revisions.${CONTRACT_REV}.stillingTube.length`) },
  pcb: { w: pick('topology.pcb.w'), h: pick('topology.pcb.h'), t: pick('topology.pcb.t') },
  header: { pitch: pick('topology.header.pitch'),
            pinsPerRow: pick('topology.header.pinsPerRow'),
            stripLength: pick('topology.header.stripLength') },
  cell: { d: pick('topology.cell18650.d'), l: pick('topology.cell18650.l'),
          gap: pick('topology.cell18650.gap'),
          count: pick('topology.cell18650.count') },
  oled: { moduleW: pick('topology.oled.moduleW'),
          glassW: pick('topology.oled.glassW'),
          glassH: pick('topology.oled.glassH') },
  jsn: { headDia: pick('topology.jsn.headDia'),
         minRangeMm: pick('topology.jsn.rangeCm.0') * 10 },
  water: { level: pick('siteContext.waterLevel') },
  explodeStepMm: pick('render.explodeStepMm'),
});

/** A one-line summary for a provenance badge in the UI. */
export const CONTRACT_SUMMARY = Object.freeze({
  path: CONTRACT_PATH,
  revision: CONTRACT_REV,
  version: raw.schemaVersion || null,
  updated: raw.updated || null,
  role: raw.role || null,
});
