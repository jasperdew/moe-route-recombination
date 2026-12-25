from quant import Compact as fast_model
from model import *
import re
class Schema:
 def __init__(self,t,syn):
  self.t=t;self.syn=syn;self.ids=[];self.done=False;self.line=-1
  self.new()
 def new(self):
  self.line+=1;self.val=[]
  label=['FACT: A=','FACT: B=','FINAL: '] if self.syn else ['FACT: ','FACT: ','FINAL: ']
  self.prefix=self.t.encode(label[self.line]).ids
 def allowed(self):
  if self.prefix:return [self.prefix[0]]
  if self.line<2:return None
  s=self.t.decode(self.val)
  out=list(range(34,44))
  if not s:out+=[31]
  if s and s[-1].isdigit():
   if '.' not in s:out.append(32)
   out.append(0 if self.line==2 else 203)
  return out
 def accept(self,i):
  self.ids.append(i)
  if self.prefix:
   assert i==self.prefix.pop(0)
  elif i==0:self.done=True
  elif i==203:self.new()
  else:self.val.append(i)
 def text(self):return self.t.decode(self.ids,skip_special_tokens=False).removesuffix('<|end_of_text|>')
def generate(model,q,tok,route=None,limit=192,mild=False):
 start=time.perf_counter()
 x=model.encode(q);n=len(x);cache=[]
 rng=np.random.default_rng(tok)
 s=Schema(model.t,'Report the red and blue counts' in q)
 forced=0
 for p in range(limit):
  z=model.step(x,cache,p,route,mild,None)[0]
  allowed=s.allowed()
  if allowed is not None and len(allowed)==1:
   i=allowed[0];forced+=1;mx.eval(z)
  else:
   stop=0 if s.line==2 else 203
   open_stop=allowed is not None and stop in allowed
   if allowed is not None and not open_stop:z=z[mx.array(allowed)]
   v=mx.softmax(z/0.7,axis=-1)
   order=mx.argsort(-v)
   cdf=mx.cumsum(v[order])
   idx=mx.minimum(mx.sum(cdf<0.95),len(v)-1)
   i=int(order[mx.sum(cdf<rng.random()*cdf[idx])].item())
   if open_stop:
    if i not in allowed:i=stop
   elif allowed is not None:i=allowed[i]
   elif i==0 or '\n' in model.t.decode([i],skip_special_tokens=False):i=203
  s.accept(i)
  if s.done:break
  x=[i]
 return dict(text=s.text(),tokens=s.ids,cut=not s.done,inp=n,out=len(s.ids),seconds=time.perf_counter()-start,route=route,token_seed=tok,peak=mx.get_peak_memory(),forced=forced)
