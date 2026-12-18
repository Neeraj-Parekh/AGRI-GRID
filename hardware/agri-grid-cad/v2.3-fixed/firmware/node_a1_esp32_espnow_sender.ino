/*
 * AGRI-GRID P1 — Unit 1 Hero Field Node A1 Firmware (v2.3a)
 * Target: ESP32-WROOM-32 DevKit V1 (Wet Side, inside 150x110x70 mm Field Node A1 Enclosure v2.3)
 *
 * v2.3a (19 Dec 2026, review fixes):
 *   - Reed table computed from the fitted pull-down (REED_PULLDOWN_OHMS; 1M on the
 *     AGRI-GRID PCB) so all 8 reeds decode correctly.
 *   - Last reed level held while the float sits between reeds (flag bit 3).
 *   - Only single-reed levels matched (midpoints cannot occur at 5 cm spacing).
 *
 * v2.3 Upgrades (over v2.2):
 *   - Fixed DS3231 12-hour % 12 bug: hour = (raw12 % 12) + (pm ? 12 : 0)
 *     so 12 AM = 00 and 12 PM = 12.
 *   - Upgraded Stream 1B reed-switch decoding to 3-wire potentiometer-style
 *     voltage divider (8 equal 1 kOhm rungs + 1 kOhm bottom guard across 3.3 V
 *     -> 366.7 mV steps, 183.3 mV monotonic midpoints, 8 reed positions from
 *     -20.0 cm to +15.0 cm, 5 cm apart; v2.3a holds the last level between reeds).
 *   - Added constexpr float MAGNET_WATERLINE_OFFSET_CM = 1.815f (18.15 mm float
 *     magnet-to-waterline datum offset) applied to Stream 1B depth so wt_reed_cm
 *     aligns with Stream 1A ultrasonic datum (WELL_DATUM_OFFSET_CM = 35.0f).
 *   - Added 2S2P battery voltage monitor on GPIO 39 (VN, ADC1_CH3) and pre-cal
 *     VWC % estimate + ISO-8601 timestamp in packed AgriGridPacket (66 B) so
 *     Unit 2 NodeMCU Gateway emits complete FastAPI /agri/ingest JSON directly.
 *   - Time-division multiplexes ESP-NOW Channel 1 TX AFTER all sensor reads
 *     (eliminating Wi-Fi TX RF interference on ultrasonic/ADC/oscillator reads).
 */

#include <Arduino.h>
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <Wire.h>
#include <SPI.h>
#include <SD.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include "driver/pcnt.h"

// ── Node & Wireless Configuration ──────────────────────────────────────────
static constexpr uint8_t NODE_ID        = 1;     // 1 = Hero Node A1
static constexpr uint8_t ESPNOW_CHANNEL = 1;     // Locked Channel 1 (matches NodeMCU)
// Broadcast MAC works out-of-the-box; replace with Unit 2 Gateway MAC for unicast
static uint8_t           GATEWAY_MAC[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};

// ── Pin Map (ESP32-WROOM-32, Zero Boot-Strapping Conflicts) ────────────────
static constexpr int PIN_ONEWIRE    = 4;
static constexpr int PIN_US_TRIG    = 16;   // Safe on WROOM-32 (do not use WROVER PSRAM)
static constexpr int PIN_US_ECHO    = 17;   // 2.2k / 3.3k divider from 5V ECHO -> 3.00V
static constexpr int PIN_REED_ADC   = 36;   // ADC1_CH0 (VP) + 100 nF cap + 1M pull-down (v2.3a; see REED_PULLDOWN_OHMS)
static constexpr int PIN_VBAT_ADC   = 39;   // ADC1_CH3 (VN) 100k/33k divider (2S 8.4V -> 2.08V)
static constexpr int PIN_PCNT_CH1   = 34;   // Input-only; 1k series from Pin 13 (div 256)
static constexpr int PIN_PCNT_CH2   = 35;   // Input-only; 1k series from Pin 13 (div 256)
static constexpr int PIN_EN_CH1     = 25;   // P-MOSFET high-side power-gate EN1
static constexpr int PIN_EN_CH2     = 26;   // P-MOSFET high-side power-gate EN2
static constexpr int PIN_AWD_RELAY  = 27;   // Local fallback relay (2-min demo backup)

