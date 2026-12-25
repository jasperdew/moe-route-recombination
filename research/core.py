import re,ast,operator,json,hashlib,random
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
NUM=r'[+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?'
def number(s):
 if re.fullmatch(NUM,s.strip()):return Decimal(s.strip().replace(',',''))
def parse(t,cut=False):
 if cut or t.count('FINAL:')!=1:return
 m=re.fullmatch(r'FINAL:\s*('+NUM+')',t.strip().splitlines()[-1].strip())
 if m:return number(m[1])
def safe(s):
 if not re.fullmatch(r'[0-9+*/(). =-]{1,120}',s) or s.count('=')!=1:return False
 def ar(n):
  if isinstance(n,ast.Constant) and type(n.value) in (int,float):return Fraction(str(n.value))
  if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):return -ar(n.operand)
  if isinstance(n,ast.BinOp):return {ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}[type(n.op)](ar(n.left),ar(n.right))
  raise ValueError
 try:
  a,b=[ar(ast.parse(k.strip(),mode='eval').body) for k in s.split('=')]
  return a==b
 except (ArithmeticError,ValueError,KeyError,SyntaxError):return False
def facts(t,kind='',cut=False):
 a=parse(t,cut);out=[];left=180
 for i,l in enumerate(t.splitlines(),1):
  if not l.startswith('FACT:') or 'FINAL:' in l:continue
  s=l[5:].strip()
  if not s or len(s)>left:continue
  left-=len(s)
  if kind=='filter' and a is not None and a in map(number,re.findall(NUM,s)):continue
  if kind=='safe' and not safe(s):continue
  out.append((i,s))
  if len(out)==3:break
 return out
def matches(t,a,b):
 return {k for _,s in facts(t) for k,v in [('A',a),('B',b)] if (m:=re.fullmatch(k+r'\s*=\s*(?:[^=]*=\s*)*('+NUM+r')(?:\s+[a-zA-Z ]+)?\.?',s)) and number(m[1])==v}
def complement(ts,a,b):
 r=[matches(t,a,b) for t in ts]
 return set.union(*r)=={'A','B'} and all(len(x)<2 for x in r)
def digest(x):return hashlib.sha256(x if isinstance(x,bytes) else json.dumps(x,sort_keys=True).encode()).hexdigest()
def seed(q,r,i=0):return int(digest([1729,q,r,i])[:8],16)
def group(q):
 s=re.sub(r'\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|thousand)\b','0',q.lower())
 return digest(re.sub(r'[^a-z#]+',' ',re.sub(NUM,'#',s)).strip())[:20]
def split(tr,te):
 seen={g for _,g in te};out=[]
 for k,g in tr:
  if g not in seen:out.append(k);seen.add(g)
 return out
def save(p,obj,config):
 temp=p.with_suffix('.tmp')
 temp.write_text(json.dumps(dict(config=config,result=obj),ensure_ascii=False))
 temp.replace(p)
def read(p,config):
 d=json.loads(p.read_text())
 if d['config']!=config:raise ValueError('configuration changed')
 return d['result']
