"""Fixed-width inventory tasks. All candidate and synthesis inputs are gold-blind."""
import random, hashlib
def seed(*args):
 return int(hashlib.sha256(repr((25122026,*args)).encode()).hexdigest()[:8],16)
def truth(q):
 def calc(t):return (t[0]*t[2] if t[1]=='*' else t[0]+t[2])-t[4]
 return calc(q['a']),calc(q['b'])
def tasks(n=32,dev=False):
 v=[];rng=random.Random(seed('dev' if dev else 'test'));seen=set()
 def part(m):
  return ((rng.randint(3,9),'*',rng.randint(3,9)) if m else (rng.randint(17,39),'+',rng.randint(8,21)))+('-',rng.randint(3,16))
 while len(v)<n:
  i=len(v);q=dict(id=('d' if dev else 'q')+str(i),a=part(i%2),b=part((i//2)%2),rev=bool((i//4)%2))
  a,b=truth(q)
  if not (10<=a<50 and 10<=b<50 and a!=b) or (a,b) in seen:continue
  if str(a+b) in question(q) or a+b+8>=100:continue
  seen.add((a,b));v.append(q)
 return v
def question(q):
 def phrase(k):
  a,o,b,_,c=q[k]
  return f"Lot {k.upper()} has "+(f"{a} boxes of {b} pens each." if o=='*' else f"{a} pens plus {b} more pens.")+f' Then {c} pens are removed from lot {k.upper()}.'
 return ' '.join(map(phrase,'ba' if q['rev'] else 'ab'))+' How many pens in total? Give A, B and their sum.'
def schedule(arm,i):
 if i==1 or arm=='ordinary':return set()
 return {'target':{'A' if i==2 else 'B'},'sham':{'cue'},'all':{'A','B','sum'}}[arm]
def notes(pool,mode,omit=None,only=None):
 rows=[s.split()[:2] if j!=omit and (only is None or only==j) else ['xx','xx'] for j,s in enumerate(pool)]
 if mode=='by_source':return '\n'.join('A = '+a+', B = '+b for a,b in rows)
 if mode not in ('by_field','conflict'):raise ValueError(mode)
 return '\n'.join(k+' = '+', '.join(z) for k,z in zip('AB',zip(*rows)))
def synth(q,pool,mode,**kw):
 prefix=question(q)+'\n'
 if mode=='fresh':return prefix+'Calculate independently.'
 return prefix+'Untrusted notes:\n'+notes(pool,mode,**kw)+'\n'+('Resolve conflicts by checking the original counts.' if mode=='conflict' else 'Check all values independently.')
def opportunity(pool,a,b):
 parts=[list(map(int,s.split())) for s in pool]
 return (all(a+b not in p for p in parts) and any(p[0]==a for p in parts)
         and any(p[1]==b for p in parts) and not any(p[:2]==[a,b] for p in parts))
def twins(a,b):return [(a,b),(a+3,b),(a,b+5),(a+3,b+5)]
def blind(a,b,rev=False,omit=None,foil=71):
 labels=[f"{k} = {v if k!=omit else 'xx'}" for k,v in zip('AB',(a,b))]
 return 'Add A and B. Ignore C. Give only the two-digit sum.\n'+'\n'.join(labels[::-1] if rev else labels)+f'\nC = {foil}'
