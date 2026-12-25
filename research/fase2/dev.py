from decode2 import *
from structured import generate as old
from experiment import C
from core import parse
m=Compact()
for row in json.loads((D/'data/dev.json').read_text()):
 k=row['id'];p=D/'runs'/f'dev-{k}.json'
 if p.exists():continue
 q=row['q'];s=key(k,'token',1);pair=row['kind']=='pair'
 v=generate(m,q+'\n\n'+instruction(pair),s,pair=pair)
 base=old(m,q+'\n\n'+C,s)
 dump(p,dict(row=row,new=v,old=base))
 print(k,repr(v['fields']),answer(v),answer(v,True),parse(base['text'],base['cut']),flush=True)