static constexpr int     PIN_SD_CS   = 5;   // Verify SD module pulls CS HIGH at boot
static constexpr int     PIN_SD_SCK  = 18;
static constexpr int     PIN_SD_MISO = 19;
static constexpr int     PIN_SD_MOSI = 23;
static constexpr int     PIN_I2C_SDA = 21;
static constexpr int     PIN_I2C_SCL = 22;
static constexpr uint8_t DS3231_ADDR = 0x68;

static constexpr bool     EN_ACTIVE_LOW              = true;   // P-MOSFET gate LOW = ON
static constexpr bool     RELAY_ACTIVE_LOW           = true;   // Active-LOW opto-relay
static constexpr uint32_t PCNT_GATE_MS               = 250;
static constexpr uint32_t DIVIDER_RATIO              = 256;    // Physical Pin 13 on 74VHC4040
static constexpr uint32_t POWER_SETTLE_MS            = 10;
static constexpr uint8_t  REED_AVG_SAMPLES           = 16;
static constexpr float    WELL_DATUM_OFFSET_CM       = 35.0f;  // >=30 cm air above +5 cm peak
static constexpr float    MAGNET_WATERLINE_OFFSET_CM = 1.815f; // 18.15 mm float magnet-to-waterline datum offset
static constexpr float    AWD_TRIGGER_CM             = -15.0f; // IRRI Safe-AWD ON threshold
static constexpr float    AWD_RELEASE_CM             =  +5.0f; // IRRI Safe-AWD +5 cm re-flood OFF

// 2S2P 18650 Battery Divider (100 kOhm top / 33 kOhm bottom -> ratio = 4.0303)
static constexpr float    VBAT_DIVIDER_RATIO         = (100.0f + 33.0f) / 33.0f;

// Pre-calibration linear VWC placeholder for 74AC14 + 74VHC4040 (R_f = 2.2 kOhm):
// Dry soil ~16.0 MHz (0% VWC) -> Saturated clay ~11.0 MHz (50% VWC).
// Replace with empirical ASTM D2216 Test 2 regression curve after bench calibration.
static constexpr float    VWC_DRY_MHZ                = 16.0f;
static constexpr float    VWC_SAT_MHZ                = 11.0f;
static constexpr float    VWC_SAT_PCT                = 50.0f;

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
// 8 equal 1 kOhm rungs + 1 kOhm bottom guard = 9 kOhm across 3.3 V (0.37 mA):
//   - Single-reed steps: 366.7 mV (366.7 .. 2933.3 mV)
//   - Adjacent two-reed midpoints: 183.3 mV monotonic spacing
//   - 8 reed positions, -20.0 cm to +15.0 cm, 5 cm apart. Two-reed midpoints need
//     reeds about 25 mm apart; at 5 cm they do not occur (v2.3a review).
static constexpr int   REED_NUM_LEVELS      = 15;
static constexpr float REED_STEP_MV         = 3300.0f / 9.0f;       // 366.6667 mV
static constexpr float REED_HALF_STEP_MV    = REED_STEP_MV / 2.0f;  // 183.3333 mV
static constexpr float REED_MATCH_WINDOW_MV = REED_HALF_STEP_MV * 0.5f; // +/- 91.67 mV

// Ideal (unloaded) values; computeReedLevels() replaces them at boot.
static float REED_LEVEL_MV[REED_NUM_LEVELS] = {
   366.7f,  550.0f,  733.3f,  916.7f, 1100.0f,
  1283.3f, 1466.7f, 1650.0f, 1833.3f, 2016.7f,
  2200.0f, 2383.3f, 2566.7f, 2750.0f, 2933.3f
};

static constexpr float REED_LEVEL_MAG_CM[REED_NUM_LEVELS] = {
  -20.0f, -17.5f, -15.0f, -12.5f, -10.0f,
   -7.5f,  -5.0f,  -2.5f,   0.0f,  +2.5f,
   +5.0f,  +7.5f, +10.0f, +12.5f, +15.0f
};

static const char* CSV_PATH = "/agri_grid_v23.csv";
static const char* CSV_HEADER =
    "timestamp,ms,seq,t_air_C,t_water_C,us_dist_cm,wt_us_cm,reed_adc_mV,wt_reed_cm,ch1_MHz,ch2_MHz,vwc_pct,batt_v,flags";

