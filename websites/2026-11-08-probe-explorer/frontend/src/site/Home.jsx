import { Link } from 'react-router-dom';
import { ArrowRight, Satellite, Cpu, Brain, ShieldCheck, Smartphone, Users, Landmark, Leaf, Store, Waves, Gauge, Radio, CheckCircle2, XCircle, FlaskConical, Scale, Activity } from 'lucide-react';
import SkyBanner from '../components/three/SkyBanner.jsx';
import StoryScroll from '../components/three/StoryScroll.jsx';
import Photo from './Photo.jsx';
import DualTrack from './DualTrack.jsx';
import CrossCheck from './CrossCheck.jsx';
import { NODES } from '../data/demo.js';
import './site.css';

const heroNodes = NODES.filter(n => n.fieldId === 'AGRI-001').map(n => ({ id: n.id, water: n.water, status: n.status }));

const STATS = [
  { v: '3.9 Mt', l: 'methane a year from India\'s irrigated paddy fields', s: '2026 study of Indian paddy emissions, as reported in the press' },
  { v: '30–70%', l: 'less methane when fields follow Alternate Wetting and Drying, with no yield loss', s: 'IRRI' },
  { v: 'up to 30%', l: 'less irrigation water under AWD', s: 'IRRI / CGIAR' },
  { v: '−15 cm', l: 'the AWD re-irrigation point: below the soil surface, checked today by hand with a field-water tube', s: 'IRRI' },
];

// Dual-Track v2.1 is the build for the PCCOE IGC 2026 finals (20–21 Jan 2027).
const STREAMS = [
  {
    icon: Waves, id: '1A', t: 'Ultrasonic water-table well', role: 'Primary AWD reading · saturated paddy',
    specs: ['110 mm PVC bore, nothing inside it to echo off', 'JSN-SR04T at 5 V, median of 9 pings', 'Air-column DS18B20 corrects the speed of sound', 'Stops above the 15–20 cm plow pan'],
    claim: 'Designed to track the perched water table from +5 to −15 cm; bench test 1 will measure it against a ±0.5 cm target.',
  },
  {
    icon: Gauge, id: '1B', t: 'Float and reed-ladder well', role: 'Compact backup · no ultrasonics',
    specs: ['Ø40 × 30 mm float with two Ø8 mm magnets', 'Smooth 12 mm rod, so the float cannot stick', '6–8 reed switches on a resistor ladder, one ADC pin (GPIO36)', '25 mm silt sump and a fine mesh sock'],
    claim: 'Two wires down the rod and about 12–15 mm resolution, with almost nothing to fail.',
  },
  {
    icon: Radio, id: '2', t: '8–15 MHz C-ring profiler', role: 'Soil moisture where the soil drains',
    specs: ['Two printed C-ring cartridges on a 32 mm conduit: CH1 at −10 cm, CH2 at −20 cm', '74AC14 oscillator + 74HC4040 ÷256 beside each band', 'ESP32 pulse counter reads each depth (GPIO34/35)', '120 mm surface collar against bypass flow'],
    claim: 'To be calibrated by oven-drying local soil (ASTM D2216) at a recorded bulk density.',
  },
];

const SELF_CHECK = [
  ['AGREE', 'Ultrasound (1A) and float (1B) agree within ±12.5 mm, and the soil bands fit that water table. The level is sent on.'],
  ['SPLIT_1A_1B', 'The two wells disagree by more than ±12.5 mm. The record is marked ground suspect before any satellite comparison.'],
  ['SOIL_CONTRADICTS_TABLE', 'The wells say the soil is saturated but CH1 reads dry, or the reverse. One of them is wrong, and the node says so.'],
  ['BELOW_WELL_RANGE', 'The water table has dropped below the wells (about −15 cm). Only the soil bands still read, and the record says that.'],
];

const HYPOTHESES = [
  ['H1', '1A and 1B agree within ±12.5 mm over flood-and-drain cycles from +5 to −15 cm', 'Bench test 1, against a mm ruler', 'Not done'],
  ['H2', 'CH1\'s frequency shifts clearly when the water table crosses its depth (−10 cm)', 'The same bucket test, with Stream 2 beside 1A', 'Not done'],
  ['H3', 'On overpass days, the node\'s flooded (≥ 3 cm) and dry (≤ 0 cm) readings match the radar\'s wet fraction at the extremes more often than chance, and every miss traces to one channel', 'A field season with the model wired in', 'Future work'],
];

