"""Power Passport: deterministic review of synthetic, receipt-bound offers.
No external trust, real supplier availability, or purchasing authority is implied.
"""
from pathlib import Path
from decimal import Decimal, InvalidOperation, localcontext
from datetime import date
import hashlib,json,subprocess,os,re,sys
ROOT=Path(__file__).resolve().parent
LANES=('commercial','capacity','evidence')
RUNTIME=Path(os.environ.get('KNOLO_RUNTIME','/tmp/knolo-v2-runtime'))
CLI=RUNTIME/'node_modules/@knolo/cli/bin/knolo.mjs'
default_request={'as_of':'2026-12-31','service_from':'2027-01-01','service_until':'2030-01-01','it_mw':'1','hours':720,'availability':'0.95','utilization':'0.8','max_effective_usd':'0.06','horizon_months':36}
class Hold(ValueError):pass
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def fingerprint(x):return hashlib.sha256(canonical(x)).hexdigest()
def cli_json(cmd):
    p=subprocess.run(['node',str(CLI),*map(str,cmd)],capture_output=True,text=True,timeout=15,check=True)
    return json.loads(p.stdout)
def load_manifest():return json.loads((ROOT/'manifest.json').read_text())
def verified_record(lane,slug,manifest=None,override=None):
    """Verify the genuine receipt, then independently read its cited chunk from the pinned image.
    Override exists for adversarial test cases; it is never trusted as a proof of identity.
    """
    manifest=manifest or load_manifest(); expected=manifest[lane][slug]
    d=ROOT/'artifacts'/lane; image=d/'skills.v5'; receipt=Path(override) if override else d/f'{slug}.receipt.json'
    if digest(image)!=expected['image_sha256']:raise Hold('IMAGE_PIN_MISMATCH')
    bundle=json.loads(receipt.read_text()); output=cli_json(['receipt','verify',receipt,'--pack',image]); cited=cli_json(['receipt','cite',receipt,'--pack',image])
    if not output.get('ok') or output.get('decision')!='allow' or output.get('principal')!='box:reader' or output.get('integrity')!='record-and-replay':raise Hold('NOT_REPLAY_VERIFIED')
    r=bundle['receipt']
    # An actually verified receipt for a different query, revision or pack is still wrong.
    if r['query']!=expected['query'] or r['imageId']!=lane or output['receiptId']!=expected['receipt_id']:raise Hold('RECEIPT_SCOPE_MISMATCH')
    if digest(receipt)!=expected['receipt_sha256'] or output['byteSha256']!=expected['image_sha256'] or output['stateRoot']!=expected['state_root']:raise Hold('RECEIPT_PIN_MISMATCH')
    if cited['bundleSha256']!='sha256-'+digest(receipt):raise Hold('CITE_MISMATCH')
    spans=[x for x in r['returned'] if x['objectId']==expected['object_id']]
    if len(spans)!=1:raise Hold('MISSING_CITED_CHUNK')
    p=subprocess.run(['node',str(ROOT/'read_chunk.mjs'),str(image),expected['object_id']],capture_output=True,text=True,timeout=15,check=True)
    chunk=json.loads(p.stdout); text=chunk['text']
    if chunk['stateRoot']!=expected['state_root'] or chunk['objectId']!=expected['object_id']:raise Hold('CHUNK_SCOPE_MISMATCH')
    match=re.search(r'^RECORD (\{[^\n]+\})$',text,re.M)
    span=spans[0]
    if not match or span['start']>match.start() or span['end']<match.end() or expected['query'] not in text:raise Hold('RECORD_OUTSIDE_CITATION')
    record=json.loads(match.group(1))
    if record!=expected['record']:raise Hold('RECORD_REPLAY_MISMATCH')
    return record
def dec(v,minval=0,maxval='1000000000000'):
    if isinstance(v,(bool,float)) or not isinstance(v,(str,int)):raise Hold('INVALID_DECIMAL_TYPE')
    try:
        if len(str(v))>32 or not re.fullmatch(r'-?\d+(?:\.\d{1,12})?',str(v)):raise Hold('INVALID_DECIMAL')
        d=Decimal(v)
        if not d.is_finite() or d<Decimal(minval) or d>Decimal(maxval):raise Hold('DECIMAL_OUT_OF_RANGE')
        return d
    except InvalidOperation:raise Hold('INVALID_DECIMAL')
def integer(v,lo,hi):
    if type(v) is not int or not lo<=v<=hi:raise Hold('INVALID_INTEGER')
    return v
