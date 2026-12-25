"""Dense checkpoint sensitivity study, single CPU worker with fixed groups."""
from collections import Counter,defaultdict
import time,os,json,random,re,sys
from pathlib import Path
from external_check.weights import FILES,check as verifyfile
from sprint.lock import ROOT
from sprint.design import make,seed,digest
from sprint.run import grid,sample,save
from sprint.frames import frames
from binding.design import draw,prompt
from binding.execution import layout,seeds
def stratum(f):return f['style'],f['a']>f['b'],f['a']%10+f['b']%10>=10
def sample48():
 groups=defaultdict(list)
 for f in make(186003)[24:]:groups[stratum(f)].append(f)
 rng=random.Random(938412)
 return [f for k in sorted(groups) for f in rng.sample(groups[k],4)]
def readouts(pairs):
 return [dict(id=q['id']+'/'+mode,mode=mode,prompt=prompt(q,pairs[q['id']],mode),
              seed=seeds(q,'target',None)[0],force='') for q in draw() for mode in read_modes()]
def read_modes():return ['row.'+role+'.'+v for role in ['short','given'] for v in ['fwd','rev','mask0','mask1']]
def sources():
 data=json.loads((ROOT/'results/binding.json').read_text())
 db={(r['q'],r['name']):r['row']['text'] for r in data['entries']}
 return {q['id']:[db[q['id'],f'target-{i}'] for i in [0,1]] for q in draw()}
def cut(s):
 m=re.search(r'\r?\n|<\|im_end\|>|<\|endoftext\|>',s)
 return (s[:m.start()],True) if m else (s,False)
def lock():
 files=['external_check/'+k for k in ('weights.py','run.py','score.py','PROTOCOL.md')]
 files+=['sprint/'+k+'.py' for k in ('design','measure','frames','run','analysis','release')]
 files+=['binding/'+k+'.py' for k in ('design','execution','scoring')]+['research/requirements.lock','divergence/study.py','divergence/execution.py']
 return dict(files={k:digest((ROOT/k).read_bytes()) for k in files},families=[f['id'] for f in sample48()],calls=1824,batch=4)
def check():
 d=json.loads((ROOT/'external_check/lock.json').read_text());assert lock()==d;return digest(d)
def jobs():return grid(sample48(),['eq','fields'])+readouts(sources())
def encode(tok,s):
 return tok.apply_chat_template([dict(role='user',content=s)],tokenize=True,add_generation_prompt=True)
def blocks(tok,qs):
 z=defaultdict(list)
 for q in qs:z[q['mode'],len(encode(tok,q['prompt']))].append(q)
 rng=random.Random(88497);out=[]
 for pack in z.values():
  rng.shuffle(pack);out.extend(pack[i:i+4] for i in range(0,len(pack),4))
 rng.shuffle(out);return out
def layouts(tok):
 enc=lambda s:tok.encode(s,add_special_tokens=False)
 assert enc('0123456789')==list(range(15,25))
 plans=frames(enc)
 for mode in read_modes():plans[mode]=[x for _,x in layout(None,mode,enc)]
 assert len(plans['eq'])==len(plans['fields'])==17
 assert all(len(plans[m])==31 for m in read_modes())
 assert sum(a!=b for a,b in zip(plans['row.short.fwd'],plans['row.given.fwd']))==2
 return plans
def expression(s):
 m=re.fullmatch(r'(?:\s*\+\s*([0-9]{1,3})\s*=\s*([0-9]{1,3}))?\s*[.!]?',s.strip())
 return 'invalid' if not m else ([int(m[1]),int(m[2])] if m[1] else [])
