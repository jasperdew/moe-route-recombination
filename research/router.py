import torch
def unpack(out):
 order,_,gates,sizes,z=out
 ids=torch.arange(len(sizes)).repeat_interleave(torch.tensor(sizes))
 inv=order.argsort()
 return ids[inv].view(len(z),-1),gates[inv].view(len(z),-1)
def gating(g,x,pos,seed,mild=False):
 if not 1<=pos<=96:return g(x)
 z=g.layer(x).float()
 keep,n=(6,12) if mild else (5,32)
 v,i=z.topk(n)
 u=torch.rand(v[:,keep:].shape,generator=torch.Generator().manual_seed(seed))
 ix=(v[:,keep:]-(-u.log()).log()).topk(8-keep).indices
 ids=torch.cat([i[:,:keep],i[:,keep:].gather(1,ix)],1)
 w=z.gather(1,ids).softmax(1).type_as(x)
 order=ids.flatten().argsort()
 return order,order//8,w.flatten()[order],torch.bincount(ids.flatten(),minlength=32).tolist(),z
