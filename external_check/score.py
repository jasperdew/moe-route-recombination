"""Recompute the dense comparator using numeric fields only."""
from external_check.run import *
from sprint.analysis import paired
from sprint.measure import family,cells
from divergence.study import evaluate,truth
def one(q,pair,answers):
 z={}
 for label in ('short','given'):
  v={k:evaluate(q,pair,answers['row.'+label+'.'+k]) for k in ('fwd','rev','mask0','mask1')}
  z['opportunity']=v['fwd']['opportunity']
  z[label+'_strict']=v['fwd']['recovered'] and v['rev']['recovered'] and not (v['mask0']['total_correct'] or v['mask1']['total_correct'])
  z[label+'_exact']=v['fwd']['exact'];z[label+'_recovered']=v['fwd']['recovered']
 return z
def summarize(rows,pairs):
 assert len(rows)==1824 and len(pairs)==96
 stats={};totals={}
 for mode in ('eq','fields'):
  values=[]
  for f in sample48():
   obs={}
   for k in cells(f):
    r=rows[f"{f['id']}/{k}/{mode}"];e=r['expression']
    obs[k]=dict(r,tail='?' if e=='invalid' else (f' + {e[0]} = {e[1]}' if e else ''))
   values.append(family(f,obs))
  stats[mode]=values;totals[mode]={k:sum(r[k] for r in values) for k in values[0]}
 bridge=[]
 for q in draw():
  ans={}
  for k in read_modes():
   s=rows[q['id']+'/'+k]['digits'];ans[k]=' '.join([s[:2],s[2:4],s[4:]])
  bridge.append(one(q,pairs[q['id']],ans))
 return dict(totals=totals,contrasts={k:paired(*[[r[k] for r in stats[m]] for m in ['eq','fields']]) for k in ['strict','complete','continued']},
             readouts={k:sum(r[k] for r in bridge) for k in bridge[0]},
             strict=paired(*[[int(z[k+'_strict']) for z in bridge] for k in ['short','given']]))
def report(folder=None):
 path=ROOT/'results/dense.json'
 if folder:
  d=Path(folder);data=json.loads((d/'meta.json').read_text())
  data['batches']=[json.loads(p.read_text()) for p in sorted(d.glob('q-*.json'))]
 else:data=json.loads(path.read_text())
 qs=jobs();assert data['version']==check() and data['grid']==digest(qs)
 assert len(data['calibration'])==8 and all(v[2]<.1 and v[3]==v[4] and v[5]==v[6] for v in data['calibration'])
 index={q['id']:q for q in qs};obs={};cost=defaultdict(Counter);lens={}
 for item in data['batches']:
  b=item['batch'];assert item['version']==data['version'] and digest(b)==item['sha']
  modes=set()
  for r in b['records']:
   idx=r['id'];assert idx not in obs and re.fullmatch('[0-9]{6}',r['digits'])
   q=index[idx];mode=q['mode'];modes.add(mode)
   assert b['out']==len(data['plans'][mode])==(17 if mode in ('eq','fields') else 31)
   assert lens.setdefault(q['prompt'],b['prefill'])==b['prefill']
   obs[idx]=r
  assert len(modes)==1
  n=len(b['records']);group=mode if mode in ('eq','fields') else mode.split('.')[1]
  cost[group].update(calls=n,inp=n*b['prefill'],out=n*b['out'],seconds=b['seconds'],with_tail=b['with_tail'])
 assert obs.keys()==index.keys()
 for a,b in [('eq','fields'),('given','short')]:
  for key in ['calls','inp','out']:assert cost[a][key]==cost[b][key]
 result=summarize(obs,sources())
 if folder:
  with path.open('x') as out:json.dump(data,out,sort_keys=True,separators=(',',':'));out.write('\n')
 return dict(cost=cost,**result)
if __name__=='__main__':print(json.dumps(report(*sys.argv[1:]),indent=2,sort_keys=True))
