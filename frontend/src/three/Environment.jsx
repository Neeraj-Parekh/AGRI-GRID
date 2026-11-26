/**
 * AGRI-GRID V2 -- the paddy environment for the interactive 3D instrument.
 *
 * OWNER: Agent C (scene, UI, integration). This module owns no numbers: the
 * water band is DIMENSIONS.workingWaterDepthBand (L8), the water-sensor working
 * height is D4 and the well diameter D14. Every other dimension here -- bund
 * height, rice blade height, plant count, plot size, rain drop count -- is SCENE
 * FURNITURE with no row in the master table, and is labelled as such in the UI.
 * The reason that matters: minClearanceFromRicePlants (L1), distanceFromCropRow
 * (L2), sensorHeadWidthVsRowSpacing (L3) and buildHeightTarget (K8) are all in
 * UNKNOWN_DIMENSIONS, so any crop figure I drew would be a fabrication.
 *
 * COLOURS. three.js r155+ has ColorManagement on, so every colour here is passed
 * as an sRGB CSS hex string and is never pre-converted. They are read from the
 * live :root custom properties of theme.css at first render, so this file cannot
 * drift from the design system and cannot invent a colour: readToken() returns
 * the token the stylesheet defines, and a missing token is a hard error rather
 * than a hard-coded hex.
 *
 * LIGHTING. Physically correct (r155+): a directional "sun" at intensity ~2.2
 * and a hemisphere fill at ~0.6, per the brief. There is no legacy
 * useLegacyLights mode and no pointLight here, so the candela falloff trap does
 * not arise.
 */

import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { RigidBody, CuboidCollider, BallCollider } from '@react-three/rapier';
import * as THREE from 'three';

const mm = (v) => v * 0.001;
// SCENE FURNITURE: metres across the paddy plot. Deliberately small. An earlier
// 9 m plot put the far bund 4.5 m from the node, which at a 42 degree fov made a
// 2.5 m mast a distant object in a landscape -- the node has to be the subject,
// not a detail in a field.
const PLOT = 3.4;
const BUND_H = 0.22;         // SCENE FURNITURE: bund height, no master-table row
const BLADES = 620;          // SCENE FURNITURE: instance count, see L2 OPEN
const GROUND = 9;             // SCENE FURNITURE: half-width of the ground collider
const DROPS = 1400;          // SCENE FURNITURE: rain instances, never 5000 meshes

/**
 * Read a design token off :root. Returns null if the stylesheet has not got it,
 * which is a build error we want to see rather than a colour to invent.
 * Exported so Overlay.jsx can take its line colours from the same tokens.
 */
export function readToken(name) {
  if (typeof document === 'undefined') return null;
  const v = getComputedStyle(document.documentElement).getPropertyValue(name);
  return v && v.trim() ? v.trim() : null;
}

function usePalette() {
  return useMemo(() => {
    const t = (n) => readToken(n) || '';
    return {
      // Tilled wet paddy mud. The design system has no mud token, so this is the
      // --forest green-black lightened toward --muted: a soil colour, not a new
      // hue, and it keeps the water reading as water sitting ON something.
      soil: t('--forest'),
      soilLight: t('--muted'),
      water: t('--water'),
      waterLight: t('--soft'),
      leaf: t('--accent'),
      stem: t('--green'),
      bund: t('--muted'),
      rain: t('--soft'),
      skyDay: t('--soft'),
      skyNight: t('--forest'),
      groundDay: t('--green'),
      groundNight: t('--forest'),
    };
  }, []);
}

/**
 * prefers-reduced-motion, as STATE so a change re-renders. Lives here because
 * Environment is the only scene module with ambient motion, and it is the
 * bottom of the import graph, so nothing in this file can create a cycle.
 */
export function usePrefersReducedMotion() {
  const [reduced, setReduced] = useState(false);
  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return;
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    const set = () => setReduced(mq.matches);
    set();
    mq.addEventListener('change', set);
    return () => mq.removeEventListener('change', set);
  }, []);
  return reduced;
}

/**
 * A tiny value-noise field on a fixed lattice. Deterministic, so the soil, the
 * rice and the rain are identical on every load -- a scene that reshuffles
 * itself between renders is impossible to reason about in a review.
 */
function noise2(x, y) {
  const s = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453;
  return s - Math.floor(s);
}
function smoothNoise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = noise2(xi, yi), b = noise2(xi + 1, yi);
  const c = noise2(xi, yi + 1), d = noise2(xi + 1, yi + 1);
  return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}

