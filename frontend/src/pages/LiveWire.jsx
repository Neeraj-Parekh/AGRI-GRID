import { useEffect, useState } from 'react';
import { Radio, Link2, ShieldAlert, Cpu, Waves, FlaskConical } from 'lucide-react';
import { useMode } from '../context/ModeContext.jsx';

const fmtTime = (ts) => {
  if(!ts) return '—';
  const d = new Date(ts);
  return isNaN(d) ? String(ts).slice(11,19) : d.toLocaleTimeString('en-GB',{hour12:false});
};

const API = () => import.meta.env.VITE_AGRI_API || 'http://localhost:8001';
const statusBadge = (s) => s==='measured-live' ? 'b-active' : s==='live' ? 'b-active' : 'b-demo';

// Every figure on this page is read from the API and names the packet it came
// from. Nothing is a pre-written verdict: with no packets the page stays empty.
export default function LiveWire(){
  const { mode, setMode, wire, wireError } = useMode();
  const [intel, setIntel] = useState(null);

  const stream = wire?.stream, links = wire?.links, ev = wire?.evidence;
  const packets = stream?.packets || [];
  const live = mode === 'live' && !!wire?.health;
  const agg = links?.aggregate;

  useEffect(()=>{
    const t = packets[0];
    if(!live || !t){ setIntel(null); return; }
    let stop = false;
    const url = `${API()}/agri/intel?fieldId=${t.fieldId}&nodeId=${t.nodeId}`;
    fetch(url, { signal: AbortSignal.timeout(3500) })
      .then(r=> r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`)))
      .then(d=>{ if(!stop) setIntel(d); })
      .catch(()=>{ if(!stop) setIntel(null); });
    return ()=>{ stop = true; };
  },[live, packets[0]?.fieldId, packets[0]?.nodeId, packets[0]?.seq]);

  return (<>
    <h1 className="page-title">Live Wire</h1>
    <p className="page-sub">Node → gateway → API, packet by packet · every number names its
      <code className="inline"> seq</code> {live ? <span className="badge b-active">LIVE PACKETS</span> : <span className="badge b-demo">NO STREAM</span>}</p>

    {!live && (
      <div className="demo-banner">
        <FlaskConical size={18}/> <b>Not receiving packets.</b> Start the API with
        <code className="inline"> uvicorn agri_api:app --port 8001 </code> then press “Go live”.
        Panels below stay empty on purpose rather than filling themselves with sample values.
      </div>
    )}

    <div className="grid-kpi">
      <Kpi ic={<Cpu size={20}/>} bg="#E8F6EC" label="Packets stored" v={wire?.health?.packetsStored ?? 0}
        s="in-memory store, resets on restart"/>
      <Kpi ic={<Radio size={20}/>} bg="#E8F1FA" label="Nodes reporting" v={agg?.nodesWithPackets ?? 0}
        s={`${packets.length} newest packets shown`}/>
      <Kpi ic={<Link2 size={20}/>} bg="#FFF3D6" label="Mean packet loss"
        v={agg?.meanPacketLossPct != null ? `${agg.meanPacketLossPct}%` : '—'} s="measured from seq gaps"/>
      <Kpi ic={<Waves size={20}/>} bg="#EDEFFC" label="Retries / replays"
        v={`${agg?.retriedTotal ?? 0} / ${agg?.forwardedTotal ?? 0}`} s="node re-sends + store-and-forward"/>
    </div>

    {live && wireError && <div className="demo-banner"><ShieldAlert size={18}/> Wire poll failed: {wireError}</div>}

    <div className="layout-2">
      <div className="card">
        <h3>Packet stream <span className="muted-inline">newest first</span></h3>
        {!packets.length ? <p className="page-sub">No packets received yet.</p> : (
          <table className="tbl wire-table">
            <thead><tr><th>rx time</th><th>node</th><th>zone</th><th>seq</th><th>water</th>
              <th>moist</th><th>batt</th><th>RSSI</th><th>SNR</th><th>try</th><th>crc</th></tr></thead>
            <tbody>{packets.map((p,i)=>(
              <tr key={`${p.nodeId}-${p.seq}-${i}`} className={p.forwarded?'fwd':''}>
                <td>{fmtTime(p.rxTs)}</td><td><b>{p.nodeId}</b></td><td>{p.zone||'—'}</td>
                <td>{p.seq ?? '—'}</td><td>{p.water} cm</td><td>{p.moisture ?? '—'}</td>
                <td>{p.batt != null ? `${p.batt}%` : '—'}</td><td>{p.rssi ?? '—'}</td>
                <td>{p.snr ?? '—'}</td>
                <td>{p.retries ? <span className="badge b-watch">{p.retries}×</span> : '0'}</td>
                <td className="mono">{p.crc || '—'}{p.forwarded && <span className="badge b-proto">replay</span>}</td>
              </tr>))}</tbody>
          </table>
        )}
        {stream?.rejected?.length > 0 && (
          <p className="page-sub">Refused packets: {stream.rejected.length} — {stream.rejected.map(r=>r.reason).join(', ')}</p>
        )}
      </div>

      <div className="card">
        <h3>Link health</h3>
        {!links?.links?.length ? <p className="page-sub">No links yet.</p> : links.links.map(l=>(
          <div className="wire-link" key={l.nodeId}>
            <div className="wire-link-top">
              <b>{l.nodeId}</b>
              <span className={`badge ${statusBadge(l.linkState)}`}>{l.linkState}</span>
              {l.stale && l.packets>0 && <span className="page-sub">stale {l.ageSeconds}s</span>}
            </div>
            <div className="wire-link-grid">
              <span>seq {l.seqRange ? `${l.seqRange[0]}→${l.seqRange[1]}` : '—'}</span>
              <span>loss {l.packetLossPct}%</span>
              <span>RSSI {l.lastRssi ?? '—'}</span>
              <span>SNR {l.lastSnr ?? '—'}</span>
            </div>
          </div>
        ))}
        <h3 style={{marginTop:18}}>Computed from the last two packets</h3>
        {!intel ? <p className="page-sub">Needs 2+ packets separated by a real time gap.</p> : (<>
          <div className="wire-verdict">
            <div><span className="page-sub">DETECT</span><div className="wire-strong">{intel.detect.verdict}</div>
              {intel.detect.rateCmPerHour != null
                ? <span className="page-sub">{intel.detect.rateCmPerHour} cm/h vs demo ref {intel.detect.referenceCmPerHour} ({intel.detect.ratioToReference}×)</span>
                : <span className="page-sub">{intel.detect.note}</span>}</div>
            <div><span className="page-sub">INFER</span><div className="wire-strong">{intel.infer.verdict}</div>
              <span className="page-sub">{intel.infer.deviationCm != null ? `${intel.infer.deviationCm} cm vs ${intel.infer.peers} peers` : '—'}</span></div>
          </div>
          {intel.detect.from && <p className="page-sub">From seq {intel.detect.from.seq} → {intel.detect.to.seq} over {intel.detect.windowMinutes} min. {intel.detect.thresholds}</p>}
        </>)}
      </div>
    </div>

    <div className="evi-grid">
      <div className="evi">
        <span className="badge b-sim">GROUND = REAL PACKETS</span>
        <div className="evi-list">
          {(ev?.records || []).map(r=>(
            <div className="evi-item" key={r.id}>
              <b>{r.nodeId}</b> · {r.zone} · seq {r.seq}
              <div className="page-sub">{r.ground}</div>
              <div className="page-sub">detect: {r.detect} · infer: {r.infer}</div>
              <div className="page-sub">{r.review} · {r.groundSource}</div>
            </div>
          ))}
          {!ev?.records?.length && <p className="page-sub">No evidence records yet.</p>}
        </div>
      </div>
      <div className="evi">
        <span className="badge b-sim">SPACE = SIMULATED</span>
        <div className="evi-list">
          {(ev?.records || []).map(r=><div className="evi-item" key={r.id}><div className="page-sub">{r.space}</div></div>)}
          {!ev?.records?.length && <p className="page-sub">No records.</p>}
        </div>
      </div>
      <div className="evi">
        <span className="badge b-sim">CONTEXT = SIMULATED</span>
        <div className="evi-list">
          {(ev?.records || []).map(r=>(
            <div className="evi-item" key={r.id}>
              <div className="page-sub">{r.context}</div>
              <div className="page-sub">
                consistency: {r.consistency} · conf {r.confidence}%
                <span className="page-sub"> (cap {ev.confidenceCap}% while SAR/weather are simulated)</span>
              </div>
              <div className="page-sub">lineage: {r.lineage.join(' · ')}</div>
            </div>
          ))}
          {!ev?.records?.length && <p className="page-sub">No records.</p>}
        </div>
      </div>
    </div>

    <div className="card">
      <h3>Validation matrix</h3>
      <p className="page-sub">A row reads <span className="badge b-active">measured-live</span> only when this API has
        actually received the data behind it. Everything else stays <span className="badge b-demo">requires-test</span>.</p>
      <table className="tbl">
        <thead><tr><th>Test</th><th>Status</th><th>Value</th><th>How it is checked</th></tr></thead>
        <tbody>{(wire?.validation?.rows || []).map(r=>(
          <tr key={r.test}><td>{r.test}</td>
            <td><span className={`badge ${statusBadge(r.status)}`}>{r.status}</span></td>
            <td>{r.value || '—'}</td><td className="page-sub">{r.how}</td></tr>
        ))}</tbody>
      </table>
      <div style={{marginTop:16}}>
        <button className="btn" onClick={()=>setMode(mode==='live'?'demo':'live')}>
          {mode==='live' ? 'Switch to demo mode' : 'Go live'}
        </button>
      </div>
    </div>
  </>);
}

function Kpi({ ic, bg, label, v, s }){
  return (
    <div className="card"><div className="kpi">
      <div className="kpi-ic" style={{background:bg}}>{ic}</div>
      <div><b>{v}</b><small>{label}</small><span className="ctx">{s}</span></div>
    </div></div>
  );
}
