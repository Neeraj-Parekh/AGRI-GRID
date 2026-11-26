# AUDIT-FRONTEND.md

Adversarial frontend / 3D-web audit for AGRI-GRID (PCCOE IGC Round-2). Scope: `frontend/src/` including `frontend/src/three/`, `frontend/vite.config.js`, `frontend/index.html`, `backend/agri_api.py` only where the LiveWire panel links to it. Only file touched by this audit pass: `documentation/round2/AUDIT-FRONTEND.md`.

Evidence tags used throughout: `[EVIDENCE]` ran this session, `[ENGINEERING INFERENCE]`, `[DESIGN RECOMMENDATION]`, `[ASSUMPTION]`, `[OPEN QUESTION]`.

---

## 1. Inventory

Run: `find frontend/src -type f` and `wc -l`; 50 files, ~9,187 source lines (8 text-noise lines are the binary image include). Hot/big files are the two registry files and the two main scene pages. All dimensions live in `dimensions.js` (V2 mast) or `hardware.js` (Rev 1 node); nothing is typed into JSX.

| File | LOC | Role |
|---|---:|---|
| `frontend/src/three/geometry.js` | 981 | Instrument (V2 mast) procedural geometry |
| `frontend/src/three/dimensions.js` | 870 | Dimension registry, single source of truth for mast |
| `frontend/src/three/hardware.js` | 761 | Hardware (Rev 1 node) data module + `cm()` boundary |
| `frontend/src/three/physics.js` | 584 | Pure physics solvers + 37-entry SELFTEST |
| `frontend/src/pages/Instrument3D.jsx` | 532 | Mast page: sliders, readout, canvas boundary |
| `frontend/src/theme.css` | 434 | Design tokens + reduced-motion media queries |
| `frontend/src/three/Environment.jsx` | 421 | Sky, ground, rain, `usePrefersReducedMotion` |
| `frontend/src/three/ProductViewer.jsx` | 389 | Hardware viewer: WebGL probe, OrbitControls, modes |
| `frontend/src/pages/Hardware.jsx` | 383 | Hardware page, BOM table, open items, downloads |
| `frontend/src/three/Scene.jsx` | 337 | R3F `<Canvas>` wrapper (lazy-loaded) |
| `frontend/src/three/Overlay.jsx` | 307 | Tags, datums, labels, projections |
| `frontend/src/three/Instrument.jsx` | 275 | Physics-driven mesh + Rapier collider |
| `frontend/src/three/HardwareLabels.jsx` | 212 | DOM chip layer over canvas |
| `frontend/src/pages/Evidence.jsx` | 203 | Live evidence panel |
| `frontend/src/pages/LiveWire.jsx` | 186 | Packet stream + link health |
| `frontend/src/App.css` | 184 | Page chrome CSS |
| `frontend/src/three/GridTopology.jsx` | 164 | Gateway + 3 nodes + LoRa links |
| `frontend/src/three/HeltecBoard.jsx` | 128 | Heltec PCB geometry |
| `frontend/src/three/Wiring.jsx` | 123 | GPIO leads |
| `frontend/src/index.css` | 111 | Base CSS |
| `frontend/src/three/hardwareMaterials.js` | 106 | PBR materials |
| `frontend/src/pages/Intelligence.jsx` | 98 | Analytics page |
| `frontend/src/three/FlowCallouts.jsx` | 89 | Data/power flow annotations |
| `frontend/src/three/JSNUltrasonic.jsx` | 82 | Sensor geometry |
| `frontend/src/context/ModeContext.jsx` | 78 | Live/demo toggle + polling |
| `frontend/src/three/Enclosure.jsx` | 77 | Enclosure mesh |
| `frontend/src/data/demo.js` | 73 | Demo fields/nodes |
| `frontend/src/three/hwTextures.js` | 70 | Textures |
| `frontend/src/three/HardwarePart.jsx` | 66 | Part renderer |
| `frontend/src/pages/Overview.jsx` | 66 | Landing |
| `frontend/src/three/SoilMoisture.jsx` | 64 | Sensor geometry |
| `frontend/src/three/FieldNode.jsx` | 64 | Node renderer |
| `frontend/src/components/FieldMap.jsx` | 64 | Leaflet map |
| `frontend/src/components/Layout.jsx` | 59 | Shell |
| `frontend/src/three/BatteryPack.jsx` | 60 | Power geometry |
| `frontend/src/three/DS18B20.jsx` | 53 | Sensor geometry |
| `frontend/src/App.jsx` | 52 | Router + bundle gate |
| `frontend/src/three/SolarPanel.jsx` | 51 | Panel geometry |
| `frontend/src/lib/idw.js` | 51 | IDW over lon/lat |
| `frontend/src/pages/FieldDetail.jsx` | 49 | Field page |
| `frontend/src/three/StillTube.jsx` | 48 | Stilling tube |
| `frontend/src/three/Antenna.jsx` | 48 | Antenna geometry |
| `frontend/src/pages/Fields.jsx` | 43 | Fields list |
| `frontend/src/components/IdwPanel.jsx` | 34 | IDW component |
| `frontend/src/pages/Reports.jsx` | 21 | Reports + settings |
| `frontend/src/components/FieldArt.jsx` | 21 | Field art |
| `frontend/src/components/Charts.jsx` | 8 | Chart wrapper |
| `frontend/src/main.jsx` | 5 | Entry |

