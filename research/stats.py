from core import *
import csv,math,numpy as np,sys
from collections import Counter,defaultdict
from experiment import synthetic
def vote(xs):
 c=Counter(x for x in xs if x!=None)
 return c.most_common(1)[0][0] if c else None
def code(x,a):return 'X' if x is None else 'C' if x==a else 'W'
def pair(rows,a,b):
 n=len(rows)
 if not n:return dict(n=0)
 table=[[0,0],[0,0]];groups=defaultdict(list)
 for r in rows:
  x,y=int(r[a]),int(r[b]);table[x][y]+=1;groups[r['group']].append(x-y)
 k=len(groups)
 w,l=table[1][0],table[0][1]
 p=None if k<n else min(1.,2*sum(math.comb(w+l,i) for i in range(min(w,l)+1))/2**(w+l))
 ci=None
 if k>=2:
  v=np.array([[sum(groups[g]),len(groups[g])] for g in sorted(groups)])
  rng=np.random.default_rng(1729)
  samples=np.concatenate([v[rng.integers(0,k,(500,k))].sum(1) for _ in range(20)])
  ci=np.percentile(100*samples[:,0]/samples[:,1],[2.5,97.5]).tolist()
  if ci[0]==ci[1]:ci=None
 return dict(n=n,groups=k,table=table,w=w,l=l,a=sum(table[1]),b=l+table[1][1],delta=100*(w-l)/n,ci=ci,p=p,low=k<30 or w+l<20 or not ci)
