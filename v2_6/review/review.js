'use strict';
const D=window.PASSPORT_EVIDENCE, $=id=>document.getElementById(id);
const el=(tag,text,cl)=>{const e=document.createElement(tag); if(text!==undefined)e.textContent=text;if(cl)e.className=cl;return e};
const amount=x=>x===undefined||x===null?'Not established':'USD '+x;
const line=(parent,k,v)=>{let row=el('div',undefined,'line');row.append(el('b',k),el('span',String(v)));parent.append(row);};
const link=(parent,name,path)=>{const a=el('a',name);a.href=path;parent.append(a,document.createTextNode(' · '));};
function opts(select,items){for(const [key,label] of items){const o=el('option',label);o.value=key;select.append(o)}}
function showCase(){const c=D.cases.find(x=>x.id===$('case').value);const d=c.decision,verified=d.verified_price_and_rights,possible=d.conditional_priced_option;
 $('summary').textContent=c.summary;$('decision').textContent=d.status+' — '+d.reason.replaceAll('_',' ').toLowerCase();$('decision').className='status '+d.status;
 $('budget').textContent=amount(d.budget_usd);$('verified').textContent=amount(verified?.total_usd);$('conditional').textContent=amount(possible?.total_usd);
 $('assignment').textContent=d.assignment?'Verified assignment: '+Object.entries(d.assignment).map(([k,v])=>k+' → '+v).join('; '):'No verified within-budget assignment approved for review.';
 const fees=$('charges');fees.replaceChildren();for(const [title,record] of [['Verified-rights modeled allocation',verified],['Best priced possible allocation (may be conditional)',possible]]){
  const box=el('details');box.append(el('summary',title));if(!record){box.append(el('p','Not established'));fees.append(box);continue;}line(box,'Assignment',Object.entries(record.assignment).map(([k,v])=>k+' → '+v).join('; '));for(const [offer,ch] of Object.entries(record.charges_by_offer)){box.append(el('h3',offer));for(const [k,v] of Object.entries(ch))line(box,k.replaceAll('_',' '),v);}fees.append(box);}
 $('request').textContent=JSON.stringify(c.request,null,2);$('requestLink').href=c.request_path;$('decisionLink').href=c.decision_path;}
function showReceipt(){const x=D.receipts[$('receipt').value];const e=$('receiptData');e.replaceChildren();for(const [k,v] of Object.entries(x)){if(k.endsWith('_path'))continue;line(e,k.replaceAll('_',' '),v)}const links=el('p');link(links,'Receipt bundle',x.receipt_path);link(links,'Recorded CLI verify',x.verify_path);link(links,'Recorded CLI cite',x.cite_path);e.append(links)}
function showBad(){const x=D.adversarial.find(v=>v.id===$('negative').value),e=$('bad');e.replaceChildren();for(const k of ['title','claim_digest','reference_digest','first_decision_difference','recorded_verdict'])line(e,k.replaceAll('_',' '),x[k]);link(e,'Rehashed proposal JSON',x.path);e.append(el('p','The two hashes are both well formed; the claim still disagrees with the independent reference. This view does not recalculate sponsor proof.','muted'))}
opts($('case'),D.cases.map(x=>[x.id,x.title]));opts($('receipt'),Object.entries(D.receipts).map(([k,x])=>[k,k+' · '+x.receipt_id]));opts($('negative'),D.adversarial.map(x=>[x.id,x.title]));$('case').addEventListener('change',showCase);$('receipt').addEventListener('change',showReceipt);$('negative').addEventListener('change',showBad);
$('integrity').textContent=D.cases.length+' recorded cases · '+Object.keys(D.receipts).length+' receipt references · '+D.release_manifests.reduce((a,b)=>a+b.files_checked,0)+' checked source hashes in generated exhibit. Run local checks for verification.';showCase();showReceipt();showBad();
