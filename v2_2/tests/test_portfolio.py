from copy import deepcopy
from datetime import date,timedelta
from fractions import Fraction
from itertools import product
from pathlib import Path
import json,random,sys,unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import portfolio as s
from source_data import RECORDS
def job(name,opts,a='2027-01-01',z='2027-02-01',mw='1'):
    return {'id':name,'from':a,'until':z,'it_mw':mw,'options':opts}
def req(*jobs,asof='2026-12-31'):
    return {'as_of':asof,'workloads':list(jobs)}
def brute_days(records,request):
    # Independent exact day-grid oracle; does not use interval segmentation,
    # parser, ledger, enumerator, or formatting from implementation.
    jobs=sorted(request['workloads'],key=lambda x:x['id']); valid=[]
    for assignment in product(*(sorted(x['options']) for x in jobs)):
        cost=Fraction(0);valid_choice=True;total={}
        for j,o in zip(jobs,assignment):
            a,z=date.fromisoformat(j['from']),date.fromisoformat(j['until']);offer=records[o]
            if not date.fromisoformat(offer['ready_from'])<=a<z<=date.fromisoformat(offer['ready_until']):
                valid_choice=False;break
            mw=Fraction(j['it_mw']);cost+=mw*1000*24*(z-a).days*Fraction(offer['effective_usd_per_it_kwh'])
            for n in range((z-a).days):
                d=(a+timedelta(days=n)).isoformat();k=(d,o);total[k]=total.get(k,0)+mw
        if not valid_choice:continue
        by_pool={}
        for (d,o),mw in total.items():
            offer=records[o]
            if mw>Fraction(offer['max_it_mw']):valid_choice=False;break
            k=(d,offer['pool']);by_pool[k]=by_pool.get(k,0)+mw*Fraction(offer['pue'])
        if not valid_choice:continue
        for (d,pool),mw in by_pool.items():
            x=next(x for x in records[pool]['intervals'] if x['from']<=d<x['until'])
            if mw>Fraction(x['gross_mw'])-Fraction(x['committed_mw'])-Fraction(x['reserved_mw']):valid_choice=False;break
        if valid_choice:valid.append((cost,assignment))
    return min(valid) if valid else None,len(valid),[x['id'] for x in jobs]