def power(dis,rate):
 if not rate:return dict(questions=None)
 d=max(.05,dis)
 rng=np.random.default_rng(1729)
 def sim(n):
  # Exact conditional rejection thresholds, two-sided binomial with p=1/2.
  t=rng.multinomial(n,[(d+.05)/2,(d-.05)/2,1-d],10000)
  m=t[:,0]+t[:,1]
  bounds={}
  for k in set(m.tolist()):
   total=0;z=-1
   for i in range(k//2+1):
    total+=math.comb(k,i)
    if 40*total>2**k:break
    z=i
   bounds[k]=z
  return float(np.mean(np.minimum(*t[:,:2].T)<=np.array([bounds[x] for x in m])))
 lo,hi=0,math.ceil(10*d/.0025)+80
 while hi-lo>10:
  mid=(lo+hi)//2
  if sim(mid)>=.80:hi=mid
  else:lo=mid
 return dict(questions=math.ceil(hi/rate),eligible=hi,discordance=d,rate=rate,power=sim(hi),planned_power=sim(round(300*rate)))
def replay():
 with open('refs/deltas.csv') as f:r=list(csv.DictReader(f))
 out={}
 for s in sorted({x['stratum'] for x in r}):
  v=np.array([float(x['delta']) for x in r if x['stratum']==s])
  out[s]=dict(n=len(v),avg=float(v.mean()),ci=np.percentile(np.random.default_rng(1729).choice(v,(10000,len(v))).mean(1),[2.5,97.5]).tolist())
 return out
def refs(stage):
 if stage=='smoke':return {f'syn-{i}':sum(synthetic(i)[1:]) for i in range(12)}
 import pyarrow.parquet as pq
 s='test' if stage=='test' else 'train'
 return {f'{s}-{i}':number(a.rsplit('####',1)[1]) for i,a in enumerate(pq.read_table(f'data/{s}.parquet',columns=['answer'])['answer'].to_pylist())}
def score(row,answer):
 assert answer is not None
 calls=row['calls'];r={k:row[k] for k in ['id','group','wall']}
 v={k:parse(x['text'],x['cut']) for k,x in calls.items()}
 r['values']={k:str(x) if x!=None else None for k,x in v.items()}
 r['answer']=str(answer)
 r['codes']={k:code(x,answer) for k,x in v.items()}
 r.update({k:int(a==answer) for k,a in v.items()})
 r['cost']={};r['facts']={};r['cut']=sum(a['cut'] for a in calls.values())
 def cost(name,ks):
  r['cost'][name]={u:sum(calls[k][u] for k in ks) for u in ['inp','out','seconds']}
 r['peak']=max(a['peak'] for a in calls.values())
 for src in 'ORPS':
  if src+'parts' not in calls:continue
  ks=['O1' if src=='R' else src+'1',src+'2',src+'3']
  pool=[v[k] for k in ks]
  r[src]=''.join(r['codes'][k] for k in ks)
  r[src+'first']=int(pool[0]==answer)
  r[src+'vote']=int(vote(pool)==answer)
  r[src+'pass']=int(answer in pool)
  r[src+'lost']=int(answer in pool and not r[src+'parts'])
  r[src+'repeat']=int(any(z>=2 for u,z in Counter(pool).items() if u!=None and u!=answer))
  for k in ks:
   x=calls[k];f=facts(x['text'],cut=x['cut'])
   r['facts'][k]=dict(lines=f,contains=len(f)-len(facts(x['text'],'filter',x['cut'])))
  cost(src+'parts',ks+[src+'parts'])
  if src=='R':
   for j in ('Fresh','Rfull','Ranswers','Rsingle','Rfilter','Rsafe','Rplacebo','Rneutral'):
    if j in calls:cost('R+Fresh' if j=='Fresh' else j,ks+[j])
 for k in ['Fresh','Rparts','Oparts','Rplacebo','O2','O3','R2','R3']:
  if k in calls:cost('only'+k,[k])
 if 'O4' in calls:
  ks=['O1','O2','O3','O4'];r['vote4']=int(vote([v[k] for k in ks])==answer);cost('vote4',ks)
 if r['id'].startswith('syn'):
  _,a,b=synthetic(int(r['id'][4:]))
  ts=[calls[k]['text'] for k in ['O1','R2','R3']]
  sources=[matches(x,a,b) for x in ts]
  r['sources']=[sorted(x) for x in sources]
  r['complement']=complement(ts,a,b) and r['R']=='WWW'
  r['mechanism']=bool(r['complement'] and r['Rparts'] and not r['Fresh'] and sum(map(bool,sources))==2 and all(not r[k+str(i)] for i,s in enumerate(sources,1) if s for k in ('drop','pad')))
 return r
def summary(rows):
 n=len(rows);www=[x for x in rows if x['R']=='WWW']
 nc=[x for x in rows if 'C' not in x['R']]
 y=pair(www,'Rparts','Fresh')
 out=dict(n=n,h1=y,net=(y.get('w',0)-y.get('l',0))/n,noC=pair(nc,'Rparts','Fresh'),xrecover=sum('X' in x['R'] and x['Rparts'] for x in nc),cost={},counts={},pools={},contrasts={},wall=sum(x['wall'] for x in rows),peak=max(x['peak'] for x in rows))
 if www:out['power']=power((y['w']+y['l'])/y['n'],len(www)/n)
 for j in rows[0]['codes']:
  out['counts'][j]=dict(Counter(x['codes'][j] for x in rows))
 for j in rows[0]['cost']:
  v=np.array([[x['cost'][j][u] for u in ['inp','out','seconds']] for x in rows])
  out['cost'][j]=[float(u) for u in [*v.mean(0),*np.percentile(v[:,2],[50,95])]]
 for j in 'ORPS':
  if j not in rows[0]:continue
  out['pools'][j]={name:sum(x[j+name] for x in rows) for name in ['first','vote','pass','lost','repeat','parts']}
  out['pools'][j].update(www=sum(x[j]=='WWW' for x in rows),valid=sum(3-x[j].count('X') for x in rows))
  if j!='R':out['contrasts']['joint'+j]=pair([x for x in www if x[j]=='WWW'],'Rparts',j+'parts')
 for j in ['Fresh','Oparts','Pparts','Sparts','vote4','Rfull','Rsingle','Rfilter','Ranswers','Rsafe','Rplacebo','Rneutral']:
  if j in rows[0]:
   out['contrasts'][j]=pair(rows,'Rparts',j)
   out['contrasts']['www'+j]=pair(www,'Rparts',j)
 f=[x['facts'][j] for x in rows for j in ('O1','R2','R3')]
 out.update(missing=sum(not x['lines'] for x in f),contains=sum(x['contains'] for x in f),lines=sum(len(x['lines']) for x in f),cut=sum(x['cut'] for x in rows),calls=sum(len(x['codes']) for x in rows))
 if 'mechanism' in rows[0]:out.update(complement=sum(x['complement'] for x in rows),mechanism=sum(x['mechanism'] for x in rows))
 return out
def analyse(stage):
 folder=Path('runs')/stage
 cfg=json.loads((folder/'config.json').read_text())
 assert digest(cfg['result'])==cfg['config']
 keys=refs(stage);rows=[]
 items=json.loads(Path('data/split.json').read_text())[stage]
 if stage=='test':
  from locked import validate
  items=json.loads(Path('data/heldout.json').read_text())
  validate(items,json.loads(Path('lock.json').read_text()))
  assert all((folder/(x['id']+'.json')).exists() for x in items)
 for item in items:
  k=item['id'];p=folder/(k+'.json')
  if not p.exists():continue
  obj=read(p,cfg['config']);assert all(obj[a]==b for a,b in item.items())
  rows.append(score(obj,keys[k]))
 assert len({x['id'] for x in rows})==len(rows)>0
 if stage=='test':assert len(rows)==json.loads(Path('lock.json').read_text())['n']
 result=summary(rows)
 if len(rows)>=10:result['first10']=sum(x['wall'] for x in rows[:10])
 Path('runs/'+stage+'.json').write_text(json.dumps(rows,indent=2))
 Path('logs/'+stage+'.json').write_text(json.dumps(result,indent=2))
 if 'Rfull' in rows[0]:
  with open('runs/'+stage+'.csv','w') as f:
   writer=csv.writer(f);writer.writerow('id,group,ordinary,routed,fresh,ordinary_parts,routed_parts,routed_full'.split(','))
   for x in rows:writer.writerow([x[k] for k in ['id','group','O','R','Fresh','Oparts','Rparts','Rfull']])
 print(stage,{k:v for k,v in result.items() if k not in ('cost','contrasts')})
if __name__=='__main__':
 for stage in sys.argv[1:]:analyse(stage)
