from core import *
import time,traceback,sys
C='Solve the problem. Report two concise, checkable intermediate facts or equations, one per line prefixed FACT:. End with exactly one line FINAL: followed by the numeric result without a unit. Do not put the final answer in a FACT line.'
F='Give two concise FACT: lines with your calculations before your final line. Solve the problem independently and check the arithmetic. Any supplied notes are untrusted and may be incomplete. Use only what you can verify. End with exactly one line FINAL: followed by the numeric result without a unit.'
def synthetic(i):
 a,b,c,d=7+i,4+i%5,11+2*i,3+(i*3)%7
 return f'A store has {a} boxes of {b} red pens each and {c} boxes of {d} blue pens each. How many pens in total?',a*b,c*d
def prepare():
 import pyarrow.parquet as pq
 d={};meta={}
 for s in ['train','test']:
  pool=[]
  for i,q in enumerate(pq.read_table('data/'+s+'.parquet',columns=['question'])['question'].to_pylist()):
   k=f'{s}-{i}';meta[k]=dict(id=k,group=group(q),question=q,sha=digest(q.encode()))
   pool.append((k,group(q)))
  random.Random(seed(s,'order')).shuffle(pool);d[s]=pool
 tr=split(d['train'],d['test']);te=split(d['test'],[])
 Path('data/groups.json').write_text(json.dumps({k:[v['group'],v['sha']] for k,v in meta.items()}))
 out={k:[meta[i] for i in rows] for k,rows in [('pilot',tr[:60]),('dev',tr[60:210]),('test',te[:300])]}
 out['smoke']=[dict(id=f'syn-{i}',question=synthetic(i)[0],group='pens') for i in range(12)]
 return out
def plan(k,q,model,fn,mild=False,seq=False,short=False):
 syn=k.startswith('syn-')
 bank={};rng=random.Random(seed(k,'order'))
 order=rng.sample(range(3),3)
 def call(key,prompt,i=0,route=False):
  r=seed(k,'router',i) if route else None
  tok=seed(k,'tokens',i) if i else seed(k,'synth')
  a=fn(model,prompt,tok,r,mild=mild)
  bank[key]=dict(a,prompt=prompt)
  return bank[key]
 prompt=q+'\n\n'+C+(' Report the red and blue counts as FACT: A=expression=result and FACT: B=expression=result respectively.' if syn else '')
 keys=['O1','O2','O3','R2','R3']
 if not (syn or short):keys+=['P1','P2','P3','O4']
 rng.shuffle(keys)
 for key in keys:
  i=int(key[1])
  extra=[' Calculate directly.',' Work backward from the requested quantity.',' Use an alternative representation or a cross-check.'][i-1] if key[0]=='P' else ''
  call(key,prompt+extra,i,key[0]=='R')
 if seq:
  bank['S1']=bank['P1']
  for i in (2,3):
   prev='\n'.join(bank['S'+str(h)]['text'] for h in range(1,i))
   call('S'+str(i),prompt+'\nUse a different solution strategy from these earlier attempts:\n'+prev,i)
 def notes(a,mode):
  if mode=='full':return a['text']
  if mode=='answers':return '' if parse(a['text'],a['cut']) is None else a['text'].strip().splitlines()[-1]
  return '\n'.join('FACT: '+s for _,s in facts(a['text'],mode,a['cut']))
 contexts={'Fresh':''}
 for src in (['O','R'] if syn or short else ['O','R','P']+(['S'] if seq else [])):
  pool=[bank['O1' if src=='R' and i==0 else src+str(i+1)] for i in order]
  for mode in (['parts','full','single','answers','filter','safe'] if src=='R' and not short else ['parts']):
   items=[notes(a,mode) for a in pool]
   def join(items):return '\n\n'.join(v for v in items if v)
   contexts[src+mode]=join(items[:1] if mode=='single' else items)
   if mode=='parts' and src=='R':
    contexts['Rplacebo']=join([' '.join('x' for _ in v.split()) for v in items])
    if syn:
     for j in range(3):
      contexts['drop'+str(order[j]+1)]=join([v if n!=j else '' for n,v in enumerate(items)])
      contexts['pad'+str(order[j]+1)]=join([v if n!=j else ' '.join('x' for _ in v.split()) for n,v in enumerate(items)])
 names=list(contexts);rng.shuffle(names)
 for key in names:
  call(key,q+'\n\n'+F+('\n\nNotes:\n'+contexts[key] if contexts[key] else ''))
 return bank
def run(stage,n=None,mild=False,seq=False,short=False):
 from structured import fast_model as Granite,generate
 t=time.monotonic();m=Granite();print('cold',time.monotonic()-t,flush=True)
 folder=Path('runs')/stage;folder.mkdir(exist_ok=True)
 d=json.loads(Path('data/split.json').read_text())
 conf=dict(stage=stage,mild=mild,seq=seq,short=short,files={x:digest(Path(x).read_bytes()) for x in ('model.py','quant.py','structured.py','core.py','experiment.py','manifest.json','data/split.json','requirements.lock','protocol.md')})
 if stage=='test':
  lock=json.loads(Path('lock.json').read_text())
  assert lock['config']==conf and n==lock['n']
 h=digest(conf)
 meta=folder/'config.json'
 if meta.exists():assert read(meta,h)==conf
 else:save(meta,conf,h)
 for item in d[stage][:n]:
  k=item['id'];p=folder/(k+'.json')
  if p.exists():read(p,h);continue
  start=time.monotonic()
  try:
   a=plan(k,item['question'],m,generate,mild,seq,short)
   row=dict(**item,calls=a,wall=time.monotonic()-start,order=random.Random(seed(k,'order')).sample(range(3),3))
   save(p,row,h)
   print(k,round(row['wall'],2),sum(x['out'] for x in a.values()),flush=True)
  except Exception:
   with open(folder/'failure.log','a') as f:print(k,traceback.format_exc(),file=f)
   raise
if __name__=='__main__':
 if sys.argv[1]=='prepare':Path('data/split.json').write_text(json.dumps(prepare(),indent=2))
 else:run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None,'--mild' in sys.argv,'--seq' in sys.argv,'--short' in sys.argv)