def dateval(v):
    if not isinstance(v,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',v):raise Hold('INVALID_DATE')
    return date.fromisoformat(v)
def flag(v):
    if type(v) is not bool:raise Hold('INVALID_FLAG')
    return v
def evaluate(records,request,expected_identity=None,latest_revision=None):
    """Independent arithmetic and hard gates; never accepts a model's conclusion."""
    result={'status':'HOLD','reasons':[],'metrics':None}
    try:
        c,p,e=(records[x] for x in LANES)
        ids={(r['offer'],integer(r['revision'],1,10000)) for r in (c,p,e)}
        if len(ids)!=1 or (expected_identity and ids!={expected_identity}):raise Hold('OFFER_REVISION_MISMATCH')
        offer,rev=next(iter(ids));result.update(offer=offer,revision=rev)
        asof,start,end=map(dateval,(request['as_of'],request['service_from'],request['service_until']))
        if not asof<=start<end:raise Hold('INVALID_SERVICE_WINDOW')
        if latest_revision is not None and rev!=latest_revision:raise Hold('SUPERSEDED_REVISION')
        if not dateval(e['issued'])<=asof<dateval(e['expires']):raise Hold('STALE_OR_FUTURE_EVIDENCE')
        if not isinstance(e['issuer'],str) or not e['issuer'] or not flag(e['permission']):raise Hold('NO_ISSUER_OR_PERMISSION')
        if c['currency']!='USD' or c['meter'] not in ('it','facility'):raise Hold('UNKNOWN_CURRENCY_OR_METER')
        horizon=integer(request['horizon_months'],1,120)
        if integer(c['horizon_months'],1,120)!=horizon or integer(c['capex_months'],1,120)!=horizon:raise Hold('HORIZON_MISMATCH')
        if (end.year-start.year)*12+end.month-start.month!=horizon or end.day!=start.day:raise Hold('HORIZON_MISMATCH')
        with localcontext() as ctx:
            ctx.prec=50
            mw=dec(request['it_mw'],0,'100000');hours=integer(request['hours'],1,744)
            a=dec(request['availability'],0,1);u=dec(request['utilization'],0,1);pue=dec(c['pue'],1,5)
            max_rate=dec(request['max_effective_usd'],0,100)
            it=mw*1000*hours*a*u
            if it<=0:raise Hold('ZERO_DELIVERED_ENERGY')
            billed=it*pue if c['meter']=='facility' else it
            expense=billed*dec(c['rate'],0,100)+dec(c['rent'])+dec(c['other_monthly'])+dec(c['capex'])/horizon
            effective=expense/it
            facility=dec(p['facility_mw'],0,100000); committed=dec(p['committed_mw'],0,100000); reserved=dec(p['reserved_mw'],0,100000)
            if committed+reserved>facility:raise Hold('CAPACITY_LEDGER_CONTRADICTION')
            available=(facility-committed-reserved)/pue
            result['metrics']={'it_kwh':str(it),'billed_kwh':str(billed),'monthly_usd':str(expense.quantize(Decimal('.01'))),'effective_usd':str(effective.quantize(Decimal('.00000001'))),'available_it_mw':str(available.quantize(Decimal('.00000001'))),'meter':c['meter']}
            if not flag(p['confirmed']) or not flag(e['independent_capacity']):raise Hold('UNCONFIRMED_CAPACITY')
            if not dateval(p['ready_from'])<=start<end<=dateval(p['ready_until']):raise Hold('CAPACITY_WINDOW_NOT_PROVEN')
            reasons=[]
            if available<mw:reasons.append('INSUFFICIENT_IT_CAPACITY')
            if effective>max_rate:reasons.append('ABOVE_BUDGET')
            result.update(status='REJECT' if reasons else 'REVIEW',reasons=reasons or ['ALL_MODELED_GATES_PASSED'])
    except (Hold,ValueError,KeyError,TypeError,InvalidOperation,ArithmeticError) as err:
        result.update(status='HOLD',reasons=[str(err) if isinstance(err,Hold) else 'INVALID_OR_MISSING_DATA'])
    return result
def review(slug,request=None,overrides=None):
    request=dict(default_request if request is None else request); manifest=load_manifest(); proof_status='FAILED'
    try:
        expected=manifest['evidence'][slug]['record']; identity=(expected['offer'],expected['revision'])
        # Latest known revision issued on or before the decision cutoff. No future leakage.
        asof=dateval(request['as_of'])
        revisions=[v['record']['revision'] for v in manifest['evidence'].values() if v['record']['offer']==identity[0] and dateval(v['record']['issued'])<=asof]
        records={lane:verified_record(lane,slug,manifest,(overrides or {}).get(lane)) for lane in LANES}
        proof_status='RECORD_AND_REPLAY_VERIFIED'
        decision=evaluate(records,request,identity,max(revisions,default=0))
    except (Hold,ValueError,KeyError,OSError,TypeError,subprocess.SubprocessError) as exc:
        decision={'status':'HOLD','reasons':[str(exc) if isinstance(exc,Hold) else 'PROOF_VERIFICATION_FAILED'],'metrics':None}
    pins={lane:{k:manifest[lane][slug][k] for k in ('image_sha256','state_root','receipt_sha256','receipt_id','object_id')} for lane in LANES} if slug in manifest['evidence'] else {}
    envelope={'schema':'power-passport-review-v2','slug':slug,'request':request,'pins':pins,'release_manifest_sha256':digest(ROOT/'manifest.json'),'decision':decision,'proof_status':proof_status}
    envelope['decision_digest']=fingerprint(envelope)
    return envelope
def check_agent(proposed,reference):
    """Require exact decision scope and independent recomputation, not an AI claim or receipt alone."""
    for field in ('slug','request','pins','release_manifest_sha256','decision','proof_status','decision_digest'):
        if proposed.get(field)!=reference.get(field):return False
    return proposed.get('schema')==reference.get('schema')
if __name__=='__main__':
    slug=sys.argv[1] if len(sys.argv)>1 else 'alpha-r2'
    print(json.dumps(review(slug),indent=2))
