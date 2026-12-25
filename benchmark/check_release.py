"""Portable integrity and outcome checks. No tensor packages required."""
import hashlib, json, statistics, math
from collections import Counter
from pathlib import Path
from benchmark.cross import tasks,truth,seed,schedule,twins
from benchmark.runner import ARMS,MODES
from benchmark.lock import ROOT

def check_review():
 rows=json.loads((ROOT/'results/review.json').read_text())
 assert len(rows)==len({r['slot'] for r in rows})==24
 c=Counter(r['grade'] for r in rows if r['last_split'])
 assert not any(r['grade']=='yes' and not r['last_split'] for r in rows)
 return tuple(c[k] for k in ('yes','ambiguous','no'))

def check_hashes(root,lines,names=None):
 if names is None:names={f'control{i}' for i in range(12)}|{q['id'] for q in tasks()}
 seen=set()
 for line in lines:
  word=line.split()
  if not word or word[0] not in names:continue
  if len(word)!=3 or word[0] in seen:raise ValueError('duplicate/incomplete row log')
  k,t,h=word
  if hashlib.sha256((root/(k+'.json')).read_bytes()).hexdigest()!=h:raise ValueError('row digest mismatch')
  seen.add(k)
 if names!=seen:raise ValueError('Incomplete series')
 return len(seen)

def verify_design():
 lock=json.loads((ROOT/'benchmark/lock.json').read_text())['inputs']
 assert hashlib.sha256(json.dumps(tasks(),sort_keys=True).encode()).hexdigest()==lock['questions_sha256']
 for name,h in lock['study'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,name
 for name,h in lock['inference'].items():assert hashlib.sha256((ROOT/'research'/name).read_bytes()).hexdigest()==h,name
 assert not ({truth(q) for q in tasks()} & {truth(tasks(6,True)[j]) for j in (0,2,3,5)})
 return True

def verify_outcome(data):
 if len(data['records'])!=32:raise ValueError('Expected 32 test records')
 assert len(data['control_outputs'])==12
 counts={arm:Counter() for arm in ARMS}
 for q,r in zip(tasks(),data['records']):
  assert r['id']==q['id'] and sorted(r['order'])==[0,1,2]
  c=r['calls']
  assert len(c)==22 and len({(t['padded'],t['out']) for k,t in c.items() if k!='fresh' and '_' not in k})==1
  assert len({(t['padded'],t['out']) for k,t in c.items() if k=='fresh' or '_' in k})==1
  assert c['target3']['text'][:2]==c['ordinary3']['text'][:2]
  a,b=truth(q);y=a+b
  for arm in ARMS:
   keys=['ordinary1',arm+'2',arm+'3'];v=[tuple(map(int,c[k]['text'].split())) for k in keys]
   for j,k in enumerate(keys,1):
    assert set(c[k]['stim'])==schedule(arm,j) and c[k]['seed']==seed(q['id'],'tokens',j)
    assert c[k]['route']==(seed(q['id'],'route',j) if c[k]['stim'] else None)
   cols=list(zip(*v))
   separate=a in cols[0] and b in cols[1] and (a,b) not in [p[:2] for p in v]
   counts[arm]['opportunity']+=int(separate and not any(y in col for col in cols))
   counts[arm]['www']+=int(y not in cols[2])
   counts[arm]['coverage']+=int(a in cols[0] and b in cols[1])
   for mode in MODES:
    t=c[arm+'_'+mode]
    assert t['route']==None and t['seed']==c['fresh']['seed']==seed(q['id'],'synth')
    counts[arm][mode]+=int(int(t['text'].split()[2])==y)
 for arm,row in counts.items():
  for k,v in row.items():assert v==data['summary']['arms'][arm][k],(arm,k,v)
 checks=Counter()
 for i,c in enumerate(data['control_outputs']):
  assert len(c)==11
  z=[75+i+d for d in (0,3,5,8)]
  v=[int(c[f'{r}{j}'])==t for r in range(2) for j,t in enumerate(z)]
  checks['correct']+=sum(v);checks['quad']+=all(v[:4]);checks['base']+=v[0];checks['both']+=all(v)
  checks['strict']+=all(v) and int(c['irrelevant'])==z[0] and all(int(c[k])!=z[0] for k in 'AB')
 assert dict(checks)==data['summary']['control']
 return counts

def dispatch(trace):
 assert trace['off_digit_error']==0
 out={}
 for tag in ('A','B','cue'):
  v=trace[tag];t=v['trace'];active=[x for x in t if x[2]]
  assert len(active)==48 and {x[1] for x in active}==set(range(24))
  assert all(len(set(ids))==8 and ids[:5]==local[:5] and (on or ids==local) and abs(sum(w)-1)<1e-5 for _,_,on,ids,local,w,_ in t)
  changed=sum(set(x[3])!=set(x[4]) for x in active)
  assert changed==v['changed'] and max(v['max_delta'])>0
  out[tag]=dict(changed=changed,active=48,max_logit_difference=max(v['max_delta']),positions=sorted({x[0] for x in active}))
 return out
if __name__=='__main__':
 verify_design()
 print('Review yes/ambiguous/no',check_review())
 data=json.loads((ROOT/'results/crossed.json').read_text())
 print(verify_outcome(data))
 print(dispatch(json.loads((ROOT/'results/replay.json').read_text())))
 print('Control',data['summary']['control'])
