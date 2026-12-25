"""Descriptive, post hoc diagnostics. Do not treat calls as independent questions."""
from benchmark.check_release import *
from benchmark.score import paired
from benchmark.transfer import check,CASES
def load(name):
 return json.loads((ROOT/'results'/(name+'.json')).read_text())
def diagnostics(s):
 verify_outcome(s)
 change=[0,0];gain=[0,0];loss=[0,0];equations=[];cancellation=[]
 for q,r in zip(tasks(),s['records']):
  gold=truth(q);c=r['calls']
  for name,row in c.items():
   a,b,y=map(int,row['text'].split())
   equations.append((a,b,y))
   if name.endswith(('_by_source','_by_field','_conflict')) and y==sum(gold) and (a,b)!=gold:
    cancellation.append([q['id'],name,list(gold),[a,b],y])
  for i in [0,1]:
   o,t=(int(c[m+str(i+2)]['text'].split()[i]) for m in ['ordinary','target'])
   change[i]+=o!=t;gain[i]+=o!=gold[i] and t==gold[i];loss[i]+=o==gold[i] and t!=gold[i]
 calc=[sum(a+b==y for a,b,y in equations),len(equations),len(set((a,b) for a,b,y in equations))]
 copy=sum(int(row[f'{r}{j}']) in (a,b) for i,row in enumerate(s['control_outputs']) for j,(a,b) in enumerate(twins(21+2*i,54-i)) for r in range(2))
 return dict(arithmetic=calc,copy=copy,changed=change,repairs=gain,damage=loss,cancellation=cancellation,
             target_vs_fresh=paired([r['target']['by_source'] for r in s['rows']],[r['fresh'] for r in s['rows']]),
             logical_tokens={role:sum(r['calls']['ordinary1'][role]*3+r['calls']['target_by_field'][role] for r in s['records']) for role in ['padded','out']})
def transfer_summary(d):
 assert set(d)==set(map(str,CASES))
 rows=[]
 for k,r in d.items():
  scores=check(int(k),{name:v['digits'] for name,v in r['calls'].items()})
  assert scores==r['scores']
  assert len({(v['padded'],v['out']) for v in r['calls'].values()})==1
  rows.append(scores)
 return [sum(r['correct_of_eight'] for r in rows),sum(r['strict'] for r in rows)]
if __name__=='__main__':
 from benchmark.format_probe import analyze
 print(diagnostics(load('crossed')))
 print('Transfer hits and strict families',transfer_summary(load('transfer')))
 v=load('format');stats=analyze(v['records'])
 assert stats==v['summary']
 print('Format',stats)
 from benchmark.bridge import analyze as replay
 bridge=load('bridge');scores=replay(bridge['records'])
 assert scores==bridge['summary']
 print('Selected cases',scores)
