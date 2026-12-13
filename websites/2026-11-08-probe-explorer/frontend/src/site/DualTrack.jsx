// Cross-section of the Dual-Track v2.1 field station. Depths and pipe diameters share one
// scale (6 px per cm); spacing, sensor heads and the logger box are schematic.
// Dimensions: master_dual_track_plan.md (Dual-Track v2.1) and the team's print-ready CAD v2.4
// (C-ring bands at −10 and −20 cm, conduit nose at −33.5 cm, 1A transducer ≥ 30 cm above +5 cm).
const S = 6;            // px per cm
const SURF = 280;       // y of the soil surface
const y = (cm) => SURF - cm * S; // cm above (+) or below (−) the surface → svg y

const TICKS = [10, 5, 0, -5, -10, -15, -20, -25, -30, -35];
const PAN = -20; // plow pan drawn at the deep end of its usual 15–20 cm
const minus = (t) => String(t).replace('-', '\u2212');

function Label({ x, y: ty, anchor = 'start', children, strong }) {
  return <text x={x} y={ty} textAnchor={anchor} className={strong ? 'dt-lab strong' : 'dt-lab'}>{children}</text>;
}

export default function DualTrack({ waterCm = -8 }) {
  const w = Math.min(5, Math.max(-15, waterCm));
  const wy = y(w);
  // Stream 1A: 110 mm well (≈104 mm bore), top 37 cm above soil (CAD v2.4), bottom above the plow pan
  const a = { cx: 210, w: 11 * S, top: y(37), bot: y(-18) };
  // Stream 1B: 60 mm well, Ø40×30 mm float on a 12 mm rod; deep enough that the float
  // centre reaches −15 cm with the 25 mm silt sump below it
  const b = { cx: 380, w: 6 * S, top: y(9), bot: y(-19.5) };
  // Stream 2: 32 mm conduit, two C-ring cartridges (CH1 −10 cm, CH2 −20 cm), 120 mm surface collar
  const c = { cx: 540, w: 3.2 * S, top: y(15), bot: y(-30) };
  const rings = [-10, -20];

  return (
    <figure className="dt">
      <div className="dt-scroll" tabIndex={0} aria-label="Cross-section diagram; scroll sideways on small screens">
        <svg viewBox="0 0 860 560" role="img" aria-labelledby="dt-title dt-desc">
          <title id="dt-title">Dual-Track v2.1 field station, cross-section</title>
          <desc id="dt-desc">Three instruments in one paddy plot: a 110 mm ultrasonic water-table well, a 60 mm float and reed-switch backup well, and a 32 mm C-ring soil-moisture profiler, all wired to one logger box. Depths and pipe diameters drawn to one scale; dimensions from CAD v2.4.</desc>
          <defs>
            <linearGradient id="dt-soil" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#7a5b3e" /><stop offset="1" stopColor="#4d3826" />
            </linearGradient>
            <pattern id="dt-pan" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
              <rect width="8" height="8" fill="#3d2b1d" /><line x1="0" y1="0" x2="0" y2="8" stroke="#6b5440" strokeWidth="2" />
            </pattern>
            <marker id="dt-arr" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2D78B7" /></marker>
          </defs>

          {/* ground, ponding, plow pan */}
          <rect x="70" y={y(5)} width="780" height={5 * S} fill="#cfe5f3" opacity=".6" />
          <rect x="70" y={SURF} width="780" height={y(-40) - SURF} fill="url(#dt-soil)" />
          <rect x="70" y={y(PAN)} width="780" height={5 * S} fill="url(#dt-pan)" />
          <line x1="70" x2="850" y1={SURF} y2={SURF} stroke="#2b1f14" strokeWidth="2" />
          <line x1="70" x2="850" y1={wy} y2={wy} stroke="#6FB6D9" strokeWidth="1.5" strokeDasharray="6 5" />

          {/* depth axis */}
          <line x1="58" x2="58" y1={y(10)} y2={y(-38)} stroke="#65716B" />
          {TICKS.map((t) => (
            <g key={t}>
              <line x1="52" x2="58" y1={y(t)} y2={y(t)} stroke="#65716B" />
              <text x="48" y={y(t) + 4} textAnchor="end" className="dt-tick">{t > 0 ? `+${t}` : minus(t)}</text>
            </g>
          ))}
          <text x="14" y={y(12) - 6} className="dt-tick">cm</text>

          {/* AWD band */}
          <line x1="846" x2="846" y1={y(5)} y2={y(-15)} stroke="#2D78B7" strokeWidth="2" markerStart="url(#dt-arr)" markerEnd="url(#dt-arr)" />
          <Label x={838} y={y(-3)} anchor="end" strong>AWD range</Label>
          <Label x={838} y={y(-3) + 15} anchor="end">+5 to −15 cm</Label>
          <Label x={74} y={y(PAN) + 19}>plow pan (usually 15–20 cm down): both wells stop above it</Label>
          <Label x={74} y={wy - 6}>water table</Label>

          {/* Stream 1A: ultrasonic well */}
          <g>
            <rect x={a.cx - a.w / 2} y={a.top} width={a.w} height={a.bot - a.top} fill="#f4f6f8" stroke="#55606a" strokeWidth="2" />
            <rect x={a.cx - a.w / 2 + 2} y={wy} width={a.w - 4} height={a.bot - wy} fill="#6FB6D9" opacity=".55" />
            {[0, 1, 2, 3, 4].map((i) => <line key={i} x1={a.cx - a.w / 2} x2={a.cx - a.w / 2 + 6} y1={SURF + 12 + i * 16} y2={SURF + 12 + i * 16} stroke="#55606a" strokeWidth="2" />)}
            {[0, 1, 2, 3, 4].map((i) => <line key={`r${i}`} x1={a.cx + a.w / 2 - 6} x2={a.cx + a.w / 2} y1={SURF + 12 + i * 16} y2={SURF + 12 + i * 16} stroke="#55606a" strokeWidth="2" />)}
            <rect x={a.cx - a.w / 2 - 6} y={a.top - 16} width={a.w + 12} height="16" rx="3" fill="#0B2E22" />
            <rect x={a.cx - 13} y={a.top} width="26" height="10" fill="#1d2a24" />
            <line x1={a.cx - 9} x2={a.cx - 24} y1={a.top + 12} y2={wy - 2} stroke="#2D78B7" strokeDasharray="3 4" />
            <line x1={a.cx + 9} x2={a.cx + 24} y1={a.top + 12} y2={wy - 2} stroke="#2D78B7" strokeDasharray="3 4" />
            <circle cx={a.cx + a.w / 2 - 9} cy={a.top + 34} r="4" fill="#D99A25" />
            <circle cx={a.cx - a.w / 2 + 12} cy={a.bot - 14} r="4" fill="#D99A25" />
            <Label x={a.cx} y={a.top - 24} anchor="middle" strong>1A · 110 mm ultrasonic well</Label>
          </g>

          {/* Stream 1B: float + reed ladder */}
          <g>
            <rect x={b.cx - b.w / 2} y={b.top} width={b.w} height={b.bot - b.top} fill="#f4f6f8" stroke="#55606a" strokeWidth="2" />
            <rect x={b.cx - b.w / 2 + 2} y={wy} width={b.w - 4} height={b.bot - wy} fill="#6FB6D9" opacity=".55" />
            <rect x={b.cx - 0.6 * S} y={b.top - 4} width={1.2 * S} height={b.bot - b.top - 4} fill="#e8ecef" stroke="#8a949c" />
            {Array.from({ length: 8 }, (_, i) => <line key={i} x1={b.cx - 3} x2={b.cx + 3} y1={y(5) + i * ((20 * S) / 7)} y2={y(5) + i * ((20 * S) / 7)} stroke="#2F7D46" strokeWidth="2" />)}
            <rect x={b.cx - 2 * S} y={wy - 1.5 * S} width={4 * S} height={3 * S} rx="5" fill="#79C95B" stroke="#2F7D46" strokeWidth="1.5" />
            <rect x={b.cx - b.w / 2 - 4} y={b.top - 12} width={b.w + 8} height="12" rx="3" fill="#0B2E22" />
            <rect x={b.cx - b.w / 2 + 2} y={b.bot - 2.5 * S} width={b.w - 4} height={2.5 * S} fill="#8c7158" opacity=".7" />
            <Label x={b.cx} y={b.top - 20} anchor="middle" strong>1B · 60 mm float backup</Label>
          </g>

          {/* Stream 2: C-ring profiler */}
          <g>
            <rect x={c.cx - 6 * S} y={SURF - 6} width={12 * S} height="8" rx="2" fill="#0B2E22" />
            <rect x={c.cx - c.w / 2} y={c.top} width={c.w} height={c.bot - c.top} fill="#f4f6f8" stroke="#55606a" strokeWidth="2" />
            {rings.map((d) => <rect key={d} x={c.cx - c.w / 2 - 2} y={y(d) - S} width={c.w + 4} height={2 * S} fill="#c87533" />)}
            {rings.map((d) => <rect key={`o${d}`} x={c.cx - 4} y={y(d) - 3 * S} width="8" height={1.6 * S} fill="#2c3a8c" />)}
            <path d={`M${c.cx - c.w / 2},${c.bot} L${c.cx},${c.bot + 14} L${c.cx + c.w / 2},${c.bot} z`} fill="#55606a" />
            <rect x={c.cx - c.w / 2 - 4} y={c.top - 10} width={c.w + 8} height="10" rx="3" fill="#0B2E22" />
            <Label x={c.cx} y={c.top - 18} anchor="middle" strong>2 · 32 mm C-ring profiler</Label>
          </g>

          {/* logger box and cables */}
          <g>
            <rect x="715" y={y(30)} width="10" height={y(-20) - y(30)} fill="#8a949c" />
            <rect x="672" y={y(34)} width="132" height="74" rx="8" fill="#0B2E22" />
            <text x="738" y={y(34) + 22} textAnchor="middle" className="dt-box b">Logger · E-01 box</text>
            <text x="738" y={y(34) + 40} textAnchor="middle" className="dt-box">ESP32 · microSD</text>
            <text x="738" y={y(34) + 55} textAnchor="middle" className="dt-box">DS3231 · 2S Li-ion</text>
            {[a.cx + 10, b.cx, c.cx].map((x0, i) => (
              <path key={i} d={`M${x0},${[a.top - 16, b.top - 12, c.top - 10][i]} C${x0},${y(36) - 20 + i * 6} 640,${y(36) - 20 + i * 6} 672,${y(34) + 20 + i * 14}`} fill="none" stroke="#16231D" strokeWidth="1.5" opacity=".6" />
            ))}
          </g>

          {/* callouts */}
          <Label x={a.cx + a.w / 2 + 8} y={a.top + 8}>JSN-SR04T, ≥ 30 cm above +5</Label>
          <Label x={a.cx - a.w / 2 - 8} y={a.top + 38} anchor="end">air DS18B20</Label>
          <Label x={a.cx - a.w / 2 - 8} y={a.top + 53} anchor="end">(speed of sound)</Label>
          <Label x={a.cx + a.w / 2 + 8} y={a.bot - 10}>water DS18B20</Label>
          <Label x={b.cx + b.w / 2 + 8} y={wy + 4}>Ø40×30 float</Label>
          <Label x={b.cx + b.w / 2 + 8} y={y(2)}>6–8 reed ladder</Label>
          <Label x={b.cx + b.w / 2 + 8} y={b.bot - 4}>25 mm silt sump</Label>
          <Label x={c.cx + c.w / 2 + 8} y={y(-10) + 4}>CH1 · −10 cm</Label>
          <Label x={c.cx + c.w / 2 + 8} y={y(-20) + 4}>CH2 · −20 cm</Label>
          <Label x={c.cx + c.w / 2 + 8} y={y(-15) + 4}>oscillator per band</Label>
          <Label x={c.cx + c.w / 2 + 8} y={SURF - 10}>120 mm collar</Label>
        </svg>
      </div>
      <figcaption>Depths and pipe diameters drawn to one scale (6 px = 1 cm); spacing and the logger box are schematic. Water table shown at {minus(w)} cm. Dimensions from the Dual-Track v2.1 plan and the team's CAD v2.4.</figcaption>
    </figure>
  );
}
