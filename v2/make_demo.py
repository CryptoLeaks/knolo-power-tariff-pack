"""Precompute real CLI-verified scenarios. The browser reads these receipts; it never claims to run Knolo."""
import json
from pathlib import Path
import passport as p
R=Path(__file__).resolve().parent
def r(slug,**k):return p.review(slug,dict(p.default_request,**k))
before=r('alpha-r1',as_of='2026-12-25');after=r('alpha-r2');beta=r('beta-r1');gamma=r('gamma-r1')
scenarios=[
 {'title':'01 · Original quote','label':'Missing capacity evidence','description':'ALPHA revision 1 quotes a low facility rate, but the available capacity is not independently confirmed.','items':[before,r('beta-r1',as_of='2026-12-25'),r('gamma-r1',as_of='2026-12-25')]},
 {'title':'02 · Updated evidence','label':'New revision, verified capacity','description':'A dated revision supplies the missing capacity confirmation; the receipt is verified against the correct revision.','items':[after,beta,gamma]},
 {'title':'03 · Wrong valid receipt','label':'Genuine receipt, wrong revision','description':'A valid ALPHA revision 1 commercial receipt is supplied for revision 2. Knolo replay succeeds, but the independent scope check refuses it.','items':[p.review('alpha-r2',overrides={'commercial':R/'artifacts/commercial/alpha-r1.receipt.json'}),beta,gamma]},
 {'title':'04 · Old revision','label':'Valid historical proof, superseded','description':'Replaying the original bundle still works cryptographically; the evidence timeline now requires revision 2.','items':[r('alpha-r1'),beta,gamma]},
 {'title':'05 · Tighter budget','label':'Same data, different request','description':'The client lowers the maximum rate to 5.5 cents per delivered IT kWh. The same proof does not establish the same decision.','items':[r('alpha-r2',max_effective_usd='0.055'),r('beta-r1',max_effective_usd='0.055'),r('gamma-r1',max_effective_usd='0.055')]},
 {'title':'06 · Larger requirement','label':'1.5 MW at same dates','description':'The requested IT capacity increases; low advertised energy rates cannot overcome an insufficient capacity ledger.','items':[r('alpha-r2',it_mw='1.5'),r('beta-r1',it_mw='1.5'),r('gamma-r1',it_mw='1.5')]}
]
(R/'demo/scenarios.json').write_text(json.dumps(scenarios,indent=2)+'\n')
template=(R/'demo/template.html').read_text()
data=json.dumps(scenarios,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
(R/'demo/index.html').write_text(template.replace('/*SCENARIOS*/',data))
print('SCENARIOS',len(scenarios),'DECISIONS',sum(len(s['items']) for s in scenarios))
for s in scenarios:print(s['title'],[(x['slug'],x['decision']['status'],x['decision']['reasons']) for x in s['items']])
