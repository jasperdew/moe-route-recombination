"""Exploratory format transfer to three reviewer-curated cases, separate from the pilot."""
from benchmark.transfer import CASES,variants,check
from benchmark.cross import seed
import json,time,sys,random
from pathlib import Path
WIDTHS={1287:[2,2,2,2],1263:[2,2,3,3,3],965:[3,3,2,3]}
def make(k,enc):
 widths=WIDTHS[k]
 labels={'equation':['Total = ']+[' + ']*(len(widths)-2)+[' = '],
         'fields':[('' if i==0 else '\n')+chr(65+i)+' = ' for i in range(len(widths)-1)]+['\nTotal = ']}
 if k==965:labels['equation'][-2]=' - '
 frames={}
 for mode,pieces in labels.items():
  f=[]
  for s,w in zip(pieces,widths):
   f.extend(('fixed',t) for t in enc(s));f.extend([('digit',None)]*w)
  frames[mode]=f
 n=max(map(len,frames.values()))
 return {key:[('fixed',enc('\n')[0])]*(n-len(f))+f for key,f in frames.items()}
def decode(k,text):
 digits=text.replace(' ','');assert len(digits)==sum(WIDTHS[k])
 out=[]
 for w in WIDTHS[k]:out.append(int(digits[:w]));digits=digits[w:]
 return out
def analyze(v):
 stats={}
 for k in CASES:
  z=v[str(k)]
  assert len({(r['padded'],r['out']) for c in z.values() for r in c.values()})==1
  stats[str(k)]={}
  for mode in ('fields','equation'):
   assert set(z[mode])==set(variants(k))
   got={label:decode(k,r['text']) for label,r in z[mode].items()}
   scores=check(k,{label:t[-1] for label,t in got.items()})
   full=[t for label,t in got.items() if label.startswith(('base','rev'))]
   scores['consistent']=sum(sum(t[:-1])-(2*t[-2] if k==965 else 0)==t[-1] for t in full)
   stats[str(k)][mode]=scores
 return stats
def run(root):
 from benchmark import runner
 from quant import Compact,mx
 runner.deadline=time.monotonic()+900;runner.safe()
 m=Compact();runner.m=m;runner.mx=mx;root.mkdir(exist_ok=True,parents=True)
 for k in CASES:
  path=root/f'{k}.json'
  if path.exists():continue
  inputs=variants(k);width=max(len(m.encode(p)) for p,_ in inputs.values())
  c={name:{} for name in make(k,list)}
  jobs=[(name,label) for name in c for label in inputs]
  random.Random(seed('bridge',k)).shuffle(jobs)
  for mode,label in jobs:
   runner.frame=lambda enc,only,problem:make(k,enc)[mode]
   z=runner.invoke(inputs[label][0],True,set(),seed('diagnostic',k),0,width)
   c[mode][label]={x:z[x] for x in ('text','seconds','padded','out','inp')}
  runner.put(path,c);print(k,flush=True)
 v={str(k):json.loads((root/f'{k}.json').read_text()) for k in CASES}
 runner.put(root/'combined.json',dict(records=v,summary=analyze(v)))
if __name__=='__main__':run(Path(sys.argv[1]))
