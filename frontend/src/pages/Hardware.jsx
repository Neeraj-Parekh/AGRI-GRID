import { lazy, Suspense } from 'react';
import { PARTS, GPIO_PINS, RF, POWER, TIER, HONESTY, HARDWARE_UNKNOWN, FLOW } from '../three/hardware.js';

// The three.js scene is a separate chunk. This page is loaded eagerly by the
// router, so the 3D model has to arrive through React.lazy: importing
// ProductViewer statically would pull three, R3F and drei into the entry bundle
// that every visitor downloads. Same gate as App.jsx puts on Instrument3D.
const ProductViewer = lazy(() => import('../three/ProductViewer.jsx'));

const B = import.meta.env.BASE_URL;
const shot = n => `${B}hardware/${n}`;

const PHOTOS = [
  { file: 'node-hero.jpg', title: 'Finished node — Rev 1', note: 'Fully assembled board, IP65 enclosure, cable glands and external antenna ready.' },
  { file: 'node-top.jpg', title: 'Enclosure internals', note: 'Top-down view of the node with the lid open — sensor harness and LoRa radio visible.' },
  { file: 'node-side.jpg', title: 'Sensor wiring', note: 'Water-depth probe, temperature and moisture lines dressed inside the box.' },
  { file: 'node-internals.jpg', title: 'PCB + power board', note: 'Logic board, 18650 holder and regulator stack before the lid goes on.' },
  { file: 'node-wired.jpg', title: 'Sealed node, glands fitted', note: 'Cable glands seated for splash resistance (IP65 target).' },
  { file: 'node-fleet.jpg', title: 'Multi-node kit', note: 'Several nodes built as a cluster for gateway-range testing.' },
  { file: 'lora-cluster.jpg', title: 'Radio range bench', note: 'Antenna array used to verify LoRa link budget between nodes and gateway.' },
  { file: 'lora-module.jpg', title: 'LoRa radio module', note: '865 MHz radio module used by the node link.' },
  { file: 'kit-flatlay.jpg', title: 'Build kit', note: 'Full component set — MCU board, sensors, power and enclosure.' },
];

const tierBadge = (t) => (t === TIER.BOARD.n ? <span className="badge b-active">Tier 1</span>
  : t === TIER.SUB.n ? <span className="badge b-sim">Tier 2</span>
    : <span className="badge b-watch">Tier 3 · block only</span>);

function dimText(d) {
  if (d.headD != null) return `head Ø${d.headD} × ${d.headL}; cable ${d.cableL} × Ø${d.cableD}`;
  if (d.probeD != null) return `probe Ø${d.probeD} × ${d.probeL}; cable ${d.cableL} × Ø${d.cableD}`;
  if (d.tineL != null) return `${d.tineL} × ${d.tineW} × ${d.tineT} per tine; ${d.gap} gap`;
  return ['w', 'h', 'd'].filter((k) => d[k] != null).map((k) => d[k]).join(' × ');
}

/**
 * Downloads for the Blender-built model.
 *
 * The OBJ carries an .mtl next to it and must stay paired. The STL is the one a
 * slicer wants; it is a single mesh per part with no colour. GLB is the web
 * format and is what the scene above could load directly if it ever moves off
 * procedural geometry. Every file is geometry only: the dimension labels are
 * annotations, not product geometry, and are deliberately excluded from all four
 * export formats -- they live in the renders below, where they can be read.
 *
 * Rendered PNGs are offered too, because a Cycles render of the node is the
 * fastest way for a reviewer to check the assembly without opening a CAD
 * package. The set is the eight views the build produces in one run: four
 * elevations, the enclosure interior, the sensor mounting, the paddy, and the
 * exploded layout.
 *
 * The annotated "dimensions" plan is NOT in this set. The annotation layer is
 * re-derived after the rebuild (its cross-check table is keyed on the pre-rebuild
 * part names), and the last annotated file sits in out/superseded-pre-rebuild/
 * with the other files the rebuild replaced.
 */
const MODEL_FILES = [
  {
    file: 'agri-grid-node.glb', label: 'glTF binary (.glb)',
    note: 'Geometry + materials. Best for three.js, Blender, and OpenCAD.',
  },
  {
    file: 'agri-grid-node.obj', label: 'Wavefront OBJ + MTL',
    note: 'Geometry + materials, paired with agri-grid-node.mtl.',
  },
  {
    file: 'agri-grid-node.stl', label: 'STL',
    note: 'Geometry only, millimetre units. For slicing or a CAD kernel.',
  },
  {
    file: 'agri-grid-node-exploded.glb', label: 'Exploded glTF (.glb)',
    note: 'The same node, parts pulled apart along their assembly vectors.',
  },
];

