import { BrowserRouter, Routes, Route, useParams } from 'react-router-dom';
import Layout from './components/Layout.jsx';
import { ModeProvider } from './context/ModeContext.jsx';
import { lazy, Suspense } from 'react';
import Overview from './pages/Overview.jsx';
import Fields from './pages/Fields.jsx';
import FieldDetail from './pages/FieldDetail.jsx';
import Intelligence from './pages/Intelligence.jsx';
import Evidence, { EvidenceDetail } from './pages/Evidence.jsx';
import Hardware from './pages/Hardware.jsx';
import LiveWire from './pages/LiveWire.jsx';
import Reports, { Settings } from './pages/Reports.jsx';

// ── BUNDLE GATE (PROMPT-3D-INSTRUMENT.md section 0 item 3) ────────────────────
// three + @react-three/fiber + drei + Rapier are ~1 MB of source and must NOT
// enter the entry chunk that every visitor downloads. This dynamic import is the
// ONLY path to them: the route below is the first thing in the app that touches
// any of them, so Rollup splits them into their own chunk and the main bundle
// does not grow. Do not convert this to a static import, and do not add a
// three-importing component to any eagerly-loaded page.
const Instrument3D = lazy(() => import('./pages/Instrument3D.jsx'));

function EvWrap(){ const { id } = useParams(); return <EvidenceDetail id={id}/>; }

// Themed to the existing CSS: dark forest gradient, matching .i3d-fallback in
// theme.css. Never a bare spinner, never a white flash.
function InstrumentFallback(){
  return (<div className="i3d-fallback" role="status" aria-live="polite" style={{maxWidth:560}}>
    <b>Loading the 3D instrument…</b>
    <small>The three.js scene is a separate chunk, so it costs the rest of the site nothing.
      The engineering readout arrives with it.</small>
    <div className="bar"><div/></div>
  </div>);
}
export default function App(){
  return (<ModeProvider><BrowserRouter basename={import.meta.env.BASE_URL}><Layout><Routes>
    <Route path="/" element={<Overview/>}/>
    <Route path="/fields" element={<Fields/>}/>
    <Route path="/fields/:id" element={<FieldDetail/>}/>
    <Route path="/intelligence" element={<Intelligence/>}/>
    <Route path="/evidence" element={<Evidence/>}/>
    <Route path="/evidence/:id" element={<EvWrap/>}/>
    <Route path="/hardware" element={<Hardware/>}/>
    {/* the Suspense boundary is INSIDE Instrument3D.jsx, around the canvas only,
        so the page chrome and the engineering readout appear with the main
        bundle while the scene chunk is still downloading. */}
    <Route path="/instrument" element={<Suspense fallback={<InstrumentFallback/>}><Instrument3D/></Suspense>}/>
    <Route path="/live" element={<LiveWire/>}/>
    <Route path="/reports" element={<Reports/>}/>
    <Route path="/settings" element={<Settings/>}/>
  </Routes></Layout></BrowserRouter></ModeProvider>);
}