class PortfolioTests(unittest.TestCase):
    def solve(self,*jobs,records=RECORDS,asof='2026-12-31'):
        return s.solve(records,req(*jobs,asof=asof))
    def test_individual_pass_joint_fails(self):
        a=job('a',['a-r1']);b=job('b',['b-r1'])
        self.assertEqual(self.solve(a)['status'],'REVIEW');self.assertEqual(self.solve(b)['status'],'REVIEW')
        x=self.solve(a,b);self.assertEqual(x['status'],'REJECT');self.assertEqual(x['first_conflict']['kind'],'SHARED_FACILITY_MW')
        self.assertEqual(x['first_conflict']['required'],'11/5');self.assertEqual(x['first_conflict']['available'],'9/5')
    def test_alternative_cheapest(self):
        x=self.solve(job('first',['a-r1','c-r1']),job('second',['b-r1','c-r1']))
        self.assertEqual(x['assignment'],{'first':'a-r1','second':'c-r1'})
        self.assertEqual(Fraction(x['full_load_energy_cost_usd']),70680)
        self.assertEqual(x['feasible_combinations'],2)
    def test_touching_windows(self):
        x=self.solve(job('a',['a-r1'],z='2027-01-16'),job('b',['b-r1'],a='2027-01-16'))
        self.assertEqual(x['status'],'REVIEW')
    def test_later_capacity_drop(self):
        x=self.solve(job('a',['a-r1'],z='2027-01-16',mw='0.8'),job('b',['b-r1'],z='2027-01-16',mw='0.8'))
        self.assertEqual(x['status'],'REVIEW')
        x=self.solve(job('a',['a-r1'],mw='0.8'),job('b',['b-r1'],mw='0.8'))
        self.assertEqual(x['status'],'REJECT');self.assertEqual(x['first_conflict']['segment'][0],'2027-01-16')
    def test_same_offer_concurrent_cap(self):
        r=deepcopy(RECORDS);r['east']['intervals'][0]['gross_mw']='10';r['east']['intervals'][1]['gross_mw']='10'
        x=self.solve(job('a',['a-r1'],mw='0.8'),job('b',['a-r1'],mw='0.8'),records=r)
        self.assertEqual(x['first_conflict']['kind'],'OFFER_CONCURRENT_IT_MW')
    def test_deterministic_tie(self):
        x=self.solve(job('z',['b-r1','a-r1'],mw='0.1'))
        self.assertEqual(x['assignment']['z'],'a-r1')
        r=deepcopy(RECORDS);r['b-r1']['effective_usd_per_it_kwh']='0.04'
        self.assertEqual(self.solve(job('z',['b-r1','a-r1'],mw='0.1'),records=r)['assignment']['z'],'a-r1')
    def test_order_independent(self):
        a=job('a',['a-r1','c-r1']);b=job('b',['c-r1','b-r1'])
        self.assertEqual(self.solve(a,b),self.solve(b,a))
    def test_dates_scope(self):
        self.assertEqual(self.solve(job('a',['a-r1'],z='2027-02-02'))['status'],'HOLD')
        self.assertEqual(self.solve(job('a',['a-r1'],a='2027-01-02',z='2027-01-01'))['status'],'HOLD')
    def test_unconfirmed_or_expired(self):
        r=deepcopy(RECORDS);r['west']['confirmed']=False
        self.assertEqual(self.solve(job('a',['a-r1']),records=r)['status'],'HOLD')
        self.assertEqual(self.solve(job('a',['a-r1'],a='2027-01-09'),asof='2027-01-08')['status'],'HOLD')
    def test_ledger_gap_and_overlap(self):
        for edge in ('2027-01-15','2027-01-17'):
            r=deepcopy(RECORDS);r['east']['intervals'][0]['until']=edge
            self.assertEqual(self.solve(job('a',['a-r1']),records=r)['reason'],'LEDGER_GAP_OR_OVERLAP')
    def test_contradictory_ledger(self):
        r=deepcopy(RECORDS);r['west']['intervals'][0]['committed_mw']='3'
        self.assertEqual(self.solve(job('a',['c-r1']),records=r)['reason'],'CONTRADICTORY_LEDGER')
    def test_unknown_option_or_pool(self):
        self.assertEqual(self.solve(job('a',['a-r1','unknown']))['status'],'HOLD')
        r=deepcopy(RECORDS);r['a-r1']['pool']='unknown'
        self.assertEqual(self.solve(job('a',['a-r1']),records=r)['status'],'HOLD')
    def test_missing_record_and_extra(self):
        r=deepcopy(RECORDS);del r['b-r1'];self.assertEqual(self.solve(job('a',['a-r1']),records=r)['status'],'HOLD')
        r=deepcopy(RECORDS);r['extra']=r['b-r1'];self.assertEqual(self.solve(job('a',['a-r1']),records=r)['status'],'HOLD')
    def test_bad_types_booleans_duplicates(self):
        for mw in [0,False,1.0,'0','-1','1.0000001','1e0','NaN']:
            self.assertEqual(self.solve(job('a',['a-r1'],mw=mw))['status'],'HOLD')
        self.assertEqual(self.solve(job('a',['a-r1','a-r1']))['status'],'HOLD')
        self.assertEqual(self.solve(job('a',['a-r1']),job('a',['b-r1']))['status'],'HOLD')
        r=deepcopy(RECORDS);r['a-r1']['revision']=True
        self.assertEqual(self.solve(job('a',['a-r1']),records=r)['reason'],'RECORD_ID_REVISION_MISMATCH')
    def test_offer_window(self):
        r=deepcopy(RECORDS);r['a-r1']['ready_until']='2027-01-20'
        self.assertEqual(self.solve(job('a',['a-r1']),records=r)['status'],'REJECT')
        self.assertEqual(self.solve(job('a',['a-r1','c-r1']),records=r)['assignment'],{'a':'c-r1'})
    def test_exact_capacity_equality(self):
        r=deepcopy(RECORDS);r['east']['intervals'][0]['gross_mw']='1.8';r['east']['intervals'][1]['gross_mw']='1.8'
        self.assertEqual(self.solve(job('a',['a-r1']),records=r)['status'],'REVIEW')
        self.assertEqual(self.solve(job('a',['a-r1'],mw='1.000001'),records=r)['status'],'REJECT')
    def test_search_limit(self):
        jobs=[job(f'work-{i}',['a-r1'],mw='0.1') for i in range(9)]
        self.assertEqual(self.solve(*jobs)['reason'],'WORKLOAD_LIMIT')
    def test_wrong_genuine_receipt(self):
        m=json.loads((ROOT/'manifest.json').read_text())
        with self.assertRaises(ValueError):s.proof.verify_record('east',m,ROOT/'artifacts'/'west.receipt.json')
    def test_actual_pack_records(self):
        actual,m=s.proof.read_verified()
        self.assertEqual(actual,RECORDS)
        self.assertEqual(len(m),6)
    def test_claim_gate_false_allocation(self):
        ref={'schema':'x','proof_status':'RECORD_AND_REPLAY_VERIFIED','decision':{'status':'REJECT','assignment':None},'request':req(job('a',['a-r1']))}
        ref['decision_digest']=s.p.fingerprint(ref)
        claim=deepcopy(ref);claim['decision']={'status':'REVIEW','assignment':{'a':'a-r1'}}
        claim['decision_digest']=s.gate.exact_digest(claim)
        self.assertEqual(s.gate.judge(ref,ref)['verdict'],'ACCEPT')
        self.assertEqual(s.gate.judge(claim,ref)['verdict'],'REJECT')
    def test_independent_oracle_240_seeded_scenarios(self):
        rng=random.Random(20261231)
        for n in range(240):
            jobs=[]
            for i in range(rng.randint(1,4)):
                a=rng.randint(1,30);z=rng.randint(a+1,32)
                jobs.append(job(f'j{i}',rng.sample(['a-r1','b-r1','c-r1'],rng.randint(1,3)),f'2027-01-{a:02d}',f'2027-01-{z:02d}' if z<32 else '2027-02-01',rng.choice(['0.1','0.5','0.8','1','1.3'])))
            result=self.solve(*jobs);best,count,ids=brute_days(RECORDS,req(*jobs))
            with self.subTest(n=n):
                self.assertEqual(result['feasible_combinations'],count)
                if best is None:self.assertEqual(result['status'],'REJECT')
                else:
                    self.assertEqual(result['status'],'REVIEW');self.assertEqual(Fraction(result['full_load_energy_cost_usd']),best[0])
                    self.assertEqual(result['assignment'],dict(zip(ids,best[1])))
if __name__=='__main__':unittest.main()
