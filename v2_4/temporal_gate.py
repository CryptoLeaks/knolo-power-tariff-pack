"""Time-scoped portfolio rights: never extrapolate a cap or a denial past its evidence window."""
from pathlib import Path
import argparse,copy,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v2_3'))
import authority_gate as previous
import temporal_proof as proof
phys=previous.phys
p,gate=phys.p,phys.gate

def parse_rights(rights,physical,request):
    ledgers,stock,jobs=phys.parse(physical,request)
    asof=phys.day(request['as_of'])
    if type(rights) is not dict or set(rights)!={f'{pool}-{k}' for pool in ledgers for k in previous.FIELDS}:
        raise phys.Hold('AUTHORITY_SCOPE_MISMATCH')
    found={}
    for pool in sorted(ledgers):
        records={}
        for kind,fields in previous.FIELDS.items():
            slug=f'{pool}-{kind}';r=rights[slug]
            phys.require(r,previous.BASE+fields);phys.record_common(r,asof,kind,slug)
            if r['pool']!=pool:raise phys.Hold('AUTHORITY_POOL_MISMATCH')
            a,z=phys.day(r['from']),phys.day(r['until'])
            if a>=z:raise phys.Hold('INVALID_AUTHORITY_WINDOW')
            states=tuple(r[f] for f in {'land':('tenure','occupancy'),'utility':('assignment',),'control':('control','permit')}[kind])
            state=previous.status(states)
            phys.ident(r['operator'] if kind=='control' else r['holder'])
            if kind=='utility':
                for field in ('firm_mw','interruptible_mw','planned_mw'):phys.quantity(r[field])
            records[kind]=(r,a,z,state)
        found[pool]=records
    return found,stock,jobs

def window_state(records,a,z):
    """A covered denial is conclusive for the overlapping days, not outside them."""
    unknown=False; details={}
    for kind,(r,ra,rz,state) in records.items():
        overlap=max(a,ra)<min(z,rz)
        if state=='REJECT' and overlap: detail='DENIED_WITHIN_REQUEST'
        elif state=='REVIEW' and ra<=a<z<=rz: detail='VERIFIED_FULL_WINDOW'
        else: detail='INCOMPLETE_OR_PENDING_WINDOW';unknown=True
        details[kind]=detail
    if 'DENIED_WITHIN_REQUEST' in details.values():return 'REJECT',details
    if records['utility'][0]['holder']!=records['control'][0]['operator']:
        unknown=True;details['holder_alignment']='UNRESOLVED'
    return ('HOLD' if unknown else 'REVIEW'),details

def bounded_physical(physical,found):
    """Use only known firm entitlement during its own verified window.
    The optimistic branch is an outer bound, never an approval; outside the window
    only physical headroom is known, so no obsolete utility cap is extrapolated.
    """
    bounded=copy.deepcopy(physical)
    for pool,records in found.items():
        r,a,z,state=records['utility']
        if state!='REVIEW':continue
        limit=phys.quantity(r['firm_mw']);split=[]
        for interval in bounded[pool]['intervals']:
            left,right=phys.day(interval['from']),phys.day(interval['until'])
            endpoints=sorted({left,right,*[t for t in (a,z) if left<t<right]})
            for start,end in zip(endpoints,endpoints[1:]):
                item=dict(interval,**{'from':start.isoformat(),'until':end.isoformat()})
                if a<=start<end<=z:
                    cap=min(phys.quantity(item['gross_mw']),limit)
                    used=phys.quantity(item['committed_mw'])+phys.quantity(item['reserved_mw'])
                    if cap<used:item.update(gross_mw='0',committed_mw='0',reserved_mw='0')
                    else:item['gross_mw']=previous.decimal_string(cap)
                split.append(item)
        bounded[pool]['intervals']=split
    return bounded

def evaluate(bounded,request,states,permitted):
    req=copy.deepcopy(request)
    for unit in req['workloads']:
        unit['options']=[oid for oid in unit['options'] if states[unit['id']][oid]['status'] in permitted]
        if not unit['options']:return {'status':'REJECT','reason':'NO_ELIGIBLE_OPTION','assignment':None}
    return phys.solve(bounded,req)

