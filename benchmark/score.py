"""Paired, question-level outcomes. No scoring while a batch is incomplete."""
import json,sys,math,statistics
from pathlib import Path
from benchmark.cross import *
from benchmark.runner import ARMS,MODES
def indicators(pool,a,b):
 parts=[list(map(int,p.split())) for p in pool]
 coverage=any(p[0]==a for p in parts) and any(p[1]==b for p in parts)
 finals=[p[2] for p in parts]
 return dict(www=int(a+b not in finals),coverage=int(coverage),separate=int(coverage and not any(p[:2]==[a,b] for p in parts)),opportunity=int(opportunity(pool,a,b)),pass3=int(a+b in finals),repeat=int(len(set(finals)-{a+b})<sum(i!=a+b for i in finals)))
def control_result(v,i):
 gold=[x+y for x,y in twins(21+2*i,54-i)]
 ok=[[int(v[str(r)+str(j)]==val) for j,val in enumerate(gold)] for r in range(2)]
 return dict(base=ok[0][0],correct=sum(map(sum,ok)),quad=int(all(ok[0])),both=int(all(map(all,ok))),strict=int(all(map(all,ok)) and v['irrelevant']==gold[0] and v['A']!=gold[0] and v['B']!=gold[0]))
def paired(a,b):
 assert len(a)==len(b)>0
 w=sum(x>y for x,y in zip(a,b));l=sum(x<y for x,y in zip(a,b));n=w+l
 return dict(n=len(a),a=sum(a),b=sum(b),wins=w,losses=l,delta_pp=100*(w-l)/len(a),p=min(1.,2*sum(math.comb(n,i) for i in range(min(w,l)+1))/2**n))
def analyze(root):
 def get(k):return json.loads((root/(k+'.json')).read_text())
 assert all((root/(k+'.json')).exists() for k in [q['id'] for q in tasks()]+['control'+str(i) for i in range(12)])
 results=[];controls=[];costs=[];records=[]
 for i in range(12):
  c=get('control'+str(i));assert len(c)==11
  controls.append(control_result({k:int(t['text']) for k,t in c.items()},i));costs.extend(c.values())
 for q in tasks():
  v=get(q['id']);c=v['calls'];assert v['q']==json.loads(json.dumps(q)) and len(c)==22
  assert len({(x['padded'],x['out']) for k,x in c.items() if '_' in k or k=='fresh'})==1
  assert len({(x['padded'],x['out']) for k,x in c.items() if '_' not in k and k!='fresh'})==1
  a,b=truth(q);costs.extend(c.values())
  r=dict(id=q['id'],fresh=int(int(c['fresh']['text'].split()[-1])==a+b))
  for arm in ARMS:
   keys=['ordinary1',arm+'2',arm+'3'];pool=[c[k]['text'] for k in keys]
   for j,k in enumerate(keys,1):
    assert set(c[k]['stim'])==schedule(arm,j) and c[k]['seed']==seed(q['id'],'tokens',j)
   t=indicators(pool,a,b)
   for mode in MODES:
    name=arm+'_'+mode;assert c[name]['route'] is None and c[name]['seed']==c['fresh']['seed']
    t[mode]=int(int(c[name]['text'].split()[-1])==a+b)
    t[mode+'_ms']=round(1000*sum(c[k]['seconds'] for k in keys+[name]))
   t['both_parts']=sum(list(map(int,z.split()[:2]))==[a,b] for z in pool)
   t['part_hits']=sum(int(p)==g for s in pool for p,g in zip(s.split(),(a,b)))
   r[arm]=t
  results.append(r)
  records.append(dict(id=q['id'],order=v['order'],calls={k:{field:t[field] for field in ('text','padded','inp','out','seconds','stim','seed','route')} for k,t in c.items()}))
 def total(rows):return {k:sum(r[k] for r in rows) for k in rows[0]}
 summary=dict(arms={arm:total([r[arm] for r in results]) for arm in ARMS},control=total(controls),calls=len(costs),seconds=sum(c['seconds'] for c in costs),peak=max(c['peak'] for c in costs),fresh=sum(r['fresh'] for r in results))
 def comparison(a,x,b,y):return paired([r[a][x] for r in results],[r[b][y] for r in results])
 summary['primary']=comparison('target','opportunity','ordinary','opportunity')
 summary['secondary']={arm:{'field-source':comparison(arm,'by_field',arm,'by_source'),'conflict-field':comparison(arm,'conflict',arm,'by_field'),'field-ordinary':comparison(arm,'by_field','ordinary','by_field')} for arm in ARMS}
 summary['cases']={arm:[r['id'] for r in results if r[arm]['opportunity']] for arm in ARMS}
 return dict(summary=summary,rows=results,controls=controls,records=records,control_outputs=[{k:v['text'] for k,v in get('control'+str(i)).items()} for i in range(12)])
if __name__=='__main__':
 report=analyze(Path(sys.argv[1]));Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report['summary'],indent=2))
