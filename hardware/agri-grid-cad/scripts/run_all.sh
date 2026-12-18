#!/bin/bash
# Rebuild every part, the conduit-size variants, the pictures and the slicer check.
# Output goes to the folder above scripts/ unless AGRI_CAD_OUT says otherwise.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export AGRI_CAD_OUT="${AGRI_CAD_OUT:-$(dirname "$HERE")}"
cd "$HERE"
python3 agri_grid_cad.py > "$AGRI_CAD_OUT/build.log" 2>&1
: > "$AGRI_CAD_OUT/variants.log"
for id in 26.2 26.6 27.0 27.4 27.8 28.0 28.2 28.6 29.0; do
  AGRI_S2_VARIANT_ONLY=1 AGRI_CONDUIT_ID=$id python3 agri_grid_cad.py >> "$AGRI_CAD_OUT/variants.log" 2>&1
done
python3 carrier_section.py
python3 field_layout.py > "$AGRI_CAD_OUT/field.log" 2>&1
python3 label_check.py
python3 section_plots.py > "$AGRI_CAD_OUT/sections.log" 2>&1
python3 render_sheet.py > "$AGRI_CAD_OUT/render.log" 2>&1
python3 slice_check.py > "$AGRI_CAD_OUT/slice.log" 2>&1
python3 merge_variants.py > "$AGRI_CAD_OUT/merge.log" 2>&1
echo ALLDONE
