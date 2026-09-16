#!/usr/bin/env python3
"""
Reproduce the internal historical-validation comparison reported in the methods.

Compares the archived historical Method-30 CSV with the TXGP/RXGP VOACAP output
on the 240 common hour × frequency points (24 hours × 10 frequencies).
"""
from pathlib import Path
import argparse
import re
import numpy as np
import pandas as pd

NUMBER = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)")
METRICS = [
    ("snr_dbhz","SNR"),
    ("rel","REL"),
    ("sdbw","S DBW"),
]
METRICS = sorted(METRICS, key=lambda x: len(x[1]), reverse=True)

def parse_txgp_output(path):
    freqs = [3,4,5,6,7,8,9,10,12,14]
    ncols = 1 + len(freqs)
    lines = Path(path).read_text(encoding="ascii", errors="replace").splitlines()
    rows = []
    auto = []
    i = 0
    while i < len(lines):
        s = lines[i].rstrip()
        if not s.endswith("FREQ"):
            i += 1
            continue
        nums = [float(x) for x in NUMBER.findall(s[:-4])]
        if len(nums) < 12:
            i += 1
            continue
        hour = int(round(nums[0]))
        auto_freq = nums[1]
        met = {}
        j = i+1
        while j < len(lines):
            ss = lines[j].rstrip()
            if ss.endswith("FREQ") or "END OF RUN" in ss:
                break
            for key, label in METRICS:
                if ss.endswith(label):
                    vals = [float(x) for x in NUMBER.findall(ss[:-len(label)])]
                    if len(vals) >= ncols:
                        met[key] = vals[:ncols]
                    break
            j += 1
        if len(met) == 3:
            auto.append((hour, auto_freq))
            for k, f in enumerate(freqs, start=1):
                rows.append({
                    "hour_utc":hour, "frequency_mhz":float(f),
                    "snr_dbhz_txgp":met["snr_dbhz"][k],
                    "rel_txgp":met["rel"][k],
                    "sdbw_txgp":met["sdbw"][k],
                })
        i = j
    return pd.DataFrame(rows), pd.DataFrame(auto, columns=["hour_utc","auto_txgp"])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--historical-csv", required=True)
    ap.add_argument("--txgp-output", required=True)
    args = ap.parse_args()

    hist = pd.read_csv(args.historical_csv)
    tx, auto = parse_txgp_output(args.txgp_output)

    m = hist.merge(tx, on=["hour_utc","frequency_mhz"], how="inner")
    if len(m) != 240:
        raise SystemExit(f"Expected 240 common points; found {len(m)}")

    stats = {
        "SNR correlation": m["snr_dbhz"].corr(m["snr_dbhz_txgp"]),
        "REL correlation": m["rel"].corr(m["rel_txgp"]),
        "SDBW correlation": m["s_dbw"].corr(m["sdbw_txgp"]),
        "SNR MAE dB": np.mean(np.abs(m["snr_dbhz"]-m["snr_dbhz_txgp"])),
        "REL MAE fraction": np.mean(np.abs(m["rel"]-m["rel_txgp"])),
        "SDBW MAE dB": np.mean(np.abs(m["s_dbw"]-m["sdbw_txgp"])),
    }
    for k,v in stats.items():
        print(f"{k}: {v:.6f}")

    hauto = hist.groupby("hour_utc", as_index=False)["auto_frequency_mhz"].first()
    ma = hauto.merge(auto, on="hour_utc")
    match = (ma["auto_frequency_mhz"].round(1) == ma["auto_txgp"].round(1)).mean()
    print(f"Automatic frequency match: {100*match:.1f}% ({len(ma)} hours)")

if __name__ == "__main__":
    main()
