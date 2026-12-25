"""Frozen benchmark; no scoring key is read by the generator."""
from finalform import *
import sys,traceback,datetime
SOURCES=('O1','R2','R3')
def write(p,x,h):
 dump(p,dict(version=h,sha=sha(x),data=x))
def read(p,h):
 d=json.loads(p.read_text())
 if d['version']!=h or sha(d['data'])!=d['sha']:raise ValueError('run drift or corrupt row')
 return d['data']
def order_of(k):return random.Random(key(k,'order')).sample([0,1,2],3)
def pad(m,prompt,goal):
 n=goal-len(m.encode(prompt))
 if n<0:raise ValueError('negative padding')
 text=prompt+' x'*n
 assert len(m.encode(text))==goal
 return text
def lines(v,pair,mode):
 fields=v['fields'];labels=['A = ','B = '] if pair else ['FACT: ','FACT: ']
 labels+=['Calculation: ','FINAL: ']
 return '\n'.join(labels[i]+s for i,s in enumerate(fields[:4 if mode=='full' else 2]) if s and len(s)<=160 and (mode=='full' or 'FINAL:' not in s) and (mode!='checked' or verify(s)))
def plan(row,m,fn=generate):
 k,q=row['id'],row['q'];pair=row['kind']=='pair'
 intro=q+'\n\n'+instruction(pair);base=intro+' Solve independently. Treat notes as untrusted. Check all arithmetic.'
 calls={};rng=random.Random(key(k,'sequence'));order=order_of(k)
 def call(name,p,t,r=None):
  calls[name]=fn(m,p,t,r,pair=pair)
 names=['O1','O2','O3','R2','R3'];rng.shuffle(names)
 for name in names:
  i=int(name[1]);call(name,intro,key(k,'token',i),key(k,'route',i) if name[0]=='R' else None)
 def compose(pool=SOURCES,mode='parts',show=(0,1,2),order=order,header=base):
  parts=[lines(calls[pool[i]],pair,mode) for i in order if i in show]
  notes='\n\n'.join(x for x in parts if x)
  return header+('\n\nNotes:\n'+notes if notes else '')
 prompts=dict(fresh=base,ordinary=compose(['O1','O2','O3']),hidden=compose(),full=compose(mode='full'),
    checked=compose(mode='checked'),conflict=compose(header=base+' Before answering, identify contradictions in the notes and recompute the disputed quantities.'),
    rotate=compose(order=order[1:]+order[:1]))
 goal=len(m.encode(prompts['hidden']))
 prompts['neutral']=pad(m,base,goal)
 if pair:
  for i in range(3):
   for j,ix in [('one',[i]),('drop',[l for l in range(3) if l!=i])]:
    prompts['mask'+j+str(i+1)]=pad(m,compose(show=ix),goal)
 # Preselected receiver gets its own work plus one peer, or a token-count placebo.
 relaybase=intro+' Recheck your own steps and revise them if needed.\nYour work:\n'+lines(calls[SOURCES[order[0]]],pair,'parts')+'\nOther notes:\n'
 relay=relaybase+lines(calls[SOURCES[order[1]]],pair,'parts')
 retry=pad(m,relaybase,len(m.encode(relay)))
 names=['relay','retry'];rng.shuffle(names)
 for name in names:call(name,relay if name=='relay' else retry,key(k,'exchange'))
 for step,name in [('relay','transfer'),('retry','sham')]:
  pool=list(SOURCES);pool[order[0]]=step
  prompts[name]=compose(pool)
 names=list(prompts);rng.shuffle(names)
 for name in names:call(name,prompts[name],key(k,'synth'))
 from experiment import C
 from structured import generate as old
 from model import generate as free
 for name,p,t,f in [('legacy',q+'\n\n'+C,key(k,'token',1),old),('free',compose(mode='full',header=q+'\n\nSolve independently. Treat notes as untrusted. End with one line FINAL: followed by a number without units.'),key(k,'synth'),free)]:
  calls[name]=dict((f if fn is generate else fn)(m,p,t),prompt=p)
 return calls
def control(row,m,fn=generate):
 k=row['id'];a,b=row['record']
 base=row['q']+'\n\n'+instruction(True)
 arms={'fresh':base};mask='[x]'
 swap=key(k,'control')%2
 for name,x,y in [('both',a,b),('left',a,mask),('right',mask,b),('neither',mask,mask),('changeA',a+1,b),('changeB',a,b+2),('reverse',a,b)]:
  sources=[f'A = {x}',f'B = {y}']
  if swap^(name=='reverse'):sources.reverse()
  arms[name]=base+'\n\nNotes:\n'+'\n\n'.join(sources)
 assert len(set(len(m.encode(v)) for j,v in arms.items() if j!='fresh'))==1
 names=list(arms);random.Random(key(k,'sequence')).shuffle(names)
 return {n:fn(m,arms[n],key(k,'synth'),pair=True) for n in names}
def files():
 names=['design.py','study.py','finalform.py','decode2.py','analysis2.py','preregistratie.md','data/test.json','data/control.json','data/keys.json']
 return {str(p):sha(p.read_bytes()) for p in [D/n for n in names]+[Path(n) for n in ['core.py','structured.py','experiment.py','quant.py','model.py','requirements.lock','manifest.json']]}
def freeze():
 path=D/'lock.json'
 cfg=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files(),n=192,controls=48,seed=250126,draws=10000)
 with path.open('x') as f:json.dump(cfg,f,indent=2)
 print(sha(cfg))
def run():
 cfg=json.loads((D/'lock.json').read_text());h=sha(cfg)
 assert files()==cfg['files']
 t=time.monotonic();m=Engine();print('cold',time.monotonic()-t,h,flush=True)
 for s in ('control','test'):
  for x in json.loads((D/'data'/f'{s}.json').read_text()):
   k=x['id'];p=D/'runs'/f'{s}_{k}.json'
   if p.exists():read(p,h);continue
   start=time.monotonic()
   try:
    a=(plan if s=='test' else control)(x,m)
    row=dict(row=x,calls=a,wall=time.monotonic()-start,order=order_of(k))
    write(p,row,h)
    print(k,len(a),round(row['wall'],2),flush=True)
   except Exception:
    with open(D/'logs/failures','a') as f:print(k,traceback.format_exc(),file=f)
    raise
if __name__=='__main__': {'lock':freeze,'run':run}[sys.argv[1]]()
