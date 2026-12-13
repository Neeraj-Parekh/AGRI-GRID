// Parity test: the browser port must give the same verdict as backend/space/sar.py.
// Run: node src/site/crossCheck.test.mjs   (regenerate the fixture from the Python module if its constants change)
import { readFileSync } from 'node:fs';
import { crossCheck } from './crossCheck.js';

const rows = JSON.parse(readFileSync(new URL('./crossCheck.fixture.json', import.meta.url)));
let fail = 0;
for (const [g, f, status, review, groundSays, sarSays] of rows) {
  const r = crossCheck(g, f);
  const ok = r.status === status && r.review === review && r.groundSays === groundSays && (r.sarSays ?? null) === (sarSays ?? null);
  if (!ok) { fail++; console.error('MISMATCH', { g, f, want: { status, review, groundSays, sarSays }, got: r }); }
}
console.log(`${rows.length - fail}/${rows.length} cross-check cases match backend/space/sar.py`);
process.exit(fail ? 1 : 0);
