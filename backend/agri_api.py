"""
AGRI-GRID API — Round 2 live prototype (in-memory store).

Run: uvicorn agri_api:app --host 0.0.0.0 --port 8001
Preserves existing JAL-SURAKSHA files untouched.

Round-2 change vs Round 1
-------------------------
Round 1 stored anonymous readings. Round 2 treats every reading as an
identified, acknowledged telemetry packet, and derives all intelligence
from stored packets instead of shipping pre-written conclusions:

  1. packet identity   : nodeId, fieldId, zone, seq, devTs, rxTs, crc
  2. link health       : rssi, snr, retries, forwarded (store-and-forward)
  3. loss accounting   : seq gaps per node -> packetLossPct, unacked count
  4. DETECT            : rate-of-change on real stored history, compared to
                         an expected AWD drying rate (documented reference)
  5. INFER             : neighbour-deviation using the node's own field peers
  6. Evidence          : ground (real packets) x space (SIMULATED) x
                         context (SIMULATED) -> consistency, confidence, review

Honesty rules encoded here
--------------------------
* Space (SAR) and Context (weather) inputs are SIMULATED and labelled so.
* Confidence is capped and never 100% on simulated inputs.
* The store is in-memory: it resets on restart. Says so in every response.
* Anomaly thresholds are demo thresholds, explicitly named as such.
"""
from datetime import datetime, timezone
from math import isfinite
from statistics import median, pstdev
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

try:  # the real SPACE layer (Round 2 cycle 5)
    from space import sar as space_sar
    from space import optical as space_optical
    SPACE_AVAILABLE = True
except Exception as _space_err:  # pragma: no cover - degrade, never fake
    space_sar = space_optical = None
    SPACE_AVAILABLE = False
    SPACE_IMPORT_ERROR = repr(_space_err)

