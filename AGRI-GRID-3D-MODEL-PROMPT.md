# AGRI-GRID — 3D MODEL PROMPT

> **Purpose:** Paste this entire document into a local coding agent (or a 3D-capable model) to build a real, interactive 3D model of the **AGRI-GRID Field Node** — the physical product — as a folder of discrete, reusable components. The model must reflect the *actual hardware we are building*, not a generic IoT box.
>
> **Deliverable:** A folder `product-3d/` containing one file per component, plus an assembly file, plus materials, plus a viewer page that renders the full node in the browser.

---

## 0. ROLE & OBJECTIVE

You are a hardware visualization engineer. Build a **Three.js / react-three-fiber** 3D model of the AGRI-GRID field sensor node, component by component, so a judge can rotate, explode, and inspect it — and see that it matches our documented hardware.

**Two required views of the same model:**
1. **Assembled** — the node as deployed in a paddy field.
2. **Exploded** — components pulled apart along the assembly axis, labelled.

**Honesty rule:** Do not invent components beyond the documented BOM. Do not claim the 3D model is a CAD-validated engineering drawing. Label it: *"Visualization model — representative geometry."*

---

## 1. EXISTING PROJECT INSPECTION (mandatory first step)

Before writing any 3D code:

1. Print the working directory.
2. List the existing repository structure.
3. Inspect `frontend/package.json`, `frontend/src/`, `frontend/vite.config.js`, `frontend/public/`.
4. Determine: is `three` / `@react-three/fiber` / `@react-three/drei` already installed? Is there an existing component library?
5. Run the existing app; capture startup behaviour, build status, console errors, broken routes.
6. Identify what is functional, partial, placeholder, or broken.
7. **Reuse the existing app.** The 3D product model becomes a new route (`/hardware`) inside the existing frontend, not a separate new project. Do not create a second site.

Do not start coding until inspection is complete. Then write a short internal plan of which files you will add.

---

## 2. OUTPUT FOLDER STRUCTURE (exact)

Create exactly this inside the existing frontend:

```
frontend/
├── src/
│   ├── data/
│   │   └── hardware.js              # BOM + dims + pin map + transforms (single source of truth)
│   └── product3d/                   # all 3D components live here
│       ├── FieldNode.jsx            # pre-assembled AGRI-GRID node (assembly of components below)
│       ├── HeltecBoard.jsx          # ESP32-S3 + SX1262 + OLED main board
│       ├── JSNUltrasonic.jsx        # JSN-SR04T waterproof ultrasonic water-level sensor
│       ├── DS18B20.jsx              # stainless temperature probe + cable
│       ├── SoilMoisture.jsx         # capacitive v1.2 soil sensor
│       ├── BatteryPack.jsx          # 18650 3400mAh + shield
│       ├── SolarPanel.jsx           # 6V/1W panel with bracket
│       ├── Enclosure.jsx            # IP65 junction box (lid opens)
│       ├── Antenna.jsx              # 865MHz SMA antenna + signal shell
│       ├── StillTube.jsx            # PVC stilling tube (water-level mounting)
│       ├── GridTopology.jsx         # 1 gateway + nodes A/B/C star topology with LoRa links
│       ├── Messages.jsx             # shared materials library
│       ├── Wiring.js                # GPIO-coloured wire curves (trigger/echo/OneWire/analog)
│       ├── ExplodedView.jsx         # assembled → exploded toggle + labels
│       └── ProductViewer.jsx        # scene, lights, camera, controls, export button
├── src/pages/
│   └── Hardware.jsx                 # page that hosts the viewer + hardware spec table
```

**Rules:**
- One component per file. No duplicated geometry across files.
- Every component must be importable standalone — used in the assembled view, the exploded view, and inside `GridTopology`.
- Dimensions and positions come from `hardware.js`. Never hardcode a millimetre in a component file.

---

## 3. BILL OF MATERIALS + REAL DIMENSIONS (single source of truth)

Put this in `src/data/hardware.js` and import from it in every component. Components must read dimensions from here, not hardcode.

### 3.1 Verified specifications (from Semtech / Espressif / Heltec datasheets)

