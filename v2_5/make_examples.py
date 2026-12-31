"""Generate receipt-backed financial decisions, plus deliberately rehashed false claims."""
import copy,json
from pathlib import Path
import commercial_gate as g
ROOT=Path(__file__).resolve().parent

def write(name,value):(ROOT/'examples'/f'{name}.json').write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
def job(tag='solo',a='2027-01-01',z='2027-01-11',mw='1',opts=('a-r1','b-r1','c-r1')):return {'id':tag,'from':a,'until':z,'it_mw':mw,'options':list(opts)}
def request(*jobs,budget='20000'):return {'as_of':'2026-12-31','workloads':list(jobs),'max_total_usd':budget}
CASES={
 'budget-gap':(request(job(),budget='18000'),'HOLD','19200','10800'),
 'verified-under-budget':(request(job()),'REVIEW','19200','10800'),
 'all-over-budget':(request(job(),budget='10000'),'REJECT','19200','10800'),
 'facility-meter':(request(job(opts=('a-r1',))),'HOLD',None,'18560'),
 'shared-daily-fee':(request(job('one',mw='0.4',opts=('c-r1',)),job('two',a='2027-01-06',z='2027-01-16',mw='0.4',opts=('c-r1',))),'REVIEW','19060','19060')}
physical,_=g.phys.proof.read_verified();rights,_=g.temporal.previous.auth.read_verified();summary=[]
for name,(q,status,known,conditional) in CASES.items():
    old=g.temporal.solve(physical,rights,{k:q[k] for k in ('as_of','workloads')});e=g.reference(q);d=e['decision']
    assert e['proof_status']=='RECORD_AND_REPLAY_VERIFIED' and d['status']==status
    assert (d['verified_price_and_rights'] or {}).get('total_usd')==known and (d['conditional_priced_option'] or {}).get('total_usd')==conditional
    write(name+'-request',q);write(name+'-decision',e)
    summary.append({'case':name,'prior_capacity_rights':old['status'],'prior_flat_energy_only_usd':(old.get('allocation') or {}).get('full_load_energy_cost_usd'),'new_status':status,'verified_full_cost_usd':known,'possible_priced_cost_usd':conditional})
    if name=='budget-gap':
        bad=copy.deepcopy(e);bad['decision']['status']='REVIEW';bad['decision']['assignment']={'solo':'b-r1'};bad['decision_digest']=g.gate.exact_digest(bad);write('false-cheap-approval',bad)
    if name=='shared-daily-fee':
        bad=copy.deepcopy(e);bad['decision']['verified_price_and_rights']['charges_by_offer']['c-r1']['active_days']=20;bad['decision_digest']=g.gate.exact_digest(bad);write('false-double-counted-days',bad)
write('comparison',summary);print(json.dumps(summary,indent=2))