const RENDERS = [
  {
    file: 'agri-grid-node-assembled-hero.png', label: 'Assembled, hero view',
    note: 'Three-quarter view on the light studio sweep.',
  },
  {
    file: 'agri-grid-node-assembled-front.png', label: 'Assembled, front elevation',
    note: 'Straight-on for the enclosure, its lid and the mast.',
  },
  {
    file: 'agri-grid-node-assembled-back.png', label: 'Assembled, back elevation',
    note: 'Band clamps, cable routing and the bracket faces.',
  },
  {
    file: 'agri-grid-node-assembled-right.png', label: 'Assembled, right elevation',
    note: 'Shows the sensor stack and the solar bracket in profile.',
  },
  {
    file: 'agri-grid-node-interior.png', label: 'Enclosure interior',
    note: 'Cell holder, board stack, standoffs and glands from inside the open lid.',
  },
  {
    file: 'agri-grid-node-sensors.png', label: 'Sensor mounting',
    note: 'JSN-SR04T head in the stilling tube, soil sensor on its bracket.',
  },
  {
    file: 'agri-grid-node-field.png', label: 'In the paddy',
    note: 'Installed: stilling tube and soil tines at the water line.',
  },
  {
    file: 'agri-grid-node-exploded-hero.png', label: 'Exploded, hero view',
    note: 'Parts pulled apart along their assembly vectors.',
  },
];

function CADLinks() {
  const B2 = import.meta.env.BASE_URL;
  const modelUrl = n => `${B2}blender/out/${n}`;
  return (
    <>
      <div className="cad-grid">
        {MODEL_FILES.map((f) => (
          <a key={f.file} className="cad-item" href={modelUrl(f.file)} download={f.file}>
            <b>{f.label}</b>
            <span>{f.note}</span>
            <code className="inline">{f.file}</code>
          </a>
        ))}
      </div>
      <div className="cad-grid">
        {RENDERS.map((f) => (
          <a key={f.file} className="cad-item" href={modelUrl(f.file)} target="_blank" rel="noreferrer">
            <b>{f.label}</b>
            <span>{f.note}</span>
            <code className="inline">{f.file}</code>
          </a>
        ))}
      </div>
    </>
  );
}