const PIPE = [
  ['Sentinel-1 GRD', 'C-band radar, VV and VH, through cloud, day or night'],
  ['Prepare', 'VV and VH backscatter in dB, cut to 512 × 512 tiles'],
  ['ResNet-34 U-Net', 'Sen1Floods11: 4,384 weakly labelled chips for training; 431 hand-labelled chips split into train, validation and test'],
  ['Field wet fraction', 'The water mask, clipped to each field boundary, gives one number per field'],
  ['Cross-check', 'Compared with the ground well before any advice goes out'],
];

const SAR_METRICS = [
  { v: '0.3817', l: 'mIoU on the official 90-chip test set', s: 'Our headline. Decision threshold fixed on validation, never tuned on test.', tone: 'head' },
  { v: '0.4122 ± 0.0071', l: 'validation mIoU across 3 training seeds', s: 'How much the score moves from one training run to the next.' },
  { v: '0.4382', l: 'Bolivia, held out of training', s: 'A hint that the model transfers; 15 chips are too few to headline.' },
];

const AI = [
  { icon: Satellite, t: 'SAR water mapping', d: 'ResNet-34 U-Net on Sentinel-1 VV/VH: 0.3817 mIoU on the official Sen1Floods11 test split. When the model is not loaded, the code says so instead of inventing a mask.', b: ['b-active', 'Measured'] },
  { icon: ShieldCheck, t: 'Discrepancy engine', d: 'Ground and space are compared only where the comparison makes no hidden assumption. Disagreement goes to a person, never into an average. backend/space/sar.py runs 70 self-tests, this rule among them.', b: ['b-active', 'Built · tested'] },
  { icon: Cpu, t: 'Probe calibration', d: 'Turns oscillator counts into volumetric water content, fitted to oven-dried local soil at a recorded bulk density.', b: ['b-proto', 'Bench test planned'] },
  { icon: Brain, t: 'Spatial anomaly detection', d: 'Compares drying rates across neighbouring wells. One zone draining far faster than the rest points to a leaking bund, not weather.', b: ['b-sim', 'Prototype · simulated data'] },
];

const EVOLUTION = [
  ['v4', 'Printed kHz touch probe', 'Dropped: printed PETG can wick water along its layer lines, and kHz readings follow salt and clay films as much as water.'],
  ['v5', 'One-piece printed tube', 'Archived: a tall print wobbles on a bed-slinger printer, and its reference electrode drifted with temperature.'],
  ['v6', 'Dual-Track v2.1', 'Water table read by ultrasound and a float, which no clay film can foul. Soil moisture moved up to 8–15 MHz.'],
];

const TESTS = [
  { icon: Activity, t: 'Water-table accuracy', d: 'Three flood-and-drain cycles from +5 to −15 cm in 2.5 cm steps beside a millimetre ruler, logging ultrasound, reeds and both temperatures.', m: 'Target: within ±0.5 cm' },
  { icon: Scale, t: 'Gravimetric calibration', d: 'Pune clay oven-dried at 105–110 °C, sieved, wetted to set water contents and packed in 3–4 cm layers with the bulk density recorded.', m: 'ASTM D2216 method' },
  { icon: FlaskConical, t: 'kHz vs MHz salt benchmark', d: 'The same copper band read first by kHz touch, then by the 8–15 MHz oscillator, in water, salted clay and draining slurry.', m: 'Same band and soils; only the read-out changes' },
];

const CLAIMS = [
  ['Designed to track perched paddy water tables from +5 to −15 cm above the plow pan; bench test 1 will measure it.', 'Works for every crop and every soil.'],
  ['We expect the 8–15 MHz profiler to be far less salt-sensitive than kHz touch sensing; bench test 3 will measure by how much.', 'Salinity-proof, like a laboratory TDR.'],
  ['The SAR model scores 0.3817 mIoU on a test set it was never tuned on.', 'A pixel-wise or training-set score as a field-level accuracy.'],
];

const WHO = [
  { icon: Smartphone, t: 'Farmer', d: 'One SMS in Marathi, Hindi or English: irrigate, wait, or check a bund.', planned: false },
  { icon: Users, t: 'FPO', d: 'Every member field on one map, with the fields that need a visit first.', planned: false },
  { icon: Landmark, t: 'Agriculture department', d: 'AWD adoption and water saved, by block and district, with per-field evidence.', planned: false },
  { icon: Leaf, t: 'Carbon & water credits', d: 'An evidence trail per field: every reading with its well, time and a satellite cross-check.', planned: true },
  { icon: Store, t: 'Marketplaces', d: 'Low-water rice labels, input and insurance offers tied to verified practice.', planned: true },
];

