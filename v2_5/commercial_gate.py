"""Exact portfolio cash commitment gate with offer-scoped prices and conditional rights."""
from pathlib import Path
import argparse,copy,itertools,json,math,sys
from datetime import timedelta
from fractions import Fraction
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v2_4'))
import temporal_gate as temporal
import commercial_proof as proof
phys=temporal.phys; p=phys.p; gate=phys.gate
FIELDS=phys.COMMON+('offer','offer_revision','pool','pue','from','until','currency','meter','rate_usd_per_kwh','activation_usd','active_day_usd')

def prices(schedules,stock,physical,asof):
    if type(schedules) is not dict or set(schedules)!={oid+'-price' for oid in stock}:
        raise phys.Hold('PRICE_SCOPE_INCOMPLETE')
    parsed={}
    for oid,(pool,pue,_,_,_,_) in stock.items():
        k=oid+'-price';r=schedules[k]
        phys.require(r,FIELDS);phys.record_common(r,asof,'price',k)
        if (r['offer']!=oid or type(r['offer_revision']) is not int or r['offer_revision']!=physical[oid]['revision'] or r['pool']!=pool or phys.quantity(r['pue'],5,True)!=pue):
            raise phys.Hold('PRICE_OFFER_BINDING_MISMATCH')
        if r['currency']!='USD' or r['meter'] not in ('it','facility'):raise phys.Hold('PRICE_METER_OR_CURRENCY_UNKNOWN')
        a,z=phys.day(r['from']),phys.day(r['until'])
        if a>=z:raise phys.Hold('INVALID_PRICE_WINDOW')
        parsed[oid]=(a,z,r['meter'],phys.quantity(r['rate_usd_per_kwh'],100),phys.quantity(r['activation_usd'],999999),phys.quantity(r['active_day_usd'],999999))
    return parsed

def quote(jobs,stock,price,opts):
    """Activation once per offer; daily fee once per union of occupied days (not per workload)."""
    details={}
    for (_,a,z,mw,_),oid in zip(jobs,opts):
        ra,rz,meter,rate,activation,daily=price[oid]
        if not ra<=a<z<=rz:return None
        e=mw*1000*24*(z-a).days
        billed=e*stock[oid][1] if meter=='facility' else e
        d=details.setdefault(oid,{'energy':Fraction(0),'active':set(),'activation':activation,'daily':daily})
        d['energy']+=billed*rate; d['active'].update(a+timedelta(days=i) for i in range((z-a).days))
    total=Fraction(0);output={}
    for oid,d in sorted(details.items()):
        fixed=d['daily']*len(d['active']);sub=d['energy']+d['activation']+fixed;total+=sub
        output[oid]={'energy_usd':phys.fmt(d['energy']),'activation_usd':phys.fmt(d['activation']),'active_days':len(d['active']),'active_day_fees_usd':phys.fmt(fixed),'total_usd':phys.fmt(sub)}
    return total,output

def best_result(best,jobs):
    if best is None:return None
    cost,opts,details=best
    return {'total_usd':phys.fmt(cost),'assignment':{j[0]:oid for j,oid in zip(jobs,opts)},'charges_by_offer':details}