Plus 2 binary assets under `frontend/src/assets/` (not counted). LOC budget: ~9,187 text lines, dominated by the two registries and `geometry.js`, which is consistent with the project claim that geometry is generated, not hand-lit. `[EVIDENCE]`

---

## 2. Lint verdict

Command `[EVIDENCE]`: `cd frontend && npx oxlint`
Result: **0 errors, 36 warnings.** Claimed baseline was 0 errors / 33 warnings, so the warning count drifted +3 this session; no new errors. `package.json` has no `--max-warnings` threshold wired into the script, so a CI gate set to `--max-warnings=0` would currently fail. `[EVIDENCE]`

Sample residual (full list captured from the run, grouped by rule):

- 13 × `react(immutability)` in `Instrument.jsx`, `Overlay.jsx`, `HardwareLabels.jsx`, `Environment.jsx`, `ProductViewer.jsx`: mutation of props/refs inside render passes (e.g. `Overlay.jsx:144-145` mutating the `anchors` object passed as props).
- 11 × `react-hooks(exhaustive-deps)` across `ModeContext.jsx`, `FieldMap.jsx`, `Instrument3D.jsx`, `LiveWire.jsx`.
- 4 × `react(set-state-in-effect)` in `ModeContext.jsx` (lines 25, 41), `Instrument.jsx:103`, `LiveWire.jsx:27`.
- 4 × `react(only-export-components)` in `ModeContext.jsx`, `Environment.jsx`, `Overlay.jsx`.
- 4 × `react(refs)`/`react-hooks` in remaining.
Top offenders: `src/three/Instrument.jsx` (8 warnings), `src/pages/LiveWire.jsx` (6), `src/three/Overlay.jsx` (5), `src/context/ModeContext.jsx` (4), `src/three/Environment.jsx` (3). `[EVIDENCE]`

Note for the "physics 37/37" audience: lint does not include any physics rule and there is no `eslint`/Jest/Vitest pipeline; `package.json` exposes only `dev`, `build`, `postbuild`, `lint`, `preview`. `[EVIDENCE]`

---

## 3. Build verdict

Command `[EVIDENCE]`: `cd frontend && npm run build` (Vite 8.3.0 / Rolldown). Total transform: 3,053 modules; elapsed 51.47 s. Output (compressed sizes from the Vite report):

