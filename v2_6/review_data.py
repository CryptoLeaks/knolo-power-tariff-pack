"""Build a deterministic offline review exhibit from the earlier verified release artifacts."""
from pathlib import Path
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1];HERE=ROOT/'v2_6';DATA=HERE/'review'/'evidence.json'
RELEASES=('v2_2','v2_3','v2_4','v2_5')
SCENARIOS=(('budget-gap','Budget gap','Physical capacity fits, but a documented cash commitment exceeds the independent budget.'),('verified-under-budget','Affordable verified option','Verified rights and modeled cash fit; a lower conditional price is not approval.'),('all-over-budget','No affordable option','Even the best documented conditional price is over the independent budget.'),('facility-meter','Meter boundary','Facility billed energy includes PUE; the price alone does not establish authority.'),('shared-daily-fee','Shared fees','Two overlapping workloads occupy 15 distinct days, not 20.'))
BAD=(('budget-gap','false-cheap-approval','Cheaper pending-rights option falsely approved'),('shared-daily-fee','false-double-counted-days','Shared active-day fee counterfactual double-counted'))
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(d):return json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def get_json(path):return json.loads(path.read_text())
def within(path,root):
    # Artifacts are under an explicitly fixed trusted checkout, never claimant-chosen paths.
    if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink():raise ValueError('UNSAFE_ARTIFACT_PATH')
    return path

def verify_release(root,release):
    manifest=within(root/release/'release-sha256.json',root);m=get_json(manifest)
    if type(m) is not dict or not m:raise ValueError('BAD_RELEASE_MANIFEST')
    for rel,digest in m.items():
        if type(rel) is not str or Path(rel).is_absolute() or '..' in Path(rel).parts or type(digest) is not str or not re.fullmatch(r'[0-9a-f]{64}',digest):raise ValueError('INVALID_MANIFEST_ENTRY')
        # V2.2/2.3 used pack-relative paths; V2.4/2.5 used repository-relative paths. Never silently guess.
        if release in ('v2_2','v2_3'):
            path=within(root/release/rel,root/release)
        else:
            if not rel.startswith(release+'/'):raise ValueError('INVALID_MANIFEST_SCOPE')
            path=within(root/rel,root/release)
        if sha(path.read_bytes())!=digest:raise ValueError('FILE_HASH_MISMATCH: '+rel)
    return {'release':release,'files_checked':len(m),'manifest_sha256':sha(manifest.read_bytes())}

def read_envelope(path):
    d=get_json(path);claimed=d.get('decision_digest');unsigned={k:v for k,v in d.items() if k!='decision_digest'}
    if type(claimed) is not str or sha(canon(unsigned))!=claimed:raise ValueError('DECISION_DIGEST_MISMATCH')
    return d

def first_difference(a,b,path=''):
    if type(a) is not type(b):return path or '/'
    if type(a) is dict:
        if set(a)!=set(b):return path+'/fields'
        for k in sorted(a):
            diff=first_difference(a[k],b[k],path+'/'+k)
            if diff:return diff
    elif type(a) is list:
        if len(a)!=len(b):return path+'/length'
        for i,(x,y) in enumerate(zip(a,b)):
            diff=first_difference(x,y,path+'/'+str(i))
            if diff:return diff
    elif a!=b:return path or '/'
    return None

