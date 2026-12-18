/*
 * AGRI-GRID P1 — Unified Dual-Track Logger Firmware (v2.3a)
 * Target: ESP32-WROOM-32 DevKit V1 (Battery-Powered Offline Calibration & 24h Finals Soak)
 *
 * v2.3a (19 Dec 2026, review fixes):
 *   - Reed table computed from the fitted pull-down (REED_PULLDOWN_OHMS; 1M on the
 *     AGRI-GRID PCB) so all 8 reeds decode correctly.
 *   - Last reed level held while the float sits between reeds.
 *   - Only single-reed levels matched (midpoints cannot occur at 5 cm spacing).
 *
 * v2.3 Hardware & Firmware Upgrades (over v2.2):
 *   - Fixed DS3231 12-hour mode decoding bug: when bit 6 (0x40) is set,
 *     computes hour = (raw12 % 12) + (pm ? 12 : 0) so 12 AM = 00 and 12 PM = 12.
 *   - Upgraded Stream 1B reed-switch ladder on GPIO 36 (VP) to a 3-wire
 *     potentiometer-style voltage divider (8 equal 1 kOhm rungs + 1 kOhm bottom
 *     guard = 9 kOhm across 3.3 V -> 366.7 mV single-reed steps, 183.3 mV
 *     monotonic midpoints when two adjacent reeds close via 10 kOhm branch
 *     averaging resistors -> 15 discrete levels from -20.0 cm to +15.0 cm at
 *     2.5 cm resolution, plus 100 kOhm wiper pull-down + 100 nF filter cap).
 *   - Added constexpr float MAGNET_WATERLINE_OFFSET_CM = 1.815f (18.15 mm float
 *     magnet-to-waterline datum offset: 21.85 mm draft - 3.70 mm magnet center)
 *     and applied it to Stream 1B depth so wt_reed_cm aligns with Stream 1A
 *     ultrasonic datum (WELL_DATUM_OFFSET_CM = 35.0f).
 *   - Automatic Stream 1B fail-safe fallback in updateAwdRelay() when ultrasonic
 *     is unavailable, with fail-safe OFF if both sensors fault.
 *   - Updated CSV log to /agri_grid_v23.csv including both wt_us_cm & wt_reed_cm.
 *
 * Verified Clean Pin Map & Signal Conditioning (Zero Boot-Strapping Pin Conflicts):
 *   GPIO 4          : 2x Waterproof DS18B20 on shared 1-Wire bus (4.7k pull-up)
 *                     Index 0 = Air-Column Temp (for ultrasonic c(T_air))
 *                     Index 1 = Water / Soil Temp
 *   GPIO 16 / 17    : JSN-SR04T-2.0 TRIG / ECHO
 *                     - 5V VCC from 5V synchronous buck with 100 uF + 100 nF decoupling.
 *                     - 2.2k (series) / 3.3k (to GND) voltage divider on ECHO ->
 *                       5.0V * 3.3/(2.2+3.3) = 3.00V safe for ESP32 GPIO 17!
 *                     - >= 30 cm ultrasonic air clearance above peak water (+5 cm).
 *                     - >= 20 us trigger, 100 ms reverb guard, median-of-9 filter.
 *   GPIO 36 (VP)    : Stream 1B 3-Wire Potentiometer-Style 8-Reed Divider (ADC1, 12-bit)
 *                     - 3.3V -> 1k -> N8..N1 -> 1k -> GND (9 kOhm total, 0.37 mA)
 *                     - 100 nF filter cap + 100 kOhm pull-down to GND + 16-sample avg.
 *   GPIO 34 / 35    : Stream 2 PCNT Ch1 / Ch2 (input-only)
 *                     - 33-100 ohm series damping resistor from 74AC14 output to
 *                       74VHC4040 (or 74HC4040 capped <= 8 MHz) CP (Pin 10).
 *                     - 1k series protection resistor from divider physical Pin 13
 *                       (Q8, div 256) to ESP32 GPIO 34 / 35.
 *   GPIO 25 / 26    : Stream 2 Power-Gate EN1 / EN2 -> P-MOSFET high-side switch
 *                     (EN_ACTIVE_LOW = true; 10k gate pull-up to 3.3V, 10k rail
 *                     bleed to GND, 10 ms startup settle before 250 ms PCNT gate).
 *   GPIO 27         : AWD Pump / Valve Relay Output (IRRI hysteresis controlled).
 *   GPIO 5,18,19,23 : MicroSD (VSPI: CS=5, SCK=18, MISO=19, MOSI=23).
 *   GPIO 21, 22     : DS3231 RTC / FDC2214 (I2C: SDA=21, SCL=22).
 */

