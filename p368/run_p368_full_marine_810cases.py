#!/usr/bin/env python3
from pathlib import Path
import csv, json
from datetime import datetime, timezone
from ITS.Propagation.LFMF import LFMF, Polarization

# Place P368_marine_geometry_manifest_90.csv in the same directory as this script.
HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "P368_marine_geometry_manifest_90.csv"

OUTDIR = Path.home() / "P368_LFMF_CIOEA_full_geometry"
OUTDIR.mkdir(parents=True, exist_ok=True)

OUTCSV = OUTDIR / "P368_LFMF_marine_full_geometry_810cases.csv"
META = OUTDIR / "P368_LFMF_marine_full_geometry_metadata.json"

FREQUENCIES_MHZ = [3.00,4.12,6.23,8.29,12.35,16.53,18.83,22.16,25.11]

# Baseline already validated in the 2-NM pilot
H_TX_M = 10.0
H_RX_M = 10.0
P_TX_W = 80.0
N_S = 301.0
EPSILON_R = 70.0
SIGMA_S_PER_M = 5.0
POL = Polarization.Vertical

METHOD_NAME = {0:"Flat Earth Curve", 1:"Residue Series"}

with MANIFEST.open(newline="", encoding="utf-8") as f:
    geoms = list(csv.DictReader(f))

rows = []
total = len(geoms) * len(FREQUENCIES_MHZ)
case = 0

print("P.368/LFMF full marine geometry matrix")
print(f"Geometries: {len(geoms)} | Frequencies: {len(FREQUENCIES_MHZ)} | Cases: {total}")

for g in geoms:
    d_km = float(g["path_km"])
    for freq in FREQUENCIES_MHZ:
        case += 1
        r = LFMF(
            H_TX_M, H_RX_M, freq, P_TX_W, N_S, d_km,
            EPSILON_R, SIGMA_S_PER_M, POL
        )
        m = int(r.method)
        row = dict(g)
        row.update({
            "case": case,
            "frequency_mhz": freq,
            "A_btl_db": float(r.A_btl__db),
            "E_dBuVm": float(r.E__dBuVm),
            "P_rx_dbm": float(r.P_rx__dbm),
            "method_code": m,
            "method_name": METHOD_NAME.get(m, f"Unknown({m})"),
            "h_tx_m": H_TX_M,
            "h_rx_m": H_RX_M,
            "P_tx_W": P_TX_W,
            "N_s": N_S,
            "epsilon_r": EPSILON_R,
            "sigma_S_per_m": SIGMA_S_PER_M,
            "polarization": "Vertical",
        })
        rows.append(row)
        print(f"[{case:03d}/{total}] {g['geometry_id']} | {g['scenario']} | "
              f"d={d_km:.2f} km | {freq:.2f} MHz | "
              f"Prx={r.P_rx__dbm:.2f} dBm | {METHOD_NAME.get(m,m)}")

with OUTCSV.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

metadata = {
    "model": "NTIA/ITS LFMF",
    "python_package": "proplib-lfmf==1.1.0",
    "study_component": "ITU-R P.368 homogeneous-sea ground-wave over actual marine link lengths",
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "n_geometries": len(geoms),
    "n_frequencies": len(FREQUENCIES_MHZ),
    "n_cases": total,
    "baseline": {
        "h_tx_m": H_TX_M, "h_rx_m": H_RX_M, "P_tx_W": P_TX_W,
        "N_s": N_S, "epsilon_r": EPSILON_R, "sigma_S_per_m": SIGMA_S_PER_M,
        "polarization": "Vertical"
    },
    "important_limitation": (
        "Each path is treated as homogeneous smooth sea over the full port-vessel great-circle "
        "distance. This is a maritime baseline, not a mixed land/sea path solution."
    ),
    "integration_note": (
        "Do not add P.368 and VOACAP received powers directly. Compare them as separate propagation regimes."
    )
}
META.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

print("\nCOMPLETED SUCCESSFULLY")
print("Output:", OUTCSV)
print("Metadata:", META)
