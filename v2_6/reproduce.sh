#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python v2_6/review_data.py --check
python -m unittest discover -s v2_6/tests
node v2_6/tests/dom.test.mjs
bash v2_5/reproduce.sh
echo 'Reviewer exhibit and full local proof regression PASS.'