#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <SD.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include "driver/pcnt.h"

// ── Pin Definitions ────────────────────────────────────────────────────────
static constexpr int PIN_ONEWIRE    = 4;
static constexpr int PIN_US_TRIG    = 16;
static constexpr int PIN_US_ECHO    = 17;   // 2.2k / 3.3k divider from 5V ECHO -> 3.00V
static constexpr int PIN_REED_ADC   = 36;   // ADC1_CH0 (VP) + 100 nF cap + 1M pull-down (v2.3a; see REED_PULLDOWN_OHMS)
static constexpr int PIN_PCNT_CH1   = 34;   // Input-only; 1k series from Pin 13 (div 256)
static constexpr int PIN_PCNT_CH2   = 35;   // Input-only; 1k series from Pin 13 (div 256)
static constexpr int PIN_EN_CH1     = 25;   // P-MOSFET high-side power-gate EN1
static constexpr int PIN_EN_CH2     = 26;   // P-MOSFET high-side power-gate EN2
static constexpr int PIN_AWD_RELAY  = 27;   // AWD irrigation pump/valve relay

// VSPI MicroSD Pins
static constexpr int PIN_SD_CS      = 5;
static constexpr int PIN_SD_SCK     = 18;
static constexpr int PIN_SD_MISO    = 19;
static constexpr int PIN_SD_MOSI    = 23;

// I2C DS3231 RTC Pins
static constexpr int     PIN_I2C_SDA = 21;
static constexpr int     PIN_I2C_SCL = 22;
static constexpr uint8_t DS3231_ADDR = 0x68;

// ── Polarity & Control Configuration ───────────────────────────────────────
// true = P-MOSFET high-side switch (GPIO LOW = ON, HIGH = OFF)
static constexpr bool     EN_ACTIVE_LOW    = true;
// true = standard active-LOW 5V opto-relay module (set false for active-HIGH MOSFET)
static constexpr bool     RELAY_ACTIVE_LOW = true;

static constexpr uint32_t PCNT_GATE_MS     = 250;    // 250 ms hardware counting window
static constexpr uint32_t DIVIDER_RATIO    = 256;    // 74VHC4040 / 74HC4040 physical Pin 13 (Q8)
static constexpr uint32_t POWER_SETTLE_MS  = 10;     // Oscillator rail settle before PCNT gate
static constexpr uint8_t  REED_AVG_SAMPLES = 16;     // 16-sample averaging (+ 100 nF RC filter)

// ── Stream 1A & Stream 1B Datum Alignment & IRRI Safe-AWD Thresholds ───────
// Transducer mounted >= 35.0 cm above soil surface (0.0 cm datum) -> >= 30.0 cm
// air clearance above +5.0 cm peak flood water.
static constexpr float WELL_DATUM_OFFSET_CM       = 35.0f;
// Track 1B hollow float: 21.85 mm submerged draft - 3.70 mm magnet center = 18.15 mm.
// Magnet sits 1.815 cm BELOW the water surface -> add +1.815 cm to magnet elevation
// so Stream 1B depth aligns with Stream 1A ultrasonic water-surface datum.
static constexpr float MAGNET_WATERLINE_OFFSET_CM = 1.815f;

// IRRI Safe-AWD hysteresis thresholds (cm relative to soil surface = 0.0 cm)
static constexpr float AWD_TRIGGER_CM             = -15.0f; // Trigger irrigation when WT <= -15.0 cm
static constexpr float AWD_RELEASE_CM             =  +5.0f; // Release after IRRI +5.0 cm re-flood

