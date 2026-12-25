from core import *
from experiment import F
from xml.sax.saxutils import escape
import sys
def positive(i):
 a,b=4+i%6,7+i//6
 q='Two sealed bags contain A and B marbles respectively. Their counts are recorded separately. How many marbles are in both bags together?\n\n'+F
 arms={'fresh':''}
 for k,x,y in [('both',a,b),('left',a,'<?>'),('right','<?>',b),('neither','<?>','<?>')]:
  arms[k]=f'\n\nNotes:\nFACT: A = {x}\n\nFACT: B = {y}'
 return q,a+b,arms
def oracle():
 from structured import fast_model,generate
 m=fast_model()
 folder=Path('runs/positive');folder.mkdir(exist_ok=True)
 h=digest([digest(Path(x).read_bytes()) for x in ['diagnostics.py','model.py','quant.py','structured.py','experiment.py','core.py','manifest.json']])
 rows=[]
 for i in range(12):
  q,total,arms=positive(i);p=folder/f'{i}.json'
  if not p.exists():
   order=list(arms);random.Random(seed(i,'order')).shuffle(order)
   calls={k:dict(generate(m,q+arms[k],seed(i,'synth')),prompt=q+arms[k]) for k in order}
   save(p,calls,h)
  calls=read(p,h)
  assert len({v['inp'] for k,v in calls.items() if k!='fresh'})==1
  row={k:int(parse(v['text'],v['cut'])==total) for k,v in calls.items()}
  row['strict']=int(row['both'] and sum(row.values())==1)
  rows.append(row)
 out={k:sum(r[k] for r in rows) for k in rows[0]}
 print(out);Path('logs/positive.json').write_text(json.dumps(out))
def blind(stage,n=30):
 files=sorted(Path('runs',stage).glob('*-*.json'))
 d=[]
 for p in files:
  row=json.loads(p.read_text())['result']
  for k,v in row['calls'].items():
   if k in ['O1','O2','O3','R2','R3','P1','P2','P3']:d.append((row['id'],k,v['text']))
 rng=random.Random(1729)
 rng.shuffle(d)
 return [x[:2] for x in d[:n]],[x[2] for x in d[:n]]
def trace_summary():
 h,*other=json.loads(Path('runs/qtrace.json').read_text())
 n=changed=0;total=[]
 for tr in other:
  for x,y in zip(h,tr):
   if x['pos']==0:
    assert x['ids']==y['ids'];continue
   n+=1
   assert len(set(y['ids'][0]))==8 and abs(sum(y['weights'][0])-1)<1e-5
   changed+=set(y['ids'][0])!=set(y['local'][0])
   total.append(y['overlap'][0])
 return dict(actual=n,changed=changed,overlap=sum(total)/n)
def chart(title,rows):
 h=88+len(rows)*40
 body=[f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" viewBox="0 0 800 {h}"><rect width="800" height="{h}" fill="#f7fafb"/><g font-family="Helvetica,Arial" fill="#122d42"><text x="20" y="34" font-size="21" font-weight="bold">{escape(title)}</text>']
 for i,(name,count,n) in enumerate(rows):
  y=55+i*40;f=count/n if n else 0
  body.append(f'<text x="20" y="{y+17}">{escape(name)}</text><rect x="200" y="{y}" width="420" height="22" fill="#dfe7ea"/><rect x="200" y="{y}" width="{420*f}" height="22" fill="#097572"/><text x="635" y="{y+17}">{count}/{n}  ({100*f:.1f}%)</text>')
 return ''.join(body)+'</g></svg>'
if __name__=='__main__':
 if sys.argv[1]=='positive':oracle()
 if sys.argv[1]=='blind':
  key,items=blind(sys.argv[2])
  Path('runs/blindkey.json').write_text(json.dumps(key))
  Path('runs/blind.txt').write_text('\n'.join(f'{i+1} {x}' for i,x in enumerate(items)))
 if sys.argv[1]=='trace':
  d=trace_summary();print(d);Path('logs/trace.json').write_text(json.dumps(d))
