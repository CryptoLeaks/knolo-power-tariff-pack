"""Combine genuine capacity receipts with separate fictional tenure, power and operational rights."""
import argparse,copy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"v2_2"))
import portfolio as phys
import authority_proof as auth
from fractions import Fraction
p=phys.p
gate=phys.gate
BASE=phys.COMMON+("pool","from","until")
FIELDS={"land":("holder","tenure","occupancy"),"utility":("holder","assignment","firm_mw","interruptible_mw","planned_mw"),"control":("operator","control","permit")}
RIGHTS={"verified","pending","denied"}
def status(vals):
    if any(type(x) is not str or x not in RIGHTS for x in vals):raise phys.Hold("INVALID_RIGHT_STATUS")
    if "denied" in vals:return "REJECT"
    if "pending" in vals:return "HOLD"
    return "REVIEW"
def qualify(authority,physical,request):
    ledgers,stock,jobs=phys.parse(physical,request)
    asof=phys.day(request["as_of"])
    if type(authority) is not dict or set(authority)!={f"{pool}-{k}" for pool in ledgers for k in FIELDS}:raise phys.Hold("AUTHORITY_SCOPE_MISMATCH")
    pool_states={}; firm={}
    for pool in sorted(ledgers):
        found={}
        for k,fields in FIELDS.items():
            key=f"{pool}-{k}"; r=authority[key]
            phys.require(r,BASE+fields)
            phys.record_common(r,asof,k,key)
            if r["pool"]!=pool:raise phys.Hold("AUTHORITY_POOL_MISMATCH")
            a,z=phys.day(r["from"]),phys.day(r["until"])
            if a>=z:raise phys.Hold("INVALID_AUTHORITY_WINDOW")
            found[k]=(r,a,z)
        land,la,lz=found["land"]; utility,ua,uz=found["utility"]; control,ca,cz=found["control"]
        phys.ident(land["holder"]);phys.ident(utility["holder"]);phys.ident(control["operator"])
        firm[pool]=phys.quantity(utility["firm_mw"])
        phys.quantity(utility["interruptible_mw"]);phys.quantity(utility["planned_mw"])
        vals=[land["tenure"],land["occupancy"],utility["assignment"],control["control"],control["permit"]]
        state=status(vals)
        if state=="REVIEW" and utility["holder"]!=control["operator"]:state="HOLD"
        if state=="REVIEW" and land["holder"]!=control["operator"] and land["occupancy"]!="verified":state="HOLD"
        pool_states[pool]=(state,max(la,ua,ca),min(lz,uz,cz))
    return pool_states,firm,stock,jobs
def scenario(records,request,pool_states,firm,stock,jobs,allow_unknown):
    changed=copy.deepcopy(records); req=copy.deepcopy(request)
    # A verified legal firm entitlement caps the *gross* physical figure before subtracting commitments/reserve.
    for pool,(state,_,_) in pool_states.items():
        if state!="REVIEW":continue
        for interval in changed[pool]["intervals"]:
            gross=phys.quantity(interval["gross_mw"]); cap=min(gross,firm[pool])
            if cap<phys.quantity(interval["committed_mw"])+phys.quantity(interval["reserved_mw"]):
                # Known zero headroom, not an invalid physical record.
                interval.update(gross_mw="0",committed_mw="0",reserved_mw="0")
            else:interval["gross_mw"]=str(cap) if cap.denominator==1 else decimal_string(cap)
    for unit in req["workloads"]:
        a,z=phys.day(unit["from"]),phys.day(unit["until"]); opts=[]
        for oid in unit["options"]:
            pool=stock[oid][0]; state,ra,rz=pool_states[pool]
            if not ra<=a<z<=rz:
                state="HOLD" if state!="REJECT" else state
            if state=="REVIEW" or (allow_unknown and state=="HOLD"):opts.append(oid)
        if not opts:return {"status":"REJECT","reason":"NO_QUALIFIED_OFFER_OPTION","assignment":None}
        unit["options"]=opts
    return phys.solve(changed,req)
def decimal_string(f):
    n=f.numerator;d=f.denominator
    for places in range(7):
        if (n*10**places)%d==0:
            q=n*10**places//d
            if places==0:return str(q)
            s=str(q).zfill(places+1);return s[:-places]+"."+s[-places:]
    raise phys.Hold("NONTERMINATING_DECIMAL")
