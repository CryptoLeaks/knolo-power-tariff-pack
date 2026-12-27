import subprocess,json,os,re,select,time,pathlib
base=pathlib.Path('/work/receiver')
p=subprocess.Popen(['/usr/bin/node','/work/node_modules/@knolo/mcp/bin/knolo-mcp.mjs','--config',str(base/'knolo-mcp.json')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,bufsize=1)
def send(obj):
    p.stdin.write(json.dumps(obj)+'\n');p.stdin.flush()
def rpc(i,method,params):
    send({'jsonrpc':'2.0','id':i,'method':method,'params':params})
    until=time.monotonic()+20
    while time.monotonic()<until:
        if not select.select([p.stdout],[],[],max(0,until-time.monotonic()))[0]: break
        line=p.stdout.readline()
        if not line: break
        result=json.loads(line)
        if result.get('id')==i:
            if 'error' in result: raise RuntimeError(str(result['error'])[:500])
            return result['result']
    raise RuntimeError('MCP response timed out')
try:
    init=rpc(1,'initialize',{'protocolVersion':'2025-11-25','capabilities':{},'clientInfo':{'name':'horse-lab-local-test','version':'1'}})
    print('MCP_VERSION',init.get('protocolVersion'),flush=True)
    send({'jsonrpc':'2.0','method':'notifications/initialized'})
    tools=rpc(2,'tools/list',{})['tools']
    tool=next(t for t in tools if t['name']=='knolo_search')
    schema=tool['inputSchema']; print('SEARCH_SCHEMA',json.dumps(schema),flush=True)
    props=schema.get('properties',{}); key=next((k for k in ('query','q','text') if k in props),None)
    assert key and set(schema.get('required',[])) <= {key}
    result=rpc(3,'tools/call',{'name':'knolo_search','arguments':{key:'industrial power tariff'}})
    assert not result.get('isError'),str(result)[:500]
    raw=json.dumps(result)
    (base/'query-result.json').write_text(raw)
    ids=re.findall(r'qr_[0-9a-f]{12,64}',raw)
    assert ids, 'no actual receipt id in response'
    rid=ids[0]; assert (base/'audit'/f'{rid}.json').is_file()
    print('MCP_QUERY_RECEIPT',rid,flush=True)
    print('RESULT_SNIPPET',raw[:1000],flush=True)
    (base/'receipt-id.txt').write_text(rid)
finally:
    p.terminate()
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:p.kill();p.wait()
