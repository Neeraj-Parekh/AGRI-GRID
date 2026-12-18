# AGRI-GRID Node-A1 PCB v1.1: what is on each board

There are two mainboards. Both are 95 × 60 mm, 2 layers, 1.6 mm FR-4, with the
same four M3 holes and the same screw terminals in the same places. Either one
drops onto the four bosses in the v2.3a enclosure base. Pick one:

- **ESP32 version** (`A/`): the ESP32 DevKit V1 (30-pin) plugs into two sockets.
  It is the easiest to build and to program, because the DevKit has its own USB.
- **ESP-12F version** (`A12/`): an ESP-12F module is soldered straight onto the
  board. It is cheaper, smaller and sleeps at lower current. Because the ESP8266
  has only one weak ADC and fewer pins, this board adds an ADS1115 ADC module,
  an MCP23008 I/O expander and a pulse divider. It needs its own firmware port.

The probe oscillator boards (`osc16/` for the v2.3 cartridge, `osc22/` for v2.4)
are the same as v1.0. They were checked again and are unchanged.

Full part numbers and quantities are in `bom/`. Where a reference letter isn't
printed on the board (crowded spots), the assembly drawing
`*_assembly_top.png` shows every part.

## Parts on both mainboards

| Block | Parts | What it does |
|---|---|---|
| Battery in | J1, F1 (0.5 A PTC fuse), Q1 + R25 (AO3401A) | 7.4 V 2S Li-ion in. The fuse trips on a short; Q1 blocks a reversed battery with almost no voltage drop. |
| 5 V supply | U3 4-hole socket, C10, C11, C1 100 µF | Takes a Pololu D24V5F5 (all 4 holes) or a Mornsun K7805-1000R3 (holes 2–4). C1 covers the ultrasonic sensor's current pulses. |
| Power LED | D1, R26 | Optional. It draws about 1.5 mA all the time, so leave it off for long battery runs. |
| Ultrasonic level | J4, R2 2.2k, R3 3.3k | 5 V JSN-SR04T. The resistor pair brings its 5 V echo down to 3 V for the chip. |
| Temperatures | J2, J3, R1 4.7k | Two DS18B20 probes (air and water) on one 1-Wire line. |
| Reed float ladder | J5, R4 1k, R5 1M, C2 | The reed resistor ladder. R5 (1M) is the corrected pull-down, so the levels decode cleanly. |
| Battery voltage | R6 100k 1%, R7 33k 1%, C3 | Divides 8.4 V down to about 2.1 V for the ADC. |
| Soil moisture probe power | Q2, Q3 (AO3401A), R8/R9/R13/R14, C4, C5 | Turns each probe oscillator on only while measuring. The gate pull-ups keep both probes off during boot. |
| Probe signal in | J6, R11/R16 100R, R12/R17 100k | Carries the two oscillator outputs back. The 100k keeps the line quiet when a probe is off. |
| Pump relay | J7, R18 10k | Header for a 5 V opto-relay module. R18 holds the relay off while the chip boots. |
| Real-time clock | U2 DS3231SN, BT1 CR2032 holder (underside), C6, R20/R21 4.7k I2C pull-ups | Keeps time during deep sleep and power cuts, accurate to about a minute a year. |
| Data logging | J10 microSD (push-push), R22–R24 10k, C7, C8 | Stores readings when there is no Wi-Fi. |
| Expansion | J8 6-pin header | I2C plus two spare analog inputs, for a later sensor. |
| Test points | TP1 5V, TP2 3V3, TP3 GND | For checking rails with a multimeter. |
| Mounting | H1–H4 M3 | Same positions as the enclosure bosses. |

## Only on the ESP32 board

| Parts | What it does |
|---|---|
| XA, XB (2 × 15-pin female headers) | The ESP32 DevKit V1 sits here, so it can be swapped or programmed off the board. |
| R19 10k | Holds the SD card's chip-select high at boot (also the GPIO5 boot strap). |
| C9 100 nF | Extra decoupling next to the DevKit's 3V3 pin. |

ESP32 pin use is the same as your v2.3 firmware: reed GPIO36, battery GPIO39,
probe counters GPIO34/35, probe enables GPIO25/26, relay GPIO27, I2C 21/22,
SD on VSPI with CS GPIO5, echo GPIO17, trigger GPIO16, 1-Wire GPIO4.

## Only on the ESP-12F board

| Parts | What it does |
|---|---|
| U5 ESP-12F | The Wi-Fi chip. Its antenna hangs over a cut-out with no copper under it. |
| U6 AMS1117-3.3, C13 10 µF, C14 22 µF, C9 | Makes 3.3 V from 5 V (the DevKit had its own regulator; the bare module doesn't). |
| C15 100 nF, C16 22 µF | Hold the 3.3 V rail up during Wi-Fi bursts. |
| R33, R34 10k | EN and RST pull-ups so the module runs. |
| R35 10k | Holds GPIO15 low at boot (required for the ESP8266 to start). |
| JP1 solder jumper | Joins GPIO16 to RST. Close it for deep-sleep wake-up. Open it if flashing gives trouble. |
| SW1 RESET, SW2 FLASH | To program: hold FLASH, tap RESET, release FLASH. |
| J9 3-pin header (GND, TX, RX) | Plug a 3.3 V USB-serial adapter here to program and debug. |
| J11 10-pin socket + ADS1115 module | 16-bit ADC (address 0x48) for the reed ladder (A0) and battery voltage (A1). A2 and A3 go to J8. |
| U7 MCP23008 + C17 | I2C pin expander (address 0x20) for probe enable 1 and 2, the relay, and the ultrasonic trigger. |
| R28 10k | Keeps the ultrasonic trigger low until the expander is set up. |
| D2 BAT54C, R29 22k | Joins the two probe signals (only one probe runs at a time). |
| U8 74HC4040, C18 | Divides the probe frequency by 8, so the ESP8266 can count it with an interrupt. |
| R30 1k | Feeds the divided signal to RX. The 1k lets a USB-serial adapter still drive RX while flashing. |
| Q4 MMBT3904, R31, R32 | Inverts the ultrasonic echo onto GPIO0, so GPIO0 stays high at boot as the ESP8266 needs. |

ESP-12F pin use: GPIO4 SDA, GPIO5 SCL, GPIO2 1-Wire, GPIO0 echo (inverted),
GPIO3/RX probe pulses (÷8), GPIO12/13/14 SD card MISO/MOSI/SCK, GPIO15 SD CS,
GPIO16 deep-sleep wake.

### Firmware notes for the ESP-12F board

- The v2.3a firmware is for the ESP32 and won't run on this board as it is. It
  needs a port: reed and battery readings go through the ADS1115, the probe
  enables, relay and trigger go through the MCP23008, and probe frequency is
  counted on RX and multiplied by 8.
- With the ADS1115 in circuit, the reed pull-down the firmware sees is about
  857k (1M in parallel with the ADS1115's roughly 6 MΩ input at the ±4.096 V
  range). Set `REED_PULLDOWN_OHMS 857000` in that build.
- Serial logging and the probe counter share RX, so turn off serial input in the
  field build and use serial only while programming.
- The echo comes in inverted: time the LOW pulse, not the HIGH pulse.
