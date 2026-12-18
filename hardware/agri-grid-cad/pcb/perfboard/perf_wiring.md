# NODE-A1 perfboard wiring list

Holes are (col, row) as numbered on perf_top.png; row 0 is the top edge.
Each line is one wire link on the back. Use bare tinned wire only for links between neighbouring holes; use insulated
wire (30 AWG wire-wrap or thin hook-up wire) for every other link. Power nets (GND, +3V3, +5V) first.


## GND  (31 pins)

- XA (4, 2)  to  R3 (5, 9)
- R3 (5, 9)  to  R5 (8, 9)
- R5 (8, 9)  to  C2 (8, 10)
- R5 (8, 9)  to  R7 (10, 9)
- R7 (10, 9)  to  C3 (10, 10)
- R7 (10, 9)  to  R12 (12, 9)
- R12 (12, 9)  to  R17 (14, 9)
- R3 (5, 9)  to  XB (4, 12)
- XB (4, 12)  to  C10 (4, 18)
- C10 (4, 18)  to  U3 (7, 17)
- U3 (7, 17)  to  C11 (10, 18)
- C11 (10, 18)  to  C1 (12, 18)
- C1 (12, 18)  to  C12 (14, 18)
- C12 (14, 18)  to  R26 (21, 18)
- R26 (21, 18)  to  C9 (19, 13)
- C10 (4, 18)  to  J1 (3, 25)
- C11 (10, 18)  to  J4 (11, 25)
- J4 (11, 25)  to  J2 (17, 25)
- J2 (17, 25)  to  J3 (23, 25)
- J3 (23, 25)  to  J5 (29, 25)
- J5 (29, 25)  to  R14 (27, 21)
- R14 (27, 21)  to  C5 (30, 20)
- C5 (30, 20)  to  J6 (33, 20)
- J6 (33, 20)  to  J6 (33, 22)
- R14 (27, 21)  to  R9 (27, 16)
- R9 (27, 16)  to  C4 (30, 15)
- C4 (30, 15)  to  H4 (31, 7)
- H4 (31, 7)  to  H3 (28, 5)
- H3 (28, 5)  to  H2 (26, 3)
- H2 (26, 3)  to  H1 (27, 1)

## +3V3  (14 pins)

- XB (3, 12)  to  R1 (6, 5)
- R1 (6, 5)  to  R18 (15, 5)
- R18 (15, 5)  to  R19 (16, 5)
- R19 (16, 5)  to  C9 (18, 13)
- C9 (18, 13)  to  R10 (27, 15)
- R10 (27, 15)  to  Q2 (30, 13)
- R10 (27, 15)  to  R15 (27, 20)
- Q2 (30, 13)  to  Q3 (30, 18)
- R15 (27, 20)  to  J5 (25, 25)
- J5 (25, 25)  to  J3 (19, 25)
- J3 (19, 25)  to  J2 (13, 25)
- R10 (27, 15)  to  H4 (26, 7)
- H4 (26, 7)  to  H1 (26, 1)

## +5V  (9 pins)

- XA (3, 2)  to  U3 (8, 17)
- U3 (8, 17)  to  C11 (10, 17)
- C11 (10, 17)  to  C1 (12, 17)
- C1 (12, 17)  to  C12 (14, 17)
- C12 (14, 17)  to  D2 (16, 17)
- U3 (8, 17)  to  J4 (5, 25)
- D2 (16, 17)  to  H3 (26, 5)
- H3 (26, 5)  to  H2 (27, 3)

## BAT_IN  (2 pins)

- F1 (1, 22)  to  J1 (1, 25)

## BAT_F  (2 pins)

- F1 (3, 22)  to  D1 (3, 20)

## VBATP  (4 pins)

- R6 (9, 5)  to  U3 (6, 17)
- U3 (6, 17)  to  C10 (4, 17)
- U3 (6, 17)  to  D1 (7, 20)

## B1  (3 pins)

- Q2 (29, 13)  to  R8 (27, 14)
- R8 (27, 14)  to  R10 (23, 15)

## B2  (3 pins)

- Q3 (29, 18)  to  R13 (27, 19)
- R13 (27, 19)  to  R15 (23, 20)

## DQ  (4 pins)

- XB (7, 12)  to  R1 (6, 9)
- XB (7, 12)  to  J2 (15, 25)
- J2 (15, 25)  to  J3 (21, 25)

## ECHO_3V  (3 pins)

- XB (9, 12)  to  R2 (4, 9)
- R2 (4, 9)  to  R3 (5, 5)

## ECHO_5V  (2 pins)

- R2 (4, 5)  to  J4 (9, 25)

## EN1_G  (2 pins)

- XA (10, 2)  to  R8 (23, 14)

## EN2_G  (2 pins)

- XA (9, 2)  to  R13 (23, 19)

## IO32  (2 pins)

- XA (12, 2)  to  H4 (29, 7)

## IO33  (2 pins)

- XA (11, 2)  to  H4 (30, 7)

## LED_K  (2 pins)

- D2 (16, 18)  to  R26 (17, 18)

## MISO  (2 pins)

- XB (12, 12)  to  H2 (28, 3)

## MOSI  (2 pins)

- XB (17, 12)  to  H2 (29, 3)

## OUT1  (2 pins)

- R11 (11, 5)  to  J6 (33, 14)

## OUT2  (2 pins)

- R16 (13, 5)  to  J6 (33, 18)

## PCNT1  (3 pins)

- XA (14, 2)  to  R12 (12, 5)
- R12 (12, 5)  to  R11 (11, 9)

## PCNT2  (3 pins)

- XA (13, 2)  to  R17 (14, 5)
- R17 (14, 5)  to  R16 (13, 9)

## REED_ADC  (4 pins)

- XA (16, 2)  to  R5 (8, 5)
- R5 (8, 5)  to  R4 (7, 9)
- R4 (7, 9)  to  C2 (7, 10)

## REED_W  (2 pins)

- R4 (7, 5)  to  J5 (27, 25)

## RELAY  (3 pins)

- XA (8, 2)  to  R18 (15, 9)
- R18 (15, 9)  to  H3 (27, 5)

## SCK  (2 pins)

- XB (11, 12)  to  H2 (30, 3)

## SCL  (3 pins)

- XB (16, 12)  to  H4 (28, 7)
- H4 (28, 7)  to  H1 (29, 1)

## SDA  (3 pins)

- XB (13, 12)  to  H4 (27, 7)
- H4 (27, 7)  to  H1 (28, 1)

## SD_CS  (3 pins)

- XB (10, 12)  to  R19 (16, 9)
- R19 (16, 9)  to  H2 (31, 3)

## TRIG  (2 pins)

- XB (8, 12)  to  J4 (7, 25)

## VBAT_ADC  (4 pins)

- XA (15, 2)  to  R7 (10, 5)
- R7 (10, 5)  to  R6 (9, 9)
- R6 (9, 9)  to  C3 (9, 10)

## VP1  (4 pins)

- Q2 (28, 13)  to  C4 (29, 15)
- Q2 (28, 13)  to  J6 (33, 12)
- C4 (29, 15)  to  R9 (23, 16)

## VP2  (4 pins)

- Q3 (28, 18)  to  C5 (29, 20)
- Q3 (28, 18)  to  J6 (33, 16)
- C5 (29, 20)  to  R14 (23, 21)

Total: 33 nets, 102 links.
