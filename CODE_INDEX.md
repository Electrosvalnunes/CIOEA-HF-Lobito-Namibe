# Code index and provenance

This repository separates **exact scripts that were executed during the study**
from **consolidated reproducibility scripts** created from the interactive
analysis steps used to produce the article.

## Exact scripts executed

### VOACAP
- `voacap/check_env.sh`
- `voacap/run_all.sh`

These are extracted unchanged from the definitive `v3.1` batch package.

### P.368 / LFMF
- `p368/run_p368_lfmf_45cases.py`
- `p368/run_p368_full_marine_810cases.py`

These are the scripts used for the controlled 45-case pilot and definitive
90-geometries × 9-frequencies matrix.

## Consolidated reproducibility scripts

Some analysis was performed interactively while the article was developed.
The following scripts consolidate those same operations into auditable,
standalone programs:

- `voacap/generate_inputs_from_manifest.py`
- `voacap/parse_voacap_outputs.py`
- `voacap/validate_batch.py`
- `analysis/analyze_voacap.py`
- `analysis/analyze_p368.py`
- `analysis/integrate_voacap_p368.py`
- `analysis/make_figures.py`
- `analysis/make_study_area_figure.py`
- `validation/compare_historical_voacap.py`
- `analysis/reproduce_all.sh`

The input generator was verified against all 644 SHA-256 hashes stored in the
definitive manifest: all 644 generated files match byte-for-byte.
