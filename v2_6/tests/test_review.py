import copy,json,shutil,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'v2_6'))
import review_data as r
class ReviewTests(unittest.TestCase):
 def test_release_manifests(self):self.assertEqual(sum(r.verify_release(ROOT,v)['files_checked'] for v in r.RELEASES),215)
 def test_scenarios(self):
  d=r.build(); self.assertEqual([x['decision']['status'] for x in d['cases']],['HOLD','REVIEW','REJECT','HOLD','REVIEW']); self.assertIsNone(d['cases'][0]['decision']['assignment'])
 def test_pointer_paths_and_digest(self):
  for v in r.build()['receipts'].values():
   for k in ('receipt_path','verify_path','cite_path'):
    p=(ROOT/'v2_6'/'review'/v[k]).resolve();self.assertTrue(p.is_relative_to(ROOT));self.assertTrue(p.is_file(),str(p))
   self.assertEqual(r.sha((ROOT/'v2_6'/'review'/v['receipt_path']).read_bytes()),v['receipt_sha256'])
 def test_adversarial(self):
  for b in r.build()['adversarial']:
   self.assertNotEqual(b['claim_digest'],b['reference_digest']);self.assertEqual(b['recorded_verdict'],'REJECT');self.assertTrue(b['first_decision_difference'].startswith('/decision/'))
 def test_modified_file_fails(self):
  with tempfile.TemporaryDirectory() as t:
   jail=Path(t);shutil.copytree(ROOT/'v2_5',jail/'v2_5');p=jail/'v2_5'/'README.md';p.write_text(p.read_text()+'x')
   with self.assertRaisesRegex(ValueError,'FILE_HASH_MISMATCH'):r.verify_release(jail,'v2_5')
 def test_path_escape(self):
  with tempfile.TemporaryDirectory() as t:
   jail=Path(t);p=jail/'v2_5';p.mkdir();(p/'release-sha256.json').write_text(json.dumps({'v2_5/../secret':'0'*64}))
   with self.assertRaisesRegex(ValueError,'INVALID_MANIFEST_ENTRY'):r.verify_release(jail,'v2_5')
 def test_envelope_digest(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'claim.json';d=json.loads((ROOT/'v2_5/examples/budget-gap-decision.json').read_text());d['decision']['status']='REVIEW';p.write_text(json.dumps(d))
   with self.assertRaisesRegex(ValueError,'DECISION_DIGEST_MISMATCH'):r.read_envelope(p)
 def test_generated_matches(self):
  d=r.build();data=json.dumps(d,indent=2,sort_keys=True,ensure_ascii=False)+'\n';self.assertEqual(r.DATA.read_text(),data);self.assertEqual((r.DATA.parent/'evidence.js').read_text(),'window.PASSPORT_EVIDENCE = '+data.rstrip()+';\n')
if __name__=='__main__':unittest.main()