const ROADMAP = [
  ['Done', 'Round 2', 'Bench nodes, the dashboard, a trained SAR model and the cross-check rule.'],
  ['Now', 'Dual-Track build', 'Printing and wiring the wells and the C-ring profiler; bench tests 1 to 3.'],
  ['Jan 2027', 'Finals demo', 'A 24-hour offline run at the PCCOE IGC finals, logging to SD card.'],
  ['Next', 'Field pilot', 'Wells on a real paddy plot for a full AWD cycle, checked against live Sentinel-1 passes.'],
];

const PHOTOS = [
  ['prototype-1.jpg', 'Round 1 sensor node on the bench', 'Round 1 node'],
  ['prototype-2.jpg', 'Inside a Round 1 sensor node', 'Node internals'],
  ['prototype-4.jpg', 'Two radio boards in a link test', 'Radio link test'],
  ['prototype-3.jpg', 'Parts laid out for the build', 'Parts for the build'],
];

// Add members as [name, role]. Only filled entries render.
const TEAM = [['Neeraj Parekh', 'Team lead']];

export default function Home() {
  return (
    <div className="site">
      <header className="site-nav">
        <a href="#top" className="site-brand"><span className="brand-mark">AG</span> AGRI-GRID</a>
        <nav aria-label="Sections"><a href="#problem">Problem</a><a href="#how">How it works</a><a href="#ground">Ground</a><a href="#space">Space</a><a href="#check">Cross-check</a><a href="#proof">Proof</a></nav>
        <Link to="/dashboard" className="btn site-cta">Open dashboard <ArrowRight size={15} /></Link>
      </header>

      <section id="top" className="site-hero">
        <SkyBanner nodes={heroNodes} height="min(68vh, 620px)" className="site-hero-sky" />
        <div className="site-hero-copy">
          <span className="site-kicker">AI for Climate Change · Paddy water and methane</span>
          <h1>See the water under the mud. Save it, and prove it.</h1>
          <p>AGRI-GRID reads the paddy water table with low-cost PVC wells and printed parts, maps flooding from space with a trained Sentinel-1 radar model, and uses every radar pass to audit the ground record. Where the two disagree, a person reviews the field. Farmers get one clear SMS; buyers and governments get evidence they can check.</p>
          <div className="site-actions"><a href="#how" className="btn">See how it works</a><Link to="/dashboard" className="btn ghost">Open the dashboard</Link></div>
        </div>
      </section>

      <section id="problem" className="site-sec">
        <div className="site-wrap">
          <h2>Flooded rice is a methane factory, and the fix is already known</h2>
          <p className="site-lead">Alternate Wetting and Drying works. Checking a field-water tube by hand, in every field, every day, is the bottleneck, and nobody can prove it was done.</p>
          <div className="site-stats">{STATS.map(s => <div key={s.v} className="site-stat"><b>{s.v}</b><p>{s.l}</p><small>{s.s}</small></div>)}</div>
        </div>
      </section>

      <div id="how"><StoryScroll /></div>

      <section id="ground" className="site-sec">
        <div className="site-wrap">
          <span className="site-kicker">Ground · Dual-Track v2.1</span>
          <h2>Three instruments, each matched to the water it measures</h2>
          <p className="site-lead">Standing and perched water is read by ultrasound and by a float, which no clay film can foul. Soil moisture is read separately, at radio frequency, where the soil drains. If one water-table stream fails, the other still reads; all three share one logger.</p>
          <DualTrack />
          <div className="site-streams">
            {STREAMS.map(({ icon: I, id, t, role, specs, claim }) => (
              <article key={id} className="site-stream">
                <header><span className="site-stream-id">{id}</span><div><h3>{t}</h3><small>{role}</small></div><I size={20} /></header>
                <ul>{specs.map(x => <li key={x}>{x}</li>)}</ul>
                <p>{claim}</p>
              </article>
            ))}
          </div>
          <p className="site-fine">All three streams log to one ESP32 with a microSD card and a DS3231 clock, powered by a 2S Li-ion pack through a quiet linear 5 V regulator, sized for a 24-hour offline run.</p>

          <div className="site-selfcheck">
            <div>
              <span className="site-kicker">The node checks itself first</span>
              <h3>One quantity, measured two ways, then checked against a third physics</h3>
              <p>Published IoT water loggers agreed with manual readings only about 90% of the time in one 2026 field study, so a single sensor's fault looks like data. Ours compares sound, a magnetic float and soil capacitance, and attaches the result to every reading. If the node disagrees with itself, the record says so and the satellite is not blamed. These states are the design; the firmware rule is not written yet.</p>
            </div>
            <dl>{SELF_CHECK.map(([k, d]) => <div key={k}><dt><code>{k}</code></dt><dd>{d}</dd></div>)}</dl>
          </div>

          <div className="site-cad">
            <div className="site-cad-head">
              <span className="site-kicker">Print-ready parts · CAD v2.4, 12 Dec 2026</span>
              <h3>Every part drawn to size and checked before printing</h3>
              <p>20 parts for a Bambu Lab A1 in PETG, about 1.3 kg of filament and 63 hours of printing. Each one is checked to be watertight and a single body, to fit the bed, and to slice without warnings. The oscillator boards, their cables and the post bracket are modelled inside the assembly, so nothing clashes, and two independent reviews checked the design. The depths in the diagram above come from these files. Nothing has been printed yet.</p>
            </div>
            <div className="site-cad-figs">
              <Photo name="cad-parts-v2.4.jpg" ratio="1600 / 1000" alt="Rendered sheet of the 20 printed parts: well segments, sump cap, float, caps, C-ring cartridges, spacers, nose plug, collar, the logger enclosure and its post bracket" caption="All printed parts, rendered from the CAD files. Target design, not printed yet." />
              <Photo name="cad-field-layout-v2.4.jpg" ratio="1600 / 853" alt="Plan and side view of one node in the field: the three wells 30 to 40 cm apart around a post, with every cable run measured" caption="One node in the field. The whole node fits inside one 10 m Sentinel-1 pixel." />
            </div>
          </div>
        </div>
      </section>

      <section id="space" className="site-sec alt">
        <div className="site-wrap">
          <span className="site-kicker">Space · Sentinel-1 SAR model</span>
          <h2>A water map from radar, with an accuracy we can defend</h2>
          <p className="site-lead">Monsoon cloud hides paddy fields from optical satellites for weeks. C-band radar sees through it. Our model turns each Sentinel-1 pass into the share of every field that is under water. It has not yet been validated on paddy fields; the ground wells are how we will check it.</p>
          <ol className="site-pipe">{PIPE.map(([t, d], i) => <li key={t}><small>{String(i + 1).padStart(2, '0')}</small><b>{t}</b><p>{d}</p></li>)}</ol>
          <div className="site-metrics">
            {SAR_METRICS.map(m => <div key={m.v} className={`site-metric ${m.tone || ''}`}><b>{m.v}</b><p>{m.l}</p><small>{m.s}</small></div>)}
          </div>
          <p className="site-fine">All scores are mean intersection-over-union per chip on Sen1Floods11; 0.3817 is the mean over the 89 readable chips of the 90-chip test split. 82.7% of the weakly labelled training chips share a flood event with validation or test; our audit estimates this lifts validation mIoU by about 0.036. A global pixel-wise score (0.59–0.65) also exists, but it flatters a field-level claim, so we never present it as one. An older Pune model whose headline was a training-set figure is retired, and its number is not quoted anywhere.</p>
        </div>
      </section>

      <section id="check" className="site-sec">
        <div className="site-wrap">
          <span className="site-kicker">Cross-check · what makes the record trustworthy</span>
          <h2>Each radar pass audits the ground record</h2>
          <p className="site-lead">The well drives the daily advice. Every 6 to 12 days a Sentinel-1 pass checks it. Try it: move the well's water level and the radar's wet area. This page's copy of the rule matches the backend on 168 test cases.</p>
          <CrossCheck />
        </div>
      </section>

      <section id="ai" className="site-sec alt">
        <div className="site-wrap">
          <span className="site-kicker">AI</span>
          <h2>Four software layers, each labelled with how far along it is</h2>
          <div className="site-cards four">{AI.map(({ icon: I, t, d, b }) => <div key={t} className="site-card"><I size={22} /><h3>{t}</h3><p>{d}</p><span className={`badge ${b[0]}`}>{b[1]}</span></div>)}</div>
        </div>
      </section>

      <section id="proof" className="site-sec">
        <div className="site-wrap">
          <span className="site-kicker">Method</span>
          <h2>How we got here, and how we will prove it</h2>
          <ol className="site-evo">{EVOLUTION.map(([v, t, d]) => <li key={v}><small>{v}</small><b>{t}</b><p>{d}</p></li>)}</ol>
          <p className="site-fine">The archived v5 probe keeps its interactive walkthrough: <Link to="/probe">open the Probe Explorer</Link>.</p>
          <h3 className="site-h3">Bench tests before the finals</h3>
          <div className="site-cards three">{TESTS.map(({ icon: I, t, d, m }) => <div key={t} className="site-card"><I size={22} /><h3>{t}</h3><p>{d}</p><span className="badge b-proto">{m}</span></div>)}</div>
          <h3 className="site-h3">The research question and what each test settles</h3>
          <p className="site-fine">Can a cheap node that checks itself make each radar pass a fair audit of the ground record, so that a disagreement points to one faulty channel instead of being averaged away?</p>
          <div className="site-hyp" style={{ overflowX: 'auto' }}>
            <table className="tbl">
              <thead><tr><th>#</th><th>Hypothesis</th><th>How it is tested</th><th>Status</th></tr></thead>
              <tbody>{HYPOTHESES.map(([h, t, m, st]) => <tr key={h}><td><b>{h}</b></td><td>{t}</td><td>{m}</td><td><span className="badge b-proto">{st}</span></td></tr>)}</tbody>
            </table>
          </div>
          <h3 className="site-h3">What we claim, and what we will not</h3>
          <div className="site-claims" role="table" aria-label="Claims we defend and claims we refuse">
            <div role="row" className="head"><span role="columnheader"><CheckCircle2 size={16} /> We claim</span><span role="columnheader"><XCircle size={16} /> We never claim</span></div>
            {CLAIMS.map(([yes, no]) => <div role="row" key={yes}><span role="cell">{yes}</span><span role="cell">{no}</span></div>)}
          </div>
        </div>
      </section>

      <section id="who" className="site-sec alt">
        <div className="site-wrap">
          <span className="site-kicker">Precision decisions</span>
          <h2>One field record, five people who act on it</h2>
          <div className="site-cards five">{WHO.map(({ icon: I, t, d, planned }) => <div key={t} className="site-card"><I size={22} /><h3>{t}</h3><p>{d}</p>{planned && <span className="badge b-demo">Planned</span>}</div>)}</div>
        </div>
      </section>

      <section className="site-sec">
        <div className="site-wrap">
          <span className="site-kicker">Roadmap</span>
          <h2>From the bench to the paddy</h2>
          <ol className="site-road">{ROADMAP.map(([w, t, d]) => <li key={t}><small>{w}</small><b>{t}</b><p>{d}</p></li>)}</ol>
        </div>
      </section>

      <section id="evidence" className="site-sec alt">
        <div className="site-wrap">
          <span className="site-kicker">Evidence</span>
          <h2>From the bench</h2>
          <div className="site-gallery four">
            {PHOTOS.map(([f, alt, cap]) => <Photo key={f} name={f} alt={alt} caption={cap} />)}
          </div>
          <p className="site-fine">Team photos of the Round 1 hardware, July 2026. Dual-Track photos will be added as the build is printed.</p>
        </div>
      </section>

      <section id="team" className="site-sec">
        <div className="site-wrap site-team-line">
          <div>
            <span className="site-kicker">Team FusionForge · MIT Academy of Engineering, Pune</span>
            <h2>The team</h2>
          </div>
          <ul>{TEAM.filter(([n]) => n).map(([n, r]) => <li key={n}><b>{n}</b><small>{r}</small></li>)}</ul>
        </div>
      </section>

      <footer className="site-foot">
        <div className="site-wrap">
          <p><b>AGRI-GRID</b> · prototype for the Indradhanu PCCOE International Grand Challenge 2026. Dashboard data is simulated unless marked live; nothing here claims a deployment we have not done.</p>
          <p className="site-fine">Sources: IRRI, Alternate wetting and drying (ghgmitigation.irri.org); CGIAR CCAFS AWD case study (2014); IWMI (2024) on rice's share of global CH₄; 2026 study of Indian paddy methane as reported by The Hindu and others (primary paper to be cited once confirmed). SAR training data: Sen1Floods11 (Bonafilia et al., 2020); contains modified Copernicus Sentinel data. Weather: Open-Meteo. Hero photo: Unsplash, used as reference imagery.</p>
        </div>
      </footer>
    </div>
  );
}
