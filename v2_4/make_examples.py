"""Build independent, receipt-backed before/after cases for the time-scoped release."""
import copy,json
from pathlib import Path
import temporal_gate as g
ROOT=Path(__file__).resolve().parent

def write(name,value):(ROOT/'examples'/name).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
def job(a,z,mw,oid):return {'id':'solo','from':a,'until':z,'it_mw':mw,'options':[oid]}
cases={
'late-utility-gap':(job('2027-01-20','2027-02-01','1','c-r1'),'REJECT','HOLD'),
'early-known-cap':(job('2027-01-01','2027-01-10','1','c-r1'),'REJECT','REJECT'),
'early-covered-fit':(job('2027-01-01','2027-01-10','0.4','c-r1'),'REVIEW','REVIEW'),
'expired-denial':(job('2027-01-10','2027-02-01','1','a-r1'),'REJECT','HOLD'),
'overlaps-denial':(job('2027-01-09','2027-02-01','1','a-r1'),'REJECT','REJECT'),
'crossing-small-load':(job('2027-01-09','2027-02-01','0.4','c-r1'),'HOLD','HOLD')}
physical,_=g.phys.proof.read_verified();rights,_=g.proof.read_verified()
summary=[]
for name,(j,old,expected) in cases.items():
    req={'as_of':'2026-12-31','workloads':[j]};before=g.previous.solve(physical,rights,req);decision=g.reference(req)
    assert before['status']==old,(name,before)
    assert decision['proof_status']=='RECORD_AND_REPLAY_VERIFIED' and decision['decision']['status']==expected,(name,decision)
    write(name+'-request.json',req);write(name+'-decision.json',decision)
    summary.append({'name':name,'v2_3':old,'v2_4':expected,'reason':decision['decision']['reason']})
    if name=='late-utility-gap':
        for label,status in [('false-certain-reject','REJECT'),('false-approve','REVIEW')]:
            bad=copy.deepcopy(decision);bad['decision']['status']=status;bad['decision_digest']=g.gate.exact_digest(bad);write(label+'.json',bad)
write('comparison.json',summary)
print(json.dumps(summary,indent=2))
