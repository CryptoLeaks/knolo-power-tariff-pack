# Power Passport V2.4 — decisions must respect the dates of rights evidence

Synthetic Apache-2.0 demonstration; AI-assisted implementation. This corrects a material false-certainty bug found in our own V2.3 audit. V2.3 constrained even a later workload using a utility entitlement which ended earlier; it also extrapolated a time-limited denial beyond its dates. Both could incorrectly say **REJECT** instead of **HOLD**, even when the physical ledger allowed the workload. V2.4 evaluates each source’s own validity window. An expired or incomplete right is not an approval; a denial that overlaps any part of the requested indivisible workload remains a hard blocker.

A separate original fictional rights pack contains six time-scoped records. In this example the west utility entitlement is 1 MW gross through January 10 (exclusive), with 0.5 MW already committed/reserved. The east control denial ends on January 10. A later workload has insufficient evidence, not a documented rejection. Exact original physical capacity, PUE, concurrent loads, and offer limits are still enforced. In the analytical upper bound only, unknown periods use verified physical headroom, never as a claim of actual permission. No planned or interruptible capacity is added.

| Synthetic request | V2.3 | V2.4 |
|---|---|---|
| West 1 MW IT, Jan 20–Feb 1 | REJECT | HOLD (utility right no longer covers request) |
| West 1 MW IT, Jan 1–10 | REJECT | REJECT (known capacity constraint) |
| West 0.4 MW IT, Jan 1–10 | REVIEW | REVIEW (full covered right, 0.46 MW facility) |
| East 1 MW IT, Jan 10–Feb 1 | REJECT | HOLD (denial ended; no new right) |
| East 1 MW IT, Jan 9–Feb 1 | REJECT | REJECT (overlaps denial) |
| West 0.4 MW IT, Jan 9–Feb 1 | HOLD | HOLD (partial coverage) |

## Reproduce

From repository root, with Python 3 and Node/npm:

```bash
bash v2_4/reproduce.sh
```

The command first runs all prior V2.3 QA, then 13 new test methods including 600 independent seeded explicit-day exhaustive oracle cases, six fresh local MCP queries/replays for the additional rights pack, six exact independent decision checks and two rehashed false-decision rejections. The prior 12 capacity/authority fresh queries are also rerun. The pinned npm lock installs without scripts. No real browser screenshots or live commercial contracts are asserted.

The new pack pin and exact receipt SHA-256s, state roots, and object IDs are in `manifest.json`, with the real verify/cite outputs under `artifacts/`; `fresh-replay-report.json` separately documents fresh official MCP retrieval. The decision binds both its trusted request and the two manifests (capacity and temporal rights). A fully verified retrieval receipt establishes content/replay integrity, not authority or truth in the world.

The scope remains bounded (indivisible workloads, half-open calendar-day intervals, fixed physical ledger and one confirmed record per right and facility, independent validated source records, no overbooking). More complex legal terms, competing signed documents, and changing tariffs are not inferred. No real supplier/customer names, private data or external model calls are present. V1 through V2.3 are untouched.