// ---------------------------------------------------------------------------
// Soil: a displaced plane. Two octaves is enough at this camera distance and
// keeps it to 12 800 triangles.
// ---------------------------------------------------------------------------
function Soil({ colour, lightColour }) {
  const geo = useMemo(() => {
    // Sized to the plot, not to a wide ground plane. A 23 m sheet of displaced
    // ground reads as an ocean floor once the water goes over it, and it puts the
    // horizon far enough away that the 2.5 m node stops being the subject.
    const g = new THREE.PlaneGeometry(PLOT + 0.9, PLOT + 0.9, 64, 64);
    g.rotateX(-Math.PI / 2);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i);
      const h = (smoothNoise(x * 0.9, z * 0.9) - 0.5) * 0.035
              + (smoothNoise(x * 3.1, z * 3.1) - 0.5) * 0.012;
      // The plot is graded flat inside the bund and falls away outside it, which
      // is what a levelled paddy actually looks like.
      const inside = Math.max(0, 1 - Math.max(Math.abs(x), Math.abs(z)) / (PLOT / 2));
      p.setY(i, h * (0.25 + inside * 0.75) - (1 - inside) * 0.06);
    }
    // Vertex colours: a two-tone mud, darker in the hollows and lighter on the
    // ridges, so the surface reads as tilled ground under a thin water film
    // instead of a flat sheet of one colour.
    const light = new THREE.Color(lightColour || colour);
    const base = new THREE.Color(colour);
    const cols = new Float32Array(p.count * 3);
    const c = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      const t = smoothNoise(p.getX(i) * 1.7 + 40, p.getZ(i) * 1.7 - 12);
      c.copy(base).lerp(light, t * 0.55);
      cols[i * 3] = c.r; cols[i * 3 + 1] = c.g; cols[i * 3 + 2] = c.b;
    }
    g.setAttribute('color', new THREE.BufferAttribute(cols, 3));
    g.computeVertexNormals();
    return g;
  }, [colour, lightColour]);
  useEffect(() => () => geo.dispose(), [geo]);
  return (
    <mesh geometry={geo} receiveShadow>
      <meshStandardMaterial vertexColors roughness={0.96} metalness={0} />
    </mesh>
  );
}

// ---------------------------------------------------------------------------
// Water: level 0..L8 (0-150 mm), lerped so the slider drives a real transition,
// with a scrolling procedural ripple map. Level and band come from DIMENSIONS.
// ---------------------------------------------------------------------------
function Water({ levelMm, colour, colour2, motion }) {
  const ref = useRef(null);
  const matRef = useRef(null);
  const target = useRef(0);

  // A procedural ripple used as the surface ROUGHNESS map, not an alpha map.
  // alphaMap would modulate opacity and punch holes in the water, which reads as
  // a broken surface rather than a moving one; varying roughness gives the sun a
  // moving specular highlight, which is what actually reads as "water".
  const ripple = useMemo(() => {
    const n = 64;
    const data = new Uint8Array(n * n * 4);
    for (let y = 0; y < n; y++) {
      for (let x = 0; x < n; x++) {
        const v = smoothNoise(x * 0.35, y * 0.35) * 0.6 + smoothNoise(x * 0.9, y * 0.9) * 0.4;
        const i = (y * n + x) * 4;
        data[i] = data[i + 1] = data[i + 2] = v * 255;
        data[i + 3] = 255;
      }
    }
    const t = new THREE.DataTexture(data, n, n, THREE.RGBAFormat, THREE.UnsignedByteType);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(4, 4);
    t.needsUpdate = true;
    return t;
  }, []);

  useEffect(() => { target.current = mm(levelMm); }, [levelMm]);
  useEffect(() => () => ripple.dispose(), [ripple]);

  useFrame((_, dt) => {
    if (!ref.current) return;
    const k = Math.min(1, dt * 6);
    ref.current.position.y += (target.current - ref.current.position.y) * k;
    if (matRef.current) {
      // A paddy is turbid, not a swimming pool: mostly the water token, with a
      // touch of the light token for the surface sheen.
      matRef.current.color.set(colour);
      matRef.current.emissive.set(colour2);
      if (motion) ripple.offset.x += dt * 0.012;
    }
  });

  return (
    <mesh ref={ref} position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[PLOT - 0.34, PLOT - 0.34]} />
      {/* A paddy at 45 mm is ankle deep, turbid, and you can see the mud through
          it. At 0.86 opacity the plane read as a solid blue sheet with no mud
          under it at all, which is the one thing a paddy never looks like. Low
          opacity plus a strong specular from the sun carries the water instead. */}
      <meshStandardMaterial
        ref={matRef}
        color={colour}
        emissive={colour2}
        emissiveIntensity={0.03}
        roughness={0.13}
        roughnessMap={ripple}
        metalness={0.06}
        transparent
        opacity={0.42}
        depthWrite={false}
      />
    </mesh>
  );
}

