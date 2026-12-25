"""Generate the public questions and the separate private scoring key."""
import re,json,hashlib,random,ast,operator
from pathlib import Path
from decimal import Decimal
from fractions import Fraction
from core import group
D=Path('fase2')
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else json.dumps(x,sort_keys=True).encode()).hexdigest()
def key(*xs):return int(sha([250126,*xs])[:8],16)
def dump(p,d):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2,ensure_ascii=False));t.replace(p)
num=r'[+-]?(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?'
def strict(s):
 if re.fullmatch(num,s.strip()):return Decimal(s.strip().replace(',',''))
def last(s):
 # Secondary explicit answer on the right, no search through prose.
 v=s.split('=')[-1].strip()
 if not v or ('=' in s and not s.split('=')[-2].strip()):return
 return strict(v.removeprefix('$').rstrip('.').strip()) if not v.endswith('..') else None
def verify(s):
 s=s.replace('×','*').replace('÷','/').replace('−','-')
 if not re.fullmatch(r'[-+/*()0-9. =]{3,100}',s) or s.count('=')!=1 or re.search('[0-9]{13}',s):return False
 def ar(node):
  if isinstance(node,ast.Constant) and type(node.value) in (float,int):return Fraction(str(node.value))
  if isinstance(node,ast.BinOp):return {ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}[type(node.op)](ar(node.left),ar(node.right))
  if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):return -ar(node.operand)
  raise ValueError
 a,b=s.split('=')
 try:
  e=ast.parse(a.strip(),mode='eval').body
  return isinstance(e,ast.BinOp) and strict(b)!=None and ar(e)==Fraction(strict(b))
 except (ValueError,KeyError,ArithmeticError,SyntaxError):return False
# Distinct contexts with two labelled stocks and a common sum.
templates=[
 ('bookshop','books','boxes','stacks'),('hotel','towels','rooms','carts'),('farm','eggs','trays','baskets'),
 ('museum','tickets','bundles','envelopes'),('garage','bolts','bags','bins'),('cafe','cups','shelves','cases'),
 ('library','magazines','racks','tables'),('nursery','plants','rows','trays'),('bakery','rolls','baskets','trays'),
 ('school','pencils','boxes','desks'),('warehouse','lamps','crates','pallets'),('studio','beads','jars','bags'),
 ('factory','buttons','packs','cartons'),('kiosk','postcards','racks','boxes')]
def build():
 import pyarrow.parquet as pq
 old=json.loads(Path('data/split.json').read_text())
 used={x['group'] for v in old.values() for x in v}|{x['group'] for x in json.loads(Path('data/heldout.json').read_text())}
 items={'dev':[],'test':[],'control':[]};keys={}
 for sp,stage,n in [('train','dev',8),('test','test',96)]:
  rows=pq.read_table(f'data/{sp}.parquet').to_pylist();seq=list(range(len(rows)));random.Random(key(sp)).shuffle(seq)
  for i in seq:
   q=rows[i]['question'];g=group(q)
   if g in used:continue
   used.add(g);k=f'{sp}-{i}'
   items[stage].append(dict(id=k,kind='gsm',family=g,q=q))
   gold=strict(rows[i]['answer'].rsplit('####',1)[1]);assert gold is not None
   keys[k]=dict(gold=str(gold))
   if len(items[stage])==n:break
 seen=set()
 for j,(place,unit,u,v) in enumerate(templates):
  for i in range(8 if j<12 else 4):
   k=f'pair-{j:02}-{i}';rng=random.Random(key(k));stage='test' if j<12 else 'dev'
   while True:
    a,b,c,d=rng.randint(3,14),rng.randint(3,9),rng.randint(4,17),rng.randint(3,9)
    op=(i+j)%4
    x,y=(a*b if op in (0,1) else a*4+b),(c*d if op in (0,2) else c*4+d)
    if x!=y and (x,y) not in seen and x+y not in (a,b,c,d,a*4,c*4):break
   seen.add((x,y))
   A=f'{a} {u} with {b} {unit} each' if op in (0,1) else f'{4*a} {unit} plus {b} more {unit}'
   B=f'{c} {v} with {d} {unit} each' if op in (0,2) else f'{4*c} {unit} plus {d} more {unit}'
   q=f'At a {place}, lot A contains {A}. Lot B contains {B}. How many {unit} are there in both lots together?'
   items[stage].append(dict(id=k,kind='pair',family=f'context-{j}',q=q))
   keys[k]=dict(A=x,B=y,gold=x+y,form=op,inputs=[a,b,c,d])
 for i in range(48):
  k=f'hidden-{i:02}';a=12+i%8;b=31+i//8
  q='There are two sealed containers labelled A and B. Use the recorded counts to calculate the total number of objects in both containers.'
  items['control'].append(dict(id=k,kind='hidden',family='sealed',q=q,record=[a,b]))
  keys[k]=dict(A=a,B=b,gold=a+b,changeA=a+b+1,changeB=a+b+2)
 for stage,v in items.items():random.Random(key(stage,'shuffle')).shuffle(v)
 return items,keys
if __name__=='__main__':
 items,keys=build()
 for s,v in {**items,'keys':keys}.items():
  p=D/'data'/f'{s}.json'
  if p.exists():assert json.loads(p.read_text())==v
  else:dump(p,v)
