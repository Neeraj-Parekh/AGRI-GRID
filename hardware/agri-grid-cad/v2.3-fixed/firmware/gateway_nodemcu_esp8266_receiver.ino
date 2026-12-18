/*
 * AGRI-GRID P1 — Unit 2 Farmhouse Pump Gateway Firmware (v2.3)
 * Target: NodeMCU (ESP8266) inside Box 1 grey shell (230V AC PCB PHYSICALLY REMOVED)
 *
 * Role in 2-Unit Wireless Split (Dual-Track v2.3):
 *   1. Receives packed 66-byte ESP-NOW telemetry structs on Wi-Fi Channel 1 from
 *      Unit 1 (Hero Field Node A1 ESP32) and optional Unit 3 (Nodes B2 / C3).
 *   2. Switches the 12V DC irrigation pump via 5V optocoupled relay on D1 (GPIO5)
 *      with active-LOW boot safety (JD-VCC=5V, VCC=3.3V, 10k pull-up on D1,
 *      1N4007 flyback diode across 12V pump terminals).
 *   3. Enforces IRRI Safe-AWD hysteresis (-15.0 cm ON -> +5.0 cm OFF) using
 *      Stream 1A ultrasonic (wt_us_cm) with automatic Stream 1B reed fallback
 *      (wt_reed_cm), AND a mandatory 30-second dead-man pump-OFF watchdog if
 *      Hero Node A1 stops reporting.
 *   4. Emits clean, RFC-8259-valid single-line JSON over USB Serial (115200 baud)
 *      matching FastAPI /agri/ingest exact schema:
 *        node_id, ts, wt_us_cm, wt_reed_cm, vwc_mhz, vwc_pct, temp_c,
 *        pump_on, watchdog_ok, batt_v, rssi
 */

#include <Arduino.h>
#include <ESP8266WiFi.h>
#include <math.h>
extern "C" {
  #include <espnow.h>
  #include <user_interface.h>
}

// ── Pin & Safety Configuration ─────────────────────────────────────────────
static constexpr uint8_t  PIN_PUMP_RELAY   = D1;       // GPIO5 (stays safe at boot)
static constexpr bool     RELAY_ACTIVE_LOW = true;     // Standard 5V opto-relay module
static constexpr uint8_t  ESPNOW_CHANNEL   = 1;        // Locked Channel 1 (ESP32 <-> ESP8266)
static constexpr uint32_t WATCHDOG_MS      = 30000UL;  // 30 s dead-man pump-OFF timeout

// IRRI Safe-AWD thresholds (cm relative to soil surface = 0.0 cm)
static constexpr float    AWD_PUMP_ON_CM   = -15.0f;   // Start irrigation at -15.0 cm
static constexpr float    AWD_PUMP_OFF_CM  =  +5.0f;   // Stop irrigation at +5.0 cm ponding

// ── Packed ESP-NOW Telemetry Packet (66 B, Byte-Identical to Unit 1 ESP32) ─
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
  float    batt_v;         // 2S2P 18650 pack voltage (V)
  uint8_t  flags;          // Bit0: ultrasonic valid, Bit1: reed valid, Bit2: local relay ON, Bit3: reed level held (v2.3a)
} AgriGridPacket;

static_assert(sizeof(AgriGridPacket) <= 250, "AgriGridPacket exceeds ESP-NOW 250B limit");

volatile bool  g_packetReady = false;
AgriGridPacket g_rxPkt       = {};
uint8_t        g_rxMac[6]    = {};
uint32_t       g_lastHeroMs  = 0;
bool           g_pumpOn      = false;
bool           g_wdTripped   = false;

inline void setPumpRelay(bool enable) {
  g_pumpOn = enable;
  digitalWrite(PIN_PUMP_RELAY, (enable ^ RELAY_ACTIVE_LOW) ? HIGH : LOW);
}

void onDataRecv(uint8_t* mac, uint8_t* incomingData, uint8_t len) {
  if (len != sizeof(AgriGridPacket)) return;
  memcpy(g_rxMac, mac, 6);
  memcpy(&g_rxPkt, incomingData, sizeof(AgriGridPacket));
  g_packetReady = true;
}

static void formatNodeId(uint8_t id, char* out, size_t len) {
  if (id == 1)      snprintf(out, len, "A1");
  else if (id == 2) snprintf(out, len, "B2");
  else if (id == 3) snprintf(out, len, "C3");
  else              snprintf(out, len, "N%u", id);
}

// Formats finite float or strict RFC-8259 JSON "null" (never emits invalid "nan"/"inf")
static void fmtFloatOrNull(char* out, size_t len, float v, uint8_t decimals) {
  if (isnan(v) || isinf(v)) {
    snprintf(out, len, "null");
    return;
  }
  char fmt[8];
  snprintf(fmt, sizeof(fmt), "%%.%uf", decimals);
  snprintf(out, len, fmt, v);
}

static int readGatewayRssi() {
  int r = WiFi.RSSI();
  // ESP8266 returns +31 when unassociated STA (pure ESP-NOW mode); clamp to 0 dBm sentinel
  return (r <= 0 && r >= -120) ? r : 0;
}

