# MASTER PROMPT — AGRI-GRID V2 Interactive 3D Instrument (with physics)

> This is the authoritative brief for the `/instrument` 3D page. Subagents receive it
> verbatim plus a file-ownership block. Do not deviate from the pinned versions or the
> bundle budget; both were verified against the live npm registry on 2026-09-28.

---

## 0. MISSION

Build a **real-time, interactive 3D model of the AGRI-GRID V2 telescoping field node**,
integrated into the existing AGRI-GRID website, with **genuine physics** — and with the
engineering data it is derived from **visible and traceable inside the model**.

The differentiator is NOT that it looks good. It is that **every dimension in the scene
carries its provenance and every stress colour is computed from real mechanics.** A pretty
3D model with invented numbers is the exact Round-1 failure mode we are escaping.

### Hard non-negotiables

1. **No fabricated measurements.** Any badge reading `MEASURED` may only appear if fed by a
   real API payload. Static geometry is `ASSUMPTION`/`DERIVED`/`DIRECT SOURCE`. Never
   invent a range, a battery life, an IP rating or an accuracy figure in the 3D scene.
2. **Physics must be computed, not animated.** Deflection comes from beam equations, cable
   sag from catenary maths, buoyancy from displaced volume. No keyframed fake wobble.
3. **Bundle budget: the 3D page must add ≤ 300 kB gzip to the MAIN bundle — in practice
   zero.** The main bundle is already 855 kB and Vite already warns about the 500 kB
   chunk limit. `three` alone is ~170 kB gzip. **The entire 3D scene must be
   `React.lazy`-loaded and split into its own chunk.** This is the single most likely way
   this task fails; treat it as a hard gate, not a nicety.
4. **No new runtime dependencies** beyond the pinned list. No leva, no postprocessing, no
   loaders, no GSAP, no physics library beyond Rapier.
5. **It must work on a mid-range laptop and a phone.** Cap DPR at 2, no shadows on mobile,
   no MSAA on low-power paths.

---

## 1. STACK — pinned, verified

| Package | Version | Why this exact one |
|---|---|---|
| `three` | `0.186.1` | r155+ is physically-correct lighting + `ColorManagement` on by default. Use physically-correct intensities, not legacy values |
| `@react-three/fiber` | `9.8.1` | **peer requires `react >=19 <19.4`** |
| `@react-three/drei` | `10.7.9` | requires `@react-three/fiber ^9.0.0`, `three >=0.159` |
| `@react-three/rapier` | `2.2.0` | Rapier (WASM) — deterministic, far cheaper than cannon-es. Use ONLY where a rigid-body sim genuinely earns its cost |
| `react` / `react-dom` | **PIN to `19.3.0` — change `"^19.2.8"` to `"19.3.0"`** | `^19.2.8` floats and will break R3F's peer range the moment React 19.4 publishes |
| `@types/three` | latest matching 0.186 | dev-only |

**Install:** `npm i three@0.186.1 @react-three/fiber@9.8.1 @react-three/drei@10.7.9 @react-three/rapier@2.2.0 && npm i -D @types/three`

### three.js r155+ gotchas (get these wrong and the scene looks wrong)
- `renderer.outputColorSpace = SRGBColorSpace` is the default; do **not** re-set it to
  `LinearSRGBColorSpace`.
- Lights are physically correct: `directionalLight` intensity ≈ 1–3, `pointLight` intensity
  is in **candela** and falls off with distance². A `pointLight intensity={5}` at 2 m is
  nearly black. Use `intensity={20}`-ish and `decay={2}`, or drive it with
  `useHelper`/probe values.
- `MeshStandardMaterial` roughness/metalness, not phong. Outdoor daylight: sun
  `intensity≈2.2`, hemisphere fill `≈0.6`.
- `THREE.ColorManagement` means `new THREE.Color('#2F7D46')` is interpreted as sRGB — pass
  colours as CSS hex strings and do not pre-convert.

---

## 2. WHAT TO BUILD

### 2.1 The instrument (geometry must match the real design)
Model the actual AGRI-GRID V2 from `documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md`:

- **3 telescoping sections**, 32 / 25 / 20 mm OD, 2.0 / 1.2 / 0.8 m, extending to ~2.4 m.
  Cross-sections are **pentagonal**, not round (product research: non-circular sections stop
  anti-rotation and self-align — Hastings "no-twist", Skt Penta-Pole).
