import copy,itertools,json,random,sys,unittest
from datetime import date,timedelta
from fractions import Fraction
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import commercial_gate as g
from commercial_source import RECORDS
PHYSICAL=json.loads((ROOT.parent/'v2_2'/'records.json').read_text());RIGHTS=json.loads((ROOT.parent/'v2_3'/'records.json').read_text())
def job(tag='solo',a='2027-01-01',z='2027-01-11',mw='1',opts=('a-r1','b-r1','c-r1')):return {'id':tag,'from':a,'until':z,'it_mw':mw,'options':list(opts)}
def request(*jobs,budget='20000'):return {'as_of':'2026-12-31','workloads':list(jobs),'max_total_usd':budget}
def days(a,z):
    a,z=date.fromisoformat(a),date.fromisoformat(z)
    return [a+timedelta(days=i) for i in range((z-a).days)]
def oracle(physical,rights,prices,req):
    """Explicit-day, independent enumeration with billing event sets, no production helpers."""
    best=None;optimistic=None;unknown=0;jobs=sorted(req['workloads'],key=lambda j:j['id'])
    for combo in itertools.product(*(sorted(w['options']) for w in jobs)):
        poolloads={};offerloads={};fees={};activation=set();charges=Fraction(0);valid=True;verified=True;covered=True
        for w,oid in zip(jobs,combo):
            o=physical[oid];pool=o['pool'];mw=Fraction(w['it_mw']);tariff=prices[oid+'-price'];util=rights[pool+'-utility'];ctrl=rights[pool+'-control'];land=rights[pool+'-land']
            if util['holder']!=ctrl['operator']:verified=False
            for d in days(w['from'],w['until']):
                if d not in days(o['ready_from'],o['ready_until']):valid=False
                for rec,f in [(util,'assignment'),(ctrl,'control'),(ctrl,'permit'),(land,'tenure'),(land,'occupancy')]:
                    cov=d in days(rec['from'],rec['until'])
                    if cov and rec[f]=='denied':valid=False
                    if not cov or rec[f]!='verified':verified=False
                if d not in days(tariff['from'],tariff['until']):covered=False
                poolloads[pool,d]=poolloads.get((pool,d),Fraction(0))+mw*Fraction(o['pue'])
                offerloads[oid,d]=offerloads.get((oid,d),Fraction(0))+mw
                fees[oid,d]=Fraction(tariff['active_day_usd'])
                charges+=mw*24000*Fraction(tariff['rate_usd_per_kwh'])*(Fraction(o['pue']) if tariff['meter']=='facility' else 1)
            activation.add(oid)
        if any(load>Fraction(physical[oid]['max_it_mw']) for (oid,_),load in offerloads.items()):valid=False
        for (pool,d),load in poolloads.items():
            r=next(i for i in physical[pool]['intervals'] if d in days(i['from'],i['until']));util=rights[pool+'-utility'];cap=Fraction(r['gross_mw'])
            if util['assignment']=='verified' and d in days(util['from'],util['until']):cap=min(cap,Fraction(util['firm_mw']))
            if load>max(Fraction(0),cap-Fraction(r['committed_mw'])-Fraction(r['reserved_mw'])):valid=False
        if not valid:continue
        if not covered:unknown+=1;continue
        charges+=sum(fees.values())+sum(Fraction(prices[o+'-price']['activation_usd']) for o in activation)
        rank=(charges,combo)
        if optimistic is None or rank<optimistic:optimistic=rank
        if verified and (best is None or rank<best):best=rank
    budget=Fraction(req['max_total_usd']);status='REVIEW' if best and best[0]<=budget else 'HOLD' if unknown or (optimistic and optimistic[0]<=budget) else 'REJECT'
    return status,best,optimistic,unknown