| Chunk / asset | Size (kB) | gzip (kB) |
|---|---:|---:|
| `dist/assets/index-*.js` (entry chunk) | 893.85 | 266.38 |
| `dist/assets/Environment-*.js` (shared 3D core: three, R3F, drei, Rapier, Environment) | 3,238.25 | 1,114.63 |
| `dist/assets/Instrument3D-*.js` (page) | 56.87 | 20.69 |
| `dist/assets/ProductViewer-*.js` (page) | 39.30 | 11.75 |
| `dist/assets/index-*.css` | 44.11 | 12.70 |

- Entry chunk (`index-*.js`) contains **0 occurrences of `THREE`** when grepped. `[EVIDENCE]` The claim "three.js absent from the entry chunk" holds for this build.
- However, the *next* thing a visitor to `/hardware` downloads is the 3.2 MB `Environment-*.js` chunk, which contains three plus R3F plus drei plus Rapier plus `rapier2` (`rapier` hits = several thousand in that file). `[EVIDENCE]` The code-splitting gate in `App.jsx` (dynamic `lazy(() => import('./pages/Instrument3D.jsx'))`) achieves the letter of "THREE must not enter the entry chunk" but every hardware/instrument route still pulls the full 3.2 MB chunk as a single monolith, with no manual `rollupOptions.output.manualChunks`. Vite/Rolldown even printed its own `Some chunks are larger than 500 kB` warning. `[EVIDENCE]`
- `index.html` ships only the entry script; no prefetch hints for the 3.2 MB chunk, so the first 3D page is a cold pull. `[EVIDENCE]`
- No sourcemaps shipped (`find dist -name '*.map'` → 0; no `sourceMappingURL` comment in the JS). `[EVIDENCE]`
- The `postbuild` step copies `dist/index.html` to `dist/404.html` for GitHub Pages. `[EVIDENCE]`

Caveat `[ENGINEERING INFERENCE]`: the 3.2 MB figure is dominated by minified three + rapier text (constant-looking strings, not asset binary), but because there is no chunk report I did not split "three" from "drei" quantitatively this session. Re-derive with `vite build --mode` + `rollup-plugin-visualizer` if a judge asks.

---

## 4. Physics verdict

File: `frontend/src/three/physics.js` (584 LOC), pure math, zero imports. It exports 8 solver functions (`tipDeflection`, `windForce`, `catenarySag`, `buoyancy`, `bendingStress`, `tippingMargin`, `arcLengthOf`, plus helpers) and one self-evaluation array, `SELFTEST`, of **37 entries**. `[EVIDENCE]`

Re-derivation `[EVIDENCE]` this session:

```text
$ node (ESM import of physics.js)
entries 37  pass 37  fail 0
```

Every one of the 37 entries was re-evaluated against its hardcoded `expected`/`tol` (with the two `null === null` guards in place). All pass. `[EVIDENCE]`

Falsifiability check on the assertions (read the array, not just the count):

