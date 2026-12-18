# AGRI-GRID: the system story (ground node + Sentinel-1)

For the PCCOE IGC 2026 finals, "AI for Climate Change", 20-21 Jan 2027.
Written 11 Dec 2026. It ties the printed sensor node (CAD v2.4, Dual-Track v2.1 plan) to the team's Sentinel-1 work, so the judges hear one research idea and not a list of parts.

How to read the tags:

- **[Measured]** means the team measured it.
- **[Published]** means a paper or agency page we opened says it. The link is in section 8.
- **[Design]** means it is our choice or a calculation, not a measurement.
- **[Not done]** means it doesn't exist yet.

---

## 1. The research question

> **Can a low-cost ground node that measures water with three different kinds of physics, and checks itself, give Sentinel-1 AWD verification a ground truth with a known error, so that each satellite "wet" or "dry" call for a field comes with an independent check that can be traced?**

In one breath: satellites can see a whole district but not the water under the soil. A tube in the field can see the water under the soil, but only at one point. Carbon-credit checks for AWD rice need both, and they need to know when either one is wrong.

Why this matters now:

- **Rice methane credits have a trust problem.** In August 2024, Verra began invalidating 37 rice methane projects, responsible for 4.5 million credits, which RMI calls "99.9% of all rice credits issued". The reasons were additionality concerns and the projects' small-scale designation. [Published, RMI 2025]
- **The newer rules lean on satellites.** RMI writes that "methodologies are converging to require remote sensing of flooding patterns". Verra's VM0051 (v1.0, 27 Feb 2025) covers AWD and accepts satellite imagery as evidence of irrigation patterns. It also lists water level as baseline water-regime data. [Published, RMI 2025; Verra VM0051]
- **The satellite cannot do it alone.** The group behind the newest AWD-from-SAR study in Bangladesh says SAR "should be considered a complementary component within MRV systems", not a standalone check. [Published, Islam et al. 2026]

---

## 2. The three streams: what each measures, where it fails, and how they check each other

All depths are measured from the soil surface: **0 cm = soil surface**. Plus means standing water above the soil, and minus means the water table inside the soil.

The AWD rule we follow is IRRI's "safe AWD":

- re-irrigate when the water in a perforated field tube falls to **15 cm below the soil surface**;
- re-flood to a shallow **3-5 cm**;
- keep the field flooded at flowering.

[Published: IRRI-based case study; IRRI Rice Today, Aug 2026]

### Stream 1A: ultrasonic water-table well, 110 mm

| | |
|---|---|
| **What it is** | A JSN-SR04T waterproof ultrasonic sensor in a printed cap on a 110 mm PVC pipe. The pipe is perforated below the soil and solid above it. |
| **Physics** | Sound time-of-flight in the air column. The speed of sound is corrected with an air-column DS18B20 (c = 331.3 + 0.606·T m/s in the firmware). Each reading is the median of 9 pings, 100 ms apart. |
| **Quantity** | Distance from the transducer to the water surface, turned into water level relative to the soil surface by the measured install height. |
| **Design range** | +5 cm to −15 cm. The transducer sits at least 30 cm above the highest water level, because of the sensor's 25 cm blind zone and the wall-echo findings below. |
| **Target accuracy** | < ±0.5 cm. **[Design target, not measured]** |
| **How it fails** | Wall echoes in a narrow pipe, condensation on the transducer, the blind zone if water rises too close, a cable hanging in the beam, and different published beam angles (under 50° in one datasheet, 75° in another). |
| **Why it's built this way** | SmartWT (Univ. of Milan, 2025) used exactly this idea, an ultrasonic sensor on a "Water Tube … perforated below the soil surface and continuous above". It managed AWD in five fields over the 2023-2024 seasons. The print guide's section 10 summarises the pipe-diameter and clearance findings from the full SmartWT paper and from MDPI Water 2022. [Published] |

### Stream 1B: float and reed-ladder well, 60 mm

| | |
|---|---|
| **What it is** | A printed 40 mm float carrying two 8 × 3 mm N52 magnets. It slides on a 12 mm sealed tube that holds 8 reed switches at a 25 mm pitch, wired as a resistor ladder into one ADC pin (GPIO 36). |
| **Physics** | Buoyancy moves the magnet. The magnetic field closes the nearest reed, and the ladder turns the closed reed into a voltage. **There's no sound and no electronics in the water.** |
| **Quantity** | Water level in 25 mm steps, so ±12.5 mm. |
| **Note on resolution** | The magnet simulation (`reed_field_check.py`) shows that the plan's 12-15 mm figure is not supported, so we quote ±12.5 mm. **[Simulated]** |
| **How it fails** | The float jams in silt or biofilm. A sensitive reed closes in the magnet's side lobes and the reading jumps backwards. For about half the float positions no reed is closed, so the firmware holds the last value. |

