"""Generate original, fictional evidence in three independent pack roots."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
# Every field is synthetic and intentionally limited to a defined decision envelope.
cases={
 "alpha-r1": {
 "commercial":{"offer":"ALPHA","revision":1,"rate":"0.038","meter":"facility","pue":"1.12","rent":"9000","capex":"0","capex_months":36,"other_monthly":"0","currency":"USD","horizon_months":36},
 "capacity":{"offer":"ALPHA","revision":1,"facility_mw":"2","committed_mw":"0.4","reserved_mw":"0.2","confirmed":False,"ready_from":"2027-01-01","ready_until":"2030-01-01"},
 "evidence":{"offer":"ALPHA","revision":1,"issuer":"Fictional Alpha","issued":"2026-12-20","expires":"2027-01-07","permission":True,"independent_capacity":False}
 },
 "alpha-r2": {
 "commercial":{"offer":"ALPHA","revision":2,"rate":"0.038","meter":"facility","pue":"1.12","rent":"9000","capex":"0","capex_months":36,"other_monthly":"0","currency":"USD","horizon_months":36},
 "capacity":{"offer":"ALPHA","revision":2,"facility_mw":"2","committed_mw":"0.4","reserved_mw":"0.2","confirmed":True,"ready_from":"2027-01-01","ready_until":"2030-01-01"},
 "evidence":{"offer":"ALPHA","revision":2,"issuer":"Fictional Alpha","issued":"2026-12-28","expires":"2027-01-07","permission":True,"independent_capacity":True}
 },
 "beta-r1": {
 "commercial":{"offer":"BETA","revision":1,"rate":"0.052","meter":"it","pue":"1.10","rent":"1500","capex":"0","capex_months":36,"other_monthly":"0","currency":"USD","horizon_months":36},
 "capacity":{"offer":"BETA","revision":1,"facility_mw":"2","committed_mw":"0.5","reserved_mw":"0.2","confirmed":True,"ready_from":"2027-01-01","ready_until":"2030-01-01"},
 "evidence":{"offer":"BETA","revision":1,"issuer":"Fictional Beta","issued":"2026-12-20","expires":"2027-01-07","permission":True,"independent_capacity":True}
 }}
cases["gamma-r1"]={
 "commercial":{"offer":"GAMMA","revision":1,"rate":"0.030","meter":"facility","pue":"1.20","rent":"8000","capex":"350000","capex_months":36,"other_monthly":"400","currency":"USD","horizon_months":36},
 "capacity":{"offer":"GAMMA","revision":1,"facility_mw":"3","committed_mw":"0.8","reserved_mw":"0.2","confirmed":True,"ready_from":"2027-01-01","ready_until":"2030-01-01"},
 "evidence":{"offer":"GAMMA","revision":1,"issuer":"Fictional Gamma","issued":"2026-12-20","expires":"2027-01-07","permission":True,"independent_capacity":True}
}
rules={
"commercial":"Normalize USD/kWh against delivered IT energy. Multiply IT energy by PUE only when billed at facility meter. Add rent, monthly fixed fees, and straight-line CAPEX over the specified commercial horizon. Do not call this discounted cash flow. Zero output is a HOLD; currency mismatch or unknown meter is a HOLD; never silently assume omitted fees are zero.",
"capacity":"Available IT MW = (facility MW minus committed MW minus reserved MW) divided by PUE. Require independent confirmation covering the full requested period. Never add non-concurrent availability or count gross, planned or already committed power as spare. Insufficient verified capacity is REJECT; missing confirmation is HOLD.",
"evidence":"Require offer and immutable revision binding for all records. Verify package pins, query, returned object and content; then independently recompute the business decision. Missing, future, expired, conflicting, unauthorized, or superseded evidence yields HOLD. A genuine Knolo receipt authenticates retrieval, not external supplier truth."
}
for lane,rule in rules.items():
    skillroot=ROOT/'packs'/lane/'skills'
    for slug,case in cases.items():
        d=skillroot/slug
        d.mkdir(parents=True,exist_ok=True)
        key=f"passport-{lane}-{slug}"
        record=json.dumps(case[lane],sort_keys=True,separators=(',',':'))
        (d/'SKILL.md').write_text(f"---\nname: {key}\ndescription: Fictional Power Passport {lane} decision evidence.\n---\n# {key}\nSynthetic example, not real capacity, price, authorization or offer.\nRECORD {record}\nRULE {rule}\n")
(ROOT/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')
