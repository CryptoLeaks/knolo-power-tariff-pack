"""Build, query and verify two original synthetic energy evidence records over real MCP."""
from pathlib import Path
import sys,json,tempfile,shutil,subprocess,re,argparse
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'v2'))
import build_receipts as b
from range_guard import check_receipt,ScopeError
CASES={'short':{'id':'synthetic-complete','currency':'USD','note':'طاقة صناعية 北京电力','rate':'0.040','permission':False},'long':{'id':'synthetic-truncated','currency':'USD','note':'مرحبا بطاقة صناعية 北京电力 ' * 45,'rate':'0.040','permission':False}}

def build(out):
 out.mkdir(parents=True,exist_ok=True); results=[]
 for slug,record in CASES.items():
  q='passport-utf8-bounds-'+slug
  with tempfile.TemporaryDirectory(prefix='utf8-scope-') as tmp:
   base=Path(tmp);pub=base/'pub';rec=base/'rec';pub.mkdir();rec.mkdir();sd=pub/'skills'/'synthetic';sd.mkdir(parents=True);(pub/'managed').mkdir()
   source=f'---\nname: {q}\ndescription: Synthetic industrial evidence range.\n---\n# {q}\nRECORD '+json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n'
   (sd/'SKILL.md').write_text(source,encoding='utf-8');(out/f'{slug}.source.md').write_text(source,encoding='utf-8')
   config=pub/'box.json';b.run(b.box+['init','--config',config,'--skills',pub/'skills','--managed-skills',pub/'managed','--agent','publisher'],pub);b.run(b.box+['build','--config',config],pub)
   img=rec/'skills.v5';shutil.copyfile(pub/'.knolo/box/skills.v5',img);pin=b.sha(img);cfg=rec/'mcp.json';b.run(b.cli+['mount','add','sha256:'+pin,'--path',img,'--policy',ROOT.parent/'policy.json','--config',cfg,'--id','utf8-scope','--agent','receiver','--audit-dir',rec/'audit'],rec)
   for _,_,data,rid in b.query(rec,cfg,[(slug,q)]):
    f=rec/'bundle.json';b.run(b.cli+['receipt','export',rid,'--config',cfg,'--out',f],rec);v=json.loads(b.run(b.cli+['receipt','verify',f,'--pack',img],rec));cited=json.loads(b.run(b.cli+['receipt','cite',f,'--pack',img],rec));assert v['ok'] is True and v['integrity']=='record-and-replay'
    matches=[]
    for hit in data['hits']:
     c=json.loads(subprocess.run(['node',str(ROOT.parent/'v2/read_chunk.mjs'),str(img),hit['objectId']],capture_output=True,text=True,check=True,timeout=15).stdout);t=c['text'];m=re.search(r'^RECORD (\{[^\n]+\})$',t,re.M)
     if m and json.loads(m.group(1))==record:matches.append((hit,t,m))
    assert len(matches)==1
    hit,t,m=matches[0];a,z=len(t[:m.start()].encode()),len(t[:m.end()].encode());old=hit['start']<=m.start() and hit['end']>=m.end() and q in t
    e={'image_sha256':pin,'state_root':v['stateRoot'],'receipt_id':rid,'receipt_sha256':b.sha(f),'object_id':hit['objectId'],'query':q,'record':record}
    try:check_receipt(img,f,e,'utf8-scope');strict='PASS'
    except ScopeError as exc:strict=str(exc)
    assert old and strict==('PASS' if slug=='short' else 'RECORD_OUTSIDE_CITED_BYTES'),(slug,strict)
    for name,obj in [('query',data),('verify',v),('cite',cited),('manifest',e)]: (out/f'{slug}.{name}.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    shutil.copyfile(img,out/f'{slug}.v5');shutil.copyfile(f,out/f'{slug}.receipt.json')
    results.append({'case':slug,'image_sha256':pin,'receipt_sha256':e['receipt_sha256'],'receipt_id':rid,'object_id':hit['objectId'],'actual_replay':True,'receipt_byte_range':[hit['start'],hit['end']],'record_character_range':[m.start(),m.end()],'record_byte_range':[a,z],'old_check_passed':old,'strict':strict})
 (out/'report.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n');return results
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args();print(json.dumps(build(args.out),indent=2))