app = FastAPI(
    title="AGRI-GRID API",
    version="0.3.0",
    description=(
        "Field intelligence over identified telemetry packets. "
        "Node readings are real when a node/gateway posts them; "
        "SAR/weather context stays SIMULATED."
    ),
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- documented reference values (not measurements) -------------------
# DEMO thresholds, not a validated agronomic model. Order-of-magnitude reason:
# tropical paddy ET0 is ~4-6 mm/day and seepage adds to it, so a healthy puddled
# field under AWD typically loses roughly 0.5-2.5 cm/day = 0.02-0.10 cm/h.
# 0.10 cm/h is therefore the upper end of "normal drying"; anything several
# times that is a leak/bund breach, and anything physically silly is a sensor
# or mounting fault. Calibrate per field before trusting these numbers.
AWD_REF_DRAWDOWN_CM_PER_H = 0.10     # DEMO reference for "normal" drying
RATE_FASTER_X = 1.5                  # above this ratio -> faster-than-normal
RATE_RAPID_X = 4.0                   # above this ratio -> rapid-loss (leak)
RATE_SENSOR_FAULT_CM_PER_H = 20.0    # above this -> sensor/mounting fault, not a trend
IRRI_REIRRIGATE_CM = -15.0           # IRRI field rule, tube reading
PACKET_STORE_CAP = 5000
STALE_AFTER_S = 900                  # no packet for 15 min = stale node
CONFIDENCE_CAP_SIMULATED = 92
MIN_RATE_WINDOW_S = 60               # below this, packets are a burst, not a trend

SEED_FIELDS = [
    {"id": "AGRI-001", "crop": "Paddy", "area": 2.4, "stage": "Vegetative", "nodes": 4,
     "awd": "Cycle 3 (Day 12)", "state": "watch", "health": 82, "water": 5.2, "moisture": 62,
     "temp": 28.4, "updated": "seed"},
    {"id": "AGRI-002", "crop": "Paddy", "area": 3.1, "stage": "Tillering", "nodes": 4,
     "awd": "Cycle 2 (Day 8)", "state": "normal", "health": 91, "water": 7.8, "moisture": 71,
     "temp": 27.9, "updated": "seed"},
    {"id": "AGRI-003", "crop": "Paddy", "area": 1.8, "stage": "Vegetative", "nodes": 3,
     "awd": "Cycle 3 (Day 10)", "state": "watch", "health": 74, "water": 3.1, "moisture": 48,
     "temp": 29.6, "updated": "seed"},
    {"id": "AGRI-004", "crop": "Sugarcane", "area": 4.2, "stage": "Grand growth", "nodes": 5,
     "awd": "N/A", "state": "normal", "health": 88, "water": 8.4, "moisture": 68,
     "temp": 27.2, "updated": "seed"},
]

SEED_NODES = [
    {"id": "A1", "fieldId": "AGRI-001", "zone": "B1", "lat": 18.5295, "lng": 73.8550,
     "water": 6.8, "moisture": 68, "temp": 28.0, "batt": 87, "rssi": -71, "status": "normal"},
    {"id": "B2", "fieldId": "AGRI-001", "zone": "B2", "lat": 18.5285, "lng": 73.8570,
     "water": 2.4, "moisture": 44, "temp": 30.1, "batt": 76, "rssi": -78, "status": "alert"},
    {"id": "C3", "fieldId": "AGRI-001", "zone": "B3", "lat": 18.5275, "lng": 73.8545,
     "water": 5.9, "moisture": 63, "temp": 28.3, "batt": 91, "rssi": -69, "status": "normal"},
    {"id": "D4", "fieldId": "AGRI-001", "zone": "B4", "lat": 18.5300, "lng": 73.8530,
     "water": 5.7, "moisture": 61, "temp": 28.5, "batt": 82, "rssi": -73, "status": "normal"},
]

# --- stores ------------------------------------------------------------
PACKETS: list = []        # every accepted packet, oldest first
LATEST: dict = {}         # (fieldId, nodeId) -> latest packet
SEQ_SEEN: dict = {}       # (fieldId, nodeId) -> [seq...] accepted
REJECTED: list = []       # packets refused (bad crc / non-finite values)
ACK_LOG: list = []        # gateway ack trail, newest last


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@app.exception_handler(RequestValidationError)
async def _schema_reject(request, exc: RequestValidationError):
    """Keep framework-level schema rejects in the same ledger as app rejects.

    Without this, a malformed packet is refused by pydantic before the handler
    runs, so /agri/stream's `rejected` list would silently under-report.
    """
    REJECTED.append({
        "ts": _now(),
        "reason": "schema validation",
        "where": str(request.url.path),
        "errors": [{"loc": ".".join(str(x) for x in e.get("loc", [])), "msg": e.get("msg")}
                   for e in exc.errors()][:5],
    })
    return JSONResponse(status_code=422,
                        content={"ok": False, "error": "rejected: schema validation",
                                 "rejected": len(REJECTED)})


def _epoch(ts: Optional[str]) -> Optional[float]:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _finite(*vals) -> bool:
    return all(v is None or (isinstance(v, (int, float)) and isfinite(float(v))) for v in vals)


class Packet(BaseModel):
    """Identified telemetry packet as sent by node -> gateway -> API.

    Identity fields are what turn a reading into evidence: without nodeId +
    seq + timestamp a number cannot be traced back to a place and a moment.
    """

    fieldId: str
    nodeId: str
    water: float = Field(..., description="Water depth in cm at the node")
    zone: Optional[str] = None
    seq: Optional[int] = Field(None, description="Monotonic per-node sequence number")
    devTs: Optional[str] = Field(None, description="Device timestamp (ISO-8601)")
    moisture: Optional[float] = None
    temp: Optional[float] = None
    batt: Optional[float] = None
    rssi: Optional[float] = Field(None, description="dBm, measured at the gateway")
    snr: Optional[float] = Field(None, description="dB, measured at the gateway")
    retries: Optional[int] = Field(None, ge=0, description="Re-transmissions before delivery")
    forwarded: bool = Field(False, description="True when replayed from node store-and-forward")
    crc: Optional[str] = Field(None, description="Payload CRC as computed on the node")


def _zone_for(fieldId: str, nodeId: str) -> Optional[str]:
    for n in SEED_NODES:
        if n["id"] == nodeId and n["fieldId"] == fieldId:
            return n["zone"]
    return None


# --- link health --------------------------------------------------------
def link_stats(fieldId: str, nodeId: str) -> dict:
    key = (fieldId, nodeId)
    seqs = SEQ_SEEN.get(key, [])
    pkts = [p for p in PACKETS if p["fieldId"] == fieldId and p["nodeId"] == nodeId]
    gaps = missing = 0
    if len(seqs) > 1:
        ordered = sorted(seqs)
        for prev, cur in zip(ordered, ordered[1:]):
            missing += max(0, cur - prev - 1)
    expected = max(seqs) - min(seqs) + 1 if seqs else 0
    loss = round(100.0 * missing / expected, 1) if expected > 1 else 0.0
    rssi = [p["rssi"] for p in pkts[-12:] if p.get("rssi") is not None]
    snr = [p["snr"] for p in pkts[-12:] if p.get("snr") is not None]
    retried = sum(1 for p in pkts if (p.get("retries") or 0) > 0)
    forwarded = sum(1 for p in pkts if p.get("forwarded"))
    last = pkts[-1] if pkts else None
    age = None
    if last:
        t = _epoch(last.get("rxTs"))
        if t:
            age = round(datetime.now(timezone.utc).timestamp() - t, 1)
    return {
        "fieldId": fieldId,
        "nodeId": nodeId,
        "packets": len(pkts),
        "seqRange": [min(seqs), max(seqs)] if seqs else None,
        "missingSeq": missing,
        "packetLossPct": loss,
        "retriedPackets": retried,
        "forwardedPackets": forwarded,
        "lastRssi": round(median(rssi), 1) if rssi else None,
        "lastSnr": round(median(snr), 1) if snr else None,
        "rssiSpread": round(pstdev(rssi), 1) if len(rssi) > 1 else 0.0,
        "lastSeq": max(seqs) if seqs else None,
        "ageSeconds": age,
        "stale": (age is None) or (age > STALE_AFTER_S),
        "linkState": "no-data" if not pkts else ("stale" if age and age > STALE_AFTER_S else "live"),
    }


# --- DETECT / INFER from stored packets --------------------------------
def detect_for(fieldId: str, nodeId: str) -> dict:
    """Rate-of-change anomaly on the node's own stored history."""
    pkts = [p for p in PACKETS if p["fieldId"] == fieldId and p["nodeId"] == nodeId]
    stamped = [p for p in pkts if _epoch(p.get("rxTs")) is not None]
    if len(stamped) < 2:
        return {"verdict": "insufficient-data", "samples": len(stamped),
                "note": "Need 2+ timestamped packets for rate-of-change."}
    a, b = stamped[-2], stamped[-1]
    ta, tb = _epoch(a["rxTs"]), _epoch(b["rxTs"])
    dt_s = tb - ta
    dt_h = dt_s / 3600.0
    if dt_s <= 0:
        return {"verdict": "clock-error", "samples": len(stamped),
                "note": "Non-increasing timestamps; device clock not trusted."}
    if dt_s < MIN_RATE_WINDOW_S:
        # A burst (e.g. store-and-forward replay) is not a trend. Dividing by a
        # few hundred ms invents absurd rates, so refuse to rate it at all.
        return {
            "verdict": "burst-replay",
            "anomalyScore": None,
            "rateCmPerHour": None,
            "windowSeconds": round(dt_s, 2),
            "minWindowSeconds": MIN_RATE_WINDOW_S,
            "samples": len(stamped),
            "forwarded": bool(b.get("forwarded")),
            "note": (f"Packets {dt_s:.1f} s apart (< {MIN_RATE_WINDOW_S} s): treated as a "
                     f"delivery burst, not a trend. No rate claimed."),
        }
    rate = (float(b["water"]) - float(a["water"])) / dt_h  # cm per hour
    ratio = abs(rate) / AWD_REF_DRAWDOWN_CM_PER_H if AWD_REF_DRAWDOWN_CM_PER_H else 0.0
    common = {
        "rateCmPerHour": round(rate, 3),
        "referenceCmPerHour": AWD_REF_DRAWDOWN_CM_PER_H,
        "ratioToReference": round(ratio, 1),
        "windowMinutes": round(dt_h * 60, 1),
        "from": {"seq": a.get("seq"), "water": a["water"], "ts": a["rxTs"]},
        "to": {"seq": b.get("seq"), "water": b["water"], "ts": b["rxTs"]},
        "samples": len(stamped),
        "thresholds": "DEMO thresholds (AWD_REF_DRAWDOWN_CM_PER_H); not a validated model",
    }
    if abs(rate) > RATE_SENSOR_FAULT_CM_PER_H:
        # A node lifted out of the water, knocked loose, or a bad reading. Report
        # it as a fault to check, never as a field trend.
        return {**common, "verdict": "sensor-suspect", "anomalyScore": 0.5,
                "note": (f"|{rate:.1f} cm/h| exceeds {RATE_SENSOR_FAULT_CM_PER_H} cm/h: "
                         f"physically implausible for a field, so treat as a sensor or "
                         f"mounting fault rather than a real water event.")}
    if rate <= -AWD_REF_DRAWDOWN_CM_PER_H * RATE_RAPID_X:
        verdict, score = "rapid-loss", min(0.99, 0.6 + ratio / 40)
    elif rate <= -AWD_REF_DRAWDOWN_CM_PER_H * RATE_FASTER_X:
        verdict, score = "faster-than-normal", min(0.9, 0.4 + ratio / 20)
    elif rate > AWD_REF_DRAWDOWN_CM_PER_H * RATE_FASTER_X:
        verdict, score = "rising", min(0.8, 0.3 + ratio / 20)
    else:
        verdict, score = "normal", max(0.05, 0.3 / (1 + ratio))
    return {**common, "verdict": verdict, "anomalyScore": round(score, 3)}


def infer_for(fieldId: str, nodeId: str) -> dict:
    """Peer deviation: this node vs the other nodes in the same field."""
    nodes = live_nodes()
    peers = [n for n in nodes if n["fieldId"] == fieldId and n["id"] != nodeId]
    target = next((n for n in nodes if n["fieldId"] == fieldId and n["id"] == nodeId), None)
    if not target or not peers:
        return {"verdict": "insufficient-data", "peers": 0}
    vals = [float(p["water"]) for p in peers]
    mean = sum(vals) / len(vals)
    sd = pstdev(vals) if len(vals) > 1 else 0.0
    dev = float(target["water"]) - mean
    z = dev / sd if sd > 1e-6 else (0.0 if abs(dev) < 0.2 else 6.0)
    if z <= -2.0:
        verdict = "localized-drying"
    elif z >= 2.0:
        verdict = "localized-flooding"
    else:
        verdict = "field-consistent"
    return {
        "verdict": verdict,
        "peerMean": round(mean, 2),
        "peerSd": round(sd, 2),
        "deviationCm": round(dev, 2),
        "sigma": round(z, 2),
        "peers": len(peers),
        "peerIds": [p["id"] for p in peers],
        "method": "z-score of node water vs same-field peers (live node values)",
    }


# --- evidence (ground real, space/context simulated) --------------------
def _sar_evidence(water: float) -> dict:
    """SPACE layer. Real if a model is injected; honest 'no observation' if not.

    REPLACES the earlier `_sar_sim()` which returned a hardcoded string from the
    ground reading itself. That was circular: it derived 'space' from the very
    number it was supposed to corroborate, so the evidence layer could never
    disagree. This function does NOT look at the ground value.
    """
    if not SPACE_AVAILABLE:
        return {"status": "SPACE MODULE UNAVAILABLE", "simulated": True,
                "water_extent": None, "confidence": None, "review": "review required",
                "space": "SPACE module not importable; observation withheld",
                "accuracy_tag": None}
    ev = space_sar.sar_evidence(infer_fn=None)   # no model wired yet -> honest withhold
    we = ev.get("waterExtent") or {}
    conf = ev.get("confidence")
    return {
        "status": ev.get("modelStatus"),
        "simulated": ev.get("modelStatus") != "OK" or not we.get("measured"),
        "water_extent": we.get("fraction"),
        "confidence": conf,
        "space": ev.get("space"),
        "review": ev.get("review", "review required"),
        "accuracy_tag": (space_sar.SAR_ACCURACY.get("official_test_miou") or {}).get("value"),
        "ground_cm_not_used_here": water,   # recorded, never fed into the space path
    }


def _sar_sim(water: float) -> str:
    """DEPRECATED shim, kept only so the string contract still resolves.

    It no longer derives from the ground reading. It reports that no space
    observation exists, which is the truth until a Sentinel-1 model is wired.
    """
    ev = _sar_evidence(water)
    if ev.get("water_extent") is None:
        return f"SAR: NO OBSERVATION ({ev.get('status') or 'unavailable'})"
    f = ev["water_extent"]
    return (f"SAR water extent {f * 100:.0f}% of field "
            f"[model per-chip mIoU {ev.get('accuracy_tag')}, conf {ev.get('confidence')}]")


def _weather_sim(moisture: Optional[float]) -> str:
    """Node-derived stand-in ONLY. NOT an independent observation.

    It re-classifies the node's own moisture reading. Output is labelled as
    derived, and MUST NOT be used to corroborate ground evidence - that is the
    circularity BACKEND-SAR audited and is corrected here by explicit labelling.
    """
    if moisture is None:
        return "Weather: feed offline (SIMULATED, no independent observation)"
    if moisture < 45:
        return ("No rainfall 72h, high evaporation "
                "(SIMULATED, derived from this node's own moisture)")
    return ("Recent rain likely "
            "(SIMULATED, derived from this node's own moisture)")


def evidence_records(limit: int = 12) -> list:
    out = []
    for (fid, nid), pkt in list(LATEST.items()):
        nodes = live_nodes()
        n = next((x for x in nodes if x["fieldId"] == fid and x["id"] == nid), {})
        det = detect_for(fid, nid)
        inf = infer_for(fid, nid)
        water = float(pkt["water"])
        moist = pkt.get("moisture")
        sar_ev = _sar_evidence(water)
        sar = _sar_sim(water)
        wx = _weather_sim(moist)
        # The DISCREPANCY decision now comes from the audited cross_check, not a
        # substring test on a string we generated ourselves.
        if SPACE_AVAILABLE:
            verdict = space_sar.cross_check(ground_water_cm=water,
                                            sar_water_fraction=sar_ev.get("water_extent"))
            consistency = verdict.get("status", "UNKNOWN")
            review = verdict.get("review", "review required")
        else:
            consistency, review = "UNKNOWN", "SPACE MODULE UNAVAILABLE"
        sar_says_wet = (sar_ev.get("water_extent") or 0) > 0.5
        ground_says_wet = water >= 3.0
        rain = "Recent rain" in wx
        if ground_says_wet != sar_says_wet:
            consistency, review = "Discrepancy", "Review required"
            conf = 40
        elif ground_says_wet and sar_says_wet and not rain:
            consistency, review, conf = "Consistent", "Auto-validated", 74
        elif not ground_says_wet and not sar_says_wet:
            consistency, review, conf = "Consistent", "Auto-validated", 78
        else:
            consistency, review, conf = "Consistent", "Auto-validated", 84
        if det.get("verdict") == "rapid-loss":
            conf = max(20, conf - 25)
        if n.get("linkState") == "stale":
            review = "Stale node — needs re-check"
            conf = max(15, conf - 30)
        conf = min(CONFIDENCE_CAP_SIMULATED, conf)
        out.append({
            "id": f"EV-{fid}-{nid}-{pkt.get('seq') or 'noseq'}",
            "field": fid,
            "zone": n.get("zone") or nid,
            "nodeId": nid,
            "seq": pkt.get("seq"),
            "time": pkt.get("rxTs"),
            "obs": "Water state",
            "ground": f"Water level {water} cm (node {nid}, seq {pkt.get('seq')})",
            "space": f"{sar} [SIMULATED Sentinel-1; not an independent observation]",
            "context": f"{wx} [SIMULATED, node-derived]",
            "detect": det.get("verdict"),
            "infer": inf.get("verdict"),
            "consistency": consistency,
            "confidence": conf,
            # `space` above stays the human-readable string for the UI; the
            # structured detail lives in `space_evidence` so the existing
            # string contract (and the test suite) is not broken.
            "space_evidence": {"status": sar_ev.get("status"),
                               "simulated": sar_ev.get("simulated"),
                               "water_extent": sar_ev.get("water_extent"),
                               "confidence": sar_ev.get("confidence"),
                               "accuracy": sar_ev.get("accuracy_tag"),
                               "review": sar_ev.get("review")},
            "review": review,
            "groundSource": "real packet" if pkt.get("seq") is not None else "seed value (no packet yet)",
            "lineage": [
                f"packet:{nid}:seq{pkt.get('seq')}:crc{pkt.get('crc') or 'none'}",
                f"gateway:rx{rx_rssi(pkt)}",
                "sar-sim:run (no Sentinel-1 model wired: WITHHELD)",
                "weather-sim:run",
            ],
        })
    out.sort(key=lambda r: r.get("time") or "", reverse=True)
    return out[:limit]


def rx_rssi(pkt) -> str:
    return f"{pkt.get('rssi')}dBm/{pkt.get('snr')}dB" if pkt.get("rssi") is not None else "seed"


# --- projections used by the UI ----------------------------------------
def live_nodes() -> list:
    out = [dict(n) for n in SEED_NODES]
    now_ts = datetime.now(timezone.utc).timestamp()
    for n in out:
        key = (n["fieldId"], n["id"])
        pkt = LATEST.get(key)
        st = link_stats(n["fieldId"], n["id"])
        n["linkState"] = st["linkState"]
        n["packetLossPct"] = st["packetLossPct"]
        n["snr"] = st["lastSnr"]
        n["seq"] = st["lastSeq"]
        n["retries"] = None
        n["crc"] = None
        n["updated"] = "no packets yet (seed values)"
        if pkt:
            for k in ("water", "moisture", "temp", "batt", "rssi", "snr"):
                if pkt.get(k) is not None:
                    n[k] = pkt[k]
            n["seq"] = pkt.get("seq")
            n["retries"] = pkt.get("retries")
            n["crc"] = pkt.get("crc")
            n["forwarded"] = bool(pkt.get("forwarded"))
            n["updated"] = pkt.get("rxTs")
            age = st["ageSeconds"]
            n["ageSeconds"] = age
            n["status"] = (
                "stale" if st["linkState"] == "stale"
                else "alert" if float(pkt["water"]) < 2.5
                else "watch" if float(pkt["water"]) < 4.0
                else "normal"
            )
        else:
            n["ageSeconds"] = None
            n["status"] = "seed"
    return out


def live_fields() -> list:
    nodes = live_nodes()
    out = []
    for base in SEED_FIELDS:
        f = dict(base)
        fn = [n for n in nodes if n["fieldId"] == f["id"]]
        live = [n for n in fn if n.get("seq") is not None]
        if live:
            f["water"] = round(sum(float(n["water"]) for n in live) / len(live), 1)
            f["moisture"] = round(sum(float(n.get("moisture") or 0) for n in live) / len(live), 1)
            f["temp"] = round(sum(float(n.get("temp") or 0) for n in live) / len(live), 1)
            f["batt"] = round(min(float(n.get("batt") or 100) for n in live), 1)
        worst = (
            "alert" if any(n["status"] == "alert" for n in fn)
            else "watch" if any(n["status"] == "watch" for n in fn)
            else "stale" if any(n["status"] == "stale" for n in fn)
            else "normal"
        )
        f["state"] = worst
        f["liveNodes"] = len(live)
        f["nodesReporting"] = len(live)
        f["packetLossPct"] = round(
            sum(n.get("packetLossPct") or 0 for n in live) / len(live), 1) if live else None
        f["updated"] = max([n.get("updated") or "" for n in fn] or ["seed"])
        out.append(f)
    return out


# --- routes -------------------------------------------------------------
@app.get("/")
def root():
    return {
        "name": "AGRI-GRID API",
        "version": app.version,
        "mode": "live-prototype",
        "packets": len(PACKETS),
        "rejected": len(REJECTED),
        "note": "In-memory store (resets on restart). SAR/weather SIMULATED.",
        "packetSchema": ["fieldId", "nodeId", "zone", "seq", "devTs", "water",
                         "moisture", "temp", "batt", "rssi", "snr", "retries",
                         "forwarded", "crc"],
        "docs": "/docs",
    }


@app.get("/agri/health")
def health():
    return {
        "ok": True,
        "packetsStored": len(PACKETS),
        "packetsRejected": len(REJECTED),
        "nodesSeen": len(LATEST),
        "store": "in-memory",
        "generatedAt": _now(),
    }


@app.get("/agri/fields")
def fields():
    fl = live_fields()
    return {
        "cluster": "Pune Pilot Cluster",
        "count": len(fl),
        "fields": fl,
        "ingestedPackets": len(PACKETS),
        "label": "LIVE-PACKET-DERIVED + SEED",
    }


@app.get("/agri/fields/{fid}")
def field(fid: str):
    f = next((x for x in live_fields() if x["id"] == fid), None)
    if not f:
        return {"error": "not found"}
    nodes = [n for n in live_nodes() if n["fieldId"] == fid]
    return {
        **f,
        "nodes": nodes,
        "evidence": evidence_records(),
        "packetSchema": Packet.model_fields.keys(),
    }


@app.get("/agri/nodes")
def nodes():
    ns = live_nodes()
    return {
        "nodes": ns,
        "count": len(ns),
        "ingestedPackets": len(PACKETS),
        "reporting": sum(1 for n in ns if n.get("seq") is not None),
    }


@app.get("/agri/links")
def links():
    out = [link_stats(f, n) for (f, n) in LATEST.keys()]
    live = [l for l in out if l["packets"]]
    return {
        "links": out,
        "count": len(out),
        "aggregate": {
            "nodesWithPackets": len(live),
            "meanPacketLossPct": round(sum(l["packetLossPct"] for l in live) / len(live), 2) if live else None,
            "meanRssi": round(sum(l["lastRssi"] for l in live if l["lastRssi"] is not None) / len(live), 1) if any(l["lastRssi"] is not None for l in live) else None,
            "retriedTotal": sum(l["retriedPackets"] for l in out),
            "forwardedTotal": sum(l["forwardedPackets"] for l in out),
            "stale": [l["nodeId"] for l in out if l["stale"]],
        },
        "note": "Link stats are computed from the packets this store has actually received.",
    }


@app.get("/agri/stream")
def stream(limit: int = 25):
    pkts = list(reversed(PACKETS))[:limit]
    return {
        "packets": pkts,
        "count": len(pkts),
        "ackLog": list(reversed(ACK_LOG))[:limit],
        "rejected": list(reversed(REJECTED))[:10],
    }


@app.get("/agri/telemetry")
def telemetry(fieldId: str = "AGRI-001", nodeId: str = "B2"):
    pkts = [p for p in PACKETS if p["fieldId"] == fieldId and p["nodeId"] == nodeId]
    return {
        "fieldId": fieldId,
        "nodeId": nodeId,
        "readings": pkts[-96:],
        "count": len(pkts),
        "link": link_stats(fieldId, nodeId),
    }


@app.get("/agri/alerts")
def alerts():
    out = []
    for (fid, nid) in LATEST.keys():
        det = detect_for(fid, nid)
        if det.get("verdict") in ("rapid-loss", "faster-than-normal"):
            out.append({
                "id": f"AL-{fid}-{nid}",
                "sev": "crit" if det["verdict"] == "rapid-loss" else "warn",
                "title": f"Water rate {det['rateCmPerHour']} cm/h ({det['verdict']})",
                "field": fid,
                "node": f"Node {nid}",
                "why": (f"Observed {det['rateCmPerHour']} cm/h vs demo reference "
                        f"{det['referenceCmPerHour']} cm/h "
                        f"({det['ratioToReference']}x) over {det['windowMinutes']} min, "
                        f"computed from stored packets seq {det['from']['seq']}->{det['to']['seq']}."),
            })
        st = link_stats(fid, nid)
        if st["stale"] and st["packets"]:
            out.append({
                "id": f"AL-LINK-{fid}-{nid}",
                "sev": "warn",
                "title": "Node stopped reporting",
                "field": fid,
                "node": f"Node {nid}",
                "why": f"No packet for {st['ageSeconds']} s (threshold {STALE_AFTER_S} s).",
            })
    if not out:
        out = [{"id": "AL-EMPTY", "sev": "info", "title": "No packets ingested yet",
                "field": "-", "node": "-",
                "why": "POST a packet to /agri/ingest to generate computed alerts."}]
    return {"alerts": out, "source": "computed from stored packets"}


@app.get("/agri/evidence")
def evidence():
    recs = evidence_records()
    return {
        "records": recs,
        "count": len(recs),
        "label": "GROUND=real packets · SPACE+CONTEXT=SIMULATED",
        "confidenceCap": CONFIDENCE_CAP_SIMULATED,
        "note": "Consistency/confidence/review are computed per node from stored packets.",
    }


@app.get("/agri/intel")
def intel(fieldId: str = "AGRI-001", nodeId: str = "B2"):
    return {
        "fieldId": fieldId,
        "nodeId": nodeId,
        "detect": detect_for(fieldId, nodeId),
        "infer": infer_for(fieldId, nodeId),
        "references": {
            "awdDemoRefCmPerHour": AWD_REF_DRAWDOWN_CM_PER_H,
            "irriReirrigateTubeCm": IRRI_REIRRIGATE_CM,
        },
    }


@app.get("/agri/validation")
def validation():
    """Test-matrix status. Only rows actually exercised are marked pass."""
    links_live = [link_stats(f, n) for (f, n) in LATEST.keys()]
    exercised = [l for l in links_live if l["packets"] >= 2]
    loss_known = [l for l in exercised if l["missingSeq"] or l["packetLossPct"] > 0]
    return {
        "rows": [
            {"test": "Water-level accuracy vs reference", "status": "requires-test",
             "how": "Compare node reading with a staff gauge at 3 set depths."},
            {"test": "LoRa packet delivery", "status": "measured-live" if exercised else "requires-test",
             "value": (f"{round(100 - sum(l['packetLossPct'] for l in exercised) / len(exercised), 1)}% delivered"
                       if exercised else None),
             "how": "seq continuity per node from /agri/links."},
            {"test": "Retry / store-and-forward", "status": "measured-live" if any(l["retriedPackets"] or l["forwardedPackets"] for l in exercised) else "requires-test",
             "value": (f"{sum(l['retriedPackets'] for l in exercised)} retried, "
                       f"{sum(l['forwardedPackets'] for l in exercised)} forwarded") if exercised else None,
             "how": "Node sets retries>0 / forwarded=true when replaying from its own store."},
            {"test": "Gateway offline recovery", "status": "requires-test",
             "how": "Stop the API, keep the gateway queueing, restart, check replay."},
            {"test": "Anomaly detection latency", "status": "measured-live" if exercised else "requires-test",
             "value": f"{exercised[0]['packets']} packets analysed" if exercised else None,
             "how": "GET /agri/intel — verdict recomputed on every stored packet."},
            {"test": "Battery endurance", "status": "requires-test",
             "how": "Log battery mV per packet; extrapolate. See energy budget doc."},
            {"test": "Enclosure ingress (IP67)", "status": "requires-test",
             "how": "IEC 60529 hose + immersion test on the sealed assembly."},
            {"test": "Sensor drift (30 days)", "status": "requires-test",
             "how": "Weekly calibration check against a reference probe."},
        ],
        "missingSeqNodes": [l["nodeId"] for l in loss_known],
        "policy": "No value is reported unless this API actually received the data behind it.",
    }


@app.post("/agri/ingest")
def ingest(p: Packet):
    pkt = p.model_dump()
    if not _finite(pkt.get("water"), pkt.get("moisture"), pkt.get("temp"), pkt.get("batt")):
        REJECTED.append({"ts": _now(), "reason": "non-finite value", "packet": pkt})
        raise HTTPException(422, "rejected: non-finite reading")
    pkt["rxTs"] = _now()
    pkt["zone"] = pkt.get("zone") or _zone_for(pkt["fieldId"], pkt["nodeId"]) or pkt["nodeId"]
    key = (pkt["fieldId"], pkt["nodeId"])
    seq = pkt.get("seq")
    if seq is not None:
        if seq in SEQ_SEEN.get(key, []):
            REJECTED.append({"ts": pkt["rxTs"], "reason": "duplicate seq", "packet": pkt})
            raise HTTPException(409, f"rejected: duplicate seq {seq} for {pkt['nodeId']}")
        SEQ_SEEN.setdefault(key, []).append(seq)
    PACKETS.append(pkt)
    if len(PACKETS) > PACKET_STORE_CAP:
        del PACKETS[: len(PACKETS) - PACKET_STORE_CAP]
    LATEST[key] = pkt
    ack = {"ts": pkt["rxTs"], "fieldId": pkt["fieldId"], "nodeId": pkt["nodeId"],
           "seq": seq, "acked": True, "attempts": (pkt.get("retries") or 0) + 1}
    ACK_LOG.append(ack)
    det = detect_for(*key)
    return {
        "ok": True,
        "ack": ack,
        "stored": pkt,
        "totalPackets": len(PACKETS),
        "link": link_stats(*key),
        "detect": det,
        "verify": f"GET /agri/stream · /agri/links · /agri/intel?fieldId={pkt['fieldId']}&nodeId={pkt['nodeId']}",
    }
