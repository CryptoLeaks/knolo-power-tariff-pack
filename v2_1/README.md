# Power Passport 2.1 · Agent claim gate and independent fresh replay
This release preserves V1 and V2 byte-for-byte. It adds an executable boundary
for an agent's machine-readable business decision, not another fabricated
knowledge image or a promise that a supplier's claim is true.

## What changed and why
An audit of the original V2 Python helper reproduced two defects on a genuinely
verified Beta revision 1 decision. Python dictionary equality treats `true` as
`1`, so substituting a boolean for the offer revision and retaining the original
digest incorrectly passed the old comparison. An extra top-level claim was also
ignored. A real consuming agent needs strict, full-envelope validation, a
trusted request that does not come from the claimant, and an independently
recomputed result. V2.1 implements that boundary rather than changing the
historic V2 examples.

| Check | V2 helper | 2.1 executable gate |
|---|---|---|
| Correct verified structured answer | accepted | ACCEPT / exit 0 |
| Valid retrieval, wrong typed revision, old digest | erroneously accepted | REJECT / exit 2 |
| Extra undisclosed top-level claim | erroneously accepted | REJECT / exit 2 |
| False price with recomputed claim digest | rejected | REJECT / exit 2; identifies exact mismatching field |
| Independent proof cannot be replayed | helper alone has no executable boundary | ABSTAIN / exit 3 |
| Valid proof and correctly scoped business HOLD | accepted structured answer, not an approval | ACCEPT with business_status HOLD |

The gate requires exact JSON fields, rejects duplicate keys, floats instead of
decimal strings, non-JSON numbers, oversized input, excessive nesting, invalid
Unicode and wrong request types. It recomputes the claimant's canonical digest
and compares canonical bytes, not Python's type-coercing equality. An untrusted
candidate never chooses the trusted offer, request, image or arbitrary file path.
The local reference is freshly computed by the underlying V2 CLI/Core verifier.
This is a bounded local application trust model, not cryptographic proof of external
supplier authority or a signature of a remote agent.

## Reproduce from a clean checkout
Python 3.11+, Node 22+; same pinned V2 dependencies. Make no external API/model calls.
Installation needs npm registry access once. All subsequent checks are local.

```sh
cd v2
npm ci --ignore-scripts --no-audit --no-fund
export KNOLO_RUNTIME="$PWD"
cd ..
python -m unittest discover -s v2/tests -v
python -m unittest discover -s v2_1/tests -v
node v2/tests/demo.test.mjs
python v2_1/replay_live.py > fresh-replay.json
```

Then give an agent the trusted request and check its proposed full decision
envelope independently. The included examples are the actual verified V2 Beta
record, a type-confused claim, and a rehashed false price. The request and offer
are separate trusted caller inputs.

```sh
python v2_1/agent_gate.py decide --offer beta-r1 --request v2_1/examples/request.json
python v2_1/agent_gate.py judge --offer beta-r1 --request v2_1/examples/request.json --proposal v2_1/examples/valid-proposal.json
python v2_1/agent_gate.py judge --offer beta-r1 --request v2_1/examples/request.json --proposal v2_1/examples/wrong-type-same-digest.json
python v2_1/agent_gate.py judge --offer beta-r1 --request v2_1/examples/request.json --proposal v2_1/examples/wrong-price-rehashed.json
```

The first judge command exits 0; both negative commands exit 2 intentionally.
This tool also accepts a proposal from stdin (`--proposal -`); it never takes a
trusted request from the same stream. See [actual CLI output](examples/cli-results.txt).

## Fresh local MCP replay (not just the committed receipt files)
[Fresh report](fresh-replay-report.json) records 12 new actual local
MCP searches across three independently mounted committed images in disposable
receiver directories, then official export/verify/cite for every fresh receipt.
Every returned object ID, byte range and excerpt matches the archived query;
the parsed record independently matches the cited object obtained directly from
the V5 image. Fresh receipt IDs are expected to differ from the archived IDs.
The **original 12 portable bundles** remain in [V2 artifacts](../v2/artifacts).
The report is a record of actual fresh execution; use the script to reproduce.

QA: 37 prior Python tests plus 18 new tests (including 500 seeded mutated
claims that must never be accepted); the existing six-scenario offline demo's
Node DOM checks still pass. Other regression cases include a valid verified
HOLD decision, mismatched offer, hash-consistent false metrics, forged pin,
malformed requests, invalid JSON and a failed independent-proof boundary.
No real browser validation or actual cash/deal outcome is asserted.

All source records are fictional; Apache-2.0. OpenAI assisted this development
and testing. No competitor code or text copied. All original V1/V2 files are
preserved as earlier releases of the same single entry.