export default function Hardware() {
  return (<>
    <h1 className="page-title">Hardware</h1>
    <p className="page-sub">The physical AGRI-GRID node — built on the bench, packaged for field trials. <span className="badge b-proto">PROTOTYPE</span></p>

    {/* ---------------- the 3D model ---------------- */}
    <div className="card" style={{ padding: 14, marginBottom: 16 }}>
      <div className="hw3d-head">
        <div>
          <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>3D model of the node</h3>
          <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: 0 }}>
            Rotate, explode, and read the wiring. {HONESTY.visualisationLabel} Every dimension below is read from
            one registry (<code className="inline">src/three/hardware.js</code>) — nothing is typed into a component.
          </p>
        </div>
        <span className="badge b-demo">GEOMETRY FROM DATASHEET FIGURES</span>
      </div>
      <Suspense fallback={
        <div className="i3d-fallback" role="status" aria-live="polite">
          <b>Loading the 3D node…</b>
          <small>The three.js scene is a separate chunk, so it costs the rest of the site nothing.</small>
          <div className="bar"><div /></div>
        </div>
      }>
        <ProductViewer />
      </Suspense>
      <p style={{ color: 'var(--muted)', fontSize: 12.5, margin: '10px 2px 0' }}>
        {HONESTY.icTierNote} The mounting pole and bracket are scene furniture, not BOM items, and are drawn only to
        hold the node up. Drag to orbit, scroll to zoom, auto-orbit pauses as soon as you touch the canvas and stays
        off if your system asks for reduced motion.
      </p>
      <p style={{ color: 'var(--muted)', fontSize: 12.5, margin: '8px 2px 0' }}>
        The Labels button is on by default: the assembled view names and dimensions every part visible from outside
        the closed IP65 box, and exploding adds the parts that only the lid hides. The dimensions shown are the same
        figures the component table carries, read from the same registry.
      </p>
    </div>

    {/* ---------------- CAD / render downloads ---------------- */}
    <div className="card" style={{ marginBottom: 16 }}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Model files</h3>
      <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>
        The same geometry as the scene above, built in Blender on a Linux box over SSH and cross-checked against the
        registry: each part's bounding box was measured out of the finished scene and compared with{' '}
        <code className="inline">hardware.js</code>. All 15 dimensioned parts agree, so these are not a second
        modelling pass. Scene units are millimetres, Z-up, which is what OpenCAD, FreeCAD, Blender and a slicer
        expect.
      </p>
      <CADLinks />
    </div>

    {/* ---------------- spec table (also the non-3D fallback) ---------------- */}
    <div className="card" style={{ marginBottom: 16 }}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Component table</h3>
      <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>
        14 documented BOM rows, in assembly order. This table is the non-3D path: it renders whether or not WebGL
        exists, and it is what the scene reads.
      </p>
      <div style={{ overflowX: 'auto' }}>
        <table className="tbl" style={{ fontSize: 13 }}>
          <thead>
            <tr><th>#</th><th>Component</th><th>Role</th><th style={{ textAlign: 'right' }}>Dimensions (mm)</th><th>Colour</th><th>Detail tier</th><th>Source</th></tr>
          </thead>
          <tbody>
            {PARTS.map((p, i) => (
              <tr key={p.id} className="gap">
                <td className="mono">{i + 1}</td>
                <td><b>{p.name}</b><br /><small style={{ color: 'var(--muted)' }}>{p.file}</small></td>
                <td>{p.role}</td>
                <td className="num">{dimText(p.dims)}</td>
                <td><span className="hw-sw" style={{ background: p.hex }} aria-hidden="true" /><small>{p.hex}</small></td>
                <td>{tierBadge(p.tier)}</td>
                <td><small style={{ color: 'var(--muted)' }}>{p.source}</small></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>

    {/* ---------------- GPIO map ---------------- */}
    <div className="layout-2">
      <div className="card">
        <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>GPIO pin map</h3>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>
          The wiring story, modelled in 3D in the documented colours. There is no wire on the node that is not a row here.
        </p>
        <table className="tbl" style={{ fontSize: 13 }}>
          <thead><tr><th>Pin</th><th>Connected to</th><th>Wire</th></tr></thead>
          <tbody>
            {GPIO_PINS.map((p) => (
              <tr key={p.pin + p.net} className="gap">
                <td className="mono"><b>{p.pin}</b></td>
                <td>{p.net}</td>
                <td>
                  {p.hex
                    ? <><span className="hw-sw" style={{ background: p.hex }} aria-hidden="true" /><small>{p.colour}</small></>
                    : <small style={{ color: 'var(--muted)' }}>RF feed, no colour documented</small>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        <p style={{ color: 'var(--muted)', fontSize: 12.5, marginTop: 10 }}>
          The black SMA feed and the grey SPI bus are internal, so they are drawn as traces on the board rather than
          as flying leads. Pin numbers follow the build-plan firmware (<code>TRIG 12 / ECHO 13 / DS18B20_PIN 15 /
          SOIL_MOISTURE_PIN 34 / BATTERY_ADC 35</code>); GPIO 34 and 35 are input-only, which is what makes them
          correct for the two ADC channels. See the open items below for what is still unresolved.
        </p>
      </div>

      {/* ---------------- RF + power ---------------- */}
      <div className="card">
        <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Verified radio + power specs</h3>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>
          Each figure names the document it came from. {RF.board.note}
        </p>
        <table className="tbl" style={{ fontSize: 13 }}>
          <tbody>
            <tr><td className="lab"><b>Board</b></td><td>{RF.board.model} · {RF.board.sizeMm.join(' × ')} mm · {RF.board.mcu} + {RF.board.radio}</td></tr>
            <tr><td className="lab"><b>SX1262</b></td><td>{RF.sx1262.package} · +{RF.sx1262.txDbm} dBm TX · {RF.sx1262.sensDbm} dBm at {RF.sx1262.sensNote} · {RF.sx1262.linkBudgetDb} dB link budget · {RF.sx1262.current.txMa} mA TX / {RF.sx1262.current.rxMa} mA RX / ~{RF.sx1262.current.sleepUa} µA sleep</td></tr>
            <tr><td className="lab"><b>ESP32-S3</b></td><td>{RF.esp32.gpio} GPIO · {RF.esp32.adcBits}-bit ADC over {RF.esp32.adcChannels} channels · deep sleep ~{RF.esp32.deepSleepUa} µA · hibernation ~{RF.esp32.hibernationUa} µA · {RF.esp32.cores} cores at {RF.esp32.mhz} MHz</td></tr>
            <tr><td className="lab"><b>IN865</b></td><td>{RF.in865.band} · {RF.in865.eirpDbm} dBm EIRP max · {RF.in865.dutyCycle} · channels {RF.in865.channelsMhz.map((c) => `${c} MHz`).join(' / ')} · DR0 {RF.in865.dataRates[0].sf}/{RF.in865.dataRates[0].bw} {RF.in865.dataRates[0].bps} bps → DR5 {RF.in865.dataRates[1].sf}/{RF.in865.dataRates[1].bw} {RF.in865.dataRates[1].bps} bps</td></tr>
            <tr><td className="lab"><b>Payload</b></td><td>{RF.in865.payloadBytes.low} B at {RF.in865.payloadBytes.lowRange}, {RF.in865.payloadBytes.high} B at {RF.in865.payloadBytes.highRange}</td></tr>
            <tr><td className="lab"><b>Range</b></td><td>dense crop {RF.range.denseCropKm[0]}–{RF.range.denseCropKm[1]} km at SF12 · light vegetation {RF.range.lightVegKm[0]}–{RF.range.lightVegKm[1]} km · open field {RF.range.openFieldKm[0]}–{RF.range.openFieldKm[1]} km</td></tr>
            <tr><td className="lab"><b>Power</b></td><td>{POWER.cellCount} × {POWER.cellCapacityMah} mAh ({POWER.usableAt85PctMah} mAh at 85 %) · {POWER.txCyclesPerDay} TX cycles/day at {POWER.activeSecondsPerCycle} s active → ~{POWER.avgDrawMa} mA average · solar ~{POWER.solarMa} mA · deep sleep ~{POWER.deepSleepUa} µA, Heltec quiescent ~{POWER.heltecQuiescentUa} µA+</td></tr>
          </tbody>
        </table>
        <div className="flag" style={{ marginTop: 12 }}>
          <b>Honest battery claim.</b> {FLOW.batteryHonest} {FLOW.batteryArithmetic}
        </div>
      </div>
    </div>

    {/* ---------------- data + power path ---------------- */}
    <div className="card" style={{ marginTop: 16 }}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Flow mode, in text</h3>
      <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>
        The same two paths the Flow tab draws over the model, so the page reads correctly with the canvas hidden.
      </p>
      <div className="layout-2">
        <div>
          <b style={{ fontSize: 14 }}>Data path</b>
          <ol style={{ fontSize: 13.5, lineHeight: 1.9, paddingLeft: 20, marginTop: 6 }}>
            {FLOW.dataPath.map((s) => <li key={s.id}><b>{s.label}</b> — <span style={{ color: 'var(--muted)' }}>{s.sub}</span></li>)}
          </ol>
        </div>
        <div>
          <b style={{ fontSize: 14 }}>Power path</b>
          <ol style={{ fontSize: 13.5, lineHeight: 1.9, paddingLeft: 20, marginTop: 6 }}>
            {FLOW.powerPath.map((s) => <li key={s.id}><b>{s.label}</b> — <span style={{ color: 'var(--muted)' }}>{s.sub}</span></li>)}
          </ol>
          <small style={{ color: 'var(--muted)' }}>{FLOW.deepSleep} Packet: {FLOW.samplePacket.join(', ')}.</small>
        </div>
      </div>
    </div>

    <div className="card" style={{ marginTop: 16, overflowX: 'auto' }}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Open items and revision conflicts</h3>
      <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>
        What this model could not settle. Nothing here is quietly resolved with a plausible number — the same rule
        the instrument registry uses.
      </p>
      <table className="tbl" style={{ fontSize: 13 }}>
        <thead><tr><th>Item</th><th>What is unresolved</th><th>How the model handles it</th></tr></thead>
        <tbody>
          {Object.entries(HARDWARE_UNKNOWN).map(([id, u]) => (
            <tr key={id} className="gap">
              <td><b>{id.replace(/([A-Z])/g, ' $1').replace(/^./, (c) => c.toLowerCase())}</b></td>
              <td>{u.note}</td>
              <td>{u.why}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>

    {/* ---------------- existing photo evidence ---------------- */}
    <div className="card" style={{ marginTop: 16, background: '#FFF8E6', borderColor: '#EAD9A8' }}>
      <b style={{ fontSize: 15 }}>Prototype status</b>
      <p style={{ fontSize: 14, marginTop: 6, lineHeight: 1.6 }}>
        These are real bench-built AGRI-GRID nodes — electronics assembled, wired and powered on the workbench.
        Field deployment at scale, battery-life measurements and 5 km range validation are the next step, so this
        page stays labelled <b>PROTOTYPE</b>. The 3D model is a visualisation of that build, not a CAD deliverable.
      </p>
    </div>

    <div className="card" style={{ padding: 0, overflow: 'hidden', marginTop: 16, marginBottom: 16 }}>
      <div className="hw-hero">
        <div className="hw-hero-copy">
          <div className="hw-eyebrow">AGRI-GRID NODE · REV 1</div>
          <h2>LoRa Sensor Grid<br />for Paddy Fields</h2>
          <p>ESP32 + LoRa 865 MHz star grid across paddy zones. Measures AWD water depth, runs edge anomaly detection, and produces evidence-grade records for water-credit eligibility.</p>
          <div className="hw-stats">
            <div><b>₹14,995</b><span>3 nodes + gateway (BOM)</span></div>
            <div><b>1–5 km</b><span>LoRa range (target)</span></div>
            <div><b>6–10 mo</b><span>Battery-only (design target)</span></div>
          </div>
        </div>
        <div className="hw-hero-img">
          <img src={shot('node-hero.jpg')} alt="AGRI-GRID node Rev 1 fully assembled inside its IP65 enclosure" />
        </div>
      </div>
    </div>

    <div className="hw-gallery">
      {PHOTOS.map(p => (
        <figure className="hw-shot" key={p.file}>
          <img src={shot(p.file)} alt={`AGRI-GRID prototype hardware — ${p.title}`} loading="lazy" />
          <figcaption><b>{p.title}</b><span>{p.note}</span></figcaption>
        </figure>
      ))}
    </div>

    <div className="layout-3" style={{ marginTop: 16 }}>
      <div className="card">
        <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Sensor Suite</h3>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>Per-node components — enclosure designed for dust and splash</p>
        <table className="tbl" style={{ fontSize: 13.5 }}>
          <thead><tr><th>Component</th><th>Role</th></tr></thead>
          <tbody>
            <tr><td><b>Heltec WiFi LoRa 32 V3</b></td><td>MCU + LoRa 865 MHz + OLED</td></tr>
            <tr><td><b>JSN-SR04T</b></td><td>Water depth (IP67 sealed)</td></tr>
            <tr><td><b>DS18B20</b></td><td>Temperature (±0.5°C, waterproof)</td></tr>
            <tr><td><b>Capacitive v1.2</b></td><td>Soil moisture (non-corrosive)</td></tr>
            <tr><td><b>18650 + 1W solar</b></td><td>Power (6–10 month design target)</td></tr>
            <tr><td><b>IP65 junction box</b></td><td>Enclosure (dust/splash)</td></tr>
          </tbody>
        </table>
        <p style={{ color: 'var(--muted)', fontSize: 12.5, marginTop: 12 }}>Specs from AGRI-GRID concept note and build plan. Battery life is a design target, not a measured field result.</p>
      </div>

      <div className="card">
        <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Deployment Topology</h3>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>Star grid: nodes → gateway → cloud</p>
        <pre className="code">{`Node A (Zone NW) ─┐
Node B (Zone NE) ─┼─► Gateway ─► ThingsBoard + Agri Stack
Node C (Zone S)  ─┘
  IN865 · 865–867 MHz
  10-min sleep cycle`}</pre>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginTop: 14 }}>
          <div style={{ background: '#F0F9F2', border: '1px solid #BFE3C9', borderRadius: 10, padding: '12px 14px' }}>
            <div style={{ fontSize: 22, fontWeight: 800, color: 'var(--green)' }}>₹14,995</div>
            <div style={{ fontSize: 12, color: 'var(--muted)' }}>Heltec build (recommended)</div>
          </div>
          <div style={{ background: '#F5F6F1', border: '1px solid var(--border)', borderRadius: 10, padding: '12px 14px' }}>
            <div style={{ fontSize: 22, fontWeight: 800 }}>₹6,586</div>
            <div style={{ fontSize: 12, color: 'var(--muted)' }}>Budget ESP32 + Ra-02</div>
          </div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Edge AI + Build Journey</h3>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>On-gateway anomaly detection</p>
        <img src={shot('lora-cluster.jpg')} alt="AGRI-GRID bench test with multiple nodes and antennas" style={{ width: '100%', borderRadius: 12, display: 'block' }} />
        <ul style={{ fontSize: 14, lineHeight: 1.7, paddingLeft: 18, margin: '12px 0 0' }}>
          <li><b>IsolationForest</b> on gateway — sudden drop, temp spike, dry-soil flags</li>
          <li>Inference <b>&lt;100 ms</b> per reading, no cloud dependency</li>
          <li>Code: <code className="inline">backend/anomaly_detector.py</code></li>
        </ul>
      </div>
    </div>
  </>);
}
