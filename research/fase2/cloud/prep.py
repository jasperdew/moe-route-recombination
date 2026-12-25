from design import *
import math,csv
C=D/'cloud'
def prepare():
 import pyarrow.parquet as pq
 old=json.loads(Path('data/split.json').read_text())
 used={x['group'] for v in old.values() for x in v}|{x['group'] for x in json.loads(Path('data/heldout.json').read_text())}
 used.update(x['family'] for s in ('test','dev') for x in json.loads((D/f'data/{s}.json').read_text()))
 rows=pq.read_table('data/test.parquet').to_pylist();seq=list(range(len(rows)));rng=random.Random(437983);rng.shuffle(seq)
 v=[];keys={}
 for i in seq:
  q=rows[i]['question'];g=group(q)
  if g in used:continue
  used.add(g);k=f'test-{i}'
  v.append(dict(q=q,id=k,family=g,kind='gsm'))
  keys[k]=dict(gold=str(strict(rows[i]['answer'].rsplit('####',1)[1])))
  if len(v)==600:break
 assert len(v)==600
 for i in range(600):
  op=i%4;k=f'multi-{i}'
  while True:
   a,b,c,d,e,f=[rng.randrange(11,60) for j in range(6)]
   x=a*b+c;y=d*e-f;z=[x+y,x-y,x*y,2*x+y][op]
   if 0<y<x and z not in (a,b,c,d,e,f,x,y):break
  ask=['the total number of units','how many more units A has than B','the number of possible pairs with one unit from each','the total value if each unit of A is worth two dollars and each unit of B is worth one dollar'][op]
  q=f'Site A has {a} groups of {b} units plus {c} loose units. Site B initially had {d} groups of {e} units, then lost {f} units. Find {ask}.'
  v.append(dict(q=q,id=k,kind='multi',family=f'formula-{op}'))
  keys[k]=dict(A=x,B=y,gold=z,inputs=[a,b,c,d,e,f],op=op)
 rng.shuffle(v)
 return v,keys
def calls(n):return 2*n*(14+23)
def required(q,d):return math.ceil((1.959964*math.sqrt(q)+.841621*math.sqrt(q-d*d))**2/d**2)
def estimate(n,factor=1,provider='runpod'):
 with (C/'ecb.csv').open() as f:fx=float(list(csv.DictReader(f))[-1]['OBS_VALUE'])
 speed=[(300,18),(140,8)]
 per=[calls(n)*(300/a+96/b)/3600/factor*1.20 for a,b in speed]
 hours=sum(per)+4
 usd=hours*((2.89+150*.10/730) if provider=='runpod' else 3.79)
 return dict(provider=provider,n_per_task=n,calls_per_model=calls(n),speed_factor=factor,model_hours=per,hours=hours,usd=usd,fx=fx,euros=usd/fx,illustration_21pct=1.21*usd/fx)
if __name__=='__main__':
 v,k=prepare()
 for name,x in [('questions',v),('scoring',k)]:
  p=C/(name+'.json')
  if p.exists():assert json.loads(p.read_text())==x
  else:dump(p,x)
 dump(C/'cost.json',dict(scenarios=[estimate(n,f) for n in [60,600] for f in [2,1,.5]]+[estimate(600,1,'lambda')],power={str(q):required(q,.05) for q in [.05,.1,.2,.3]}))
