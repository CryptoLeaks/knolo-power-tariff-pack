"""Fictional rights evidence for the same two facility pools, not actual offers."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
COMMON={"revision":1,"issued":"2026-12-30","expires":"2027-01-08","confirmed":True,"from":"2027-01-01","until":"2027-02-01"}
RECORDS={}
def add(pool,kind,**facts):
    slug=f"{pool}-{kind}"
    RECORDS[slug]={"id":slug,"kind":kind,"pool":pool,**COMMON,**facts}
add("east","land",holder="east-host",tenure="verified",occupancy="verified")
add("east","utility",holder="east-host",assignment="verified",firm_mw="2.4",interruptible_mw="0.1",planned_mw="5")
add("east","control",operator="east-host",control="denied",permit="verified",until="2027-01-10")
add("west","land",holder="west-host",tenure="verified",occupancy="verified")
add("west","utility",holder="west-host",assignment="verified",firm_mw="1.0",interruptible_mw="0.1",planned_mw="7",until="2027-01-10")
add("west","control",operator="west-host",control="verified",permit="verified")
def write():
    for slug,record in RECORDS.items():
        key=f"passport-temporal-rights-{slug}"
        d=ROOT/"pack"/"skills"/slug; d.mkdir(parents=True,exist_ok=True)
        (d/"SKILL.md").write_text(f"---\nname: {key}\ndescription: Fictional time-scoped authority evidence.\n---\n# {key}\nRECORD {json.dumps(record,sort_keys=True,separators=(',',':'))}\nSynthetic demonstration; rights status is not independent proof of real-world ownership.\n")
    (ROOT/"records.json").write_text(json.dumps(RECORDS,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":write()
