# AGRI-GRID V2 — BLENDER MCP BUILD PROMPT (SSH-native, no JS website)

> **Rule 0 — NO JS WEBSITE.** Do NOT build a three.js / React-Three-Fiber page for this task.
> The 3D lives in **Blender 4.2.1 LTS on `mitaoe@100.69.215.63`**, driven headless via
> Blender MCP + `blender --background --python`. The website stays untouched.
> **Rule 1 — NO ROOT POLLUTION.** Everything on the remote lives under
> `/home/mitaoe/agri-grid-3d/` (already exists, empty). Never `sudo`, never `/opt`,
> never `/usr/local`, never system pip. Project venv only: `~/agri-grid-3d/.venv`.
> Local downloads live under `documentation/round2/datasheets/` and `.../cad/` only.
> **Rule 2 — NO FABRICATED NUMBERS.** Every mm in Blender comes from either (a) the
> Dimension Master Table, (b) `COMPONENT-SIZES.json` extracted from a real datasheet,
> or (c) an explicitly-tagged `ASSUMPTION`. A precise-looking number with no basis is
> a fail. **Rule 3 — LIGHT ON THE BOX.** The box has 28 CPUs + T1000 8 GB but RAM
> fluctuates (a 9.9 GB training job comes and goes). Keep every Blender run headless,
> samples ≤ 64 for previews, ≤ 128 for finals, one job at a time, `nice -n 10`.

## 1. Connection (canonical — use exactly this)

```
sshpass -p 'mitaoe' ssh -o ConnectTimeout=90 -o ServerAliveInterval=30 -o StrictHostKeyChecking=no mitaoe@100.69.215.63
```

Username is `mitaoe` (NOT `mit-aoe`). Blender binary: `~/blender-bin/blender` (4.2.1 LTS).
Verify once per session: `~/blender-bin/blender --version` must print `Blender 4.2.1 LTS`.

## 2. Blender MCP setup (Agent Infra owns this, nobody else touches it)

Target: `~/agri-grid-3d/mcp/` + `~/agri-grid-3d/.venv/` + `~/agri-grid-3d/SETUP-REPORT.md`.
Steps:
1. `python3 -m venv ~/agri-grid-3d/.venv && ~/agri-grid-3d/.venv/bin/pip install --upgrade pip`
2. Install `uv` LOCAL: `curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=$HOME/agri-grid-3d/.local/bin sh`
3. Clone BOTH (compare, keep the headless one as primary):
   - `https://github.com/djeada/blender-mcp-server` → `~/agri-grid-3d/mcp/djeada-blender-mcp-server` (22 tools, **headless transport** — primary for SSH)
   - `https://github.com/ahujasid/mcp-for-blender` → `~/agri-grid-3d/mcp/ahujasid-mcp-for-blender` (16.9k★, addon reference)
4. Any `SKILL.md` / `skills/` / `INSTALL.md` found in those clones gets copied to `~/agri-grid-3d/skills/` and READ before any modelling.
5. Configure headless: `BLENDER_BIN=$HOME/blender-bin/blender`, `BLENDER_MCP_HEADLESS=1`.
6. Prove it: `~/blender-bin/blender -b --factory-startup -noaudio -E CYCLES -o /tmp/_t_ -f 1` must render and quit. Paste the `Time:` + `Blender quit` lines into SETUP-REPORT.md.
7. Record: exact commit SHAs cloned, venv path, BLENDER_BIN, render proof, free RAM/disk at setup time.

## 3. Dimensions — the ONLY numbers allowed

Source of truth: `documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md`
(canonical values, do NOT re-derive):

- A2 deployed 2400 mm · B1 Ø32 GI outer 2000 mm · B3 Ø25 Al 1200 mm · B4 Ø20 Al 800 mm
- C1 200 net/stage (NOT 800 — 800×2 off a 2000 base = 3600, impossible; corrected after Agent A2) · B5 overlap ≥150 (real overlap to hit 2400 is 800/joint — show it)
- B7 anchor 300 embed · J5 500 mm PVC/HDPE waterline sleeve · C7 Ø5 split pin · C5 M4 bolts
- D4 water sensor 450 above datum B (min 41) · D5 150 off-axis · D6 100 deep / D7 300 deep / D8 150 temp
- D9 head 300 long · D10 Ø80 · D11 cage Ø80×120 · D14 well Ø100×1200 · D16 staff gauge · D17 datum = plot floor
- E1 enclosure **180×200×140** ABS IP67 white · E4 2×18650 Ø18×65 · E2 wall 3.0 · F4 M3+brass insert · F6 M16 nylon gland (≥12 apart) · F8 1× round ePTFE vent top
- I1 panel 260×170×18 tilt 20° standoff 25 · H1 whip ~87 mm (λ/4 @866 MHz) · H7 IN865-867 channels
- P1 I=2.62e4 mm⁴ · P1b Z=1637.5 mm³ · P2 case D 274.8 MPa EXCEEDS ~250 yield · P3 8.5 N wind · P5 5.30 kg CG 1223 mm · P8 f1 2.19 Hz · E6 94% free volume
- Datums: A=mast axis, B=ground/plot floor, C=enclosure plane. Chain L7: solar→electronics→WATERLINE→sensor→soil→10cm→30cm→anchor.

**Beam-angle trap (C7):** A02YYUW datasheet says **100°**, product page 60°, resellers 15°. Model the 100° cone. Stilling well is mandatory, not optional.

## 4. Components — every part, with datasheet size extraction