| Chip / Part | Verified spec |
|---|---|
| **Heltec WiFi LoRa 32 V3** | 50.2 × 25.5 × 10.2 mm · ESP32-S3FN8 (Xtensa LX7 dual-core 240 MHz) + SX1262 · 0.96" 128×64 OLED · Type-C USB · SH1.25 battery header · IPEX1.0 antenna connector · 2×18 header pins |
| **SX1262 transceiver** | QFN 6×6 mm (48-pin) underneath its shielded can · 150–960 MHz · **+22 dBm max TX** · **−134 dBm sensitivity (SF12/BW125)** · **170 dB link budget** · ~120 mA TX / ~5 mA RX / **~1 µA sleep** · 1.8–3.7 V · SPI up to 16 MHz |
| **ESP32-S3** | 34 GPIO · 12-bit ADC (18 channels) · Deep sleep **~10 µA** · hibernation ~5 µA |
| **IN865 (India band)** | 865–867 MHz, **30 dBm EIRP max**, no duty-cycle restriction · DR0 = SF12/BW125 (250 bps) → DR5 = SF7/BW125 (5470 bps) · payload 51 B @ DR0–DR2, 115 B @ DR3–DR5 |
| **Realistic paddy range** | Dense crops (corn/sugarcane/paddy) **3–5 km** at SF12; light vegetation 5–10 km; open field 10–15 km |
| **JSN-SR04T** | Sealed IP67 ultrasonic, head ~Ø22 × 13 mm, cable 3 m × Ø6 |
| **DS18B20** | Waterproof stainless probe Ø6 × 50 mm, −55…+125 °C, ±0.5 °C, OneWire |
| **Capacitive soil v1.2** | Fork-style PCB ~98 × 23 × 5 mm per tine, corrosion-free |
| **18650 cell** | Ø18 × 65 mm, 3.7 V 3400 mAh |
| **IP65 junction box** | Grey ABS 160 × 110 × 75 mm, lid + gasket + 2 cable glands |

### 3.2 Component table

| # | Component | File | Dimensions (mm) | Material/Colour | Hex |
|---|---|---|---|---|---|
| 1 | Heltec WiFi LoRa 32 V3 (ESP32-S3 + SX1262 + OLED) | `HeltecBoard.jsx` | 50.2 × 25.5 × 10.2 | Matte black PCB | `#1A1A1A` |
| 2 | SX1262 RF shield can (on board) | `HeltecBoard.jsx` | 14 × 14 × 3 | Silver, brushed | `#C0C0C0` |
| 3 | 0.96" OLED display (on board) | `HeltecBoard.jsx` | 14.0 × 10.0 × 1.5 | Dark glass | `#0D1B12` |
| 4 | USB-C connector | `HeltecBoard.jsx` | 9 × 7 × 3 | Nickel | `#B0B7BC` |
| 5 | 2×18 header pins | `HeltecBoard.jsx` | 2.54 pitch × 5 tall | Gold | `#C9A227` |
| 6 | JSN-SR04T waterproof ultrasonic transducer | `JSNUltrasonic.jsx` | Head Ø22 × 13; cable 3000 long × Ø6 | Sealed resin, silver face | `#C0C0C0` / `#2E7D46` |
| 7 | DS18B20 waterproof probe | `DS18B20.jsx` | Ø6 × 50 probe; cable 1000 × Ø4 | Brushed stainless | `#B0B7BC` |
| 8 | Capacitive soil moisture v1.2 | `SoilMoisture.jsx` | 98 × 23 × 5 per tine, 15 mm gap | Green solder-mask, gold pads | `#2F7D46` / `#C9A227` |
| 9 | 18650 Li-ion 3400 mAh | `BatteryPack.jsx` | Ø18 × 65 | Blue wrap | `#1565C0` |
| 10 | 18650 battery shield | `BatteryPack.jsx` | 55 × 30 × 22 | Black FR4 box | `#22252A` |
| 11 | Solar panel 6V / 1W | `SolarPanel.jsx` | 84 × 70 × 3 panel; 60 × 30 × 25 bracket | Dark blue cells, aluminium frame | `#1C3D8A` / `#9AA3AD` |
| 12 | IP65 waterproof junction box | `Enclosure.jsx` | 160 × 110 × 75 | Grey ABS | `#D8DBDE` |
| 13 | SMA antenna 865 MHz (IN865) | `Antenna.jsx` | Ø12 × 180 | Black rubber sheath | `#1A1A1A` |
| 14 | PVC stilling tube | `StillTube.jsx` | Ø50 × 300 | White PVC | `#EFEFE6` |

