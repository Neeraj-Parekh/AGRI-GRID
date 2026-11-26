# AGRI-GRID — READ THIS FIRST

**Everything useful in this folder has been collected and annotated in [`CONTEXT-PACK/`](CONTEXT-PACK/).**

| File | What it is |
|---|---|
| [`CONTEXT-PACK/00-START-HERE.md`](CONTEXT-PACK/00-START-HERE.md) | **Master index.** Answers the schematic / firmware / component-register / receiving-side / V1-results / budget-and-deployment questions, the reading order, the live design contradictions, and the gap list. |
| [`CONTEXT-PACK/CONTEXT-BRIEF.md`](CONTEXT-PACK/CONTEXT-BRIEF.md) | **Project state in one read.** Architecture, power budget, RF regulation, sensor trade-offs, mechanical findings, the ingest contract, the scorecard, and the 15 open unknowns. |
| [`CONTEXT-PACK/FILE-MANIFEST.md`](CONTEXT-PACK/FILE-MANIFEST.md) | **Every file** with size, path and authority mark. |
| [`build_context_pack.sh`](build_context_pack.sh) | Rebuilds the pack. Re-run it after adding files. |

**Pack contents (375 files, 93 MB):**

```
01-project-core/      17  authoritative core docs (concept, build plan, component register,
                          corrections, unknown register, dimension table, logic narrative,
                          fabrication questionnaire)
02-round2-audits/     16  13 adversarial audits + collection index + master synthesis
03-cad-3d/           118  CAD docs, 3 .blend files, 50 vendor STEP files, 7 PDF drawing
                          sheets, 51 Blender/CAD scripts, mechanical-contract.json
04-research-library/  58  AWD + methane papers, govt reports, agri stats, Agri Stack,
                          carbon credits, LoRa technical, hackathon references
05-software/          72  FastAPI backend (20 routes), React frontend (53 files),
                          scoring/guard scripts
06-hardware-photos/   17  node, board, kit and paddy imagery
07-datasheets/        19  real manufacturer PDFs
08-sourcing-budget/    2  India sourcing, 3-level priced BOM, market benchmarks
09-assets/            47  PPT assets, V2 renders, audit renders
10-cross-project-research/ 6  optional, other projects
```

**Three things that do not exist anywhere in this tree, and are the real gaps:**

1. **Firmware** — zero lines. The contract is `backend/agri_api.py:153`; the acceptance test is
   `backend/verify_round2.py`; `arduino-cli` + ESP32 core 3.3.8 are installed in
   `/mnt/20265E15265DEC72/study/CODE/linux_venv`.
2. **Schematic / netlist / PCB** — the de-facto topology is in
   `documentation/round2/AUDIT-ELECTRICAL-POWER.md`; the only pin map is in
   `AGRI-GRID-BUILD-PLAN.md` §5.
3. **Any hardware measurement** — 10 of 11 test rows are `OPEN`.

**Also still blocking:** `documentation/round2/QUESTIONNAIRE-FABRICATION.md` — 33 blank questions,
of which 5 (A2, A4, C3, D1–D3, D9) change the design.
