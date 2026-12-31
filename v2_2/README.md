# Power Passport 2.2 · Shared-capacity portfolio decisions

A buyer can independently qualify two offers and still be unable to deploy
both: they may draw on the same transformer or facility allocation. The V2
single-offer engine cannot solve that **portfolio** question. This original
extension adds a time-bounded capacity ledger and a deterministic, independent
allocation verifier, preserving every prior release.

## A useful new decision, not a higher receipt count

All five priced/allocated records and one registry are fictional. Two offers
(A/B) share East facility headroom; C uses West. A and B each independently
pass for 1 MW IT. Together they would draw 2.20 MW facility from East with only
1.80 MW available during Jan 1–16, then 1.70 MW until Feb 1. The algorithm
must not add their apparent capacity.

| Request | Verified portfolio decision |
|---|---|
| 1 MW on A alone / 1 MW on B alone | REVIEW / REVIEW |
| A and B for the same month, no alternatives | REJECT: shared facility 2.20 > 1.80 MW |
| First can use A or C; second B or C | REVIEW: first → A, second → C, $70,680 modeled full-load energy cost |
| First ends Jan 16; second starts Jan 16 | REVIEW: non-overlapping use is not double-counted |
| A and B each need 0.8 MW for the month | REJECT: 1.76 MW exceeds 1.70 MW after Jan 16 |

The allocator enumerates all bounded unsplittable assignments, checks exact
interval-by-interval cumulative IT offer caps and facility headroom, and
returns the least modeled cost with deterministic tie-breaking. Power is IT MW
× PUE; the pool subtracts existing commitments and reserves. It never adds
gross MW, capacity from non-concurrent intervals, or duplicate simultaneous
allocations. Missing, expired, contradictory or out-of-scope evidence produces
HOLD, not a guess or an unjustified rejection.

The cost model here is deliberately narrow: synthetic **already-normalized**
effective USD per IT kWh × reserved IT MW × 1,000 × 24 × calendar days, full-load.
The original V2 engine shows how to derive an effective rate with rent and
CAPEX. This extension does not project downtime, taxes, negotiated prices,
transfer costs or delivered physical energy and cannot authorize a real lease.
Fractions in output are exact reduced rational numbers (e.g., 11/5 = 2.2).
Dates define half-open daily intervals, not intraday availability.

## The trusted evidence boundary

The local release manifest pins each of six receipts and the exact record it
covers: one complete scope registry, two capacity ledgers, and three offer
records. Each retrieval is locally replayed with official Knolo CLI
`receipt verify` and `receipt cite`; the independent V5 reader obtains the
cited record directly from the image. A genuine receipt for the wrong pool
fails the scope check. The registry demands precisely its named offers and
pools; a missing or extra record, gap, overlapping interval, stale proof or
unknown offer reference is rejected or held before optimization. The registry
represents a **known synthetic closed set**, not proof that real-world supply
is complete or accurate. V2.2 uses the strict V2.1 claim gate: the caller's
request is a separate trusted input and an agent cannot approve a false
allocation even when it recomputes the claim digest.

## Reproduce

Python 3.11+, Node 22+, npm. From the repo root:

```bash
bash v2_2/reproduce.sh
```

The dependency installation uses the pinned V2 lock and ignores package
install scripts; subsequent checks are local. It runs all prior Python tests,
the prior DOM harness, new portfolio tests, actual fresh MCP verification of
all six new records, and the exact positive and negative claim CLI examples.

Individual commands after installing V2 dependencies:

```bash
export KNOLO_RUNTIME="$PWD/v2"
python v2_2/portfolio.py decide --request v2_2/examples/reroute-request.json
python v2_2/portfolio.py decide --request v2_2/examples/forced-conflict-request.json
python v2_2/portfolio.py judge --request v2_2/examples/forced-conflict-request.json --proposal v2_2/examples/forced-conflict-decision.json
python v2_2/portfolio.py judge --request v2_2/examples/forced-conflict-request.json --proposal v2_2/examples/false-allocation-proposal.json
python v2_2/proof.py fresh
```

The fourth command intentionally exits 2. `ACCEPT` on the third command means
the independent decision is correctly represented, not that the business
request was approved. `ABSTAIN` (exit 3) indicates independent proof or input
failure. Run `python v2_2/proof.py build` only to generate a new local synthetic
image and receipts: it replaces the generated artifacts in **your local
checkout**, so the committed release pin may differ. It is not needed for the
ordinary reproduction check. Use the committed image and receipts to match the
exact archived examples.

The [manifest](manifest.json) identifies every query's pack hash, state root,
object, receipt and record; [fresh replay](fresh-replay-report.json) records six
newly exported, verified and cited results, with exact object/range/excerpt
comparison compared with the archived query and independently read source.
The [examples](examples/) include the actual decisions and two claim gate
outputs. The solver is bounded to 8 jobs, 4 alternatives per job and 65,536
candidate combinations, with date-grid arithmetic and no split placements.

**QA:** 21 new test methods including 240 independently enumerated day-grid
oracle scenarios (the reference does not use the solver's segmentation or
parser); 37 V2 and 18 V2.1 test methods and prior 6-scenario/18-display-check
Node DOM harness pass. The new CLI has no browser or real provider integration.
All six new evidence queries were performed using actual local Knolo MCP and
CLI. No competitor code or source data was copied. All input records are
synthetic, original, Apache-2.0; OpenAI assisted implementation and testing.
No real deployment, commercial offer, customer details or financial outcome
is represented.