**Scale:** build at **1 unit = 1 cm** in Three.js (so multiply mm by 0.1). Add a subtle 10 cm grid helper so scale is readable.

### 3.3 GPIO pin map (this is the wiring story — model it, don't guess it)

**Authoritative source: `AGRI-GRID-BUILD-PLAN.md` §5 firmware `#define`s — these override any pin number written elsewhere in this prompt.** Verified values:

```cpp
#define SOIL_MOISTURE_PIN 34
#define ULTRASONIC_TRIG   12
#define ULTRASONIC_ECHO   13
#define DS18B20_PIN       15
#define BATTERY_ADC       35
```

Model the header pins and draw the actual wires to these pins:

| GPIO | Connected to | Wire colour | Note |
|---|---|---|---|
| GPIO 12 | JSN-SR04T TRIG | Yellow | strapping pin — works, but note it |
| GPIO 13 | JSN-SR04T ECHO | Green | |
| GPIO 15 | DS18B20 DATA (OneWire, +4.7 kΩ pull-up) | White | |
| GPIO 34 | Capacitive soil moisture (analog) | Blue | input-only pin — correct for ADC |
| GPIO 35 | Battery voltage (÷2 divider, 2×100 kΩ) | Orange | input-only pin — correct for ADC |
| SPI (SCK/MISO/MOSI/NSS) | SX1262 | Grey | internal traces, not flying leads |

Wires must be modelled as drooping curves with the colours above. **One wire per documented pin, no sixth wire.** The SPI bus and antenna feed are internal traces, not flying leads. This is the single most convincing detail for a judge: **the 3D model shows the real wiring.**

> **Conflict note:** an earlier revision of this prompt listed DS18B20 on GPIO 4 and battery on GPIO 36. Those were wrong and are superseded by the build-plan `#define`s above. GPIO 34/35 are input-only on ESP32, which is exactly why they are correct for both ADC channels; GPIO 15 is used for OneWire. If you find another pin number anywhere in this document or the repo, **the `#define` table above wins.**

---

## 4. COMPONENT GEOMETRY SPEC

Write each component as a `<group>` of primitives (BoxGeometry, CylinderGeometry, SphereGeometry, TorusGeometry, LatheGeometry) — **do not require external .glb assets** so the model builds offline with zero downloads.

### 4.1 `HeltecBoard.jsx`
- Base: rounded box (refine with a `BoxGeometry` 50.2 × 25.5 × 10.2).
- PCB top face: slightly inset darker plate at z = +5.1.
- **SX1262 RF shield can**: silver brushed rectangle (14 × 14 × 3) near the right third — this is the radio, so anchor the antenna and signal cone to it.
- **OLED**: dark rounded rect (14 × 10) on the left third; add a faint emissive aqua scanline plane at 0.3 opacity. Optionally render real demo text (`AGRI-GRID`, `AWD C3`, `12.4 cm`) via drei `Text` so the screen tells the story.
- **ESP32-S3**: the main MCU. Do not model a QFN48 die — a dark 8 × 8 × 1 mm block, labelled, is honest and correct.
- Components: 2×18 header pins as small gold cylinders (2.54 mm pitch, 5 mm tall) along the long edge; USB-C connector as a small nickel box (9 × 7 × 3) on one short edge; SH1.25 battery header as a small white block on the short edge opposite.
- Add subtle text via `@react-three/drei`'s `Text` reading `AGRI-GRID` on the PCB face (12px max, no bake needed).
- Expose `emphasis` prop: when true, the OLED lights up and the SX1262 can glows — used by the exploded/tour view to explain "this is the radio."

