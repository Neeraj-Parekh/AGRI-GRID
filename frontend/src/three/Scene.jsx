/**
 * AGRI-GRID V2 -- the three.js canvas for the instrument page.
 *
 * OWNER: Agent C. This module is the only file that imports `three`,
 * @react-three/fiber, @react-three/drei or @react-three/rapier on behalf of the
 * site, and it is reachable only through the React.lazy boundary in App.jsx.
 * Nothing in the main chunk imports it, so `three` never lands in the entry
 * bundle. That is the hard gate in PROMPT-3D-INSTRUMENT.md section 0 item 3.
 *
 * WHAT IT DOES BEYOND ASSEMBLY
 *  - THE PROJECTION DRIVER. Every frame it projects each named 3D anchor to
 *    screen pixels and writes the result straight onto the matching DOM chip's
 *    transform. It never calls setState, so the label layer costs zero React
 *    re-renders per frame. Overlay.jsx registers its chips through `nodes`.
 *  - DPR CAPPED at [1, 2] per the brief.
 *  - OrbitControls with autoRotate, off under prefers-reduced-motion.
 *  - No <Environment> preset and no HDRI: the brief asks for a gradient sky from
 *    a hemisphere light, and an HDRI would be a network fetch for no gain.
 *  - outputColorSpace is left at its r155+ default of SRGBColorSpace. It is NOT
 *    re-set to LinearSRGBColorSpace anywhere, which is the classic r155 mistake.
 *
 * The label layer itself (Overlay) is rendered by Instrument3D.jsx as a DOM
 * SIBLING of this canvas, not as a child: it is real HTML, so it stays
 * selectable, reachable by a screen reader and readable with the canvas hidden.
 */

import { Suspense, useEffect, useMemo, useRef } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';
import { Physics } from '@react-three/rapier';
import * as THREE from 'three';
import Instrument from './Instrument.jsx';
import Environment, { Ground, usePrefersReducedMotion } from './Environment.jsx';
import { ChainLines, DeflectionTracer } from './Overlay.jsx';

/**
 * CAMERA FRAMING. The node is a 2.5 m object, so the camera has to stand off far
 * enough to hold the whole deployed envelope INCLUDING the whip tip: an earlier
 * 38-degree framing at 3.4 m put the top of the mast outside the viewport, which
 * is precisely the part the datum chain exists to annotate. `full` is the framing
 * at full deployment, `min` at retraction; CameraRig interpolates between them
 * once, on first mount, and then leaves the camera to the user.
 *
 * These are camera numbers, not engineering numbers. Nothing in the master table
 * describes a viewpoint, so nothing here carries provenance.
 */
const CAM = { fov: 42, near: 0.05, far: 120 };   // the paddy plane is 23 m across

/**
 * Distance and height needed to hold a mast of `heightM` in frame, given the
 * vertical fov. Derived from the frustum rather than eyeballed: a point at
 * distance d subtends atan(height / d), so d = (height / 2) / tan(fov / 2), and
 * the look-at height is the middle of the deployed envelope. `pad` leaves room
 * for the label chips, which sit above and below the node.
 */
/**
 * The vertical extent that has to be in frame, and the standoff that holds it.
 *
 * TOP is the whip tip, `mastM`. BOTTOM is not zero: the datum chain ends at the
 * B7 anchor embedment, which is 300 mm BELOW datum B, and the chain's own labels
 * have to fit under it. So the framed span is mastM + the embedment, and the
 * look-at is the middle of THAT, not the middle of the mast. Framing the mast
 * alone pushed the anchor chip off the bottom of the stage.
 */
const ANCHOR_BELOW_M = 0.3;   // the B7 embedment, in metres

// How far to the right of its anchor a chip is drawn, in CSS pixels. Pixels, not
// metres, so the gap reads the same whatever the camera distance.
const CHIP_OFFSET = 46;