class CommercialTests(unittest.TestCase):
    def setUp(self):self.p=copy.deepcopy(PHYSICAL);self.r=copy.deepcopy(RIGHTS);self.c=copy.deepcopy(RECORDS)
    def solve(self,*jobs,budget='20000'):return g.solve(self.p,self.r,self.c,request(*jobs,budget=budget))
    def test_budget_changes_decision_not_physics(self):
        q=request(job(),budget='18000');old=g.temporal.solve(self.p,self.r,{k:q[k] for k in ('as_of','workloads')})
        self.assertEqual(old['status'],'REVIEW');self.assertEqual(old['allocation']['full_load_energy_cost_usd'],'13200')
        new=self.solve(job(),budget='18000');self.assertEqual(new['status'],'HOLD');self.assertIsNone(new['assignment'])
        self.assertEqual(new['verified_price_and_rights']['total_usd'],'19200');self.assertEqual(new['conditional_priced_option']['total_usd'],'10800')
    def test_verified_under_budget(self):
        r=self.solve(job());self.assertEqual(r['status'],'REVIEW');self.assertEqual(r['assignment'],{'solo':'c-r1'});self.assertEqual(r['conditional_priced_option']['assignment'],{'solo':'b-r1'})
    def test_lower_than_best_possible_reject(self):self.assertEqual(self.solve(job(),budget='10000')['status'],'REJECT')
    def test_exact_budget_boundary(self):
        self.assertEqual(self.solve(job(),budget='19200')['status'],'REVIEW');self.assertEqual(self.solve(job(),budget='19199.999999')['status'],'HOLD')
    def test_facility_meter(self):
        r=self.solve(job(opts=('a-r1',)),budget='20000');self.assertEqual(r['status'],'HOLD');self.assertEqual(r['conditional_priced_option']['total_usd'],'18560');self.assertEqual(r['conditional_priced_option']['charges_by_offer']['a-r1']['energy_usd'],'10560')
    def test_fee_union_overlap(self):
        r=self.solve(job('one',mw='0.4',opts=('c-r1',)),job('two',mw='0.4',a='2027-01-06',z='2027-01-16',opts=('c-r1',)),budget='20000');self.assertEqual(r['status'],'REVIEW');d=r['verified_price_and_rights']['charges_by_offer']['c-r1'];self.assertEqual(d,{'energy_usd':'10560','activation_usd':'1000','active_days':15,'active_day_fees_usd':'7500','total_usd':'19060'})
    def test_disjoint_days_not_envelope(self):
        r=self.solve(job('one',mw='0.4',a='2027-01-01',z='2027-01-03',opts=('c-r1',)),job('two',mw='0.4',a='2027-01-08',z='2027-01-10',opts=('c-r1',)))
        self.assertEqual(r['verified_price_and_rights']['charges_by_offer']['c-r1']['active_days'],4)
    def test_billing_not_extrapolated(self):
        self.c['c-r1-price']['until']='2027-01-09';r=self.solve(job(opts=('c-r1',)),budget='1');self.assertEqual(r['status'],'HOLD');self.assertEqual(r['unknown_price_assignments'],1)
    def test_bound_scope_swap_revision_meter(self):
        for key,value in [('offer','b-r1'),('offer_revision',2),('pool','east'),('pue','1.1'),('currency','EUR'),('meter','unknown'),('confirmed',False)]:
            with self.subTest(key=key):
                c=copy.deepcopy(self.c);c['c-r1-price'][key]=value;self.assertEqual(g.solve(self.p,self.r,c,request(job()))['status'],'HOLD')
    def test_missing_price_and_invalid_budget(self):
        del self.c['a-r1-price'];self.assertEqual(self.solve(job())['status'],'HOLD');self.assertEqual(self.solve(job(),budget=True)['status'],'HOLD')
    def test_known_capacity_failure_not_cured_by_fee(self):
        r=self.solve(job('one',opts=('c-r1',)),job('two',opts=('c-r1',)));self.assertEqual(r['status'],'REJECT');self.assertIsNone(r['assignment'])
    def test_verified_east_cheaper_pick(self):
        for k in ('land','control','utility'):
            r=self.r['east-'+k]
            for f in ('tenure','occupancy','control','permit','assignment'):
                if f in r:r[f]='verified'
            if 'holder' in r:r['holder']='east-host'
        r=self.solve(job());self.assertEqual(r['assignment'],{'solo':'b-r1'})
    def test_oracle_300(self):
        rng=random.Random(250831);start=date(2027,1,1)
        for ix in range(300):
            p=copy.deepcopy(PHYSICAL);r=copy.deepcopy(RIGHTS);c=copy.deepcopy(RECORDS)
            for pool in ('east','west'):
                for k,fs in [('land',('tenure','occupancy')),('utility',('assignment',)),('control',('control','permit'))]:
                    rr=r[pool+'-'+k]
                    for f in fs:rr[f]=rng.choice(('verified','verified','verified','pending','denied'))
                    if 'holder' in rr:rr['holder']=pool+'-host'
                    if rng.randrange(3)==0:rr['until']=(start+timedelta(days=rng.randrange(8,30))).isoformat()
            for price in c.values():
                price['rate_usd_per_kwh']=rng.choice(('0.03','0.04','0.08'));price['meter']=rng.choice(('it','facility'));price['activation_usd']=str(rng.choice((0,1000,7000)));price['active_day_usd']=str(rng.choice((0,100,500)));price['until']=(start+timedelta(days=rng.choice((15,31)))).isoformat()
            jobs=[]
            for j in range(rng.choice((1,2,3))):
                a=rng.randrange(0,20);z=rng.randrange(a+1,32);jobs.append(job(f'j-{j}',(start+timedelta(days=a)).isoformat(),(start+timedelta(days=z)).isoformat(),rng.choice(('0.2','0.5','0.8','1')),rng.choice((('a-r1','b-r1','c-r1'),('a-r1',),('c-r1',),('a-r1','c-r1')))))
            q=request(*jobs,budget=str(rng.choice((5000,15000,30000,60000))));o=oracle(p,r,c,q);got=g.solve(p,r,c,q)
            with self.subTest(ix=ix):
                self.assertEqual(got['status'],o[0]);self.assertEqual(got.get('unknown_price_assignments',0),o[3]);
                for key,expected in [('verified_price_and_rights',o[1]),('conditional_priced_option',o[2])]:
                    result=got.get(key)
                    if expected is None:self.assertIsNone(result)
                    else:self.assertEqual(Fraction(result['total_usd']),expected[0]);self.assertEqual(tuple(result['assignment'][k] for k in sorted(result['assignment'])),expected[1])
if __name__=='__main__':unittest.main()
