# Power Passport V2.7 — prove the entire cited evidence record

The previous decision engine retrieves a pinned Knowledge Image, verifies its query receipt and checks whether the returned citation covers a complete structured `RECORD`. In V5, citation positions are **UTF-8 byte offsets**, not character indexes. Older Power Passport proof readers compared byte endpoints with Python character positions. On an original long bilingual synthetic industrial note, that comparison can claim a complete record even though the actual replay-verified query stopped before the end. No existing synthetic commercial decision was affected: all 33 archived records pass the strict byte check.

| Real local MCP control | Receipt byte range | Record byte range | Legacy character-bound comparison | New guard |
|---|---|---|---|---|
| Short multilingual record | [0, 212) | [83, 212) | passes | PASS |
| Long multilingual record (deliberate stress case) | [0, 1599) | [82, 2338) | passes | HOLD: record outside cited bytes |

Both real search receipts replay-verify. The latter receipt is valid for retrieval, but not sufficient for the full record. The synthetic record deliberately ends in a permission flag; permission must not be inferred from text outside the cited byte range. The new verifier rejects the partial citation rather than inventing an additional read or pretending replay authenticates a commercial assertion.

The [saved controls](evidence/report.json) include original source text, two pinned V5 images, actual query/receipt/CLI verify/cite, and exact manifest. The core range guard uses raw image bytes and validates types, integer boundaries, strict UTF-8, exactly one `RECORD` line, query inclusion inside the actual returned bytes, duplicate JSON keys and exact expected record identity. It also verifies the pinned image, receipt, query, object and state root with the installed official CLI before evaluating scope. The [commercial decision path](decision.py) consumes strictly verified records and recomputes the existing exact V2.5 decision model. A failed proof leaves no assignment and returns HOLD, not a cheaper speculative choice. No existing release file, artifact or model was modified.

## Check from a trusted repository checkout

```bash
npm --prefix v2 ci --ignore-scripts --no-audit --no-fund
export KNOLO_RUNTIME="$PWD/v2"
python -m unittest discover -s v2_7/tests
python v2_7/range_guard.py --check
python v2_7/decision.py judge --request v2_5/examples/budget-gap-request.json --proposal v2_5/examples/budget-gap-decision.json
```

To reproduce **new local** bilingual MCP receipts, use a separate destination (receipt IDs and image metadata can vary across builds):

```bash
python v2_7/probe.py --out "$(mktemp -d)"
```

`bash v2_7/reproduce.sh` runs the preserved earlier release regression, archived byte-range checks, actual fresh bilingual positive/negative controls, and verifies unchanged commercial decision semantics. It uses a temporary HOME and ignored npm install hooks. The new verifier is a read-only local proof and decision layer, not a claim about real site title, capacity, price, actual buyer demand or authority. The long input is intentionally synthetic. No additional competition entry, private data, customer material, wallet, or paid service. Apache-2.0; AI assistance disclosed.
