# Power Passport V2 | Evidence-to-Decision Engine
**CryptoLeaks · Knolo Open-Source Challenge, Lane 3 · Apache-2.0**

This extends the original industrial power tariff pack without changing its image, receipt or reproduction files. The problem: a seemingly cheap hosting quote can be commercially worse, insufficiently powered, stale, or misbound to the client's request even if the AI has retrieved a genuine rule or verified a real receipt.

## One workflow, three mounted packs

| Pack | Independent responsibility |
| --- | --- |
| Commercial | Meter boundary, PUE, billed versus delivered energy, rent, CAPEX and monthly charges |
| Capacity | Facility versus IT MW, committed and reserved capacity, independent confirmation and full service window |
| Evidence | Offer ID and immutable revision, dates, issuer, permission, supersession |

Each pack has four **original fictional** records (Alpha revisions 1 and 2, Beta, Gamma). Each is built as a separate V5 image, mounted in a separate disposable receiver, queried through the actual MCP server, then exported, verified and cited using Knolo CLI. Twelve real portable receipts are included, as are actual query results and verification/citation output. The release manifest lists each query, image SHA-256, state root, receipt SHA-256 and returned object ID. No customer or private data is present.

## Judge demo

Open [demo/index.html](demo/index.html) locally in a browser; download the file if GitHub displays its source rather than rendering it. No server, API, credentials or network required. Six scenarios and 18 decisions demonstrate:

- Original Alpha rate 3.8¢/facility kWh -> 5.900737¢/delivered IT kWh; independent capacity missing -> HOLD.
- New Alpha revision has a confirmed capacity record -> REVIEW. Beta at 5.2¢/IT kWh plus rent yields 5.474123¢/IT kWh and is the lower modeled rate among reviewable offers.
- Gamma at 3.0¢/facility kWh has $350,000 CAPEX amortized over 36 months, rent and other charges; 6.91181¢/IT kWh exceeds the 6¢ budget -> REJECT.
- A genuinely valid receipt for revision 1 attached to revision 2 -> HOLD, despite successful replay; a valid but superseded revision also -> HOLD.
- Change budget or required IT MW -> recompute the result without changing the original evidence.

The HTML is a **precomputed** presentation of actual CLI replay and independent verifier results, not a browser implementation of Knolo cryptography. It exposes expected receipt pins and a decision digest; failed proof binding is visibly separate from successful replay. A REVIEW result is not approval, external fact validation, supplier capacity certification or permission to buy.

## Reproduce

Use Node >=22 and Python >=3.11; exact tested Knolo package versions are CLI 6.2.13, Box 0.1.4, MCP 0.2.6, Core 6.2.7. The npm dependency lock contains integrity hashes. From repository root:

```sh
cd v2
npm ci --ignore-scripts --no-audit --no-fund
export KNOLO_RUNTIME="$PWD"
cd ..
python -m unittest discover -s v2/tests -v
python v2/passport.py alpha-r2
node v2/tests/demo.test.mjs
```

For direct Knolo verification (example, repeat for each pack and case):
```sh
node v2/node_modules/@knolo/cli/bin/knolo.mjs verify v2/artifacts/commercial/skills.v5
node v2/node_modules/@knolo/cli/bin/knolo.mjs receipt verify v2/artifacts/commercial/alpha-r2.receipt.json --pack v2/artifacts/commercial/skills.v5
node v2/node_modules/@knolo/cli/bin/knolo.mjs receipt cite v2/artifacts/commercial/alpha-r2.receipt.json --pack v2/artifacts/commercial/skills.v5
```

To regenerate from original sources, work in a **disposable copy** of the repo, archive the existing `v2/artifacts` and then run `python v2/make_sources.py`, `python v2/build_receipts.py` and `python v2/make_demo.py`. New images/receipts may have different digests; never reuse an old receipt against a rebuilt image. Build uses empty temporary HOME directories, only the included skills, and read-only mounts; never point at private memories, files or transcripts. No paid service is required.

## Independent verifier and threat model

1. The trusted **release manifest** pins the three images and expected receipt bundles per offer revision. Knolo verifies replay and policy authorization; cite verifies the bundle digest. The independent verifier then reads the actual cited object from the verified V5 image via Knolo Core and checks that the record falls inside the returned citation range and exactly matches the pinned release record. It rejects swapped, wrong revision and tampered proof.
2. Separate arithmetic uses Python Decimal, not an LLM's response: delivered IT energy = MW × 1000 × hours × availability × utilization; facility billing multiplies by PUE, IT billing does not. Fixed rent and charges plus straight-line CAPEX (not DCF) are retained during downtime. Compare unrounded effective cost to the request boundary. Capacity = (facility MW − committed MW − reserved MW)/PUE, with a hard gate on demonstrated simultaneous service-window capacity. The offer-specific fictional ledgers are not evidence of distinct real sites; do not aggregate capacity across offers.
3. Request, expected pins, release manifest hash, proof status, and result are bound into a deterministic decision digest. A valid receipt does not authenticate an application answer. check_agent compares a proposed answer against a freshly recomputed trusted reference, including the exact scope; a self-consistent claim digest alone is not proof.

HOLD on unavailable/invalid/expired/superseded/unbound evidence or incompatible assumptions. REJECT only on verified modeled budget/capacity shortfalls; REVIEW only on passed modeled checks. Ranking is limited to REVIEW candidates. All contract terms, financing, taxes, maintenance, rights, operational performance and counterparty evidence must be independently verified before any real decision. The release root is a trusted distribution input, not a signature from a supplier; a malicious maintainer replacing the entire release is outside this threat model.

## Tests and disclosure

37 Python tests, including 1,000 deterministic randomized arithmetic comparisons against a separate exact Fraction oracle; real V5 image and receipt corruption checks; genuine other-offer and other-revision receipt substitution; stale and superseded data; invalid fields, boundaries, contradictory capacity and miscomputed agent answer. Browser script checks run separately in Node with a minimal DOM harness (not a real-browser screenshot). All outputs are synthetic. OpenAI assisted construction, testing and documentation. No competitor code copied. Original Knolo dependencies remain under their licenses. This is an upgrade to the existing CryptoLeaks Lane 3 entry, not a second entry or prize claim.
