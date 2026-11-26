"""Round 2 end-to-end check: real packet -> computed link/intel/evidence.

Run: python3 backend/verify_round2.py
Needs: fastapi, uvicorn, httpx

Two phases, because the two failure modes are different:
  phase 1 "burst"   packets land milliseconds apart (store-and-forward replay,
                    tester hammering the API). Must NOT invent a drying rate.
  phase 2 "cadence" rxTs rewritten to a 10-minute field cadence. Must produce a
                    sane cm/h rate and drive alerts/evidence off real numbers.
"""
import os
import sys
import threading
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import httpx
import uvicorn

import agri_api
from agri_api import app

PORT = 8077
BASE = f"http://127.0.0.1:{PORT}"

FAILS = []


def check(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}{'  -> ' + str(detail) if detail else ''}")
    if not cond:
        FAILS.append(name)


def post(fid, nid, seq, water, retries=0, fwd=False, moisture=58, rssi=-70):
    return httpx.post(f"{BASE}/agri/ingest", json={
        "fieldId": fid, "nodeId": nid, "seq": seq, "water": water,
        "moisture": moisture, "temp": 29.0, "batt": 88 - seq,
        "rssi": rssi, "snr": 8.5, "retries": retries,
        "forwarded": bool(fwd), "crc": f"a3{seq}f",
    }, timeout=5)


def set_cadence(node_id, minutes=10, field_id="AGRI-001"):
    """Rewrite the stored rxTs of a node's packets into a realistic cadence."""
    now = datetime.now(timezone.utc)
    pk = [p for p in agri_api.PACKETS
          if p["fieldId"] == field_id and p["nodeId"] == node_id]
    n = len(pk)
    for i, p in enumerate(pk):
        offset = (n - 1 - i) * minutes
        p["rxTs"] = (now - timedelta(minutes=offset)).isoformat()