void updatePumpHysteresis(const AgriGridPacket& pkt) {
  // Only Hero Node A1 (node_id == 1) drives the farmhouse pump relay
  if (pkt.node_id != 1) return;
  g_lastHeroMs = millis();
  g_wdTripped  = false;

  bool usValid   = (pkt.flags & 0x01) && (pkt.us_dist_cm >= 20.0f) && !isnan(pkt.wt_us_cm);
  bool reedValid = (pkt.flags & 0x02) && !isnan(pkt.wt_reed_cm);

  float activeWt = NAN;
  if (usValid)        activeWt = pkt.wt_us_cm;
  else if (reedValid) activeWt = pkt.wt_reed_cm;

  if (isnan(activeWt)) {
    setPumpRelay(false);
    return;
  }

  if (!g_pumpOn && activeWt <= AWD_PUMP_ON_CM) {
    setPumpRelay(true);
  } else if (g_pumpOn && activeWt >= AWD_PUMP_OFF_CM) {
    setPumpRelay(false);
  }
}

// Emits clean single-line JSON matching FastAPI /agri/ingest schema
void emitIngestJson(const AgriGridPacket& pkt, bool watchdogOk) {
  char nodeStr[8];
  char tsSafe[20];
  char sWtUs[16], sWtReed[16], sVwcMhz[16], sVwcPct[16], sTempC[16], sBattV[16];

  formatNodeId(pkt.node_id, nodeStr, sizeof(nodeStr));
  memcpy(tsSafe, pkt.ts, sizeof(tsSafe));
  tsSafe[sizeof(tsSafe) - 1] = '\0';
  if (tsSafe[0] == '\0') {
    snprintf(tsSafe, sizeof(tsSafe), "MS+%010lu", (unsigned long)millis());
  }

  // Prefer water/soil DS18B20 temperature; fall back to air-column DS18B20 if disconnected
  float tempC = (!isnan(pkt.t_water_c) && pkt.t_water_c > -55.0f && pkt.t_water_c < 125.0f)
                  ? pkt.t_water_c
                  : ((!isnan(pkt.t_air_c) && pkt.t_air_c > -55.0f && pkt.t_air_c < 125.0f)
                       ? pkt.t_air_c
                       : NAN);

  fmtFloatOrNull(sWtUs,   sizeof(sWtUs),   pkt.wt_us_cm,   2);
  fmtFloatOrNull(sWtReed, sizeof(sWtReed), pkt.wt_reed_cm, 3);
  fmtFloatOrNull(sVwcMhz, sizeof(sVwcMhz), pkt.ch1_mhz,    4);
  fmtFloatOrNull(sVwcPct, sizeof(sVwcPct), pkt.vwc_pct,    1);
  fmtFloatOrNull(sTempC,  sizeof(sTempC),  tempC,          2);
  fmtFloatOrNull(sBattV,  sizeof(sBattV),  pkt.batt_v,     2);

  Serial.printf(
      "{\"node_id\":\"%s\",\"ts\":\"%s\",\"wt_us_cm\":%s,\"wt_reed_cm\":%s,"
      "\"vwc_mhz\":%s,\"vwc_pct\":%s,\"temp_c\":%s,\"pump_on\":%s,"
      "\"watchdog_ok\":%s,\"batt_v\":%s,\"rssi\":%d}\n",
      nodeStr, tsSafe, sWtUs, sWtReed, sVwcMhz, sVwcPct, sTempC,
      g_pumpOn ? "true" : "false",
      watchdogOk ? "true" : "false",
      sBattV,
      readGatewayRssi());
}

void setup() {
  // Boot-safe active-LOW relay initialization (pre-drive HIGH/OFF before OUTPUT)
  digitalWrite(PIN_PUMP_RELAY, RELAY_ACTIVE_LOW ? HIGH : LOW);
  pinMode(PIN_PUMP_RELAY, OUTPUT);
  setPumpRelay(false);

  Serial.begin(115200);
  delay(200);

  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  wifi_set_channel(ESPNOW_CHANNEL);

  if (esp_now_init() != 0) {
    Serial.println("{\"event\":\"error\",\"msg\":\"esp_now_init_failed\"}");
    return;
  }
  esp_now_set_self_role(ESP_NOW_ROLE_COMBO);
  esp_now_register_recv_cb(onDataRecv);

  Serial.printf(
      "# AGRI-GRID P1 GATEWAY v2.3 READY | MAC=%s | CH=%u | WATCHDOG_MS=%lu | AWD_ON=%.1fcm | AWD_OFF=%.1fcm\n",
      WiFi.macAddress().c_str(), ESPNOW_CHANNEL, (unsigned long)WATCHDOG_MS,
      AWD_PUMP_ON_CM, AWD_PUMP_OFF_CM);
}

void loop() {
  if (g_packetReady) {
    noInterrupts();
    AgriGridPacket pkt = g_rxPkt;
    g_packetReady = false;
    interrupts();

    updatePumpHysteresis(pkt);
    emitIngestJson(pkt, !g_wdTripped);
  }

  // 30-second dead-man safety watchdog: force pump OFF if Hero Node A1 goes silent
  if (g_pumpOn && (millis() - g_lastHeroMs > WATCHDOG_MS)) {
    setPumpRelay(false);
    g_wdTripped = true;

    AgriGridPacket wdPkt = {};
    wdPkt.node_id    = 1;
    snprintf(wdPkt.ts, sizeof(wdPkt.ts), "MS+%010lu", (unsigned long)millis());
    wdPkt.t_air_c    = NAN;
    wdPkt.t_water_c  = NAN;
    wdPkt.us_dist_cm = -1.0f;
    wdPkt.wt_us_cm   = NAN;
    wdPkt.wt_reed_cm = NAN;
    wdPkt.ch1_mhz    = NAN;
    wdPkt.vwc_pct    = NAN;
    wdPkt.batt_v     = NAN;
    emitIngestJson(wdPkt, false);
  }

  delay(10);
}
