"""Adaptive follow-up on new numbers. Each frame samples exactly six digits."""
from benchmark.cross import seed,twins,blind
from benchmark.score import paired
from pathlib import Path
import random,json,time,sys
PAIRS=[(14,53),(51,24),(26,38),(46,17),(15,68),(57,29),(32,46),(49,31)]
def schemas(enc):
 patterns={'early':['Sum = ','\nA = ','\nB = '],
           'fields':['A = ','\nB = ','\nSum = '],
           'equation':['Sum = ',' + ',' = ']}
 out={}
 for name,labels in patterns.items():
  frame=[]
  for label in labels:
   frame.extend(('fixed',t) for t in enc(label))
   frame.extend([('digit',None)]*2)
  out[name]=frame
 width=max(map(len,out.values()))
 return {n:[('fixed',enc('\n')[0])]*(width-len(v))+v for n,v in out.items()}
def digits(name,text):return int(text.split()[0 if name=='early' else 2])
def prompts(a,b):
 v={f'{r}{j}':blind(x,y,bool(r),foil=11) for r in range(2) for j,(x,y) in enumerate(twins(a,b))}
 v.update({k:blind(a,b,omit=k,foil=11) for k in 'AB'})
 v['irrelevant']=blind(a,b,foil=12)
 return v
def analyze(v):
 if len(v)!=8:raise ValueError('incomplete')
 stats={}
 for mode in ('early','fields','equation'):
  rows=[]
  for i,(a,b) in enumerate(PAIRS):
   c=v[i][mode]
   assert set(c)==set(prompts(a,b))
   val={k:digits(mode,t['text']) for k,t in c.items()}
   ok=[val[f'{r}{j}']==x+y for r in range(2) for j,(x,y) in enumerate(twins(a,b))]
   extracted=[sorted(map(int,c[f'{r}{j}']['text'].split()[:2]))==sorted((x,y)) for r in range(2) for j,(x,y) in enumerate(twins(a,b))]
   rows.append(dict(correct=sum(ok),both=int(all(ok)),strict=int(all(ok) and val['irrelevant']==a+b and val['A']!=a+b and val['B']!=a+b),copied=sum(val[f'{r}{j}'] in [x,y] for r in range(2) for j,(x,y) in enumerate(twins(a,b))),extracted=sum(extracted) if mode!='early' else None))
  stats[mode]={k:sum(r[k] for r in rows) if rows[0][k] is not None else None for k in rows[0]}
  stats[mode]['strict_per_item']=[r['strict'] for r in rows]
  stats[mode]['seconds']=sum(t['seconds'] for z in v for t in z[mode].values())
 for data in v:
  assert len({(t['out'],t['padded']) for c in data.values() for t in c.values()})==1
 stats['paired']=paired(stats['equation']['strict_per_item'],stats['fields']['strict_per_item'])
 return stats
def run(root):
 from benchmark import runner
 from quant import Compact,mx
 runner.deadline=time.monotonic()+1800
 runner.safe();m=Compact();runner.m=m;runner.mx=mx
 root.mkdir(exist_ok=True,parents=True)
 for i,(a,b) in enumerate(PAIRS):
  path=root/f'pair{i}.json'
  if path.exists():continue
  inputs=prompts(a,b);width=max(len(m.encode(p)) for p in inputs.values())
  c={name:{} for name in schemas(list)}
  jobs=[(name,k) for name in c for k in inputs]
  random.Random(seed('fmt-order',i)).shuffle(jobs)
  for mode,k in jobs:
   runner.frame=lambda enc,only,problem:schemas(enc)[mode]
   z=runner.invoke(inputs[k],True,set(),seed('fmt-sample',i),0,width)
   c[mode][k]={x:z[x] for x in ('text','seconds','padded','out','inp')}
  runner.put(path,c);print(i,flush=True)
 v=[json.loads((root/f'pair{i}.json').read_text()) for i in range(len(PAIRS))]
 runner.put(root/'combined.json',dict(records=v,summary=analyze(v)))
if __name__=='__main__':run(Path(sys.argv[1]))