- **Lock collars** at each joint with a **positive split-pin** (a real modelled pin, and it
  can be *removed* to demonstrate collapse).
- **Electronics enclosure** 180×200×140 mm, **white**, at ~1.2 m, with a visible gasket
  seam, 4 gland bosses, and one **ePTFE vent** on the top face.
- **Solar panel** 260×170 mm on a bracket, tilt 20°, **standoff 25 mm** above the enclosure.
- **Antenna** telescopic whip ~87 mm (1/4-wave at 866 MHz), ≤2–3 dBi.
- **Sensor head** at the base: a **100 mm HDPE stilling well** (perforated, open bottom) with
  the ultrasonic inside, plus **two screw-in soil probe cartridges at 10 cm and 30 cm**.
- **Ground anchor** with the PVC/HDPE waterline sleeve at the bottom 300 mm.
- **Cable**: segmented internal runs with a **visible designed service loop at each joint**.

### 2.2 The environment
Paddy field, not a void: a soil plane with a displaced surface, a **water plane whose level
is animated** between 0 and 15 cm, rice plants (instanced, LOD'd, cheap), a bund, and a
**sky/HDRI-free gradient environment** using a hemisphere light. Toggle: paddy / rain /
night. Rain should be a cheap instanced or shader effect, never 5000 meshes.

### 2.3 The interactions
| Control | Behaviour |
|---|---|
| `Extend` slider | 0 → 2400 mm telescoping, kinematically driven, with the overlap (≥150 mm) visibly respected |
| `Remove pin` | Releases the top joint; the mast **falls under Rapier** and a `SAFETY` warning appears |
| `Wind` slider | 0–20 m/s. Drives **computed** mast tip + deflection, and the 8.5 N figure at 16.7 m/s must reproduce |
| `Water level` slider | 0–15 cm. Moves the water plane, the stilling-well reading, and the displayed depth |
| `Section` toggles | Transparent cutaway of the mast showing the internal cable routing |
| `Explode` slider | Separates the assembly along the axis for the exploded view |

### 2.4 The engineering overlay (this is the point)
A toggleable **data layer** over the 3D scene:
- A **vertical datum chain** drawn as dimension lines: `SOLAR → ELECTRONICS → WATERLINE →
  WATER SENSOR → SOIL SURFACE → 10 cm probe → 30 cm probe → ANCHOR`.
- Every dimension labelled with its **provenance tag** (`DIRECT SOURCE` / `DERIVED
  CALCULATION` / `ENGINEERING RANGE` / `PROTOTYPE ASSUMPTION`) and a tooltip linking to the
  dimension-master-table row.
- A **stress/colour overlay on the mast** driven by computed bending moment from the live
  wind slider, with the legend `negligible / watch / critical` and the actual MPa values.
- A **staff gauge** next to the stilling well showing the physical reference, so the digital
  reading has something to be checked against.
- A **live telemetry strip** fed by the existing `/agri/stream` endpoint *when in live mode*,
  and reading `NO TELEMETRY — demo geometry` when not. **Never fabricate a packet.**

---

## 3. PHYSICS — compute it, don't fake it

All in plain JS (`physics.js`), no dependencies, unit-tested in the same file's assertions.
**Show the formula in a comment above each function.**

1. **Cantilever tip deflection**, `δ = FL³/(3EI)`, for Ø32 GI tube
   (I = 2.62×10⁴ mm⁴, E ≈ 200 GPa for steel / 69 GPa for Al 6063).
   `I` and the 8.5 N wind force at 2.5 m are already derived in the dimension master table —
   use those exact numbers.
2. **Wind load** `F = ½ρv²A`, with `A = 0.05 m²` (panel 0.03 + enclosure 0.02), `ρ = 1.225`.
3. **Catenary cable sag** through the service loops: solve
   `y = a·cosh(x/a) − a` for the sag parameter from cable length and span.
4. **Buoyancy / water load** on the submerged sensor head: displaced volume × density.
5. **Tipping margin**: centre of gravity vs the anchor footprint. CG must be *stated as
   unmeasured* — the matrix marks it `NOT STARTED`, so the overlay must say so rather than
   show a fake number.
6. **Rapier** only for: the released-pin mast collapse, a knocked-loose probe, and a
   dropped sensor cartridge. Nothing else.

`physics.js` must export pure functions plus a `SELFTEST` array of
`{ name, expected, got, tol }` that the verification agent can run headlessly.

---

## 4. INTEGRATION

- New route `/instrument` in `App.jsx`, nav entry in `Layout.jsx` (sidebar + topbar),
  using the existing `lucide-react` icon set.
- `const Instrument3D = lazy(() => import('./pages/Instrument3D.jsx'))` wrapped in
  `<Suspense>` with a themed fallback that matches the existing CSS.
- **Reuse the existing design system**: `.page-title`, `.page-sub`, `.card`, `.badge`,
  `.kpi`, `.tbl`, and the CSS variables in `src/theme.css`
  (`--dark #073B2A`, `--green #2F7D46`, `--accent #79C95B`, `--water #2D78B7`,
  `--amber #D99A25`, `--red #C94D3D`). **Do not invent new colours.**
- Respect `useMode()` from `ModeContext.jsx` for the telemetry strip.
- Accessibility: keyboard-operable sliders, `prefers-reduced-motion` disables the rain and
  the auto-orbit, and the page must be usable with the canvas hidden.

---

## 5. FILE OWNERSHIP — non-overlapping, do not touch another agent's files

| Agent | Owns (create/edit) | Must not touch |
|---|---|---|
| **A — Geometry & dimensions** | `src/three/dimensions.js`, `src/three/geometry.js` | anything else |
| **B — Physics** | `src/three/physics.js` | anything else |
| **C — Scene, UI, integration** | `src/three/Scene.jsx`, `src/three/Instrument.jsx`, `src/three/Environment.jsx`, `src/three/Overlay.jsx`, `src/pages/Instrument3D.jsx`, `src/App.jsx`, `src/components/Layout.jsx`, `src/theme.css`, `package.json` | `dimensions.js`, `geometry.js`, `physics.js` |
| **D — Verification & rating** | nothing (read-only) + a report | everything |

A and B run in parallel. C starts once A and B are done. D runs last. **Do not guess
another agent's exports — read their file.**

### The contract between them
```js
// dimensions.js
export const DIMENSIONS = { /* id -> { value, unit, basis, note, group } */ }
export const TAGS = { DIRECT_SOURCE:'DIRECT SOURCE', DERIVED:'DERIVED CALCULATION',
  RANGE:'ENGINEERING RANGE', ASSUMPTION:'PROTOTYPE ASSUMPTION' }
export const DATUMS = { A:'mast axis', B:'ground / plot floor', C:'enclosure plane' }

// geometry.js
export function buildInstrument(opts) -> { group, joints, sensors, anchor, parts, dispose() }

// physics.js
export function tipDeflection({ force, length, tube }) -> mm
export function windForce({ v, area }) -> N
export function catenarySag({ span, length, weight }) -> mm
export function buoyancy({ displacedVolumeCm3, medium }) -> N
export const SELFTEST -> [{ name, expected, got, tol }]
```

---

## 6. VERIFICATION GATE — all must pass or the work is not done

1. `npm run lint` → 0 errors.
2. `npm run build` → succeeds. **Report the main-chunk size before and after**; the 3D
   code must not be in the main chunk. If main chunk grew by more than ~5 kB, the split
   failed.
3. `SELFTEST` from `physics.js` runs headlessly and all entries pass.
4. The deflection at 16.7 m/s reproduces **8.5 N** and the resulting tip deflection is in
   the sub-millimetre range (this is the correct, counter-intuitive result — a 32 mm tube
   barely moves. **Do not exaggerate it to look dramatic.**)
5. Every dimension rendered in the scene has a provenance tag. No exceptions.
6. No `MEASURED` badge appears without a live API payload behind it.
7. Main-bundle `three` import does not exist outside the lazy boundary.

---

## 7. HONESTY RULES (non-negotiable, and they are the point)

- If a number is not in the dimension master table, you may **not** invent it — label it
  `PROTOTYPE ASSUMPTION` and list it as an unknown.
- The CG/tipping, buckling and anchor-reaction numbers are `NOT STARTED` in our research.
  The 3D must show them as **unknown**, not as computed.
- Do not show a battery-life, range or IP-rating number in the 3D unless it is tagged and
  sourced.
- It is **correct and desirable** for the model to be visibly incomplete. Round 2 judges a
  working prototype, and honest incompleteness beats confident fabrication.

## 8. DONE MEANS

The page loads at `/AGRI-GRID/instrument`, runs at 60 fps on a laptop, adds no measurable
weight to the main bundle, shows the datum chain with provenance tags, responds to wind and
water and the removed pin with **computed** physics, and contains **zero** numbers that are
not either tagged or fed by the API.
