"""Exact interval-aware portfolio verifier. Synthetic, bounded, no purchasing authority."""
from datetime import date
from fractions import Fraction
from pathlib import Path
import argparse,itertools,json,math,re,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v2_1'))
import agent_gate as gate
import proof
p=gate.p
class Hold(ValueError):pass
def require(x,keys):
    if type(x) is not dict or set(x)!=set(keys):raise Hold('FIELDS_MISMATCH')
def ident(s):
    if type(s) is not str or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,39}',s):raise Hold('INVALID_IDENTIFIER')
    return s
def day(s):
    if type(s) is not str or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',s):raise Hold('INVALID_DATE')
    try:return date.fromisoformat(s)
    except ValueError:raise Hold('INVALID_DATE')
def quantity(s,maximum=100000,positive=False):
    if type(s) is not str or not re.fullmatch(r'\d{1,6}(?:\.\d{1,6})?',s):raise Hold('INVALID_DECIMAL_STRING')
    f=Fraction(s)
    if f>maximum or (positive and f<=0):raise Hold('QUANTITY_OUT_OF_RANGE')
    return f
def names(s,max_n):
    if type(s) is not list or not 1<=len(s)<=max_n:raise Hold('INVALID_NAMES')
    arr=[ident(x) for x in s]
    if len(set(arr))!=len(arr):raise Hold('DUPLICATE_ID')
    return arr
def fmt(x):
    # Reduced integers/fractions; never round a load or a cost before comparison.
    return str(x.numerator) if x.denominator==1 else f'{x.numerator}/{x.denominator}'
def record_common(r,asof,kind,id):
    if r['kind']!=kind or r['id']!=id or type(r['revision']) is not int or r['revision']!=1:raise Hold('RECORD_ID_REVISION_MISMATCH')
    if r['confirmed'] is not True or not day(r['issued'])<=asof<day(r['expires']):raise Hold('UNCONFIRMED_OR_STALE_EVIDENCE')
COMMON=('kind','id','revision','issued','expires','confirmed')
def parse(records,request):
    require(request,('as_of','workloads'))
    asof=day(request['as_of']);reg=records['registry']
    require(reg,COMMON+('pools','offers','ready_from','ready_until'))
    record_common(reg,asof,'registry','portfolio-jan-r1')
    start,end=day(reg['ready_from']),day(reg['ready_until'])
    if start>=end:raise Hold('INVALID_REGISTRY_WINDOW')
    pools=names(reg['pools'],8);offers=names(reg['offers'],12)
    if set(pools)&set(offers) or 'registry' in pools+offers or set(records)!={'registry',*pools,*offers}:raise Hold('COMPLETE_SCOPE_MISMATCH')
    ledgers={};stock={}
    for pid in pools:
        r=records[pid];require(r,COMMON+('intervals',));record_common(r,asof,'pool',pid)
        if type(r['intervals']) is not list or not 1<=len(r['intervals'])<=32:raise Hold('INVALID_LEDGER')
        intervals=[]
        for x in r['intervals']:
            require(x,('from','until','gross_mw','committed_mw','reserved_mw'))
            a,z=day(x['from']),day(x['until']);gross=quantity(x['gross_mw'])
            free=gross-quantity(x['committed_mw'])-quantity(x['reserved_mw'])
            if a>=z or free<0:raise Hold('CONTRADICTORY_LEDGER')
            intervals.append((a,z,free))
        intervals.sort()
        if intervals[0][0]!=start or intervals[-1][1]!=end or any(a[1]!=z[0] for a,z in zip(intervals,intervals[1:])):raise Hold('LEDGER_GAP_OR_OVERLAP')
        ledgers[pid]=intervals
    for oid in offers:
        r=records[oid];require(r,COMMON+('pool','pue','max_it_mw','effective_usd_per_it_kwh','ready_from','ready_until'))
        record_common(r,asof,'offer',oid);pid=ident(r['pool'])
        if pid not in ledgers:raise Hold('UNKNOWN_POOL')
        pue=quantity(r['pue'],5,True)
        if pue<1:raise Hold('PUE_BELOW_ONE')
        a,z=day(r['ready_from']),day(r['ready_until'])
        if not start<=a<z<=end:raise Hold('OFFER_OUTSIDE_REGISTRY')
        stock[oid]=(pid,pue,quantity(r['max_it_mw'],100000,True),quantity(r['effective_usd_per_it_kwh'],100),a,z)
    ws=request['workloads']
    if type(ws) is not list or not 1<=len(ws)<=8:raise Hold('WORKLOAD_LIMIT')
    jobs=[]
    for w in ws:
        require(w,('id','from','until','it_mw','options'));tag=ident(w['id'])
        a,z=day(w['from']),day(w['until'])
        if not asof<=a<z or not start<=a<z<=end:raise Hold('WINDOW_OUTSIDE_VERIFIED_SCOPE')
        opts=names(w['options'],4)
        if set(opts)-stock.keys():raise Hold('UNKNOWN_OFFER_OPTION')
        mw=quantity(w['it_mw'],100000,True)
        jobs.append((tag,a,z,mw,sorted(opts)))
    jobs.sort()
    if len({x[0] for x in jobs})!=len(jobs):raise Hold('DUPLICATE_WORKLOAD_ID')
    if math.prod(len(x[4]) for x in jobs)>65536:raise Hold('SEARCH_BOUND')
    return ledgers,stock,jobs