// v2.3a fix 1: the wiper's pull-down resistor loads the ladder. Set this to the resistor
// actually fitted. 1M (AGRI-GRID PCB and perfboard) keeps every level within about 1% of
// ideal. 100k (original v2.3 wiring) pulls the levels down by up to 290 mV, enough to
// decode reeds 3-8 two levels low, so the table is now computed from the real network.
static constexpr float REED_PULLDOWN_OHMS = 1000000.0f;
static constexpr float REED_RUNG_OHMS     = 1000.0f;
static constexpr float REED_BRANCH_OHMS   = 10000.0f;
// v2.3a fix 2: reeds are 5 cm apart and each one closes only within about 6 mm of the
// float magnet, so between reeds the ladder reads open (wiper near 0 V). Below this
// voltage the ladder counts as open and the last decoded level is held (flag bit 3).
static constexpr float REED_OPEN_MV       = 150.0f;
// Two-reed midpoints cannot happen with reeds 5 cm apart, and with a 100k pull-down they
// sit only ~36 mV from a single-reed level. Matching single-reed levels only keeps the
// decode robust to ADC noise. Set true only if reeds are moved to about 25 mm spacing.
static constexpr bool  REED_USE_MIDPOINTS = false;

// ── Stream 1B 3-Wire Potentiometer-Style Reed Divider Lookup Table ─────────
// 8 equal 1 kOhm rungs + 1 kOhm bottom guard = 9 kOhm total across 3.3 V (0.37 mA):
//   - Single reed k (k=1..8): V_k = (k / 9) * 3300 mV -> 366.7 mV steps
//   - Adjacent pair (k, k+1): V_mid = ((k + 0.5) / 9) * 3300 mV -> 183.3 mV midpoints
//   - 8 reed positions, -20.0 cm to +15.0 cm, 5 cm apart. Two-reed midpoints need
//     reeds about 25 mm apart; at 5 cm they do not occur (v2.3a review).
static constexpr int   REED_NUM_LEVELS      = 15;
static constexpr float REED_STEP_MV         = 3300.0f / 9.0f;   // 366.6667 mV
static constexpr float REED_HALF_STEP_MV    = REED_STEP_MV / 2.0f; // 183.3333 mV
static constexpr float REED_MATCH_WINDOW_MV = REED_HALF_STEP_MV * 0.5f; // +/- 91.67 mV

// Ideal (unloaded) values; computeReedLevels() replaces them at boot.
static float REED_LEVEL_MV[REED_NUM_LEVELS] = {
   366.7f,  // L00: Reed 1         (-20.0 cm magnet -> -18.185 cm water)
   550.0f,  // L01: Reed 1 + 2     (-17.5 cm magnet -> -15.685 cm water)
   733.3f,  // L02: Reed 2         (-15.0 cm magnet -> -13.185 cm water)
   916.7f,  // L03: Reed 2 + 3     (-12.5 cm magnet -> -10.685 cm water)
  1100.0f,  // L04: Reed 3         (-10.0 cm magnet ->  -8.185 cm water)
  1283.3f,  // L05: Reed 3 + 4     ( -7.5 cm magnet ->  -5.685 cm water)
  1466.7f,  // L06: Reed 4         ( -5.0 cm magnet ->  -3.185 cm water)
  1650.0f,  // L07: Reed 4 + 5     ( -2.5 cm magnet ->  -0.685 cm water)
  1833.3f,  // L08: Reed 5         (  0.0 cm magnet ->  +1.815 cm water)
  2016.7f,  // L09: Reed 5 + 6     ( +2.5 cm magnet ->  +4.315 cm water)
  2200.0f,  // L10: Reed 6         ( +5.0 cm magnet ->  +6.815 cm water)
  2383.3f,  // L11: Reed 6 + 7     ( +7.5 cm magnet ->  +9.315 cm water)
  2566.7f,  // L12: Reed 7         (+10.0 cm magnet -> +11.815 cm water)
  2750.0f,  // L13: Reed 7 + 8     (+12.5 cm magnet -> +14.315 cm water)
  2933.3f   // L14: Reed 8         (+15.0 cm magnet -> +16.815 cm water)
};

