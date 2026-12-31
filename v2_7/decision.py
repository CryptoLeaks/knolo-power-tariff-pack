"""Recompute V2.5 commercial decisions using strict byte-bounded V5 evidence."""
from pathlib import Path
import argparse,json,sys,subprocess
from range_guard import check_receipt,strict_json,p,ScopeError
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'v2_5'))
import commercial_gate as commercial
SOURCES={'capacity':('v2_2','portfolio'),'authority':('v2_3','authority'),'commercial_schedule':('v2_5','commercial-schedule')}
G= commercial.gate

def reference(request):
    pins={};verified={};proof_status='FAILED'
    manifests={}
    try:
        manifests={k:p.digest(ROOT/v/'manifest.json') for k,(v,_) in SOURCES.items()}
        for kind,(version,image_id) in SOURCES.items():
            d=ROOT/version; manifest=strict_json((d/'manifest.json').read_bytes());data={}
            pins[kind]={}
            for slug,e in sorted(manifest.items()):
                data[slug]=check_receipt(d/'artifacts/skills.v5',d/'artifacts'/f'{slug}.receipt.json',e,image_id)['record']
                pins[kind][slug]={f:e[f] for f in ('image_sha256','state_root','receipt_id','receipt_sha256','object_id')}
            verified[kind]=data
        decision=commercial.solve(verified['capacity'],verified['authority'],verified['commercial_schedule'],request)
        proof_status='RECORD_AND_REPLAY_VERIFIED'
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,subprocess.SubprocessError):
        decision={'status':'HOLD','reason':'PROOF_VERIFICATION_FAILED','assignment':None};pins={}
    result={'schema':'power-passport-commercial-v2.5','request':request,'decision':decision,'proof_status':proof_status,'pins':pins,'manifest_sha256':manifests}
    result['decision_digest']=p.fingerprint(result);return result

def main():
    parser=argparse.ArgumentParser(description=__doc__);subs=parser.add_subparsers(dest='cmd',required=True)
    for name in ('decide','judge'):
        q=subs.add_parser(name);q.add_argument('--request',required=True)
        if name=='judge':q.add_argument('--proposal',required=True)
    x=parser.parse_args()
    try:
        if x.request=='-':raise G.InputError('TRUSTED_REQUEST_MUST_BE_SEPARATE_FILE')
        r=reference(G.read_json(x.request))
        if x.cmd=='decide':print(json.dumps(r,indent=2,sort_keys=True));return 0 if r['proof_status']=='RECORD_AND_REPLAY_VERIFIED' else 3
        res=G.judge(G.read_json(x.proposal),r);print(json.dumps(res,sort_keys=True));return {'ACCEPT':0,'REJECT':2,'ABSTAIN':3}[res['verdict']]
    except (G.InputError,OSError,ValueError,TypeError,RecursionError):
        print(json.dumps({'verdict':'REJECT','reason':'INVALID_INPUT'}));return 2
if __name__=='__main__':raise SystemExit(main())
