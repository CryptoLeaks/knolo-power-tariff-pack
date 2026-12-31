#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash v2_3/reproduce.sh
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp" XDG_CONFIG_HOME="$tmp/config" XDG_CACHE_HOME="$tmp/cache" KNOLO_RUNTIME="$PWD/v2"
python -m unittest discover -s v2_4/tests
python v2_4/temporal_proof.py fresh > "$tmp/temporal.json"
python - "$tmp/temporal.json" <<'PY'
import sys,json
r=json.load(open(sys.argv[1]));assert r['status']=='PASS' and r['queries_verified']==6
print('Six additional fresh time-scoped receipt queries verified')
PY
for name in late-utility-gap early-known-cap early-covered-fit expired-denial overlaps-denial crossing-small-load; do
 python v2_4/temporal_gate.py judge --request "v2_4/examples/$name-request.json" --proposal "v2_4/examples/$name-decision.json"
done
for bad in false-certain-reject false-approve; do
 set +e
 python v2_4/temporal_gate.py judge --request v2_4/examples/late-utility-gap-request.json --proposal "v2_4/examples/$bad.json"
 rc=$?
 set -e
 test "$rc" = 2
done
echo 'Temporal QA PASS; both false claims rejected.'