def solve(physical,rights,schedules,request):
    try:
        phys.require(request,('as_of','workloads','max_total_usd'))
        # Do not infer willingness to pay from the price itself; require independent budget.
        budget=phys.quantity(request['max_total_usd'],999999)
        req={k:request[k] for k in ('as_of','workloads')}
        _,_,parsed_jobs=phys.parse(physical,req)
        if math.prod(len(j[4]) for j in parsed_jobs)>4096:raise phys.Hold('COMMERCIAL_SEARCH_BOUND')
        base=phys.solve(physical,req)
        if base['status']=='HOLD':raise phys.Hold('PHYSICAL_EVIDENCE_INVALID')
        if base['status']=='REJECT':return {'status':'REJECT','reason':'PHYSICAL_ASSIGNMENT_IMPOSSIBLE','assignment':None}
        found,stock,jobs=temporal.parse_rights(rights,physical,req)
        costdata=prices(schedules,stock,physical,phys.day(req['as_of']))
        if math.prod(len(j[4]) for j in jobs)>4096:raise phys.Hold('COMMERCIAL_SEARCH_BOUND')
        bounded=temporal.bounded_physical(physical,found)
        states={(tag,oid):temporal.window_state(found[stock[oid][0]],a,z)[0] for tag,a,z,_,opts in jobs for oid in opts}
        # Evaluate each exact assignment against existing physical/temporal verifier; no float or heuristic pricing.
        known=possible=None; unknown_price=0; checked=0; eligible=0
        for opts in itertools.product(*(j[4] for j in jobs)):
            checked+=1
            rights_states=[states[(j[0],oid)] for j,oid in zip(jobs,opts)]
            if 'REJECT' in rights_states:continue
            restricted=copy.deepcopy(req);byjob={j[0]:oid for j,oid in zip(jobs,opts)}
            for w in restricted['workloads']:w['options']=[byjob[w['id']]]
            allocation=phys.solve(bounded,restricted)
            if allocation['status']=='HOLD':raise phys.Hold('COMBINED_CAPACITY_UNRESOLVED')
            if allocation['status']!='REVIEW':continue
            eligible+=1;invoice=quote(jobs,stock,costdata,opts)
            if invoice is None:unknown_price+=1;continue
            total,charges=invoice;rank=(total,opts,charges)
            if possible is None or rank[:2]<possible[:2]:possible=rank
            if all(x=='REVIEW' for x in rights_states) and (known is None or rank[:2]<known[:2]):known=rank
        result={'assignment':None,'verified_price_and_rights':best_result(known,jobs),'conditional_priced_option':best_result(possible,jobs),
                'unknown_price_assignments':unknown_price,'combinations_checked':checked,'physically_and_conditionally_rights_feasible':eligible,'budget_usd':phys.fmt(budget)}
        if known is not None and known[0]<=budget:
            # A better conditional price is not an approved plan. Report separately and do not claim global optimum.
            return dict(result,status='REVIEW',reason='VERIFIED_RIGHTS_AND_PRICE_WITHIN_BUDGET',assignment=result['verified_price_and_rights']['assignment'])
        if unknown_price or (possible is not None and possible[0]<=budget):
            return dict(result,status='HOLD',reason='PRICE_OR_RIGHTS_UNRESOLVED_WITHIN_BUDGET')
        return dict(result,status='REJECT',reason='NO_POSSIBLE_ASSIGNMENT_WITHIN_BUDGET')
    except (phys.Hold,ValueError,KeyError,TypeError,ArithmeticError,StopIteration):
        return {'status':'HOLD','reason':'INVALID_OR_INCOMPLETE_COMMERCIAL_EVIDENCE','assignment':None}

def reference(request):
    try:
        physical,pm=phys.proof.read_verified();rights,rm=temporal.previous.auth.read_verified();schedules,sm=proof.read_verified()
        decision=solve(physical,rights,schedules,request);proof_status='RECORD_AND_REPLAY_VERIFIED'
        def pins(m):return {k:{f:v[f] for f in ('image_sha256','state_root','receipt_id','receipt_sha256','object_id')} for k,v in m.items()}
        bound={'capacity':pins(pm),'authority':pins(rm),'commercial_schedule':pins(sm)}
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,proof.subprocess.SubprocessError):
        decision={'status':'HOLD','reason':'PROOF_VERIFICATION_FAILED','assignment':None};proof_status='FAILED';bound={}
    env={'schema':'power-passport-commercial-v2.5','request':request,'decision':decision,'proof_status':proof_status,'pins':bound,
         'manifest_sha256':{'capacity':p.digest(ROOT.parent/'v2_2'/'manifest.json'),'authority':p.digest(ROOT.parent/'v2_3'/'manifest.json'),'commercial_schedule':p.digest(ROOT/'manifest.json')}}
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