Per-part spec files already local: `documentation/round2/datasheets/` (19 PDFs: ESP32-C3 + TRM + WROOM-02, RFM95W, TP4056, JSN-SR04T 2.0+3.0, A02YYUW, DS18B20 + waterproof probe, ADS1115, Gore vents ×3, HDPE pipe, IEC preview, 18650 DMEGC+Jauch). STEP library: `documentation/round2/cad/` (13 verified models, SI mm, ISO-10303-21).

Agent Specs MUST produce `documentation/round2/COMPONENT-SIZES.json`:
`{ part: { L, W, H, dia, pitch, hole, thread, torque, source_pdf_page } }` for:
ESP32-C3-WROOM-02 + SuperMini outline · **ESP12 (ESP8266) outline for comparison — then REJECT it in writing** (11 mA vs 300 mA TX, GPIO, RISC-V; do not build on ESP-12) · RFM95W 16×16 + pinout · A02YYUW Ø + cable · JSN-SR04T probe Ø · DS18B20 probe · ADS1115 board · TP4056 board · 18650 Ø18×65 + holder · M3 (Ø3, head, nut) + M4 (Ø4, head, nyloc) + brass inserts 3×4/4×6 (bore 2.9–3.1) + split pin Ø5 + washers · enclosure 180×200×140 + wall 3 + lid + gasket land 10 + gland holes + vent hole · M16 gland body + nut · CNLINKO YM20 panel cutout · HDPE 40 mm · solar 260×170×18 + M4 pattern · whip 87 mm SMA · 16×2 LCD + 4×4 keypad (logic-screen) · stilling well Ø100×1200 + 6 inlets.

**Known CAD traps (do NOT re-step):** heat-set insert STEP reads 3.24/4.32 OD vs real 4.0–4.6/5.0–5.7 · "panel hole cutter" files are gland-BODY length (would cut 75 mm) · "dual" 18650 holder is 65 mm = ONE cell · Hammond 1554 is PC NEMA-4X NOT IP67 and tops at ~95 mm (140 unavailable free) · YM-20 catalogue IP65/67 vs product page IP68 (catalogue older).

## 5. Blender build (Agent Build owns `~/agri-grid-3d/blend/` only)

File: `~/agri-grid-3d/blend/agri_grid_v2.blend` + `~/agri-grid-3d/blend/build.py` (idempotent, re-runnable headless).
1. **Collections:** `MAST` (3 pentagonal sections — NOT round: Hastings no-twist/Skt pentagonal stops rotation) · `LOCKS` (collars + M4 + Ø5 pin + lanyard + guy) · `ENCLOSURE` (white box + gasket seam + 4 glands + vent + lid) · `POWER` (2×18650 + tray + BMS) · `LOGIC` (ESP32-C3 + RFM95W + ADS1115 + TP4056 + load switch on 80×55 PCB + 4×M3 standoffs) · `SENSORS` (A02YYUW in perforated Ø100 well + 2 capacitive cartridges 10/30 cm + DS18B20 + staff gauge) · `SOLAR` (260×170 tilt 20° standoff 25) · `RF` (87 mm whip) · `ANCHOR` (300 embed + 500 sleeve + gravel/bedding proxy) · `CABLE` (segmented + service loop + wicking slit 100 mm above waterline) · `FIELD` (soil + water plane 0–15 cm + rice instanced + bund).
2. **Maths:** every `bpy.ops.mesh.primitive_*` call takes its size from §3/COMPONENT-SIZES.json. A `DIMENSIONS` text-block inside the .blend lists value→source for each object. No literal without a source comment.
3. **Surface + lighting + scenario + positioning:** sun (Pune, 20° tilt shadows correct) + sky + HDRI-free gradient · paddy water with ripple normal · wet mud Principled BSDF · morning-monsoon + noon-harsh + night-LED scenarios · camera rig: hero 3/4, exploded axis, section cutaway, install sequence, top-down field.
4. **Animation (the robot must move):** telescoping extend 1200→2400 (overlap never <150) · split-pin pull → controlled collapse arrest by lanyard · enclosure lid open 100° showing battery tray slide · sensor cartridge unscrew 60 s demo · water plane 0→15 cm with well reading tracking · wind sway at TRUE scale (δ=8.49 mm @16.7 m/s — do NOT exaggerate) · status LED green/yellow + buzzer proxy.
5. **Shape QA:** `build.py --check` asserts each part's bounding-box vs spec ±tol and fails loudly. All quads manifold, no N-gons on curved seals, bevels on enclosure edges, screw threads as texture (not geometry) except the hero M4.

## 6. Logic the video must tell (Agent Logic writes `LOGIC-NARRATIVE.md`)

30-sec + 3-min versions of: identity (node/zone/seq/CRC/RSSI) → spatial disagreement (B2 @1.65 cm/h vs peers 0.06) → space corroboration (S1 0.3817 clean, NEVER 0.8955 training-set) → discrepancy→human. With the own-audit retractions as credibility (SimCLR invalid, +0.0303 confounded, 23 hard-coded pass/pass, CRF never run, 82.7% leak).

## 7. Verification gate (all green or it is NOT done)

1. `~/blender-bin/blender -b blend/agri_grid_v2.blend -o /tmp/proof_ -f 1 -f 61 -f 121` renders 3 frames, no python error.
2. `build.py --check` bounding-box QA passes.
3. `SETUP-REPORT.md` has Blender version + render proof + commit SHAs.
4. `COMPONENT-SIZES.json` — every number has `source_pdf_page`.
5. No file outside `~/agri-grid-3d/` + `documentation/round2/` touched. `git status` clean except those trees.
6. `guard_round2.py` + `score_round2.py` still pass locally.
