#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash v2_6/reproduce.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp" XDG_CONFIG_HOME="$tmp/config" XDG_CACHE_HOME="$tmp/cache" KNOLO_RUNTIME="$PWD/v2"
python -m unittest discover -s v2_7/tests
python v2_7/range_guard.py --check > "$tmp/range-audit.json"
python v2_7/probe.py --out "$tmp/fixture" > "$tmp/fixture-report.json"
python v2_7/decision_regression.py
python - "$tmp/range-audit.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]));assert r['status']=='PASS' and r['records']==33
print('All 33 archived record byte ranges verified.')
PY
