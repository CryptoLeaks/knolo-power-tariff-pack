"""Strict UTF-8 byte-range evidence guard for Power Passport, prior releases untouched."""
from pathlib import Path
import argparse,base64,hashlib,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
sys.path.insert(0,str(REPO/'v2'))
import passport as p
class ScopeError(ValueError):pass

def strict_json(data):
    def pairs(xs):
        out={}
        for k,v in xs:
            if k in out:raise ScopeError('DUPLICATE_JSON_KEY')
            out[k]=v
        return out
    def bad(x):raise ScopeError('NONFINITE_JSON')
    return json.loads(data,object_pairs_hook=pairs,parse_constant=bad)

def covered_record(raw,start,end,query,expected):
    if type(raw) is not bytes or type(start) is not int or type(end) is not int or not 0<=start<end<=len(raw):raise ScopeError('INVALID_BYTE_RANGE')
    try:
        raw.decode('utf-8',errors='strict')
        cited=raw[start:end].decode('utf-8',errors='strict')
    except UnicodeDecodeError as exc:raise ScopeError('INVALID_UTF8_BOUNDARY') from exc
    # Regex positions are native BYTE offsets, never Python/JS string indexes.
    matches=list(re.finditer(rb'^RECORD (\{[^\r\n]+\})\r?$',raw,re.M))
    if len(matches)!=1:raise ScopeError('RECORD_MISSING_OR_AMBIGUOUS')
    m=matches[0]; a,z=m.span(); z-=int(raw[z-1:z]==b'\r')
    if start>a or end<z:raise ScopeError('RECORD_OUTSIDE_CITED_BYTES')
    if type(query) is not str or not query or query not in cited:raise ScopeError('QUERY_OUTSIDE_CITED_BYTES')
    record=strict_json(m.group(1));
    if type(record) is not dict or p.canonical(record)!=p.canonical(expected):raise ScopeError('RECORD_MISMATCH')
    return {'record':record,'record_range':[a,z],'receipt_range':[start,end],'object_bytes':len(raw)}

def check_receipt(image,bundle,e,image_id):
    if p.digest(image)!=e['image_sha256'] or p.digest(bundle)!=e['receipt_sha256']:raise ScopeError('PIN_MISMATCH')
    r=strict_json(bundle.read_bytes())['receipt']
    verify=p.cli_json(['receipt','verify',bundle,'--pack',image]);cite=p.cli_json(['receipt','cite',bundle,'--pack',image])
    if (verify.get('ok') is not True or verify.get('integrity')!='record-and-replay' or verify.get('decision')!='allow' or verify.get('principal')!='box:reader' or verify.get('receiptId')!=e['receipt_id'] or verify.get('byteSha256')!=e['image_sha256'] or verify.get('stateRoot')!=e['state_root'] or r['imageId']!=image_id or r['query']!=e['query'] or cite.get('bundleSha256')!='sha256-'+p.digest(bundle)):raise ScopeError('REPLAY_SCOPE_MISMATCH')
    spans=[x for x in r['returned'] if x['objectId']==e['object_id']]
    if len(spans)!=1:raise ScopeError('MISSING_OR_AMBIGUOUS_CITATION')
    c=strict_json(subprocess.run(['node',str(ROOT/'read_bytes.mjs'),str(image),e['object_id']],capture_output=True,check=True,timeout=15).stdout)
    if c['stateRoot']!=e['state_root'] or c['objectId']!=e['object_id']:raise ScopeError('OBJECT_SCOPE_MISMATCH')
    raw=base64.b64decode(c['base64'],validate=True)
    return covered_record(raw,spans[0]['start'],spans[0]['end'],e['query'],e['record'])

def audit_release(repo=REPO):
    versions={'v2_2':'portfolio','v2_3':'authority','v2_4':'temporal-rights','v2_5':'commercial-schedule'}
    results=[]
    def check(ver,slug,e,folder,image_id):
        x=check_receipt(folder/'skills.v5',folder/f'{slug}.receipt.json',e,image_id)
        results.append({'release':ver,'record_id':slug,'object_id':e['object_id'],'image_id':image_id,'record_range':x['record_range'],'receipt_range':x['receipt_range'],'object_bytes':x['object_bytes']})
    for lane,m in sorted(strict_json((repo/'v2/manifest.json').read_bytes()).items()):
        for slug,e in sorted(m.items()):check('v2',slug,e,repo/'v2/artifacts'/lane,lane)
    for ver,image_id in versions.items():
        for slug,e in sorted(strict_json((repo/ver/'manifest.json').read_bytes()).items()):check(ver,slug,e,repo/ver/'artifacts',image_id)
    return results

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    if not args.check:parser.error('use --check')
    try:r=audit_release();print(json.dumps({'status':'PASS','records':len(r),'checks':r},sort_keys=True,indent=2));return 0
    except (ScopeError,ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({'status':'HOLD','reason':str(e)}));return 3
if __name__=='__main__':raise SystemExit(main())
