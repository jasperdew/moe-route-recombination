from sprint.design import *
def frames(enc):
 out={}
 for name,sep in [('eq',' + '),('pipe',' | '),('word',' plus '),('minus',' - '),('fields','')]:
  pieces=['Sum = ',sep,' = '] if sep else ['A = ','\nB = ','\nSum = ']
  out[name]=[t for label in pieces for t in enc(label)+[None,None]]
 n=max(map(len,out.values()))
 z={name:[enc('\n')[0]]*(n-len(v))+v for name,v in out.items()}
 for alt in ('pipe','minus','word'):
  assert sum(a!=b for a,b in zip(z['eq'],z[alt]))==1
  assert [i for i,t in enumerate(z['eq']) if t is None]==[i for i,t in enumerate(z[alt]) if t is None]
 assert all(v[-2:]==[None,None] for v in z.values())
 return z
def clamps(key,n):
 seen=old()|{tuple(sorted(pair)) for f in make(key) for pair in pairs(f)}
 choices=[(a,b) for a in range(20,89) for b in range(10,a-9) if a+b<99 and (b,a) not in seen and a!=2*b]
 return random.Random(seed('clamp',key)).sample(choices,n)
