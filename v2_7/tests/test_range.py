import base64,json,re,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import range_guard as g
import decision
class RangeTests(unittest.TestCase):
    def setUp(self):
        self.record={'id':'demo','note':'طاقة + 电力 🚇','rate':'0.045'}
        self.text='query-demo\nRECORD '+json.dumps(self.record,ensure_ascii=False)+'\n';self.b=self.text.encode()
    def good(self,start=0,end=None,query='query-demo',record=None,raw=None):return g.covered_record(self.b if raw is None else raw,start,len(self.b) if end is None else end,query,self.record if record is None else record)
    def test_full(self):self.assertEqual(self.good()['record'],self.record)
    def test_character_end_is_wrong(self):
        with self.assertRaisesRegex(g.ScopeError,'RECORD_OUTSIDE|INVALID_UTF8'):self.good(end=len(self.text))
    def test_split_multibyte(self):
        x=self.b.index('ط'.encode())
        with self.assertRaisesRegex(g.ScopeError,'INVALID_UTF8_BOUNDARY'):self.good(end=x+1)
    def test_start_after_record(self):
        with self.assertRaisesRegex(g.ScopeError,'RECORD_OUTSIDE'):self.good(start=self.b.index(b'RECORD')+1)
    def test_query_outside(self):
        with self.assertRaisesRegex(g.ScopeError,'QUERY_OUTSIDE'):self.good(start=self.b.index(b'RECORD'))
    def test_invalid_type(self):
        for x in (True,0.0,'0',None):
            with self.subTest(x=x),self.assertRaises(g.ScopeError):self.good(start=x)
    def test_invalid_bounds(self):
        for a,z in [(-1,3),(1,1),(3,2),(0,len(self.b)+1)]:
            with self.subTest(a=a,z=z),self.assertRaises(g.ScopeError):self.good(start=a,end=z)
    def test_ambiguous_record(self):
        raw=self.b+self.b
        with self.assertRaisesRegex(g.ScopeError,'AMBIGUOUS'):self.good(raw=raw,end=len(raw))
    def test_duplicate_key(self):
        raw=b'query-demo\nRECORD {"id":"demo","id":"demo"}\n'
        with self.assertRaisesRegex(g.ScopeError,'DUPLICATE_JSON'):self.good(raw=raw,end=len(raw),record={'id':'demo'})
    def test_invalid_utf8_outside(self):
        raw=self.b+b'\xff'
        with self.assertRaisesRegex(g.ScopeError,'INVALID_UTF8'):self.good(raw=raw,end=len(self.b))
    def test_type_mismatch(self):
        raw=b'query-demo\nRECORD {"x":true}\n'
        with self.assertRaisesRegex(g.ScopeError,'RECORD_MISMATCH'):self.good(raw=raw,end=len(raw),record={'x':1})
    def test_crlf(self):
        raw=self.text.replace('\n','\r\n').encode(); self.assertEqual(self.good(raw=raw,end=len(raw))['record'],self.record)
    def test_guard_failure_no_assignment(self):
        with patch('decision.check_receipt',side_effect=g.ScopeError('RECORD_OUTSIDE_CITED_BYTES')):
            x=decision.reference({'as_of':'2026-12-31'});self.assertEqual((x['proof_status'],x['decision']['status'],x['decision']['assignment']),('FAILED','HOLD',None))
    def test_missing_manifest_fails_closed(self):
        with patch('decision.p.digest',side_effect=FileNotFoundError('missing manifest')):
            x=decision.reference({'as_of':'2026-12-31'});self.assertEqual((x['proof_status'],x['decision']['status'],x['decision']['assignment']),('FAILED','HOLD',None))
    def test_saved_actual_receipts(self):
        for slug in ('short','long'):
            with self.subTest(slug=slug):
                e=g.strict_json((ROOT/'evidence'/f'{slug}.manifest.json').read_bytes());image=ROOT/'evidence'/f'{slug}.v5';bundle=ROOT/'evidence'/f'{slug}.receipt.json'
                if slug=='short':self.assertEqual(g.check_receipt(image,bundle,e,'utf8-scope')['record'],e['record'])
                else:
                    with self.assertRaisesRegex(g.ScopeError,'RECORD_OUTSIDE_CITED_BYTES'):g.check_receipt(image,bundle,e,'utf8-scope')
if __name__=='__main__':unittest.main()