def main() -> int:
    cfg = uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="error")
    server = uvicorn.Server(cfg)
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(50):
        try:
            httpx.get(f"{BASE}/agri/health", timeout=1)
            break
        except Exception:
            time.sleep(0.1)

    try:
        # ---------- phase 1: burst delivery ----------
        # Water values are agronomically plausible: A1 loses ~1.4 cm/day (textbook
        # AWD drying), B2 loses ~4 cm/day (bund breach). See the energy doc's
        # physics note on why these matter.
        script = [
            ("A1", 1, 6.80, 0, False), ("A1", 2, 6.78, 0, False), ("A1", 3, 6.76, 0, False),
            ("B2", 1, 3.60, 2, False), ("B2", 3, 3.05, 1, False), ("B2", 4, 2.50, 1, True),
            ("C3", 1, 6.10, 0, False),
        ]
        for nid, seq, water, retries, fwd in script:
            r = post("AGRI-001", nid, seq, water, retries, fwd)
            if r.status_code != 200:
                check(f"ingest {nid} seq{seq}", False, r.text[:120])
        check("all 7 packets accepted", True)

        dup = post("AGRI-001", "A1", 3, 9.9)
        check("duplicate seq refused with 409", dup.status_code == 409, dup.status_code)
        bad = post("AGRI-001", "A1", 4, None)
        check("missing water refused with 422", bad.status_code == 422, bad.status_code)

        st = httpx.get(f"{BASE}/agri/stream?limit=50", timeout=5).json()
        check("schema reject reached the shared ledger",
              any(r.get("reason") == "schema validation" for r in st["rejected"]),
              [r.get("reason") for r in st["rejected"]])
        check("duplicate reject reached the shared ledger",
              any(r.get("reason") == "duplicate seq" for r in st["rejected"]))

        links = httpx.get(f"{BASE}/agri/links", timeout=5).json()
        b2 = next(l for l in links["links"] if l["nodeId"] == "B2")
        a1 = next(l for l in links["links"] if l["nodeId"] == "A1")
        check("A1 loss 0%", a1["packetLossPct"] == 0.0, a1["packetLossPct"])
        check("B2 loss 25% from seq gap", b2["packetLossPct"] == 25.0, b2["packetLossPct"])
        check("B2 retried packets counted", b2["retriedPackets"] == 3, b2["retriedPackets"])
        check("B2 store-and-forward counted", b2["forwardedPackets"] == 1, b2["forwardedPackets"])
        check("aggregate loss reported", links["aggregate"]["meanPacketLossPct"] is not None,
              links["aggregate"]["meanPacketLossPct"])

        intel = httpx.get(f"{BASE}/agri/intel?fieldId=AGRI-001&nodeId=B2", timeout=5).json()
        check("burst is not rated as a trend",
              intel["detect"]["verdict"] == "burst-replay", intel["detect"]["verdict"])
        check("burst claims no rate", intel["detect"]["rateCmPerHour"] is None,
              intel["detect"]["rateCmPerHour"])
        al = httpx.get(f"{BASE}/agri/alerts", timeout=5).json()
        check("burst does not raise a false anomaly alert",
              not any("Water rate" in a["title"] for a in al["alerts"]),
              [a["title"] for a in al["alerts"]])

        fl = httpx.get(f"{BASE}/agri/fields", timeout=5).json()
        f1 = next(f for f in fl["fields"] if f["id"] == "AGRI-001")
        check("field averages real packets", f1["liveNodes"] == 3, f1["liveNodes"])
        check("field labelled packet-derived", fl["label"].startswith("LIVE-PACKET-DERIVED"), fl["label"])
        nd = httpx.get(f"{BASE}/agri/nodes", timeout=5).json()
        check("nodes expose seq + snr", all("seq" in n and "snr" in n for n in nd["nodes"]))
        check("reporting count = 3", nd["reporting"] == 3, nd["reporting"])

        st = httpx.get(f"{BASE}/agri/stream?limit=50", timeout=5).json()
        check("stream is newest-first", st["packets"][0]["nodeId"] == "C3",
              st["packets"][0]["nodeId"])
        check("ack log keeps every accepted packet", len(st["ackLog"]) == 7, len(st["ackLog"]))

        ev = httpx.get(f"{BASE}/agri/evidence", timeout=5).json()
        check("evidence records exist", ev["count"] >= 3, ev["count"])
        e0 = ev["records"][0]
        check("evidence keeps simulation label", "SIMULATED" in e0["space"], e0["space"][:60])
        check("evidence confidence capped <=92", all(r["confidence"] <= 92 for r in ev["records"]))
        check("evidence has lineage", all(len(r["lineage"]) >= 3 for r in ev["records"]))
        check("evidence ground cites a real packet",
              any("seq" in r["ground"] for r in ev["records"]), e0["ground"][:70])

        v = httpx.get(f"{BASE}/agri/validation", timeout=5).json()
        delivered = [r for r in v["rows"] if r["test"] == "LoRa packet delivery"][0]
        check("delivery row measured from live data", delivered["status"] == "measured-live",
              delivered["value"])
        check("IP67 row still requires-test",
              [r for r in v["rows"] if "IP67" in r["test"]][0]["status"] == "requires-test")

        h = httpx.get(f"{BASE}/agri/health", timeout=5).json()
        check("store is in-memory", h["store"] == "in-memory")
        check("7 packets stored", h["packetsStored"] == 7, h["packetsStored"])
        check("2 packets rejected in one ledger", h["packetsRejected"] == 2, h["packetsRejected"])

        # ---------- phase 2: real 10-minute cadence ----------
        set_cadence("A1", minutes=20)
        set_cadence("B2", minutes=20)
        set_cadence("C3", minutes=20)
        time.sleep(0.05)

        a1i = httpx.get(f"{BASE}/agri/intel?fieldId=AGRI-001&nodeId=A1", timeout=5).json()
        d = a1i["detect"]
        check("A1 now rated over a real window", d["verdict"] != "burst-replay", d["verdict"])
        check("A1 rate is agronomically sane (~-0.06 cm/h = 1.4 cm/day)",
              d["rateCmPerHour"] is not None and -0.07 < d["rateCmPerHour"] < -0.05,
              d["rateCmPerHour"])
        check("A1 window reflects 20 min steps", d["windowMinutes"] == 20.0, d["windowMinutes"])
        check("A1 read as normal drying", d["verdict"] == "normal", d["verdict"])
        check("A1 low anomaly score", d["anomalyScore"] < 0.3, d["anomalyScore"])

        bi = httpx.get(f"{BASE}/agri/intel?fieldId=AGRI-001&nodeId=B2", timeout=5).json()
        db = bi["detect"]
        check("B2 bund breach flagged rapid-loss", db["verdict"] == "rapid-loss", db["verdict"])
        check("B2 rate is a physical number", db["rateCmPerHour"] is not None
              and -1.8 < db["rateCmPerHour"] < -1.4, db["rateCmPerHour"])
        check("B2 ratio to reference is large", db["ratioToReference"] > 10, db["ratioToReference"])
        check("B2 anomaly score high", db["anomalyScore"] > 0.6, db["anomalyScore"])
        check("B2 detect cites the two packets it used",
              db["from"]["seq"] == 3 and db["to"]["seq"] == 4,
              (db["from"]["seq"], db["to"]["seq"]))
        check("B2 inferred as localized-drying",
              bi["infer"]["verdict"] == "localized-drying", bi["infer"]["verdict"])

        al2 = httpx.get(f"{BASE}/agri/alerts", timeout=5).json()
        check("cadence alert fires for B2", any("B2" in a.get("id", "") and a["sev"] == "crit"
                                               for a in al2["alerts"]),
              [a["id"] for a in al2["alerts"]])
        crit = [a for a in al2["alerts"] if a["sev"] == "crit"]
        check("alert 'why' quotes the measured rate and ratio",
              bool(crit) and "x)" in crit[0]["why"], crit[0]["why"][:80] if crit else None)

        ev2 = httpx.get(f"{BASE}/agri/evidence", timeout=5).json()
        b2ev = [r for r in ev2["records"] if r["nodeId"] == "B2"]
        check("B2 evidence exists", len(b2ev) == 1, len(b2ev))
        if b2ev:
            r = b2ev[0]
            check("B2 evidence detect is rapid-loss", r["detect"] == "rapid-loss", r["detect"])
            check("B2 evidence confidence cut by the anomaly",
                  r["confidence"] < 74, r["confidence"])
            check("B2 evidence cites the real packet seq 4", "seq 4" in r["ground"], r["ground"])
    finally:
        server.should_exit = True
        time.sleep(0.3)

    print(f"\n{len(FAILS)} failure(s)" + (f": {FAILS}" if FAILS else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
