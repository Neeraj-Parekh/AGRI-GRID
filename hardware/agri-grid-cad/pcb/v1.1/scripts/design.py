"""AGRI-GRID PCB design data: one source of truth for both boards.

Board A  "NODE-A1 mainboard"  : carrier for ESP32 DevKit V1 (30-pin) with the
          sensor conditioning, probe power switches, battery input, 5 V buck
          socket, microSD socket and DS3231 RTC on board.
Board B  "OSC probe board"    : 74AC14 Schmitt oscillator + 74VHC4040 /256
          for one Stream 2 cartridge (two outlines: 16 mm for the v2.3 cartridge
          bore, 22 mm for the v2.4 strip slots).

Pin map follows node_a1_esp32_espnow_sender.ino (v2.3) exactly:
  DQ=4 TRIG=16 ECHO=17 REED=36 VBAT=39 PCNT1=34 PCNT2=35 EN1=25 EN2=26
  RELAY=27 SD CS=5 SCK=18 MISO=19 MOSI=23 SDA=21 SCL=22
Each part: ref, lib, footprint, value, x, y, rot, {pad: net}, note (MPN / LCSC hint)
Coordinates in mm, origin top-left, y down (KiCad convention).
"""

R0805 = ("Resistor_SMD", "R_0805_2012Metric")
C0805 = ("Capacitor_SMD", "C_0805_2012Metric")
C1206 = ("Capacitor_SMD", "C_1206_3216Metric")
SOT23 = ("Package_TO_SOT_SMD", "SOT-23")
TB = lambda n: ("TerminalBlock_Phoenix", f"TerminalBlock_Phoenix_PT-1,5-{n}-3.5-H_1x0{n}_P3.50mm_Horizontal")
HDR = lambda n: ("Connector_PinHeader_2.54mm", f"PinHeader_1x0{n}_P2.54mm_Vertical")

# ---------------------------------------------------------------- Board A
A_W, A_H = 95.0, 60.0
# DevKit V1 30-pin, rows 25.4 mm apart (1000 mil), 15 pins at 2.54 mm.
# Left column of the printed pinout (EN..VIN) = socket XA, right column (D23..3V3) = XB.
# Pin 1 (EN / D23) at the antenna end, pin 15 (VIN / 3V3) at the USB end.
DK_ROW_A_Y, DK_ROW_B_Y = 9.0, 9.0 + 25.4
DK_PIN1_X = 41.0          # antenna end; USB end is toward x = 0
DK_A = ["", "REED_ADC", "VBAT_ADC", "PCNT1", "PCNT2", "IO32", "IO33", "EN1_G", "EN2_G",
        "RELAY", "", "", "", "GND", "+5V"]          # EN VP VN 34 35 32 33 25 26 27 14 12 13 GND VIN
DK_B = ["MOSI", "SCL", "", "", "SDA", "MISO", "SCK", "SD_CS", "ECHO_3V", "TRIG",
        "DQ", "", "", "GND", "+3V3"]               # 23 22 TX0 RX0 21 19 18 5 17 16 4 2 15 GND 3V3

TB_Y = 54.8
A_BOTTOM = {"BT1"}   # coin-cell holder on the back, under the DevKit
A_HOLES = [(3.5, 3.5), (91.5, 3.5), (4.0, 40.3), (88.5, 56.5)]   # terminal block pad row; wire entry faces the bottom edge (glands)

