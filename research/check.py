from core import *
import numpy as np,time,sys
q='Calculate 17 times 8 plus 9. End with FINAL: and the number.'
fixed=[225,35,36,32,203,225,38,32]
if sys.argv[1]=='torch':
 import torch,router,inspect
 from transformers import AutoModelForCausalLM,AutoTokenizer
 torch.set_num_threads(2)
 model=AutoModelForCausalLM.from_pretrained('cache/model',torch_dtype=torch.float32,attn_implementation='eager').eval()
 t=AutoTokenizer.from_pretrained('cache/model')
 x=t.apply_chat_template([dict(role='system',content='You are Granite, developed by IBM.'),dict(role='user',content=q)],add_generation_prompt=True)
 gates=[l.block_sparse_moe.router for l in model.model.layers]
 file=Path(inspect.getfile(type(gates[0])))
 info=dict(path=str(file),sha=digest(file.read_bytes()),params=sum(p.numel() for p in model.parameters()),ids=x)
 hist=[]
 def hook(j):
  def f(mod,args,out):
   ids,w=router.unpack(out)
   hist.append([j,ids.tolist(),w.tolist()])
  return f
 def wrap(g,j):
  raw=g.forward
  def f(h):
   if not mode or pos==0:return raw(h)
   return router.gating(g,h,pos,seed(7,pos,j))
  return f
 def run():
  global pos
  hist.clear();logits=[];cache=None
  for pos,z in enumerate([x]+[[a] for a in fixed]):
   y=model(torch.tensor([z]),past_key_values=cache,use_cache=True,logits_to_keep=1)
   cache=y.past_key_values;logits.append(y.logits[0,-1].numpy().copy())
  return np.stack(logits),hist.copy()
 with torch.inference_mode():
  for j,g in enumerate(gates):g.register_forward_hook(hook(j))
  a,ha=run()
  greedy=lambda:model.generate(torch.tensor([x]),max_new_tokens=8,do_sample=False)[0,len(x):].tolist()
  orig=greedy()
  mode=False
  for j,g in enumerate(gates):g.forward=wrap(g,j)
  b,hb=run()
  info.update(hf_null=float(abs(a-b).max()),hf_same_ids=ha==hb,hf_greedy=orig,hf_null_greedy=orig==greedy())
  mode=True
  c,hc=run()
  info.update(hf_changed=float(abs(a-c).max()))
  np.save('runs/hf.npy',a)
  Path('runs/hf.json').write_text(json.dumps([ha,hb,hc]))
  Path('logs/hf.json').write_text(json.dumps(info))
  print(info)
else:
 from model import *
 info=json.loads(Path('logs/hf.json').read_text())
 ref=np.load('runs/hf.npy')
 m=Granite()
 assert m.encode(q)==info['ids']
 def run(r,record=True):
  cache=[];trace=[];out=[]
  for p,x in enumerate([m.encode(q)]+[[i] for i in fixed]):
   out.append(np.asarray(m.step(x,cache,p,r,False,trace if record else None))[0])
  return np.stack(out),trace
 a,h=run(None)
 b,t=run(None,False)
 c,u=run(None)
 g=generate(m,q,1,limit=8,greedy=True)['tokens']
 info.update(mlx_max=float(abs(a-ref).max()),mlx_cos=float(min((a*ref).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(ref,axis=1))),mlx_same_ids=h==u and np.array_equal(a,b) and np.array_equal(a,c),same_greedy=g==info['hf_greedy'] and info['hf_null_greedy'],mlx_greedy=g)
 traces=[h];changes=[];overlap=[]
 for r in (7,11):
  d,tr=run(r)
  assert np.array_equal(a[0],d[0])
  changes.append(float(abs(d-a).max()))
  for j,(base,row) in enumerate(zip(h,tr)):
   row['overlap']=[len(set(x)&set(y))/8 for x,y in zip(base['ids'],row['ids'])]
   row['delta_logits_inf']=float(abs(d[row['pos']]-a[row['pos']]).max())
   assert all(x[:5]==y[:5] and len(set(x))==8 for x,y in zip(row['ids'],row['local']))
  overlap.append(float(np.mean([row['overlap'][0] for row in tr if row['pos']])))
  traces.append(tr)
 info.update(intervention=changes,overlap=overlap)
 Path('runs/trace.json').write_text(json.dumps(traces))
 Path('logs/control.json').write_text(json.dumps(info,indent=2));print(info)
