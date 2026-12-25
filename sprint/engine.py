"""Preserve the exact scalar Compact backend. Groups only coordinate checkpoints."""
from quant import Compact,mx
class Batch(Compact):
 def forward(self,x,cache):
  if not cache:cache.extend([] for _ in x)
  assert len(x)==len(cache)
  out=[]
  for row,state in zip(x,cache):
   z=self.step(row,state,0,None)
   mx.eval(z)
   out.append(z)
  return mx.concatenate(out,axis=0)
