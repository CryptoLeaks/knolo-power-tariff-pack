"""Produce deterministic synthetic inputs and actual independently verified outputs."""
import json
from pathlib import Path
from copy import deepcopy
import portfolio as s
ROOT=Path(__file__).resolve().parent
out=ROOT/'examples'
def job(name,options,a='2027-01-01',z='2027-02-01',mw='1'):
    return {'id':name,'from':a,'until':z,'it_mw':mw,'options':options}
def save(name,x): (out/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def main():
    cases={
      'forced-conflict':[job('first',['a-r1']),job('second',['b-r1'])],
      'reroute':[job('first',['a-r1','c-r1']),job('second',['b-r1','c-r1'])],
      'staggered':[job('first',['a-r1'],z='2027-01-16'),job('second',['b-r1'],a='2027-01-16')],
      'late-drop':[job('first',['a-r1'],mw='0.8'),job('second',['b-r1'],mw='0.8')],
      'individual-a':[job('first',['a-r1'])],
      'individual-b':[job('second',['b-r1'])],
    }
    expected={'forced-conflict':'REJECT','reroute':'REVIEW','staggered':'REVIEW','late-drop':'REJECT','individual-a':'REVIEW','individual-b':'REVIEW'}
    for name,jobs in cases.items():
        request={'as_of':'2026-12-31','workloads':jobs};save(name+'-request.json',request)
        result=s.reference(request)
        if result['proof_status']!='RECORD_AND_REPLAY_VERIFIED' or result['decision']['status']!=expected[name]:raise ValueError('example outcome mismatch')
        save(name+'-decision.json',result)
        if name=='forced-conflict':
            fake=deepcopy(result);fake['decision']={'status':'REVIEW','reason':'FABRICATED_FREE_CAPACITY','assignment':{'first':'a-r1','second':'b-r1'}}
            fake['decision_digest']=s.gate.exact_digest(fake)
            save('false-allocation-proposal.json',fake)
        print(name,result['decision']['status'],result['decision'].get('assignment'))
if __name__=='__main__':main()
