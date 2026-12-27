set -euo pipefail
node --version
node /work/node_modules/@knolo/box/bin/knolo-box.mjs init --config "$HOME/box.config.json" --skills "$HOME/skills" --managed-skills "$HOME/managed-skills" --agent publisher
node /work/node_modules/@knolo/box/bin/knolo-box.mjs build --config "$HOME/box.config.json"
node /work/node_modules/@knolo/box/bin/knolo-box.mjs status --config "$HOME/box.config.json"
node /work/node_modules/@knolo/cli/bin/knolo.mjs verify "$HOME/.knolo/box/skills.v5"
sha256sum "$HOME/.knolo/box/skills.v5"
node -e 'const p=require(process.env.HOME+"/.knolo/box/pins.json"); console.log("PIN_SKILLS", JSON.stringify(p.scopes.skills))'