### 4.2 `JSNUltrasonic.jsx`
- Transducer head: cylinder Ø22 × 13 long, resin green body; add a silver-metallic disc (Ø22, thickness 0.5) on the **emitting face** (normal faces DOWN — it faces the water).
- Cable: `TubeGeometry` or a chain of small cylinders, Ø6, 300 cm long, sagging slightly (use a `CatmullRomCurve3` with 5 control points and a gentle droop).
- Expose `emphasis` prop: when true, the silver face gets a cyan emissive pulse to show "ultrasound firing".
- **Depth annotation:** the head sits at the top of the stilling tube; add a measurement callout showing paddy water depth 2–30 cm (typical) and the ±1 cm usable accuracy after stilling-tube damping.

### 4.3 `DS18B20.jsx`
- Probe: steel cylinder Ø6 × 50, metallic `metalness 0.9, roughness 0.25`.
- Cable: Ø4, 100 cm long, exiting the probe top, drooping curve like the ultrasonic.
- Add a small cable strain-relief cone at the probe/cable joint.

### 4.4 `SoilMoisture.jsx`
- Two parallel tines (the fork): two flat boxes 98 × 23 × 5, separated by ~15 mm, joined by a top block.
- Gold contact pads: 2 thin boxes on the inner faces of each tine, `#C9A227`, metalness 0.8.
- Cable exits from the joining block.

### 4.5 `BatteryPack.jsx`
- Two 18650 cells: cylinders Ø18 × 65, side by side with 6 mm gap.
- Blue wrap colour `#1565C0` with a small white label box.
- Shield: a black box 55 × 30 × 22 below the cells, with a subtle charging LED (tiny emissive green sphere).

### 4.6 `SolarPanel.jsx`
- Panel: box 84 × 70 × 3, dark blue cells `#1C3D8A`; add 4 × 2 cell grid lines using thin darker boxes.
- Bracket: metallic arm from the panel back edge to a small clamp block; allow a `tilt` prop (default 30°) so the panel can be angled toward the sun.

### 4.7 `Antenna.jsx`
- Flexible whip: cylinder Ø12 × 180 with a slight bend (`LatheGeometry` or a bent `TubeGeometry`).
- SMA base: small hex prism at the bottom, metallic, connecting to the board's IPEX1.0 pad.
- **Signal visualisation (`signal` prop):** a translucent upright torus/donut shell emanating from the antenna, radius 300–500 cm (scaled, not literal), opacity 0.06, additive, colour `#2D78B7`. Label: `865 MHz · 30 dBm EIRP · SF12` and at field scale `3–5 km dense crop`.
- A vertical whip radiates as a donut, not a sphere — draw it as a torus shell, which is physically more honest for a dipole.

### 4.8 `Enclosure.jsx`
- Box 160 × 110 × 75, grey ABS `#D8DBDE`, `roughness 0.7`.
- Lid: a separate slightly larger box on top (so it can open in the exploded view).
- Gasket: a thin torus-ish ridge around the lid seam (represents the IP65 seal).
- Two cable glands on the bottom face (small cylinders Ø8).
- Add a small engraved `AGRI-GRID` text plate on the lid.

### 4.9 `StillTube.jsx`
- White PVC cylinder Ø50 × 300.
- Cut-away: use a half-open cylinder or a `thetaLength` so the interior is visible and the ultrasonic head is seen inside, aimed at the water plane below.
- Add 2 slots near the bottom for water ingress/egress (thin box cut-outs or darker bands).
- Add a mounting collar at the top where it clamps to the pole.

### 4.10 `GridTopology.jsx` (network tier — this is the "GRID" in AGRI-GRID)
This component depicts the star topology and is what separates us from every single-node project. Include:
- One **gateway** node (identical FieldNode geometry, flagged `GATEWAY`, with a Wi-Fi uplink beacon).
- Three **field nodes** at their documented zones: **Node A** — Zone NW / Field Edge; **Node B** — Zone NE / Field Edge; **Node C** — Zone S / Field Center.
- Dashed LoRa links with subtle animated pulses from Node A/B/C → Gateway, labelled `IN865 865 MHz`.
- One solid line Gateway → cloud, labelled `Wi-Fi / MQTT → ThingsBoard + Agri Stack`.
- Node B carries the `emphasis` flag for the demo story: rapid water-level decline.
- A scale bar showing the realistic 1–5 km paddy range so the judge reads the geometry correctly.
- Label the whole view `DEMO — representative node spacing` since the true spacing is kilometres.

