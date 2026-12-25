"""Fresh task generator. No solver call is needed to render any prompt."""
from collections import Counter
import hashlib,json,random
def digest(x):
 b=x if isinstance(x,bytes) else json.dumps(x,sort_keys=True).encode()
 return hashlib.sha256(b).hexdigest()
def seed(*args):return int(digest([876529,*args])[:8],16)
def draw(n=128,split='test'):
 out=[]
 for kind in ['logic','plan','docs']:
  for j in range(n):
   key=f'{split}-{kind}-{j:03}';r=random.Random(seed(key))
   def unit():
    v=r.sample(range(1,10),9)
    if kind=='logic':
     s=v[:4];t=[v[0]]+v[4:7];r.shuffle(s);r.shuffle(t)
     return [s,t]
    if kind=='plan':
     while True:
      times=r.sample(range(1,10),5);threshold=r.randint(1,6)
      if sum(t>threshold for t in times)>=2 and min(times)<=threshold:return [times,threshold]
    return [r.sample(list('KLMN'),4),v[:4]]
   out.append(dict(id=key,kind=kind,data=[unit(),unit()],order=r.sample(range(3),3)))
 random.Random(seed('layout',split)).shuffle(out)
 return out
def truth(q):
 def solve(unit):
  s,t=unit
  if q['kind']=='logic':
   v=set(s)&set(t);assert len(v)==1
   return next(iter(v))
  if q['kind']=='plan':return min(k for k in s if k>t)
  return t['KLMN'.index(s[0])]
 return ''.join(str(solve(u)) for u in q['data'])
def change(q,j):
 """Edit the task, leaving the other target unchanged. Diagnostic, never used for selection."""
 z=json.loads(json.dumps(q));s,t=z['data'][j]
 if z['kind']=='logic':
  i=next(i for i,v in enumerate(t) if v in s)
  t[i]=next(v for v in s if v not in t)
 elif z['kind']=='plan':z['data'][j][1]=min(v for v in s if v>t)
 else:s[0],s[1]=s[1],s[0]
 return z
def problem(q,view=0):
 kind=q['kind']
 header={'logic':'For A and B, find the only digit common to the two lists.',
         'plan':'For A and B, choose the smallest available slot number strictly above the cutoff.',
         'docs':'Use both records. Find the room for each client A and B via their desk.'}[kind]
 if kind=='docs':
  links=[];directory=[]
  for j,(s,t) in enumerate(q['data']):
   keys=('KLMN','PQRS')[j]
   links.append('AB'[j]+' desk '+keys['KLMN'.index(s[0])])
   directory.extend(a+'='+str(b) for a,b in zip(keys,t))
  if view==1:links.reverse();directory.reverse()
  lines=['Registry: '+', '.join(links),'Desk to room: '+', '.join(directory)]
  if view==2:lines.reverse()
  return header+'\n'+'\n'.join(lines)
 lines=[]
 def seq(v):return ', '.join(map(str,v))
 for i,(s,t) in enumerate(q['data']):
  k='AB'[i]
  if kind=='logic':parts=[seq(s),seq(t)]
  elif kind=='plan':parts=['slots '+seq(s),'cutoff '+str(t)]
  else:raise ValueError(kind)
  if view==2:parts.reverse()
  lines.append(k+': '+' / '.join(parts))
 if view==1:lines.reverse()
 return header+'\n'+'\n'.join(lines)
def read(q,pool,mode='forward'):
 order=q['order'][::-1] if mode=='reverse' else q['order']
 pairs=[]
 for i in order:
  a,b=pool[i]
  if mode=='fresh' or mode==f'mask{i}':a=b='0'
  if mode=='swap':a,b=b,a
  pairs.append((a,b))
 extra='\n'.join(k+': '+', '.join(p[j] for p in pairs) for j,k in enumerate('AB'))
 return problem(q)+'\nUnverified guesses (0 means missing):\n'+extra+'\nCheck the problem yourself. Give A and B.'
def answer(x):return x+'\nGive A and B.'
