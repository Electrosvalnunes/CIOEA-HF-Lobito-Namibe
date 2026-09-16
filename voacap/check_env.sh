#!/usr/bin/env bash
set -euo pipefail
ROOT="${VOACAP_ROOT:-$HOME/itshfbc}"
BASE="$(cd "$(dirname "$0")" && pwd)"
echo "VOACAP executable:"
voacapl -v
for f in "$ROOT/antennas/gp/txgp.ant" "$ROOT/antennas/gp/rxgp.ant"; do
  test -f "$f" || { echo "MISSING: $f" >&2; exit 1; }
done
echo "Antenna checksums:"
sha256sum "$ROOT/antennas/gp/txgp.ant" "$ROOT/antennas/gp/rxgp.ant"
python3 - "$BASE" <<'PY'
from pathlib import Path
import sys
base=Path(sys.argv[1])
files=sorted((base/'inputs').glob('R????.dat'))
if len(files)!=644:
    raise SystemExit(f'ERROR: expected 644 inputs, found {len(files)}')
for p in files:
    lines=p.read_text(encoding='ascii').splitlines()
    cards=[x for x in lines if x.startswith('CIRCUIT')]
    if len(cards)!=1:
        raise SystemExit(f'ERROR {p.name}: CIRCUIT count={len(cards)}')
    s=cards[0]
    try:
        if s[:10] != 'CIRCUIT   ': raise ValueError('prefix')
        float(s[10:15]);
        if s[15] not in 'NS': raise ValueError('TX N/S')
        float(s[16:25]);
        if s[25] not in 'EW': raise ValueError('TX E/W')
        float(s[26:35]);
        if s[35] not in 'NS': raise ValueError('RX N/S')
        float(s[36:45]);
        if s[45] not in 'EW': raise ValueError('RX E/W')
        if s[46:48] != '  ' or s[48] != 'S': raise ValueError('short path')
    except Exception as e:
        raise SystemExit(f'ERROR {p.name}: malformed fixed-width CIRCUIT card: {e}: {s!r}')
print('Input fixed-width preflight: 644/644 OK.')
PY
echo "Environment OK."
