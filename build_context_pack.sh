#!/usr/bin/env bash
# AGRI-GRID — assemble the curated context pack.
# Copies every useful artefact into a flat, self-describing tree.
# Hardlinks are used for large binaries so the pack costs ~no extra disk.
set -euo pipefail

SRC="/mnt/20265E15265DEC72/study/CODE/HACKATHON/temp"
PK="$SRC/CONTEXT-PACK"
EXCL=( -path '*/node_modules/*' -o -path '*/.venv/*' -o -path '*/__pycache__/*' -o -path '*/.git/*' )

mkdir -p "$PK"/{01-project-core,02-round2-audits,03-cad-3d/{docs,models,cad,blender-scripts},04-research-library,05-software/{backend,frontend,scoring},06-hardware-photos,07-datasheets,08-sourcing-budget,09-assets,10-cross-project-research}

copy() { # copy <src-rel> <dst-dir>
  [ -e "$SRC/$1" ] || return 0
  cp -l "$SRC/$1" "$2/" 2>/dev/null || cp "$SRC/$1" "$2/" 2>/dev/null || true
}
copy_many() { # copy_many <dst-dir> <src-rel>...
  local dst="$1"; shift
  for f in "$@"; do copy "$f" "$dst"; done
}

# ---------- 01 project core ----------
copy_many "$PK/01-project-core" \
  AGRI-GRID-CONCEPT-NOTE.md \
  AGRI-GRID-BUILD-PLAN.md \
  AGRI-GRID-V2-COMPONENT-REGISTER.md \
  AGRI-GRID-PPT-PROMPT.md \
  ATTRIBUTION.md \
  README-AGRI-GRID-WEBSITE.md \
  README-QUICK-START.md
copy_many "$PK/01-project-core" \
  documentation/round2/AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md \
  documentation/round2/AGRI-GRID-V2-HARDWARE-PACKAGE.md \
  documentation/round2/AGRI-GRID-V2-UNKNOWN-REGISTER.md \
  documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md \
  documentation/round2/LOGIC-NARRATIVE.md \
  documentation/round2/QUESTIONNAIRE-FABRICATION.md \
  documentation/round2/PLAN-CYCLE5-REALITY-LOGIC.md \
  documentation/round2/STRUCTURAL-CLOSURE-P4-P8.md \
  documentation/round2/PROMPT-BLENDER-MCP.md \
  documentation/round2/PROMPT-3D-INSTRUMENT.md

# ---------- 02 round2 audits ----------
copy_many "$PK/02-round2-audits" \
  documentation/round2/AUDIT-COLLECTION-INDEX.md \
  documentation/round2/AUDIT-MASTER-SYNTHESIS.md \
  documentation/round2/AUDIT-APPEARANCE.md \
  documentation/round2/AUDIT-BACKEND-SAR.md \
  documentation/round2/AUDIT-CROSS-ASSEMBLY.md \
  documentation/round2/AUDIT-ELECTRICAL-POWER.md \
  documentation/round2/AUDIT-ELECTRONICS.md \
  documentation/round2/AUDIT-ENCLOSURE.md \
  documentation/round2/AUDIT-EXPORT-INTEGRITY.md \
  documentation/round2/AUDIT-FRONTEND.md \
  documentation/round2/AUDIT-MOUNT-STRUCTURE.md \
  documentation/round2/AUDIT-PROVENANCE.md \
  documentation/round2/AUDIT-RESEARCH-COVERAGE.md \
  documentation/round2/AUDIT-SENSORS.md \
  documentation/round2/AGRI-GRID-V2-RESEARCH-COVERAGE-MATRIX.md \
  documentation/round2/AGRI-GRID-V2-REFERENCE-RECONCILIATION.md

# ---------- 03 cad / 3d ----------
copy_many "$PK/03-cad-3d/docs" \
  AGRI-GRID-3D-MODEL-PROMPT.md \
  AGRI-GRID-3D-MODEL-GAPS.md \
  AGRI-GRID-3D-DATASHEET-AUDIT.md \
  documentation/round2/AGRI-GRID-V2-CAD-WORKFLOW.md
