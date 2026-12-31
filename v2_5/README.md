# Power Passport V2.5 — does the feasible portfolio fit the cash budget?

A new original fictional commercial-schedule V5 pack composes with the existing physical capacity and authority packs (the V2.3 rights scenario evaluated using V2.4's time-scoped logic). A feasible physical allocation is not automatically affordable. The earlier portfolio used a flat full-load IT-kWh rate for ranking; that model deliberately did not represent shared fixed cash obligations, meter boundaries or a portfolio budget. This extension computes them exactly, rather than treating a cheap but authority-pending option as an approved plan.

## Synthetic ten-day decision

One 1 MW IT workload, January 1–11, 2027, 240,000 IT kWh at full load. The west offer has verified synthetic rights; the east offers remain authority-pending. No actual vendor, buyer, tariff or rights is represented.

| Offer | Energy (USD) | Activation (USD) | Active-day fees (USD) | Total (USD) | Authority |
|---|---:|---:|---:|---:|---|
| a-r1: facility meter, PUE 1.10 | 10,560 | 8,000 | 0 | 18,560 | pending |
| b-r1: IT meter | 10,800 | 0 | 0 | 10,800 | pending |
| c-r1: IT meter | 13,200 | 1,000 | 5,000 | 19,200 | verified |

- **$18,000 budget:** earlier feasible allocation cost proxy $13,200, but verified total $19,200. HOLD, no approved assignment; $10,800 is conditional, not permission.
- **$20,000 budget:** REVIEW the $19,200 verified allocation; show the $10,800 conditional option separately. Not a purchase decision or claim of globally cheapest actual offer.
- **$10,000 budget:** REJECT; even the best documented conditional allocation exceeds budget.
- **Two 0.4 MW jobs with overlapping ten-day windows:** one activation fee and 15 distinct occupied days, not 20. Correct full cost $19,060 rather than double-charging fixed amounts.

## Reproduce

From the repository root:

```bash
bash v2_5/reproduce.sh
```

Runs prior V2.4 regression, three new fresh actual local MCP retrievals/receipt export/verify/cite, 13 new unit-test methods including a 300-case independent explicit-day enumeration oracle, five exact independent CLI decisions, two adversarial rehashed false-claim rejections. For a quick scoped request (after pinned dependencies are installed as in the reproduction script):

```bash
export KNOLO_RUNTIME="$PWD/v2"
python v2_5/commercial_gate.py decide --request v2_5/examples/budget-gap-request.json
python v2_5/commercial_gate.py judge --request v2_5/examples/budget-gap-request.json --proposal v2_5/examples/budget-gap-decision.json
```

The trusted request file contains the workload dates, indivisible options, IT load, cutoff and exact independent USD budget. The claim is independently compared to the recomputed decision and receipt-bound evidence. `manifest.json` pins the three original commercial schedule records; `artifacts/` retains exported receipts, verification and citation records; `fresh-replay-report.json` documents separate actual retrievals. A valid receipt attests to retrieval integrity and replay, not the truth or signature of a commercial agreement.

Exact scope: full-load continuous calendar-day service, one option per workload, USD, one activation fee per distinct selected offer across this portfolio and one fee per union of occupied calendar days per offer (not per job), no invoice taxes, time-of-use, capacity charges, partial-day or actual utilization, financing, or external exchange rates. A schedule must cover the workload dates; unknown prices do not become zero or imply a confirmed rejection. Fee terms must explicitly apply to the scope, not be generalized to real contracts. The finite 4,096-assignment search bound and strict evidence fields fail closed to HOLD. Previous releases and their alternative synthetic rights fixtures remain unchanged. Apache-2.0; AI-assisted implementation and QA; no private inputs, external model calls, market quotes or authority to buy.
