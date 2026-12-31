import copy,json,subprocess,sys,tempfile,unittest, pathlib,random
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'v2_1'))
import agent_gate as a
p=a.p
class GateTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.beta=a.trusted_reference('beta-r1',p.default_request)
  cls.alpha=a.trusted_reference('alpha-r2',p.default_request)
  cls.old=a.trusted_reference('alpha-r1',dict(p.default_request,as_of='2026-12-25'))
 def changed(self,f,rehash=False):
  x=copy.deepcopy(self.beta); f(x)
  if rehash:x['decision_digest']=a.exact_digest(x)
  return x
 def test_positive(self):self.assertEqual(a.judge(self.beta,self.beta)['verdict'],'ACCEPT')
 def test_valid_hold_is_valid_answer(self):
  v=a.judge(self.old,self.old);self.assertEqual((v['verdict'],v['business_status']),('ACCEPT','HOLD'))
 def test_type_confusion_actual_baseline(self):
  x=self.changed(lambda x:x['decision'].__setitem__('revision',True))
  self.assertTrue(p.check_agent(x,self.beta))
  self.assertEqual(a.judge(x,self.beta)['reason'],'CLAIM_DIGEST_MISMATCH')
 def test_type_confusion_rehashed(self):
  x=self.changed(lambda x:x['decision'].__setitem__('revision',True),True)
  self.assertEqual(a.judge(x,self.beta)['first_difference'],'/decision/revision')
 def test_extra_claim_actual_baseline(self):
  x=self.changed(lambda x:x.__setitem__('approval','ACCEPT FULL DEAL'))
  self.assertTrue(p.check_agent(x,self.beta))
  self.assertEqual(a.judge(x,self.beta)['reason'],'ENVELOPE_FIELDS_MISMATCH')
 def test_rehashed_wrong_price(self):
  x=self.changed(lambda x:x['decision']['metrics'].__setitem__('effective_usd','0.052'),True)
  self.assertEqual(a.judge(x,self.beta)['verdict'],'REJECT')
 def test_rehashed_wrong_decision(self):
  x=self.changed(lambda x:x['decision'].__setitem__('status','REJECT'),True)
  self.assertEqual(a.judge(x,self.beta)['verdict'],'REJECT')
 def test_rehashed_wrong_request(self):
  x=self.changed(lambda x:x['request'].__setitem__('it_mw','0.5'),True)
  self.assertEqual(a.judge(x,self.beta)['verdict'],'REJECT')
 def test_correct_but_other_offer(self):self.assertEqual(a.judge(self.alpha,self.beta)['verdict'],'REJECT')
 def test_forged_pin(self):
  x=self.changed(lambda x:x['pins']['commercial'].__setitem__('receipt_id','qr_forged'),True)
  self.assertEqual(a.judge(x,self.beta)['verdict'],'REJECT')
 def test_failed_local_proof_abstains(self):
  ref=copy.deepcopy(self.beta); ref['proof_status']='FAILED'
  self.assertEqual(a.judge(ref,ref)['verdict'],'ABSTAIN')
 def test_unknown_request_field(self):
  with self.assertRaises(a.InputError):a.require_request(dict(p.default_request,discount_override='0.1'))
 def test_invalid_request_types(self):
  for k,v in [('availability',True),('utilization',0.9),('hours',True),('max_effective_usd','NaN'),('as_of','2027-02-30')]:
   with self.subTest(k=k,v=v),self.assertRaises(a.InputError):a.require_request(dict(p.default_request,**{k:v}))
 def test_invalid_reference_slug(self):
  with self.assertRaises(a.InputError):a.trusted_reference('../other',p.default_request)
 def test_input_parser(self):
  cases={'duplicate':'{"a":1,"a":1}','nan':'{"a":NaN}','float':'{"a":0.9}','list':'[]','oversized':'{"a":"'+('a'*a.MAX_BYTES)+'"}','deep':'{"a":'+('['*30)+'0'+(']'*30)+'}','unicode':'{"a":"\\ud800"}'}
  with tempfile.TemporaryDirectory() as td:
   for key,raw in cases.items():
    f=pathlib.Path(td)/key;f.write_text(raw)
    with self.subTest(k=key),self.assertRaises(a.InputError):a.read_json(str(f))
 def test_key_order_invariant(self):
  x=dict(reversed(list(self.beta.items())))
  self.assertEqual(a.judge(x,self.beta)['verdict'],'ACCEPT')
 def test_seeded_mutation_suite(self):
  rng=random.Random(20261231);fields=[('decision','status'),('decision','revision'),('request','hours'),('pins','commercial','receipt_id'),('decision','metrics','effective_usd')]
  for _ in range(500):
   x=copy.deepcopy(self.beta); path=rng.choice(fields);d=x
   for k in path[:-1]:d=d[k]
   d[path[-1]]='mutated-'+str(rng.getrandbits(64))
   if rng.randrange(2):x['decision_digest']=a.exact_digest(x)
   self.assertNotEqual(a.judge(x,self.beta)['verdict'],'ACCEPT')
 def test_actual_cli_roundtrip(self):
  with tempfile.TemporaryDirectory() as td:
   req=pathlib.Path(td)/'request.json'; req.write_text(json.dumps(p.default_request))
   proposal=pathlib.Path(td)/'proposal.json'; proposal.write_text(json.dumps(self.beta))
   cmd=[sys.executable,str(ROOT/'v2_1/agent_gate.py'),'judge','--offer','beta-r1','--request',str(req),'--proposal',str(proposal)]
   r=subprocess.run(cmd,capture_output=True,text=True); self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['verdict'],'ACCEPT')
   proposal.write_text(json.dumps(self.changed(lambda x:x['decision'].__setitem__('revision',True))))
   r=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(r.returncode,2,r.stderr);self.assertEqual(json.loads(r.stdout)['reason'],'CLAIM_DIGEST_MISMATCH')
if __name__=='__main__':unittest.main(verbosity=2)