def build(root=ROOT):
    manifests=[verify_release(root,v) for v in RELEASES];m={v:get_json(root/p/'manifest.json') for v,p in [('capacity','v2_2'),('authority','v2_3'),('commercial_schedule','v2_5')]};pins={}
    for kind,records in m.items():
        version={'capacity':'v2_2','authority':'v2_3','commercial_schedule':'v2_5'}[kind]
        for slug,rec in records.items():
            pins[f'{kind}/{slug}']={'pack':version,'slug':slug,'kind':kind,'image_sha256':rec['image_sha256'],'state_root':rec['state_root'],'receipt_id':rec['receipt_id'],'receipt_sha256':rec['receipt_sha256'],'object_id':rec['object_id'],'receipt_path':f'../../{version}/artifacts/{slug}.receipt.json','verify_path':f'../../{version}/artifacts/{slug}.verify.json','cite_path':f'../../{version}/artifacts/{slug}.cite.json'}
    cases=[];refs={}
    for sid,title,summary in SCENARIOS:
        path=root/'v2_5'/'examples'/f'{sid}-decision.json';ref=read_envelope(path);q=get_json(root/'v2_5'/'examples'/f'{sid}-request.json')
        if canon(q)!=canon(ref['request']) or ref['proof_status']!='RECORD_AND_REPLAY_VERIFIED':raise ValueError('CASE_REQUEST_OR_PROOF_MISMATCH')
        expected={kind:sha((root/version/'manifest.json').read_bytes()) for kind,version in [('capacity','v2_2'),('authority','v2_3'),('commercial_schedule','v2_5')]}
        if ref['manifest_sha256']!=expected:raise ValueError('CASE_MANIFEST_MISMATCH')
        expectedpins={kind:{slug:{f:val[f] for f in ('image_sha256','state_root','receipt_id','receipt_sha256','object_id')} for slug,val in recs.items()} for kind,recs in m.items()}
        if canon(ref['pins'])!=canon(expectedpins):raise ValueError('CASE_PIN_MISMATCH')
        refs[sid]=ref;cases.append({'id':sid,'title':title,'summary':summary,'request':q,'decision':ref['decision'],'digest':ref['decision_digest'],'decision_path':f'../../v2_5/examples/{sid}-decision.json','request_path':f'../../v2_5/examples/{sid}-request.json','proof_count':sum(len(x) for x in ref['pins'].values())})
    adversarial=[]
    for sid,bad,title in BAD:
        x=read_envelope(root/'v2_5'/'examples'/f'{bad}.json');ref=refs[sid]
        diff=first_difference(x['decision'],ref['decision'],'/decision')
        if not diff or first_difference(x['request'],ref['request']):raise ValueError('BAD_NEGATIVE_CONTROL')
        adversarial.append({'id':bad,'case':sid,'title':title,'claim_digest':x['decision_digest'],'reference_digest':ref['decision_digest'],'first_decision_difference':diff,'recorded_verdict':'REJECT','path':f'../../v2_5/examples/{bad}.json'})
    return {'schema':'passport-review-exhibit-v1','scope':'Recorded synthetic decisions, not live browser verification or facts about offers','release_manifests':manifests,'cases':cases,'adversarial':adversarial,'receipts':pins}

def main():
    d=build();value=json.dumps(d,indent=2,sort_keys=True,ensure_ascii=False)+'\n'
    js='window.PASSPORT_EVIDENCE = '+value.rstrip()+';\n'
    if sys.argv[1:]==['--check'] or (len(sys.argv)==3 and sys.argv[1]=='--case'):
        if DATA.read_text()!=value or (DATA.parent/'evidence.js').read_text()!=js:raise SystemExit('FAIL: stale or modified review evidence')
        if sys.argv[1]=='--case':
            case=next((c for c in d['cases'] if c['id']==sys.argv[2]),None)
            if case is None:raise SystemExit('unknown case')
            print(json.dumps({'scope':d['scope'],'case':case,'receipt_pointers':d['receipts']},indent=2,sort_keys=True))
        else:print(f'PASS: {sum(x["files_checked"] for x in d["release_manifests"])} prior artifact hashes; {len(d["cases"])} cases, {len(d["adversarial"])} negative controls, {len(d["receipts"])} receipt pointers; recorded only')
    elif not sys.argv[1:]:
        DATA.write_text(value);(DATA.parent/'evidence.js').write_text(js)
    else:raise SystemExit('use --check, --case CASE_ID, or no arguments')
if __name__=='__main__':main()
