---
name: passport-capacity-gamma-r1
description: Fictional Power Passport capacity decision evidence.
---
# passport-capacity-gamma-r1
Synthetic example, not real capacity, price, authorization or offer.
RECORD {"committed_mw":"0.8","confirmed":true,"facility_mw":"3","offer":"GAMMA","ready_from":"2027-01-01","ready_until":"2030-01-01","reserved_mw":"0.2","revision":1}
RULE Available IT MW = (facility MW minus committed MW minus reserved MW) divided by PUE. Require independent confirmation covering the full requested period. Never add non-concurrent availability or count gross, planned or already committed power as spare. Insufficient verified capacity is REJECT; missing confirmation is HOLD.
