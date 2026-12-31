import copy,itertools,json,random,sys,unittest
from datetime import date,timedelta
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import temporal_gate as g
from temporal_source import RECORDS
PHYSICAL=json.loads((ROOT.parent/'v2_2'/'records.json').read_text())
OLD=json.loads((ROOT.parent/'v2_3'/'records.json').read_text())
def job(tag='solo',a='2027-01-20',z='2027-02-01',mw='1',opts=('c-r1',)):
    return {'id':tag,'from':a,'until':z,'it_mw':mw,'options':list(opts)}
def request(*jobs):return {'as_of':'2026-12-31','workloads':list(jobs)}
def day(x):return date.fromisoformat(x)
def days(a,z):return [a+timedelta(days=i) for i in range((z-a).days)]
def oracle(physical,rights,q):
    """Independent explicit-day exhaustive checker. No production helper imports."""
    verified=False; possible=False
    for combo in itertools.product(*(w['options'] for w in q['workloads'])):
        possible_assignment=True;verified_assignment=True;pool_load={};offer_load={}
        for w,oid in zip(q['workloads'],combo):
            o=physical[oid];pool=o['pool'];mw=Fraction(w['it_mw'])
            active=days(day(w['from']),day(w['until']))
            if not day(o['ready_from'])<=active[0] or active[-1]>=day(o['ready_until']):possible_assignment=False;break
            land=rights[pool+'-land'];util=rights[pool+'-utility'];control=rights[pool+'-control']
            if util['holder']!=control['operator']:verified_assignment=False
            fields=[(land,'tenure'),(land,'occupancy'),(util,'assignment'),(control,'control'),(control,'permit')]
            for d in active:
                for r,name in fields:
                    covered=day(r['from'])<=d<day(r['until'])
                    if covered and r[name]=='denied':possible_assignment=False
                    if not covered or r[name]!='verified':verified_assignment=False
                offer_load[oid,d]=offer_load.get((oid,d),Fraction(0))+mw
                pool_load[pool,d]=pool_load.get((pool,d),Fraction(0))+mw*Fraction(o['pue'])
        for (oid,d),load in offer_load.items():
            if load>Fraction(physical[oid]['max_it_mw']):possible_assignment=False
        for (pool,d),load in pool_load.items():
            rec=next(i for i in physical[pool]['intervals'] if day(i['from'])<=d<day(i['until']))
            cap=Fraction(rec['gross_mw']);util=rights[pool+'-utility']
            if util['assignment']=='verified' and day(util['from'])<=d<day(util['until']):cap=min(cap,Fraction(util['firm_mw']))
            headroom=max(Fraction(0),cap-Fraction(rec['committed_mw'])-Fraction(rec['reserved_mw']))
            if load>headroom:possible_assignment=False
        possible|=possible_assignment;verified|=possible_assignment and verified_assignment
    return 'REVIEW' if verified else 'HOLD' if possible else 'REJECT'
