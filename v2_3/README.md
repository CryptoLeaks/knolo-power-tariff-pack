# Power Passport 2.3 — authority and capacity must agree

This is a synthetic, Apache-2.0 demonstration with disclosed AI-assisted implementation. No real landowners, actual power, client data, permissions or transaction authority is asserted.

In V2.2, a single one-MW IT workload under offer A is physically feasible. In V2.3, the separate fictional tenure, utility-assignment, and legal/operational control records are pending for the East pool: **HOLD**, despite physical feasibility. An alternative verified West placement can proceed to **human review** only. Two concurrent West-only loads remain **REJECT**. The lower of physical gross availability and firm legal utility entitlement is used before subtracting already committed and reserved capacity. Planned and interruptible power are not treated as firm. Missing, stale, malformed, or conflicting scope fails closed.

Four reproducible examples:

| Request | Capacity-only | Rights + capacity |
|---|---|---|
| A only | REVIEW | HOLD; pending rights |
| A or C | REVIEW (A cheapest) | REVIEW (C; 40,920 synthetic full-load USD) |
| Two overlapping loads across East/West | REVIEW (one in each pool) | HOLD; East authority pending |
| Two simultaneous West-only loads | REJECT | REJECT |

The result neither proves actual title/licence nor authorizes buying. Receipts establish replayable, pinned content, not commercial truth.

## Run

Open the directory of this repository and invoke:

```bash
bash v2_3/reproduce.sh
```

The pinned V2 npm lock uses install scripts disabled, with an isolated HOME. It runs prior tests, the existing DOM harness, 17 targeted authority tests (including 81 independent categorical combinations), actual fresh MCP retrieval and replay of six capacity and six authority records, separate V5 chunk reads and verification/citation. It independently verifies four decisions and rejects a false authority proposal even with a recomputed content digest. A working Node/npm environment and Python 3 are required; npm registry access is only needed for pinned dependencies if not cached. No browser screenshots claimed.

## Proof boundary

See `manifest.json` and `artifacts/` for the six additional pinned authority records, real exported, verified and cited receipts. `fresh-replay-report.json` contains independently queried replay outputs. The CLI decision includes both manifest hashes and 12 exact receipt pins. All original V1, V2, V2.1 and V2.2 artifacts remain unchanged. The search optimizes only among verified assignments; no claim that the verified optimum beats unresolved alternatives. The fictional time intervals are half-open dates and all MW and cost arithmetic uses exact fractions.

A real deal would need authentic, independently sourced current legal and technical documents, not these fictional records. The system does not inspect legal signatures, permits or enforce actual contracts.
