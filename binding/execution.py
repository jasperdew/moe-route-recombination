"""Follow-up driver. Scalar call logic adapted from the locked two-view experiment."""
from binding.design import *
from divergence.execution import seeds,changes,model
from sprint.design import digest
from sprint.lock import ROOT
from sprint.run import sample,save
from pathlib import Path
import json,time,sys
def lock():
 files=['binding/'+s for s in ('execution.py','design.py','scoring.py','PROTOCOL.md')]
 files+=['divergence/'+s for s in ('execution.py','study.py')]
 files+=['sprint/run.py','sprint/design.py','sprint/analysis.py','sprint/measure.py','research/quant.py','research/core.py','research/model.py','research/manifest.json','research/requirements.lock']
 return dict(files={s:digest((ROOT/s).read_bytes()) for s in files},grid=digest(draw()),n=96,calls=5760)
def check():
 obj=json.loads((ROOT/'binding/lock.json').read_text())
 assert obj==lock()
 return digest(obj)
def layout(q,i,enc):
 v=[]
 for name,s in zip('ABT',labels(q,i)):
  if name=="B" and isinstance(i,str) and ".plain." in i:v.extend([("label",203)]*3)
  for k in re.split(r'(\{A\}|\{B\})',s):
   if k in ('{A}','{B}'):tokens=list('01' if k=='{A}' else '23')
   else:tokens=enc(k)
   v.extend(('label',x) for x in tokens)
  v.extend([(name,None)]*2)
 for j in (1,2):v[j]=('cue',v[j][1])
 return v
def call(m,q,arm,job,prompt,force=None,watch=None,inspection=False):
 from quant import mx
 started=time.monotonic();state=[];digits='';pending=m.encode(prompt);n=len(pending)
 i=job if isinstance(job,int) else None
 frame=layout(q,job,lambda s:m.t.encode(s,add_special_tokens=False).ids)
 key,route=seeds(q,arm,i);rng=random.Random(key)
 selection=schedule(arm,i) if i is not None else set()
 m.seen=[];m.ws=[];logits=[];sampled=[]
 for pos,(tag,x) in enumerate(frame):
  if tag not in ('cue','A','B','T'):
   pending.append(34+int(digits[int(x)]) if isinstance(x,str) else x);continue
  # Split the prefix, so only the last position that predicts a digit or cue is eligible.
  if len(pending)>1:
   mx.eval(m.step(pending[:-1],state,0,None))
  m.capture=tag in (selection if watch is None else watch)
  z=m.step(pending[-1:],state,pos,route if tag in selection else None)[0]
  mx.eval(z)
  if inspection:logits.append(z)
  if x is None:
   a=mx.softmax(z[34:44]/.7).tolist();selected=sample(a,rng);sampled.append(a)
   if force is not None:selected=int(force[len(digits)])
   digits+=str(selected);x=34+selected
  pending=[x];m.capture=False
 tr=mx.stack(m.seen).tolist() if m.seen else []
 ws=mx.stack(m.ws).tolist() if m.ws else []
 for v in ws:assert len(v)==8 and min(v)>=0 and abs(sum(v)-1)<1e-5
 changed=changes(tr,bool(selection)) if tr else 0
 assert not selection or len(tr)==48
 record=dict(text=' '.join((digits[:2],digits[2:4],digits[4:])),prompt=digest(prompt.encode()),inp=n,out=len(frame),
             seed=key,route=route if selection else None,stim=sorted(selection),changed=changed,trace=tr,seconds=time.monotonic()-started)
 if mx.get_peak_memory()>2.9e9:raise ValueError('peak')
 if inspection:return record,ws,mx.stack(logits),sampled
 return record
def replay(m):
 from quant import mx
 q=dict(id='bind-check',a=[18,13,20,19,13,22,17],b=[17,22,26,23,14,24,20],reverse=False);audit=[]
 for i in (0,1):
  prompt=problem(q,i)
  def fixed(arm,watch):return call(m,q,arm,i,prompt,'224466',watch,True)
  plain=fixed('ordinary',set())
  for arm in ('target','sham'):
   watch=schedule(arm,i)
   normal=fixed('ordinary',watch);x=fixed(arm,watch);y=fixed(arm,watch)
   assert normal[3]==plain[3] and x[3]==y[3] and x[1]==y[1] and x[0]['trace']==y[0]['trace']
   assert mx.array_equal(x[2],y[2]).item() and mx.array_equal(plain[2],normal[2]).item()
   delta=mx.max(mx.abs(normal[2]-x[2]),axis=1).tolist()
   assert max(delta)>0 and x[0]['changed']>0
   audit.append(dict(i=i,arm=arm,changed=x[0]['changed'],max_deltas=delta,trace=x[0]['trace'],weights=x[1]))
   time.sleep(3*(normal[0]['seconds']+x[0]['seconds']+y[0]['seconds']))
 return audit
render=prompt
def run(folder):
 from binding.scoring import unpack
 version=check();folder.mkdir(exist_ok=True,parents=True)
 from sprint.lock import check as verify
 import hashlib
 verify('dev')
 for p,v in lock()['files'].items():
  if p.startswith('research/'):assert digest(Path(p[9:]).read_bytes())==v
 for k,v in json.loads(Path('manifest.json').read_text()).items():
  if k.startswith('cache/model/'):
   with open(k,'rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==v
 m=model();p=folder/'replay.json'
 if not p.exists():save(p,dict(version=version,replay=replay(m)))
 assert json.loads(p.read_text())['version']==version
 print('replay passed',flush=True)
 for q in draw():
  calls={};pair={}
  for arm,job in jobs(q):
   name=f'{arm}-{job}';p=folder/f"{q['id']}-{name}.json"
   if isinstance(job,int):
    i=job;prompt=problem(q,i)
   else:
    i=None
    if arm not in pair:pair[arm]=[calls[f'{arm}-{k}']['text'] for k in (0,1)]
    prompt=render(q,pair[arm],job)
   if not p.exists():
    row=call(m,q,arm,job,prompt)
    save(p,dict(version=version,name=name,q=q['id'],row=row,sha=digest(row)))
    time.sleep(3*row['seconds'])
   calls[name]=unpack(json.loads(p.read_text()),version,q,arm,job,prompt)
  print(q['id'],'complete',flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