### Stream 2: C-ring capacitance profiler, 8-15 MHz

| | |
|---|---|
| **What it is** | Two band pairs (copper C-rings) on printed cartridges inside a 32 mm PVC conduit pushed into the soil. In each pair, one band is the sensing electrode and the other is ground, and the pair sets the frequency of its own 74AC14 oscillator in the 8-15 MHz range. The oscillator board sits inside the cartridge, right behind its bands. A 74HC4040 divides the signal by 256, and the ESP32 pulse counter (PCNT) counts it over a 250 ms gate. |
| **Physics** | The soil's dielectric permittivity changes the band's capacitance, and so the oscillator's frequency. Water has a permittivity of about 80, dry mineral soil about 3-5, and PETG about 2.5. Working at MHz instead of kHz reduces the effect of salt, but doesn't remove it. |
| **Quantity** | Volumetric water content (VWC) at two depths: CH1 is centred at **−10 cm** and CH2 at **−20 cm** (bands at −90/−110 and −190/−210 mm). |
| **Sensing volume** | Not measured yet. Each band pair is centred at −10 cm (CH1, the AWD drying zone) and −20 cm (CH2, below the −15 cm trigger, near the plow pan). With 10 mm bands 10 mm apart, the field probably reaches only a few centimetres out, and part of it sits in the PVC wall. The commercial EnviroSCAN probe reads about 10 cm out, but its electrodes are larger, so we don't claim that figure for ours; we will measure it in a bucket of soil. |
| **How it fails** | Air gaps between the conduit and the soil (the biggest error in the published work), cracking black-cotton soil, salinity, and temperature drift. It also needs our own gravimetric calibration (ASTM D2216 method in plan Test 2). **[Not done]** |

### How the three check each other

```
                 same water table, two different physics
   Stream 1A (sound in air) <────────────────────────────> Stream 1B (buoyancy + magnet)
            │                    agree within ±12.5 mm?               │
            └───────────────┬─────────────────────────────────────────┘
                            │ water level h (cm)
                            ▼
   Stream 2 (dielectric, in the soil below)
      if h is above a band's depth    → that band must read near-saturated
      if h has fallen below the band  → that band should start to dry
      if h < −15 cm (wells out of range) → Stream 2 is the only ground eye left
```

1. **1A against 1B: the same quantity, independent physics, separate wells.**
   - If they agree, the water level is confirmed.
   - If 1A jumps while 1B stays put, the likely cause is an echo or condensation problem.
   - If 1B is stuck while 1A moves smoothly, the likely cause is a jammed float.
   - Because the two failure modes are different, one sensor's fault doesn't hide behind the other's.

2. **Stream 1 against Stream 2: water table against soil water.** When the wells say the water table is at −5 cm, CH1 (centred at −10 cm) sits below it and should read near saturation. If CH1 reads dry while the wells say the soil is saturated, one of them is wrong (a perched leak into the well, an air gap at the probe, or a bad calibration). The node then flags itself before anyone compares it with the satellite.

3. **Stream 2 covers where the wells go blind.**
   - Below −15 cm the wells are out of range. That is also exactly when the AWD rule says re-irrigate.
   - When the water table has dropped out of the soil profile, there's no water surface left to measure.
   - The two bands still show whether the root zone is drying (CH1) and whether water is held above the plow pan (CH2).
   - This is the "unsaturated zone" that neither a water-table tube nor a satellite can see.

---

## 3. What the ground and the satellite both observe

### The physics

Sentinel-1 is a C-band radar with a wavelength of about 5.5 cm. It works day and night and through clouds. Over land its main mode (IW) records **VV + VH** polarisation. [Published, ESA SentiWiki; Huang et al. 2021]

- **Standing water (level above 0 cm), sparse canopy.** A flat water surface acts like a mirror and sends the radar pulse away from the satellite, so the pixel looks **dark**. "Smooth water acts primarily as a forward specular target, producing little scattering of energy back to the sensor." [Published, Huang et al. 2021; Nguyen et al. 2015]
- **As the rice grows,** backscatter rises steadily until heading, because of double-bounce (water surface → stem → sensor) and volume scattering from leaves. After heading it falls again. [Published, Nguyen et al. 2015, C-band]
- **Water table below 0 cm.** There's no water surface, so the radar sees wet soil and crop. **It can't tell −2 cm from −14 cm.** The water table is invisible to it.

