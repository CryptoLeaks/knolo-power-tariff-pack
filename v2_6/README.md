# Power Passport reviewer exhibit — verify the evidence, then inspect the decision

The entry now has an offline reviewer path: a five-case interactive exhibit and a separate, dependency-free cross-version integrity/decision evidence check. This release does **not** introduce another commercial model or another Knowledge Image. It makes the existing receipt-bound commercial decisions auditable without wading through full JSON output or running a model.

## Review in a minute

Clone/download the repository at this version. Open [review/index.html](review/index.html) locally. Select a budget case, inspect the verified-rights allocation vs the cheaper conditional option, expand each modeled charge, and follow the exact saved receipt/verify/cite artifacts. Then pick a deliberately rehashed wrong proposal and see why it was rejected. The page reads only recorded synthetic evidence bundled with the release; it does not execute Knolo, issue network calls, or establish authenticity of a commercial offer.

From repository root, with Python 3 (no dependencies):

```bash
python v2_6/review_data.py --check
python v2_6/review_data.py --case budget-gap
```

The generator reads the exact prior release manifests and verifies 215 SHA-256 entries across V2.2–V2.5. The older two manifests use release-relative paths; newer two use repository-relative paths. Both conventions are handled explicitly, with path escape refusal. It independently checks each retained decision envelope's digest and trusted request identity, binds the capacity/authority/commercial manifest and fifteen receipt/object pins, and rejects stale generated JSON or JS. It also checks the two negative controls have valid distinct digests but a differing decision. The browser never presents a conditional assignment as an approved allocation. A trusted repository release is still necessary; local files and hashes are not self-authenticating. The exhibit only checks recorded evidence, not live proof.

## Re-run real local verification

```bash
bash v2_6/reproduce.sh
```

All prior files remain unchanged. This runs the full V2.5 local reproduction, including real Knolo MCP retrievals, export/verify/cite and independent claim verification, then eight new Python tests and a Node DOM harness for five case transitions, all fifteen receipt selections and both negative controls. Negative controls include modified release byte, path escape, modified decision digest and changed display data. No browser, server or model is required. **Actual browser runtime was unavailable here:** the system browser binary was missing and the cloud browser blocked local-file navigation; the Node DOM harness is functional interaction testing, not visual or accessibility certification. An optional `browser_check.py` is included for a local installed Playwright/Chromium environment; it is not a recorded browser pass.

Synthetic information only. Original Apache-2.0 release; AI assistance disclosed. Do not use verification of captured knowledge as proof of ownership, price validity or permission to buy.
