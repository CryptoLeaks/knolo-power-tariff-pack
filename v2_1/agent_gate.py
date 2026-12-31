"""Strict local Power Passport agent decision gate. V2 images and receipts are unchanged.

The caller supplies the trusted request and expected offer separately from the
untrusted claim. This tool never executes candidate code or accepts paths from it.
"""
from __future__ import annotations
import argparse, hashlib, json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"v2"))
import passport as p
MAX_BYTES=128*1024
MAX_DEPTH=24
class InputError(ValueError): pass
def no_dupes(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise InputError("DUPLICATE_JSON_KEY")
        result[key]=value
    return result
def reject_constant(_): raise InputError("NON_JSON_NUMBER")
def reject_float(_): raise InputError("FLOAT_NOT_ALLOWED_USE_DECIMAL_STRING")
def parse_integer(raw):
    if len(raw)>20: raise InputError("INTEGER_TOO_LARGE")
    return int(raw)
def check_tree(x,depth=0):
    if depth>MAX_DEPTH:raise InputError("JSON_TOO_DEEP")
    if type(x) is dict:
        for k,v in x.items():
            if len(k)>200: raise InputError("KEY_TOO_LONG")
            check_tree(v,depth+1)
    elif type(x) is list:
        for v in x:check_tree(v,depth+1)
    elif type(x) is str:
        if len(x)>8192: raise InputError("STRING_TOO_LONG")
        try:x.encode("utf-8",errors="strict")
        except UnicodeEncodeError:raise InputError("INVALID_UNICODE")
    elif x is None or type(x) in (int,bool):pass
    else:raise InputError("INVALID_JSON_TYPE")
def read_json(path):
    try:
        if path=="-":data=sys.stdin.buffer.read(MAX_BYTES+1)
        else:
            with open(path,"rb") as f:data=f.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES:raise InputError("INPUT_TOO_LARGE")
        value=json.loads(data.decode("utf-8",errors="strict"),object_pairs_hook=no_dupes,parse_float=reject_float,parse_int=parse_integer,parse_constant=reject_constant)
        check_tree(value)
        if type(value) is not dict:raise InputError("OBJECT_REQUIRED")
        return value
    except (UnicodeDecodeError,json.JSONDecodeError,RecursionError) as exc:raise InputError("INVALID_JSON") from exc
def require_request(x):
    if type(x) is not dict or set(x)!=set(p.default_request):raise InputError("REQUEST_FIELDS_MISMATCH")
    for name in ("as_of","service_from","service_until"):
        if type(x[name]) is not str:raise InputError("REQUEST_DATE_TYPE")
        try:p.dateval(x[name])
        except ValueError as exc:raise InputError("INVALID_REQUEST_DATE") from exc
    for name,minv,maxv in (("it_mw",0,"100000"),("availability",0,1),("utilization",0,1),("max_effective_usd",0,100)):
        if type(x[name]) is not str:raise InputError("DECIMAL_STRING_REQUIRED")
        try:p.dec(x[name],minv,maxv)
        except ValueError as exc:raise InputError("REQUEST_DECIMAL_INVALID") from exc
    for name,lo,hi in (("hours",1,744),("horizon_months",1,120)):
        try:p.integer(x[name],lo,hi)
        except ValueError as exc:raise InputError("REQUEST_INTEGER_INVALID") from exc
    return x
def exact_digest(claim):
    return p.fingerprint({k:v for k,v in claim.items() if k!="decision_digest"})
def difference(a,b,path=""):
    """A bounded, type-sensitive first differing path, without returning claimant content."""
    if type(a) is not type(b):return path or "$"
    if type(a) is dict:
        if set(a)!=set(b):return (path or "$")+"/fields"
        for k in sorted(a):
            if p.canonical(a[k])!=p.canonical(b[k]):
                return difference(a[k],b[k],path+"/"+k)
    elif type(a) is list:
        if len(a)!=len(b):return path+"/length"
        for i,(x,y) in enumerate(zip(a,b)):
            if p.canonical(x)!=p.canonical(y):return difference(x,y,path+"/"+str(i))
    elif a!=b:return path or "$"
    return None
def judge(proposal, reference):
    """Strict claim verification against independently replayed trusted reference.
    ACCEPT means equivalent decision, never authority to buy or true supplier evidence.
    """
    if type(proposal) is not dict:return {"verdict":"REJECT","reason":"OBJECT_REQUIRED"}
    try:check_tree(proposal)
    except InputError as exc:return {"verdict":"REJECT","reason":str(exc)}
    if set(proposal)!=set(reference):return {"verdict":"REJECT","reason":"ENVELOPE_FIELDS_MISMATCH"}
    # Do not accept an identical HOLD caused by a failed proof check as evidence verified.
    if reference.get("proof_status")!="RECORD_AND_REPLAY_VERIFIED":
        return {"verdict":"ABSTAIN","reason":"INDEPENDENT_PROOF_FAILED"}
    dg=proposal.get("decision_digest")
    if type(dg) is not str or not re.fullmatch(r"[0-9a-f]{64}",dg):
        return {"verdict":"REJECT","reason":"DIGEST_FORMAT"}
    try:
        if exact_digest(proposal)!=dg:return {"verdict":"REJECT","reason":"CLAIM_DIGEST_MISMATCH"}
        # Cryptographic equality of canonical bytes is type-sensitive; dict equality is not.
        if p.canonical(proposal)!=p.canonical(reference):
            return {"verdict":"REJECT","reason":"INDEPENDENT_DECISION_MISMATCH","first_difference":difference(proposal,reference)}
    except (ValueError,TypeError,UnicodeEncodeError,RecursionError):
        return {"verdict":"REJECT","reason":"INVALID_CLAIM"}
    return {"verdict":"ACCEPT","reason":"EXACT_INDEPENDENT_REPLAY_MATCH","business_status":reference["decision"]["status"],"decision_digest":dg}
def trusted_reference(offer,request):
    if offer not in p.load_manifest()["evidence"]:raise InputError("UNKNOWN_OFFER")
    return p.review(offer,require_request(request))
def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    for name in ("decide","judge"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--offer",required=True,help="trusted offer slug")
        cmd.add_argument("--request",required=True,help="trusted request JSON file")
        if name=="judge":cmd.add_argument("--proposal",required=True,help="untrusted claim JSON file or - for stdin")
    args=parser.parse_args(argv)
    try:
        if args.request=="-": raise InputError("TRUSTED_REQUEST_MUST_BE_SEPARATE_FILE")
        request=require_request(read_json(args.request))
        ref=trusted_reference(args.offer,request)
        if args.cmd=="decide":
            print(json.dumps(ref,indent=2,sort_keys=True))
            return 0 if ref["proof_status"]=="RECORD_AND_REPLAY_VERIFIED" else 3
        claim=read_json(args.proposal)
        result=judge(claim,ref)
        print(json.dumps(result,sort_keys=True))
        return {"ACCEPT":0,"REJECT":2,"ABSTAIN":3}[result["verdict"]]
    except InputError as exc:
        print(json.dumps({"verdict":"REJECT","reason":str(exc)},sort_keys=True));return 2
    except (OSError,ValueError,KeyError,TypeError,RecursionError):
        print(json.dumps({"verdict":"ABSTAIN","reason":"INPUT_OR_RUNTIME_UNAVAILABLE"},sort_keys=True));return 3
if __name__=="__main__":sys.exit(main())
