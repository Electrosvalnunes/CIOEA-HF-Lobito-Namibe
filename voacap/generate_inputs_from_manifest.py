#!/usr/bin/env python3
"""
Recreate the 644 definitive VOACAP input files exactly from manifest.csv.

The generated ASCII files are byte-for-byte reproducible and are checked
against the SHA-256 stored in the manifest.

Usage:
  python generate_inputs_from_manifest.py --manifest manifest.csv --out-dir inputs
"""
from pathlib import Path
import argparse
import hashlib
import pandas as pd

def hemisphere(value: float, latitude: bool) -> str:
    if latitude:
        return "N" if value >= 0 else "S"
    return "E" if value >= 0 else "W"

def render_input(row) -> str:
    txlat, txlon = float(row.tx_lat), float(row.tx_lon)
    rxlat, rxlon = float(row.rx_lat), float(row.rx_lon)
    freqs = [float(x) for x in str(row.frequencies_mhz).split(";")]

    lines = [
        f"COMMENT    CIOEA HF definitive v3.1 | {row.run} | {row.original_run_id}",
        "LINEMAX    9999",
        f"COEFFS    {row.coefficients}",
        "TIME          4   24    4    1",
        f"MONTH      {int(row.year)} {int(row.month):.2f}",
        f"SUNSPOT     {float(row.ssn):.1f}",
        f"LABEL     {str(row.tx_label):<20}{str(row.rx_label):<20}",
        (
            f"CIRCUIT   {abs(txlat):05.2f}{hemisphere(txlat, True)}"
            f"    {abs(txlon):05.2f}{hemisphere(txlon, False)}"
            f"    {abs(rxlat):05.2f}{hemisphere(rxlat, True)}"
            f"    {abs(rxlon):05.2f}{hemisphere(rxlon, False)}  S     0"
        ),
        (
            f"SYSTEM     1.00  {abs(int(row.noise_3mhz_dbw)):3d} 3.00"
            f"   {int(row.req_rel_pct):2d}{float(row.req_snr_dbhz):5.2f}"
            f" {float(row.min_toa_deg):.2f} 0.10"
        ),
        "FPROB      1.00 1.00 1.00 0.00",
        (
            f"ANTENNA       1    1    2   30     0.000 "
            f"{str(row.tx_antenna):<24}0.0    {float(row.tx_power_kw):.4f}"
        ),
        (
            f"ANTENNA       2    2    2   30     0.000 "
            f"{str(row.rx_antenna):<24}0.0    0.0000"
        ),
        "FREQUENCY " + "".join(f"{f:5.2f}" for f in freqs) + " 0.00 0.00",
        f"METHOD       {int(row.method):2d}    0",
        "EXECUTE",
        "QUIT",
    ]
    return "\n".join(lines) + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="manifest.csv")
    ap.add_argument("--out-dir", default="inputs")
    args = ap.parse_args()

    manifest = pd.read_csv(args.manifest)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    if len(manifest) != 644:
        raise SystemExit(f"Expected 644 manifest rows; found {len(manifest)}")

    failures = []
    for row in manifest.itertuples(index=False):
        text = render_input(row)
        raw = text.encode("ascii")
        sha = hashlib.sha256(raw).hexdigest()
        if sha != str(row.sha256_input):
            failures.append((row.run, sha, row.sha256_input))
        (out / str(row.input_file)).write_bytes(raw)

    if failures:
        for item in failures[:10]:
            print("HASH MISMATCH:", item)
        raise SystemExit(f"{len(failures)} inputs failed SHA-256 validation.")

    print(f"Generated and verified 644/644 inputs in {out}")

if __name__ == "__main__":
    main()
