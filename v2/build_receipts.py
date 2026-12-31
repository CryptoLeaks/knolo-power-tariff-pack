"""Build/mount three isolated skills-only images, export real Knolo receipts."""
import os, subprocess as sp, tempfile, pathlib, json, hashlib, re, select, time, shutil
ROOT=pathlib.Path(__file__).resolve().parent
runtime=pathlib.Path(os.environ.get("KNOLO_RUNTIME","/tmp/knolo-v2-runtime"))/'node_modules/@knolo'
def run(args,home):
    env={'PATH':os.environ['PATH'],'HOME':str(home),'XDG_CONFIG_HOME':str(home/'.config'),'XDG_CACHE_HOME':str(home/'.cache'),'NO_PROXY':'*','npm_config_offline':'true'}
    return sp.run([str(a) for a in args],env=env,text=True,capture_output=True,check=True,timeout=45).stdout
cli=['node',runtime/'cli/bin/knolo.mjs']; box=['node',runtime/'box/bin/knolo-box.mjs']; mcp=['node',runtime/'mcp/bin/knolo-mcp.mjs']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def query(home,config,queries):
    env={'PATH':os.environ['PATH'],'HOME':str(home),'XDG_CONFIG_HOME':str(home/'.config'),'XDG_CACHE_HOME':str(home/'.cache'),'NO_PROXY':'*'}
    proc=sp.Popen([str(x) for x in mcp+['--config',config]],env=env,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE,text=True,bufsize=1)
    def send(x):proc.stdin.write(json.dumps(x)+'\n');proc.stdin.flush()
    def rpc(i,method,params):
        send(dict(jsonrpc='2.0',id=i,method=method,params=params)); until=time.monotonic()+20
        while time.monotonic()<until:
            if not select.select([proc.stdout],[],[],max(0,until-time.monotonic()))[0]:break
            line=proc.stdout.readline()
            if not line:break
            result=json.loads(line)
            if result.get('id')==i:
                if 'error' in result:raise RuntimeError(result['error'])
                return result['result']
        raise RuntimeError('MCP timeout: '+method)
    try:
        rpc(1,'initialize',dict(protocolVersion='2025-11-25',capabilities={},clientInfo={'name':'power-passport-verifier','version':'2'}))
        send(dict(jsonrpc='2.0',method='notifications/initialized'))
        tool=next(x for x in rpc(2,'tools/list',{})['tools'] if x['name']=='knolo_search')
        key=next(k for k in ('query','q','text') if k in tool['inputSchema']['properties'])
        for i,(slug,q) in enumerate(queries,3):
            result=rpc(i,'tools/call',dict(name='knolo_search',arguments={key:q}))
            data=result.get('structuredContent') or json.loads(result['content'][0]['text'])
            receipts=data['receipts']; assert len(receipts)==1 and data['hits']
            yield slug,q,data,receipts[0]['receiptId']
    finally:
        proc.terminate()
        try:proc.wait(timeout=5)
        except sp.TimeoutExpired:proc.kill();proc.wait()
def main():
    manifest={}
    for lane in ('commercial','capacity','evidence'):
        out=ROOT/'artifacts'/lane;out.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='passport-') as td:
            base=pathlib.Path(td); pub=base/'publisher'; pub.mkdir(); rec=base/'receiver';rec.mkdir()
            shutil.copytree(ROOT/'packs'/lane/'skills',pub/'skills')
            (pub/'managed').mkdir()
            config=pub/'box.json'
            run(box+['init','--config',config,'--skills',pub/'skills','--managed-skills',pub/'managed','--agent','publisher'],pub)
            run(box+['build','--config',config],pub)
            image=out/'skills.v5';shutil.copyfile(pub/'.knolo/box/skills.v5',image)
            (out/'image-verify.json').write_text(run(cli+['verify',image],pub))
            pin=sha(image)
            receiver_image=rec/'skills.v5';shutil.copyfile(image,receiver_image)
            conf=rec/'mcp.json'
            run(cli+['mount','add','sha256:'+pin,'--path',receiver_image,'--policy',ROOT.parent/'policy.json','--config',conf,'--id',lane,'--agent','receiver','--audit-dir',rec/'audit'],rec)
            manifest[lane]={}
            queries=[(slug,f'passport-{lane}-{slug}') for slug in ('alpha-r1','alpha-r2','beta-r1','gamma-r1')]
            for slug,q,data,rid in query(rec,conf,queries):
                prefix=out/slug
                query_path=prefix.with_suffix('.query.json');query_path.write_text(json.dumps(data,indent=2)+'\n')
                bundle=prefix.with_suffix('.receipt.json')
                run(cli+['receipt','export',rid,'--config',conf,'--out',bundle],rec)
                verify=json.loads(run(cli+['receipt','verify',bundle,'--pack',image],rec))
                cite=json.loads(run(cli+['receipt','cite',bundle,'--pack',image],rec))
                prefix.with_suffix('.verify.json').write_text(json.dumps(verify,indent=2)+'\n')
                prefix.with_suffix('.cite.json').write_text(json.dumps(cite,indent=2)+'\n')
                record_hits=[x for x in data['hits'] if 'RECORD ' in x['excerpt'] and q in x['excerpt']]
                assert len(record_hits)==1,(q,data)
                hit=record_hits[0]
                record=json.loads(hit['excerpt'].split('RECORD ',1)[1].split('\n',1)[0])
                assert record==json.loads((ROOT/'cases.json').read_text())[slug][lane]
                assert verify['ok'] and verify['decision']=='allow'
                manifest[lane][slug]={'query':q,'image_sha256':pin,'state_root':verify['stateRoot'],'receipt_id':rid,'receipt_sha256':sha(bundle),'object_id':hit['objectId'],'record':record}
                print(lane,slug,rid,flush=True)
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