So the one quantity both instruments observe is:

> **Is there standing water at the soil surface? On the ground: does the node's level cross 0 cm? From space: does the pixel go dark?**

Above 0 cm, both instruments can see it. Below 0 cm, only the node can. That split is the whole design:

- **the nodes measure what SAR cannot** (depth below the surface, the drying rate, and the soil water underneath);
- **SAR covers the area the nodes cannot** (every field in the scene, not three points).

The backend already respects this. `space/sar.py` `cross_check()` compares the ground and the satellite **only at the extremes**:

| Ground level | Ground says | What the check needs from SAR |
|---|---|---|
| ≤ 0 cm | dry | at most 5% of the field wet |
| ≥ 3 cm | flooded | at least 20% of the field wet |
| 0 to 3 cm | in between | **INDETERMINATE**, because no depth-to-area conversion exists |

The 5% and 20% cut-offs are labelled policy, not measurement. The 0-3 cm band is honestly undecidable: micro-topography makes surface water patchy inside one field, so a point reading there doesn't predict the area that is wet. The Philippine study notes the same mismatch between point sensors and the radar footprint. [Published, Jin et al. 2026]

### Timing: how often each instrument looks

| | Ground node | Sentinel-1 |
|---|---|---|
| Sampling | Every few minutes, logged to SD and sent over ESP-NOW. The cadence is set in firmware. | One pass every **6 days** at best with two satellites, or **12 days** with one. |
| What it catches | Every drying curve, the moment the level crosses 0 cm, the moment it reaches −15 cm, and re-flooding | Snapshots |

The state of the constellation, from ESA:

- Sentinel-1B failed on **23 Dec 2021**: its radar's 28 V regulated power bus couldn't be recovered. ESA ended the mission on **3 Aug 2022**. [Published, ESA]
- **Sentinel-1C** launched on 5 Dec 2024. ESA's SentiWiki says it has been "fully operational since early May 2025". [Published]
- **Sentinel-1D** launched on 4 Nov 2025. It is planned to take over from Sentinel-1A at the end of June 2026, so the long-term pair is **1C + 1D, with a 6-day exact repeat**. [Published, SentiWiki page modified 2 Jul 2026]
- **Check before the finals:** confirm in the Copernicus acquisition plan how often our own site (Pune) is actually imaged. A 6-day repeat for the constellation doesn't guarantee a 6-day look at every place.

Why the gap matters:

- An AWD cycle typically lasts **4-10 days**. The Punjab study (Sentinel-1, 452 AWD plots) found that its models "fail to capture irrigation frequency directly", and blamed the 12-day revisit. Its authors expected the 6-day revisit of Sentinel-1C to help. [Published, Shah et al., arXiv 2507.08605]
- With a 6-day revisit, one AWD cycle gets **0, 1 or 2** satellite looks. A whole dry-down can happen between two passes.

How fast the level moves:

- The team's backend uses **0.02-0.10 cm/h (0.5-2.5 cm/day)** as "normal" drying of standing water, from evapotranspiration of 4-6 mm/day plus seepage. That figure is **[Design, labelled DEMO, not a field measurement]**.
- Below the surface the level should fall faster for the same water loss, because the water now fills only the soil's pore space and not the whole volume. This is an engineering inference, and the wells will measure it.

**What this means in practice:** the node supplies the time series, and SAR checks the spatial extent at the overpass time. To compare them, we take the node reading closest to each overpass. The Philippine study paired in-situ readings taken **within 10 minutes** of the overpass, and we adopt the same rule. [Published, Jin et al. 2026]

### Space: what each instrument covers

| | Ground node | Sentinel-1 |
|---|---|---|
| Footprint | One point (a 60 mm and a 110 mm tube) and about a 10 cm radius around the probe | IW GRD High Resolution: **10 × 10 m pixel spacing, 20 × 22 m true resolution** (about 440 m² per resolution cell) [Published, ESA] |
| What it sees | Depth, rate, subsurface | Whether standing water is present across the whole field |

- A small Indian paddy plot is only a few resolution cells across, and pixels at the bunds mix field and bund. The Thai study needed a two-pixel interior buffer for this reason. [Published, Kitratporn et al. 2026]
- One node can't represent a whole field either. That's why the evidence layer compares several nodes in the same field with each other, and with SAR's fraction of the field.

