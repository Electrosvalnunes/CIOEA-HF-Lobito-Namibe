# Revision R1 – additional analyses (response to reviewers)

New analyses added in the first revision of the manuscript:

| Analysis | Script(s) | Output |
|---|---|---|
| Land fraction of each port–vessel path (1 km GLOBE land mask, `global-land-mask`) | `millington.py` (function `segments`), `figs.py` | `results/land_fraction_90.csv`, `figures/Figure_1_map.png` |
| Millington mixed-path ground wave (ITU-R P.368, LFMF) | `millington.py` | `results/gw_millington_90x10.csv` |
| ITU-R P.372 noise and P.533 reliability (ITURHFProp) | `run_p533.py`, `run_p533_city.py`, `t.in`, `tcity.in` | `results/gw_p372_by_slot.csv.gz` |
| Ground-wave C/N0 (median and 90%) | `combine.py` and inline code in the manuscript workflow | `results/R2c1_groundwave_pct_slots_meeting_45dBHz.csv` |
| VOACAP sensitivity (antenna, power, REQ.SNR, observed SSN, isotropic) | `run_scen.py`, `analyze_scen.py`, `par_patched.py`, `antennas/*.ant` | `results/scenario_summary.csv`, `results/table_sw_sensitivity.csv` |
| VOACAP vs ITU-R P.533 (isotropic antennas) | `run_p533.py`, inline comparison | `results/voacap_vs_p533_iso.csv` |

Software: VOACAPL 0.7.7 (jawatson/voacapl), proplib-lfmf 1.1.0, ITURHFProp (ITU-R-Study-Group-3/ITU-R-HF), global-land-mask, ppigrf (IGRF).
Note: scripts use absolute paths from the original working environment; adjust the paths at the top of each script before running.
