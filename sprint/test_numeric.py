"""Small integration test, only when specifically run with the pinned cache."""
import json
from sprint.engine import Batch,mx
from quant import Compact
def check(m):
 p=[m.encode('Add 25 and 46.'),m.encode('Add 34 and 39.')]
 assert len(p[0])==len(p[1]);cache=[];old=[[],[]]
 results=[]
 for i,block in enumerate([p,[[4934,280,225]]*2,[[36],[37]]]):
  z=m.forward(block,cache)
  for j,ids in enumerate(block):
   ref=Compact.step(m,ids,old[j],0,None)[0]
   a,b=ref[34:44],z[j,34:44]
   err=float(mx.max(mx.abs(ref-z[j])).item())
   results.append([i,j,err,int(mx.argmax(a).item()),int(mx.argmax(b).item()),int(mx.argmax(ref).item()),int(mx.argmax(z[j]).item())])
 assert all(v[2]<0.1 and v[3]==v[4] and v[5]==v[6] for v in results),results
 return results
if __name__=='__main__':print(json.dumps(check(Batch())))
