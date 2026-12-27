set -euo pipefail
cli=/work/node_modules/@knolo/cli/bin/knolo.mjs
node "$cli" verify "$HOME/image/skills.v5"
node "$cli" mount add sha256:ab7ea26b82dc8c18f6cb1a648da208bb1c162c08e0e789a7ce4904d0e6938fb5 --path "$HOME/image/skills.v5" --policy "$HOME/image/policy.json" --config "$HOME/knolo-mcp.json" --id skills --agent receiver --audit-dir "$HOME/audit"
python3 /work/query.py
rid=$(cat "$HOME/receipt-id.txt")
node "$cli" receipt export "$rid" --config "$HOME/knolo-mcp.json" --out "$HOME/power-tariff.receipt.json"
node "$cli" receipt verify "$HOME/power-tariff.receipt.json" --pack "$HOME/image/skills.v5" | tee "$HOME/verify.json"
node "$cli" receipt cite "$HOME/power-tariff.receipt.json" --pack "$HOME/image/skills.v5" | tee "$HOME/cite.json"
sha256sum "$HOME/power-tariff.receipt.json"
