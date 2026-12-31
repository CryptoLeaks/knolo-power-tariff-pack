import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import vm from "node:vm";
import path from "node:path";
import {fileURLToPath} from "node:url";
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),"..");
const html=readFileSync(path.join(root,"demo/index.html"),"utf8");
const expected=JSON.parse(readFileSync(path.join(root,"demo/scenarios.json"),"utf8"));
class El {constructor(tag="div"){this.tag=tag;this.children=[];this.textContent="";this.className="";this.attrs={};this.listeners={}}
 append(...items){this.children.push(...items)} replaceChildren(...items){this.children=[...items]}
 setAttribute(k,v){this.attrs[k]=v} addEventListener(k,fn){this.listeners[k]=fn}
}
const ids=Object.fromEntries(["nav","title","label","description","request","winner","cards"].map(k=>[k,new El()]));
const document={getElementById:k=>ids[k],createElement:tag=>new El(tag)};
const script=html.match(/<script>([\s\S]+)<\/script>/)[1];vm.runInNewContext(script,{document});
assert.equal(ids.nav.children.length,6);
for(let i=0;i<expected.length;i++){
 ids.nav.children[i].listeners.click();
 assert.equal(ids.title.textContent,expected[i].title);
 assert.equal(ids.cards.children.length,3);
 assert.equal(ids.nav.children[i].attrs["aria-pressed"],"true");
 for(let j=0;j<3;j++) assert.equal(ids.cards.children[j].children[0].children[1].textContent,expected[i].items[j].decision.status);
 const rank=expected[i].items.filter(x=>x.decision.status==="REVIEW"&&x.proof_status==="RECORD_AND_REPLAY_VERIFIED").sort((a,b)=>Number(a.decision.metrics.effective_usd)-Number(b.decision.metrics.effective_usd));
 assert.ok(ids.winner.textContent.includes(rank[0]?.slug.toUpperCase()||"No offer"));
}
assert.ok(html.includes("connect-src")===false&&html.includes("default-src 'none'"));
assert.ok(!/<script[^>]+src=|<link[^>]+href=/i.test(html));
console.log("6/6 interactive scenario transitions; 18/18 displayed status checks; rank exclusion and offline asset checks passed (Node DOM harness).");
