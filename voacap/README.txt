CIOEA HF Maritime Study — Definitive VOACAPL Batch v3.1
=====================================================

STATUS
------
This package is the definitive sky-wave batch following the historical validation and Method-20 pilot.
It contains 644 short-name VOACAP input jobs (R0001.dat ... R0644.dat), mapped in manifest.csv.

FROZEN BASELINE
---------------
VOACAPL: 0.7.7 / VOACAP core 16.1207W
Method: 20 (Complete System Performance)
Coefficients: CCIR
Path: Short
Times: 04, 08, 12, 16, 20, 24 UTC (24 = 00 UTC)
Months: June through December 2026
Monthly SSN: inherited from the validated design manifest (KFprediML series)
TX power at antenna input: 0.080 kW (80 W)
TX antenna: gp/txgp.ant
RX antenna: gp/rxgp.ant
Noise at 3 MHz: -145 dBW (controlled baseline for all receivers)
REQ.REL: 90%
REQ.SNR: 45 dB-Hz (VOACAP documented convention; raw output header abbreviates dB)
Minimum take-off angle: 3 degrees
Frequencies: 3.00, 4.12, 6.23, 8.29, 12.35, 16.53, 18.83, 22.16, 25.11 MHz

DESIGN
------
92 directed geometries x 7 months = 644 jobs.
Each job contains 6 UTC slots x 9 fixed frequencies = 54 fixed-frequency evaluations.
Total fixed-frequency evaluations = 34,776.

Scenarios:
A Terra->Mar: Porto do Namibe to vessel positions; vessel movement Lobito->Namibe.
B Terra<->Terra: Lobito->Namibe and Namibe->Lobito.
C Mar->Terra: vessel positions to Porto do Lobito; vessel movement Namibe->Lobito.

Maritime positions use 9 along-coast locations (10%..90%) and offshore distances 2, 5, 12, 20, 40 NM.
The 9-location discretization is a methodological sampling choice, not a claim of continuous vessel tracking.

IMPORTANT SCIENTIFIC SCOPE
--------------------------
These jobs model the VOACAP ionospheric/sky-wave component. Ground-wave is NOT combined with these powers and will be analysed separately under ITU-R P.368.
The -145 dBW noise level is a controlled comparison baseline, not a field measurement of actual maritime noise.
TXGP/RXGP are reproducible VOACAP reference ground-plane models; they are not claimed to represent a specific ship antenna installation.

PILOT P01
---------
The Method-20 pilot (July, SSN 85.9, Lobito->Namibe historical-control coordinates) executed successfully.
No tested fixed frequency reached REL >= 90% at the six UTC slots under the frozen baseline. This is a result, not an execution failure.

RUN
---
From WSL/Ubuntu, extract this package to a Linux filesystem and run:

  chmod +x check_env.sh run_all.sh
  ./check_env.sh
  ./run_all.sh

The runner is resumable: if an output already exists, it is skipped.
On completion it creates CIOEA_HF_outputs_v3_1.zip in the package directory.

V3.1 FIX
--------
This revision fixes the fixed-width CIRCUIT card formatting for longitudes.
The earlier v3 package zero-padded some longitudes (for example 012.13), shifting
Fortran columns and causing ANTCALC to fail at the first job. Scientific settings,
coordinates, SSN values, antennas, powers, frequencies and scenario design are unchanged.
All 644 CIRCUIT cards passed a fixed-column preflight before packaging.
