import copy, json, random, sys, tempfile, unittest, subprocess
from pathlib import Path
from fractions import Fraction
from decimal import Decimal
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import passport as p
CASES=json.loads((ROOT/'cases.json').read_text())
def req(**kw):return dict(p.default_request,**kw)
def ev(case='alpha-r2',request=None,change=None):
    records=copy.deepcopy(CASES[case])
    if change:
        lane,key,value=change;records[lane][key]=value
    return p.evaluate(records,request or req())
class BusinessTests(unittest.TestCase):
    def test_base_alpha(self):
        d=ev(); self.assertEqual(d['status'],'REVIEW');self.assertEqual(d['metrics']['monthly_usd'],'32288.83');self.assertEqual(d['metrics']['effective_usd'],'0.05900737')
    def test_beta_meter(self):
        d=ev('beta-r1');self.assertEqual(d['metrics']['monthly_usd'],'29954.40');self.assertEqual(d['metrics']['effective_usd'],'0.05474123')
        self.assertLess(Decimal(d['metrics']['effective_usd']),Decimal(ev()['metrics']['effective_usd']))
    def test_capex_all_in(self):
        d=ev('gamma-r1'); self.assertEqual(d['status'],'REJECT')
        self.assertEqual(d['reasons'],['ABOVE_BUDGET'])
        self.assertEqual(d['metrics']['monthly_usd'],'37821.42')
    def test_missing_capacity(self):self.assertEqual(ev('alpha-r1')['reasons'],['UNCONFIRMED_CAPACITY'])
    def test_independent_confirmation(self):self.assertEqual(ev(change=('evidence','independent_capacity',False))['status'],'HOLD')
    def test_capacity_insufficient(self):self.assertEqual(ev(change=('capacity','facility_mw','1.6'))['reasons'],['INSUFFICIENT_IT_CAPACITY'])
    def test_capacity_overlap(self):self.assertEqual(ev(change=('capacity','committed_mw','2'))['reasons'],['CAPACITY_LEDGER_CONTRADICTION'])
    def test_future_ready(self):self.assertEqual(ev(change=('capacity','ready_from','2027-02-01'))['status'],'HOLD')
    def test_capacity_ends_early(self):self.assertEqual(ev(change=('capacity','ready_until','2028-01-01'))['status'],'HOLD')
    def test_expiry_exclusive(self):self.assertEqual(ev(change=('evidence','expires','2026-12-31'))['status'],'HOLD')
    def test_future_evidence(self):self.assertEqual(ev(change=('evidence','issued','2027-01-01'))['status'],'HOLD')
    def test_no_permission(self):self.assertEqual(ev(change=('evidence','permission',False))['status'],'HOLD')
    def test_wrong_offer(self):self.assertEqual(ev(change=('capacity','offer','BETA'))['reasons'],['OFFER_REVISION_MISMATCH'])
    def test_wrong_revision(self):self.assertEqual(ev(change=('capacity','revision',1))['status'],'HOLD')
    def test_unknown_meter(self):self.assertEqual(ev(change=('commercial','meter','unknown'))['status'],'HOLD')
    def test_currency(self):self.assertEqual(ev(change=('commercial','currency','EUR'))['status'],'HOLD')
    def test_horizon(self):self.assertEqual(ev(change=('commercial','capex_months',12))['status'],'HOLD')
    def test_pue_under_one(self):self.assertEqual(ev(change=('commercial','pue','0.99'))['status'],'HOLD')
    def test_budget(self):self.assertEqual(ev(request=req(max_effective_usd='0.055'))['reasons'],['ABOVE_BUDGET'])
    def test_both_reasons(self):self.assertEqual(ev(request=req(it_mw='1.5',max_effective_usd='0.01'))['reasons'],['INSUFFICIENT_IT_CAPACITY','ABOVE_BUDGET'])
    def test_zero_energy(self):self.assertEqual(ev(request=req(availability='0'))['reasons'],['ZERO_DELIVERED_ENERGY'])
    def test_invalid_values(self):
        for val in ('NaN','Infinity','-0.1','1.01',True,1.0,'1e-2'):
            self.assertEqual(ev(request=req(availability=val))['status'],'HOLD',val)
    def test_missing_fees(self):
        r=copy.deepcopy(CASES['alpha-r2']);del r['commercial']['other_monthly']
        self.assertEqual(p.evaluate(r,req())['status'],'HOLD')
    def test_time_window(self):self.assertEqual(ev(request=req(service_until='2029-01-01'))['status'],'HOLD')
    def test_boolean_string(self):self.assertEqual(ev(change=('capacity','confirmed','false'))['status'],'HOLD')
    def test_exact_threshold(self):
        records=copy.deepcopy(CASES['beta-r1']);records['commercial']['rent']='0'
        self.assertEqual(p.evaluate(records,req(max_effective_usd='0.052'))['status'],'REVIEW')
    def test_distinct_utilization(self):
        a=ev(request=req(availability='0.5',utilization='1'))
        self.assertEqual(Decimal(a['metrics']['it_kwh']),Decimal(360000))
    def test_independent_fraction_oracle(self):
        rng=random.Random(20261231)
        for _ in range(1000):
            r=copy.deepcopy(CASES['alpha-r2']); c=r['commercial']
            c.update(rate=str(Decimal(rng.randrange(10,100))/1000),meter=rng.choice(['it','facility']),pue=str(Decimal(rng.randrange(100,150))/100),rent=str(rng.randrange(0,15000)),capex=str(rng.randrange(0,500000)),other_monthly=str(rng.randrange(0,500)))
            a=str(Decimal(rng.randrange(50,100))/100);u=str(Decimal(rng.randrange(50,100))/100)
            d=p.evaluate(r,req(availability=a,utilization=u))
            e=Fraction(1000*720)*Fraction(a)*Fraction(u)
            billed=e*(Fraction(c['pue']) if c['meter']=='facility' else 1)
            cost=billed*Fraction(c['rate'])+Fraction(c['rent'])+Fraction(c['capex'])/36+Fraction(c['other_monthly'])
            self.assertLessEqual(abs(Fraction(d['metrics']['effective_usd'])-cost/e),Fraction(5,10**9))
            self.assertEqual(d['status']=='REJECT',cost/e>Fraction('0.06') or Fraction('1.4')/Fraction(c['pue'])<1)
class RealProofTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before=p.review('alpha-r1',req(as_of='2026-12-25'))
        cls.after=p.review('alpha-r2');cls.beta=p.review('beta-r1');cls.gamma=p.review('gamma-r1')
    def test_all_twelve_real_receipts(self):
        for x,status in ((self.before,'HOLD'),(self.after,'REVIEW'),(self.beta,'REVIEW'),(self.gamma,'REJECT')):
            self.assertEqual(x['proof_status'],'RECORD_AND_REPLAY_VERIFIED');self.assertEqual(x['decision']['status'],status)
    def test_old_valid_receipt(self):
        # Same image & genuinely valid receipt, wrong offer revision.
        path=ROOT/'artifacts/commercial/alpha-r1.receipt.json'
        x=p.cli_json(['receipt','verify',path,'--pack',ROOT/'artifacts/commercial/skills.v5'])
        self.assertTrue(x['ok'])
        self.assertEqual(p.review('alpha-r2',overrides={'commercial':path})['decision']['reasons'],['RECEIPT_SCOPE_MISMATCH'])
    def test_other_offer_valid_receipt(self):
        path=ROOT/'artifacts/capacity/beta-r1.receipt.json'
        self.assertTrue(p.cli_json(['receipt','verify',path,'--pack',ROOT/'artifacts/capacity/skills.v5'])['ok'])
        self.assertEqual(p.review('alpha-r2',overrides={'capacity':path})['decision']['status'],'HOLD')
    def test_valid_superseded_offer(self):
        x=p.review('alpha-r1')
        self.assertEqual(x['proof_status'],'RECORD_AND_REPLAY_VERIFIED');self.assertEqual(x['decision']['reasons'],['SUPERSEDED_REVISION'])
    def test_tampered_image(self):
        image=ROOT/'artifacts/evidence/skills.v5'
        with tempfile.TemporaryDirectory() as td:
            altered=Path(td)/'tampered.v5';b=bytearray(image.read_bytes());b[-1]^=1;altered.write_bytes(b)
            with self.assertRaises(subprocess.CalledProcessError):p.cli_json(['receipt','verify',ROOT/'artifacts/evidence/alpha-r2.receipt.json','--pack',altered])
    def test_tampered_receipt(self):
        with tempfile.TemporaryDirectory() as td:
            b=json.loads((ROOT/'artifacts/commercial/alpha-r2.receipt.json').read_text()); b['receipt']['query']='passport-commercial-beta-r1'
            f=Path(td)/'bad.json';f.write_text(json.dumps(b))
            self.assertEqual(p.review('alpha-r2',overrides={'commercial':f})['proof_status'],'FAILED')
    def test_false_ai_with_correct_receipts(self):
        good=self.after;fake=copy.deepcopy(good);fake['decision']['metrics']['effective_usd']='0.038'
        fake['decision_digest']=p.fingerprint({k:v for k,v in fake.items() if k!='decision_digest'})
        self.assertFalse(p.check_agent(fake,good));self.assertTrue(p.check_agent(good,good))
    def test_wrong_request(self):
        fake=copy.deepcopy(self.after);fake['request']['it_mw']='2'
        self.assertFalse(p.check_agent(fake,self.after))
    def test_valid_receipts_wrong_decision(self):
        fake=copy.deepcopy(self.before);fake['decision']['status']='REVIEW'
        self.assertFalse(p.check_agent(fake,self.before))
if __name__=='__main__':unittest.main(verbosity=2)
