# AGRI-GRID — LOGIC-NARRATIVE (Round 2)

Owner: Agent Logic — the only file holding the spoken logic. Every number is measured-and-sourced
or marked **unknown / not measured**. Sources: `PLAN-CYCLE5-REALITY-LOGIC` §2/§4/§5,
`PROMPT-BLENDER-MCP` §3/§5/§6, `AGRI-GRID-V2-UNKNOWN-REGISTER`, `AGRI-GRID-V2-SOURCING-BOM-CAD`,
`AGRI-GRID-V2-HARDWARE-PACKAGE` (energy), `lora-technical/01-heltec-wifi-lora-32-v3-specs.md`,
on-screen constants `backend/agri_api.py`.

**Hardware, said as it is.** On the bench and in the models: a **Heltec WiFi LoRa 32 V3**
(ESP32-S3FN8 + SX1262, 50.2 × 25.5 × 10.2 mm, TX 21 ± 1 dBm, RX −134 dBm at SF12/BW125 kHz). The
BOM's other option — ESP32-C3 SuperMini ₹259–269 plus RFM95W-868S2 ₹676 — is an **either/or, never
described as shipped**.

## 1. One-sentence pitch

AGRI-GRID turns one water reading into evidence: four nodes whose every packet carries its node,
sequence, CRC and gateway signal strength, cross-checked against a satellite model whose accuracy
we publish at 0.3817 per-chip mIoU — and when ground and space disagree, a human is called, not an
average.

## 2. The 4-step argument

**1 — Identity.** *Sees:* `nodeId A1 · zone B1 · seq 12 · crc a312f · RSSI −71 dBm`; duplicate seq
refused `409`; packets milliseconds apart = `burst-replay`, no rate; 900 s silence = stale. *Does:*
node, zone, seq, timestamp, CRC and the gateway's RSSI/SNR, or the reading never enters the chain;
rejections stay in a ledger. *Not a dashboard:* it decides whether the number may arrive.

**2 — Spatial disagreement.** *Sees:* one field, four nodes — **B2 falling 1.65 cm/h while A1, C3 and
D4 fall 0.06 cm/h** — against the 0.10 cm/h demo reference. *Does:* rates only over a real window,
node-to-node; 4× the reference is `rapid-loss`. *Not a dashboard:* the point is not "B2 is red" —
the neighbours' disagreement **is** the evidence, and the problem statement.

**3 — Space corroboration.** *Sees:* `SAR: NO OBSERVATION (UNAVAILABLE) [SIMULATED Sentinel-1]` beside
**0.3817 / 0.4122 ± 0.0071 / 0.4382**, each with its protocol. *Does:* ResNet-34 U-Net, [VV, VH,
PR], 512², BCE+Dice, trained on Sen1Floods11 (4,384 weak + 431 hand-labelled chips). 0.3817 =
per-chip mIoU on the protocol-clean official 90-chip test set; 0.4122 ± 0.0071 = three seeds;
0.4382 = Bolivia out-of-distribution; **82.7% of one label set leaked between train and validation
(~0.036)**, which is why the clean number is lower. Optical computes published NDWI/MNDWI — no
training, and it refuses to invent a mask. *Not a dashboard:* the only layer that sees the whole
field without touching it, whose error rate we publish.

**4 — Discrepancy → human.** *Sees:* ground `water 2.50 cm (node B2, seq 4)` vs space
`SAR: NO OBSERVATION (UNAVAILABLE) [SIMULATED Sentinel-1]` → `DISCREPANCY · review required`. *Does:* a
missing observation counts as a disagreement, never as a pass — it flags, cuts confidence, escalates
to a person; where nothing was measured the screen says `UNKNOWN`. *Not a dashboard:* the product is
what the system does when two independent instruments disagree; averaging is what a dashboard does.

## 3. The 30-second version (word-for-word)