def solve(physical,authority,request):
    base=phys.solve(physical,request)
    if base["status"]=="HOLD":return {"status":"HOLD","reason":"PHYSICAL_EVIDENCE_INVALID","physical_status":"HOLD","assignment":None}
    try:
        pools,firm,stock,jobs=qualify(authority,physical,request)
        metadata={pool:{"authority":state,"documented_firm_mw":phys.fmt(firm[pool]),"window":[a.isoformat(),z.isoformat()]} for pool,(state,a,z) in sorted(pools.items())}
        if base["status"]=="REJECT":return {"status":"REJECT","reason":"PHYSICAL_ASSIGNMENT_IMPOSSIBLE","physical_status":"REJECT","assignment":None,"rights":metadata}
        verified=scenario(physical,request,pools,firm,stock,jobs,False)
        if verified["status"]=="REVIEW":
            return {"status":"REVIEW","reason":"FEASIBLE_WITHIN_VERIFIED_SYNTHETIC_RIGHTS","physical_status":base["status"],"assignment":verified["assignment"],"rights":metadata,"allocation":verified}
        possible=scenario(physical,request,pools,firm,stock,jobs,True)
        if possible["status"]=="REVIEW" or verified["status"]=="HOLD" or possible["status"]=="HOLD":
            return {"status":"HOLD","reason":"NO_VERIFIED_ASSIGNMENT_PENDING_RIGHTS","physical_status":base["status"],"assignment":None,"rights":metadata}
        return {"status":"REJECT","reason":"NO_FEASIBLE_ASSIGNMENT_WITH_KNOWN_RIGHTS","physical_status":base["status"],"assignment":None,"rights":metadata}
    except (phys.Hold,ValueError,KeyError,TypeError,ArithmeticError,StopIteration):
        return {"status":"HOLD","reason":"AUTHORITY_EVIDENCE_INVALID_OR_STALE","physical_status":base["status"],"assignment":None}
def reference(request):
    try:
        physical,pm=phys.proof.read_verified(); authority,am=auth.read_verified()
        decision=solve(physical,authority,request); proof_status="RECORD_AND_REPLAY_VERIFIED"
        def pins(m):return {k:{f:v[f] for f in ("image_sha256","state_root","receipt_id","receipt_sha256","object_id")} for k,v in m.items()}
        bound={"capacity":pins(pm),"authority":pins(am)}
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,auth.subprocess.SubprocessError):
        decision={"status":"HOLD","reason":"PROOF_VERIFICATION_FAILED","assignment":None};proof_status="FAILED";bound={}
    env={"schema":"power-passport-authority-v2.3","request":request,"decision":decision,"proof_status":proof_status,"pins":bound,"manifest_sha256":{"capacity":p.digest(ROOT.parent/"v2_2"/"manifest.json"),"authority":p.digest(ROOT/"manifest.json")}}
    env["decision_digest"]=p.fingerprint(env);return env
def main():
    parser=argparse.ArgumentParser(description=__doc__); subs=parser.add_subparsers(dest="cmd",required=True)
    for name in ("decide","judge"):
        q=subs.add_parser(name);q.add_argument("--request",required=True)
        if name=="judge":q.add_argument("--proposal",required=True)
    x=parser.parse_args()
    try:
        if x.request=="-":raise gate.InputError("TRUSTED_REQUEST_MUST_BE_SEPARATE_FILE")
        request=gate.read_json(x.request); r=reference(request)
        if x.cmd=="decide":print(json.dumps(r,indent=2,sort_keys=True));return 0 if r["proof_status"]=="RECORD_AND_REPLAY_VERIFIED" else 3
        result=gate.judge(gate.read_json(x.proposal),r);print(json.dumps(result,sort_keys=True));return 0 if result["verdict"]=="ACCEPT" else 3 if result["verdict"]=="ABSTAIN" else 2
    except (gate.InputError,OSError,ValueError):print(json.dumps({"verdict":"REJECT","reason":"INVALID_INPUT"}));return 2
if __name__=="__main__":raise SystemExit(main())