A_PARTS = [
    # --- ESP32 DevKit sockets
    ("XA", "Connector_PinSocket_2.54mm", "PinSocket_1x15_P2.54mm_Vertical", "DevKit L (EN..VIN)",
     DK_PIN1_X, DK_ROW_A_Y, 270, {str(i + 1): n for i, n in enumerate(DK_A) if n}, "2x 1x15 female header 2.54 mm"),
    ("XB", "Connector_PinSocket_2.54mm", "PinSocket_1x15_P2.54mm_Vertical", "DevKit R (D23..3V3)",
     DK_PIN1_X, DK_ROW_B_Y, 270, {str(i + 1): n for i, n in enumerate(DK_B) if n}, ""),
    # --- field terminals (bottom edge, toward the cable glands)
    ("J1", *TB(2), "BATT 7.4V", 3.0, TB_Y, 0, {"1": "BAT_IN", "2": "GND"}, "3.5 mm screw terminal (KF350-2P)"),
    ("J4", *TB(4), "ULTRASONIC", 12.5, TB_Y, 0, {"1": "+5V", "2": "TRIG", "3": "ECHO_5V", "4": "GND"}, "KF350-4P; JSN-SR04T 5V/Trig/Echo/GND"),
    ("J2", *TB(3), "DS18B20 AIR", 28.5, TB_Y, 0, {"1": "+3V3", "2": "DQ", "3": "GND"}, "KF350-3P; red/yellow/black"),
    ("J3", *TB(3), "DS18B20 WATER", 40.0, TB_Y, 0, {"1": "+3V3", "2": "DQ", "3": "GND"}, "KF350-3P"),
    ("J5", *TB(3), "REED LADDER", 51.5, TB_Y, 0, {"1": "+3V3", "2": "REED_W", "3": "GND"}, "KF350-3P; top / wiper / bottom"),
    ("J6", *TB(6), "VWC PROBE", 64.0, TB_Y, 0, {"1": "VP1", "2": "OUT1", "3": "VP2", "4": "OUT2", "5": "GND", "6": "GND"}, "KF350-6P; 6-core probe cable"),
    # --- power input: PTC, reverse-polarity P-FET, buck socket
    ("F1", "Fuse", "Fuse_1812_4532Metric", "PTC 0.5A hold", 7.0, 47.8, 0, {"1": "BAT_IN", "2": "BAT_F"}, "Bourns MF-MSMF050-2 (1812)"),
    ("Q1", *SOT23, "AO3401A", 13.0, 47.5, 0, {"1": "GND_G", "2": "VBATP", "3": "BAT_F"}, "rev-polarity ideal diode: D=battery, S=load"),
    ("R25", *R0805, "100k", 13.0, 43.8, 0, {"1": "GND_G", "2": "GND"}, "gate to GND"),
    ("U3", *HDR(4), "5V REG: SHDN VIN GND VOUT", 17.0, 47.5, 90, {"2": "VBATP", "3": "GND", "4": "+5V"},
     "4-hole socket: Pololu D24V5F5 uses all 4 (SHDN, VIN, GND, VOUT); Mornsun K7805-1000R3 goes in holes 2-4 (VIN, GND, VOUT). Hole 1 is not connected"),
    ("C10", *C1206, "10uF 25V", 18.0, 43.0, 0, {"1": "VBATP", "2": "GND"}, "buck input"),
    ("C11", *C1206, "22uF 10V", 26.5, 43.0, 0, {"1": "+5V", "2": "GND"}, "buck output"),
    ("D1", "LED_SMD", "LED_0805_2012Metric", "PWR green", 10.5, 39.5, 0, {"2": "+5V", "1": "LED_K"}, "optional: draws about 1.5 mA all the time; leave D1/R26 off for long battery runs"),
    ("R26", *R0805, "2.2k", 14.5, 39.5, 0, {"1": "LED_K", "2": "GND"}, ""),
    # --- ultrasonic: 5V decoupling + ECHO divider 2.2k / 3.3k  (3.00 V at 5.00 V)
    ("C1", "Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "100uF 16V", 32.0, 44.5, 0, {"1": "+5V", "2": "GND"}, "low-ESR electrolytic"),
    ("C12", *C0805, "100nF", 21.0, 39.0, 0, {"1": "+5V", "2": "GND"}, ""),
    ("R2", *R0805, "2.2k", 14.0, 30.0, 90, {"1": "ECHO_5V", "2": "ECHO_3V"}, "ECHO series"),
    ("R3", *R0805, "3.3k", 17.0, 30.0, 90, {"1": "ECHO_3V", "2": "GND"}, "ECHO to GND"),
    # --- 1-Wire
    ("R1", *R0805, "4.7k", 22.0, 30.0, 90, {"1": "+3V3", "2": "DQ"}, "DS18B20 pull-up"),
    # --- reed ladder input: 1k series, 100nF, 1M pull-down (NOT 100k: see review)
    ("R4", *R0805, "1k", 37.5, 15.0, 0, {"1": "REED_W", "2": "REED_ADC"}, ""),
    ("R5", *R0805, "1M", 37.5, 18.0, 0, {"1": "REED_ADC", "2": "GND"}, "open-circuit pull-down"),
    ("C2", *C0805, "100nF", 37.5, 21.0, 0, {"1": "REED_ADC", "2": "GND"}, ""),
    # --- battery monitor 100k / 33k
    ("R6", *R0805, "100k", 32.0, 15.0, 0, {"1": "VBATP", "2": "VBAT_ADC"}, "1%"),
    ("R7", *R0805, "33k", 32.0, 18.0, 0, {"1": "VBAT_ADC", "2": "GND"}, "1%"),
    ("C3", *C0805, "100nF", 32.0, 21.0, 0, {"1": "VBAT_ADC", "2": "GND"}, ""),
    # --- probe channel 1: high-side AO3401 (GPIO25 LOW = ON), bleed, decoupling, PCNT input
    ("Q2", *SOT23, "AO3401A", 66.0, 45.0, 0, {"1": "EN1_G", "2": "+3V3", "3": "VP1"}, "P-MOSFET, S=3V3, D=probe"),
    ("R8", *R0805, "10k", 66.0, 41.5, 0, {"1": "+3V3", "2": "EN1_G"}, "gate pull-up: OFF at boot"),
    ("R9", *R0805, "10k", 70.0, 46.0, 90, {"1": "VP1", "2": "GND"}, "rail bleed"),
    ("C4", *C0805, "1uF", 62.0, 46.0, 90, {"1": "VP1", "2": "GND"}, ""),
    ("R11", *R0805, "100R", 26.0, 15.0, 0, {"1": "OUT1", "2": "PCNT1"}, "series"),
    ("R12", *R0805, "100k", 26.0, 18.0, 0, {"1": "PCNT1", "2": "GND"}, "keeps PCNT quiet when probe is off"),
    # --- probe channel 2
    ("Q3", *SOT23, "AO3401A", 76.0, 45.0, 0, {"1": "EN2_G", "2": "+3V3", "3": "VP2"}, ""),
    ("R13", *R0805, "10k", 76.0, 41.5, 0, {"1": "+3V3", "2": "EN2_G"}, ""),
    ("R14", *R0805, "10k", 80.0, 46.0, 90, {"1": "VP2", "2": "GND"}, ""),
    ("C5", *C0805, "1uF", 72.5, 46.0, 90, {"1": "VP2", "2": "GND"}, ""),
    ("R16", *R0805, "100R", 26.0, 21.0, 0, {"1": "OUT2", "2": "PCNT2"}, ""),
    ("R17", *R0805, "100k", 26.0, 24.0, 0, {"1": "PCNT2", "2": "GND"}, ""),
    # --- relay output + strapping
    ("R18", *R0805, "10k", 37.5, 27.0, 0, {"1": "+3V3", "2": "RELAY"}, "active-LOW relay stays OFF at boot"),
    ("R19", *R0805, "10k", 37.5, 24.0, 0, {"1": "+3V3", "2": "SD_CS"}, "GPIO5 strap HIGH, SD deselected"),
    ("J7", *HDR(3), "RELAY 5V/IN/GND", 91.5, 28.0, 0, {"1": "+5V", "2": "RELAY", "3": "GND"}, "to 5 V opto-relay module"),
    ("J8", *HDR(6), "EXP 3V3/SDA/SCL/32/33/GND", 91.5, 37.5, 0, {"1": "+3V3", "2": "SDA", "3": "SCL", "4": "IO32", "5": "IO33", "6": "GND"}, "I2C + spare ADC1 pins"),
    # --- RTC DS3231 on board (no ZS-042 charging circuit)
    ("U2", "Package_SO", "SOIC-16W_7.5x10.3mm_P1.27mm", "DS3231SN", 67.0, 12.0, 0,
     {"2": "+3V3", "13": "GND", "14": "VBAT_RTC", "15": "SDA", "16": "SCL",
      **{str(p): "GND" for p in range(5, 13)}}, "DS3231SN# (pins 5-12 tied to GND per datasheet)"),
    ("C6", *C0805, "100nF", 61.0, 4.0, 0, {"1": "+3V3", "2": "GND"}, ""),
    ("R20", *R0805, "4.7k", 63.0, 21.0, 90, {"1": "+3V3", "2": "SDA"}, "I2C pull-up"),
    ("R21", *R0805, "4.7k", 66.0, 21.0, 90, {"1": "+3V3", "2": "SCL"}, "I2C pull-up"),
    ("BT1", "Battery", "BatteryHolder_Keystone_3034_1x20mm", "CR2032", 22.0, 21.7, 0, {"1": "VBAT_RTC", "2": "GND"}, "Keystone 3034 or BS-7 SMD holder"),
    # --- microSD (SPI) on board, card slot facing the right edge
    ("J10", "Connector_Card", "microSD_HC_Molex_104031-0811", "microSD", 87.0, 15.0, 90,
     {"1": "SD_D2", "2": "SD_CS", "3": "MOSI", "4": "+3V3", "5": "SCK", "6": "GND", "7": "MISO", "8": "SD_D1", "11": "GND"},
     "Molex 104031-0811 push-push"),
    ("R22", *R0805, "10k", 77.5, 25.5, 90, {"1": "+3V3", "2": "MISO"}, ""),
    ("R23", *R0805, "10k", 80.5, 25.5, 90, {"1": "+3V3", "2": "SD_D1"}, ""),
    ("R24", *R0805, "10k", 83.5, 25.5, 90, {"1": "+3V3", "2": "SD_D2"}, ""),
    ("C7", *C1206, "10uF", 84.0, 30.0, 0, {"1": "+3V3", "2": "GND"}, ""),
    ("C8", *C0805, "100nF", 84.0, 33.5, 0, {"1": "+3V3", "2": "GND"}, ""),
    ("C9", *C0805, "100nF", 45.5, 39.5, 0, {"1": "+3V3", "2": "GND"}, "3V3 bulk near DevKit"),
    # --- test points
    ("TP1", "TestPoint", "TestPoint_Pad_D1.5mm", "5V", 30.0, 39.0, 0, {"1": "+5V"}, ""),
    ("TP2", "TestPoint", "TestPoint_Pad_D1.5mm", "3V3", 38.5, 39.5, 0, {"1": "+3V3"}, ""),
    ("TP3", "TestPoint", "TestPoint_Pad_D1.5mm", "GND", 41.5, 39.5, 0, {"1": "GND"}, ""),
    # --- mounting holes (M3, 3.5 mm from edges)
    *[(f"H{i+1}", "MountingHole", "MountingHole_3.2mm_M3", "M3", x, y, 0, {}, "")
      for i, (x, y) in enumerate(A_HOLES)],
]
# antenna keep-out (no copper either side) beyond the EN pin: x from pin1+2 to the DevKit end
A_KEEPOUT = (DK_PIN1_X + 4.5, DK_ROW_A_Y + 3.0, DK_PIN1_X + 15.0, DK_ROW_B_Y - 3.0)

# ---------------------------------------------------------------- Board B
def b_parts(width, length):
    """Oscillator board. Cable pads at the top end (y small), electrode pads at the bottom."""
    cx = width / 2.0
    pads = lambda: None
    P = [
        ("P1", "TestPoint", "TestPoint_THTPad_D2.0mm_Drill1.0mm", "VIN", cx - 4.5, 2.6, 0, {"1": "VIN"}, "switched 3V3 from mainboard"),
        ("P2", "TestPoint", "TestPoint_THTPad_D2.0mm_Drill1.0mm", "OUT", cx, 2.6, 0, {"1": "OUT"}, "/256 to ESP32 PCNT"),
        ("P3", "TestPoint", "TestPoint_THTPad_D2.0mm_Drill1.0mm", "GND", cx + 4.5, 2.6, 0, {"1": "GND"}, ""),
        ("R4", *R0805, "10R", cx - 4.0, 7.0, 90, {"1": "VIN", "2": "VCC"}, "supply filter"),
        ("C3", *C0805, "1uF", cx + 4.0, 7.0, 90, {"1": "VCC", "2": "GND"}, ""),
        ("R3", *R0805, "1k", cx, 7.0, 90, {"1": "OUT", "2": "Q8"}, "series out"),
        ("U2", "Package_SO", "SOIC-16_3.9x9.9mm_P1.27mm", "74VHC4040", cx, 15.5, 0,
         {"8": "GND", "10": "CP", "11": "GND", "13": "Q8", "16": "VCC"}, "74VHC4040 (R_f 2.2k) or 74HC4040 (R_f 4.7k); OUT = physical pin 13"),
        ("C2", *C0805, "100nF", cx + 5.9, 15.5, 90, {"1": "VCC", "2": "GND"}, ""),
        ("R2", *R0805, "47R", cx - 5.9, 21.8, 90, {"1": "CLKD", "2": "CP"}, "CP damping 33-100R"),
        ("U1", "Package_SO", "SOIC-14_3.9x8.7mm_P1.27mm", "74AC14", cx, 28.0, 0,
         {"1": "SENSE", "2": "OSC", "3": "OSC", "4": "CLKD", "5": "GND", "7": "GND",
          "9": "GND", "11": "GND", "13": "GND", "14": "VCC"}, "74AC14SC; unused inputs to GND"),
        ("C1", *C0805, "100nF", cx + 5.9, 28.0, 90, {"1": "VCC", "2": "GND"}, ""),
        ("R1", *R0805, "2.2k", cx - 5.9, 27.0, 90, {"1": "OSC", "2": "SENSE"}, "R_f: 2.2k (VHC) / 4.7k (HC), 1%"),
        ("C4", *C0805, "DNP", cx + 5.9, 32.8, 90, {"1": "SENSE", "2": "GND"}, "optional trim cap, leave empty"),
        ("P4", "TestPoint", "TestPoint_THTPad_D2.0mm_Drill1.0mm", "SENSE", cx, length - 2.6, 0, {"1": "SENSE"}, "active (lower) band"),
        ("P5", "TestPoint", "TestPoint_THTPad_D2.0mm_Drill1.0mm", "GND1", cx - 4.5, length - 2.6, 0, {"1": "GND"}, "guard / upper band"),
        ("P6", "TestPoint", "TestPoint_THTPad_D2.0mm_Drill1.0mm", "GND2", cx + 4.5, length - 2.6, 0, {"1": "GND"}, "second guard band (v2.3)"),
    ]
    return P

B_VARIANTS = {"OSC16": (16.0, 40.0), "OSC22": (22.0, 68.6)}

# ---------------------------------------------------------------- net classes
# Freerouting reads these from the .kicad_pro: wider copper for battery and 5 V current.
NET_CLASSES = {
    "Power":  dict(track_width=0.8, clearance=0.25, via_diameter=0.9, via_drill=0.45,
                   nets=["BAT_IN", "BAT_F", "VBATP", "+5V"]),
    "Supply": dict(track_width=0.5, clearance=0.2, via_diameter=0.8, via_drill=0.4,
                   nets=["+3V3", "GND", "VP1", "VP2"]),
}

# ---------------------------------------------------------------- Board A12 (ESP-12F version)
# Same 95 x 60 outline, same M3 holes, same screw terminals and right-hand section
# (RTC, microSD, probe switches, relay/expansion headers) as Board A, so it drops into
# the same enclosure bosses. The ESP8266 has too few pins, one 0-1 V ADC and no pulse
# counter, so the board adds:
#   U7 MCP23008 I2C expander  -> EN1_G, EN2_G, RELAY, TRIG   (pull resistors keep all OFF at boot)
#   J11 ADS1115 module socket -> A0 reed wiper, A1 battery divider, A2/A3 spare (16-bit, I2C 0x48)
#   D2 BAT54C + U8 74HC4040   -> both probe outputs OR-ed, then /8 so the ESP8266 counts
#                                 interrupts at no more than ~10 kHz (total /2048 from the probe)
#   Q4 MMBT3904               -> ECHO inverted onto GPIO0 (idle HIGH, so the module still boots)
#   U6 AMS1117-3.3            -> 3V3 for the module and every 3V3 part (the DevKit did this before)
# ESP-12F pin map (bare module, castellated pads):
#   GPIO4 SDA  GPIO5 SCL  GPIO14 SCK  GPIO12 MISO  GPIO13 MOSI  GPIO15 SD_CS (10k to GND)
#   GPIO2 DQ (4.7k pull-up)  GPIO0 ECHO_N (10k pull-up, FLASH button)  GPIO3/RX CNT (1k series)
#   GPIO1/TX serial log  GPIO16 -> RST through JP1 (close for deep-sleep wake)
ESP12_X, ESP12_Y = 50.0, 13.5          # module centre; antenna end toward the top board edge
A12_DROP = {"XA", "XB", "R19", "BT1", "J8", "C9"}
_a = {p[0]: p for p in A_PARTS}
A12_BOTTOM = {"BT1"}
A12_PARTS = [p for p in A_PARTS if p[0] not in A12_DROP] + [
    ("U5", "RF_Module", "ESP-12E", "ESP-12F", ESP12_X, ESP12_Y, 0,
     {"1": "RST", "3": "EN", "4": "IO16", "5": "SCK", "6": "MISO", "7": "MOSI", "8": "+3V3",
      "15": "GND", "16": "SD_CS", "17": "DQ", "18": "ECHO_N", "19": "SDA", "20": "SCL",
      "21": "RXD", "22": "TXD"}, "ESP-12F (ESP-12E footprint); pads 9-14 (flash) and 2 (ADC) not connected"),
    ("C15", *C0805, "100nF", 45.0, 29.0, 0, {"1": "+3V3", "2": "GND"}, "at module VCC"),
    ("C16", *C1206, "22uF 10V", 49.5, 29.0, 0, {"1": "+3V3", "2": "GND"}, "Wi-Fi burst reservoir"),
    ("R33", *R0805, "10k", 61.0, 31.5, 0, {"1": "+3V3", "2": "EN"}, "EN pull-up"),
    ("R34", *R0805, "10k", 61.0, 34.5, 0, {"1": "+3V3", "2": "RST"}, "RST pull-up"),
    ("R35", *R0805, "10k", 37.5, 24.0, 0, {"1": "SD_CS", "2": "GND"}, "GPIO15 must be LOW at boot"),
    ("JP1", "Jumper", "SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "WAKE", 61.0, 26.0, 0,
     {"1": "IO16", "2": "RST"}, "close for deep sleep (GPIO16 -> RST); open while flashing if needed"),
    ("SW1", "Button_Switch_SMD", "SW_SPST_B3U-1000P", "RESET", 66.5, 28.0, 0, {"1": "RST", "2": "GND"}, "Omron B3U-1000P"),
    ("SW2", "Button_Switch_SMD", "SW_SPST_B3U-1000P", "FLASH", 66.5, 33.5, 0, {"1": "ECHO_N", "2": "GND"}, "hold FLASH, tap RESET to program"),
    ("J9", *HDR(3), "PROG GND TX RX", 66.0, 37.5, 90, {"1": "GND", "2": "TXD", "3": "RXD"}, "3.3 V USB-UART: its RX to TX, its TX to RX"),
    # --- 3V3 regulator (the DevKit's own regulator did this on Board A)
    ("U6", "Package_TO_SOT_SMD", "SOT-223-3_TabPin2", "AMS1117-3.3", 38.5, 33.0, 0,
     {"1": "GND", "2": "+3V3", "3": "+5V"}, "AMS1117-3.3 (1 = GND, 2/tab = OUT, 3 = IN)"),
    ("C13", *C1206, "10uF 10V", 32.5, 33.0, 90, {"1": "+5V", "2": "GND"}, "AMS1117 input"),
    ("C14", *C1206, "22uF 10V", 45.0, 33.0, 90, {"1": "+3V3", "2": "GND"}, "AMS1117 output (needs >= 10 uF)"),
    ("C9", *C0805, "100nF", 45.5, 39.5, 0, {"1": "+3V3", "2": "GND"}, ""),
    # --- ADS1115 16-bit ADC module (GY-ADS1115 / Adafruit 1085 pin order)
    ("J11", "Connector_PinSocket_2.54mm", "PinSocket_1x10_P2.54mm_Vertical", "ADS1115 VDD GND SCL SDA ADDR ALRT A0 A1 A2 A3",
     9.0, 6.0, 90, {"1": "+3V3", "2": "GND", "3": "SCL", "4": "SDA", "5": "GND", "7": "REED_ADC",
                    "8": "VBAT_ADC", "9": "AIN2", "10": "AIN3"}, "1x10 female header; module stands upright; ADDR to GND = 0x48"),
    # --- MCP23008 I2C expander (0x20): GP0 EN1, GP1 EN2, GP2 RELAY, GP3 TRIG
    ("U7", "Package_SO", "SOIC-18W_7.5x11.6mm_P1.27mm", "MCP23008-E/SO", 9.5, 17.5, 0,
     {"1": "SCL", "2": "SDA", "3": "GND", "4": "GND", "5": "GND", "6": "+3V3", "9": "GND",
      "10": "EN1_G", "11": "EN2_G", "12": "RELAY", "13": "TRIG", "18": "+3V3"},
     "A2..A0 to GND, RESET tied HIGH; GP4-7 spare"),
    ("C17", *C0805, "100nF", 9.5, 25.5, 0, {"1": "+3V3", "2": "GND"}, ""),
    ("R28", *R0805, "10k", 32.0, 24.5, 0, {"1": "TRIG", "2": "GND"}, "TRIG LOW while the expander is still an input"),
    # --- probe pulse path: OR the two outputs, divide by 8, into RX
    ("D2", *SOT23, "BAT54C", 28.5, 27.5, 0, {"1": "PCNT1", "2": "PCNT2", "3": "CNT_OR"}, "dual Schottky, common cathode"),
    ("R29", *R0805, "22k", 28.5, 31.0, 0, {"1": "CNT_OR", "2": "GND"}, ""),
    ("U8", "Package_SO", "SOIC-16_3.9x9.9mm_P1.27mm", "74HC4040", 20.5, 17.5, 0,
     {"6": "CNT_DIV", "8": "GND", "10": "CNT_OR", "11": "GND", "16": "+3V3"}, "74HC4040D; Q2 (pin 6) = /8"),
    ("C18", *C0805, "100nF", 20.5, 25.0, 0, {"1": "+3V3", "2": "GND"}, ""),
    ("R30", *R0805, "1k", 28.5, 34.5, 0, {"1": "CNT_DIV", "2": "RXD"}, "lets a USB-UART override RX while flashing"),
    # --- ECHO inverter onto GPIO0
    ("Q4", *SOT23, "MMBT3904", 9.0, 30.5, 0, {"1": "ECHO_B", "2": "GND", "3": "ECHO_N"}, "NPN; pin 1 B, 2 E, 3 C"),
    ("R31", *R0805, "10k", 5.0, 30.5, 90, {"1": "ECHO_3V", "2": "ECHO_B"}, "base"),
    ("R32", *R0805, "10k", 5.0, 35.0, 90, {"1": "+3V3", "2": "ECHO_N"}, "GPIO0 boot pull-up"),
    # --- coin cell on the back, under the module body (clear of the antenna)
    ("BT1", "Battery", "BatteryHolder_Keystone_3034_1x20mm", "CR2032", 50.0, 20.5, 0, {"1": "VBAT_RTC", "2": "GND"}, "Keystone 3034"),
    ("J8", *HDR(6), "EXP 3V3/SDA/SCL/AIN2/AIN3/GND", 91.5, 37.5, 0,
     {"1": "+3V3", "2": "SDA", "3": "SCL", "4": "AIN2", "5": "AIN3", "6": "GND"}, "I2C + two spare ADS1115 inputs"),
]
A12_KEEPOUT = (ESP12_X - 9.0, 0.0, ESP12_X + 9.0, ESP12_Y - 5.0)   # antenna: no copper on either layer