for f in models/*.blend; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/03-cad-3d/models/" 2>/dev/null || cp "$SRC/$f" "$PK/03-cad-3d/models/" 2>/dev/null || true; done
for f in documentation/round2/cad/*.FCStd documentation/round2/cad/*/*.FCStd documentation/round2/cad/*.step documentation/round2/cad/*/*.step; do
  [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/03-cad-3d/cad/" 2>/dev/null || true
done
find "$SRC/documentation/round2/cad/drawings" -type f -name '*.pdf' -exec cp -l {} "$PK/03-cad-3d/cad/" \; 2>/dev/null || true
for f in frontend/public/blender/*.py frontend/public/blender/*.json frontend/public/blender/*.sh frontend/public/blender/README.md frontend/public/blender/FARM-WORLD-NOTES.md; do
  [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/03-cad-3d/blender-scripts/" 2>/dev/null || true
done
find "$SRC/documentation/round2/cad/scripts" -name '*.py' -exec cp -l {} "$PK/03-cad-3d/blender-scripts/" \; 2>/dev/null || true

# ---------- 04 research library ----------
copy_many "$PK/04-research-library" documentation/MASTER-INDEX.md documentation/SUMMARY.md
for d in awd-papers methane-papers govt-reports agriculture-stats agri-stack carbon-credits lora-technical hackathon-references; do
  mkdir -p "$PK/04-research-library/$d"
  find "$SRC/documentation/$d" -type f -name '*.md' -exec cp -l {} "$PK/04-research-library/$d/" \; 2>/dev/null || true
done

# ---------- 05 software ----------
for f in backend/*.py backend/requirements.txt; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/05-software/backend/" 2>/dev/null || true; done
mkdir -p "$PK/05-software/backend/space"
for f in backend/space/*.py; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/05-software/backend/space/" 2>/dev/null || true; done
mkdir -p "$PK/05-software/frontend/src"
cp -rl "$SRC/frontend/src/." "$PK/05-software/frontend/src/" 2>/dev/null || true
cp -l "$SRC/frontend/package.json" "$PK/05-software/frontend/" 2>/dev/null || true
for f in score_docs.py score_plan.py score_ppt_prompt.py score_round2.py guard_docs.py guard_plan.py guard_ppt_prompt.py guard_round2.py; do
  [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/05-software/scoring/" 2>/dev/null || true
done
cp -l "$SRC/autoresearch-results.tsv" "$PK/05-software/scoring/" 2>/dev/null || true

# ---------- 06 hardware photos ----------
for f in frontend/public/hardware/*.jpg; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/06-hardware-photos/" 2>/dev/null || true; done
for f in frontend/public/imagery/*.jpg; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/06-hardware-photos/" 2>/dev/null || true; done

# ---------- 07 datasheets ----------
find "$SRC/documentation/round2/datasheets" -type f -name '*.pdf' -exec cp -l {} "$PK/07-datasheets/" \; 2>/dev/null || true

# ---------- 08 sourcing / budget ----------
copy_many "$PK/08-sourcing-budget" \
  documentation/round2/AGRI-GRID-V2-SOURCING-BOM-CAD.md \
  govt-awards-comparison.md

# ---------- 09 assets ----------
mkdir -p "$PK/09-assets/ppt" "$PK/09-assets/renders-v2" "$PK/09-assets/renders-audit"
for f in ppt/assets/*.png; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/09-assets/ppt/" 2>/dev/null || true; done
for f in out/render-v2/*.png; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/09-assets/renders-v2/" 2>/dev/null || true; done
for f in models/audit-renders/*.png; do [ -e "$SRC/$f" ] && cp -l "$SRC/$f" "$PK/09-assets/renders-audit/" 2>/dev/null || true; done

# ---------- 10 cross-project research (optional) ----------
copy_many "$PK/10-cross-project-research" \
  all-themes-projects.md \
  hackathon-projects-database.md \
  hackathon-research.md \
  ultimate-project-blueprint.md \
  jal-suraksha-v2-research.md \
  jal-suraksha-v3-research.md

echo "=== context pack built ==="
du -sh "$PK"
find "$PK" -type f | wc -l