def decode(model,tok,unit,plans):
 import torch
 start=time.monotonic();mode=unit[0]['mode'];frame=plans[mode];n=len(unit)
 ids=[encode(tok,j['prompt']) for j in unit];prefill=len(ids[0]);assert all(len(p)==prefill for p in ids)
 cache=None
 def forward():
  nonlocal cache
  out=model(input_ids=torch.tensor(ids,dtype=torch.long),past_key_values=cache,use_cache=True,logits_to_keep=1)
  cache=out.past_key_values
  return out.logits[:,-1,:].float()
 rngs=[random.Random(j['seed']) for j in unit];digits=['']*n
 for k in frame:
  if k is not None:
   for j,row in enumerate(ids):row.append(15+int(digits[j][int(k)]) if isinstance(k,str) else k)
   continue
  probs=torch.softmax(forward()[:,15:25]/.7,dim=-1).tolist();ids=[]
  for j,row in enumerate(probs):
   t=sample(row,rngs[j]);digits[j]+=str(t);ids.append([15+t])
 seconds=time.monotonic()-start
 tails=[[] for _ in unit];done=[False]*n
 if mode in ('eq','fields'):
  for _ in range(12):
   top=forward().argmax(-1).tolist();ids=[]
   for j,t in enumerate(top):
    if not done[j]:
     tails[j].append(t);done[j]=cut(tok.decode(tails[j],skip_special_tokens=False))[1]
    ids.append([tok.eos_token_id if done[j] else t])
   if all(done):break
 records=[]
 for j,r in enumerate(unit):
  s,ended=cut(tok.decode(tails[j],skip_special_tokens=False))
  expr=expression(s)
  records.append(dict(id=r['id'],digits=digits[j],expression=expr,ended=ended,count=len(tails[j])))
 return dict(records=records,out=len(frame),prefill=prefill,seconds=seconds,with_tail=time.monotonic()-start)
def calibration(model,tok):
 import torch
 prompts=[encode(tok,f'Add {a} and {b}.') for a,b in [(25,46),(34,39),(12,17),(58,17)]]
 def run(ids):
  z=model(input_ids=torch.tensor(ids),use_cache=True,logits_to_keep=1)
  y=model(input_ids=torch.tensor([[15+j] for j in range(len(ids))]),past_key_values=z.past_key_values,use_cache=True,logits_to_keep=1)
  return z.logits[:,-1],y.logits[:,-1]
 bat=run(prompts)
 out=[]
 for j,p in enumerate(prompts):
  ids=torch.tensor([p]);raw=model(input_ids=ids,use_cache=True,logits_to_keep=1)
  v=model(input_ids=torch.tensor([[15+j]]),past_key_values=raw.past_key_values,use_cache=True,logits_to_keep=1)
  for k,o in enumerate([raw,v]):
   a=o.logits[0,-1];b=bat[k][j]
   out.append([j,k,(a-b).abs().max().item(),a.argmax().item(),b.argmax().item(),a[15:25].argmax().item(),b[15:25].argmax().item()])
 assert all(v[2]<.1 and v[3]==v[4] and v[5]==v[6] for v in out),out
 return out
def launch(folder):
 import torch
 from transformers import AutoModelForCausalLM,AutoTokenizer
 version=check();torch.set_num_threads(1);torch.set_num_interop_threads(1)
 source=Path('cache/qwen')
 for f in FILES:assert verifyfile(source/f)
 folder.mkdir(exist_ok=True,parents=True)
 t=AutoTokenizer.from_pretrained(str(source),local_files_only=True,trust_remote_code=False)
 plans=layouts(t);qs=jobs();units=blocks(t,qs)
 m=AutoModelForCausalLM.from_pretrained(str(source),torch_dtype=torch.float32,local_files_only=True,trust_remote_code=False,attn_implementation='eager').eval()
 with torch.inference_mode():
  audit=calibration(m,t);print('calibrated',len(units),flush=True)
  meta=dict(version=version,grid=digest(qs),calibration=audit,plans=plans)
  path=folder/'meta.json'
  if path.exists():assert meta==json.loads(path.read_text())
  else:save(path,meta)
  for i,unit in enumerate(units):
   p=folder/f'q-{i:04d}.json'
   if not p.exists():
    rec=decode(m,t,unit,plans);save(p,dict(batch=rec,sha=digest(rec),version=version))
    if i%10==0:print(i,len(units),round(rec['with_tail'],2),flush=True)
    time.sleep(3*rec['with_tail'])
   obj=json.loads(p.read_text());assert obj['version']==version and obj['sha']==digest(obj['batch'])
   assert [r['id'] for r in obj['batch']['records']]==[q['id'] for q in unit]
if __name__=='__main__':launch(Path(sys.argv[1]))
