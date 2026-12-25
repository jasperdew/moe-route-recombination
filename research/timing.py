from quant import *
import statistics
m=Compact()
prompt=m.encode('Compute the number of items sold if there are 8 boxes and each box contains 12 items.')
xs=m.t.encode('FACT: 8 boxes of 12 items equals 8*12.\nFACT: Each box contains 12 items.\nFINAL: 96').ids[:32]
assert len(xs)==32
def measure(r):
 cache=[]
 mx.eval(m.step(prompt,cache,0,None))
 t=time.perf_counter()
 for pos,i in enumerate(xs,1):mx.eval(m.step([i],cache,pos,r))
 return time.perf_counter()-t
measure(None);measure(123)
pairs=[]
for i in range(20):
 r=seed('overhead','router',i)
 a={k:measure(k) for k in ([r,None] if i%2 else [None,r])}
 pairs.append([a[None],a[r]])
d=dict(seconds=pairs,tokens=len(xs),median_delta_ms=statistics.median((y-x)*1000 for x,y in pairs),relative=sum(y for x,y in pairs)/sum(x for x,y in pairs)-1)
Path('logs/overhead.json').write_text(json.dumps(d,indent=2))
