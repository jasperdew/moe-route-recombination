"""Granite 3.1 MoE 1B, batch 1, MLX. No weight quantization."""
import mlx.core as mx
import numpy as np,time
from core import seed
from tokenizers import Tokenizer
def choose(z,pos,key,mild=False):
 idx=mx.argsort(-z,axis=-1)
 if key is not None and 1<=pos<=96:
  k,n=(6,12) if mild else (5,32)
  tail=idx[:,k:n]
  noise=mx.random.gumbel(tail.shape,key=mx.random.key(key))
  order=mx.argsort(-(mx.take_along_axis(z,tail,-1)+noise),axis=-1)
  idx=mx.concatenate([idx[:,:k],mx.take_along_axis(tail,order[:,:8-k],-1)],-1)
 ids=idx[:,:8]
 return ids,mx.softmax(mx.take_along_axis(z,ids,-1),axis=-1)
class Granite:
 def __init__(self,dtype=mx.float32):
  self.t=Tokenizer.from_file('cache/model/tokenizer.json')
  self.w={k:v.astype(dtype) for k,v in mx.load('cache/model/model.safetensors').items()}
  mx.eval(list(self.w.values()))
  self.emb=self.w['model.embed_tokens.weight']
 def encode(self,q):
  return self.t.encode('<|start_of_role|>system<|end_of_role|>You are Granite, developed by IBM.<|end_of_text|>\n<|start_of_role|>user<|end_of_role|>'+q+'<|end_of_text|>\n<|start_of_role|>assistant<|end_of_role|>',add_special_tokens=False).ids
 def decode(self,ids):return self.t.decode(ids,skip_special_tokens=False)
 def step(self,x,cache,p,r,mild=False,trace=None):
  length=len(x)
  h=self.emb[mx.array(x)]*12.
  for j in range(24):
   def w(name):return self.w[f'model.layers.{j}.'+name+'.weight']
   def norm(x,name):return mx.fast.rms_norm(x,w(name),1e-6)
   a=norm(h,'input_layernorm')
   offset=cache[j][0].shape[2] if j<len(cache) else 0
   def proj(k):
    y=(a@w('self_attn.'+k+'_proj').T).reshape(1,length,-1,64).transpose(0,2,1,3)
    return y if k=='v' else mx.fast.rope(y,64,traditional=False,base=1500000.,scale=1.,offset=offset)
   q,k,v=map(proj,'qkv')
   if offset:
    k,v=[mx.concatenate([old,new],2) for old,new in zip(cache[j],(k,v))]
    cache[j]=(k,v)
   else:cache.append((k,v))
   y=mx.fast.scaled_dot_product_attention(q,k,v,scale=0.015625,mask='causal' if length>1 else None)
   h=h+0.22*(y.transpose(0,2,1,3).reshape(length,-1)@w('self_attn.o_proj').T)
   a=norm(h,'post_attention_layernorm')
   z=(a@w('block_sparse_moe.router.layer').T).astype(mx.float32)
   ids,gates=choose(z,p,seed(r,p,j) if r is not None and 1<=p<=96 else None,mild)
   def dispatch(x,name,lhs):
    return mx.gather_mm(x,w('block_sparse_moe.'+name+'_linear').swapaxes(-1,-2),lhs_indices=lhs,rhs_indices=ids)
   y=dispatch(a[:,None,:],'input',mx.arange(length)[:,None])
   b,c=mx.split(y,2,-1)
   y=dispatch((b*mx.sigmoid(b))*c,'output',mx.arange(length*8).reshape(length,8))
   h=h+0.22*(y.squeeze(-2)*gates.astype(a.dtype)[:,:,None]).sum(1)
   if trace is not None:
    ix=mx.argsort(-z,axis=-1)
    v9=mx.take_along_axis(z,ix[:,:9],-1)
    trace.append(dict(layer=j,pos=p,ids=ids.tolist(),weights=gates.tolist(),margin=(v9[:,7]-v9[:,8]).tolist(),local=ix[:,:8].tolist()))
  h=mx.fast.rms_norm(h[-1:],self.w['model.norm.weight'],1e-6)
  return (h@self.emb.T).astype(mx.float32)/6.
def generate(model,q,tok,route=None,limit=192,mild=False,greedy=False):
 start=time.perf_counter()
 x=model.encode(q);n=len(x);cache=[];ids=[]
 rng=np.random.default_rng(tok)
 for pos in range(limit):
  z=model.step(x,cache,pos,route,mild,None)[0]
  if greedy:i=int(mx.argmax(z).item())
  else:
   v=mx.softmax(z/0.7,axis=-1)
   order=mx.argsort(-v)
   cdf=mx.cumsum(v[order])
   idx=mx.minimum(mx.sum(cdf<0.95),len(v)-1)
   i=int(order[mx.sum(cdf<rng.random()*cdf[idx])].item())
  ids.append(i)
  if i==0:break
  x=[i]
 return dict(text=model.decode(ids[:-1] if i==0 else ids),tokens=ids,cut=i!=0,inp=n,out=len(ids),seconds=time.perf_counter()-start,route=route,token_seed=tok,peak=mx.get_peak_memory())
