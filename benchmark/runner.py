"""Small non-contiguous MLX run. Execute from the original study working directory."""
import os,sys,subprocess,re,time,json,random,hashlib
from pathlib import Path
from benchmark.cross import *
ARMS=('ordinary','target','sham','all')
MODES=('by_source','by_field','conflict')
def frame(enc,blind_only,problem=None):
 out=[]
 for label,k in ([('Sum = ','sum')] if blind_only else [('Counts:\nA = ','A'),('\nB = ','B'),('\nSum = ','sum')]):
  if problem and k in ('A','B'):
   label+=' '.join(map(str,problem[k.lower()]))+' = '
  out.extend(('fixed',t) for t in enc(label))
  if problem and k=='sum':
   out.extend([('fixed','0'),('fixed','1')])
   out.extend(('fixed',t) for t in enc(' + '))
   out.extend([('fixed','2'),('fixed','3')])
   out.extend(('fixed',t) for t in enc(' = '))
  out.extend([(k,None)]*2)
 if not blind_only:
  assert out[2][1]!=None
  for i in [1,2]:out[i]=('cue',out[i][1])
 return out
def safe():
 mem=int(re.search(r'(\d+)%',subprocess.check_output(['memory_pressure','-Q'],text=True))[1])
 if mem<45 or os.getloadavg()[0]>7.5:raise SystemExit(f'Resource stop: free={mem}% load={os.getloadavg()[0]}')
 if time.monotonic()>deadline:raise SystemExit('Wall time limit')
def validate(k,d):
 if k.startswith('control'):
  if set(d)!=set('AB')|{'irrelevant'}|{f'{r}{j}' for r in range(2) for j in range(4)}:raise ValueError(k)
  if any(not re.fullmatch('[0-9]{2}',v['text']) for v in d.values()):raise ValueError(k)
 elif k.startswith('q'):
  if d['q']!=json.loads(json.dumps(tasks()[int(k[1:])])) or len(d['calls'])!=22:raise ValueError(k)
  if any(not re.fullmatch('[0-9]{2} [0-9]{2} [0-9]{2}',v['text']) for v in d['calls'].values()):raise ValueError(k)
def put(p,d):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(d,sort_keys=True));t.replace(p)
def invoke(prompt,fields,stim,token,route,width,forced=None,trace=False,problem=None):
 safe()
 start=time.monotonic()
 enc=lambda s:m.t.encode(s,add_special_tokens=False).ids
 prefix=m.encode(prompt);n=len(prefix)
 assert n<=width
 x=[203]*(width-n)+prefix
 cache=[];rng=random.Random(token);digits=[];tokens=[];changes=[];raw=[];zlist=[]
 for pos,(tag,i) in enumerate(frame(enc,fields,problem)):
  active=tag in stim
  tr=[] if trace else None
  z=m.step(x,cache,pos,route if active else None,False,tr)[0]
  if trace:
   assert len(tr)==24
   for r,actual in zip(tr,executed[-24:]):
    ids=r['ids'][-1];local=r['local'][-1]
    assert ids==actual and len(set(ids))==8 and local[:5]==ids[:5] and abs(sum(r['weights'][-1])-1)<1e-5
    assert active or ids==local
    changes.append([pos,r['layer'],active,ids,local,r['weights'][-1],r['margin'][-1]])
   zlist.append(z.tolist())
  if isinstance(i,str):i=34+int(digits[int(i)])
  if i is None:
   a=z[34:44];v=mx.softmax(a/0.7)
   weights=v.tolist();order=sorted(range(10),key=lambda j:-weights[j]);pool=[];w=0
   for j in order:
    pool.append(j);w+=weights[j]
    if w>=.95:break
   j=rng.choices(pool,weights=[weights[j] for j in pool])[0]
   if forced is not None:j=int(forced[len(digits)])
   i=34+j;digits.append(str(j));raw.append(weights)
  else:mx.eval(z)
  x=[i];tokens.append(i)
 seconds=time.monotonic()-start
 if mx.get_peak_memory()>2.9e9:raise SystemExit('Peak memory stop')
 time.sleep(3*seconds)
 text=' '.join(''.join(digits[i:i+2]) for i in range(0,len(digits),2))
 record=dict(text=text,inp=n,padded=width,out=len(tokens),seconds=seconds,peak=mx.get_peak_memory(),seed=token,route=route if stim else None,stim=sorted(stim),tokens=tokens,prob=raw)
 if trace:return record,changes,zlist
 return record
