from quant import *
q='Calculate 17 times 8 plus 9. End with FINAL: and the number.'
fixed=[225,35,36,32,203,225,38,32]
class Native(Compact):
 def select(self,z,p,r,mild,j):
  ids=mx.argsort(-z,axis=-1)[:,:8]
  return ids,mx.softmax(mx.take_along_axis(z,ids,-1),axis=-1)
m=Native()
def run(key):
 cache=[];trace=[];out=[]
 for p,x in enumerate([m.encode(q)]+[[i] for i in fixed]):
  out.append(np.asarray(m.step(x,cache,p,key,False,trace))[0])
 return np.stack(out),trace
a,h=run(None)
greedy=lambda:generate(m,q,1,limit=8,greedy=True)['tokens']
g=greedy()
m.__class__=Compact
b,t=run(None);gg=greedy()
info=dict(null_error=float(abs(a-b).max()),null_greedy=g==gg,null_ids=h==t,greedy=g)
ref=np.load('runs/hf.npy')
info.update(fp32_max=float(abs(a-ref).max()),fp32_cos=float(min((a*ref).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(ref,axis=1))),fp32_top1=int((ref.argmax(1)==a.argmax(1)).sum()))
traces=[h];changes=[];overlap=[]
for r in (7,11):
 d,tr=run(r)
 assert np.array_equal(a[0],d[0])
 changes.append(float(abs(d-a).max()))
 for j,(base,row) in enumerate(zip(h,tr)):
  row['overlap']=[len(set(x)&set(y))/8 for x,y in zip(base['ids'],row['ids'])]
  row['delta_logits_inf']=float(abs(d[row['pos']]-a[row['pos']]).max())
  assert all(x[:5]==y[:5] and len(set(x))==8 for x,y in zip(row['ids'],row['local']))
 overlap.append(float(np.mean([row['overlap'][0] for row in tr if row['pos']])))
 traces.append(tr)
info.update(impact=changes,overlap=overlap,peak=mx.get_peak_memory())
Path('runs/qtrace.json').write_text(json.dumps(traces))
Path('logs/qcheck.json').write_text(json.dumps(info,indent=2));print(info,flush=True)
print(generate(m,q,1,limit=32))
