"""Fixed incoming and own-source families, fully offline summary and integrity checks."""
from blind.granite import ROOT,FILE,keys,check as check_base
from blind.scoring import *
import re

MODELS=('minimind','qwen')
def candidates(model):
 assert model in MODELS
 return CANDS[:5 if model=='minimind' else 3]
def families(model,granite,own):
 def pool(d,a):return [d['o0'],d[a+'1'],d[a+'2']]
 z=dict(O=pool(granite,'o'),R=pool(granite,'r'),N=pool(own,'o'))
 if model=='minimind':z['T']=pool(own,'r')
 return z
def schedule(q,z):
 return ['F','U']+[a+k for a,p in z.items() for k in ['','V','X']+(EXTRA if opportunity(truth(q),p) else [])]
def prompt(q,k,z):
 if k in CANDS or k=='U':return answer(problem(q))
 if k=='F':return read(q,z['R'],'fresh')
 return render(q,k[1:] or 'R',dict(R=z[k[0]]))
def metrics(q,z,d):
 g=truth(q);v={k:d[k]==g for k in ['F','U']}
 for a,p in z.items():
  b=[p[i] for i in q['order']]
  y={k[len(a):] or 'R':x for k,x in d.items() if k.startswith(a)}
  y.update(F=d['F'],U=d['U'])
  v[a]=d[a]==g
  stats=dict(vote=vote(b)==g,four=vote(b+[d['U']])==g,choose=select(b,d[a])==g,
             wrong=g not in p,opportunity=opportunity(g,p),reverse=y['V']==g,swap=y['X']==g,
             **causal(q,p,y))
  v.update({a+'_'+k:x for k,x in stats.items()})
 return v
def copies():
 return random.Random(16093).sample([str(i)+str(j) for i in range(1,10) for j in range(1,10)],24)
def dispatch(trace,a,b):
 assert len(trace)==16 and 0<a<b
 for i,(pos,local,actual) in enumerate(trace):
  assert pos==(a,b)[i%2] and local[0]==actual[0]
  for ids in [local,actual]:assert len(ids)==len(set(ids))==2 and set(ids)<=set(range(4))
 return sum(int(local!=actual) for _,local,actual in trace)
def lock():
 files=['blind/'+f for f in ('transfer.py','minimind.py','readers.py','TRANSFER.md')]+['external_check/weights.py']
 return dict(base=check_base(),files={f:digest((ROOT/f).read_bytes()) for f in files})
def check():
 d=json.loads((ROOT/'blind/transfer-lock.json').read_text());assert lock()==d;return digest(d)
def incoming():
 d=json.loads(FILE.read_text());assert d['version']==check_base()
 assert [r['id'] for r in d['rows']]==[q['id'] for q in draw()]
 return {r['id']:{k:v['pred'] for k,v in r['calls'].items() if k in CANDS[:5]} for r in d['rows']}
def dest(model):return ROOT/f'results/blind-{model}.json'
def report(model,data=None):
 if data is None:data=json.loads(dest(model).read_text())
 assert model in MODELS and data['model']==model and data['version']==check()
 qs=draw();src=incoming();assert len(data['rows'])==len(qs) and data['source']==digest(src)
 cal=data['calibration'];assert len(cal['copy'])==24 and cal['delta']<.1
 if model=='minimind':
  assert cal['dispatch']['dispatch_matches'] and len(cal['dispatch']['layers'])==8
  assert cal['logit_change']>0 and cal['changed']>0 and cal['replay']
 success=sum(a==b for a,b in zip(copies(),cal['copy']))
 h,t=cal['frame'];vals=[];cost={}
 for q,row in zip(qs,data['rows']):
  assert row['id']==q['id']
  c=row['calls'];d={k:r['pred'] for k,r in c.items()};z=families(model,src[q['id']],d)
  assert set(c)==set(candidates(model)+schedule(q,z))
  for k,r in c.items():
   routed=k in ('r1','r2')
   assert re.fullmatch('[1-9]{2}',r['pred']) and r['prompt']==digest(prompt(q,k,z).encode())
   assert (r['seed'],r['route'])==(keys(q,k)[0],keys(q,k)[1] if routed else None)
   assert r['out']==h+t+2 and r['seconds']>0 and 0<r['raw']<=r['inp'] and (k=='U' or r['inp']==r['raw'])
   assert len(r['prob'])==2 and all(0<=x<=1 for x in r['prob'])
   changed=dispatch(r['trace'],r['inp']+h-1,r['inp']+h+t) if routed else 0
   if not routed:assert not r['trace']
   cost.setdefault(k,Counter()).update(calls=1,inp=r['inp'],out=r['out'],seconds=r['seconds'],changed=changed,dispatch=len(r['trace']))
  assert len({c[k]['inp'] for k in ['F','U',*z]})==1
  assert len({c[k]['inp'] for k in candidates(model)})==1
  vals.append(metrics(q,z,d))
 def comp(a,b,idx=range(len(vals))):
  return paired(*[[int(vals[i][k]) for i in idx] for k in (a,b)]) if idx else None
 out={a+'-'+b:comp(a,b) for a,b in [('R','O')]+([('T','N')] if model=='minimind' else [])}
 for a in z:
  for b in ['F','U',a+'_vote',a+'_four',a+'_choose']:out[a+'-'+b]=comp(a,b)
  out[a+'-conditional']=comp(a,'F',[i for i,v in enumerate(vals) if v[a+'_wrong']])
 def totals(ix):return {k:sum(vals[i][k] for i in ix) for k in vals[0]}
 return dict(n=len(vals),copy=success,qualified=success>=18,cost=cost,effects=out,totals=totals(range(len(vals))),
             domains={k:totals([i for i,q in enumerate(qs) if q['kind']==k]) for k in ('logic','plan','docs')})
if __name__=='__main__':print(json.dumps(report(sys.argv[1]),sort_keys=True,indent=2))
