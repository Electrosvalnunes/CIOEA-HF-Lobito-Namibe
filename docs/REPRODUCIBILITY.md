# Reproducibility notes

## Scientific outputs used in the manuscript

The repository includes the raw definitive VOACAP output ZIP and the definitive
810-case P.368/LFMF CSV so that all principal article results can be regenerated.

The central reported quantities are derived from:
- `data/raw/CIOEA_HF_outputs_v3_1.zip`
- `data/raw/P368_LFMF_marine_full_geometry_810cases.csv`

## Best-frequency rule

For each VOACAP run × UTC slot, the selected fixed frequency is determined by:
1. highest REL;
2. highest SNRxx if REL ties;
3. highest median SNR if still tied;
4. lower frequency if still tied.

This reproduces the 3,864-slot best-frequency dataset used in the article.

## Interpretation rule

P.368 received power (dBm) and VOACAP reliability (REL) are not equivalent
metrics. The article compares their spatial tendencies on the same maritime
geometries but does not combine their values into a single link budget.
