"""Separate fictional portfolio price schedule, bound to exact capacity offers."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
COMMON={'revision':1,'issued':'2026-12-30','expires':'2027-01-08','confirmed':True,'from':'2027-01-01','until':'2027-02-01','currency':'USD','kind':'price'}
RECORDS={}
def add(oid,pool,pue,meter,rate,setup,daily):
    k=oid+'-price'
    RECORDS[k]={'id':k,'offer':oid,'offer_revision':1,'pool':pool,'pue':pue,'meter':meter,'rate_usd_per_kwh':rate,'activation_usd':setup,'active_day_usd':daily,**COMMON}
add('a-r1','east','1.10','facility','0.04','8000','0')
add('b-r1','east','1.10','it','0.045','0','0')
add('c-r1','west','1.15','it','0.055','1000','500')
def write():
    for slug,record in RECORDS.items():
        key=f'passport-commercial-schedule-{slug}';d=ROOT/'pack'/'skills'/slug;d.mkdir(parents=True,exist_ok=True)
        (d/'SKILL.md').write_text(f'---\nname: {key}\ndescription: Fictional full-load offer pricing schedule.\n---\n# {key}\nRECORD {json.dumps(record,sort_keys=True,separators=(",",":"))}\nSynthetic contract scope: charge activation once per used offer, daily charge once for each active calendar day, full-load metered energy. No tax, currency conversion, or purchasing authority.\n')
    (ROOT/'records.json').write_text(json.dumps(RECORDS,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':write()