def run_item(q):
 k=q['id'];s=time.monotonic()
 calls={};pool={};jobs=[('ordinary',1)]+[(arm,i) for arm in ARMS for i in (2,3)]
 rng=random.Random(seed(k,'order'));rng.shuffle(jobs)
 for arm,i in jobs:
  calls[arm+str(i)]=invoke(question(q),False,schedule(arm,i),seed(k,'tokens',i),seed(k,'route',i),len(m.encode(question(q))),problem=q)
 order=rng.sample(range(3),3)
 prompts={'fresh':synth(q,[],'fresh')}
 for arm in ARMS:
  rows=[calls[key]['text'] for key in ['ordinary1',arm+'2',arm+'3']]
  pool[arm]=[rows[i] for i in order]
  for mode in MODES:prompts[arm+'_'+mode]=synth(q,pool[arm],mode)
 width=max(len(m.encode(t)) for t in prompts.values())
 for name in rng.sample(list(prompts),len(prompts)):
  calls[name]=invoke(prompts[name],False,set(),seed(k,'synth'),0,width,problem=q)
 return dict(q=q,calls=calls,order=order,wall=time.monotonic()-s)
def replay():
 global executed
 orig=m.experts;executed=[]
 def spy(h,ids,w):
  executed.append(ids[-1].tolist());return orig(h,ids,w)
 q=question(tasks(1,True)[0]);width=len(m.encode(q))
 def run(tags,trace=True):return invoke(q,False,tags,523,892,width,'224466',trace,problem=tasks(1,True)[0])
 baseline=run(set(),False)
 m.experts=spy;off,log,z=run(set())
 assert baseline['prob']==off['prob']
 out={'baseline':log,'off_digit_error':0}
 for tag in ('A','B','cue'):
  cur,t,raw=run({tag});dup,t2,raw2=run({tag})
  assert raw==raw2 and t==t2
  delta=[max(abs(a-b) for a,b in zip(ix,iy)) for ix,iy in zip(z,raw)]
  assert sum(r[2] for r in t)==48 and max(delta)>0 and any(r[3]!=r[4] for r in t)
  out[tag]=dict(trace=t,max_delta=delta,changed=sum(set(r[3])!=set(r[4]) for r in t))
 m.experts=orig
 return out
def control(i):
 a,b=21+2*i,54-i
 params={f'{r}{j}':blind(x,y,bool(r),foil=11) for r in range(2) for j,(x,y) in enumerate(twins(a,b))}
 params.update({k:blind(a,b,omit=k,foil=11) for k in 'AB'})
 params['irrelevant']=blind(a,b,foil=12)
 width=max(len(m.encode(p)) for p in params.values())
 rng=random.Random(seed(i,'order'))
 return {k:invoke(params[k],True,set(),seed(i,'sum'),0,width) for k in rng.sample(list(params),len(params))}
def launch():
 global deadline,m,mx
 deadline=time.monotonic()+float(os.environ.get('LIMIT',900))
 if sys.argv[1]=='test':
  from benchmark.lock import check
  check()
 safe()
 from quant import Compact
 import mlx.core as mx
 m=Compact()
 assert m.decode(list(range(34,44)))=='0123456789' and m.decode([203])=='\n'
 root=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=True)
 def job(key,fn):
  p=root/(key+'.json')
  if p.exists():
   validate(key,json.loads(p.read_text()))
   return
  t=time.monotonic();data=fn();validate(key,data);put(p,data)
  print(key,round(time.monotonic()-t,2),hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
 if sys.argv[1]=='probe':
  job('dispatch',replay)
  for j in (0,2,3,5):
   q=tasks(6,True)[j];k=q['id']
   job(k,lambda:{str(i):invoke(question(q),False,schedule('target',i),seed(k,'tokens',i),seed(k,'route',i),len(m.encode(question(q))),problem=q) for i in [1,2,3]})
 elif sys.argv[1]=='dev':
  job('dispatch',replay)
  job('dev',lambda:run_item(tasks(1,True)[0]))
 elif sys.argv[1]=='test':
  for i in range(12):job(f'control{i}',lambda:control(i))
  for q in tasks():job(q['id'],lambda:run_item(q))
 else:raise ValueError('unknown stage')
if __name__=='__main__':launch()