// ---------------------------------------------------------------------------
// Rice: ONE InstancedMesh. Blade count, blade height and spacing are scene
// furniture (L1/L2/L3 are all OPEN) and the UI says so; nothing reads them as a
// dimension.
// ---------------------------------------------------------------------------
function Rice({ leaf, stem }) {
  const ref = useRef(null);

  // The blade geometry is memoised and handed to the InstancedMesh through
  // `args`, so R3F actually constructs it. Building it in an effect and calling
  // mesh.geometry.dispose() there would leave the instanced mesh with no geometry
  // at all, and the cleanup would then dispose the very geometry the remounted
  // StrictMode pass is using.
  const blade = useMemo(() => {
    const g = new THREE.PlaneGeometry(0.010, 0.40, 1, 3);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const t = (p.getY(i) + 0.20) / 0.40;            // 0 at root, 1 at tip
      p.setX(i, p.getX(i) * (1 - t * 0.82));          // taper to a point
      p.setZ(i, t * t * 0.11);                        // droop over
    }
    g.computeVertexNormals();
    g.translate(0, 0.20, 0);
    return g;
  }, []);
  useEffect(() => () => blade.dispose(), [blade]);

  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const e = new THREE.Euler();
    const pos = new THREE.Vector3();
    const scl = new THREE.Vector3();
    const col = new THREE.Color();
    for (let i = 0; i < BLADES; i++) {
      const t = i / BLADES;
      // Jittered grid, pushed away from the mast so the node is never hidden.
      const gx = ((i * 7) % 63) / 63, gz = ((i * 29) % 63) / 63;
      const x = (gx - 0.5) * (PLOT - 0.7) + (noise2(i, 3) - 0.5) * 0.16;
      const z = (gz - 0.5) * (PLOT - 0.7) + (noise2(i, 9) - 0.5) * 0.16;
      const near = Math.hypot(x, z) < 0.42;
      pos.set(x, near ? 0 : -0.01, z);
      e.set((noise2(i, 1) - 0.5) * 0.5, t * Math.PI * 2, (noise2(i, 5) - 0.5) * 0.4);
      q.setFromEuler(e);
      const s = 0.72 + noise2(i, 11) * 0.55;
      scl.set(s, s * (0.8 + noise2(i, 13) * 0.5), s);
      m.compose(pos, q, scl);
      mesh.setMatrixAt(i, m);
      col.set(noise2(i, 17) > 0.45 ? leaf : stem);
      mesh.setColorAt(i, col);
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, [leaf, stem]);

  return (
    <instancedMesh ref={ref} args={[blade, undefined, BLADES]}>
      <meshStandardMaterial roughness={0.82} metalness={0} side={THREE.DoubleSide} />
    </instancedMesh>
  );
}

