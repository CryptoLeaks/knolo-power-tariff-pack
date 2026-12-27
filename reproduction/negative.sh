set -euo pipefail
python3 - <<'PY'
from pathlib import Path
p=Path('/work/receiver/image/skills.v5')
data=bytearray(p.read_bytes())
data[-1]^=1
Path('/work/receiver/tampered.v5').write_bytes(data)
PY
if node /work/node_modules/@knolo/cli/bin/knolo.mjs receipt verify /work/receiver/power-tariff.receipt.json --pack /work/receiver/tampered.v5 > /work/receiver/tamper-result.txt 2>&1; then echo TAMPER_UNEXPECTED_PASS; exit 41; else echo TAMPER_REJECTED; fi
