"""Held-out generator. Loads question column only."""
from core import *
from experiment import plan
import time,traceback
def extend():
 import pyarrow.parquet as pq
 qs=pq.read_table('data/test.parquet',columns=['question'])['question'].to_pylist()
 items=[dict(id=f'test-{i}',question=q,group=group(q),sha=digest(q.encode())) for i,q in enumerate(qs)]
 random.Random(seed('test','order')).shuffle(items)
 seen=set();out=[]
 for row in items:
  if row['group'] not in seen:out.append(row);seen.add(row['group'])
 return out[:420]
def neutral(m,calls):
 base=calls['Fresh']['prompt']
 n=calls['Rparts']['inp']
 if n==calls['Fresh']['inp']:return base
 prefix=base+'\n\nNotes:\n'
 k=n-len(m.encode(prefix))
 result=prefix+' x'*k
 assert len(m.encode(result))==n
 return result
def validate(rows,lock):
 if len(rows)!=lock['n'] or [r['id'] for r in rows]!=lock['ids'] or len(set(lock['ids']))!=lock['n']:raise ValueError('incomplete run')
def evaluate():
 from structured import fast_model,generate
 from budget import configuration
 lock=json.loads(Path('lock.json').read_text())
 for p,h in lock['files'].items():assert digest(Path(p).read_bytes())==h
 conf=lock['config'];assert configuration('test',conf['mild'],conf['seq'],False)==conf
 rows=json.loads(Path('data/heldout.json').read_text())
 validate(rows,lock)
 folder=Path('runs/test');folder.mkdir(exist_ok=True)
 meta=folder/'config.json';h=digest(conf)
 if meta.exists():assert read(meta,h)==conf
 else:save(meta,conf,h)
 t=time.monotonic();m=fast_model();print('cold',time.monotonic()-t,flush=True)
 for item in rows:
  k=item['id'];p=folder/(k+'.json')
  if p.exists():read(p,h);continue
  start=time.monotonic()
  try:
   a=plan(k,item['question'],m,generate,conf['mild'],conf['seq'])
   text=neutral(m,a)
   a['Rneutral']=dict(generate(m,text,seed(k,'synth')),prompt=text)
   assert a['Rneutral']['inp']==a['Rparts']['inp']
   row=dict(**item,calls=a,wall=time.monotonic()-start,order=random.Random(seed(k,'order')).sample(range(3),3))
   save(p,row,h)
   print(k,round(row['wall'],2),flush=True)
  except Exception:
   with open(folder/'failure.log','a') as f:print(k,traceback.format_exc(),file=f)
   raise
if __name__=='__main__':evaluate()
