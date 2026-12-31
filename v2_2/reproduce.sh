#!/usr/bin/env bash
# Run from any directory in a checked-out repository.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp"
export XDG_CONFIG_HOME="$tmp/config"
export XDG_CACHE_HOME="$tmp/cache"
export KNOLO_RUNTIME="$PWD/v2"
npm --prefix v2 ci --ignore-scripts --no-audit --no-fund
python -m unittest discover -s v2/tests
python -m unittest discover -s v2_1/tests
node v2/tests/demo.test.mjs
python -m unittest discover -s v2_2/tests
python v2_2/proof.py fresh > "$tmp/fresh.json"
python - "$tmp/fresh.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]));assert r['status']=='PASS' and r['queries_verified']==6
print('Fresh MCP queries verified:',r['queries_verified'])
PY
python v2_2/portfolio.py judge --request v2_2/examples/forced-conflict-request.json --proposal v2_2/examples/forced-conflict-decision.json
set +e
python v2_2/portfolio.py judge --request v2_2/examples/forced-conflict-request.json --proposal v2_2/examples/false-allocation-proposal.json
rc=$?
set -e
test "$rc" = 2
echo "Portfolio full regression PASS; false allocation rejected."
