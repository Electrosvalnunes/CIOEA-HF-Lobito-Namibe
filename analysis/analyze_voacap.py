#!/usr/bin/env python3
"""
Generate the VOACAP derived datasets and summary tables used in the article.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

def pct_ge(s, threshold):
    return 100.0 * (s >= threshold).mean()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixed", required=True)
    ap.add_argument("--auto", required=False)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.fixed)

    # Best fixed frequency for each run × UTC:
    # 1) REL, 2) SNRxx, 3) SNR, 4) lower frequency.
    best = (
        df.sort_values(
            ["run", "utc", "rel", "snrxx_dbhz", "snr_dbhz", "frequency_mhz"],
            ascending=[True, True, False, False, False, True],
        )
        .groupby(["run", "utc"], as_index=False, sort=False)
        .first()
    )

    bins = [0, 50, 100, 150, 200, 250, 300, 350, 400]
    best["path_bin_km"] = pd.cut(best["path_km"], bins=bins, right=False)

    if len(best) != 3864:
        raise SystemExit(f"Expected 3,864 best-frequency slots; got {len(best)}")

    best.to_csv(out/"best_frequency_by_slot_3864.csv", index=False)

    # Fixed-frequency summary
    sf = (
        df.groupby("frequency_mhz")
        .agg(
            mean_rel=("rel", "mean"),
            median_rel=("rel", "median"),
            max_rel=("rel", "max"),
            mean_snr=("snr_dbhz", "mean"),
            mean_snr90=("snrxx_dbhz", "mean"),
            pct_rel_ge_50=("rel", lambda s: pct_ge(s, 0.50)),
            pct_rel_positive=("rel", lambda s: 100.0 * (s > 0).mean()),
        )
        .reset_index()
    )
    sf.to_csv(out/"summary_by_frequency.csv", index=False)

    sm = (
        best.groupby(["month", "ssn"])
        .agg(
            mean_best_rel=("rel", "mean"),
            median_best_rel=("rel", "median"),
            max_best_rel=("rel", "max"),
            mean_best_snr=("snr_dbhz", "mean"),
            mean_best_snr90=("snrxx_dbhz", "mean"),
            pct_rel_ge_50=("rel", lambda s: pct_ge(s, 0.50)),
        )
        .reset_index()
    )
    sm.to_csv(out/"summary_by_month.csv", index=False)

    ss = (
        best.groupby("scenario")
        .agg(
            slots=("rel", "size"),
            mean_best_rel=("rel", "mean"),
            median_best_rel=("rel", "median"),
            max_best_rel=("rel", "max"),
            mean_best_snr=("snr_dbhz", "mean"),
            mean_best_snr90=("snrxx_dbhz", "mean"),
            pct_rel_ge_50=("rel", lambda s: pct_ge(s, 0.50)),
            pct_rel_ge_70=("rel", lambda s: pct_ge(s, 0.70)),
            pct_rel_ge_90=("rel", lambda s: pct_ge(s, 0.90)),
        )
        .reset_index()
    )
    ss.to_csv(out/"summary_by_scenario.csv", index=False)

    su = (
        best.groupby("utc")
        .agg(
            mean_best_rel=("rel", "mean"),
            median_best_rel=("rel", "median"),
            max_best_rel=("rel", "max"),
            mean_best_snr=("snr_dbhz", "mean"),
            mean_best_snr90=("snrxx_dbhz", "mean"),
            pct_rel_ge_50=("rel", lambda s: pct_ge(s, 0.50)),
            modal_best_frequency_mhz=("frequency_mhz", lambda s: s.value_counts().idxmax()),
        )
        .reset_index()
    )
    su.to_csv(out/"summary_by_utc.csv", index=False)

    sp = (
        best.groupby("path_bin_km", observed=False)
        .agg(
            slots=("rel", "size"),
            mean_best_rel=("rel", "mean"),
            median_best_rel=("rel", "median"),
            mean_best_snr=("snr_dbhz", "mean"),
            mean_best_snr90=("snrxx_dbhz", "mean"),
        )
        .reset_index()
    )
    sp.to_csv(out/"summary_by_path_length.csv", index=False)

    so = (
        best[best["scenario"].isin(["Terra-Mar", "Mar-Terra"])]
        .groupby(["scenario", "offshore_nm"])
        .agg(
            mean_path_km=("path_km", "mean"),
            mean_best_rel=("rel", "mean"),
            median_best_rel=("rel", "median"),
            max_best_rel=("rel", "max"),
            mean_best_snr=("snr_dbhz", "mean"),
            mean_best_snr90=("snrxx_dbhz", "mean"),
        )
        .reset_index()
    )
    so.to_csv(out/"summary_by_offshore_distance.csv", index=False)

    sr = (
        best[best["scenario"].isin(["Terra-Mar", "Mar-Terra"])]
        .groupby(["scenario", "route_position_pct"])
        .agg(
            mean_path_km=("path_km", "mean"),
            mean_best_rel=("rel", "mean"),
            median_best_rel=("rel", "median"),
            mean_best_snr=("snr_dbhz", "mean"),
            mean_best_snr90=("snrxx_dbhz", "mean"),
        )
        .reset_index()
    )
    sr.to_csv(out/"summary_by_route_position.csv", index=False)

    print("VOACAP analysis complete.")
    print(f"Global mean best REL: {best['rel'].mean():.6f}")
    print(f"Global max best REL:  {best['rel'].max():.2f}")
    print(f"Slots REL >= 0.90:    {(best['rel'] >= 0.90).sum()}")

if __name__ == "__main__":
    main()