- **Falsifiable against independent numbers** for 30 entries: documented anchors (8.5 N wind at 16.7 m/s; 8.4486 mm tip deflection; sag 61.45 / 139.30 / 200.30 / 292.34 / 507.82 mm; buoyancy 1.9653 / 1.9554 / 2.0104 / 3.9306 N; stress 1 / 13.0076 / 274.8092 MPa). These are checked to 1e-3 or tighter. `[EVIDENCE]`
- **Null-rejection entries (5):** `windForce({ v:16.7 })`, `catenarySag(..., weight:0)`, `buoyancy(..., 'brackish')`, `bendingStress(..., sectionModulus:0)`, `tippingMargin` cases. These are falsifiable only in the "did it return null" sense; a returned `0` would also slip past a naive `Math.abs(expected - got) <= tol`, and the file explicitly adds two guard entries (`=== null ? 1 : 0`) to close that loophole. `[EVIDENCE]`
- **Two degenerate entries** are slightly tautological: `tipDeflection(...) / 2500` is only checking the unit-ratio arithmetic, and the `tippingMargin` "formula" entries at the tail feed synthetic (100 N / 1000 mm) numbers to exercise the solver branch, not the product. Those are honest ("checks the formula, it says nothing about the product") but a reviewer could still read them as "37/37 physics verified" without realising ~7 of them are guards/tautologies. `[EVIDENCE]`
- **Defect class:** there is **no `npm test` script, no test runner, no test file.** `SELFTEST` is a frozen *export*, not something any CI runs; the count of "37/37" is a manual readout. `npm run lint` does not touch it. `[EVIDENCE]` Anyone re-running must do what this audit did (node import + manual evaluation).
- Worth recording as a real finding in the physics itself (not just the tests): `SOLVER_NOTES.d2` documents that the corrections doc computes bending stress as `M/I` and is **16× low** (correct is `M/Z`, `Z = I/c`); case D (300 N farmer push) is 274.8 MPa and exceeds the ~250 MPa yield the same table calls "safe". This is already surfaced in `Instrument3D.jsx`, but it is a real upstream defect in the research docs, not a code bug. `[EVIDENCE]`

Bottom line: the solvers are honest and null-preserving; the "37/37" is real for this array but it is a static data export, not an automated suite. `[ENGINEERING INFERENCE]`

---

## 5. Two-node fork

`frontend/src/three/hardware.js`: `[EVIDENCE]`

- Line 34–37 header comment: "V2 re-engineered node: 180 × 200 × 140 mm white IP67 … Rev 1 hackathon node: 160 × 110 × 75 mm grey IP65".
- Line 198: `enclosure` part `dims: { w: 160, h: 110, d: 75 }` (the value actually rendered).
- Line 561: `note: 'The node enclosure is 160 x 110 x 75 mm grey IP65 per the prompt BOM; the V2 mast registry carries 180 x 200 x 140 mm white IP67 (E1) with DD-05 freezing white on thermal grounds.'` — this is the "prompt BOM fork" the user named.
- Also recorded under `HARDWARE_UNKNOWN.enclosureRevision` and `HARDWARE_UNKNOWN.solarRevision`. Solar panel: 84 × 70 × 3 mm (Rev 1, rendered) vs 260 × 170 × 18 mm (V2 registry).

User visibility: **yes, but only in text, not in 3D** — the 3D `ProductViewer` renders the Rev 1 160 mm grey box (`Enclosure.jsx` reads `cm(D.w)…`). The fork surfaces on `/hardware` in two places: the enclosure row of the component table ("IP65 junction box · 160×110×75") and the "Open items and revision conflicts" table, which prints `enclosureRevision.note/why` verbatim. A casual reviewer who only looks at the 3D viewer does not see which revision ships. `[EVIDENCE]`

Reference numbers `[EVIDENCE]`: backend/master table E1 = 180 × 200 × 140; component sizes JSON/enclosure = 180 × 200 × 140 (design). Cross-assembly audit argues 160−75 is the Rev-1 fork. Nothing in the React code picks up the 180 mm value — it is a registry-only conflict documented rather than reconciled (as intended).

---

## 6. Unit convention

`frontend/src/three/hardware.js` declares (comment block, lines 8 and 30–35, helpers lines 625–628): **all dimensions in this file are millimetres**, and `CM = 0.1` so `cm(v) = v × 0.1` converts mm → cm, because `1 scene unit = 1 cm`. `[EVIDENCE]`

