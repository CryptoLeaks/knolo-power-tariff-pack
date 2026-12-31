"""Build and independently replay one additional synthetic V5 commercial schedule pack."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v2'))
import build_receipts as b
import passport as p
from commercial_source import RECORDS,write
IMAGE_ID="commercial-schedule"
OUT=ROOT/'artifacts'
def build():
    write();OUT.mkdir(exist_ok=True); m={}
    with tempfile.TemporaryDirectory(prefix='commercial-build-') as td:
        base=Path(td); pub=base/'pub'; rec=base/'rec';pub.mkdir();rec.mkdir()
        shutil.copytree(ROOT/'pack'/'skills',pub/'skills');(pub/'managed').mkdir()
        config=pub/'box.json'
        b.run(b.box+['init','--config',config,'--skills',pub/'skills','--managed-skills',pub/'managed','--agent','publisher'],pub)
        b.run(b.box+['build','--config',config],pub)
        image=OUT/'skills.v5';shutil.copyfile(pub/'.knolo/box/skills.v5',image)
        (OUT/'image-verify.json').write_text(b.run(b.cli+['verify',image],pub))
        pin=p.digest(image);rimage=rec/'skills.v5';shutil.copyfile(image,rimage);conf=rec/'mcp.json'
        b.run(b.cli+['mount','add','sha256:'+pin,'--path',rimage,'--policy',ROOT.parent/'policy.json','--config',conf,'--id',IMAGE_ID,'--agent','receiver','--audit-dir',rec/'audit'],rec)
        for slug,q,data,rid in b.query(rec,conf,[(s,f'passport-commercial-schedule-{s}') for s in sorted(RECORDS)]):
            hits=[h for h in data['hits'] if 'RECORD ' in h['excerpt'] and q in h['excerpt']]
            if len(hits)!=1:raise ValueError('ambiguous record')
            hit=hits[0];record=json.loads(hit['excerpt'].split('RECORD ',1)[1].split('\n',1)[0])
            if p.canonical(record)!=p.canonical(RECORDS[slug]):raise ValueError('source mismatch')
            bundle=OUT/f'{slug}.receipt.json'
            b.run(b.cli+['receipt','export',rid,'--config',conf,'--out',bundle],rec)
            verify=json.loads(b.run(b.cli+['receipt','verify',bundle,'--pack',image],rec))
            cite=json.loads(b.run(b.cli+['receipt','cite',bundle,'--pack',image],rec))
            if not verify.get('ok') or verify['decision']!='allow':raise ValueError('verify failed')
            for ext,value in [('query',data),('verify',verify),('cite',cite)]:
                (OUT/f'{slug}.{ext}.json').write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
            m[slug]={'query':q,'image_sha256':pin,'state_root':verify['stateRoot'],'receipt_id':rid,'receipt_sha256':p.digest(bundle),'object_id':hit['objectId'],'record':record}
    (ROOT/'manifest.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
    for slug in m:verify_record(slug,m)
    return m
def verify_record(slug,m,override=None):
    e=m[slug]; image=OUT/'skills.v5'; receipt=Path(override) if override else OUT/f'{slug}.receipt.json'
    if p.digest(image)!=e['image_sha256'] or p.digest(receipt)!=e['receipt_sha256']:raise ValueError('pin mismatch')
    raw=json.loads(receipt.read_text());r=raw['receipt']
    verify=p.cli_json(['receipt','verify',receipt,'--pack',image])
    cite=p.cli_json(['receipt','cite',receipt,'--pack',image])
    if (verify.get('ok') is not True or verify.get('integrity')!='record-and-replay' or verify.get('decision')!='allow' or verify.get('principal')!='box:reader' or verify.get('receiptId')!=e['receipt_id'] or verify.get('byteSha256')!=e['image_sha256'] or verify.get('stateRoot')!=e['state_root'] or r['imageId']!=IMAGE_ID or r['query']!=e['query'] or cite.get('bundleSha256')!='sha256-'+p.digest(receipt)):
        raise ValueError('proof scope mismatch')
    spans=[v for v in r['returned'] if v['objectId']==e['object_id']]
    if len(spans)!=1:raise ValueError('missing cited object')
    text=json.loads(subprocess.run(['node',str(ROOT.parent/'v2'/'read_chunk.mjs'),str(image),e['object_id']],capture_output=True,text=True,check=True,timeout=15).stdout)
    match=re.search(r'^RECORD (\{[^\n]+\})$',text['text'],re.M)
    if text['objectId']!=e['object_id'] or text['stateRoot']!=e['state_root'] or not match or spans[0]['start']>match.start() or spans[0]['end']<match.end() or e['query'] not in text['text']:
        raise ValueError('record outside citation')
    record=json.loads(match.group(1))
    if p.canonical(record)!=p.canonical(e['record']):raise ValueError('record mismatch')
    return record
def read_verified():
    m=json.loads((ROOT/'manifest.json').read_text())
    return {slug:verify_record(slug,m) for slug in sorted(m)},m
def fresh():
    m=json.loads((ROOT/'manifest.json').read_text());result=[]
    with tempfile.TemporaryDirectory(prefix='commercial-replay-') as td:
        home=Path(td);image=home/'skills.v5';shutil.copyfile(OUT/'skills.v5',image);conf=home/'mcp.json'
        pin=p.digest(image)
        b.run(b.cli+['mount','add','sha256:'+pin,'--path',image,'--policy',ROOT.parent/'policy.json','--config',conf,'--id',IMAGE_ID,'--agent','reviewer','--audit-dir',home/'audit'],home)
        for slug,q,data,rid in b.query(home,conf,[(s,v['query']) for s,v in sorted(m.items())]):
            e=m[slug]; old=json.loads((OUT/f'{slug}.query.json').read_text())
            def spans(d):return sorted((x['objectId'],x['start'],x['end'],x['excerpt']) for x in d['hits'])
            if spans(data)!=spans(old):raise ValueError('fresh retrieval mismatch')
            bundle=home/f'{slug}.receipt.json';b.run(b.cli+['receipt','export',rid,'--config',conf,'--out',bundle],home)
            verify=json.loads(b.run(b.cli+['receipt','verify',bundle,'--pack',image],home))
            cite=json.loads(b.run(b.cli+['receipt','cite',bundle,'--pack',image],home))
            raw=json.loads(bundle.read_text())['receipt']
            if verify.get('ok') is not True or verify['integrity']!='record-and-replay' or verify['decision']!='allow' or verify['principal']!='box:reader' or verify['byteSha256']!=e['image_sha256'] or verify['stateRoot']!=e['state_root'] or raw['imageId']!=IMAGE_ID or raw['query']!=q or cite['bundleSha256']!='sha256-'+p.digest(bundle):raise ValueError('fresh proof scope')
            verified=verify_record(slug,m);hits=[x for x in data['hits'] if x['objectId']==e['object_id'] and 'RECORD ' in x['excerpt']]
            if len(hits)!=1 or p.canonical(json.loads(hits[0]['excerpt'].split('RECORD ',1)[1].split('\n',1)[0]))!=p.canonical(verified):raise ValueError('fresh independent mismatch')
            result.append({'slug':slug,'query':q,'record_verified':True,'object_id':e['object_id'],'receipt_sha256':p.digest(bundle),'fresh_verify':verify,'fresh_cite':cite})
    if len(result)!=len(m):raise ValueError('fresh coverage incomplete')
    return {'status':'PASS','queries_verified':len(result),'receipts':result}
if __name__=='__main__':
    if sys.argv[1:]==['build']:print(json.dumps({'records':list(build())}))
    elif sys.argv[1:]==['fresh']:print(json.dumps(fresh(),indent=2,sort_keys=True))
    else:raise SystemExit('use build or fresh')
