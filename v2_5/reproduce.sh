#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash v2_4/reproduce.sh
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp" XDG_CONFIG_HOME="$tmp/config" XDG_CACHE_HOME="$tmp/cache" KNOLO_RUNTIME="$PWD/v2"
python -m unittest discover -s v2_5/tests
python v2_5/commercial_proof.py fresh > "$tmp/commercial.json"
python - "$tmp/commercial.json" <<'PY'
import sys,json
r=json.load(open(sys.argv[1]));assert r['status']=='PASS' and r['queries_verified']==3
print('Three additional fresh commercial schedule MCP queries verified')
PY
for name in budget-gap verified-under-budget all-over-budget facility-meter shared-daily-fee; do
 python v2_5/commercial_gate.py judge --request "v2_5/examples/$name-request.json" --proposal "v2_5/examples/$name-decision.json"
done
for case in 'budget-gap false-cheap-approval' 'shared-daily-fee false-double-counted-days'; do
 read -r req bad <<< "$case"
 set +e
 python v2_5/commercial_gate.py judge --request "v2_5/examples/$req-request.json" --proposal "v2_5/examples/$bad.json"
 rc=$?
 set -e
 test "$rc" = 2
done
echo 'Commercial QA PASS; two rehashed false commercial claims rejected.'