- `Enclosure.jsx`, `HeltecBoard.jsx`, `SolarPanel.jsx`, `FieldNode.jsx`, `BatteryPack.jsx`, etc. call `cm(D.w)` etc. at the component boundary; no component multiplies by `0.1`/`0.001` itself. `[EVIDENCE]`
- The V2 mast path is separate: `frontend/src/three/geometry.js` uses `W = e => e * 0.001` (mm → m) and `meta.units = 'model in metres, dimension master table in mm'`. So the **two 3D scenes use two different base units (cm vs m)**, but each is internally consistent and each owns its own camera rigs. No silent ×10 is present at the component level in this session's checks. `[EVIDENCE]`
- `[OPEN QUESTION]` whether the Blender mm-native export (`public/blender/out/… .stl: millimetre units`) and the React cm/m scales line up at model-load time is off-scope for this audit (Blender is the ELECTRONICS/swarm-owner side); the STL/OBJ files I inspected still declare mm units alongside cm-scale JS scenes, but no consumer loads them at runtime.

---

## 7. Accessibility / security checklist

Accessibility (one pick: reduced-motion + canvas labs): `[EVIDENCE]`

| Check | Status |
|---|---|
| `prefers-reduced-motion` honoured | Yes — `Environment.jsx` `usePrefersReducedMotion()` reads the media query into state (re-rend on change); `Scene.jsx` turns `autoRotate` off and `ProductViewer.jsx` turns auto-orbit + link pulses off and switches `frameloop="demand"` under reduced motion. CSS `theme.css@324`, `@422` adds the media queries. |
| Canvas has an accessible name | **No.** Neither `<Canvas>` in `Scene.jsx:297` nor the one in `ProductViewer.jsx` has an `aria-label` / `role="img"` / title. Only the DOM sibling fallbacks and HUD chips are labelled. `[EVIDENCE]` |
| Keyboard operation of orbit controls | Partial — OrbitControls is draggable only; every control on the panel is a real `<button>` with `aria-pressed` and `<label for>` sliders (`aria-label`) are set. `[EVIDENCE]` |
| WebGL failure path | Yes — `ProductViewer.jsx` probes WebGL before creating a canvas and renders tables + explanation instead of a blank rectangle. `[EVIDENCE]` |
| Unmount cleanliness | Not verified this session (no runtime). `Instrument.jsx` creates a Rapier `<Physics>` world on a lazy route; I did not exercise unmount → GPU/Rapier leak in a browser. `[OPEN QUESTION]` |

Security: `[EVIDENCE]`

| Check | Status |
|---|---|
| Hardcoded secrets / API keys | None found. `grep` over `frontend/src` (no `.env` files in the repo either). |
| Backend endpoint | Default `http://localhost:8001` appears in `ModeContext.jsx`, `LiveWire.jsx`, `Reports.jsx` (built into the production bundle). Not a secret but it means a misconfigured deploy silently talks to localhost. `[EVIDENCE]` — the Settings page even exposes it in plaintext. |
| Hosted (GitHub Pages) base path | `vite.config.js` `base: '/AGRI-GRID/'`; `index.html` script src is rewritten to `/AGRI-GRID/assets/…` in build. `[EVIDENCE]` |
| CSP / auth on API | Not audited here (backend); no WebSocket used (fetch + 5 s polling). `[OPEN QUESTION]` for the ELECTRONICS/backend audit. |

---

## 8. Prioritised fix list

Each item is a `[DESIGN RECOMMENDATION]` — none is implemented in this audit.

