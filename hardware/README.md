# AGRI-GRID hardware: print and PCB files

Everything needed to 3D-print the Node-A1 parts and to build or order its electronics.

| Folder | What it is |
|---|---|
| `agri-grid-cad/v2.3-fixed/` | **Print this set for the finals.** The v2.3 design with the four fixes (reed-level firmware hold, reed decoding, 0.5 mm lid tongue, carrier-board bosses) and the Stream 2 cartridge in all nine 32 mm conduit sizes. Start with `CHANGES-v2.3a.md`. |
| `agri-grid-cad/pcb/v1.1/` | **PCB to order.** ESP32 and ESP-12F mainboards (95 × 60 mm, 2 layers) and the two probe oscillator boards: KiCad files, Gerber zips, parts lists, pick-and-place, assembly drawings, STEP/STL and each mainboard fitted in the enclosure. Start with `PCB-GUIDE-v1.1.md` and `BOARD-CONTENTS.md`. |
| `agri-grid-cad/pcb/perfboard/` | The perfboard build to make first: layout pictures and the wire list. |
| `agri-grid-cad/stl`, `step`, `scripts`, `PRINT-GUIDE.md` | The v2.4 parts set and its print guide. |
| `agri-grid-cad/docs`, `research`, `renders` | Reviews, research notes and pictures behind the designs. |

Printer settings assumed: Bambu A1, PETG, 0.4 mm nozzle. No PCB has been built yet, so treat the first board as a test and check the rails at TP1 to TP3 before fitting modules.