### Honest limits of SAR, said out loud

- **Canopy.** Late in the season a dense canopy blocks C-band. The Bangladesh study's AWD/non-AWD accuracy fell from **94% early to 80% at dense canopy**. Its useful window was about 2 weeks after transplanting to 80-90 days. [Published, Islam et al. 2026, ALOS-2 L-band; C-band suffers more, Huang et al. 2021]
- **Even L-band fails at heading.** The Thai L-band study's water classification fell to near chance (0.59 balanced accuracy) at the reproductive stage. [Published, Kitratporn et al. 2026]
- **Wind.** Ripples roughen open water and raise backscatter, so a flooded field can look less dark. [Published, Nguyen et al. 2015]
- **Revisit gaps,** above.
- **Our own model.**
  - It is trained on **Sen1Floods11**: 11 flood events, 4,831 chips of 512 × 512, of which 446 are hand-labelled. These are river and flood scenes, **not rice paddies**. [Published, Bonafilia et al. 2020]
  - Its accuracy is **0.3817 per-chip mIoU** on the protocol-clean official 90-chip test set, **0.4122 ± 0.0071** over 3 seeds, and **0.4382** on Bolivia out-of-distribution.
  - We found and corrected **82.7% label leakage**.
  - It is **not yet wired into the live build**, so the screen says `SAR: NO OBSERVATION (UNAVAILABLE) [SIMULATED Sentinel-1]`.
  - It has never been run on a paddy scene.

---

## 4. The evidence chain, and the hardware behind each field

```
node packet  →  ground reading with its own cross-check  →  SAR observation with its published accuracy
            →  CONSISTENT / DISCREPANCY / INDETERMINATE / NO SPACE OBSERVATION  →  human review
```

### Step 1: the node packet (identity). A reading without identity is refused.

| Field | Produced by | Status |
|---|---|---|
| `nodeId`, `fieldId`, `zone` | ESP32 DevKit V1 firmware, from the chip's factory MAC address, mapped to a field and zone at install | **[Not done]**: the current sketch has no identity |
| `seq` | ESP32 firmware counter, kept in flash (NVS) so that it survives a reboot | **[Not done]** |
| `devTs` | DS3231 RTC on I²C (GPIO 21/22), which keeps time through brownouts | In the pin map, not yet in the sketch |
| `crc` | ESP32 firmware: a CRC over the payload, computed on the node. It covers the data end to end, including packets replayed from SD. ESP-NOW's own radio-level check only covers the radio hop. | **[Not done]** |
| `rssi` | Receiving ESP32 (gateway): the ESP-NOW receive callback gives radio-control info (`rx_ctrl`) for each packet [Published, Espressif] | **[Not done]** |
| `snr` | ESP-NOW reports no SNR, so this stays **null** on the bench build. The LoRa field version would supply it. | By design |
| `retries`, `forwarded` | Application layer. ESP-NOW confirms delivery only at the radio level and "it is not guaranteed that application layer can receive the data" [Published, Espressif]. So the node re-sends until the gateway acknowledges, and marks packets replayed from its micro-SD log as `forwarded`. | **[Not done]** |
| Store-and-forward log | Micro-SD module on VSPI (GPIO 5/18/19/23) | In the pin map. The current sketch prints CSV to serial only. |

ESP-NOW carries up to about 250 bytes per frame, which is enough for one full record. It can be encrypted once a local key is set for each paired node. [Published, Espressif]

The backend already enforces this step:

- a duplicate `seq` is refused with HTTP 409;
- packets less than 60 s apart are treated as `burst-replay` and given no rate;
- a node silent for 900 s is marked stale (`backend/agri_api.py`).

### Step 2: the ground reading with its own cross-check (proposed packet fields)

| Field | Produced by |
|---|---|
| `water_us_cm` | Stream 1A: JSN-SR04T (TRIG GPIO 16 / ECHO GPIO 17 through a 1k/2k divider) and the air DS18B20 (GPIO 4) |
| `water_float_cm` | Stream 1B: reed ladder on GPIO 36 (ADC1) |
| `water_cm` (the one value sent on) | 1A when 1A and 1B agree within ±12.5 mm, otherwise flagged |
| `ground_check` | Firmware or backend rule: `AGREE` / `SPLIT_1A_1B` / `SOIL_CONTRADICTS_TABLE` / `BELOW_WELL_RANGE` |
| `vwc_ch1`, `vwc_ch2` (or raw MHz until calibrated) | Stream 2: 74AC14 + 74HC4040 → PCNT on GPIO 34/35, power-gated by GPIO 25/26 |
| `t_air`, `t_water` | Two DS18B20 sensors on GPIO 4 |
| `batt` | **Gap:** the pin map has no battery monitor. Proposed: a resistor divider from the 2S pack to GPIO 39 (ADC1, free) |