static constexpr float REED_LEVEL_MAG_CM[REED_NUM_LEVELS] = {
  -20.0f, -17.5f, -15.0f, -12.5f, -10.0f,
   -7.5f,  -5.0f,  -2.5f,   0.0f,  +2.5f,
   +5.0f,  +7.5f, +10.0f, +12.5f, +15.0f
};

static const char* CSV_PATH   = "/agri_grid_v23.csv";
static const char* CSV_HEADER =
  "timestamp,ms,t_air_C,t_water_C,us_dist_cm,wt_us_cm,reed_adc_mV,wt_reed_cm,ch1_MHz,ch2_MHz,awd_relay";

OneWire oneWire(PIN_ONEWIRE);
DallasTemperature sensors(&oneWire);

bool rtcPresent  = false;
bool sdPresent   = false;
bool awdRelayOn  = false;

// ── Power-Gate & Relay Helpers ─────────────────────────────────────────────
inline void setChannelPower(int enPin, bool enable) {
  digitalWrite(enPin, (enable ^ EN_ACTIVE_LOW) ? HIGH : LOW);
}

inline void setAwdRelay(bool enable) {
  awdRelayOn = enable;
  digitalWrite(PIN_AWD_RELAY, (enable ^ RELAY_ACTIVE_LOW) ? HIGH : LOW);
}

// ── DS3231 RTC Helpers (Direct I2C, Zero External RTC Lib Dependency) ──────
static uint8_t bcd2dec(uint8_t v) {
  return (uint8_t)((v >> 4) * 10 + (v & 0x0F));
}

// Properly decodes DS3231 hours register in both 12-hour (bit 6 = 1) and 24-hour modes.
// In 12-hour mode: 12 AM -> 0, 1..11 AM -> 1..11, 12 PM -> 12, 1..11 PM -> 13..23.
static uint8_t decodeDs3231Hour(uint8_t hrReg) {
  if (hrReg & 0x40) {
    uint8_t raw12 = bcd2dec(hrReg & 0x1F);
    bool pm = (hrReg & 0x20) != 0;
    return (uint8_t)((raw12 % 12) + (pm ? 12 : 0));
  }
  return bcd2dec(hrReg & 0x3F);
}

bool initDs3231() {
  Wire.begin(PIN_I2C_SDA, PIN_I2C_SCL);
  Wire.beginTransmission(DS3231_ADDR);
  return (Wire.endTransmission() == 0);
}

// Formats ISO-8601 timestamp "YYYY-MM-DDTHH:MM:SS" or graceful "MS+<millis>" fallback
void getIsoTimestamp(char* outBuf, size_t bufLen) {
  if (rtcPresent) {
    Wire.beginTransmission(DS3231_ADDR);
    Wire.write(0x00);
    if (Wire.endTransmission(false) == 0 && Wire.requestFrom((int)DS3231_ADDR, 7) == 7) {
      uint8_t sec   = bcd2dec(Wire.read() & 0x7F);
      uint8_t min   = bcd2dec(Wire.read() & 0x7F);
      uint8_t hrReg = Wire.read();
      uint8_t hour  = decodeDs3231Hour(hrReg);
      (void)Wire.read(); // day-of-week
      uint8_t day   = bcd2dec(Wire.read() & 0x3F);
      uint8_t month = bcd2dec(Wire.read() & 0x1F);
      uint16_t year = 2000 + bcd2dec(Wire.read());

      if (year >= 2024 && year <= 2099 && month >= 1 && month <= 12 &&
          day >= 1 && day <= 31 && hour < 24 && min < 60 && sec < 60) {
        snprintf(outBuf, bufLen, "%04u-%02u-%02uT%02u:%02u:%02u",
                 year, month, day, hour, min, sec);
        return;
      }
    }
  }
  snprintf(outBuf, bufLen, "MS+%010lu", (unsigned long)millis());
}

