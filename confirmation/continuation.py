"""Exploratory candidate-boundary sensitivity. Never revise locked endpoints."""
from confirmation.execution import model,call,problem,draw,arms,ROOT,check,save,digest
from confirmation.design import truth,READS,EDITS
from confirmation.scoring import metrics
from sprint.analysis import paired
from pathlib import Path
import sys,time,re,json,random
def value(two,suffix):
 m=re.search(r'\r?\n|<\|end_of_text\|>',suffix)
 if not m:return None
 line=two+suffix[:m.start()]
 v=re.fullmatch(r'([0-9]{2,3})\s*[.!]?\s*',line)
 return int(v[1]) if v else None
def valid(pair,totals,gold):
 return all(t is not None and t!=gold and sum(map(int,p.split()[:2]))==t for p,t in zip(pair,totals))
def base():
 p=ROOT/'results/confirmation.json';data=json.loads(p.read_text())
 assert len(data['entries'])==2688 and data['version']==check()
 return {(r['q'],r['name']):r['row'] for r in data['entries']}
def lock():
 return {s:digest((ROOT/s).read_bytes()) for s in ['confirmation/continuation.py','confirmation/CONTINUATION.md','confirmation/lock.json','results/confirmation.json']}
def version():
 d=lock();assert d==json.loads((ROOT/'confirmation/lock-continuation.json').read_text())
 return digest(d)
def decode(m,q,arm,i,old):
 from quant import mx
 saved=[];step=m.step
 def last(x,cache,*args,**kwargs):
  saved[:]=[cache]
  return step(x,cache,*args,**kwargs)
 m.step=last
 try:r=call(m,q,arm,i,problem(q,i))
 finally:m.step=step
 assert {k:v for k,v in r.items() if k!='seconds'}=={k:v for k,v in old.items() if k!='seconds'}
 state=saved[0];two=r['text'][-2:];next_id=34+int(two[-1]);tail=[]
 start=time.monotonic()
 for _ in range(6):
  z=m.step([next_id],state,0,None)[0]
  next_id=int(mx.argmax(z).item());tail.append(next_id)
  if re.search(r'\r?\n|<\|end_of_text\|>',m.decode(tail)):break
 result=value(two,m.decode(tail))
 return dict(id=q['id'],arm=arm,i=i,readout=result,count=len(tail),seconds=r['seconds'],extra=time.monotonic()-start,source=digest(old))
def run(folder):
 import hashlib
 for k,v in json.loads(Path('manifest.json').read_text()).items():
  if k.startswith('cache/model/'):
   with open(k,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v
 v=version();db=base();folder.mkdir(exist_ok=True,parents=True);m=model()
 jobs=[(q,a,i) for q in draw() for a in arms for i in [0,1]]
 random.Random(68151).shuffle(jobs)
 for j,(q,a,i) in enumerate(jobs):
  path=folder/f'{j:03}.json'
  if not path.exists():
   r=decode(m,q,a,i,db[q['id'],f'{a}-{i}'])
   save(path,dict(row=r,sha=digest(r),version=v))
   if j%20==0:print(j,flush=True)
   time.sleep(3*(r['seconds']+r['extra']))
  obj=json.loads(path.read_text());assert obj['version']==v and digest(obj['row'])==obj['sha']
def report(folder=None):
 path=ROOT/'results/continuation.json';v=version()
 data=([json.loads(p.read_text()) for p in sorted(Path(folder).glob('*.json'))] if folder else json.loads(path.read_text()))
 assert len(data)==384;db=base();read={}
 for item in data:
  r=item['row'];assert digest(r)==item['sha'] and item['version']==v
  assert digest(db[r['id'],r['arm']+'-'+str(r['i'])])==r['source']
  assert 1<=r['count']<=6
  read[r['id'],r['arm'],r['i']]=r['readout']
 assert len(read)==384
 ans={}
 for a in arms:
  vals=[]
  for q in draw():
   s=q['id'];pair=[db[s,a+'-'+str(i)]['text'] for i in (0,1)]
   totals=[read[s,a,i] for i in (0,1)]
   outputs={k:db[s,a+'-'+k]['text'] for k in READS}
   z=metrics(q,pair,outputs);ok=valid(pair,totals,sum(truth(q)))
   fixed=sum(t is not None and t>=100 and t==sum(map(int,p.split()[:2])) for t,p in zip(totals,pair))
   vals.append(dict(overflow=z['overflows'],fixed=fixed,invalid=totals.count(None),opportunity=int(ok and z['opportunity']),
      row=int(ok and z['row_strict']),field=int(ok and z['field_strict']),
      selective=int(ok and z['field_strict'] and z['short_rule_exact'] and all(z[k] for k in EDITS))))
  ans[a]={k:sum(z[k] for z in vals) for k in vals[0]}
  ans[a]['comparison']=paired(*[[z[k] for z in vals] for k in ['field','row']])
 ans['seconds']=sum(r['row']['seconds']+r['row']['extra'] for r in data)
 if folder:
  with path.open('x') as out:json.dump(data,out,sort_keys=True,separators=(',',':'));out.write('\n')
 return ans
if __name__=='__main__':
 if sys.argv[1:] and sys.argv[1]=='run':run(Path(sys.argv[2]))
 else:print(json.dumps(report(*sys.argv[1:]),indent=2,sort_keys=True))
