---
name: power-tariff
description: Compare industrial power tariffs with explicit meter boundaries and availability assumptions.
---
# Industrial power tariff comparison
For contracted IT capacity P MW, overhead multiplier m >=1, hours H, availability a and load fraction u during available hours, delivered IT kWh=P*1000*H*a*u; facility kWh=IT kWh*m. Facility meter limit L implies IT capacity <=L/m. Monthly cost=facility kWh*utility rate+fixed monthly rent+monthly demand charges. Effective IT tariff=monthly cost/IT kWh, undefined if IT energy zero. Keep fixed obligations through downtime unless contract says otherwise. Distinguish availability and utilization; no double counting. Synthetic case: P=1,H=720,a=.95,u=.8,m=1.1,rate=.04 USD/kWh,rent=8000,demand=0 gives 547200 IT kWh,601920 facility kWh,32076.80 USD, effective ~.05862 USD/kWh. Not market data. Require dated source, currency, meter boundary, demand method, outage treatment, minimum take-or-pay, tax, maintenance, financing and CAPEX separately. A receipt proves retrieval integrity, not commercial truth.
