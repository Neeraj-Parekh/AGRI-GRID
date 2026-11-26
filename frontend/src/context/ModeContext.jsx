import { createContext, useContext, useEffect, useRef, useState } from 'react';
import { FIELDS, NODES } from '../data/demo.js';

const Ctx = createContext(null);
const API = () => import.meta.env.VITE_AGRI_API || 'http://localhost:8001';
const POLL_MS = 5000;

async function get(path, ms=3500){
  const r = await fetch(`${API()}${path}`, { signal: AbortSignal.timeout(ms) });
  if(!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}

export function ModeProvider({ children }){
  const [mode, setMode] = useState('demo'); // demo | live
  const [liveStatus, setLiveStatus] = useState('idle'); // idle|checking|connected|fallback
  const [liveData, setLiveData] = useState(null); // { fields, nodes, updatedAt }
  const [wire, setWire] = useState(null); // Round 2: packet stream + link health + evidence
  const [wireError, setWireError] = useState(null);
  const timer = useRef(null);

  // Field/node projections. Connectivity is decided by THIS succeeding, not by
  // whether the packet-poller below managed to refresh.
  useEffect(()=>{
    if(mode!=='live'){ setWireError(null); return; }
    setLiveStatus('checking');
    let cancelled = false;
    (async ()=>{
      try{
        const [f, n] = await Promise.all([get('/agri/fields'), get('/agri/nodes').catch(()=>null)]);
        if(cancelled) return;
        setLiveData({ fields:f.fields||f, nodes:n?.nodes||null, updatedAt:new Date().toISOString() });
        setLiveStatus('connected');
      }catch{ if(!cancelled) setLiveStatus('fallback'); }
    })();
    return ()=>{ cancelled = true; };
  },[mode]);

  // Round 2 wire telemetry: identified packets, link health, computed evidence.
  useEffect(()=>{
    if(mode!=='live'){ setWire(null); return; }
    let stop = false;
    const pull = async ()=>{
      try{
        const [stream, links, evidence, validation, health] = await Promise.all([
          get('/agri/stream?limit=40').catch(()=>null),
          get('/agri/links').catch(()=>null),
          get('/agri/evidence').catch(()=>null),
          get('/agri/validation').catch(()=>null),
          get('/agri/health').catch(()=>null),
        ]);
        if(stop) return;
        setWire({ stream, links, evidence, validation, health, at:new Date().toISOString() });
        setWireError(null);
      }catch(e){
        if(!stop) setWireError(e.message);
      }
    };
    pull();
    timer.current = setInterval(pull, POLL_MS);
    return ()=>{ stop = true; clearInterval(timer.current); };
  },[mode]);

  return <Ctx.Provider value={{ mode, setMode, liveStatus, liveData, wire, wireError }}>{children}</Ctx.Provider>;
}
export const useMode = ()=> useContext(Ctx);

// Single source of truth for pages: live API data when actually connected, else demo data.
// Returns { fields, nodes, isLive } — isLive is true ONLY when showing backend values.
export function useLiveData(){
  const { mode, liveStatus, liveData } = useContext(Ctx);
  const connected = mode==='live' && liveStatus==='connected' && liveData?.fields?.length;
  return {
    fields: connected ? liveData.fields : FIELDS,
    nodes: connected && liveData.nodes?.length ? liveData.nodes : NODES,
    isLive: !!connected,
  };
}