"One sensor is a reading. Four sensors plus a satellite plus a published accuracy number is
evidence. AGRI-GRID turns one into the other: every packet carries its node, sequence number, CRC
and the gateway's signal strength. Four nodes compared with each other show the field is not
uniform — in our harness B2 drops at 1.65 centimetres per hour while the other three drop at 0.06.
A satellite model with a published 0.3817 per-chip mIoU corroborates it. When they disagree a human
is called, not an average."

## 4. The 3-minute version (word-for-word, in shot order)

**0:00–0:25 (S1–S3)** "A paddy field does not behave uniformly. One sensor tells you what happened
at one point, in one place, at one moment — a measurement, not evidence. This is the real board we
programmed, and this printed staff gauge is the physical number the electronics must agree with."

**0:25–0:55 (S4–S6)** "Every packet carries node, zone, sequence number, device timestamp, CRC and
the gateway's own signal strength. A reading without identity is refused. Here the same sequence
number arrives twice and is rejected. Here packets land milliseconds apart — a burst, not a trend,
and no drying rate is computed."

**0:55–1:35 (S7–S8)** "Four nodes in one field. B2 drops at 1.65 centimetres per hour while A1, C3
and D4 drop at 0.06 — twenty-seven times faster inside one field. Normal drying is 0.10, so this is
sixteen times normal: a bund breach, not weather. The reading is checked against this gauge, in
water."

**1:35–2:15 (S9–S10)** "Then an instrument that never touches the field. Our satellite model is a
ResNet-34 U-Net trained on Sen1Floods11, and its accuracy is published, not implied: 0.3817
per-chip mIoU on a protocol-clean ninety-chip official test set, 0.4122 plus or minus 0.0071 over
three seeds, 0.4382 out-of-distribution. Eighty-three percent of one label set leaked between
training and validation, which is why the clean number is lower. We retracted eight of our own
claims, and here is the list."

**2:15–3:00 (S11–S12)** "And then the step that is the whole product. Ground says wet, space says
dry. The system does not average them — it writes DISCREPANCY, cuts confidence, and sends a human.
Where we have no measurement, the interface says UNKNOWN. The moat is not a better map: every number
on screen can name where it came from, how good the link was, and what we do not yet know."

## 5. The 8 hardest judge questions

- **Water sensor accuracy?** **Not measured by us.** A02YYUW (₹2,254) publishes 3–450 cm with a 3 cm
  blind spot; published shallow-water instability is ±7 cm (±15%) — a 50–140% error in a 5–15 cm
  paddy. Calibration test **open**. Beam angle has three published values (100°/60°/15°); we model
  the widest, so the well is mandatory.
- **LoRa range?** **Unknown — not measured (U-05).** −134 dBm is a datasheet sensitivity, not a
  range; no published 865–867 MHz path loss through standing rice exists. Permitted power class
  (Table I 25 mW vs Table II 500 mW e.r.p.) itself **unverified (U-01)** — a 20× swing.
- **Battery life?** **Computed, not measured.** 2 × 2600 mAh at 85% = 4420 mAh; 81 µA at 10-min
  cadence → **689 days**; firmware that never sleeps → 56 days; MCU stuck at 30 mA → 2 days. The old
  "6–10 months not achievable" was wrong by 1000× and is withdrawn. Measured sleep current:
  **unknown (T4 open)**.
- **Why not buy a station?** The part that does this job is ₹24,190 (VEGAPULS C 23, ±2 mm, IP68) and
  still measures **one point**. Of ~45 products across 8 categories, the paddy-AWD-depth plus
  telescoping niche appears unserved; openability was a buying criterion (DD-02).
- **Is the satellite real?** **Half.** Optical NDWI/MNDWI is published arithmetic. The SAR model is
  real and measured (0.3817) but lives in a 51 GB research tree and is **not wired into this build**:
  with no model injected it prints `SAR: NO OBSERVATION (UNAVAILABLE) [SIMULATED Sentinel-1]` rather than
  inventing a mask, and confidence is capped at 92 for that reason.
- **What does it do that a soil probe does not?** A second, independent opinion over the whole field
  at zero marginal cost, with a different failure mode — a probe can be miscalibrated or air-gapped.
  The value is the disagreement, not the map; here it is not yet connected.
