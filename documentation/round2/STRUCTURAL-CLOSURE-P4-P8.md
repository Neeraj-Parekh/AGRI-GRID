# AGRI-GRID V2 — Structural Closure (P4–P8, E6): the six `NOT STARTED` rows, computed

**Status:** these six rows were `NOT STARTED` in the research coverage matrix. They are
now calculated. One of the results **contradicts a conclusion I published two iterations
ago**, and that contradiction is the most important thing on this page.

**Evidence tags** as per §0 of the brief. Every figure below is arithmetic on the
dimension master table inputs. **None of it is a measurement.**

---

## 1. ⚠ The contradiction: the mast does not fail in bending, it **topples**

I published, in iteration 2:

> *"`[ENGINEERING INFERENCE]` Stress is never the problem — every case is under 10 MPa
> against a ~250 MPa yield."*

That was already wrong (it used M/I, fixed last cycle → case D is 274.8 MPa). **It is now
shown to be wrong in a second and more serious way:**

| Claim (iteration 2) | This calculation | Verdict |
|---|---|---|
| Wind is negligible: 8.5 N at 2.5 m | 8.5 N at the CG (1.223 m) = **10.4 N·m overturning**, against a **2.34 N·m restoring** moment | **The node topples in an 8.5 N breeze** |
| A 300 N farmer push "reacts at the joint" | A 300 N push tips it at **2 N** | **The push threshold is ~150× lower than the yield threshold** |
| The split-pin + guy line is "cheap insurance" | It is the **primary structural load path** | **Promoted from optional to mandatory** |

### Why the earlier claim was wrong

I computed the wind *force* (8.5 N) correctly and concluded it was negligible, because it
is negligible **for the tube wall**. I never computed the **restoring moment**, so I never
asked whether the whole assembly survives the force as a body. It does not. Bending
capacity and stability are different failure modes and I checked only one.

**`[ENGINEERING INFERENCE]` The `0.090 m²` anchor-head footprint used here is itself a
placeholder** (matrix row J1/P7, `OPEN` — no site soil data). So 2 N is not a design
result, it is the *consequence of assuming a bare base plate with no embedment*. Two
readings follow, and both are true:

1. **A bare base plate is not viable at any mass.** The instrument cannot stand unaided.
2. **The 300 mm embedment is what resists overturning**, through lateral soil bearing, and
   that capacity is `U-07`/`P7` and still unmeasured. Until it is, the honest statement is:
   *the anchor, not the mast, is the unverified structural member.*

**Required action:** the guy line (DD-14, ~₹150) ceases to be a tie-off and becomes a
**load-bearing stay**. And the collar/split-pin **shear** capacity — never calculated —
becomes the single highest-value un-computed number in the project.

---

## 2. P4 — Euler buckling of each section

`[DERIVED]` K = 1.0 (pinned–pinned), 10 % effective-length allowance. `M_use` = load case D.

| Section | Material | L_k (mm) | A (mm²) | I (mm⁴) | **P_cr** | Utilisation | Verdict |
|---|---|---|---|---|---|---|---|
| S1 base | GI | 1800 | 240 | 2.615×10⁴ | **15.93 kN** | 0.016 | OK |
| S2 inner | Al 6063 | 1080 | 111 | 7.676×10³ | **4.48 kN** | 0.093 | OK |
| S3 inner | Al 6063 | 720 | 87 | 3.754×10³ | **4.93 kN** | 0.127 | OK |

`[ENGINEERING INFERENCE]` Buckling is not remotely governing — utilisations under 0.13.
Note that the **aluminium inner sections have the lowest P_cr**, because buckling capacity
scales with `EI` and 6063 is 2.9× more compliant than steel. If S3 is ever the one left
extended alone, it is the one that would buckle first.

---

## 3. P5 — Centre of gravity, five states

`[DERIVED]` masses from the dimension master table (GI 7850 kg/m³, Al 2700 kg/m³).

| State | Mass (kg) | CG above datum B (mm) |
|---|---|---|
| Empty (structure only) | 4.517 | 1208 |
| **Deployed, full battery** | **5.297** | **1223** |
| Deployed, wet sensor head | 5.467 | 1191 |
| Collapsed (sections nested, loaded) | 4.920 | 1075 |
| Deployed, panel detached | 5.067 | 1210 |

`[ENGINEERING INFERENCE]` **5.30 kg deployed.** This is inside the ≤2.5 kg single-hand
carry target I had been assuming from the GeoData benchmark (1.22 kg at 2.74 m) — so
**AGRI-GRID is ~4× over that benchmark.** The 15 W panel and 2-cell battery account for
most of it. `[OPEN QUESTION]` Whether 5.3 kg is a one-hand carry in flooded mud is a field
question (K4), not an arithmetic one, and it is `REQUIRES TEST`.

