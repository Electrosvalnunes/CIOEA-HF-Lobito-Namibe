#!/usr/bin/env bash
set -euo pipefail

BASE="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-python3}"

mkdir -p "$BASE/reproduced/voacap" "$BASE/reproduced/p368" "$BASE/reproduced/integrated" "$BASE/reproduced/figures"

echo "[1/6] Auditing VOACAP batch..."
"$PY" "$BASE/voacap/validate_batch.py" \
  --zip "$BASE/data/raw/CIOEA_HF_outputs_v3_1.zip"

echo "[2/6] Parsing VOACAP outputs..."
"$PY" "$BASE/voacap/parse_voacap_outputs.py" \
  --zip "$BASE/data/raw/CIOEA_HF_outputs_v3_1.zip" \
  --out-dir "$BASE/reproduced/voacap"

echo "[3/6] VOACAP analysis..."
"$PY" "$BASE/analysis/analyze_voacap.py" \
  --fixed "$BASE/reproduced/voacap/fixed_frequency_results_34776.csv" \
  --auto "$BASE/reproduced/voacap/auto_muf_results_3864.csv" \
  --out-dir "$BASE/reproduced/voacap"

echo "[4/6] P.368 analysis..."
"$PY" "$BASE/analysis/analyze_p368.py" \
  --input "$BASE/data/raw/P368_LFMF_marine_full_geometry_810cases.csv" \
  --out-dir "$BASE/reproduced/p368"

echo "[5/6] Integrating models..."
"$PY" "$BASE/analysis/integrate_voacap_p368.py" \
  --voacap-best "$BASE/reproduced/voacap/best_frequency_by_slot_3864.csv" \
  --p368 "$BASE/data/raw/P368_LFMF_marine_full_geometry_810cases.csv" \
  --out-dir "$BASE/reproduced/integrated"

echo "[6/6] Figures..."
"$PY" "$BASE/analysis/make_figures.py" \
  --fixed "$BASE/reproduced/voacap/fixed_frequency_results_34776.csv" \
  --best "$BASE/reproduced/voacap/best_frequency_by_slot_3864.csv" \
  --p368 "$BASE/data/raw/P368_LFMF_marine_full_geometry_810cases.csv" \
  --integrated "$BASE/reproduced/integrated/integrated_90_geometries.csv" \
  --path-summary "$BASE/reproduced/integrated/summary_by_path_bin.csv" \
  --out-dir "$BASE/reproduced/figures"

"$PY" "$BASE/analysis/make_study_area_figure.py" \
  --integrated "$BASE/reproduced/integrated/integrated_90_geometries.csv" \
  --output "$BASE/reproduced/figures/Figura_area_estudo_geometrias.png"

echo "Reproduction pipeline completed."
