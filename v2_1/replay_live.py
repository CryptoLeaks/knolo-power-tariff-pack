"""Fresh read-only MCP round trip over every committed V2 image and query.

Writes a report to stdout. All temporary mount configurations and new receipts
stay within fresh temporary directories. Never rebuilds or modifies V2.
"""
from pathlib import Path
import json,sys,tempfile,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'v2'))
import passport as p
import build_receipts as b
def check():
 manifest=p.load_manifest(); result=[]
 for lane,cases in sorted(manifest.items()):
  with tempfile.TemporaryDirectory(prefix='passport-fresh-') as tmp:
   home=Path(tmp);source=ROOT/'v2'/'artifacts'/lane/'skills.v5';image=home/'skills.v5'
   shutil.copyfile(source,image)
   pin=p.digest(image)
   if pin!=next(iter(cases.values()))['image_sha256']:raise RuntimeError('image pin mismatch')
   config=home/'mcp.json'
   b.run(b.cli+['mount','add','sha256:'+pin,'--path',image,'--policy',ROOT/'policy.json','--config',config,'--id',lane,'--agent','independent-reviewer','--audit-dir',home/'audit'],home)
   for slug,query,data,rid in b.query(home,config,[(slug,value['query']) for slug,value in sorted(cases.items())]):
    exp=cases[slug]; qarchive=json.loads((ROOT/'v2'/'artifacts'/lane/f'{slug}.query.json').read_text())
    bundle=home/f'{slug}.json'
    b.run(b.cli+['receipt','export',rid,'--config',config,'--out',bundle],home)
    verify=json.loads(b.run(b.cli+['receipt','verify',bundle,'--pack',image],home))
    cite=json.loads(b.run(b.cli+['receipt','cite',bundle,'--pack',image],home))
    rec=json.loads(bundle.read_text())['receipt']
    if not verify.get('ok') or verify['integrity']!='record-and-replay' or verify['decision']!='allow' or verify['principal']!='box:reader':raise RuntimeError('replay proof failed')
    if verify['byteSha256']!=exp['image_sha256'] or verify['stateRoot']!=exp['state_root'] or rec['query']!=query or cite['bundleSha256']!='sha256-'+p.digest(bundle):raise RuntimeError('scope mismatch')
    # Compare exact retrieved object identities and byte ranges, not generated receipt IDs.
    def spans(d):return sorted((x['objectId'],x['start'],x['end'],x['excerpt']) for x in d['hits'])
    if spans(data)!=spans(qarchive):raise RuntimeError('retrieval regression')
    hits=[x for x in data['hits'] if x['objectId']==exp['object_id'] and 'RECORD ' in x['excerpt']]
    if len(hits)!=1:raise RuntimeError('expected record missing')
    record=json.loads(hits[0]['excerpt'].split('RECORD ',1)[1].split('\n',1)[0])
    if record!=exp['record']:raise RuntimeError('record mismatch')
    # Independent archived-claim verifier also reads the source directly from the image.
    if p.verified_record(lane,slug,manifest)!=record:raise RuntimeError('archive reference mismatch')
    result.append({'lane':lane,'slug':slug,'pack_sha256':pin,'state_root':exp['state_root'],'query':query,'fresh_receipt_id':rid,'fresh_receipt_sha256':p.digest(bundle),'archived_receipt_id':exp['receipt_id'],'returned_object_id':exp['object_id'],'actual_verify':verify,'actual_cite':cite,'retrieval_matches_archived':True,'record_matches_image_reader':True})
 if len(result)!=12:raise RuntimeError('coverage mismatch')
 return {'status':'PASS','method':'actual fresh local MCP mount/query + official receipt export/verify/cite + archived image reader comparison','queries_verified':len(result),'results':result}
if __name__=='__main__':print(json.dumps(check(),indent=2))
