/**
 * AGRI-GRID V2 -- the node itself, driven from Agent A's buildInstrument().
 *
 * OWNER: Agent C. This module does NOT re-derive any geometry. Every mesh,
 * every triangle and every placement comes out of geometry.js, and the whole
 * thing is re-driven through its `apply({ extend, explode, cutaway })` handle
 * rather than by poking at child transforms -- so geometry.js stays the single
 * owner of the extension maths.
 *
 * The four things this file adds on top of the built group:
 *
 *  1. THE BENDING OVERLAY. The tip deflection from physics.js is applied to the
 *     top cap's world X as a real, computed offset, and the stress tint on the
 *     mast is driven by bendingStress() at the live wind force. The true
 *     deflection is about 8.5 mm on a 2.1-2.5 m mast, which is 0.34 % of the
 *     span and correctly looks like nothing at all. It is NOT inflated to look
 *     dramatic. A magnification control exists so the direction can be seen, and
 *     whatever factor is in force is printed next to the number.
 *
 *  2. THE COLLAPSE. The whole assembly lives in one Rapier body which is
 *     KINEMATIC while the split pin is seated -- so gravity cannot touch it and
 *     apply() keeps driving it. Pulling the pin switches that body to DYNAMIC and
 *     the mast falls about the anchor-head ball collider in Environment.jsx. The
 *     colliders are four cuboids whose half-extents come from DIMENSIONS and
 *     whose positions are mirrored off the real part positions after every
 *     apply(), so the physics shape tracks whatever extension is on screen.
 *
 *  3. THE ANCHOR POINTS. A flat map of named 3D anchors that Overlay.jsx
 *     projects to screen space. Written in place every frame, never through
 *     React state, so 60 fps costs zero re-renders.
 *
 *  4. THE PIN. The C7 split pin is pulled clear of the collar on release, so
 *     the thing that was removed is visibly gone.
 */

import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { RigidBody, CuboidCollider } from '@react-three/rapier';
import * as THREE from 'three';
import { buildInstrument } from './geometry.js';
import { DIMENSIONS } from './dimensions.js';

const mm = (v) => v * 0.001;

// Geometry for the colliders, all of it from the dimension master table. Sizes
// are constant, so the colliders are built once at their real size and only ever
// MOVED -- a collider is never resized underneath Rapier.
const LENS = DIMENSIONS.sectionLengths.value;                 // B6 2000/1200/800
const HALF = [
  mm(DIMENSIONS.sectionDiameter1.value) / 2, mm(LENS[0]) / 2, mm(DIMENSIONS.sectionDiameter1.value) / 2,
  mm(DIMENSIONS.sectionDiameter2.value) / 2, mm(LENS[1]) / 2, mm(DIMENSIONS.sectionDiameter2.value) / 2,
  mm(DIMENSIONS.sectionDiameter3.value) / 2, mm(LENS[2]) / 2, mm(DIMENSIONS.sectionDiameter3.value) / 2,
  mm(DIMENSIONS.enclosureWidth.value) / 2, mm(DIMENSIONS.enclosureHeight.value) / 2, mm(DIMENSIONS.enclosureDepth.value) / 2,
];
const SECTIONS = ['section1', 'section2', 'section3'];

