#!/usr/bin/env python3
"""Summarize the definitive 810-case P.368/LFMF maritime matrix."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.input)

    if len(df) != 810 or df["geometry_id"].nunique() != 90:
        raise SystemExit("Expected 810 rows and 90 geometries.")

    idx = df.groupby("geometry_id")["P_rx_dbm"].idxmax()
    best = df.loc[idx].copy().sort_values("path_km")
    best.to_csv(out/"P368_best_frequency_by_geometry.csv", index=False)

    sf = (
        df.groupby("frequency_mhz")
        .agg(
            mean_Prx_dBm=("P_rx_dbm", "mean"),
            min_Prx_dBm=("P_rx_dbm", "min"),
            max_Prx_dBm=("P_rx_dbm", "max"),
            mean_loss_dB=("A_btl_db", "mean"),
            min_loss_dB=("A_btl_db", "min"),
            max_loss_dB=("A_btl_db", "max"),
            flat_cases=("method_name", lambda s: int((s == "Flat Earth Curve").sum())),
            residue_cases=("method_name", lambda s: int((s == "Residue Series").sum())),
        )
        .reset_index()
    )
    sf.to_csv(out/"P368_summary_by_frequency.csv", index=False)

    p3 = df[df["frequency_mhz"].eq(3.0)].copy()
    off = (
        p3.groupby(["scenario", "offshore_nm"])
        .agg(
            mean_path_km=("path_km", "mean"),
            mean_Prx_dBm=("P_rx_dbm", "mean"),
            min_Prx_dBm=("P_rx_dbm", "min"),
            max_Prx_dBm=("P_rx_dbm", "max"),
        )
        .reset_index()
    )
    off.to_csv(out/"P368_3MHz_summary_by_offshore.csv", index=False)

    print("P.368 analysis complete.")
    print("Best frequency counts:")
    print(best["frequency_mhz"].value_counts().sort_index())
    print(f"3 MHz P_rx range: {p3.P_rx_dbm.min():.3f} to {p3.P_rx_dbm.max():.3f} dBm")
    print("Methods:")
    print(df["method_name"].value_counts())

if __name__ == "__main__":
    main()