These fields extend the backend's current `Packet` model, which has a single `water` value. They are a proposal. The repo is not changed by this document.

### Step 3: the SAR observation with its published accuracy

| Field | Produced by |
|---|---|
| `space_evidence.water_extent` | ResNet-34 U-Net on Sentinel-1 [VV, VH, PR], giving the fraction of the field mask that is wet. Today it is `null` because the model is not wired. |
| `space_evidence.accuracy` | 0.3817 per-chip mIoU (`SAR_ACCURACY` in `space/sar.py`) |
| `simulated` | `true` until a real model runs on a real scene |

### Step 4: the verdict

`space_sar.cross_check(ground_water_cm, sar_water_fraction)` returns one of four results:

| Result | When |
|---|---|
| **NO SPACE OBSERVATION** | There is no SAR value. With one sensor "you have a reading, not evidence". |
| **CONSISTENT** | Both channels agree at an extreme |
| **DISCREPANCY** | The channels take opposite sides at an extreme |
| **INDETERMINATE** | The ground level is between 0 and 3 cm |

### Step 5: human review

A missing or contradicting observation is never counted as a pass. Confidence is capped at 92 while anything in the chain is simulated, and the record goes to a person.

> **Honest note for the team (not for the slide):**
>
> - `evidence_records()` in `backend/agri_api.py` still computes `cross_check()` and then replaces its result with its own truth table. So with no SAR the screen shows `Discrepancy` where `cross_check` says `NO SPACE OBSERVATION`.
> - The team's own `AUDIT-BACKEND-SAR.md` (item 3) flags this. It is still in the code we read.
> - Both wordings keep a missing observation from counting as a pass, but the story is cleaner if the screen forwards `cross_check()` word for word, and if `lineage` says `sar:unavailable` instead of `sar-sim:run`.

The new idea in this chain is **step 2**. The ground reading goes into the comparison with its own internal agreement or disagreement attached. If the node disagrees with itself, the record says "ground suspect" and the satellite is not blamed.

---

## 5. Why this is a new research direction

### What already exists, from sources we opened

| Already exists | Example | What it lacks for this job |
|---|---|---|
| Field water tube (manual) | IRRI safe-AWD tube: a perforated pipe read by eye, re-irrigate at −15 cm [Published] | No record and no timestamp, and it can't be checked remotely |
| Single-physics IoT water-level loggers | SmartWT ultrasonic, 3-month battery at a 2-hour cadence [Published]. Farmo sensors (406 sensors, about 344 fields, Philippines/Japan) [Published, Jin et al. 2026]. IoT laser sensors (88 sensors, Bangladesh) [Published, Islam et al. 2026] | One physics, so a fault looks like data. Islam et al. found the IoT and manual readings agreed only **90%** of the time: the two ground methods **disagreed 1 time in 10**, and the study couldn't say which one was wrong. |
| Commercial probes | EnviroSCAN-type capacitance profilers. A radar level sensor (VEGAPULS C 23) costs ₹24,190 for **one point** (team's own sourcing, LOGIC-NARRATIVE) | Expensive, and still one physics at one point |
| SAR flood and AWD mapping | Sentinel-1 AWD vs continuous flooding in Punjab, **80% F1** [Published, Shah et al.]. ALOS-2 AWD in Bangladesh, **80-94%** [Published, Islam et al. 2026]. L-band water regime → methane in Thailand, **0.70 balanced accuracy** [Published, Kitratporn et al. 2026] | Accuracy is scored against ground data that has its own unstated error. Revisit is too slow for the cycle frequency. The water table is invisible. |
| AWD carbon methodologies | Verra VM0051 (2025), Gold Standard "Methane Emission Reduction by Adjusted Water Management Practice in Rice Cultivation" (2023) [Published, Verra; RMI] | They ask for remote sensing, logbooks and sensors, but say nothing about how to trust the sensor |

### What's missing, and what we propose

In every SAR paper above, the ground sensor is treated as **truth**. Nobody reports the ground sensor's own error next to the satellite's error, and the Bangladesh study shows that error is not zero.

Our direction is **self-verifying, error-carrying ground truth for satellite MRV**:

1. **Self-checking.** The node measures one quantity two independent ways (1A and 1B) and checks it against a third physics (Stream 2), so a fault shows up as disagreement, not as data.
2. **It sees what SAR can't.** It measures below the surface (the drying path to −15 cm and the unsaturated zone) and fills the gaps between overpasses.
3. **It is cheap.** The parts in the plan's shopping list add up to about **₹2,100**, before the ESP32 board and the filament. [Design, from the team's plan]
4. **The satellite's error is published,** together with the leakage audit that lowered it.
5. **Disagreement is the output.** The result is CONSISTENT, DISCREPANCY, INDETERMINATE or NO OBSERVATION, sent to a human, and never averaged away.