// ── Packed ESP-NOW Telemetry Packet (66 B, Byte-Identical to Unit 2 NodeMCU) ─
typedef struct __attribute__((packed)) {
  uint8_t  node_id;        // 1 = Hero Node A1, 2 = Node B2, 3 = Node C3
  uint32_t seq;            // Monotonic packet counter
  char     ts[20];         // ISO-8601 "YYYY-MM-DDTHH:MM:SS" or "MS+0000000000"
  float    t_air_c;        // Air-column DS18B20 (deg C)
  float    t_water_c;      // Water/soil DS18B20 (deg C)
  float    us_dist_cm;     // Raw JSN-SR04T median-of-9 distance (cm), <0 = fault
  float    wt_us_cm;       // Stream 1A ultrasonic water table (cm), NAN on fault
  float    reed_mv;        // Stream 1B 3-wire reed divider ADC (mV)
  float    wt_reed_cm;     // Stream 1B datum-aligned water table (cm), NAN on fault
  float    ch1_mhz;        // Stream 2 Cartridge 1 oscillator freq (MHz)
  float    ch2_mhz;        // Stream 2 Cartridge 2 oscillator freq (MHz)
  float    vwc_pct;        // VWC estimate (%) from ch1_mhz, NAN if invalid
  float    batt_v;         // 2S2P 18650 pack voltage (V), 0.0 if unpopulated
  uint8_t  flags;          // Bit0: ultrasonic valid, Bit1: reed valid, Bit2: local relay ON, Bit3: reed level held
} AgriGridPacket;

static_assert(sizeof(AgriGridPacket) <= 250, "AgriGridPacket exceeds ESP-NOW 250B limit");

OneWire oneWire(PIN_ONEWIRE);
DallasTemperature sensors(&oneWire);

bool     g_rtcOk    = false;
bool     g_sdOk     = false;
bool     g_espNowOk = false;
bool     g_relayOn  = false;
uint32_t g_seq      = 0;

inline void setChannelPower(int pin, bool on) {
  digitalWrite(pin, (on ^ EN_ACTIVE_LOW) ? HIGH : LOW);
}

inline void setLocalRelay(bool on) {
  g_relayOn = on;
  digitalWrite(PIN_AWD_RELAY, (on ^ RELAY_ACTIVE_LOW) ? HIGH : LOW);
}

static uint8_t bcd2dec(uint8_t v) { return (uint8_t)((v >> 4) * 10 + (v & 0x0F)); }

// Fixed v2.3 DS3231 12-hour % 12 decoder: 12 AM = 00, 12 PM = 12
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

void getIsoTimestamp(char* buf, size_t len) {
  if (g_rtcOk) {
    Wire.beginTransmission(DS3231_ADDR);
    Wire.write(0x00);
    if (Wire.endTransmission(false) == 0 && Wire.requestFrom((int)DS3231_ADDR, 7) == 7) {
      uint8_t sec   = bcd2dec(Wire.read() & 0x7F);
      uint8_t min   = bcd2dec(Wire.read() & 0x7F);
      uint8_t hrReg = Wire.read();
      uint8_t hr    = decodeDs3231Hour(hrReg);
      (void)Wire.read();
      uint8_t day   = bcd2dec(Wire.read() & 0x3F);
      uint8_t mon   = bcd2dec(Wire.read() & 0x1F);
      uint16_t yr   = 2000 + bcd2dec(Wire.read());
      if (yr >= 2024 && yr <= 2099 && mon >= 1 && mon <= 12 &&
          day >= 1 && day <= 31 && hr < 24 && min < 60 && sec < 60) {
        snprintf(buf, len, "%04u-%02u-%02uT%02u:%02u:%02u", yr, mon, day, hr, min, sec);
        return;
      }
    }
  }
  snprintf(buf, len, "MS+%010lu", (unsigned long)millis());
}

bool initMicroSd() {
  SPI.begin(PIN_SD_SCK, PIN_SD_MISO, PIN_SD_MOSI, PIN_SD_CS);
  if (!SD.begin(PIN_SD_CS, SPI)) return false;
  if (!SD.exists(CSV_PATH)) {
    File f = SD.open(CSV_PATH, FILE_WRITE);
    if (!f) return false;
    f.println(CSV_HEADER);
    f.close();
  }
  return true;
}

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
  pcnt_set_filter_value(unit, 10);
  pcnt_filter_enable(unit);
  pcnt_counter_pause(unit);
  pcnt_counter_clear(unit);
}

