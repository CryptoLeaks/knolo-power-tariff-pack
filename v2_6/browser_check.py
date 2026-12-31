"""Optional visual/interaction regression using an existing Playwright + Chromium install."""
from pathlib import Path
import json,sys,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;URL=(ROOT/'review/index.html').as_uri();d=json.loads((ROOT/'review/evidence.json').read_text())
report={'scope':'Actual headless Chromium local file; no external network or live MCP execution','cases':[],'receipts':[],'negative':[],'layouts':[]}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or p.chromium.executable_path,headless=True,chromium_sandbox=True)
 report['browser_version']=b.version
 for width,height in [(1280,900),(375,812)]:
  ctx=b.new_context(viewport={'width':width,'height':height},offline=True);pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto(URL);assert '215 checked source hashes' in pg.locator('#integrity').inner_text()
  for c in d['cases']:
   pg.locator('#case').select_option(c['id']);v=c['decision']; assert pg.locator('#decision').inner_text().startswith(v['status']);assert pg.locator('#budget').inner_text()=='USD '+v['budget_usd'];
   for key,element in [('verified_price_and_rights','#verified'),('conditional_priced_option','#conditional')]:
    expected='USD '+v[key]['total_usd'] if v[key] else 'Not established';assert pg.locator(element).inner_text()==expected
   assert pg.locator('#request').inner_text()==json.dumps(c['request'],indent=2,ensure_ascii=False)
   assert (ROOT/'review'/c['decision_path']).resolve().is_file()
   if c['id']=='shared-daily-fee':pg.locator('#charges details').first.locator('summary').click();assert 'active days' in pg.locator('#charges details').first.inner_text() and '\n15' in pg.locator('#charges details').first.inner_text()
   report['cases'].append({'width':width,'case':c['id'],'status':v['status']})
  for key,row in d['receipts'].items():
   pg.locator('#receipt').select_option(key);t=pg.locator('#receiptData').inner_text();assert row['receipt_id'] in t and row['image_sha256'] in t and row['state_root'] in t;assert pg.locator('#receiptData a').count()==3
   report['receipts'].append({'width':width,'key':key})
  for x in d['adversarial']:
   pg.locator('#negative').select_option(x['id']);t=pg.locator('#bad').inner_text();assert x['first_decision_difference'] in t and 'REJECT' in t and x['claim_digest'] in t;report['negative'].append({'width':width,'id':x['id']})
  pg.locator('#case').focus();pg.keyboard.press('Home');pg.keyboard.press('ArrowDown');assert pg.locator('#case').input_value()==d['cases'][1]['id'];assert pg.locator('#decision').inner_text().startswith('REVIEW')
  assert pg.evaluate('document.documentElement.scrollWidth <= window.innerWidth');assert not errors,errors
  pg.screenshot(path=str(ROOT/f'review-{width}.png'),full_page=True);report['layouts'].append({'width':width,'keyboard_select':True,'no_overflow':True,'page_errors':errors});ctx.close()
 b.close()
print(json.dumps(report,indent=2,sort_keys=True))