---

## 5. ASSEMBLY TRANSFORMS (`FieldNode.jsx`)

Compose from the component files with these positions (cm, 1 unit = 1 cm). The **assembly axis runs vertically (Z)** so the exploded view pulls components along Z.

| Component | Position | Rotation | Note |
|---|---|---|---|
| Enclosure | `[0,0,0]` | none | sits on the mounting pole top |
| HeltecBoard | `[-25, 0, 20]` | `[0, 0, Math.PI/2]` | inside box, laid flat |
| BatteryPack | `[30, 0, 20]` | `[0,0,Math.PI/2]` | inside box, opposite side |
| Antenna | `[45, 40, 38]` | `[0.2, 0, 0.15]` | emerges through the box top-right |
| JSNUltrasonic | `[-55, 60, -55]` | `[Math.PI, 0, 0]` | head faces DOWN, inside stilling tube |
| StillTube | `[-55, 60, -130]` | none | hangs below the box |
| DS18B20 | `[10, 70, -40]` | none | probe submerged |
| SoilMoisture | `[60, 20, -45]` | none | buried in soil |
| SolarPanel | `[70, 60, 30]` | `[-Math.PI/6, 0, 0]` | tilted 30°, on a short bracket |

**Exploded view multiplier:** each component gets `+ dir * (i * 18)` on Z (and where anatomically needed, X/Y), where `i` is its index in the BOM order. Animate the multiplier 0 → 1 over 900 ms with `react-spring` or a simple lerp in `useFrame`.

---

## 6. MATERIALS (`Messages.jsx`)

Define once, reuse everywhere:

```js
export const M = {
  black:      { color: '#1A1A1A', roughness: 0.75, metalness: 0.1 },
  darkGlass:  { color: '#0D1B12', roughness: 0.15, metalness: 0.2 },
  silver:     { color: '#C0C0C0', roughness: 0.25, metalness: 0.9 },
  steel:      { color: '#B0B7BC', roughness: 0.2,  metalness: 0.95 },
  greenResin: { color: '#2E7D46', roughness: 0.6,  metalness: 0.0 },
  pcbGreen:   { color: '#2F7D46', roughness: 0.55, metalness: 0.05 },
  gold:       { color: '#C9A227', roughness: 0.3,  metalness: 0.8 },
  blueWrap:   { color: '#1565C0', roughness: 0.5,  metalness: 0.1 },
  solarCell:  { color: '#1C3D8A', roughness: 0.3,  metalness: 0.35 },
  alu:        { color: '#9AA3AD', roughness: 0.4,  metalness: 0.7 },
  absGrey:    { color: '#D8DBDE', roughness: 0.7,  metalness: 0.05 },
  pvcWhite:   { color: '#EFEFE6', roughness: 0.8,  metalness: 0.0 },
  water:      { color: '#2D78B7', roughness: 0.1,  metalness: 0.3, transparent: true, opacity: 0.55 },
  soil:       { color: '#6D4C41', roughness: 1.0,  metalness: 0.0 },
  paddy:      { color: '#79C95B', roughness: 0.9,  metalness: 0.0 },
}
```

Use `meshStandardMaterial` equivalents (r3f `meshStandardMaterial`). Do not use `meshBasicMaterial` — it kills the hardware look.

---

## 7. SCENE / VIEWER (`ProductViewer.jsx`)

