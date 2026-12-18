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
    ("U3", *HDR(3), "BUCK 5V SIP-3", 17.0, 47.5, 90, {"1": "VBATP", "2": "GND", "3": "+5V"}, "Mornsun K7805-1000R3 or Pololu D24V5F5 (VIN-GND-VOUT)"),
    ("C10", *C1206, "10uF 25V", 18.0, 43.0, 0, {"1": "VBATP", "2": "GND"}, "buck input"),
    ("C11", *C1206, "22uF 10V", 26.5, 43.0, 0, {"1": "+5V", "2": "GND"}, "buck output"),
    ("D1", "LED_SMD", "LED_0805_2012Metric", "PWR green", 10.5, 39.5, 0, {"2": "+5V", "1": "LED_K"}, ""),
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