export default function Instrument({
  extend, explode, cutaway, pinRemoved,
  deflMm, stressBandHex, stressMix, magnify, windN,
  anchors, onReadout, onCentre,
}) {
  const built = useMemo(() => buildInstrument({ extend, explode, cutaway }), []);
  const body = useRef(null);
  const P = built.parts;
  const v = useMemo(() => new THREE.Vector3(), []);

  // Deferred disposal. React 19 StrictMode mounts, unmounts, then remounts every
  // component in development, and a plain `return () => built.dispose()` in an
  // effect therefore runs against a component that is about to be reused. Because
  // geometry.js dispose() calls group.clear() and disposes the geometries, the
  // remount would render an EMPTY group: the anchors would still be computed from
  // the orphaned Object3D transforms, so every label would project perfectly while
  // nothing at all was drawn. Deferring the dispose by a tick and cancelling it on
  // the next mount makes it fire on a real unmount and not on StrictMode's fake one.
  const disposeTimer = useRef(null);
  useEffect(() => {
    if (disposeTimer.current) { clearTimeout(disposeTimer.current); disposeTimer.current = null; }
    return () => { disposeTimer.current = setTimeout(() => built.dispose(), 0); };
  }, [built]);

  // Collider offsets, mirrored from the REAL part positions after each apply()
  // and fed back DECLARATIVELY as `position` props. Driving them through the
  // rapier handle instead (collider.setTranslationWrtParent) reaches into
  // library internals: the ref is a wrapper whose underlying handle is not
  // populated until after the physics world's own effect has run, so calling it
  // from a layout effect throws. The `position` prop is the supported path.
  const [col, setCol] = useState(() => ({ s: [[0, 0, 0], [0, 0, 0], [0, 0, 0]], e: [0, 0, 0] }));

  // (the deferred dispose lives in the block above)

  // --- re-drive the builder, then mirror the REAL part positions onto the
  //     colliders so the Rapier shape is the mast you can see, not an idealised
  //     one. Skipped during a collapse, where the solver owns the transforms.
  useLayoutEffect(() => {
    built.apply({ extend, explode, cutaway });

    if (!pinRemoved) {
      const s = [0, 1, 2].map((i) => {
        const part = P[SECTIONS[i]];
        return [0, part.position.y + HALF[i * 3 + 1], 0];
      });
      const enc = P.enclosure;
      setCol((prev) => {
        const same = prev.s.every((p, i) => p.every((v2, k) => Math.abs(v2 - s[i][k]) < 1e-6))
          && prev.e.every((v2, k) => Math.abs(v2 - [enc.position.x, enc.position.y + HALF[10], 0][k]) < 1e-6);
        return same ? prev : { s, e: [enc.position.x, enc.position.y + HALF[10], 0] };
      });
    }

    if (onReadout) {
      onReadout({
        tipMm: (P.topCap.position.y + P.whipTipLocal) * 1000,
        // The top of the mast itself, before the cap and the H6 whip, so the page
        // can show the real deployed height and not just the whip tip.
        mastTopMm: P.topCap.position.y * 1000,
        overlapLowerMm: built.joints[0].overlapMm,
        overlapTopMm: built.joints[1].overlapMm,
        travelPerStageMm: built.meta.travelPerStageMm,
        minOverlapMm: built.meta.overlapMinMm,
        stageTravelMm: DIMENSIONS.extensionPerStage.value,
        deployedMaxMm: DIMENSIONS.deployedHeightMax.value,
      });
    }
  }, [built, extend, explode, cutaway, pinRemoved, onReadout, P]);

  // --- split pin: pull it clear of the collar so the release is visible. The
  //     seated X is remembered rather than toggled, so this is idempotent.
  useLayoutEffect(() => {
    for (const pin of P.pins) {
      if (!pin) continue;
      if (pin.userData.seatedX === undefined) pin.userData.seatedX = pin.position.x;
      pin.position.x = pin.userData.seatedX + (pinRemoved ? 0.085 : 0);
      pin.visible = !pinRemoved;
    }
  }, [pinRemoved, P]);

  // --- the collapse.
  //
  // The body TYPE is driven declaratively through the `type` prop below, which is
  // the supported path: @react-three/rapier lists `type` as a mutable rigid-body
  // option and applies it for you. Calling setBodyType() imperatively from an
  // effect does not work here, because the Rapier WASM world is created
  // asynchronously and the RigidBody's underlying handle is still a null pointer
  // during a layout effect -- it throws "null pointer passed to rust".
  //
  // The impulse and the re-seat are driven from useFrame below, which runs after
  // the world exists. A one-shot flag makes each transition fire exactly once.
  const windRef = useRef(windN);
  windRef.current = windN;
  const armed = useRef(false);
  useEffect(() => { armed.current = true; }, [pinRemoved]);

  function actOnBody() {
    const b = body.current;
    if (!b || !armed.current) return;
    if (pinRemoved) {
      // A released telescoping mast does not fall straight down: it folds at the
      // unlocked joint and the wind is what pushes it over.
      //
      // The magnitudes are TINY and that is deliberate. The collider set is four
      // thin cuboids, so its inertia about the anchor is small, and an impulse
      // sized like a real 8.5 N gust flings the assembly out of the plot entirely
      // rather than toppling it -- which is what the first attempt did. What is
      // wanted is a nudge big enough to break the perfectly-balanced contact
      // solve and a torque small enough that gravity does the work. Gravity is
      // already correct at 9.80665 m/s², so the numbers here are only there to
      // start the fall and to aim it, not to drive it.
      const F = Math.max(0.02, windRef.current || 0);
      b.applyTorqueImpulse({ x: 0, y: 0, z: -F * 0.0006 }, true);
      b.applyImpulse({ x: F * 0.00012, y: 0, z: F * 0.00008 }, true);
    } else {
      b.setTranslation({ x: 0, y: 0, z: 0 }, true);
      b.setRotation({ x: 0, y: 0, z: 0, w: 1 }, true);
      b.setLinvel({ x: 0, y: 0, z: 0 }, true);
      b.setAngvel({ x: 0, y: 0, z: 0 }, true);
    }
    armed.current = false;
  }

  // --- per-frame: the bending overlay and the anchor map.
  const tint = useRef([]);
  const colour = useRef(null);
  useFrame((_, dt) => {
    // Fire the one-shot body action now that the WASM world certainly exists.
    actOnBody();
    const k = Math.min(1, dt * 8);

    // 1. Tip deflection, positive X, at the user's stated magnification.
    const targetX = ((deflMm || 0) / 1000) * (magnify || 1);
    P.topCap.position.x += (targetX - P.topCap.position.x) * k;

    // 2. Stress tint, blended off each section's real material colour so the
    //    metal still reads as metal at zero wind. Sections 2 and 3 share the Al
    //    6063 material instance inside geometry.js, so one entry covers both.
    //    The band colour arrives as a plain sRGB hex string and is built here, so
    //    the page never has to import three itself.
    if (stressBandHex && colour.current !== stressBandHex) {
      colour.current = new THREE.Color(stressBandHex);
    }
    if (colour.current) {
      const mats = [P.section1.userData.body.material, P.section2.userData.body.material];
      for (let i = 0; i < mats.length; i++) {
        const m = mats[i];
        if (!m) continue;
        if (!tint.current[i]) tint.current[i] = { base: m.color.clone() };
        m.color.copy(tint.current[i].base).lerp(colour.current, stressMix);
      }
    }

    // 3. Anchors for the DOM overlay, in place, no setState.
    if (!anchors) return;
    const put = (n, x, y, z) => {
      const a = anchors[n] || (anchors[n] = {});
      a.x = x; a.y = y; a.z = z;
    };
    // Read a real world position off a part, with an optional local Y offset.
    const at = (n, obj, dy) => {
      if (!obj) { put(n, 0, 0, 0); return; }
      obj.getWorldPosition(v);
      put(n, v.x, v.y + (dy || 0), v.z);
    };
    const capTop = P.topCap.position.y + P.whipTipLocal;

    put('tip', P.topCap.position.x, capTop, 0);
    put('solar', P.solar.position.x, P.solar.position.y, 0);
    put('enclosure', P.enclosure.position.x, P.enclosure.position.y + HALF[10], 0);
    // D4: the radar puck, i.e. the water sensor itself, not the well top.
    at('waterSensor', P.radar, 0);
    put('soil', 0, 0, 0);
    // D6 / D7: the probe TIPS, which is the depth the dimension actually states.
    at('probe10', P.probeShallow, -mm(DIMENSIONS.soilProbeDepthShallow.value));
    at('probe30', P.probeDeep, -mm(DIMENSIONS.soilProbeDepthDeep.value));
    // B7: the bottom of the embedment is the anchor datum, not the anchor head.
    at('anchor', P.anchor, -mm(DIMENSIONS.anchorInsertionDepth.value));
    // J5: the waterline datum is the sealed top of the sleeve.
    at('sleeveTop', P.sleeve, (P.sleeve?.geometry?.parameters?.height || 0) / 2);
    put('gauge', P.staffGauge.position.x, mm(DIMENSIONS.waterSensorHeightAboveGround.value), 0);
    put('jointLower', 0, P.section1.position.y + mm(LENS[0]), 0);
    put('jointTop', 0, P.section2.position.y + mm(LENS[1]), 0);
    // Deflection tracer: the undeflected axis tip to the deflected tip, at the
    // SAME magnification, so the gap is exactly the number printed beside it.
    put('tracer0', 0, P.topCap.position.y, 0);
    put('tracer1', P.topCap.position.x, P.topCap.position.y, 0);

    // 4. The world-space centre of the assembly, so Scene's camera can follow a
    //    falling mast instead of guessing where it went. Midpoint of the mast
    //    foot and the cap, which is the point that stays over the anchor while
    //    the assembly folds and is the useful thing to keep framed.
    if (onCentre) {
      P.topCap.getWorldPosition(v);
      onCentre(v.x, v.y, v.z, v.y - P.whipTipLocal);
    }
  });

  return (
    <RigidBody
      ref={body}
      type={pinRemoved ? 'dynamic' : 'kinematicPosition'}
      colliders={false}
      friction={0.9}
      restitution={0.05}
      position={[0, 0, 0]}
    >
      <primitive object={built.group} />
      <CuboidCollider args={[HALF[9], HALF[10], HALF[11]]} position={col.e} />
      {[0, 1, 2].map((i) => (
        <CuboidCollider
          key={i}
          args={[HALF[i * 3], HALF[i * 3 + 1], HALF[i * 3 + 2]]}
          position={col.s[i]}
        />
      ))}
    </RigidBody>
  );
}
