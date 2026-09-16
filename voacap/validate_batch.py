#!/usr/bin/env python3
"""Audit the definitive VOACAP output ZIP and manifest."""
import argparse
import hashlib
import zipfile
import pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    args = ap.parse_args()

    with zipfile.ZipFile(args.zip) as z:
        manifest = pd.read_csv(z.open("manifest.csv"))
        if len(manifest) != 644:
            raise SystemExit(f"Manifest has {len(manifest)} rows instead of 644.")

        outputs = [n for n in z.namelist() if n.startswith("outputs/") and n.endswith(".out")]
        if len(outputs) != 644:
            raise SystemExit(f"ZIP has {len(outputs)} outputs instead of 644.")

        bad = []
        for row in manifest.itertuples(index=False):
            raw = z.read(f"outputs/{row.run}.out")
            text = raw.decode("ascii", errors="replace")
            if "*****END OF RUN*****" not in text:
                bad.append(row.run)

        if bad:
            raise SystemExit(f"Incomplete runs: {bad[:10]}")
        print("Audit OK: 644/644 VOACAP outputs completed with END OF RUN.")

if __name__ == "__main__":
    main()
