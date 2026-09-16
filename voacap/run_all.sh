#!/usr/bin/env bash
set -euo pipefail
ROOT="${VOACAP_ROOT:-$HOME/itshfbc}"
BASE="$(cd "$(dirname "$0")" && pwd)"
IN="$BASE/inputs"
OUT="$BASE/outputs"
LOG="$BASE/logs"
mkdir -p "$OUT" "$LOG"
"$BASE/check_env.sh"

command -v voacapl >/dev/null || { echo "voacapl not found" >&2; exit 1; }
for f in "$ROOT/antennas/gp/txgp.ant" "$ROOT/antennas/gp/rxgp.ant"; do
  test -f "$f" || { echo "Missing antenna: $f" >&2; exit 1; }
done

mapfile -t files < <(find "$IN" -maxdepth 1 -type f -name 'R????.dat' | sort)
total=${#files[@]}
if [ "$total" -ne 644 ]; then
  echo "Expected 644 input files, found $total" >&2; exit 1
fi

count=0
for src in "${files[@]}"; do
  base=$(basename "$src" .dat)
  count=$((count+1))
  if [ -s "$OUT/$base.out" ] && grep -q '\*\*\*\*\*END OF RUN\*\*\*\*\*' "$OUT/$base.out"; then
    printf '[%03d/%03d] %s SKIP (complete)\n' "$count" "$total" "$base"
    continue
  fi
  cp "$src" "$ROOT/run/$base.dat"
  rm -f "$ROOT/run/$base.out"
  printf '[%03d/%03d] %s RUN\n' "$count" "$total" "$base"
  if voacapl "$ROOT" "$base.dat" "$base.out" >"$LOG/$base.log" 2>&1; then
    if ! grep -q '\*\*\*\*\*END OF RUN\*\*\*\*\*' "$ROOT/run/$base.out"; then
      echo "Run did not reach END OF RUN: $base" >&2
      cat "$LOG/$base.log" >&2
      exit 1
    fi
    mv "$ROOT/run/$base.out" "$OUT/$base.out"
    rm -f "$ROOT/run/$base.dat"
  else
    echo "VOACAP failed at $base; see $LOG/$base.log" >&2
    cat "$LOG/$base.log" >&2
    exit 1
  fi
done

cd "$BASE"
python3 - <<'PYZIP'
from pathlib import Path
import zipfile
base=Path.cwd()
out=base/'CIOEA_HF_outputs_v3_1.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(base/'manifest.csv','manifest.csv')
    z.write(base/'README.txt','README.txt')
    for p in sorted((base/'outputs').glob('R????.out')):
        z.write(p, f'outputs/{p.name}')
print(f'Created {out}')
PYZIP

echo "All 644 runs completed successfully."
