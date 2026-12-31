---
name: passport-commercial-alpha-r1
description: Fictional Power Passport commercial decision evidence.
---
# passport-commercial-alpha-r1
Synthetic example, not real capacity, price, authorization or offer.
RECORD {"capex":"0","capex_months":36,"currency":"USD","horizon_months":36,"meter":"facility","offer":"ALPHA","other_monthly":"0","pue":"1.12","rate":"0.038","rent":"9000","revision":1}
RULE Normalize USD/kWh against delivered IT energy. Multiply IT energy by PUE only when billed at facility meter. Add rent, monthly fixed fees, and straight-line CAPEX over the specified commercial horizon. Do not call this discounted cash flow. Zero output is a HOLD; currency mismatch or unknown meter is a HOLD; never silently assume omitted fees are zero.
