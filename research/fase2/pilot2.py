from finalform import *
m=Engine()
for row in json.loads((D/'data/dev.json').read_text()):
 k=row['id'];p=D/'runs'/f'format-{k}.json'
 if p.exists():continue
 s=key(k,'token',1);pair=row['kind']=='pair'
 q=row['q']+'\n\n'+instruction(pair)
 a=generate(m,q,s,pair=pair)
 b=generate(m,q,s,pair=pair,numeric=False)
 dump(p,dict(row=row,grammar=a,free=b))
 print(k,repr(a['fields']),repr(b['fields'][-1:]),extract(a),extract(b,True),flush=True)
