#!/usr/bin/env python3
"""
Parse the definitive VOACAP Method-20 batch.

The parser is robust to adjacent negative fixed-width numbers (e.g. -6.9-10.0),
which can occur in VOACAP text output.

Outputs:
  fixed_frequency_results_34776.csv
  auto_muf_results_3864.csv

Usage:
  python parse_voacap_outputs.py \
      --zip ../data/raw/CIOEA_HF_outputs_v3_1.zip \
      --out-dir ../data/processed/voacap_reparsed
"""
from pathlib import Path
import argparse
import re
import zipfile
import pandas as pd

NUMBER = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)")
METRICS = [
    ("tangle_deg", "TANGLE"),
    ("delay_ms", "DELAY"),
    ("virtual_height_km", "V HITE"),
    ("mufday", "MUFday"),
    ("loss_db", "LOSS"),
    ("dbu", "DBU"),
    ("sdbw", "S DBW"),
    ("ndbw", "N DBW"),
    ("snr_dbhz", "SNR"),
    ("rpwrg_db", "RPWRG"),
    ("rel", "REL"),
    ("mprob", "MPROB"),
    ("s_prb", "S PRB"),
    ("sig_lw", "SIG LW"),
    ("sig_up", "SIG UP"),
    ("snr_lw", "SNR LW"),
    ("snr_up", "SNR UP"),
    ("tgain_db", "TGAIN"),
    ("rgain_db", "RGAIN"),
    ("snrxx_dbhz", "SNRxx"),
]
METRICS_BY_LONGEST_LABEL = sorted(METRICS, key=lambda x: len(x[1]), reverse=True)

def parse_output(text: str, run: str, fixed_freqs):
    ncols = 1 + len(fixed_freqs)  # automatic frequency + fixed frequencies
    lines = text.splitlines()
    fixed_rows, auto_rows = [], []
    i = 0

    while i < len(lines):
        line = lines[i].rstrip()
        if not line.endswith("FREQ"):
            i += 1
            continue

        nums = [float(x) for x in NUMBER.findall(line[:-4])]
        if len(nums) < 2 + len(fixed_freqs):
            i += 1
            continue

        utc_raw = int(round(nums[0]))
        auto_muf = nums[1]
        metrics = {}

        j = i + 1
        while j < len(lines):
            s = lines[j].rstrip()
            if s.endswith("FREQ") or "END OF RUN" in s:
                break
            for key, label in METRICS_BY_LONGEST_LABEL:
                if s.endswith(label):
                    vals = [float(x) for x in NUMBER.findall(s[:-len(label)])]
                    if len(vals) >= ncols:
                        metrics[key] = vals[:ncols]
                    break
            j += 1

        missing = [key for key, _ in METRICS if key not in metrics]
        if missing:
            raise ValueError(f"{run}, UTC={utc_raw}: missing {missing}")

        utc = 0 if utc_raw == 24 else utc_raw

        ar = dict(run=run, utc_raw=utc_raw, utc=utc, auto_muf_mhz=auto_muf)
        for key, _ in METRICS:
            ar[key] = metrics[key][0]
        auto_rows.append(ar)

        for idx, freq in enumerate(fixed_freqs, start=1):
            rr = dict(
                run=run,
                utc_raw=utc_raw,
                utc=utc,
                frequency_mhz=float(freq),
                auto_muf_mhz=auto_muf,
            )
            for key, _ in METRICS:
                rr[key] = metrics[key][idx]
            fixed_rows.append(rr)

        i = j

    if len(fixed_rows) != 6*len(fixed_freqs) or len(auto_rows) != 6:
        raise ValueError(
            f"{run}: expected 54 fixed rows and 6 auto rows; "
            f"found {len(fixed_rows)} and {len(auto_rows)}"
        )
    return fixed_rows, auto_rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(args.zip) as z:
        manifest = pd.read_csv(z.open("manifest.csv"))
        if len(manifest) != 644:
            raise SystemExit(f"Expected 644 runs; found {len(manifest)}")

        fixed, auto = [], []
        for row in manifest.itertuples(index=False):
            name = f"outputs/{row.run}.out"
            text = z.read(name).decode("ascii", errors="replace")
            if "*****END OF RUN*****" not in text:
                raise ValueError(f"Incomplete VOACAP output: {row.run}")
            freqs = [float(x) for x in str(row.frequencies_mhz).split(";")]
            frows, arows = parse_output(text, row.run, freqs)
            fixed.extend(frows)
            auto.extend(arows)

    fdf = pd.DataFrame(fixed).merge(manifest, on="run", how="left", validate="many_to_one")
    adf = pd.DataFrame(auto).merge(manifest, on="run", how="left", validate="many_to_one")

    if len(fdf) != 34776 or len(adf) != 3864:
        raise SystemExit("Unexpected parsed row count.")

    fdf.to_csv(out/"fixed_frequency_results_34776.csv", index=False)
    adf.to_csv(out/"auto_muf_results_3864.csv", index=False)

    print(f"Fixed-frequency rows: {len(fdf):,}")
    print(f"Automatic-frequency rows: {len(adf):,}")
    print("Parsing completed successfully.")

if __name__ == "__main__":
    main()