// ── MicroSD VSPI Logger Helpers ────────────────────────────────────────────
bool initMicroSd() {
  SPI.begin(PIN_SD_SCK, PIN_SD_MISO, PIN_SD_MOSI, PIN_SD_CS);
  if (!SD.begin(PIN_SD_CS, SPI)) {
    return false;
  }
  if (!SD.exists(CSV_PATH)) {
    File f = SD.open(CSV_PATH, FILE_WRITE);
    if (!f) return false;
    f.println(CSV_HEADER);
    f.close();
  }
  return true;
}

bool appendCsvLine(const char* line) {
  if (!sdPresent) return false;
  File f = SD.open(CSV_PATH, FILE_APPEND);
  if (!f) {
    return false;
  }
  f.println(line);
  f.close();
  return true;
}

// ── Hardware PCNT Setup ────────────────────────────────────────────────────
void setupPcnt(pcnt_unit_t unit, int gpio) {
  pcnt_config_t cfg = {};
  cfg.pulse_gpio_num = gpio;
  cfg.ctrl_gpio_num  = PCNT_PIN_NOT_USED;
  cfg.channel        = PCNT_CHANNEL_0;
  cfg.unit           = unit;
  cfg.pos_mode       = PCNT_COUNT_INC;
  cfg.neg_mode       = PCNT_COUNT_DIS;
  cfg.lctrl_mode     = PCNT_MODE_KEEP;
  cfg.hctrl_mode     = PCNT_MODE_KEEP;
  cfg.counter_h_lim  = 32767;
  cfg.counter_l_lim  = 0;
  pcnt_unit_config(&cfg);
  pcnt_set_filter_value(unit, 10); // Reject <125 ns glitches
  pcnt_filter_enable(unit);
  pcnt_counter_pause(unit);
  pcnt_counter_clear(unit);
}

// Measures divided frequency on one P-MOSFET power-gated cartridge (zero cross-talk)
float measureOscMHz(pcnt_unit_t unit, int enPin) {
  setChannelPower(enPin, true);
  delay(POWER_SETTLE_MS); // Mandatory 10 ms high-side switch & oscillator settle

  pcnt_counter_clear(unit);
  pcnt_counter_resume(unit);
  delay(PCNT_GATE_MS);
  pcnt_counter_pause(unit);

  int16_t count = 0;
  pcnt_get_counter_value(unit, &count);
  setChannelPower(enPin, false);

  float freq_div_hz = (float)count * (1000.0f / (float)PCNT_GATE_MS);
  return (freq_div_hz * (float)DIVIDER_RATIO) / 1.0e6f;
}

// ── Ultrasonic Median-of-9 with Air-Column c(T_air) & 100 ms Reverb Guard ──
float measureUltrasonicCm(float airTempC) {
  float tUse = (isnan(airTempC) || airTempC < -20.0f || airTempC > 70.0f) ? 25.0f : airTempC;
  float c_m_s = 331.3f + 0.606f * tUse;
  float samples[9];
  int valid = 0;

  for (int i = 0; i < 9; i++) {
    digitalWrite(PIN_US_TRIG, LOW);
    delayMicroseconds(5);
    digitalWrite(PIN_US_TRIG, HIGH);
    delayMicroseconds(25); // >= 20 us required for JSN-SR04T-2.0
    digitalWrite(PIN_US_TRIG, LOW);

    unsigned long dur = pulseIn(PIN_US_ECHO, HIGH, 25000UL);
    if (dur > 100 && dur < 20000) {
      float dist_cm = ((float)dur * 1e-6f * c_m_s * 100.0f) / 2.0f;
      // Reject blind-zone (<20 cm) and out-of-well (>150 cm) echoes
      if (dist_cm >= 20.0f && dist_cm <= 150.0f) {
        samples[valid++] = dist_cm;
      }
    }
    delay(100); // >= 100 ms reverberation decay inside 110 mm PVC pipe
  }

  if (valid == 0) return -1.0f;
  for (int i = 1; i < valid; i++) {
    float key = samples[i];
    int j = i - 1;
    while (j >= 0 && samples[j] > key) {
      samples[j + 1] = samples[j];
      j--;
    }
    samples[j + 1] = key;
  }
  return samples[valid / 2];
}

