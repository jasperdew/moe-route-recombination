from model import *
import struct,json
from pathlib import Path
class Compact(Granite):
 def __init__(self):
  mx.set_cache_limit(96*1024*1024)
  self.t=Tokenizer.from_file('cache/model/tokenizer.json')
  self.w={}
  with open('cache/model/model.safetensors','rb') as f:
   n=struct.unpack('<Q',f.read(8))[0]
   meta=json.loads(f.read(n))
   for name,desc in meta.items():
    if name=='__metadata__':continue
    assert desc['dtype']=='BF16'
    f.seek(8+n+desc['data_offsets'][0])
    x=mx.array(np.fromfile(f,dtype='<u2',count=int(np.prod(desc['shape']))).reshape(desc['shape'])).view(mx.bfloat16).astype(mx.float16)
    if x.ndim==3:
     x=mx.quantize(x,group_size=64,bits=8)
    mx.eval(x);self.w[name]=x
  self.emb=self.w['model.embed_tokens.weight']
 def select(self,z,p,r,mild,j):
  return choose(z,p,seed(r,p,j) if r is not None and 1<=p<=96 else None,mild)
 def experts(self,a,ids,w):
  length=len(a)
  flat=ids.reshape(-1)
  if length>1:
   order=mx.argsort(flat);idx=flat[order];x=a[order//8,None,:]
  else:
   idx=flat;x=mx.broadcast_to(a,(8,1,1024))
  def dispatch(x,name):
   wt,s,b=w('block_sparse_moe.'+name+'_linear')
   return mx.gather_qmm(x,wt,s,b,rhs_indices=idx,group_size=64,bits=8,sorted_indices=False)
  y=dispatch(x,'input')
  b,c=mx.split(y,2,-1)
  y=dispatch((b*mx.sigmoid(b))*c,'output')
  if length>1:y=y[mx.argsort(order)]
  return y.reshape(length,8,1,1024)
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
   ids,gates=self.select(z,p,r,mild,j)
   y=self.experts(a,ids,w)
   h=h+0.22*(y.squeeze(-2)*gates.astype(a.dtype)[:,:,None]).sum(1)
   if trace is not None:
    ix=mx.argsort(-z,axis=-1)
    v9=mx.take_along_axis(z,ix[:,:9],-1)
    trace.append(dict(layer=j,pos=p,ids=ids.tolist(),weights=gates.tolist(),margin=(v9[:,7]-v9[:,8]).tolist(),local=ix[:,:8].tolist()))
  h=mx.fast.rms_norm(h[-1:],self.w['model.norm.weight'],1e-6)
  return (h@self.emb.T).astype(mx.float32)/6.