We claim this is new **in the work we read**, not in all published work.

### Hypotheses the prototype can test

| # | Hypothesis | Test | Status |
|---|---|---|---|
| H1 | 1A and 1B agree within ±12.5 mm over flood-drain cycles from +5 to −15 cm | Plan Test 1, against a mm ruler | [Not done] |
| H2 | CH1's frequency shifts clearly when the water table crosses its depth (−10 cm) | The same bucket test, Stream 2 alongside Stream 1A | [Not done] |
| H3 | On overpass days, node "flooded (≥ 3 cm)" and "dry (≤ 0 cm)" readings match SAR's wet fraction at the extremes more often than chance, and every miss can be traced to one channel | A field season with the model wired | [Future work] |

---

## 6. What's on the table at the finals, and what isn't done

All 20 parts are in CAD v2.4: watertight single solids that fit the A1 and slice with no PrusaSlicer warnings. The assembly checks include the oscillator boards, cables and the post bracket, and a second agent reviewed the design before release. **Nothing had been printed as of 11 Dec 2026.** The list below is the target for 20 Jan 2027.

| Printed part | What it shows the judges |
|---|---|
| `05_smartwt_110mm_ultrasonic_cap` on a 110 mm pipe, with the JSN-SR04T and two DS18B20 probes | Stream 1A: sound in air, with temperature correction. The probe holes are moved 44 mm out of the beam, and the side vents stop condensation. |
| `01_perf_segment_120mm` ×2, `02_bottom_silt_sump_cap`, `04_reed_top_cap_60mm` | Stream 1B well. The segments are perforated like the IRRI field tube, and the sump traps silt. |
| `03_mag_float_anti_jam`, with magnets dropped in during a print pause | Buoyancy + magnet: a second, independent physics for the same water level |
| `06_reed_ladder_jig` (8 reeds at a 25 mm pitch) | The 25 mm steps (±12.5 mm), and why we quote that and not 12-15 mm |
| `S2_01_cring_cartridge` ×2, spacers, `S2_03_nose_plug`, `S2_04_top_cap_pg7`, `S2_05_surface_collar_120` in a 32 mm conduit | Stream 2: two depths (−10 and −20 cm), the anti-bypass collar, and the oscillator boards locked inside the probe. The cartridges slide in the conduit with about 0.15-0.35 mm of radial play; the air gap that matters for the reading is outside, between the conduit and the soil, which is why it is pushed into an undersized hole (air gaps are the main published error) |
| `05b_110_socket_fit_ring`, `S2_00_conduit_fit_coupon` | Fit tests. We measured our pipe before trusting the CAD. |
| `E_01/02/03/04` enclosure, with gasket groove, 8 labelled PG7 glands and the post bracket | ESP32, DS3231, micro-SD and a 2S pack. The box hangs on its post with the glands facing down, so rain runs off them. Logs offline for the 24-hour demo. |
| A transparent bucket or tank with a ruler | The live cross-check: lower the water, and 1A, 1B and CH1 should move together on screen |

### Honestly not done, to be said before a judge asks

- **Fabrication and tests.** Nothing printed or assembled. The Day-1 echo test, the single-reed bench test and the 24-hour waterproof mass test have not been run.
- **Calibration.**
  - No accuracy figure for 1A or 1B: < ±0.5 cm is a target.
  - No Stream 2 VWC calibration (ASTM D2216 gravimetric).
  - The EnviroSCAN sensing volume is borrowed, not measured.
- **Firmware.** The current logger prints CSV to serial only. ESP-NOW, `seq`, `crc`, identity, the micro-SD log, the RTC timestamp and the battery monitor are not written yet. ESP-NOW range has not been measured.
- **SAR.**
  - The model is not wired into the build, and the screen says `SAR: NO OBSERVATION (UNAVAILABLE) [SIMULATED Sentinel-1]`.
  - It is trained on flood events, not paddies, and has never been run on a paddy scene.
  - The site's real Sentinel-1 revisit has not been checked.