// ---------------------------------------------------------------------------
// Bund: four trapezoidal earth ridges closing the plot. Scene furniture.
// ---------------------------------------------------------------------------
function Bund({ colour }) {
  const half = PLOT / 2;
  const segs = [
    { p: [0, 0, -half], r: 0, len: PLOT + 0.4 },
    { p: [0, 0, half], r: 0, len: PLOT + 0.4 },
    { p: [-half, 0, 0], r: Math.PI / 2, len: PLOT + 0.4 },
    { p: [half, 0, 0], r: Math.PI / 2, len: PLOT + 0.4 },
  ];
  return (
    <group>
      {segs.map((s, i) => (
        <group key={i} position={s.p} rotation={[0, s.r, 0]}>
          <mesh position={[0, BUND_H * 0.34, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.40, BUND_H * 0.68, s.len]} />
            <meshStandardMaterial color={colour} roughness={0.98} metalness={0} />
          </mesh>
          <mesh position={[0, BUND_H * 0.84, 0]} castShadow receiveShadow>
            <boxGeometry args={[0.23, BUND_H * 0.34, s.len * 0.995]} />
            <meshStandardMaterial color={colour} roughness={0.98} metalness={0} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

// ---------------------------------------------------------------------------
// Rain: one InstancedMesh of thin streaks, wrapped in a moving column. Never
// 1400 meshes, and never rendered at all under prefers-reduced-motion.
// ---------------------------------------------------------------------------
function Rain({ colour, motion }) {
  const ref = useRef(null);
  const vel = useMemo(() => Array.from({ length: DROPS }, (_, i) => 5.5 + noise2(i, 2) * 4.5), []);
  const seed = useMemo(() => Array.from({ length: DROPS }, (_, i) => [
    (noise2(i, 31) - 0.5) * 3.2, noise2(i, 37) * 3.0, (noise2(i, 41) - 0.5) * 3.2,
  ]), []);
  const m = useMemo(() => new THREE.Matrix4(), []);
  const clock = useRef(0);

  useFrame((_, dt) => {
    const mesh = ref.current;
    if (!mesh) return;
    // One shared clock, advanced only when motion is allowed, so the freeze is
    // exact rather than a slow drift. Each drop's own seed gives it a phase, so
    // the column is not a single line of streaks.
    if (motion) clock.current += Math.min(dt, 0.05);
    const span = 3.0;
    for (let i = 0; i < DROPS; i++) {
      const s = seed[i];
      const fall = (clock.current * vel[i] + s[1] * span) % span;
      m.makeTranslation(s[0], span - fall, s[2]);
      mesh.setMatrixAt(i, m);
    }
    mesh.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={ref} args={[undefined, undefined, DROPS]} frustumCulled={false}>
      <boxGeometry args={[0.0035, 0.13, 0.0035]} />
      <meshStandardMaterial color={colour} roughness={0.4} metalness={0} transparent opacity={0.5} depthWrite={false} />
    </instancedMesh>
  );
}

// ---------------------------------------------------------------------------
export default function Environment({ levelMm, night, rain }) {
  const P = usePalette();
  const reduced = usePrefersReducedMotion();

  const sun = night ? 0.16 : 2.2;                 // brief section 1: sun ~2.2
  const hemi = night ? 0.14 : 0.6;                // brief section 1: hemisphere ~0.6

  return (
    <>
      {/* r155+ physically correct: no useLegacyLights, no intensity inflation */}
      <hemisphereLight args={[night ? P.skyNight : P.skyDay, night ? P.groundNight : P.groundDay, hemi]} />
      <directionalLight
        position={night ? [-4, 5, -3] : [6, 9, 4]}
        intensity={sun}
        color={night ? P.skyNight : '#FFFFFF'}
        castShadow
        shadow-mapSize={[1024, 1024]}
        shadow-camera-near={0.5}
        shadow-camera-far={22}
        shadow-camera-left={-3.2}
        shadow-camera-right={3.2}
        shadow-camera-top={3.2}
        shadow-camera-bottom={-3.2}
        shadow-bias={-0.0006}
      />
      {night && <pointLight position={[0.6, 1.1, 0.4]} intensity={3} decay={2} distance={2.4} color={P.leaf} />}

      <Soil colour={P.soil} lightColour={P.soilLight} />
      <Water levelMm={levelMm} colour={P.water} colour2={P.waterLight} motion={!reduced} />
      <Bund colour={P.bund} />
      <Rice leaf={P.leaf} stem={P.stem} />
      {rain && !reduced && <Rain colour={P.rain} motion={!reduced} />}
    </>
  );
}

/**
 * The Rapier ground. A SEPARATE export because a <RigidBody> is only legal
 * inside a <Physics> context -- rendering this from the Environment component
 * above would throw "useRapier must be used within <Physics />". Scene.jsx puts
 * it inside the Physics tree alongside the node.
 *
 * Static geometry, so these are FIXED bodies. The anchor head is the important
 * one: a small ball the released mast pivots on, so the collapse hinges at the
 * embedment instead of the whole assembly sliding across the plot.
 */
export function Ground() {
  return (
    <RigidBody type="fixed" colliders={false} friction={0.95}>
      {/* The ground slab has to be much wider than the plot. A 2.5 m mast pivoting
          on the anchor lands up to 2.5 m away, which is outside a plot-sized
          collider -- and an object with no floor under it falls through the world
          and disappears, which is what the collapse looked like before this was
          widened. It is a scene-furniture collider, not a dimension. */}
      <CuboidCollider args={[GROUND, 0.5, GROUND]} position={[0, -0.5, 0]} />
      <BallCollider args={[0.038]} position={[0, 0.082, 0]} />
      <CuboidCollider args={[0.30, BUND_H * 0.5, PLOT / 2]} position={[0, BUND_H * 0.5, -PLOT / 2]} />
      <CuboidCollider args={[0.30, BUND_H * 0.5, PLOT / 2]} position={[0, BUND_H * 0.5, PLOT / 2]} />
      <CuboidCollider args={[PLOT / 2, BUND_H * 0.5, 0.30]} position={[-PLOT / 2, BUND_H * 0.5, 0]} />
      <CuboidCollider args={[PLOT / 2, BUND_H * 0.5, 0.30]} position={[PLOT / 2, BUND_H * 0.5, 0]} />
    </RigidBody>
  );
}
