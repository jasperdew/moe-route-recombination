"""Granite's frozen Compact math with an explicit independent batch axis."""
from quant import Compact,mx
class Batch(Compact):
 def forward(self,x,cache):
  n,L=len(x),len(x[0]);assert all(len(row)==L for row in x)
  h=self.emb[mx.array(x)]*12.
  for j in range(24):
   def w(name):return self.w[f'model.layers.{j}.'+name+'.weight']
   def norm(x,name):return mx.fast.rms_norm(x,w(name),1e-6)
   a=norm(h,'input_layernorm')
   offset=cache[j][0].shape[2] if j<len(cache) else 0
   def proj(k):
    y=(a@w('self_attn.'+k+'_proj').T).reshape(n,L,-1,64).transpose(0,2,1,3)
    return y if k=='v' else mx.fast.rope(y,64,traditional=False,base=1500000.,scale=1.,offset=offset)
   q,k,v=map(proj,'qkv')
   if offset:
    k,v=[mx.concatenate([old,new],2) for old,new in zip(cache[j],(k,v))]
    cache[j]=(k,v)
   else:cache.append((k,v))
   y=mx.fast.scaled_dot_product_attention(q,k,v,scale=0.015625,mask='causal' if L>1 else None)
   h=h+0.22*(y.transpose(0,2,1,3).reshape(n,L,-1)@w('self_attn.o_proj').T)
   a=norm(h,'post_attention_layernorm').reshape(n*L,-1)
   z=(a@w('block_sparse_moe.router.layer').T).astype(mx.float32)
   ids,gates=self.select(z,0,None,False,j)
   y=self.experts(a,ids,w)
   h=h+0.22*(y.squeeze(-2)*gates.astype(a.dtype)[:,:,None]).sum(1).reshape(n,L,-1)
  h=mx.fast.rms_norm(h[:,-1,:],self.w['model.norm.weight'],1e-6)
  return (h@self.emb.T).astype(mx.float32)/6.