- **Canvas:** `frameloop="demand"` unless animating; otherwise `always`.
- **Camera:** `PerspectiveCamera`, `position [90, 70, 120]`, `fov 40`.
- **Controls:** `OrbitControls` with `minDistance 40`, `maxDistance 400`, `enablePan` on, auto-rotate slow (0.6 speed) that **pauses on user interaction**.
- **Lighting:** `ambientLight intensity 0.45`; `directionalLight` at `[80,120,60]` intensity 1.1 with shadows; a `directionalLight` fill at `[-60, 40, -40]` intensity 0.35. Add a subtle `Environment` preset only if it does not require a network fetch.
- **Ground:** a soil plane (soil material) with a shallow water plane and a paddy-green backdrop — this shows *deployment context*, so it must be toggleable.
- **Labels:** use `@react-three/drei` `Html` labels anchored to each component in exploded view; hidden at assembled view. Labels must be keyboard-focusable and have matching text (accessibility).
- **Explode toggle:** a button + slider controlling `explodeAmount` 0 → 1.
- **Performance:** merge static geometry where possible; lazy-load the viewer (`React.lazy`) so the route does not bloat the main bundle; add a skeletal loading state.

## 7.1 THREE VIEW MODES (switchable tabs on the Hardware page)

| Mode | Shows | Purpose |
|---|---|---|
| **Node** | Single `FieldNode` — assembled ↔ exploded | Prove the physical build is real and inspectable |
| **Grid** | `GridTopology` — 1 gateway + Nodes A/B/C | Show the differentiator vs every single-node project |
| **Flow** | Power + data pipeline annotations over the node | Explain the system in 10 seconds |

### Flow mode callouts (must read correctly from our architecture)
- **Data path:** `JSN-SR04T (GPIO 12/13)` → `DS18B20 (GPIO 15)` → `soil (GPIO 34)` → **ESP32-S3** → `SX1262` → LoRa `865 MHz` → **Gateway** → Wi-Fi → **ThingsBoard / Agri Stack**.
- **Power path:** `solar 6V/1W` → `battery shield` → `18650 ×2` → **board**. Annotate deep-sleep `~10 µA` and the honest battery claim (6–10 months true deep sleep; 1–3 months if Heltec quiescent current dominates → hence the MOSFET cut).
- **Compute:** one ESP32-S3 core runs the radio, the other runs on-device inference. Show it as two lanes on the MCU block.

## 7.2 DETAIL LEVEL / HONEST LOD
Do not fake sub-mm fidelity. Three tiers only, and say which tier each part is:
- **Tier 1 (board-level):** PCB, enclosure, battery, solar, antenna, stilling tube — geometric, to spec.
- **Tier 2 (sub-assembly):** sensor bodies, connectors, glands, header pins, cable glands — geometric to spec.
- **Tier 3 (IC level):** SX1262 and ESP32-S3 shown as labelled blocks/cans only. Do **not** draw dies, bond wires, or traces. If asked for detail, state plainly: *"internal silicon geometry not modelled; QFN 6×6 mm package shown as representative can."*

---

## 8. HONESTY, ACCESSIBILITY, PERFORMANCE

- Label the view: **"Visualization model — representative geometry, not engineering CAD."**
- Never change real BOM specs to make the model look nicer. If a dimension is unknown, use the documented value and note it.
- Provide a non-3D fallback on the Hardware page: the component table from `src/data/hardware.js` rendered as a normal responsive HTML table with images if available. The page must never be broken if WebGL is unavailable — detect it and fall back.
- Accessibility: keyboard orbitable via controls' keys; `prefers-reduced-motion` disables auto-rotate; labels are `<button>`s; alt text/aria-label on every part.
- Performance: no unoptimised huge textures; native primitive geometry; single materials file; LOD not required at this scale.

---

## 9. REQUIRED OUTPUT FILES

Each component file must export a default React component with props:

```jsx
export default function HeltecBoard({ position = [0,0,0], rotation = [0,0,0], explodeAmount = 0, explodeDir = [0,0,1], emphasis = false }) { ... }
```

So the assembly can do:

```jsx
<HeltecBoard position={...} rotation={...} explodeAmount={t} />
```

For each component also export a `dim` object `{ w, h, d, unit:'mm' }` for the spec table.

---

## 10. VERIFICATION CHECKLIST (must pass before done)

