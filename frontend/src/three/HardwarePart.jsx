/**
 * AGRI-GRID -- the placement contract every node component shares.
 *
 * OWNER: hardware visualization engineer. One small module instead of fourteen
 * copies of the same arithmetic. It holds NO geometry and NO millimetre value of
 * its own: the transforms it returns are read from ASSEMBLY in ./hardware.js,
 * so the assembly is edited in exactly one place and a component file never
 * states a position.
 *
 * props accepted by every component (prompt section 9):
 *   position      [x, y, z] in scene CENTIMETRES. Overrides ASSEMBLY.
 *   rotation      [rx, ry, rz] in DEGREES. Overrides ASSEMBLY.
 *   explodeAmount 0..1. Adds rank * EXPLODE_STEP along the part direction.
 *   explodeDir    [x, y, z] override of the assembly direction.
 *   rank          override of the BOM rank that drives the explode offset.
 *   emphasis      part-local highlight, read by the component itself.
 */

import * as THREE from 'three';
import { asm, explodeOffset, rad, cm } from './hardware.js';

/**
 * Resolve position + rotation for a part id against the caller's overrides.
 * For a part with `localTo`, the returned position is relative to its parent
 * group, which is where the component actually renders.
 */
export function partTransform(id, props = {}) {
  const a = asm(id);
  const pos = Array.isArray(props.position) ? props.position : a.posCm;
  const rot = Array.isArray(props.rotation) ? rad(props.rotation) : a.rotRad;
  const rank = Number.isFinite(props.rank) ? props.rank : a.rank;
  const dir = Array.isArray(props.explodeDir) ? props.explodeDir : a.dir;
  const off = explodeOffset(rank, dir, props.explodeAmount || 0);
  return {
    id, rank, dir,
    position: [pos[0] + off[0], pos[1] + off[1], pos[2] + off[2]],
    rotation: rot,
  };
}

/**
 * Node-frame position of a LOCAL OFFSET on a part, in centimetres. `offMm` is
 * stated in the part's own millimetre frame and is rotated by the assembly
 * rotation of the whole parent chain, so Wiring.jsx can put a wire on header pin
 * #12 without knowing how the board is turned, and FlowCallouts can anchor the
 * two compute lanes to the real MCU block.
 */
export function offsetInNode(id, offMm = [0, 0, 0]) {
  const chain = [];
  let cur = asm(id);
  let guard = 0;
  while (cur && guard++ < 8) {
    chain.push(cur);
    cur = cur.localTo ? asm(cur.localTo) : null;
  }
  const v = new THREE.Vector3(offMm[0], offMm[1], offMm[2]);
  const e = new THREE.Euler();
  // chain runs self -> root, so rotations are applied root first.
  for (let i = chain.length - 1; i >= 0; i--) {
    e.set(rad(chain[i].rot[0]), rad(chain[i].rot[1]), rad(chain[i].rot[2]));
    v.applyEuler(e);
  }
  // millimetres -> centimetres, and an ARRAY out, because every consumer of
  // this helper builds a three.js curve from it by spreading.
  return cm([v.x, v.y, v.z]);
}
