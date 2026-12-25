from structured import *
from pathlib import Path
import json
m=fast_model()
x=m.encode('Compute 17 times 8 plus 9.')
a=[];b=[]
u=np.asarray(m.step(x,[],0,None,False,a))
base=m.experts
def direct(h,ids,w):
 def lin(x,kind):
  wt,s,bs=w('block_sparse_moe.'+kind+'_linear')
  return mx.gather_qmm(x,wt,s,bs,rhs_indices=ids.flatten(),group_size=64,bits=8)
 y=lin(mx.repeat(h,8,axis=0)[:,None,:],'input')
 f,g=mx.split(y,2,-1)
 return lin((f*mx.sigmoid(f))*g,'output').reshape(len(h),8,1,1024)
m.experts=direct
v=np.asarray(m.step(x,[],0,None,False,b))
d=dict(maxerr=float(abs(u-v).max()),cos=float((u*v).sum()/np.linalg.norm(u)/np.linalg.norm(v)),same_ids=all(i['ids']==j['ids'] for i,j in zip(a,b)))
print(d)
Path('logs/fast.json').write_text(json.dumps(d))
m.experts=base
from experiment import plan,synthetic
for k,row in plan('syn-0',synthetic(0)[0],m,generate,short=True).items():print(k,row['text'],row['seconds'],flush=True)