/**
 * Shared camera state, module scope, so a re-render of Scene does not reset the
 * transition half way through. Holds the standing framing and the blend factor
 * between it and the collapsed framing.
 */
const rig = {
  r: 0, y: 0, look: 0, mix: 0,
  // Smoothed centre of the falling assembly, published by Instrument.jsx.
  cx: 0, cy: 0, cz: 0,
  // `fresh` is set true whenever the assembly reports a new centre, i.e. it is
  // still in motion. `touched` latches when the user grabs the orbit control, and
  // the follow stops for good.
  centre: null, fresh: false, touched: false,
};

// How the camera frames a collapsing mast. A 2.5 m mast falling off a 100 mm
// anchor pivot sweeps a 2.5 m ARC, so the whole assembly is somewhere different
// at every moment and no fixed camera can keep up: fixed framings were tried and
// each one lost the mast off the side or the top. Instead the look-at point
// FOLLOWS the assembly's actual centre (published by Instrument.jsx as
// `rigCentre`) and the standoff widens as it falls, so the camera tracks the
// fall rather than being re-aimed at a guessed position.
// Framing for the collapsed shot, in metres, referenced to the GROUND rather than
// to the falling assembly.
//
// The standoff has to cover the whole PLOT, not just the mast. The mast is 2.5 m
// long and pivots on a 100 mm anchor, so it lands up to 2.5 m from the origin --
// outside the plot entirely. Framing on the mast alone (r ≈ 4 m) left it off the
// edge of the frame at the moment of landing. The plot is 3.4 m across, so a
// standoff that holds the plot plus the mast's reach is the honest framing, and
// it is derived from those two facts rather than tuned by eye.
const DOWN = {
  r: 7.4,          // holds a 3.4 m plot plus a 2.5 m reach, with margin
  y: 2.1,
  look: 0.15,
};

// Height reserved at the bottom of the stage for the stress legend, so the chip
// column and the legend never overlap.
const LEGEND_KEEPOUT = 128;

function framingFor(mastM, pad = 1.18) {
  const span = mastM + ANCHOR_BELOW_M;
  const half = Math.tan((CAM.fov * Math.PI) / 360);
  // The canvas is wider than it is tall, so the vertical fov is what binds.
  const need = ((span * pad) / 2) / half;
  const look = span / 2;
  // Eye a little above the look-at so the paddy reads as a receding plane rather
  // than a flat sheet seen edge-on.
  return { r: Math.max(2.8, need), y: look + span * 0.16, look };
}

/**
 * Projects the anchor map onto the registered DOM chips, then separates any chips
 * that would overlap.
 *
 * The de-collision is not decoration. Eight datum-chain stations plus the gauge,
 * the tracer and the tipping chip crowd into the lower third of the frame when the
 * node is seen from a normal camera height, and eight overlapping chips is not a
 * readable engineering drawing. Chips are pushed apart along Y in projected order
 * and connected back to their anchor by the short gap the reader can see, so a
 * chip is never silently detached from the thing it labels: the ordering is stable
 * (sorted by anchor depth, not by current position) so the labels do not swap
 * places as the camera moves.
 *
 * Zero React re-renders: every write is to style.transform.
 */
