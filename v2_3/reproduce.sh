#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp" XDG_CONFIG_HOME="$tmp/config" XDG_CACHE_HOME="$tmp/cache" KNOLO_RUNTIME="$PWD/v2"
npm --prefix v2 ci --ignore-scripts --no-audit --no-fund
python -m unittest discover -s v2/tests
python -m unittest discover -s v2_1/tests
node v2/tests/demo.test.mjs
python -m unittest discover -s v2_2/tests
python -m unittest discover -s v2_3/tests
python v2_2/proof.py fresh > "$tmp/capacity.json"
python v2_3/authority_proof.py fresh > "$tmp/authority.json"
python - "$tmp/capacity.json" "$tmp/authority.json" <<'PY'
import sys,json
for p in sys.argv[1:]:
 d=json.load(open(p));assert d["status"]=="PASS" and d["queries_verified"]==6
print("12 fresh receipt queries verified across capacity + authority")
PY
for name in authority-hold west-reroute joint-rights-hold west-overcapacity; do
  python v2_3/authority_gate.py judge --request "v2_3/examples/$name-request.json" --proposal "v2_3/examples/$name-decision.json"
done
set +e
python v2_3/authority_gate.py judge --request v2_3/examples/authority-hold-request.json --proposal v2_3/examples/false-authority-proposal.json
rc=$?
set -e
test "$rc" = 2
echo "Combined physical and authority gates PASS; false authority claim rejected."