1. `[DESIGN RECOMMENDATION]` Give every R3F `<Canvas>` an `aria-label` (and `role="img"`) describing what it shows, e.g. "3D model of the AGRI-GRID Rev 1 field node". Currently a screen-reader user gets only the tables. `[EVIDENCE]` (no label in `Scene.jsx` / `ProductViewer.jsx`).
2. `[DESIGN RECOMMENDATION]` Split the 3.2 MB `Environment-*.js` chunk. Add `build.rollupOptions.output.manualChunks` to separate `three`, `@react-three/fiber`, `@react-three/drei`, `@react-three/rapier`; route chunks should pull only what they need. The Instrument page does not need drei's `GridHelper` exports, and Hardware does not need Rapier. Vite's own "chunk larger than 500 kB" warning should be silenced by structure, not by raising the limit. `[EVIDENCE]`.
3. `[DESIGN RECOMMENDATION]` Add a real test runner. Wire `SELFTEST` behind a script (e.g. Vitest) with a typed `runSelfTest` that returns `{ pass, fail }` and fails on any miss; today there is no `npm test`, so "physics 37/37" is a manual readout. Also publish the five or six critical guards (8.5 N, 8.4486 mm, 507.82 mm, 274.8 MPa) as assertions with tolerances, not golden-in-golden. `[EVIDENCE]`.
4. `[DESIGN RECOMMENDATION]` Decide and publish the Rev 1 vs V2 revision policy in the UI. The rendered viewer shows the 160 mm grey box, while the component table only mentions the fork in an "open items" row. Either render a toggle (Rev 1 160 mm grey IP65 / Rev 2 180 mm white IP67) or state which one ships on the hero of `/hardware`, so a judge does not have to find `HARDWARE_UNKNOWN` to know what they are looking at. `[EVIDENCE]`.
5. `[DESIGN RECOMMENDATION]` Raise the lint bar incrementally: add `--max-warnings=0` only after fixing the four `set-state-in-effect` and four `refs-during-render` warnings (the real perf bugs), not before. The 4 `only-export-components` warnings are noise and can be left alone by moving constants out. `[EVIDENCE]`.
6. `[DESIGN RECOMMENDATION]` Move the default API base out of the bundle. Replace `'http://localhost:8001'` literals with a build-time `VITE_AGRI_API` (empty = demo mode, clear opt-in to a live URL), so a GitHub Pages bundle never accidentally polls localhost. `[EVIDENCE]`.
7. `[DESIGN RECOMMENDATION]` Run the 3.2 MB chunk through a browser smoke test before the pitch (Playwright, no install changes): (a) profile /hardware cold-load on 3G; (b) toggle reduced-motion mid-session to see if `usePrefersReducedMotion` state really re-renders; (c) unmount `/instrument` and check GPU/Rapier objects drop. `[OPEN QUESTION]` not run this session.
8. `[DESIGN RECOMMENDATION]` Document the three scene-scale conventions in one place (hardware in cm, instrument in m, Blender/stl in mm) next to the `cm()`/`W()` helpers so future code cannot quietly mix them. The helper comments exist but live in three different files. `[EVIDENCE]`.

---

## 9. I did not check / remains open

- `[OPEN QUESTION]` No browser/e2e run performed: WebGL on/off, Safari/Firefox tolerance, reduced-motion re-render, I.
- `[OPEN QUESTION]` No bundle size comparison against the claimed "<1 MB entry" after the real Rapier pull — the entry is 894 kB uncompressed, but the *per-page* download the user experiences is the 3.2 MB chunk; I did not measure the shipped gz weight beyond Vite's report.
- `[OPEN QUESTION]` No dependency security audit (npm audit) and no `npm install` — forbidden by task rules; lockfile unchanged.
- `[OPEN QUESTION]` Physics solvers were checked by static reason + SELFTEST, but no independent oracle (finite-element or hand re-derivation) was run; the d1/d2 discrepancies are taken as physics.js's own notes.
- `[OPEN QUESTION]` Accessibility: Tab order through the slider panel, colour-contrast ratios on the HUD, and screen-reader announcements for the canvas were not tested (no tooling).
- `[OPEN QUESTION]` Source files under `backend/` (LiveWire) beyond `agri_api.py` endpoints already listed are owned by the backend audit; I only confirmed `LiveWire.jsx` polls 5 endpoints and computes nothing locally.

---

FRONTEND VERDICT: The build entry chunk genuinely has 0 `THREE` hits and the 3D scene is correctly lazy-split, but the single shared `Environment-*.js` chunk is 3.2 MB, the lint count is 36 (not 33) warnings, and "physics 37/37" is a static, self-contained SELFTEST array rather than an automated suite; the Rev-1 160×110×75 mm fork is only surfaced in text on `/hardware`, not in the viewer.
