"""Finite two-digit tasks. Family generation has no model dependency."""
import random,re,json,hashlib
from pathlib import Path
from benchmark.format_probe import PAIRS
from benchmark.cross import twins
def digest(b):return hashlib.sha256(b if isinstance(b,bytes) else json.dumps(b,sort_keys=True).encode()).hexdigest()
def seed(*args):return int(digest([271828,*args])[:8],16)
def old():
 prior=json.loads((Path(__file__).resolve().parents[1]/"results/crossed.json").read_text())
 inventory={tuple(sorted(map(int,c["text"].split()[:2]))) for r in prior["records"] for c in r["calls"].values()}
 return inventory|{tuple(sorted(z)) for x,y in PAIRS+[(21+2*i,54-i) for i in range(12)] for z in twins(x,y)}
def pairs(f):
 a,b=f['a'],f['b'];x,y=f['x'],f['y']
 return [(a,b),(x,b),(a,y),(x,y)]
def make(key):
 r=random.Random(key);seen=old();out=[]
 for n in (24,192):
  strata=[(i%3,(i//3)%2,(i//6)%2) for i in range(n)]
  r.shuffle(strata)
  for style,carry,order in strata:
   for _ in range(300000):
    a,b,x,y=r.sample(range(10,89),4)
    if int(a>b)!=order or int(a%10+b%10>=10)!=carry:continue
    f=dict(id=len(out),style=style,a=a,b=b,x=x,y=y)
    p=pairs(f);k={tuple(sorted(v)) for v in p}
    if len(k)<4 or k&seen or max(i+j for i,j in p)>=99 or len({i+j for i,j in p})!=4:continue
    out.append(f);seen.update(k);break
   else:raise ValueError('infeasible draw')
 return out
STYLES=['Add A and B. Ignore C. Show both values and their sum.',
        'Find the sum of A and B. You may show the two values. Disregard C.',
        'Compute A plus B. Include the two numbers and the total. Do not use C.']
def cells(f):
 def entry(a,b,rev=False,omit=None,foil=99):
  z=[k+' = '+(str(t) if omit!=k else 'xx') for k,t in zip('AB',(a,b))]
  return STYLES[f['style']]+'\n'+'\n'.join(z[::-1] if rev else z)+f'\nC = {foil}',a,b
 v={str(r)+str(j):entry(a,b,r) for j,(a,b) in enumerate(pairs(f)) for r in range(2)}
 v.update({k:entry(f['a'],f['b'],omit=k) for k in 'AB'})
 v['C']=entry(f['a'],f['b'],foil=98 if f['a']+f['b']!=98 else 97)
 return v
def parse(two,tail,ended=True):
 if not ended:return None
 line=(two+tail).strip()
 m=re.fullmatch(r'([0-9]{2})(?:\s*\+\s*([0-9]{1,3})\s*=\s*([0-9]{1,3}))?\s*[.!]?',line)
 if m:return int(m[3] or m[1])