class TemporalTests(unittest.TestCase):
    def setUp(self):self.e=copy.deepcopy(RECORDS);self.p=copy.deepcopy(PHYSICAL)
    def solve(self,*jobs):return g.solve(self.p,self.e,request(*jobs))
    def test_late_cap_not_extrapolated(self):
        q=request(job());self.assertEqual(g.previous.solve(self.p,self.e,q)['status'],'REJECT');self.assertEqual(self.solve(job())['status'],'HOLD')
    def test_denial_not_extrapolated(self):
        self.assertEqual(self.solve(job(a='2027-01-10',opts=('a-r1',)))['status'],'HOLD')
        self.assertEqual(self.solve(job(a='2027-01-09',opts=('a-r1',)))['status'],'REJECT')
    def test_early_known_cap(self):
        self.assertEqual(self.solve(job(a='2027-01-01',z='2027-01-10'))['status'],'REJECT')
        self.assertEqual(self.solve(job(a='2027-01-01',z='2027-01-10',mw='0.4'))['status'],'REVIEW')
    def test_halfopen_boundary_crossing(self):
        self.assertEqual(self.solve(job(a='2027-01-10',mw='0.4'))['status'],'HOLD')
        self.assertEqual(self.solve(job(a='2027-01-09',mw='0.4'))['status'],'HOLD')
        self.assertEqual(self.solve(job(a='2027-01-09',mw='1'))['status'],'REJECT')
    def test_independent_utility_window(self):
        self.e['west-control']['until']='2027-01-02';self.e['west-utility']['until']='2027-02-01'
        self.assertEqual(self.solve(job())['status'],'REJECT')
    def test_pending_assignment_never_approve(self):
        self.e['west-utility']['assignment']='pending';self.e['west-utility']['until']='2027-02-01'
        self.assertEqual(self.solve(job())['status'],'HOLD')
    def test_covered_denial_with_other_gap(self):
        self.e['east-land']['from']='2027-01-20';self.assertEqual(self.solve(job(a='2027-01-09',opts=('a-r1',)))['status'],'REJECT')
    def test_holder_mismatch_holds(self):
        self.e['west-utility'].update(holder='other-owner',firm_mw='1.9',until='2027-02-01')
        self.assertEqual(self.solve(job())['status'],'HOLD')
    def test_no_approval_without_verified_rights(self):
        r=self.solve(job());self.assertIsNone(r['assignment']);self.assertEqual(r['upper_bound_result'],'REVIEW');self.assertEqual(r['verified_result'],'REJECT')
    def test_prior_default_four_cases(self):
        for fn in (ROOT.parent/'v2_3'/'examples').glob('*-request.json'):
            q=json.loads(fn.read_text());old=g.previous.solve(self.p,OLD,q);new=g.solve(self.p,OLD,q)
            self.assertEqual(new['status'],old['status']);self.assertEqual(new['assignment'],old['assignment'])
    def test_stale_or_bad_rights(self):
        self.e['west-utility']['expires']='2026-12-31';self.assertEqual(self.solve(job())['status'],'HOLD')
        self.e['west-utility']['expires']='2027-01-08';self.e['west-utility']['assignment']=False;self.assertEqual(self.solve(job())['status'],'HOLD')
    def test_shared_capacity_remains_enforced(self):
        self.assertEqual(self.solve(job('one'),job('two'))['status'],'REJECT')
    def test_oracle_600(self):
        rng=random.Random(2134);start=date(2027,1,1)
        for ix in range(600):
            e=copy.deepcopy(RECORDS)
            for pool in ('east','west'):
                for k,fields in [('land',('tenure','occupancy')),('utility',('assignment',)),('control',('control','permit'))]:
                    r=e[pool+'-'+k];a=rng.randrange(0,22);z=rng.randrange(a+1,32)
                    if rng.randrange(3)==0:a,z=0,31
                    r['from']=(start+timedelta(days=a)).isoformat();r['until']=(start+timedelta(days=z)).isoformat()
                    for f in fields:r[f]=rng.choice(('verified','verified','pending','denied'))
                    if k=='utility':r['firm_mw']=rng.choice(('0.5','1.0','1.4','1.9','2.5'))
            jobs=[]
            for i in range(rng.choice((1,1,2))):
                a=rng.randrange(0,30);z=rng.randrange(a+1,32)
                jobs.append(job(f'unit-{i}',(start+timedelta(days=a)).isoformat(),(start+timedelta(days=z)).isoformat(),rng.choice(('0.4','0.8','1','1.25')),rng.choice((('a-r1',),('c-r1',),('a-r1','c-r1'),('a-r1','b-r1','c-r1')))))
            q=request(*jobs)
            with self.subTest(ix=ix):self.assertEqual(g.solve(self.p,e,q)['status'],oracle(self.p,e,q))
if __name__=='__main__':unittest.main()
