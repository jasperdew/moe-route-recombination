"""Offline primary scoring. Incomplete runs cannot produce tables."""
import sys
from functools import lru_cache
from sprint.lock import check,ROOT
from sprint.run import challenge,setup,MODES,check_batch
from sprint.measure import *
from benchmark.cross import tasks,truth

@lru_cache(None)
def bounds(k,n):
 # Clopper-Pearson, 97.5% two-sided coverage for each marginal.
 def lower(x):
  if not x:return 0.
  lo,hi=0.,1.
  for _ in range(55):
   t=(lo+hi)/2
   p=sum(math.comb(n,i)*t**i*(1-t)**(n-i) for i in range(x,n+1))
   if p<.0125:lo=t
   else:hi=t
  return (lo+hi)/2
 return lower(k),1-lower(n-k)
def paired(a,b):
 z=contrast(a,b)
 w=bounds(z['wins'],z['n']);l=bounds(z['losses'],z['n'])
 z['ci']=[100*(w[0]-l[1]),100*(w[1]-l[0])]
 return z
def gate(diff):return sum(diff)>=3 and sum(d>0 for d in diff)>=2
def unpack(spec,obj):
 version=digest(spec)
 if obj['version']!=version:raise ValueError('version')
 jobs={r['id']:r for r in setup(spec['stage'],spec['key'])}
 rows={};timing={};inputs={}
 for chunk in obj['batches']:
  b=chunk['batch'];unit=[jobs[r['id']] for r in b['records']]
  check_batch(chunk,unit,version)
  assert len(unit)==b['batch']<=spec['batch'] and b['out']==17
  m=unit[0]['mode'];assert all(t['mode']==m for t in unit)
  stats=timing.setdefault(m,dict(calls=0,seconds=0,with_tail=0,peak=0,prompt_tokens=0,frame_tokens=0))
  stats['calls']+=len(unit);stats['peak']=max(stats['peak'],b['peak'])
  for k in ('seconds','with_tail'):stats[k]+=b[k]
  stats['prompt_tokens']+=len(unit)*b['prefill'];stats['frame_tokens']+=len(unit)*b['out']
  for r,q in zip(b['records'],unit):
   assert r['id'] not in rows and re.fullmatch('[0-9]{6}',r['digits'])
   assert r['digits'].startswith(q['force']) and len(r['next_ids'])==6 and 1<=len(r['tail_ids'])<=12
   assert inputs.setdefault(q['prompt'],b['prefill'])==b['prefill']
   rows[r['id']]=r
 if rows.keys()!=jobs.keys():raise ValueError('incomplete coverage')
 return rows,timing

def templates(rows,key,stage):
 fs=make(key)[:24] if stage=='dev' else make(key)[24:]
 modes=MODES if stage=='dev' else ['eq','fields']
 out={};scores={};acc={}
 for m in modes:
  v=[];agg=dict(ended=0,parsed=0,recovered=0,explicit_correct=0,copy_a_error=0,greedy_digit=0)
  for f in fs:
   sample={k:rows[f"{f['id']}/{k}/{m}"] for k in cells(f)}
   v.append(family(f,sample))
   for k,(_,a,b) in cells(f).items():
    if len(k)!=2:continue
    r=sample[k];s=r['digits'][4:];p=parse(s,r['tail'],r['ended'])
    agg['ended']+=int(r['ended']);agg['parsed']+=int(p is not None)
    agg['recovered']+=int(int(s)!=a+b and p==a+b)
    agg['explicit_correct']+=int(p==a+b and '+' in r['tail'])
    agg['copy_a_error']+=int(int(s)==a)
    agg['greedy_digit']+=int(34<=r['next_ids'][4]<44)
  scores[m]=v
  out[m]={k:sum(r[k] for r in v) for k in v[0]}
  out[m].update(agg)
 def cmp(k,indices):
  return paired(*[[scores[m][i][k] for i in indices] for m in ('eq','fields')])
 ix=list(range(len(fs)))
 c={k:cmp(k,ix) for k in ('strict','continued','crossed','complete')}
 styles=[cmp('strict',[i for i in ix if fs[i]['style']==j]) for j in range(3)]
 prior={tuple(sorted(truth(q))) for q in tasks()}
 clean=[i for i in ix if not prior.intersection(tuple(sorted(x)) for x in pairs(fs[i]))]
 return dict(modes=out,contrasts=c,styles=styles,without_inventory_gold=cmp('strict',clean),
             gate=gate([s['a']-s['b'] for s in styles]) if stage=='dev' else None)
def sign(rows,key):
 pairs0=challenge(key,96)
 order={r['id']:r for r in pairs0}
 out=dict(edit={},switch={},contrasts={})
 def get(i,arm,mode='eq'):
  k=f'{i}/{arm}/{mode}'
  s=rows[k]['digits'];assert s[:4]==order[k]['force']
  return int(s[4:])
 ix=range(96)
 operands=[(int(order[f'{i}/base/eq']['force'][:2]),int(order[f'{i}/base/eq']['force'][2:])) for i in ix]
 plus=[a+b for a,b in operands];minus=[a-b for a,b in operands]
 for arm in ('base','request'):
  out[arm]={}
  for mode in ('eq','minus','pipe','word'):
   ans=[get(i,arm,mode) for i in ix]
   ext=[parse(str(t).zfill(2),r['tail'],r['ended']) for t,r in zip(ans,[rows[f'{i}/{arm}/{mode}'] for i in ix])]
   out[arm][mode]={kind:sum(t==v for t,v in zip(actual,target)) for actual,prefix in [(ans,''),(ext,'continued_')] for kind,target in [(prefix+'sum',plus),(prefix+'diff',minus)]}
  out['switch'][arm]=sum(get(i,arm)==plus[i] and get(i,arm,'minus')==minus[i] for i in ix)
 for label,left,right,y in [('eq_pipe','eq','pipe',plus),('minus_eq','minus','eq',minus),('eq_word','eq','word',plus)]:
  out['contrasts'][label]=paired(*[[int(get(i,'base',m)==y[i]) for i in ix] for m in (left,right)])
 for arm in ('source','written','together'):
  v=dict(written=0,source=0,neither=0,agreement=0)
  for i,(a,b) in enumerate(operands):
   task=order[f'{i}/{arm}/eq'];t=get(i,arm)
   src=int(task['prompt'].split('A = ')[1].split()[0])+b
   wr=int(task['force'][:2])+b
   k='agreement' if src==wr==t else 'written' if t==wr else 'source' if t==src else 'neither'
   v[k]+=1
  out['edit'][arm]=v
 return out
def report(stage,folder=None):
 spec=check(stage);p=ROOT/'results'/f'sprint-{stage}.json'
 if folder is not None:
  obj=dict(version=digest(spec),batches=[json.loads(q.read_text()) for q in sorted(Path(folder).glob('*.json'))])
 else:obj=json.loads(p.read_text())
 rows,timing=unpack(spec,obj)
 ans=sign(rows,spec['key']) if stage=='sign' else templates(rows,spec['key'],stage)
 if folder is not None:
  with p.open('x') as out:json.dump(obj,out,separators=(',',':'),sort_keys=True);out.write('\n')
 return dict(stage=stage,n=len(rows),timing=timing,results=ans)
if __name__=='__main__':print(json.dumps(report(*sys.argv[1:]),indent=2,sort_keys=True))
