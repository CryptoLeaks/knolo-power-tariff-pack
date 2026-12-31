"""Compare strict proof decisions independently with every saved commercial envelope."""
from pathlib import Path
import json
import decision
ROOT=Path(__file__).resolve().parent.parent/'v2_5/examples'
for name in ('budget-gap','verified-under-budget','all-over-budget','facility-meter','shared-daily-fee'):
    req=json.loads((ROOT/f'{name}-request.json').read_text());expected=json.loads((ROOT/f'{name}-decision.json').read_text());result=decision.reference(req)
    assert result==expected,(name,result.get('proof_status'));print(name,'exact',result['decision']['status'],flush=True)
    bad={'budget-gap':'false-cheap-approval','shared-daily-fee':'false-double-counted-days'}.get(name)
    if bad:
        assert decision.G.judge(json.loads((ROOT/f'{bad}.json').read_text()),result)['verdict']=='REJECT'
        print(bad,'REJECT',flush=True)