// ── 16-Sample Averaged 3-Wire Reed Divider Readout & Datum-Aligned Decode ──
float readReedLadderMv() {
  uint32_t mvSum = 0;
  for (uint8_t i = 0; i < REED_AVG_SAMPLES; i++) {
    mvSum += analogReadMilliVolts(PIN_REED_ADC);
    delay(2);
  }
  return (float)mvSum / (float)REED_AVG_SAMPLES;
}

// Maps 3-wire potentiometer divider voltage (mV) to datum-aligned water table (cm).
// Returns NAN if wiper is open-circuit (<275 mV) or shorted to rail (>3025 mV).
float decodeReedWaterTableCm(float reedMv) {
  if (isnan(reedMv) ||
      reedMv < (REED_LEVEL_MV[0] - REED_MATCH_WINDOW_MV) ||
      reedMv > (REED_LEVEL_MV[REED_NUM_LEVELS - 1] + REED_MATCH_WINDOW_MV)) {
    return NAN;
  }

  int bestIdx = 0;
  float bestErr = fabsf(reedMv - REED_LEVEL_MV[0]);
  for (int i = 1; i < REED_NUM_LEVELS; i++) {
    if (!REED_USE_MIDPOINTS && (i % 2) == 1) continue;
    float err = fabsf(reedMv - REED_LEVEL_MV[i]);
    if (err < bestErr) {
      bestErr = err;
      bestIdx = i;
    }
  }

  if (bestErr > REED_MATCH_WINDOW_MV) {
    return NAN;
  }
  // Apply +1.815 cm magnet-to-waterline offset to align with Stream 1A datum
  return REED_LEVEL_MAG_CM[bestIdx] + MAGNET_WATERLINE_OFFSET_CM;
}

// Thevenin model of each tap k (k = 1..8): V = 3300 * k / 9 mV,
// R = rung * k * (9 - k) / 9 + branch. Even entries are one closed reed,
// odd entries two neighbouring reeds (rare with 5 cm spacing, kept for completeness).
void computeReedLevels() {
  for (int i = 0; i < REED_NUM_LEVELS; i++) {
    float num = 0.0f;
    float den = 1.0f / REED_PULLDOWN_OHMS;
    int kA = i / 2 + 1;
    int nReeds = (i % 2 == 0) ? 1 : 2;
    for (int r = 0; r < nReeds; r++) {
      int k = kA + r;
      float vTap = 3300.0f * (float)k / 9.0f;
      float rTh  = REED_RUNG_OHMS * (float)k * (float)(9 - k) / 9.0f + REED_BRANCH_OHMS;
      num += vTap / rTh;
      den += 1.0f / rTh;
    }
    REED_LEVEL_MV[i] = num / den;
  }
}

static float g_lastReedCm = NAN;

// Decode, and hold the last good level while the float sits between two reeds.
// A reading that is neither a valid level nor "open" is a fault and returns NAN.
float decodeReedWithHold(float reedMv, bool* held) {
  *held = false;
  float cm = decodeReedWaterTableCm(reedMv);
  if (!isnan(cm)) {
    g_lastReedCm = cm;
    return cm;
  }
  if (!isnan(reedMv) && reedMv < REED_OPEN_MV && !isnan(g_lastReedCm)) {
    *held = true;
    return g_lastReedCm;
  }
  return NAN;
}