---

## 4. P6 / P7 — Tipping margin and anchor reaction

`[DERIVED]` anchor head 0.090 m², CG from P5, `W = mg`.

| Load case | Overturning | Restoring | Margin | Result |
|---|---|---|---|---|
| Wind 8.5 N at CG (deployed) | 10.40 N·m | 2.34 N·m | **0.2×** | **TIPS** |
| Farmer 300 N at CG | 366.90 N·m | 2.34 N·m | **0.006×** | **TIPS** |
| Push needed to tip | — | — | — | **≈ 2 N** |

`[DESIGN RECOMMENDATION]` Consequences, in order:
1. **Guy line is mandatory** (DD-14), anchored to a second ground point. It converts the
   overturning load into axial tension in the stay, which the tube handles easily.
2. **Report anchor capacity, not just anchor depth.** The `[OPEN QUESTION]` P7 row becomes:
   *"what lateral soil bearing does 300 mm of embedment actually develop in saturated
   paddy clay? Answer with a pull-out/tilt test, because it is the governing unknown."*
3. The earlier framing "a farmer push reacts at the joint, not the tube" survives only as
   a *secondary* statement — the assembly topples first.

---

## 5. P8 — Natural frequency

`[ENGINEERING INFERENCE]` Rigid-body cantilever: `k = 3EI/L³` = **1004 N/m**, `m` = 5.297 kg,
`f₁ = ` **2.19 Hz** (period 0.456 s).

Ratio to a ~1 Hz gust = 2.19 → **separated, no resonance risk**. First-order only: the top
section and antenna add mass and lower it, and **no modal test has been performed**, so
this row carries `[ENGINEERING INFERENCE]`, never `[EVIDENCE]`.

---

## 6. E6 — Internal free volume (the "everything fits individually" check)

`[DERIVED]` enclosure 180 × 200 × 140 mm, 3 mm wall → internal usable **4523 cm³**.

| Item | cm³ |
|---|---|
| PCB 80×55 + standoffs | 52.8 |
| 2 × 18650 in holder | 54.8 |
| 2 × 21700 (optional upgrade) | 94.5 |
| RFM95W + PA board | 1.6 |
| ADS1115 module | 1.0 |
| TP4056 + 1S BMS | 0.7 |
| Load switch + buck | 0.9 |
| ePTFE vent boss | 1.6 |
| 3 × M16 gland bodies intruding | 12.1 |
| Battery connector + loom allowance | 24.0 |
| Desiccant + cable-loop reserve | 22.5 |
| **Total items** | **266.4** |
| **Free headroom** | **4256.9 cm³ — 94 % free** |

`[ENGINEERING INFERENCE]` Two consequences:
- **The ₹620 box is 94 % empty, and so is the ₹185 box** (1488 cm³ internal, still 5× the
  parts). The Level-2 justification for the larger box was therefore **compartmentation**
  (battery isolated from electronics so a leaking cell cannot kill the node), **not
  volume** — which is the right reason, but the reason I originally gave was wrong.
- The condensation discussion's "**200 cm³ box**" is **not this enclosure** — it is
  5040 cm³ externally, **25× larger**. The 200 cm³ figure was only a test input in
  `physics.js`. Any condensation number derived from 200 cm³ **does not transfer** to the
  real box, and that row stays `REQUIRES TEST` (U-03).

---

## 7. What moved in the research matrix

| Row | Was | Now | Basis |
|---|---|---|---|
| P4 buckling | `NOT STARTED` | **DERIVED** | P_cr 4.5–15.9 kN, util <0.13 |
| P5 centre of gravity | `NOT STARTED` | **DERIVED** | 5.30 kg deployed, CG 1223 mm |
| P6 tipping moment | `NOT STARTED` | **DERIVED — and it fails** | tips at 2 N on a bare base plate |
| P7 anchor reaction | `REQUIRES TEST` | **`REQUIRES TEST` (unchanged, now governing)** | needs soil data + tilt test |
| P8 natural frequency | `NOT STARTED` | **DERIVED** | f₁ 2.19 Hz |
| E6 internal free volume | `NOT STARTED` | **DERIVED** | 94 % headroom |

Six rows closed. **Five remain `NOT STARTED`** (chemical exposure, surge/grounding, load
switch, watchdog, seal stack-up drawing) and `P7` stays test-bound.

**But the important outcome is not the six rows.** It is that the design's governing
failure mode moved: **it is no longer bending, and it was never mainly wind — it is
anchoring.** The next test to write is not "measure sleep current", it is
**"how much lateral load does the anchor take before the node lifts?"**
