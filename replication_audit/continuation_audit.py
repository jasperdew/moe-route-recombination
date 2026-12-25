"""Re-score the post hoc replay from numeric records using the audit implementation."""
import json,sys
from collections import Counter
if __package__:
 from . import confirmation_audit as ca
else:
 import confirmation_audit as ca
root=ca.ROOT
def classify(attempt,readout,gold):
 a,b,t=attempt
 if readout is not None and not (readout==t or 10*t<=readout<10*(t+1)):raise ValueError('prefix changed')
 return int(a+b>=100),int(a+b>=100 and readout==a+b),readout==a+b and readout!=gold
def audit():
 d=json.loads((root/'results/confirmation.json').read_text())
 ca.audit(d)
 lock=json.loads((root/'confirmation/lock-continuation.json').read_text())
 assert len(lock)==4 and all(ca.sha((root/k).read_bytes())==v for k,v in lock.items())
 entries={(t['q'],t['name']):t['row'] for t in d['entries']}
 data=json.loads((root/'results/continuation.json').read_text());obs={}
 assert len(data)==384
 for entry in data:
  row=entry['row'];k=row['id'],row['arm']+'-'+str(row['i'])
  assert entry['sha']==ca.sha(row) and entry['version']==ca.sha(lock) and row['source']==ca.sha(entries[k])
  assert 1<=row['count']<=6 and k not in obs
  obs[k]=row['readout']
 result=dict(seconds=sum(item['row']['seconds']+item['row']['extra'] for item in data))
 for arm in ['ordinary','target']:
  stats=Counter();left=[];right=[]
  for q in ca.questions():
   k=q['id'];gold=sum(q['a'][:2])+sum(q['b'][:2])
   def values(mode):return tuple(map(int,entries[k,arm+'-'+mode]['text'].split()))
   pair=[values(str(j)) for j in [0,1]]
   valid=True
   for j,attempt in enumerate(pair):
    t=obs[k,arm+'-'+str(j)]
    over,fix,ok=classify(attempt,t,gold)
    stats.update(overflow=over,fixed=fix,invalid=t is None)
    valid=valid and ok
   m=ca.metrics(q,pair,{mode:values(mode) for mode in ca.READS})
   u,v=valid and m['field_strict'],valid and m['row_strict']
   left.append(u);right.append(v)
   stats.update(opportunity=valid and m['opportunity'],field=u,row=v,
                selective=u and m['short_rule_exact'] and all(m[x] for x in ca.EDITS))
  result[arm]=dict(stats,comparison=ca.sa.paired(left,right))
 return result
if __name__=='__main__':
 result=audit()
 if len(sys.argv)>1:ca.sa.compare(json.loads(open(sys.argv[1]).read()),result)
 print(json.dumps(result,indent=2))
