import { useId, useState } from 'react';
import { crossCheck, DRY_CM, WET_CM, DRY_MAX_FRACTION, WET_MIN_FRACTION } from './crossCheck.js';

const TONE = {
  CONSISTENT: ['ok', 'Channels agree', 'Logged as corroborated evidence for this field.'],
  DISCREPANCY: ['bad', 'Channels disagree', 'Nothing is averaged. The field goes to a person for review.'],
  INDETERMINATE: ['warn', 'Not comparable here', 'Between 0 and +3 cm of standing water, depth does not predict a wet area, so no verdict is claimed.'],
  'NO SPACE OBSERVATION': ['idle', 'No satellite pass', 'The well still drives today\'s advice; the record stays uncorroborated until the next pass.'],
};

const PRESETS = [
  ['AWD dry-down, dry field', -9, 0.02, true],
  ['Dry well, radar sees water', -9, 0.45, true],
  ['Flooded, satellite agrees', 5, 0.72, true],
  ['Between passes', -9, 0.3, false],
];

const pct = (f) => `${Math.round(f * 100)}%`;
const cm = (v) => `${v > 0 ? '+' : ''}${v.toFixed(1)} cm`;

/** Interactive version of the ground-vs-space rule in backend/space/sar.py. */
export default function CrossCheck() {
  const [ground, setGround] = useState(-9);
  const [fraction, setFraction] = useState(0.45);
  const [pass, setPass] = useState(true);
  const id = useId();
  const r = crossCheck(ground, pass ? fraction : null);
  const [tone, head, line] = TONE[r.status] || ['idle', r.status, ''];

  return (
    <div className="xc">
      <div className="xc-controls">
        <div className="xc-presets" role="group" aria-label="Example situations">
          {PRESETS.map(([label, g, f, p]) => (
            <button key={label} type="button" onClick={() => { setGround(g); setFraction(f); setPass(p); }}>{label}</button>
          ))}
        </div>

        <label className="xc-field" htmlFor={`${id}-g`}>
          <span><b>Ground</b> · water level at the well <em>{cm(ground)}</em></span>
          <input id={`${id}-g`} type="range" min={-15} max={8} step={0.5} value={ground} aria-valuetext={cm(ground)} onChange={(e) => setGround(Number(e.target.value))} />
          <small><span>−15 cm (AWD re-irrigation point)</span><span>+8 cm</span></small>
        </label>

        <label className="xc-field" htmlFor={`${id}-f`}>
          <span><b>Space</b> · field area the SAR model calls wet <em>{pass ? pct(fraction) : 'no pass'}</em></span>
          <input id={`${id}-f`} type="range" min={0} max={1} step={0.01} value={fraction} aria-valuetext={pass ? pct(fraction) : 'no pass'} disabled={!pass} onChange={(e) => setFraction(Number(e.target.value))} />
          <small><span>0%</span><span>100%</span></small>
        </label>

        <label className="xc-toggle"><input type="checkbox" checked={pass} onChange={(e) => setPass(e.target.checked)} /> Sentinel-1 pass available</label>
      </div>

      <div className={`xc-verdict ${tone}`}>
        <small>Verdict</small>
        <div aria-live="polite" aria-atomic="true">
          <b>{r.status}</b>
          <p><strong>{head}.</strong> {line}</p>
        </div>
        <dl>
          <div><dt>Ground says</dt><dd>{r.groundSays}</dd></div>
          <div><dt>Space says</dt><dd>{r.sarSays ?? '—'}</dd></div>
          <div><dt>Review</dt><dd>{r.review}</dd></div>
        </dl>
        <p className="xc-rule">
          Rule: ground ≤ {DRY_CM} cm is dry and needs ≤ {pct(DRY_MAX_FRACTION)} wet area; ground ≥ {WET_CM} cm is flooded and needs ≥ {pct(WET_MIN_FRACTION)}.
          A depth and an area are different quantities, so they are compared only at the extremes. Same rule and constants as <code>backend/space/sar.py</code>.
        </p>
      </div>
    </div>
  );
}
