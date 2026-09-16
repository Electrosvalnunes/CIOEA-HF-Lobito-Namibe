#!/usr/bin/env python3
from pathlib import Path
import csv
import json
from datetime import datetime, timezone

from ITS.Propagation.LFMF import LFMF, Polarization

# ============================================================
# ITU-R P.368 / NTIA-ITS LFMF 1.1.0
# Ground-wave baseline for the CIOEA HF maritime study
# ============================================================

# Baseline assumptions fixed after the validated 2-NM pilot
H_TX_M = 10.0
H_RX_M = 10.0
P_TX_W = 80.0
N_S = 301.0
EPSILON_R = 70.0
SIGMA_S_PER_M = 5.0
POL = Polarization.Vertical

# Same frequency set used in the VOACAP study
FREQUENCIES_MHZ = [3.00, 4.12, 6.23, 8.29, 12.35, 16.53, 18.83, 22.16, 25.11]

# Offshore distances requested in the study
DISTANCES_NM = [2, 5, 12, 20, 40]

# 1 nautical mile = 1.852 km exactly
NM_TO_KM = 1.852

OUTDIR = Path.home() / "P368_LFMF_CIOEA"
OUTDIR.mkdir(parents=True, exist_ok=True)

RESULTS_CSV = OUTDIR / "P368_LFMF_groundwave_45cases.csv"
BEST_CSV = OUTDIR / "P368_LFMF_best_by_distance.csv"
METADATA_JSON = OUTDIR / "P368_LFMF_metadata.json"

METHOD_NAME = {
    0: "Flat Earth Curve",
    1: "Residue Series",
}

rows = []

print("============================================================")
print("ITU-R P.368 / NTIA-ITS LFMF — 45-case ground-wave matrix")
print("============================================================")
print(f"TX/RX heights : {H_TX_M:.1f} / {H_RX_M:.1f} m")
print(f"TX power      : {P_TX_W:.1f} W")
print(f"N_s           : {N_S:.1f} N-units")
print(f"epsilon_r     : {EPSILON_R:.1f}")
print(f"sigma         : {SIGMA_S_PER_M:.2f} S/m")
print("polarization  : Vertical")
print()

case_no = 0
total = len(DISTANCES_NM) * len(FREQUENCIES_MHZ)

for d_nm in DISTANCES_NM:
    d_km = d_nm * NM_TO_KM

    for f_mhz in FREQUENCIES_MHZ:
        case_no += 1

        r = LFMF(
            H_TX_M,
            H_RX_M,
            f_mhz,
            P_TX_W,
            N_S,
            d_km,
            EPSILON_R,
            SIGMA_S_PER_M,
            POL,
        )

        method_code = int(r.method)
        method_name = METHOD_NAME.get(method_code, f"Unknown({method_code})")

        row = {
            "case": case_no,
            "distance_nm": d_nm,
            "distance_km": d_km,
            "frequency_mhz": f_mhz,
            "A_btl_db": float(r.A_btl__db),
            "E_dBuVm": float(r.E__dBuVm),
            "P_rx_dbm": float(r.P_rx__dbm),
            "method_code": method_code,
            "method_name": method_name,
            "h_tx_m": H_TX_M,
            "h_rx_m": H_RX_M,
            "P_tx_W": P_TX_W,
            "N_s": N_S,
            "epsilon_r": EPSILON_R,
            "sigma_S_per_m": SIGMA_S_PER_M,
            "polarization": "Vertical",
        }
        rows.append(row)

        print(
            f"[{case_no:02d}/{total}] "
            f"{d_nm:>2} NM ({d_km:6.3f} km) | "
            f"{f_mhz:5.2f} MHz | "
            f"Loss={r.A_btl__db:8.3f} dB | "
            f"E={r.E__dBuVm:8.3f} dBuV/m | "
            f"Prx={r.P_rx__dbm:8.3f} dBm | "
            f"{method_name}"
        )

# Save the full 45-case matrix
fieldnames = list(rows[0].keys())
with RESULTS_CSV.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)

# Operational summary: strongest ground-wave result at each distance.
# Max P_rx == max E == min A_btl for fixed Ptx/antenna assumptions.
best_rows = []
for d_nm in DISTANCES_NM:
    candidates = [r for r in rows if r["distance_nm"] == d_nm]
    best = max(candidates, key=lambda x: x["P_rx_dbm"])
    best_rows.append({
        "distance_nm": best["distance_nm"],
        "distance_km": best["distance_km"],
        "best_frequency_mhz": best["frequency_mhz"],
        "min_A_btl_db": best["A_btl_db"],
        "max_E_dBuVm": best["E_dBuVm"],
        "max_P_rx_dbm": best["P_rx_dbm"],
        "method_code": best["method_code"],
        "method_name": best["method_name"],
    })

with BEST_CSV.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(best_rows[0].keys()))
    w.writeheader()
    w.writerows(best_rows)

metadata = {
    "model": "NTIA/ITS LFMF",
    "python_package": "proplib-lfmf==1.1.0",
    "study_component": "ITU-R P.368 ground-wave baseline",
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "n_cases": total,
    "distances_nm": DISTANCES_NM,
    "distances_km": [d * NM_TO_KM for d in DISTANCES_NM],
    "frequencies_mhz": FREQUENCIES_MHZ,
    "baseline": {
        "h_tx_m": H_TX_M,
        "h_rx_m": H_RX_M,
        "P_tx_W": P_TX_W,
        "N_s": N_S,
        "epsilon_r": EPSILON_R,
        "sigma_S_per_m": SIGMA_S_PER_M,
        "polarization": "Vertical",
    },
    "interpretation_note": (
        "Ground-wave outputs are analysed separately from VOACAP sky-wave outputs. "
        "Do not add received powers from the two models directly."
    ),
}
METADATA_JSON.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

print()
print("============================================================")
print("COMPLETED SUCCESSFULLY")
print("============================================================")
print("Full matrix :", RESULTS_CSV)
print("Best by dist:", BEST_CSV)
print("Metadata    :", METADATA_JSON)