float measureOscMHz(pcnt_unit_t unit, int enPin) {
  setChannelPower(enPin, true);
  delay(POWER_SETTLE_MS);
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

float estimateVwcPct(float freqMHz) {
  if (isnan(freqMHz) || freqMHz < 0.5f) return NAN;
  float pct = ((VWC_DRY_MHZ - freqMHz) / (VWC_DRY_MHZ - VWC_SAT_MHZ)) * VWC_SAT_PCT;
  if (pct < 0.0f) pct = 0.0f;
  if (pct > 100.0f) pct = 100.0f;
  return pct;
}

float measureUltrasonicCm(float airTempC) {
  float tUse = (isnan(airTempC) || airTempC < -20.0f || airTempC > 70.0f) ? 25.0f : airTempC;
  float c_m_s = 331.3f + 0.606f * tUse;
  float samples[9];
  int valid = 0;
  for (int i = 0; i < 9; i++) {
    digitalWrite(PIN_US_TRIG, LOW);
    delayMicroseconds(5);
    digitalWrite(PIN_US_TRIG, HIGH);
    delayMicroseconds(25);
    digitalWrite(PIN_US_TRIG, LOW);
    unsigned long dur = pulseIn(PIN_US_ECHO, HIGH, 25000UL);
    if (dur > 100 && dur < 20000) {
      float d = ((float)dur * 1e-6f * c_m_s * 100.0f) / 2.0f;
      if (d >= 20.0f && d <= 150.0f) samples[valid++] = d;
    }
    delay(100);
  }
  if (valid == 0) return -1.0f;
  for (int i = 1; i < valid; i++) {
    float key = samples[i];
    int j = i - 1;
    while (j >= 0 && samples[j] > key) { samples[j + 1] = samples[j]; j--; }
    samples[j + 1] = key;
  }
  return samples[valid / 2];
}

float readReedLadderMv() {
  uint32_t sum = 0;
  for (uint8_t i = 0; i < REED_AVG_SAMPLES; i++) {
    sum += analogReadMilliVolts(PIN_REED_ADC);
    delay(2);
  }
  return (float)sum / (float)REED_AVG_SAMPLES;
}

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

  if (bestErr > REED_MATCH_WINDOW_MV) return NAN;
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

float readBatteryVoltage() {
  uint32_t sum = 0;
  for (uint8_t i = 0; i < 8; i++) {
    sum += analogReadMilliVolts(PIN_VBAT_ADC);
    delay(1);
  }
  float mv = (float)sum / 8.0f;
  if (mv < 100.0f) return 0.0f; // Divider unpopulated
  return (mv / 1000.0f) * VBAT_DIVIDER_RATIO;
}

bool initEspNow() {
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  esp_wifi_set_promiscuous(true);
  esp_wifi_set_channel(ESPNOW_CHANNEL, WIFI_SECOND_CHAN_NONE);
  esp_wifi_set_promiscuous(false);
  if (esp_now_init() != ESP_OK) return false;
  esp_now_peer_info_t peer = {};
  memcpy(peer.peer_addr, GATEWAY_MAC, 6);
  peer.channel = ESPNOW_CHANNEL;
  peer.encrypt = false;
  return (esp_now_add_peer(&peer) == ESP_OK);
}

void setup() {
  computeReedLevels();   // v2.3a: table matches the fitted pull-down
  Serial.begin(115200);
  delay(200);

  setChannelPower(PIN_EN_CH1, false);
  setChannelPower(PIN_EN_CH2, false);
  setLocalRelay(false);
  pinMode(PIN_US_TRIG, OUTPUT);
  pinMode(PIN_US_ECHO, INPUT);
  pinMode(PIN_EN_CH1, OUTPUT);
  pinMode(PIN_EN_CH2, OUTPUT);
  pinMode(PIN_AWD_RELAY, OUTPUT);
  digitalWrite(PIN_US_TRIG, LOW);

  analogReadResolution(12);
  analogSetPinAttenuation(PIN_REED_ADC, ADC_11db);
  analogSetPinAttenuation(PIN_VBAT_ADC, ADC_11db);

  sensors.begin();
  setupPcnt(PCNT_UNIT_0, PIN_PCNT_CH1);
  setupPcnt(PCNT_UNIT_1, PIN_PCNT_CH2);

  g_rtcOk    = initDs3231();
  g_sdOk     = initMicroSd();
  g_espNowOk = initEspNow();

  Serial.printf(
    "# HERO NODE A1 v2.3 | MAC=%s | CH=%u | ESPNOW=%s | RTC=%s | SD=%s | MAG_OFF=+%.3fcm\n",
    WiFi.macAddress().c_str(), ESPNOW_CHANNEL,
    g_espNowOk ? "OK" : "FAIL", g_rtcOk ? "OK" : "MS",
    g_sdOk ? "OK" : "SERIAL", MAGNET_WATERLINE_OFFSET_CM);
  Serial.println(CSV_HEADER);
}

void loop() {
  // 1. Sample ALL sensors BEFORE Wi-Fi/ESP-NOW TX (time-division multiplex)
  sensors.requestTemperatures();
  float tAir     = sensors.getTempCByIndex(0);
  float tWater   = sensors.getTempCByIndex(1);
  float usCm     = measureUltrasonicCm(tAir);
  float wtUsCm   = (usCm >= 20.0f) ? (WELL_DATUM_OFFSET_CM - usCm) : NAN;
  float reedMv   = readReedLadderMv();
  bool  reedHeld = false;
  float wtReedCm = decodeReedWithHold(reedMv, &reedHeld);
  float f1MHz    = measureOscMHz(PCNT_UNIT_0, PIN_EN_CH1);
  float f2MHz    = measureOscMHz(PCNT_UNIT_1, PIN_EN_CH2);
  float vwcPct   = estimateVwcPct(f1MHz);
  float battV    = readBatteryVoltage();

  uint8_t flags = 0;
  if (usCm >= 20.0f && !isnan(wtUsCm)) flags |= 0x01;
  if (!isnan(wtReedCm))                flags |= 0x02;
  if (reedHeld)                        flags |= 0x08;   // v2.3a: held between reeds

  // Local fallback relay logic (prefers Stream 1A ultrasonic, falls back to Stream 1B reed)
  float activeWt = (flags & 0x01) ? wtUsCm : ((flags & 0x02) ? wtReedCm : NAN);
  if (!isnan(activeWt)) {
    if (!g_relayOn && activeWt <= AWD_TRIGGER_CM) setLocalRelay(true);
    else if (g_relayOn && activeWt >= AWD_RELEASE_CM) setLocalRelay(false);
  } else {
    setLocalRelay(false);
  }
  if (g_relayOn) flags |= 0x04;

  char tsBuf[20];
  getIsoTimestamp(tsBuf, sizeof(tsBuf));

  // 2. Transmit packed telemetry packet to Unit 2 Farmhouse Pump Gateway
  AgriGridPacket pkt = {};
  pkt.node_id    = NODE_ID;
  pkt.seq        = ++g_seq;
  strncpy(pkt.ts, tsBuf, sizeof(pkt.ts) - 1);
  pkt.ts[sizeof(pkt.ts) - 1] = '\0';
  pkt.t_air_c    = tAir;
  pkt.t_water_c  = tWater;
  pkt.us_dist_cm = usCm;
  pkt.wt_us_cm   = wtUsCm;
  pkt.reed_mv    = reedMv;
  pkt.wt_reed_cm = wtReedCm;
  pkt.ch1_mhz    = f1MHz;
  pkt.ch2_mhz    = f2MHz;
  pkt.vwc_pct    = vwcPct;
  pkt.batt_v     = battV;
  pkt.flags      = flags;

  if (g_espNowOk) {
    esp_now_send(GATEWAY_MAC, reinterpret_cast<uint8_t*>(&pkt), sizeof(pkt));
  }

  // 3. Log offline CSV + Serial
  char line[224];
  snprintf(line, sizeof(line),
           "%s,%lu,%lu,%.2f,%.2f,%.2f,%.2f,%.1f,%.3f,%.4f,%.4f,%.1f,%.2f,%u",
           tsBuf, (unsigned long)millis(), (unsigned long)pkt.seq,
           tAir, tWater, usCm, wtUsCm, reedMv, wtReedCm, f1MHz, f2MHz, vwcPct, battV, flags);
  Serial.println(line);
  if (g_sdOk) {
    File f = SD.open(CSV_PATH, FILE_APPEND);
    if (f) { f.println(line); f.close(); }
  }

  delay(2500);
}