function ProjectionDriver({ anchors, nodes }) {
  const { camera, gl } = useThree();
  const v = useMemo(() => new THREE.Vector3(), []);
  const scratch = useMemo(() => [], []);

  useFrame(() => {
    if (!nodes) return;
    const el = gl.domElement;
    const w = el.clientWidth, h = el.clientHeight;
    if (!w || !h) return;

    scratch.length = 0;
    for (const key in nodes) {
      const a = anchors?.[key];
      const chip = nodes[key];
      if (!a || !chip) continue;
      v.set(a.x, a.y, a.z).project(camera);
      // Outside [-1, 1] in NDC z means behind the camera or past the far plane.
      if (v.z > 1 || v.z < -1) {
        if (!chip.classList.contains('behind')) chip.classList.add('behind');
        continue;
      }
      if (chip.classList.contains('behind')) chip.classList.remove('behind');
      scratch.push({
        chip,
        x: (v.x * 0.5 + 0.5) * w,
        ay: (-v.y * 0.5 + 0.5) * h,
        half: (chip.offsetHeight || 20) / 2 + 2,
      });
    }
    if (!scratch.length) return;

    /*
     * COLUMN LAYOUT, not vertical de-collision.
     *
     * Eleven chips cannot be stacked vertically in a 558 px stage: at ~29 px each
     * that is 320 px of stack, and once the sweep has separated them the run
     * no longer lines up with the features it labels. A real dimensioned drawing
     * does not solve this by spreading labels until they stop pointing at
     * anything -- it stacks them in a COLUMN beside the object and draws a leader
     * from each to its station. So: all chips go to one x, the column is evenly
     * distributed over the stage height, and the order is preserved from the
     * anchor heights, so the column reads top-to-bottom exactly as the datum
     * chain does. ChainLines draws the matching 3D leaders.
     */
    const col = [...scratch].sort((p, q) => p.ay - q.ay);
    const n = col.length;
    // Leave the bottom-right corner free: the stress legend lives there, and a
    // chip drawn over it is a chip nobody can read.
    const top = Math.max(10, col[0].half);
    const bottom = h - LEGEND_KEEPOUT;
    const step = n > 1 ? Math.min(38, (bottom - top) / (n - 1)) : 0;
    const used = step * (n - 1);
    const start = top + Math.max(0, (bottom - top - used) / 2);

    for (let i = 0; i < n; i++) {
      const c = col[i];
      const cw = c.chip.offsetWidth || 120;
      // Park the whole column to the right of the node rather than tracking each
      // chip's own x, so the column is actually a column.
      let x = Math.min(w - 6 - cw / 2, Math.max(c.x + CHIP_OFFSET, w * 0.52) + cw / 2);
      if (x - cw / 2 < 6) x = 6 + cw / 2;
      c.chip.style.transform =
        `translate3d(${x}px, ${start + i * step}px, 0) translate(-50%, -50%)`;
    }
  });
  return null;
}

/**
 * Frames the whole deployed envelope. It sets the INITIAL camera only -- once the
 * user has orbited, the view is theirs and this stops fighting OrbitControls.
 */
function CameraRig({ mastM, collapsed, controls }) {
  const { camera } = useThree();
  // A new collapse re-arms the follow, even if the user had orbited last time.
  const wasDown = useRef(false);
  useEffect(() => {
    if (collapsed && !wasDown.current) { rig.touched = false; rig.mix = 0; }
    wasDown.current = collapsed;
  }, [collapsed]);
  const framed = useRef(false);
  useEffect(() => {
    if (framed.current) return;
    framed.current = true;
    const { r, y, look } = framingFor(mastM);
    rig.r = r; rig.y = y; rig.look = look; rig.mix = 0; rig.cx = 0; rig.cy = look; rig.cz = 0;
    camera.position.set(r, y, r * 1.06);
    camera.lookAt(0, look, 0);
    camera.updateProjectionMatrix();
  }, [camera, mastM]);

  // A collapsing mast sweeps a 2.5 m arc, so the camera has to follow it. The
  // follow is HORIZONTAL ONLY, and that restriction is the whole trick: tracking
  // the reported centre in Y as well sent the camera up into the sky, because the
  // reported point is the CAP, which rises as the assembly rotates about the
  // anchor. The cap is the wrong thing to frame. What must stay centred is the
  // ground track -- the X and Z the assembly sweeps through -- and the height must
  // come from the ground, because that is where the parts end up.
  useFrame((_, dt) => {
    const s = rig;
    const t = collapsed ? 1 : 0;
    if (collapsed && s.touched) return;        // the user has taken the camera back
    if (Math.abs(s.mix - t) < 0.001 && !(collapsed && s.fresh)) return;

    const k = Math.min(1, dt * 2.6);
    s.mix += (t - s.mix) * k;

    // Horizontal ground track of the falling assembly.
    const c = s.centre;
    if (c) {
      s.cx += (c.x - s.cx) * k;
      s.cz += (c.z - s.cz) * k;
    }
    s.fresh = false;

    const r = s.r * (1 - s.mix) + DOWN.r * s.mix;
    // Eye height and look-at both come DOWN to near the ground, driven only by
    // the mix, never by the assembly's reported height.
    const y = s.y * (1 - s.mix) + DOWN.y * s.mix;
    const look = s.look * (1 - s.mix) + DOWN.look * s.mix;
    // The look-at drifts only part of the way toward the assembly, so the
    // camera keeps the whole plot in frame rather than chasing the tip.
    const ox = s.cx * 0.35 * s.mix;
    const oz = s.cz * 0.35 * s.mix;

    if (controls.current) {
      const o = controls.current.object;
      o.position.set(r + ox, y, r * 1.06 + oz);
      controls.current.target.set(ox, look, oz);
      controls.current.update();
    } else {
      camera.position.set(r + ox, y, r * 1.06 + oz);
      camera.lookAt(ox, look, oz);
    }
  });
  return null;
}

