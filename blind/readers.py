"""One CPU worker, two phases, fixed groups. No reference values enter model decoding."""
from blind.transfer import *
from sprint.run import sample,save
from collections import defaultdict
import time,os
BATCH=8

class Dense:
 def __init__(self):
  import torch
  from transformers import AutoModelForCausalLM,AutoTokenizer
  from external_check.weights import FILES,check
  path=Path('cache/qwen')
  for f in FILES:assert check(path/f)
  kw=dict(local_files_only=True,trust_remote_code=False)
  self.t=AutoTokenizer.from_pretrained(str(path),**kw)
  self.model=AutoModelForCausalLM.from_pretrained(str(path),torch_dtype=torch.float32,attn_implementation='eager',**kw).eval()
 def tokens(self,s):return self.t.encode(s,add_special_tokens=False)
 def encode(self,s):return self.t.apply_chat_template([dict(role='user',content=s)],tokenize=True,add_generation_prompt=True)
 def step(self,ids,cache=None):
  import torch
  z=self.model(input_ids=torch.tensor(ids,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=1)
  return z.logits[:,-1,:].float(),z.past_key_values
 def logits(self,ids):return self.step(ids)[0]

def item(m,q,k,z,override=None):
 s=prompt(q,k,z) if override is None else override
 ids=m.encode(s);raw=len(ids)
 if k=='U':
  n=len(m.encode(prompt(q,'F',z)))-raw
  assert n>=0 and len(m.tokens('\n'))==1
  ids=m.tokens('\n')*n+ids
 a,b=keys(q,k)
 return dict(id=q['id'],k=k,ids=ids,raw=raw,prompt=digest(s.encode()),seed=a,route=b if k in ('r1','r2') else None)
def jobs(m,qs,src,name,own):
 groups=defaultdict(list)
 for q in qs:
  z={} if own is None else families(name,src[q['id']],own[q['id']])
  for k in candidates(name) if own is None else schedule(q,z):
   j=item(m,q,k,z);groups[k,len(j['ids'])].append(j)
 rng=random.Random(822911);out=[]
 for pack in groups.values():
  rng.shuffle(pack);out.extend(pack[i:i+BATCH] for i in range(0,len(pack),BATCH))
 rng.shuffle(out)
 return out
def frame(m):return m.tokens('Values:\nA = '),m.tokens('\nB = ')
def decode(m,unit):
 import torch
 start=time.monotonic();h,t=frame(m);n=len(unit)
 ids=[r['ids']+h for r in unit];pos=len(ids[0])-1
 assert all(len(seq)==pos+1 for seq in ids)
 routes=[r['route'] for r in unit]
 rngs=[random.Random(r['seed']) for r in unit]
 digits=[m.tokens(str(i)) for i in range(1,10)]
 assert all(len(x)==1 for x in digits) and len({x[0] for x in digits})==9
 vocab=[x[0] for x in digits]
 rows=[dict(pred='',prob=[],inp=len(j['ids']),raw=j['raw'],prompt=j['prompt'],seed=j['seed'],route=j['route'],
            trace=[],out=len(h)+len(t)+2) for j in unit]
 cache=None
 for i in range(2):
  if routes[0] is not None:
   z,traces=m.routed(ids,[pos] if i==0 else [pos,len(ids[0])-1],routes)
   if i==0:initial=traces
   else:
    for row,a,b in zip(rows,initial,traces):
     assert a==b[::2],'Prefix routing drift'
     dispatch(b,pos,len(ids[0])-1);row['trace']=b
  elif isinstance(m,Dense):z,cache=m.step(ids,cache)
  else:z=m.logits(ids)
  probs=torch.softmax(z[:,vocab]/.7,dim=-1).tolist()
  for j,(row,p,rng) in enumerate(zip(rows,probs,rngs)):
   d=sample([0.]+p,rng);row['pred']+=str(d);row['prob'].append(p[d-1])
   if not i:
    suffix=[vocab[d-1]]+t
    ids[j]=suffix if isinstance(m,Dense) else ids[j]+suffix
 seconds=(time.monotonic()-start)/n
 for row in rows:row['seconds']=seconds
 return rows
def calibration(m):
 import torch
 start=time.monotonic()
 h,t=frame(m)
 unit=[item(m,dict(id=f'copy-{i}'),'F',{},f'Copy these numbers exactly. A = {a}, B = {b}. Give A and B.') for i,(a,b) in enumerate(copies())]
 assert len({len(j['ids']) for j in unit})==1
 ids=[j['ids']+h for j in unit[:4]]
 z=m.logits(ids);delta=max((m.logits([x])[0]-v).abs().max().item() for x,v in zip(ids,z))
 assert delta<.1
 info=dict(delta=delta,frame=[len(h),len(t)],copy=[])
 if isinstance(m,Dense):
  y,cache=m.step(ids);suf=[m.tokens('4')+t for _ in ids]
  err=(m.step(suf,cache)[0]-m.logits([x+y for x,y in zip(ids,suf)])).abs().max().item()
  assert err<.1;info['cache_delta']=err
 else:
  info['dispatch']=m.routing_check()
  def go():return m.routed(ids,[-1],[17,18,19,20])
  x,tr=go();y,tr2=go()
  assert torch.equal(x,y) and tr==tr2
  info.update(replay=True,logit_change=(z-x).abs().max().item(),changed=sum(a!=b for row in tr for _,a,b in row),traces=tr)
  assert info['changed'] and info['logit_change']>0
 time.sleep(3*(time.monotonic()-start))
 for i in range(0,len(unit),BATCH):
  batch=decode(m,unit[i:i+BATCH]);time.sleep(3*sum(r['seconds'] for r in batch))
  info['copy'].extend(r['pred'] for r in batch)
 return info

def run(name,folder):
 import torch
 from blind.minimind import load
 assert name in MODELS
 torch.set_num_threads(1);torch.set_num_interop_threads(1)
 ver=check();qs=draw();src=incoming()
 folder.mkdir(exist_ok=True,parents=True)
 m=Dense() if name=='qwen' else load('cache/minimind')
 with torch.inference_mode():
  cal=calibration(m)
  print('calibrated',time.strftime('%H:%M:%S'),flush=True)
  meta=dict(version=ver,model=name,source=digest(src),calibration=cal)
  path=folder/'meta.json'
  if path.exists():assert json.loads(path.read_text())==meta
  else:save(path,meta)
  calls={q['id']:{} for q in qs};own=None
  for phase in ['attempts','readout']:
   units=jobs(m,qs,src,name,own)
   for i,unit in enumerate(units):
    path=folder/f'{phase}-{i:04}.json';signature=digest([meta,unit])
    if not path.exists():
     rows=decode(m,unit)
     save(path,dict(signature=signature,records=rows,sha=digest(rows)))
     time.sleep(3*sum(r['seconds'] for r in rows))
    data=json.loads(path.read_text());assert signature==data['signature'] and digest(data['records'])==data['sha']
    for j,r in zip(unit,data['records'],strict=True):
     assert j['k'] not in calls[j['id']]
     calls[j['id']][j['k']]=r
    if i%20==0:print(phase,i,len(units),time.strftime('%H:%M:%S'),flush=True)
   own={key:{k:r['pred'] for k,r in v.items()} for key,v in calls.items()}
 data=dict(**meta,rows=[dict(id=k,calls=v) for k,v in calls.items()])
 report(name,data)
 with dest(name).open('x') as out:json.dump(data,out,sort_keys=True,separators=(',',':'));out.write('\n')
 print('validated',flush=True)
if __name__=='__main__':run(sys.argv[1],Path(sys.argv[2]))