- [ ] `src/data/hardware.js` exists and is the only place dimensions are written.
- [ ] Every file listed in §2 exists and imports cleanly.
- [ ] `npm run build` succeeds; no lint errors.
- [ ] Running the app, `/hardware` renders the assembled node; no console errors.
- [ ] Explode slider animates 0 → 1 and labels appear only when exploded.
- [ ] Orbit + zoom + auto-rotate work; auto-rotate pauses on interaction.
- [ ] Textures/materials use the documented hex palette; no random colours.
- [ ] Non-3D fallback table renders if WebGL is unavailable.
- [ ] Page is responsive at 1920 / 1440 / 1366 / 1024 / 768 / 390.
- [ ] `prefers-reduced-motion` respected.
- [ ] **Grid mode** renders gateway + Nodes A/B/C at their documented zones with LoRa links.
- [ ] **Flow mode** callouts match the real GPIO pin map and power path exactly.
- [ ] Wires match the documented GPIO colours; no unexplained wires.
- [ ] IC-level parts are labelled blocks only — no fabricated silicon detail; honesty note visible.
- [ ] Git diff is clean; changes committed; pushed to existing remote; deployed and tested at the URL.

---

## 11. FINAL REPORT

Report: what existed, what you added, component list, demo flow (spin → explode → inspect → read spec table), tech stack, limitations, repo status, deployment URL, and self-score on visual quality / realism / product credibility / technical coherence.

---

## 12. VERIFIED SOURCE REFERENCES (all geometry in this prompt traces to these)

- Heltec WiFi LoRa 32 V3 — 50.2 × 25.5 × 10.2 mm, ESP32-S3FN8 + SX1262, 0.96" 128×64 OLED, Type-C, SH1.25, IPEX1.0: https://heltec.org/project/wifi-lora-32/
- SX1262 datasheet — QFN 6×6 mm 48-pin, +22 dBm TX, −134 dBm RX (SF12/BW125), 170 dB link budget, ~1 µA sleep: https://www.hoperf.com/modules/lora/sx1262.html
- ESP32 (Espressif) — dual-core 240 MHz, 520 KB SRAM, deep sleep ~10 µA, 34 GPIO, 12-bit ADC: https://www.espressif.com/en/products/socs/esp32
- ESP32 deep-sleep modes (Espressif ESP-IDF): https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/system/sleep_modes.html
- LoRaWAN Regional Parameters — IN865 865–867 MHz, 30 dBm EIRP, DR0–DR5: https://lora-alliance.org/resource_hub/lorawan-regional-parameters-v1-0/
- LoRa range / link budget (Semtech & LoRa Alliance) — dense crops 3–5 km, light vegetation 5–10 km, open field 10–15 km: https://lora-alliance.org/resource_hub/lorawan-regional-parameters-v1-0/
- ThingsBoard (cloud/dashboard target): https://thingsboard.io/
- JSN-SR04T waterproof ultrasonic: https://robodo.in/products/waterproof-ultrasonic-module-jsn-sr04t-distance-transducer-sensor-for-arduino
- **Pinout source of truth (overrides all others): `AGRI-GRID-BUILD-PLAN.md` §5 firmware `#define`s — `TRIG 12 / ECHO 13 / DS18B20_PIN 15 / SOIL_MOISTURE_PIN 34 / BATTERY_ADC 35`. An earlier revision of this prompt wrongly said DS18B20 = 4 and battery = 36; the build-plan values are correct and were applied to this prompt.**

- IIJ Japan MITSUHA LP-01 paddy sensor — sealed-ultrasonic precedent, ±1.0 cm, IP67: https://www.iij.ad.jp/biz/iot-agri-paddy/spec.html
- AGRI-GRID internal: `AGRI-GRID-BUILD-PLAN.md` §2–4 (architecture, sensor specs, firmware pin map) and `documentation/lora-technical/01…07`

**If a dimension in this prompt conflicts with a datasheet, the datasheet wins — and you must correct the prompt, not the model.**

---

*AGRI-GRID 3D model prompt · built from documented hardware in `AGRI-GRID-BUILD-PLAN.md` §3–4 and `documentation/lora-technical/`*