export default function Scene(props) {
  const {
    extend, explode, cutaway, pinRemoved, levelMm, night, rain,
    deflMm, stressBandHex, stressMix, magnify, windN,
    anchors, nodes, showTags, onReadout, onCentre, autoOrbit, mastM = 2.6,
  } = props;

  const reduced = usePrefersReducedMotion();
  const orbit = useRef(null);
  // Called by Instrument.jsx every frame with the assembly's world centre while it
  // moves. Written straight into the module rig, not into state: this runs 60
  // times a second and must never re-render React.
  const reportCentre = useMemo(() => (x, y, z, base) => {
    rig.centre = { x, y, z, base };
    rig.fresh = true;
  }, []);
  // The page passes a ref holder for this; if it is absent Scene uses its own.
  const centreSink = onCentre || reportCentre;

  return (
    <Canvas
      dpr={[1, 2]}
      shadows
      camera={{ position: [2.6, 1.15, 2.75], fov: CAM.fov, near: CAM.near, far: CAM.far }}
      gl={{ antialias: true, powerPreference: 'high-performance' }}
    >
      <Suspense fallback={null}>
        <Environment levelMm={levelMm} night={night} rain={rain} />
        {/* g is physics.js's own G_STANDARD, restated here so the scene falls at
            the same rate the deflection maths assumes. */}
        <Physics gravity={[0, -9.80665, 0]} timeStep="vary" interpolate colliders={false}>
          <Ground />
          <Instrument
            extend={extend} explode={explode} cutaway={cutaway} pinRemoved={pinRemoved}
            deflMm={deflMm} stressBandHex={stressBandHex}
            stressMix={stressMix} magnify={magnify} windN={windN}
            anchors={anchors} onReadout={onReadout} onCentre={centreSink}
          />
        </Physics>
        <ChainLines anchors={anchors} on={showTags} />
        <DeflectionTracer anchors={anchors} on={showTags} />
        <CameraRig mastM={mastM} collapsed={pinRemoved} controls={orbit} />
        <ProjectionDriver anchors={anchors} nodes={nodes} />
        <OrbitControls
          ref={orbit}
          onStart={() => { rig.touched = true; }}
          makeDefault
          target={[0, (mastM + ANCHOR_BELOW_M) / 2, 0]}
          enablePan={false}
          enableDamping
          dampingFactor={0.08}
          minDistance={1.6}
          maxDistance={16}
          maxPolarAngle={Math.PI / 2 - 0.02}
          autoRotate={!reduced && autoOrbit !== false}
          autoRotateSpeed={0.35}
        />
      </Suspense>
    </Canvas>
  );
}
