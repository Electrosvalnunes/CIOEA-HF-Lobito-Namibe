# HF Propagation for Maritime Communications: Lobito–Namibe

Reproducibility repository for the article:

**Predictive Analysis of HF Propagation for Maritime Communications along Angola's Southern Coast: Link Reliability at the Ports of Lobito and Namibe**

Authors: **Osvaldo Ló Nunes Sebastião** and **Fernando Paulo Salvador**.

## Scope

The study evaluates two propagation regimes separately:

1. **Ionospheric / sky-wave** using VOACAP/VOACAPL.
2. **Surface-wave / ground-wave** using NTIA/ITS LFMF associated with ITU-R P.368.

The models are **not power-summed**. Their outputs are analyzed as complementary
propagation regimes.

## Definitive experimental design

### VOACAP
- 92 directed geometries
- 7 months (June–December 2026)
- 644 VOACAP jobs
- 6 UTC slots per job: 04, 08, 12, 16, 20, 24 (= 00 UTC)
- 9 fixed frequencies: 3.00, 4.12, 6.23, 8.29, 12.35, 16.53, 18.83, 22.16, 25.11 MHz
- 34,776 fixed-frequency evaluations
- Method 20
- 80 W
- REQ.REL = 90%
- REQ.SNR = 45 dB-Hz
- minimum take-off angle = 3°
- TX/RX antenna models: TXGP/RXGP

### P.368/LFMF
- 90 maritime geometries
- same 9 frequencies
- 810 final cases
- 80 W
- hTX = hRX = 10 m
- Ns = 301 N-units
- relative permittivity = 70
- conductivity = 5 S/m
- vertical polarization
- homogeneous smooth-sea baseline

## Repository layout

```text
voacap/       VOACAP input generation, environment checks, batch execution and parsing
p368/         exact LFMF scripts and maritime geometry manifest
analysis/     summary, integration and figure-generation scripts
validation/   historical-control material and validation script
data/         raw outputs, processed data and manifests
figures/      figures used while preparing the article
docs/         additional reproducibility notes
```

See `CODE_INDEX.md` for which scripts were executed exactly during the study and
which scripts consolidate the interactive analysis into reproducible programs.

## Python environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The P.368 scripts require `proplib-lfmf==1.1.0`.

## VOACAP environment

VOACAPL is external software and is not bundled in this repository. The study
used VOACAPL 0.7.7 / VOACAP core 16.1207W.

Install VOACAPL separately, then ensure that the validated antenna files exist at:

```text
~/itshfbc/antennas/gp/txgp.ant
~/itshfbc/antennas/gp/rxgp.ant
```

See `THIRD_PARTY.md` and `voacap/ANTENNA_CHECKSUMS.txt`.

## Recreate the 644 VOACAP inputs

From the `voacap/` directory:

```bash
python generate_inputs_from_manifest.py --manifest manifest.csv --out-dir inputs
```

The script verifies every generated file against the SHA-256 stored in the
manifest. All 644 definitive inputs were verified byte-for-byte.

## Execute VOACAP batch

From `voacap/`:

```bash
chmod +x check_env.sh run_all.sh
./check_env.sh
./run_all.sh
```

The exact runner used in the study is preserved unchanged.

## Parse raw VOACAP results

```bash
python voacap/parse_voacap_outputs.py   --zip data/raw/CIOEA_HF_outputs_v3_1.zip   --out-dir reproduced/voacap
```

Expected sizes:
- 34,776 fixed-frequency rows
- 3,864 automatic-frequency rows

## Reproduce analyses and figures

The full post-processing pipeline can be run with:

```bash
chmod +x analysis/reproduce_all.sh
./analysis/reproduce_all.sh
```

Outputs will be created under `reproduced/`.

## Historical consistency check

The methods section reports an internal consistency comparison between a
historical archived Method-30 dataset and the TXGP/RXGP reproduction. Run:

```bash
python validation/compare_historical_voacap.py   --historical-csv validation/voacap_historical_method30.csv   --txgp-output validation/hgp_output.txt
```

Expected approximate results:
- SNR correlation: 0.984
- REL correlation: 0.973
- SDBW correlation: 0.988
- SNR MAE: 3.23 dB
- REL MAE: 0.0453 (4.53 percentage points)
- automatic frequency match: 100% over 24 hours

This is an **internal computational consistency check**, not field validation.

## Scientific limitations

- VOACAP results are predictions, not field measurements.
- The −145 dBW noise input is a controlled baseline, not measured Angolan maritime noise.
- TXGP/RXGP are reproducible reference antenna models, not claimed ship installations.
- The P.368 baseline treats maritime links as homogeneous smooth sea.
- No direct power summation between VOACAP and P.368 is performed.
- No universal ground-wave/sky-wave crossover distance is claimed.

## License

Original repository scripts are provided under the MIT License. External
software, standards and antenna files retain their own terms. See
`THIRD_PARTY.md`.
