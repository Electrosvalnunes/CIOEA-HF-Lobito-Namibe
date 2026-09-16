#!/usr/bin/env python3
"""
Integrate VOACAP and P.368 results on the same 90 maritime geometries.

Important:
- No received-power summation is performed.
- The models remain physically and metrically separate.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

GEOM = [
    "scenario","link_direction","vessel_movement","route_position_pct","offshore_nm",
    "tx_label","rx_label","tx_lat","tx_lon","rx_lat","rx_lon","path_km","path_nm"
]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voacap-best", required=True)
    ap.add_argument("--p368", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    vb = pd.read_csv(args.voacap_best)
    gw = pd.read_csv(args.p368)

    vb = vb[vb["scenario"].isin(["Terra-Mar", "Mar-Terra"])].copy()

    vgeom = (
        vb.groupby(GEOM, dropna=False)
        .agg(
            voacap_mean_best_REL=("rel", "mean"),
            voacap_median_best_REL=("rel", "median"),
            voacap_max_best_REL=("rel", "max"),
            voacap_mean_best_SNR_dBHz=("snr_dbhz", "mean"),
            voacap_mean_best_SNR90_dBHz=("snrxx_dbhz", "mean"),
            voacap_modal_best_freq_MHz=("frequency_mhz", lambda s: s.value_counts().idxmax()),
        )
        .reset_index()
    )

    p3 = gw[gw["frequency_mhz"].eq(3.0)].copy()

    integrated = vgeom.merge(
        p3[GEOM + ["geometry_id","P_rx_dbm","A_btl_db","E_dBuVm","method_name"]],
        on=GEOM,
        how="inner",
        validate="one_to_one",
    )

    if len(integrated) != 90:
        raise SystemExit(f"Expected 90 integrated geometries; got {len(integrated)}")

    bins = [0,50,100,150,200,250,300,350,400]
    labels = ["0–50","50–100","100–150","150–200","200–250","250–300","300–350","350–400"]
    integrated["path_bin_km"] = pd.cut(
        integrated["path_km"], bins=bins, labels=labels, right=False
    )

    summary = (
        integrated.groupby("path_bin_km", observed=False)
        .agg(
            geometries=("geometry_id","count"),
            mean_path_km=("path_km","mean"),
            P368_3MHz_mean_Prx_dBm=("P_rx_dbm","mean"),
            P368_3MHz_min_Prx_dBm=("P_rx_dbm","min"),
            P368_3MHz_max_Prx_dBm=("P_rx_dbm","max"),
            VOACAP_mean_best_REL=("voacap_mean_best_REL","mean"),
            VOACAP_mean_best_SNR_dBHz=("voacap_mean_best_SNR_dBHz","mean"),
        )
        .reset_index()
    )

    integrated.to_csv(out/"integrated_90_geometries.csv", index=False)
    summary.to_csv(out/"summary_by_path_bin.csv", index=False)

    r_path_p368 = integrated["path_km"].corr(integrated["P_rx_dbm"])
    r_path_voa = integrated["path_km"].corr(integrated["voacap_mean_best_REL"])
    r_p368_voa = integrated["P_rx_dbm"].corr(integrated["voacap_mean_best_REL"])

    print(f"Pearson r(path, P.368 P_rx @3 MHz) = {r_path_p368:.6f}")
    print(f"Pearson r(path, VOACAP mean best REL) = {r_path_voa:.6f}")
    print(f"Pearson r(P.368 P_rx, VOACAP REL) = {r_p368_voa:.6f}")

if __name__ == "__main__":
    main()