- **No field installation.** No real paddy water level has been measured and no methane has been measured. **We do not claim to measure or estimate methane.** We claim to make the AWD water-regime evidence checkable.
- **Thresholds.**
  - The 0.10 cm/h drying reference and the 5% and 20% fraction cut-offs are labelled DEMO or policy.
  - The −15 cm trigger is IRRI's published safe-AWD rule. The backend comment that just says "IRRI field rule" should now cite the IRRI sources in section 8.

---

## 7. The 60-second spoken version and the one-slide diagram

### 60 seconds, word for word (about 165 words)

"Rice paddies make methane, and draining them on and off (AWD) cuts it. Carbon credits pay for that, but in 2024 Verra began invalidating 37 rice projects, almost every rice credit ever issued. The new rules want satellites to check the flooding.

Sentinel-1 radar can see standing water, but only every six days at best, it can't see a water table under the soil, and the canopy blinds it late in the season. Ground sensors see the water under the soil, but every paper we read treats them as perfect truth, and in Bangladesh the ground sensors disagreed with manual readings one time in ten.

So our node measures the water three ways: sound, a magnetic float, and soil capacitance. If they disagree, the node flags itself. Every packet carries its identity, and our satellite model carries its published accuracy, 0.3817 per-chip mIoU on a clean test set, and it is not wired in yet. When ground and space disagree, a human is called. We don't average it away."

### The one slide: boxes and arrows

```
┌───────────────────────── SPACE (whole field, every 6-12 days) ─────────────────────────┐
│  Sentinel-1 C-band VV+VH  →  ResNet-34 U-Net  →  wet fraction of field                 │
│  published: 0.3817 mIoU (clean test) · 0.4122±0.0071 (3 seeds) · 0.4382 (Bolivia OOD)  │
│  status today: NOT WIRED → "SAR: NO OBSERVATION [SIMULATED]"                           │
└──────────────────────────────────────────┬─────────────────────────────────────────────┘
                                           │ sees only: standing water? (level > 0 cm)
                                           ▼
                ┌─────────────── CROSS-CHECK (only at the extremes) ───────────────┐
                │  ≤0 cm vs ≤5% wet │ ≥3 cm vs ≥20% wet │ 0-3 cm = INDETERMINATE   │
                │  → CONSISTENT · DISCREPANCY · INDETERMINATE · NO OBSERVATION     │
                └───────────────────────────────┬──────────────────────────────────┘
                                                │ never averaged
                                                ▼
                                         HUMAN REVIEW
                                                ▲
                                                │ packet: node · seq · time · CRC · RSSI
┌────────────────────────── GROUND NODE (one point, every few minutes) ──────────────────┐
│  1A ultrasonic well ──┐                                                                │
│  (sound in air)       ├─ agree ±12.5 mm? ─→ water level  +5 … −15 cm                   │
│  1B float + reeds  ───┘                        │                                       │
│  (buoyancy+magnet)                             ▼                                       │
│  Stream 2 C-ring 8-15 MHz at −10 / −20 cm ─→ soil water below the table                │
│  (dielectric)          contradicts table? → "GROUND SUSPECT" (the satellite isn't blamed) │
│  ESP32 · DS3231 · micro-SD · ESP-NOW (LoRa = field option) · 2S Li-ion                 │
└────────────────────────────────────────────────────────────────────────────────────────┘
  Caption: "The satellite sees the area. The node sees the depth. Each checks the other, and each carries its own error."
```

---

## 8. Sources (all opened for this document)

Rice carbon credits and methodology:

- RMI, *Technical explainer: carbon credits for improved rice cultivation*, 30 Jul 2025. Covers the 37 invalidated projects (99.9% of rice credits), the convergence on remote sensing and the Gold Standard methodology name. https://rmi.org/resources/technical-explainer-carbon-credits-for-improved-rice-cultivation/
- Verra, *VM0051 Improved Management in Rice Production Systems*, v1.0, 27 Feb 2025. https://verra.org/documents/vm0051-improved-management-rice-production-systems

SAR and AWD studies:

- Shah, Singh, Zaytar et al., *Machine Learning for Sustainable Rice Production: Region-Scale Monitoring of Water-Saving Practices in Punjab, India* (Sentinel-1, AWD vs CF 80% F1, 12-day revisit limit). https://arxiv.org/pdf/2507.08605
- Islam, Oyoshi & Takeuchi, *Alternate Wetting and Drying Irrigated Rice Paddy Field Water Status Monitoring with ALOS-2 Three Components and IoT Sensors*, Remote Sensing 18(8) 1183, 2026 (Bangladesh, perforated pipes + IoT sensors, 94% → 80%, SAR as a complement). https://www.mdpi.com/2072-4292/18/8/1183
- Jin, Dantanarayana, Declaro, Kanae & Varquez, *Drainage Duration Variability and PALSAR-2 Sensitivity to Rice-Field Water Status*, Remote Sensing 18(13) 2136, 2026 (406 in-situ sensors, ±10 min overpass pairing, micro-topography). https://t2r2.star.titech.ac.jp/rrws/file/CTT100943600/ATD100000413/
- Kitratporn et al., *A Multi-Frequency SAR Framework for Methane Emission Estimation in Thai Rice Paddies*, Remote Sensing 18(13) 2194, 2026 (canopy above about 70 cm decouples backscatter, two-pixel buffer). https://www.mdpi.com/2072-4292/18/13/2194
- Huang et al., *Rice Inundation Assessment Using Polarimetric UAVSAR Data*, Earth and Space Science 8(3), 2021 (specular water, C-band canopy limits). https://pmc.ncbi.nlm.nih.gov/articles/PMC7988656
- Nguyen et al., *Mapping Rice Seasonality in the Mekong Delta with Multi-Year Envisat ASAR WSM Data*, Remote Sensing 7, 2015 (C-band rice backscatter cycle, wind on water). https://opus.bibliothek.uni-wuerzburg.de/files/13755/Nguyen_remotesensing-07-15808.pdf
- Bonafilia et al., *Sen1Floods11*, CVPR Workshops 2020. https://openaccess.thecvf.com/content_CVPRW_2020/html/w11/Bonafilia_Sen1Floods11_A_Georeferenced_Dataset_to_Train_and_Test_Deep_Learning_CVPRW_2020_paper.html

Sentinel-1 mission:

- ESA, *Mission ends for Copernicus Sentinel-1B satellite* (anomaly 23 Dec 2021, ended 3 Aug 2022). https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Mission_ends_for_Copernicus_Sentinel-1B_satellite
- Copernicus, *From launch to images: the roadmap to Sentinel-1C operations* (launch 5 Dec 2024). https://sentinels.copernicus.eu/-/from-launch-to-images-the-roadmap-to-sentinel-1c-operations
- ESA SentiWiki, *S1 Mission* (1C operational May 2025, 1D launched 4 Nov 2025, 12-day and 6-day repeat, IW VV+VH). https://sentiwiki.copernicus.eu/web/s1-mission
- ESA, *Level-1 GRD resolutions* (IW high resolution: 10 × 10 m pixel, 20 × 22 m resolution). https://sentinel.esa.int/web/sentinel/user-guides/Sentinel-1-sar/resolutions/level-1-ground-range-detected

In-situ AWD measurement:

- WRENmedia / IRRI case study, *Smart water technique for rice* (field water tube, re-flood 3-5 cm, safe AWD at 15 cm). https://agritech.tnau.ac.in/agriculture/pdf/csa_pdf/Smart_water_technique_for_rice.pdf
- IRRI Rice Today, *Less water, no yield penalty: large-scale Philippine study confirms AWD works*, 6 Aug 2026 (25 cm perforated PVC tube, re-irrigate at 15 cm). https://ricetoday.irri.org/?p=32436
- Mascherpa et al., *SmartWT: an IoT device for the remote monitoring of water levels in rice paddies*, AIIA 2025. https://air.unimi.it/handle/2434/1218159

Radio:

- Espressif, *ESP-NOW API reference* (ESP-IDF v5.2.4): payload about 250 bytes, MAC-level delivery only, `rx_ctrl` on receive, CCMP encryption. https://docs.espressif.com/projects/esp-idf/en/v5.2.4/esp32/api-reference/network/esp_now.html

Team files used (not web sources):

- `master_dual_track_plan.md` (v2.1)
- `PRINT-GUIDE.md` sections 8, 10 and 12 (CAD v2.4), `OSCILLATOR-BOARD.md`
- `esp32_dual_track_logger.ino`
- `documentation/round2/LOGIC-NARRATIVE.md` and `AUDIT-BACKEND-SAR.md`
- `backend/agri_api.py` and `backend/space/sar.py`
