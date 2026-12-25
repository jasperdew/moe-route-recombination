"""Exploratory instruction-following check specified after Granite and MiniMind."""
from blind.readers import item,decode,frame,Dense,BATCH
from blind.transfer import ROOT,copies,check as locked_readers
from blind.granite import keys,model
from blind.design import digest
from sprint.run import sample,save
from pathlib import Path
import random,json,time,sys,re

TASKS=('direct','unanimous','forward','switched')
def fixtures():
 rng=random.Random(92146)
 pairs=[(i,j) for i in range(3) for j in range(3) if i!=j]*4
 rng.shuffle(pairs)
 def column(v,i):
  x=rng.sample([a for a in '123456789' if a!=v],2);x.insert(i,v)
  return ''.join(x)
 return [dict(id=f'copy-{n}',pair=s,a=column(s[0],i),b=column(s[1],j),positions=[i,j])
         for n,(s,(i,j)) in enumerate(zip(copies(),pairs))]
def target(x,k):
 if k!='switched':return x['pair']
 i,j=x['positions']
 return x['a'][j]+x['b'][i]
def stimulus(x,k):
 if k=='direct':
  a,b=x['pair']
  return f'Copy these numbers exactly. A = {a}, B = {b}. Give A and B.'
 def values(j):return ', '.join(x['pair'][j]*3 if k=='unanimous' else x['ab'[j]])
 s=f'A: {values(0)}\nB: {values(1)}\n'
 if k=='unanimous':return s+'Copy the repeated numbers. Give A and B.'
 names=['first','second','third']
 i,j=x['positions'] if k=='forward' else x['positions'][::-1]
 return s+f'Copy the {names[i]} number from A and the {names[j]} number from B. Give A and B.'
def score(rows):
 assert len(rows)==24
 for row in rows:
  assert set(row)==set(TASKS) and all(re.fullmatch('[1-9]{2}',v) for v in row.values())
 def good(k,j):return rows[j][k]==target(xs[j],k)
 xs=fixtures()
 return {**{k:sum(good(k,j) for j in range(24)) for k in TASKS},
         'both':sum(good('forward',j) and good('switched',j) for j in range(24))}
def path(name):return ROOT/f'results/capacity-{name}.json'
def spec():
 return digest([locked_readers(),fixtures(),digest(Path(__file__).read_bytes()),digest((ROOT/'blind/CAPACITY.md').read_bytes())])
def verify(name):
 obj=json.loads(path(name).read_text());assert obj['model']==name and obj['spec']==spec()
 assert len(obj['batches'])==12
 for b in obj['batches']:assert b['seconds']>0 and len(b['lengths'])==8 and min(b['lengths'])>0
 if name!='granite':
  original=json.loads((ROOT/f'results/blind-{name}.json').read_text())
  assert [r['direct'] for r in obj['rows']]==original['calibration']['copy']
 return score(obj['rows'])
def granite_digits(m,x,k):
 from quant import mx
 ids=m.encode(stimulus(x,k));raw=len(ids);cache=[];rng=random.Random(keys(x,'F')[0]);pred=''
 for pos,end in [(1,[3354]),(2,[44]),(6,[203,51,280,225]),(11,[203,52,280,225])]:
  ids+=end
  if len(ids)>1:mx.eval(m.step(ids[:-1],cache,0,None))
  z=m.step(ids[-1:],cache,pos,None)[0];mx.eval(z);ids=[]
  if pos in [6,11]:
   d=sample([0.]+mx.softmax(z[35:44]/.7).tolist(),rng);pred+=str(d);ids=[34+d]
 return pred,raw
def run(name,folder):
 assert name in ['granite','minimind','qwen'] and not path(name).exists()
 code=spec();xs=fixtures();folder.mkdir(parents=True,exist_ok=True)
 if name=='granite':
  import hashlib
  for k,v in json.loads((ROOT/'research/manifest.json').read_text()).items():
   if k.startswith('cache/model/'):
    with open(k,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v
  m=model()
 else:
  import torch
  from blind.minimind import load
  torch.set_num_threads(1);torch.set_num_interop_threads(1)
  m=Dense() if name=='qwen' else load('cache/minimind')
 rows=[{} for _ in xs];batches=[]
 for k in TASKS:
  for i in range(0,len(xs),BATCH):
   part=xs[i:i+BATCH];file=folder/f'{k}-{i}.json'
   if not file.exists():
    if name=='granite':
     values=[];lengths=[];sec=0.
     for x in part:
      start=time.monotonic();v,n=granite_digits(m,x,k);s=time.monotonic()-start
      values.append(v);lengths.append(n);sec+=s;time.sleep(3*s)
    else:
     unit=[item(m,x,'F',{},stimulus(x,k)) for x in part]
     lengths=[len(j['ids']) for j in unit];values=['']*len(unit);sec=0.
     for size in sorted(set(lengths)):
      index=[j for j,n in enumerate(lengths) if n==size]
      with torch.inference_mode():result=decode(m,[unit[j] for j in index])
      delta=sum(r['seconds'] for r in result);sec+=delta;time.sleep(3*delta)
      for j,r in zip(index,result,strict=True):values[j]=r['pred']
    save(file,dict(spec=code,model=name,values=values,lengths=lengths,seconds=sec,k=k,i=i))
   d=json.loads(file.read_text())
   assert (d['spec'],d['model'],d['k'],d['i'])==(code,name,k,i)
   for j,v in enumerate(d.pop('values')):rows[i+j][k]=v
   batches.append({key:d[key] for key in ('lengths','seconds','k','i')})
  print('completed',k,flush=True)
 score(rows)
 with path(name).open('x') as out:json.dump(dict(spec=code,model=name,rows=rows,batches=batches),out,sort_keys=True,indent=2);out.write('\n')
 print(verify(name))
if __name__=='__main__':
 if len(sys.argv)>2:run(sys.argv[1],Path(sys.argv[2]))
 else:print(json.dumps(verify(sys.argv[1]),sort_keys=True))
