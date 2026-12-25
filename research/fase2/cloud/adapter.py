"""Private per-block topk replacement for the two pinned HF implementations."""
import torch,transformers,inspect,types,hashlib
class Proxy:
 def __init__(self,parent,layer,block):
  self.parent=parent;self.layer=layer;self.block=block
 def __getattr__(self,key):return getattr(torch,key)
 def topk(self,p,k,dim=-1):
  ctx=self.parent
  assert k==8 and dim==-1 and p.shape[-1]==self.block.num_experts
  w,ids=torch.topk(p,k,dim=dim)
  base=ids
  if ctx.seed is not None and 1<=ctx.pos<=96:
   if len(p)!=1:raise ValueError('single cached token required')
   # Preserve native top-8 tie ordering. Fill ranks 9..32 without replacement.
   rest=p.clone().scatter_(1,ids,-1.).topk(24,dim=1).indices
   tail=torch.cat((ids[:,5:],rest),1)
   g=torch.Generator(device=p.device)
   g.manual_seed(int.from_bytes(hashlib.sha256(f'{ctx.seed}|{ctx.pos}|{self.layer}'.encode()).digest()[:8],'big'))
   z=self.z.float().gather(1,tail)
   noise=-torch.empty_like(z).exponential_(generator=g).log()
   ids=torch.cat((ids[:,:5],tail.gather(1,(z+noise).topk(3,dim=1).indices)),1)
   w=p.gather(1,ids)
  if ctx.trace and len(p)==1:
   mass=w.sum()
   ctx.records.append(dict(layer=self.layer,base=base[0].tolist(),ids=ids[0].tolist(),ranked=p[0].argsort(descending=True).tolist(),weights=(w[0]/mass if self.block.norm_topk_prob else w[0]).tolist(),mass=mass.item(),dispatch=[]))
  return w,ids
 def observe(self,module,args,out):self.z=out
 def called(self,i,args):
  if len(args[0]) and self.parent.records and self.parent.records[-1]['layer']==self.layer:self.parent.records[-1]['dispatch'].append(i)
class Intervention:
 def __init__(self,model,trace=False):
  if transformers.__version__!='4.55.4' or model.training:raise ValueError('Requires transformers 4.55.4 in eval mode')
  self.model=model;self.trace=trace;self.hooks=[];self.saved=[];self.set(None,0)
 def set(self,seed,pos):self.seed=seed;self.pos=pos;self.records=[]
 def __enter__(self):
  blocks=[x for x in self.model.modules() if type(x).__name__ in ('Qwen3MoeSparseMoeBlock','OlmoeSparseMoeBlock')]
  if not blocks or len(blocks)!=self.model.config.num_hidden_layers:raise ValueError('architecture')
  for b in blocks:
   f=b.forward.__func__
   if inspect.getsource(f).count('torch.topk(')!=1 or b.top_k!=8 or b.num_experts not in (64,128) or 'forward' in vars(b):raise ValueError('unsupported selection')
  try:
   for j,b in enumerate(blocks):
    proxy=Proxy(self,j,b);f=b.forward.__func__
    clone=types.FunctionType(f.__code__,dict(f.__globals__,torch=proxy),f.__name__,f.__defaults__,f.__closure__)
    b.forward=types.MethodType(clone,b);self.saved.append(b)
    self.hooks.append(b.gate.register_forward_hook(proxy.observe))
    if self.trace:
     for i,e in enumerate(b.experts):
      self.hooks.append(e.register_forward_pre_hook(lambda module,args,i=i,p=proxy:p.called(i,args)))
   return self
  except BaseException:self.__exit__();raise
 def __exit__(self,*args):
  for h in self.hooks:h.remove()
  for b in self.saved:del b.forward
  self.saved.clear();self.hooks.clear()