def solve(records,request):
    """Exact complete enumeration, checking concurrent offer and pool constraints.
    Workloads are indivisible; one selected offer for the entire interval.
    """
    out={'status':'HOLD','reason':'INVALID_OR_MISSING_DATA','assignment':None}
    try:
        ledgers,stock,jobs=parse(records,request)
        boundaries=sorted({x for intervals in ledgers.values() for a,z,_ in intervals for x in (a,z)}|{x for _,a,z,_,_ in jobs for x in (a,z)})
        segments=list(zip(boundaries,boundaries[1:]))
        caps={(pid,i):next(free for a,z,free in intervals if a<=left<right<=z) for pid,intervals in ledgers.items() for i,(left,right) in enumerate(segments)}
        jobsegments=[[i for i,(left,right) in enumerate(segments) if a<=left<right<=z] for _,a,z,_,_ in jobs]
        combinations=math.prod(len(x[4]) for x in jobs)
        feasible=0;best=None;best_assign=None;best_usage=None;first_blocker=None
        for opts in itertools.product(*(j[4] for j in jobs)):
            pool_use={};offer_use={};cost=Fraction(0);conflict=None
            for j,(tag,a,z,mw,_) in enumerate(jobs):
                oid=opts[j];pool,pue,limit,rate,oa,oz=stock[oid]
                if not oa<=a<z<=oz:
                    conflict={'kind':'OFFER_WINDOW','workload':tag,'offer':oid};break
                cost+=mw*1000*24*(z-a).days*rate
                for i in jobsegments[j]:
                    k=(oid,i);poolk=(pool,i)
                    offer_use[k]=offer_use.get(k,Fraction(0))+mw
                    pool_use[poolk]=pool_use.get(poolk,Fraction(0))+mw*pue
                    if offer_use[k]>limit:
                        conflict={'kind':'OFFER_CONCURRENT_IT_MW','offer':oid,'segment':[x.isoformat() for x in segments[i]],'required':fmt(offer_use[k]),'available':fmt(limit)};break
                    if pool_use[poolk]>caps[poolk]:
                        conflict={'kind':'SHARED_FACILITY_MW','pool':pool,'segment':[x.isoformat() for x in segments[i]],'required':fmt(pool_use[poolk]),'available':fmt(caps[poolk])};break
                if conflict:break
            if conflict:
                if first_blocker is None:first_blocker=conflict
                continue
            feasible+=1
            if best is None or (cost,opts)<(best,best_assign):
                best,best_assign,best_usage=cost,opts,pool_use
        if best is None:
            return {'status':'REJECT','reason':'NO_FEASIBLE_ASSIGNMENT_IN_VERIFIED_SCOPE','assignment':None,'combinations_checked':combinations,'feasible_combinations':0,'first_conflict':first_blocker}
        utilization=[]
        for (pool,i),load in sorted(best_usage.items()):
            utilization.append({'pool':pool,'segment':[x.isoformat() for x in segments[i]],'facility_mw_used':fmt(load),'facility_mw_available':fmt(caps[(pool,i)]),'headroom_mw':fmt(caps[(pool,i)]-load)})
        return {'status':'REVIEW','reason':'FEASIBLE_IN_SYNTHETIC_VERIFIED_SCOPE','assignment':{job[0]:oid for job,oid in zip(jobs,best_assign)},'combinations_checked':combinations,'feasible_combinations':feasible,'full_load_energy_cost_usd':fmt(best),'pool_usage':utilization,'first_rejected_combination_conflict':first_blocker}
    except (Hold,ValueError,KeyError,TypeError,ArithmeticError,StopIteration) as e:
        out['reason']=str(e) if isinstance(e,Hold) else 'INVALID_OR_MISSING_DATA'
        return out
def reference(request):
    try:
        records,manifest=proof.read_verified()
        decision=solve(records,request);status='RECORD_AND_REPLAY_VERIFIED'
        pins={k:{f:v[f] for f in ('image_sha256','state_root','receipt_id','receipt_sha256','object_id')} for k,v in manifest.items()}
    except (ValueError,KeyError,OSError,TypeError,RuntimeError,proof.subprocess.SubprocessError):
        decision={'status':'HOLD','reason':'PROOF_VERIFICATION_FAILED','assignment':None};status='FAILED';pins={}
    e={'schema':'power-passport-portfolio-v2.2','request':request,'decision':decision,'proof_status':status,'pins':pins,'manifest_sha256':p.digest(ROOT/'manifest.json')}
    e['decision_digest']=p.fingerprint(e);return e
def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='cmd',required=True)
    for name in ('decide','judge'):
        cmd=sub.add_parser(name);cmd.add_argument('--request',required=True)
        if name=='judge':cmd.add_argument('--proposal',required=True)
    a=parser.parse_args()
    try:
        if a.request=='-':raise gate.InputError('TRUSTED_REQUEST_MUST_BE_SEPARATE_FILE')
        request=gate.read_json(a.request);ref=reference(request)
        if a.cmd=='decide':
            print(json.dumps(ref,indent=2,sort_keys=True));return 0 if ref['proof_status']=='RECORD_AND_REPLAY_VERIFIED' else 3
        result=gate.judge(gate.read_json(a.proposal),ref);print(json.dumps(result,sort_keys=True))
        return {'ACCEPT':0,'REJECT':2,'ABSTAIN':3}[result['verdict']]
    except (gate.InputError,OSError,ValueError,TypeError,RecursionError):
        print(json.dumps({'verdict':'ABSTAIN','reason':'INVALID_INPUT_OR_RUNTIME'}));return 3
if __name__=='__main__':sys.exit(main())