def solve(physical,rights,request):
    base=phys.solve(physical,request)
    if base['status']=='HOLD':return {'status':'HOLD','reason':'PHYSICAL_EVIDENCE_INVALID','physical_status':'HOLD','assignment':None}
    if base['status']=='REJECT':return {'status':'REJECT','reason':'PHYSICAL_ASSIGNMENT_IMPOSSIBLE','physical_status':'REJECT','assignment':None}
    try:
        found,stock,jobs=parse_rights(rights,physical,request)
        states={}
        for tag,a,z,mw,opts in jobs:
            states[tag]={}
            for oid in opts:
                state,details=window_state(found[stock[oid][0]],a,z)
                states[tag][oid]={'status':state,'scope':details}
        bounded=bounded_physical(physical,found)
        verified=evaluate(bounded,request,states,{'REVIEW'})
        possible=evaluate(bounded,request,states,{'REVIEW','HOLD'})
        out={'physical_status':'REVIEW','assignment':None,'option_scope':states,
             'verified_result':verified['status'],'upper_bound_result':possible['status']}
        if verified['status']=='REVIEW':
            return dict(out,status='REVIEW',reason='FEASIBLE_WITH_FULL_WINDOW_RIGHTS',assignment=verified['assignment'],allocation=verified)
        if 'HOLD' in (verified['status'],possible['status']) or possible['status']=='REVIEW':
            return dict(out,status='HOLD',reason='RIGHTS_OR_CAPACITY_UNRESOLVED_IN_REQUEST_WINDOW')
        return dict(out,status='REJECT',reason='KNOWN_CONSTRAINTS_EXCLUDE_ALL_ASSIGNMENTS')
    except (phys.Hold,ValueError,KeyError,TypeError,ArithmeticError,StopIteration):
        return {'status':'HOLD','reason':'AUTHORITY_EVIDENCE_INVALID_OR_STALE','physical_status':'REVIEW','assignment':None}

def reference(request):
    try:
        physical,pm=phys.proof.read_verified();rights,rm=proof.read_verified()
        decision=solve(physical,rights,request);proof_status='RECORD_AND_REPLAY_VERIFIED'
        def pins(m):return {k:{f:v[f] for f in ('image_sha256','state_root','receipt_id','receipt_sha256','object_id')} for k,v in m.items()}
        bound={'capacity':pins(pm),'temporal_rights':pins(rm)}
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,proof.subprocess.SubprocessError):
        decision={'status':'HOLD','reason':'PROOF_VERIFICATION_FAILED','assignment':None};proof_status='FAILED';bound={}
    env={'schema':'power-passport-temporal-v2.4','request':request,'decision':decision,'proof_status':proof_status,'pins':bound,
         'manifest_sha256':{'capacity':p.digest(ROOT.parent/'v2_2'/'manifest.json'),'temporal_rights':p.digest(ROOT/'manifest.json')}}
    env['decision_digest']=p.fingerprint(env);return env

def main():
    parser=argparse.ArgumentParser(description=__doc__);subs=parser.add_subparsers(dest='cmd',required=True)
    for name in ('decide','judge'):
        q=subs.add_parser(name);q.add_argument('--request',required=True)
        if name=='judge':q.add_argument('--proposal',required=True)
    x=parser.parse_args()
    try:
        if x.request=='-':raise gate.InputError('TRUSTED_REQUEST_MUST_BE_SEPARATE_FILE')
        r=reference(gate.read_json(x.request))
        if x.cmd=='decide':print(json.dumps(r,indent=2,sort_keys=True));return 0 if r['proof_status']=='RECORD_AND_REPLAY_VERIFIED' else 3
        res=gate.judge(gate.read_json(x.proposal),r);print(json.dumps(res,sort_keys=True));return {'ACCEPT':0,'REJECT':2,'ABSTAIN':3}[res['verdict']]
    except (gate.InputError,OSError,ValueError,TypeError,RecursionError):
        print(json.dumps({'verdict':'REJECT','reason':'INVALID_INPUT'}));return 2
if __name__=='__main__':raise SystemExit(main())