- **Built vs bought?** **Built:** the evidence layer (identity, duplicate-seq refusal, burst guard,
  link stats, detect, cross-check), 47 automated checks, two space modules with accuracy guards, the
  Blender build and 3D model, the documentation (15 numbered unknowns). **Bought/specified:** all
  hardware — Heltec V3 *or* C3+RFM95W, A02YYUW ₹2,254, 2 × 18650 ₹112 each, 15 W/6 V panel ₹786;
  Level 2, 3 nodes + gateway ≈ ₹31,000–35,000 (₹1,200/node unpriced — the vent, still not found).
  **Fabricated so far: nothing.**
- **What is still broken?** No fabrication, no calibration of our own, no measured sleep current, no
  IP67 test, no range test. Joints binding in silt is **unknown (U-02)** — then we ship a fixed tube.
  Power class **unverified (U-01)**; real paddy depth never measured (U-06). Research completeness
  **48/100**; 11 of 15 unknowns cannot be closed by research.

## 6. The honesty ledger — said out loud, unprompted

- SimCLR negative result **retracted INVALID** (batch-interleaving bug); **"+0.0303 label gain"
  retracted as CONFOUNDED**; a **CRF was never run**; `autoresearch_verify.py` **never touches the
  real data loader**.
- The validation ledger's `pass/pass` was **hard-coded for 23 rows**.
- **82.7% of weak chips (3626/4384) share events with val/test**, inflating validation by ~0.036 —
  why the published number is 0.3817, not higher.
- The stale Pune lineage's **0.8955 IoU is a training-set number, never quoted in any form**; its
  transfer collapsed to 0.077 / 0.037 / 0.344. Every `ABLATION_*.md` figure is a projection with
  **no results file** — never cited.

**Frame:** a judge can trust a number that arrives with its own failure analysis attached.

## 7. Shot list (12 shots)

1. **Real board**, OLED packet line — "the object we programmed" — prototype exists. **real**
2. **Printed staff gauge** in water — "the number the electronics must agree with" — physical reference
3. **Printed collars, bushings, cartridges** — "every printed part is under 200 mm" — student-buildable
4. **Hero 3/4 render** — 2400 mm, three pentagonal sections, 87 mm whip, panel at 20° tilt — "positive pin at every joint"
5. **Exploded axis**, lid open 100°, cartridge unscrew — "swap a probe in 60 s" — DD-01/02
6. **Cutaway** — A02YYUW in the Ø100 × 1200 well, 450 mm above datum, cartridges at 10/30 cm — "three beam angles; we model the widest"
7. **Ledger** — 7 accepted, duplicate seq `409`, milliseconds-apart burst = `burst-replay` — step 1
8. **Water plane 0→15 cm** tracking the gauge; sway 8.49 mm at 16.7 m/s — "we do not exaggerate the sway"
9. **Four-node map** — B2 1.65 vs 0.06 cm/h, alert why-string — step 2
10. **Evidence record** — `SAR: NO OBSERVATION (UNAVAILABLE) [SIMULATED Sentinel-1]`, 0.3817, 92 cap, `DISCREPANCY → review required` — steps 3–4
11. **The retraction list** — "eight of our own claims retracted" — integrity, check us
12. **Black, one line** — the pitch, then `15 unknowns` — the moat sentence

*Shot 1 is the real board; shots 2–12 are renders until the prints exist, and the voiceover says
so: no fabrication complete (manufacturing 35/100), 10 of 11 hardware test rows unrun.*

## 8. The single biggest credibility risk

**Risk:** the live screen looks like a finished satellite product while the space half is still
simulated — the one question "is that real Sentinel-1 output?" decides whether our honesty reads as
integrity or as staging.

**Mitigation (one sentence):** the `[SIMULATED Sentinel-1]` label, the 92 confidence cap and the
per-record lineage stay on screen for the whole demo, and we say the words ourselves in the first
minute instead of waiting to be asked.
