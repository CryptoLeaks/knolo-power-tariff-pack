"""Entirely fictional January facility registry. Not actual infrastructure."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
common={"issued":"2026-12-30","expires":"2027-01-08","confirmed":True}
base={"ready_from":"2027-01-01","ready_until":"2027-02-01"}
RECORDS={
 "registry":{"kind":"registry","id":"portfolio-jan-r1","revision":1,**common,**base,
             "pools":["east","west"],"offers":["a-r1","b-r1","c-r1"]},
 "east":{"kind":"pool","id":"east","revision":1,**common,
         "intervals":[{"from":"2027-01-01","until":"2027-01-16","gross_mw":"2.5","committed_mw":"0.5","reserved_mw":"0.2"},
                      {"from":"2027-01-16","until":"2027-02-01","gross_mw":"2.4","committed_mw":"0.5","reserved_mw":"0.2"}]},
 "west":{"kind":"pool","id":"west","revision":1,**common,
         "intervals":[{"from":"2027-01-01","until":"2027-02-01","gross_mw":"2.0","committed_mw":"0.3","reserved_mw":"0.2"}]},
 "a-r1":{"kind":"offer","id":"a-r1","revision":1,"pool":"east","pue":"1.10","max_it_mw":"1.5","effective_usd_per_it_kwh":"0.04",**common,**base},
 "b-r1":{"kind":"offer","id":"b-r1","revision":1,"pool":"east","pue":"1.10","max_it_mw":"1.5","effective_usd_per_it_kwh":"0.045",**common,**base},
 "c-r1":{"kind":"offer","id":"c-r1","revision":1,"pool":"west","pue":"1.15","max_it_mw":"1.2","effective_usd_per_it_kwh":"0.055",**common,**base},
}
def write():
    for slug,record in RECORDS.items():
        key=f"passport-portfolio-{slug}"
        d=ROOT/'pack'/'skills'/slug; d.mkdir(parents=True,exist_ok=True)
        (d/'SKILL.md').write_text(f"---\nname: {key}\ndescription: Fictional portfolio decision evidence.\n---\n# {key}\nRECORD {json.dumps(record,sort_keys=True,separators=(',',':'))}\nSynthetic demonstration only. All intervals are half-open UTC calendar dates. Pool facility power is shared between offers.\n")
    (ROOT/'records.json').write_text(json.dumps(RECORDS,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':write()