// ── AWD Hysteresis Relay Controller (GPIO 27) with Stream 1B Fail-Safe ─────
// Primary: Stream 1A ultrasonic wtUsCm. Fallback: Stream 1B reed wtReedCm.
// Turns pump ON when WT <= -15.0 cm, holds ON until WT >= +5.0 cm (IRRI AWD).
// Dual-sensor fault forces relay OFF for fail-safe operation.
void updateAwdRelay(float usDistCm, float wtUsCm, float wtReedCm) {
  float activeWt = NAN;
  if (usDistCm >= 20.0f && !isnan(wtUsCm)) {
    activeWt = wtUsCm;
  } else if (!isnan(wtReedCm)) {
    activeWt = wtReedCm;
  }

  if (isnan(activeWt)) {
    setAwdRelay(false);
    return;
  }
  if (!awdRelayOn && activeWt <= AWD_TRIGGER_CM) {
    setAwdRelay(true);
  } else if (awdRelayOn && activeWt >= AWD_RELEASE_CM) {
    setAwdRelay(false);
  }
}

void setup() {
  computeReedLevels();   // v2.3a: table matches the fitted pull-down
  Serial.begin(115200);
  delay(200);

  // Pre-drive OFF state before configuring OUTPUT to avoid boot power glitches
  setChannelPower(PIN_EN_CH1, false);
  setChannelPower(PIN_EN_CH2, false);
  setAwdRelay(false);

  pinMode(PIN_US_TRIG, OUTPUT);
  pinMode(PIN_US_ECHO, INPUT);
  pinMode(PIN_EN_CH1, OUTPUT);
  pinMode(PIN_EN_CH2, OUTPUT);
  pinMode(PIN_AWD_RELAY, OUTPUT);
  digitalWrite(PIN_US_TRIG, LOW);
  setChannelPower(PIN_EN_CH1, false);
  setChannelPower(PIN_EN_CH2, false);
  setAwdRelay(false);

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_REED_ADC, ADC_11db);

  sensors.begin();
  setupPcnt(PCNT_UNIT_0, PIN_PCNT_CH1);
  setupPcnt(PCNT_UNIT_1, PIN_PCNT_CH2);

  rtcPresent = initDs3231();
  sdPresent  = initMicroSd();

  Serial.printf(
    "# AGRI-GRID P1 v2.3 | RTC=%s | SD=%s | EN_ACTIVE_LOW=%d | MAG_OFF=+%.3fcm | AWD_TRIG=%.1fcm | AWD_REL=%.1fcm\n",
    rtcPresent ? "OK" : "FALLBACK_MS",
    sdPresent  ? "OK" : "SERIAL_ONLY",
    EN_ACTIVE_LOW ? 1 : 0,
    MAGNET_WATERLINE_OFFSET_CM,
    AWD_TRIGGER_CM,
    AWD_RELEASE_CM);
  Serial.println(CSV_HEADER);
}

void loop() {
  sensors.requestTemperatures();
  float tAir   = sensors.getTempCByIndex(0);
  float tWater = sensors.getTempCByIndex(1);

  float usCm     = measureUltrasonicCm(tAir);
  float wtUsCm   = (usCm >= 20.0f) ? (WELL_DATUM_OFFSET_CM - usCm) : NAN;
  float reedMv   = readReedLadderMv();
  bool  reedHeld = false;
  float wtReedCm = decodeReedWithHold(reedMv, &reedHeld);

  updateAwdRelay(usCm, wtUsCm, wtReedCm);

  float f1MHz = measureOscMHz(PCNT_UNIT_0, PIN_EN_CH1);
  float f2MHz = measureOscMHz(PCNT_UNIT_1, PIN_EN_CH2);

  char tsBuf[24];
  getIsoTimestamp(tsBuf, sizeof(tsBuf));

  char csvLine[192];
  snprintf(csvLine, sizeof(csvLine),
           "%s,%lu,%.2f,%.2f,%.2f,%.2f,%.1f,%.3f,%.4f,%.4f,%d",
           tsBuf, (unsigned long)millis(), tAir, tWater, usCm, wtUsCm,
           reedMv, wtReedCm, f1MHz, f2MHz, awdRelayOn ? 1 : 0);

  Serial.println(csvLine);
  if (sdPresent && !appendCsvLine(csvLine)) {
    Serial.println("# WARN: MicroSD append failed; continuing on Serial");
  }

  delay(2000);
}
