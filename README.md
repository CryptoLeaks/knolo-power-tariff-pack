# Industrial Power Tariff Knowledge Pack

A small, original Knolo Knowledge Image for agents comparing electricity offers for energy-intensive computing, including Bitcoin mining and AI infrastructure. It distinguishes contracted IT capacity from facility-meter energy, availability from utilization, and fixed obligations from variable electricity costs. All numbers are synthetic examples, not offers, customer records, investment recommendations or live market data.

## Example
1 MW IT capacity × 720 h × 95% availability × 80% utilization = 547,200 IT kWh. With 1.10 overhead, facility use is 601,920 kWh. At $0.04/kWh plus $8,000 fixed rent, monthly cost is $32,076.80, or about $0.05862 per IT kWh. The source skill also identifies information that an agent must obtain before attempting a commercial comparison.

## Actual local test
- Published runtime: CLI 6.2.13, Box 0.1.4, MCP 0.2.6, Core 6.2.7; Node 22.23.2.
- V5 image built from the included skills-only original source in an isolated, network-disabled local environment; no memory, transcripts, or credentials were included.
- Mounted a byte-identical copy in a separate local receiver and asked the actual MCP search: industrial power tariff. Two hits returned.
- Portable receipt exported, verified and cited; the verifier rejected a one-byte-altered copy of the image.
- Image SHA-256: ab7ea26b82dc8c18f6cb1a648da208bb1c162c08e0e789a7ce4904d0e6938fb5
- State root: sha256-61e6ea9f843d29c20c31334355ab70d1dd8fc2fbd9c3bcb97b906f0a5397df3c
- Receipt: qr_e45a83f3e8b14783a091c770
- Receipt SHA-256: 86efc83aaa0d5d656bcf2cadeacf028ecef12e19728392b6456a22edf6b60422

## Reproduce the evidence

With the official CLI 6.2.13 installed in a clean local environment, run from this repository:

    knolo verify skills.v5
    knolo receipt verify power-tariff.receipt.json --pack skills.v5
    knolo receipt cite power-tariff.receipt.json --pack skills.v5

Expected: image verified, receipt ok=true, principal box:reader, record-and-replay, decision allow, matching SHA-256 and state root. The exact outputs are in verify.json and cite.json; query-result.json records the real MCP result, and tamper-result.txt records the negative test.

For a fresh isolated build and mount, consult the official Knolo [pack/share/mount guide](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md) and [portable receipt guide](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md). The reproduction directory contains the actual test scripts from the isolated Linux run using a disposable /work mount and the pinned packages. They are evidence of the executed workflow, not a general-purpose installer. Do not run against a home directory or private agent data. A fresh build may have a different byte digest; the committed receipt verifies the committed image.

A receipt proves retrieval integrity and authorization/replay, not commercial truth. Treat the example as synthetic and validate actual tariffs independently.

## License and disclosure
Apache-2.0; see LICENSE. Submitted by CryptoLeaks for Lane 3 of the Knolo Open-Source Challenge. OpenAI assisted with constructing, testing and documenting this synthetic pack. No customer material, private memory, credentials, or transcripts are included.

## V2 upgrade: Power Passport

[Power Passport, the Evidence-to-Decision Engine](v2/README.md) extends this same Lane 3 entry with three separately mounted knowledge images, twelve actual Knolo query receipts, independent decision verification and six offline judge scenarios. [Open the offline demo source](v2/demo/index.html) or download it and open locally. The original V1 image and receipt above remain unchanged. All offers are fictional and all tests are local.

## 2.1 upgrade: independent agent claim gate
[Power Passport 2.1](v2_1/README.md) adds a strict executable agent-facing
validation boundary, catches two reproduced V2 comparison defects, and includes
a fresh 12-query MCP replay report. V1 and V2 files remain unchanged.

## 2.2 upgrade: shared capacity and multi-offer allocation

[Power Passport 2.2](v2_2/README.md) shows why independently qualified offers
can jointly overcommit the same facility across overlapping service windows,
and returns an exact lowest-modeled-cost feasible alternative when one exists.
Six new receipt-bound portfolio records, 21 tests (including 240 independent
day-grid oracle scenarios), and an end-to-end CLI claim rejection demo.
Every previous release remains available unchanged.

### V2.3: separate authority and capacity proofs

See [Power Passport 2.3](v2_3/README.md): physical feasibility does not establish control or firm legal delivery; two independent synthetic V5 packs compose into a rights-aware portfolio decision. Reproduce with `bash v2_3/reproduce.sh`. All prior release artifacts are preserved.

### Power Passport V2.4 — time-scoped rights and false-certainty correction

[V2.4](v2_4/README.md) corrects a documented temporal error in V2.3: a firm utility cap or operating denial cannot be extrapolated outside its evidence window. Two false REJECT cases become HOLD, while known shortfalls and overlapping denials are still rejected. The separate fictional V5 pack has six additional verified/cited MCP receipts, with 600 independently assessed oracle cases and six exact decision examples. `bash v2_4/reproduce.sh` reruns the complete prior and new QA. No real eligibility, permission or purchasing authority is inferred.

### Power Passport V2.5 — exact portfolio cash budget and fee scope

[V2.5](v2_5/README.md) composes a separate synthetic commercial schedule V5 pack with capacity and time-scoped authority: full-load energy, meter boundary, one-time activation and distinct active-day fees. A $13,200 energy-only proxy becomes a $19,200 verified modeled commitment, so an $18,000 budget correctly yields HOLD; cheaper pending-rights options are not approved. Three new actual MCP receipts, independent exact-cost tests and adversarial claim rejection. Reproduce with `bash v2_5/reproduce.sh`. All previous release artifacts remain unchanged.

### Reviewer exhibit — cross-version integrity and trace walkthrough

[Open the reviewer guide](v2_6/README.md), then open `v2_6/review/index.html` locally. Compare five receipt-bound commercial decisions, inspect fifteen evidence pointers, and examine two real recorded rejected claims. The dependency-free `python v2_6/review_data.py --check` verifies 215 existing artifact hashes and exact generated exhibit consistency; `bash v2_6/reproduce.sh` runs the full real local QA. Browser presentation is recorded evidence, not live proof. All earlier packs and artifacts are preserved.

### Power Passport V2.7 — exact citation byte coverage

[V2.7](v2_7/README.md) reproduces a real replay-verified but incomplete multilingual industrial record: an old character-index check accepts the 1,599-byte citation although the record ends at byte 2,338. The strict UTF-8 byte-range guard rejects it, accepts the complete control, and independently checks the 33 previously saved records. The hardened commercial decision CLI consumes only complete cited records; earlier images, receipts and models remain unchanged. Reproduce with `bash v2_7/reproduce.sh`.
