import { useEffect, useRef, useState } from 'react';
import './three.css';

export const STORY = [
  { kicker: '01 · Space', title: 'A radar satellite images the field', body: 'Sentinel-1 sends C-band radar pulses through cloud, day or night. Standing water reflects the pulse away from the satellite, so flooded ground shows dark in VV and VH, across every field at once. Under a tall rice canopy flooded fields can turn bright instead, one reason a ground well checks the radar.', tag: 'Real data source · free from ESA Copernicus' },
  { kicker: '02 · Ground', title: 'Two kinds of instrument read the water you cannot see', body: 'A 110 mm well with an ultrasonic sensor tracks the paddy water table from +5 to −15 cm, with a float-and-reed well as backup. A separate 8–15 MHz C-ring probe profiles soil moisture where the soil drains. The AWD decision lives at −15 cm.', tag: 'Dual-Track v2.1 · being built for the finals' },
  { kicker: '03 · AI', title: 'A trained model maps water from space', body: 'A ResNet-34 U-Net turns Sentinel-1 VV and VH into a water mask: 0.3817 mIoU on the 90-chip Sen1Floods11 test set, with the threshold fixed on validation, never on test. The mask becomes one number per field: the share of it that is wet.', tag: 'SAR model measured · field wiring in progress' },
  { kicker: '04 · Check', title: 'Each radar pass audits the ground record', body: 'The well drives the daily advice. Every 6 to 12 days a Sentinel-1 pass checks it. A depth and an area are different quantities, so they are compared only at the extremes. Agreement is logged as evidence; disagreement is never averaged away, and the field goes to a person for review.', tag: 'Same rule in the backend and on this page' },
  { kicker: '05 · Farmer', title: 'One SMS, in the farmer\'s language, with one clear action', body: '"Field A1: water 15 cm below the soil. Irrigate today." No app or data plan needed. The farmer runs the pump only when the field needs it.', tag: 'Demo: ESP32 gateway + SIM800L' },
  { kicker: '06 · Everyone', title: 'The same evidence serves the whole chain', body: 'FPOs see every member field. Agriculture departments see AWD adoption with per-field evidence. Carbon and water credit buyers get an evidence trail. Credits and marketplace links are planned, not built.', tag: 'Roadmap' },
];

function webglOK() {
  try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; }
}

/** Static version: used when there is no WebGL, so the story never becomes a tall empty gap. */
function StoryStatic() {
  return (
    <section className="ag-story-static" aria-label="How AGRI-GRID works">
      <div className="ag-story-static-wrap">
        <span className="site-kicker">How it works</span>
        <h2>From a radar pass to one SMS, in six steps</h2>
        <ol>
          {STORY.map((s) => (
            <li key={s.kicker}>
              <small>{s.kicker}</small>
              <h3>{s.title}</h3>
              <p>{s.body}</p>
              <span className="ag-story-tag">{s.tag}</span>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}

/** Scroll-driven 3D story. Renders a tall section with a sticky canvas and captions. */
export default function StoryScroll({ sarImage }) {
  const section = useRef(null), canvas = useRef(null), api = useRef(null);
  const [chapter, setChapter] = useState(0);
  const [failed, setFailed] = useState(() => typeof document !== 'undefined' && !webglOK());

  useEffect(() => {
    if (failed) return undefined;
    let disposed = false;
    import('../../three/storyScene.js').then(({ mountStory }) => {
      if (disposed || !canvas.current) return;
      try { api.current = mountStory(canvas.current, { onChapter: setChapter, sarImage }); } catch { setFailed(true); }
      onScroll();
    }).catch(() => setFailed(true));
    function onScroll() {
      const el = section.current; if (!el || !api.current) return;
      const r = el.getBoundingClientRect(); const total = el.offsetHeight - window.innerHeight;
      api.current.setProgress(total > 0 ? Math.min(1, Math.max(0, -r.top / total)) : 0);
    }
    window.addEventListener('scroll', onScroll, { passive: true }); window.addEventListener('resize', onScroll);
    return () => { disposed = true; window.removeEventListener('scroll', onScroll); window.removeEventListener('resize', onScroll); api.current?.dispose(); api.current = null; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sarImage, failed]);

  const jumpTo = (i) => {
    const el = section.current; if (!el) return;
    const total = el.offsetHeight - window.innerHeight; const starts = [0.02, 0.2, 0.42, 0.6, 0.73, 0.95];
    window.scrollTo({ top: el.offsetTop + starts[i] * total, behavior: 'smooth' });
  };

  if (failed) return <StoryStatic />;

  return (
    <section ref={section} className="ag-story" aria-label="How AGRI-GRID works">
      <div className="ag-story-sticky">
        <div ref={canvas} className="ag-story-canvas" />
        <div className="ag-story-card" aria-live="polite">
          <div className="ag-story-kicker">{STORY[chapter].kicker}</div>
          <h3>{STORY[chapter].title}</h3>
          <p>{STORY[chapter].body}</p>
          <span className="ag-story-tag">{STORY[chapter].tag}</span>
        </div>
        <nav className="ag-story-dots" aria-label="Story chapters">
          {STORY.map((s, i) => <button key={s.kicker} type="button" aria-current={i === chapter} onClick={() => jumpTo(i)} title={s.kicker}><span>{s.kicker.split('· ')[1]}</span></button>)}
        </nav>
        <div className="ag-story-hint">Scroll to follow the data</div>
      </div>
    </section>
  );
}
