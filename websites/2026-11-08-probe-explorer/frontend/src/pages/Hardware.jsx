import { Link } from 'react-router-dom';
import DualTrack from '../site/DualTrack.jsx';
import Photo from '../site/Photo.jsx';

// Dual-Track v2.1 build plan (Dec 2026). These are design values; no bench test has been run yet.
const BOM = [
  ['1A', 'JSN-SR04T ultrasonic, 5 V', 'Water table in the 110 mm well, median of 9 pings'],
  ['1A', '2 × DS18B20', 'Air column (speed of sound) and water temperature'],
  ['1B', 'Ø40 × 30 mm float, 2 × Ø8 × 3 mm N52 magnets', 'Rides a smooth 12 mm rod in the 60 mm well'],
  ['1B', '6–8 reed switches on a resistor ladder', 'One analogue wire (GPIO36) gives the float step'],
  ['2', '74AC14 + 74HC4040 (÷256)', '8–15 MHz oscillator in the 32 mm bore, counted by the ESP32'],
  ['2', 'Copper C-rings in 2 printed cartridges', 'CH1 centred at −10 cm and CH2 at −20 cm (CAD v2.4)'],
  ['Logger', 'ESP32 DevKit V1, microSD, DS3231', 'Logs every stream with a real-time clock, offline, in the printed E-01 box'],
  ['Power', '2S Li-ion + LM2940-5.0', 'Quiet linear 5 V rail for the ultrasonic and logic'],
];

const TESTS = [
  ['Water-table accuracy', 'Flood-and-drain, +5 to −15 cm in 2.5 cm steps, against a ruler', 'within ±0.5 cm'],
  ['Gravimetric calibration', 'Oven-dried Pune clay (ASTM D2216), packed at a recorded bulk density', 'counts → water content curve'],
  ['kHz vs MHz salt benchmark', 'Same copper band and soils read by kHz touch, then by the 8–15 MHz oscillator', 'salt sensitivity'],
];

export default function Hardware() {
  return (<>
    <h1 className="page-title">Hardware</h1>
    <p className="page-sub">Dual-Track v2.1: the build for the PCCOE IGC finals, 20–21 Jan 2027. <span className="badge b-proto">BUILD IN PROGRESS</span></p>

    <div className="card" style={{ marginBottom: 16 }}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Three streams, one logger</h3>
      <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 12px' }}>Water table by ultrasound (1A) and by float (1B); soil moisture by an 8–15 MHz C-ring profiler (2). Depths and pipe diameters to scale.</p>
      <DualTrack />
    </div>

    <div className="card" style={{ marginBottom: 16 }}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Printed parts · CAD v2.4</h3>
      <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 12px' }}>20 parts for a Bambu Lab A1 in PETG: about 1.3 kg of filament and 63 hours of printing. Each part is checked to be watertight, to fit the bed and to slice without warnings. The box hangs glands-down on a post bracket, and every gland is engraved with its cable. Not printed yet.</p>
      <div className="site-cad-figs">
        <Photo name="cad-parts-v2.4.jpg" ratio="1600 / 1000" alt="Rendered sheet of the 20 printed parts" caption="All printed parts, rendered from the CAD files." />
        <Photo name="cad-field-layout-v2.4.jpg" ratio="1600 / 853" alt="Plan and side view of one node in the field, with cable runs" caption="Field layout: well spacing, heights and the cable for each gland." />
        <Photo name="cad-sections-v2.4.jpg" className="wide" ratio="1600 / 386" alt="Half sections of the float well, the ultrasonic cap, the C-ring probe and the open enclosure" caption="Assembly sections: float well, ultrasonic cap, C-ring probe and enclosure." />
      </div>
    </div>

    <div className="hw-grid">
      <div className="card">
        <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Parts by stream</h3>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>From the Dual-Track v2.1 build plan</p>
        <table className="tbl" style={{ fontSize: 13.5 }}>
          <thead><tr><th>Stream</th><th>Part</th><th>Job</th></tr></thead>
          <tbody>{BOM.map(([s, p, j]) => <tr key={p}><td><b>{s}</b></td><td>{p}</td><td>{j}</td></tr>)}</tbody>
        </table>
      </div>

      <div className="card">
        <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Bench tests before the finals</h3>
        <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>Not run yet. Results will replace these targets.</p>
        <table className="tbl" style={{ fontSize: 13.5 }}>
          <thead><tr><th>Test</th><th>Method</th><th>Target</th></tr></thead>
          <tbody>{TESTS.map(([t, m, g]) => <tr key={t}><td><b>{t}</b></td><td>{m}</td><td>{g}</td></tr>)}</tbody>
        </table>
        <p style={{ fontSize: 13.5, lineHeight: 1.6, marginTop: 14 }}>
          The bund-leak flag compares drying rates between neighbouring wells and runs on simulated data for now. Ground-vs-satellite checks use <code className="inline">backend/space/sar.py</code>.
          The archived v5 probe is still explorable in the <Link to="/probe">Probe Explorer</Link>.
        </p>
      </div>
    </div>

    <div className="card" style={{ marginTop: 16 }}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18, fontWeight: 700 }}>Round 1 hardware, July 2026</h3>
      <p style={{ color: 'var(--muted)', fontSize: 13.5, margin: '0 0 14px' }}>The first bench nodes and radio tests, kept as the starting point Dual-Track grew from.</p>
      <div className="site-gallery four">
        <Photo name="prototype-1.jpg" alt="Round 1 sensor node on the bench" caption="Round 1 node" />
        <Photo name="prototype-2.jpg" alt="Inside a Round 1 sensor node" caption="Node internals" />
        <Photo name="prototype-4.jpg" alt="Two radio boards in a link test" caption="Radio link test" />
        <Photo name="prototype-3.jpg" alt="Parts laid out for the build" caption="Parts for the build" />
      </div>
    </div>
  </>);
}
