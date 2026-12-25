"""Reproducible, scored only after complete batches. No answer lookup in decoding."""
import os,time,sys,collections
from sprint.frames import *
MODES=['fields','eq','pipe','word']
def grid(fs,modes):
 out=[]
 for f in fs:
  for name,(p,_,_) in cells(f).items():
   for mode in modes:out.append(dict(id=f"{f['id']}/{name}/{mode}",prompt=p,seed=seed('draw',f['id']),mode=mode,force=''))
 return out
def challenge(key,n):
 out=[]
 for i,(a,b) in enumerate(clamps(key,n)):
  delta=-1 if a+b==98 else 1
  if a-b==10:delta=1
  for arm,src,opd,verb in [('base',a,a,'Add A and B.'),('request',a,a,'Subtract B from A.'),
           ('source',a+delta,a,'Add A and B.'),('written',a,a+delta,'Add A and B.'),('together',a+delta,a+delta,'Add A and B.')]:
   prompt=f'{verb} Use both numbers.\nA = {src}\nB = {b}'
   for mode in ['eq','minus','pipe','word'] if arm in ('base','request') else ['eq']:
    out.append(dict(id=f'{i}/{arm}/{mode}',prompt=prompt,seed=seed('clamp',i),mode=mode,force=f'{opd}{b}'))
 return out
def cut(s):
 m=re.search(r'\r?\n|<\|end_of_text\|>',s)
 return (s[:m.start()],True) if m else (s,False)
def sample(weights,rng):
 order=sorted(range(10),key=lambda j:-weights[j]);pool=[];w=0
 for j in order:
  pool.append(j);w+=weights[j]
  if w>=.95:break
 return rng.choices(pool,weights=[weights[j] for j in pool])[0]
def blocks(jobs,model,bsize):
 groups=collections.defaultdict(list)
 for r in jobs:groups[(r['mode'],len(model.encode(r['prompt'])))].append(r)
 rng=random.Random(582149);units=[]
 for z in groups.values():
  rng.shuffle(z)
  for i in range(0,len(z),bsize):units.append(z[i:i+bsize])
 rng.shuffle(units)
 return units
def decode(m,jobs,layouts):
 from sprint.engine import mx
 start=time.monotonic();n=len(jobs);cache=[];mode=jobs[0]['mode'];frame=layouts[mode]
 ids=[m.encode(t['prompt']) for t in jobs];prefill=len(ids[0]);assert all(len(p)==prefill for p in ids)
 rngs=[random.Random(t['seed']) for t in jobs];digits=['']*n;greedy=['']*n;raw=[[] for _ in jobs]
 for i in frame:
  if i is not None:
   for row in ids:row.append(i)
   continue
  z=m.forward(ids,cache)
  a=mx.softmax(z[:,34:44]/0.7,axis=-1);o=mx.argmax(z,axis=-1)
  mx.eval(a,o);ids=[]
  for j,(row,top) in enumerate(zip(a.tolist(),o.tolist())):
   selected=sample(row,rngs[j]);forced=jobs[j]['force']
   if len(digits[j])<len(forced):selected=int(forced[len(digits[j])])
   digits[j]+=str(selected);raw[j].append(top);ids.append([34+selected])
 elapsed=time.monotonic()-start
 # Prefix continuation is a separate uncensored greedy readout. Ignore post-stop output.
 tails=[[] for _ in jobs];done=[False]*n
 for _ in range(12):
  z=m.forward(ids,cache)
  tok=mx.argmax(z,axis=-1).tolist();ids=[]
  for j,t in enumerate(tok):
   if not done[j]:
    tails[j].append(t)
    done[j]=cut(m.decode(tails[j]))[1]
   ids.append([0 if done[j] else t])
  if all(done):break
 noextra=time.monotonic()-start
 records=[]
 for j,r in enumerate(jobs):
  tail,ended=cut(m.decode(tails[j]))
  records.append(dict(id=r['id'],digits=digits[j],tail=tail,ended=ended,next_ids=raw[j],tail_ids=tails[j]))
 return dict(records=records,batch=n,seconds=elapsed,with_tail=noextra,prefill=prefill,out=len(frame),peak=mx.get_peak_memory())
def setup(stage,key):
 fs=make(key)
 if stage=='dev':return grid(fs[:24],MODES)
 if stage=='main':return grid(fs[24:],['eq','fields'])
 if stage=='sign':return challenge(key,96)
 raise ValueError(stage)
def save(p,obj):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,sort_keys=True));t.replace(p)
def check_batch(item,unit,version):
 assert item['version']==version and digest(item['batch'])==item['sha']
 assert [z['id'] for z in item['batch']['records']]==[z['id'] for z in unit]
def launch(stage,folder):
 from sprint.lock import check
 from sprint.engine import Batch,mx
 spec=check(stage);version=digest(spec);jobs=setup(stage,spec['key'])
 m=Batch();layouts=frames(lambda s:m.t.encode(s,add_special_tokens=False).ids)
 assert m.decode(list(range(34,44)))=='0123456789' and m.decode([0])=='<|end_of_text|>'
 assert layouts==spec['frames']
 folder.mkdir(exist_ok=True,parents=True);units=blocks(jobs,m,spec['batch'])
 print('start',stage,len(jobs),len(units),version,flush=True)
 for i,unit in enumerate(units):
  p=folder/f'{i:05}.json'
  if p.exists():check_batch(json.loads(p.read_text()),unit,version);continue
  result=decode(m,unit,layouts)
  if result['peak']>2.9e9:raise SystemExit('memory ceiling')
  item=dict(version=version,sha=digest(result),batch=result)
  check_batch(item,unit,version);save(p,item)
  print(i,len(unit),round(result['with_tail'],2),result['peak'],flush=True)
  time.sleep(3*result['with_tail'])
if __name__=='__main__':launch(sys.argv[1],Path(sys.argv[2]))
