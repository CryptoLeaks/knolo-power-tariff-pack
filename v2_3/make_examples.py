import json,copy
from pathlib import Path
import authority_gate as g
ROOT=Path(__file__).resolve().parent
def write(name,x):(ROOT/"examples"/name).write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
def job(id,options,mw="1"):
    return {"id":id,"from":"2027-01-01","until":"2027-02-01","it_mw":mw,"options":options}
cases={
"authority-hold":([job("first",["a-r1"])],"HOLD"),
"west-reroute":([job("first",["a-r1","c-r1"])],"REVIEW"),
"joint-rights-hold":([job("first",["a-r1","c-r1"]),job("second",["b-r1","c-r1"])],"HOLD"),
"west-overcapacity":([job("first",["c-r1"]),job("second",["c-r1"])],"REJECT")}
for name,(jobs,expected) in cases.items():
    request={"as_of":"2026-12-31","workloads":jobs};result=g.reference(request)
    assert result["proof_status"]=="RECORD_AND_REPLAY_VERIFIED" and result["decision"]["status"]==expected
    write(name+"-request.json",request);write(name+"-decision.json",result)
    if name=="authority-hold":
        bad=copy.deepcopy(result);bad["decision"]={"status":"REVIEW","reason":"FALSE_AUTHORITY","physical_status":"REVIEW","assignment":{"first":"a-r1"}}
        bad["decision_digest"]=g.gate.exact_digest(bad);write("false-authority-proposal.json",bad)
    print(name,expected)
