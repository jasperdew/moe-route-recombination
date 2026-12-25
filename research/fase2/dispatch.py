from finalform import *
def verify_dispatch(r,actual,on):
 ids=r['ids'];local=r['local']
 assert actual==ids and len(set(ids))==8 and ids[:5]==local[:5] and abs(sum(r['weights'])-1)<1e-5
 if not on or not 1<=r['pos']<=96:assert ids==local
 return set(ids)!=set(local)
def check():
 m=Engine();records=[];actual=[];original=m.experts
 def spy(a,ids,w):
  actual.append(ids[-1].tolist())
  return original(a,ids,w)
 def replay(route,spy_on):
  m.experts=spy if spy_on else original
  cache=[];logits=[];history=[]
  prompt=m.encode('Compute 17 times 8 plus 9.')
  # same 97 input tokens in every condition, including positions after switch-off
  ids=(m.t.encode('17 * 8 = 136. Check the calculation. ',add_special_tokens=False).ids*12)[:97]
  for pos,x in enumerate([prompt]+[[i] for i in ids]):
   actual.clear();tr=[]
   z=np.asarray(m.step(x,cache,pos,route,False,tr if spy_on else None)[0])
   logits.append(z)
   if spy_on:
    assert len(tr)==len(actual)==24
    for a,r in zip(actual,tr):
     t=dict(layer=r['layer'],pos=pos,**{k:r[k][-1] for k in ('local','weights','ids','margin')})
     t.update(actual=a,changed=verify_dispatch(t,a,route is not None));history.append(t)
  assert len(logits)==98
  return np.stack(logits),history
 baseline,_=replay(None,False)
 off,old=replay(None,True);assert np.array_equal(off,baseline)
 result={'null_error':float(np.max(abs(baseline-off))),'comparisons':[]}
 records.append(old)
 for s in [12341,93719]:
  a,r=replay(s,True);b,v=replay(s,True)
  assert r==v and np.array_equal(a,b) and np.array_equal(a[0],off[0])
  assert any(t['changed'] for t in r) and np.max(abs(a[1]-off[1]))>0
  records.append(r);result['comparisons'].append(dict(seed=s,active=96*24,changed=sum(t['changed'] for t in r),delta=np.max(abs(a-off),axis=-1).tolist(),argmax_changed=int((a.argmax(1)!=off.argmax(1)).sum()),post96=sum(t['changed'] for t in r if t['pos']>96)))
 dump(D/'results/dispatch.json',result);dump(D/'results/layers.json',records)
 print(result['null_error'],[(x['active'],x['changed'],x['post96']) for x in result['comparisons']])
if __name__=='__main__':check()
