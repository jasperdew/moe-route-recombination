"""Granite engine for blind evidence fusion. No model initialization during verification."""
from blind.scoring import *
from divergence.execution import model,changes
from sprint.run import sample,save
import time,os,re
FILE=ROOT/'results/blind-granite.json'
def keys(q,k):
 i=int(k[1]) if k in CANDS else 3
 return seed('sample',q['id'],i),seed('dispatch',q['id'],i)
def indices(k):return {'r1':(6,11),'r2':(6,11),'s1':(1,2),'s2':(1,2)}.get(k,())
def lock():
 files=['blind/'+f for f in ('design.py','granite.py','scoring.py','PROTOCOL.md')]
 files+=['sprint/'+f+'.py' for f in ('run','measure','analysis','design')]
 files+=['research/'+f for f in ('model.py','core.py','quant.py','manifest.json','requirements.lock')]+['divergence/execution.py']
 return dict(n=384,grid=digest(draw()),files={k:digest((ROOT/k).read_bytes()) for k in files})
def check():
 d=json.loads((ROOT/'blind/lock.json').read_text());assert lock()==d;return digest(d)
def call(m,q,k,p,force='',testing=False):
 from quant import mx
 start=time.monotonic();s=render(q,k,p);ids=m.encode(s);raw=len(ids)
 if k=='U':
  width=len(m.encode(render(q,'F',p)))
  assert width>=raw
  ids=[203]*(width-raw)+ids
 inp=len(ids);cache=[];pred='';key,route=keys(q,k);rng=random.Random(key)
 m.seen=[];m.ws=[];zs=[];prob=[]
 for pos,end in [(1,[3354]),(2,[44]),(6,[203,51,280,225]),(11,[203,52,280,225])]:
  ids+=end
  if len(ids)>1:mx.eval(m.step(ids[:-1],cache,0,None))
  m.capture=pos in indices(k) or (testing and testing!='off' and pos in testing)
  z=m.step(ids[-1:],cache,pos,route if pos in indices(k) else None)[0]
  mx.eval(z);m.capture=False;ids=[]
  if testing:zs.append(z)
  if pos in [6,11]:
   weights=[0.]+mx.softmax(z[35:44]/.7).tolist()
   d=sample(weights,rng)
   if force:d=int(force[len(pred)])
   pred+=str(d);prob.append(weights[d]);ids=[34+d]
 tr=mx.stack(m.seen).tolist() if m.seen else []
 ws=mx.stack(m.ws).tolist() if m.ws else []
 for w in ws:assert len(w)==8 and min(w)>=0 and abs(sum(w)-1)<1e-5
 n=changes(tr,bool(indices(k))) if tr else 0
 r=dict(pred=pred,prob=prob,trace=tr,changed=n,seed=key,route=route if indices(k) else None,
        inp=inp,raw=raw,out=12,prompt=digest(s.encode()),seconds=time.monotonic()-start)
 if mx.get_peak_memory()>2.9e9:raise ValueError('peak')
 if testing:return r,mx.stack(zs),ws
 return r
def replay(m):
 from quant import mx
 out=[]
 for q in draw(1,'fixture'):
  for k in ('r1','s1'):
   def go(name,capture):
    a=call(m,q,name,{},'46',capture)
    time.sleep(3*a[0]['seconds']);return a
   off=go('o1','off');plain=go('o1',indices(k));one=go(k,indices(k));two=go(k,indices(k))
   assert mx.array_equal(off[1],plain[1]).item() and mx.array_equal(one[1],two[1]).item()
   assert one[0]['trace']==two[0]['trace'] and one[2]==two[2]
   diff=mx.max(mx.abs(plain[1]-one[1]),axis=1).tolist()
   assert max(diff)>0 and one[0]['changed']>0
   out.append(dict(id=q['id'],k=k,deltas=diff,trace=one[0]['trace'],weights=one[2]))
 return out
def order(q,items):
 v=items[:];random.Random(seed('order',q['id'],items[0])).shuffle(v);return v
def run(folder):
 import hashlib
 version=check();folder.mkdir(exist_ok=True,parents=True)
 for k,v in lock()['files'].items():
  if k.startswith('research/'):assert digest(Path(k[9:]).read_bytes())==v
 for k,v in json.loads(Path('manifest.json').read_text()).items():
  if k.startswith('cache/model/'):
   with open(k,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v
 m=model();enc=lambda x:m.t.encode(x,add_special_tokens=False).ids
 assert enc('Values:\nA = ')==[3354,44,203,51,280,225] and enc('\nB = ')==[203,52,280,225] and enc('123456789')==list(range(35,44))
 path=folder/'replay.json'
 if not path.exists():save(path,dict(version=version,replay=replay(m)))
 assert json.loads(path.read_text())['version']==version
 print('replay passed',flush=True)
 for j,q in enumerate(draw()):
  final=folder/f'{j:03}.json'
  if final.exists():
   x=json.loads(final.read_text());assert x['version']==version and digest(x['row'])==x['sha'] and x['row']['id']==q['id'];continue
  partial=folder/'partial.json'
  if partial.exists():
   x=json.loads(partial.read_text());assert x['version']==version and x['id']==q['id'] and x['sha']==digest(x['calls']);calls=x['calls']
  else:calls={}
  def go(k,p):
   if k in calls:return
   r=call(m,q,k,p);calls[k]=r
   save(partial,dict(id=q['id'],version=version,calls=calls,sha=digest(calls)))
   time.sleep(3*r['seconds'])
  for k in order(q,CANDS):go(k,{})
  p=pools({k:r['pred'] for k,r in calls.items()})
  for k in order(q,READS):go(k,p)
  if opportunity(truth(q),p['R']):
   for k in order(q,EXTRA):go(k,p)
  row=dict(id=q['id'],calls=calls)
  validate([q],[row])
  save(final,dict(version=version,row=row,sha=digest(row)));partial.unlink()
  if j%10==0:print(j,time.strftime('%H:%M:%S'),flush=True)
def validate(qs,rows):
 assert len(qs)==len(rows)>0
 cost={};matched=[]
 for q,row in zip(qs,rows):
  assert q['id']==row['id'];c=row['calls'];d={k:r['pred'] for k,r in c.items()};p=pools(d)
  assert set(c)==set(todo(q,opportunity(truth(q),p['R'])))
  for k,r in c.items():
   assert re.fullmatch('[1-9]{2}',r['pred']) and r['out']==12 and r['prompt']==digest(render(q,k,p).encode())
   assert r['seed']==keys(q,k)[0] and r['route']==(keys(q,k)[1] if indices(k) else None)
   assert r['changed']==(changes(r['trace'],True) if indices(k) else 0)
   if not indices(k):assert r['trace']==[]
   assert r['raw']<=r['inp'] and (k=='U' or r['raw']==r['inp'])
   assert len(r['prob'])==2 and all(0<=v<=1 for v in r['prob'])
   z=cost.setdefault(k,Counter());z.update(calls=1,inp=r['inp'],out=r['out'],seconds=r['seconds'],changed=r['changed'],dispatch=len(r['trace']))
  assert len({c[k]['inp'] for k in READS})==1
  assert len({c[k]['inp'] for k in CANDS})==1
 return cost
def report(folder=None):
 v=check()
 if folder:
  folder=Path(folder);d=json.loads((folder/'replay.json').read_text());d['rows']=[]
  for file in sorted(folder.glob('[0-9][0-9][0-9].json')):
   x=json.loads(file.read_text());assert x['version']==v and digest(x['row'])==x['sha'];d['rows'].append(x['row'])
 else:d=json.loads(FILE.read_text())
 assert len(d['replay'])==6 and d['version']==v
 for r in d['replay']:assert max(r['deltas'])>0 and changes(r['trace'],True)>0
 qs=draw();cost=validate(qs,d['rows']);data=summary(qs,d['rows'])
 if folder:
  with FILE.open('x') as out:json.dump(d,out,separators=(',',':'),sort_keys=True);out.write('\n')
 return dict(cost=cost,**data)
if __name__=='__main__':
 if sys.argv[1:2]==['run']:run(Path(sys.argv[2]))
 else:print(json.dumps(report(*sys.argv[1:]),sort_keys=True,indent=2))
