"""Independent standard-library scoring. No import from stage one."""
import csv,math,json,re,decimal,random,hashlib
from pathlib import Path
from collections import Counter
import pyarrow.parquet as pq
def extract(text,cut=False):
 if cut or text.count('FINAL:')!=1:return None
 line=text.strip().split('\n')[-1].strip()
 if not line.startswith('FINAL:'):return None
 val=line[6:].strip()
 if re.fullmatch(r'[+-]?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?',val):
  return decimal.Decimal(val.replace(',',''))
def exact(w,l):
 return min(1.,math.ldexp(sum(math.comb(w+l,k) for k in range(min(w,l)+1)),1-w-l))
def compare(pairs):
 c=Counter(pairs);t=[c[(i,j)] for i in [0,1] for j in [0,1]]
 n=len(pairs);w,l=t[2],t[1]
 # The distribution of a paired bootstrap of iid question differences is multinomial.
 import numpy as np
 draws=np.random.default_rng(8149).multinomial(n,[w/n,l/n,1-(w+l)/n],100000)
 return dict(n=n,table=t,delta=100*(w-l)/n,p=exact(w,l),ci=np.percentile(100*(draws[:,0]-draws[:,1])/n,[2.5,97.5]).tolist())
def audit():
 d=json.loads(Path('lock.json').read_text())
 for f,h in {**d['files'],**d['config']['files']}.items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
 test=pq.read_table('data/test.parquet').to_pylist()
 rows=[];dup=[];h2=[];www=[];orig=[];times=[];miss=0
 with open('runs/test.csv') as f:export={x['id']:x for x in csv.DictReader(f)}
 assert len(set(d['ids']))==len(export)==420
 for k in d['ids']:
  item=test[int(k.split('-')[1])]
  g=decimal.Decimal(item['answer'].rsplit('####',1)[1].strip().replace(',',''))
  r=json.loads(Path('runs/test',k+'.json').read_text())['result']
  assert item['question']==r['question'] and k==r['id']
  a=r['calls']
  assert len(a)==20
  v={j:extract(x['text'],x['cut']) for j,x in a.items()}
  for j in ('2','3'):
   assert a['O'+j]['token_seed']==a['R'+j]['token_seed']
   assert a['O'+j]['prompt']==a['R'+j]['prompt']
  assert a['Fresh']['token_seed']==a['Rparts']['token_seed']==a['Oparts']['token_seed']
  assert {j for j,x in a.items() if x['route'] is not None}=={'R2','R3'}
  o,b=([v['O1'],v[s+'2'],v[s+'3']] for s in 'OR')
  def codes(pool):return ''.join('X' if x is None else 'C' if x==g else 'W' for x in pool)
  row=export[k]
  assert (codes(o),codes(b))==(row['ordinary'],row['routed'])
  for j,u in [('Fresh','fresh'),('Oparts','ordinary_parts'),('Rparts','routed_parts'),('Rfull','routed_full')]:assert int(v[j]==g)==int(row[u])
  if codes(b)=='WWW':www.append((v['Rparts']==g,v['Fresh']==g))
  h2.append((v['Rparts']==g,v['Oparts']==g))
  def repeat(z):return any(t>1 for t in Counter(x for x in z if x!=g and x is not None).values())
  dup.append((repeat(b),repeat(o)))
  times.append([sum(a[x]['seconds'] for x in ('O1',s+'2',s+'3',s+'parts')) for s in 'RO'])
  miss+=int(a['Rparts']['inp']!=a['Rneutral']['inp'])
  rows.append(r['group'])
 assert len(set(rows))==420
 traces=json.loads(Path('runs/qtrace.json').read_text());count=changed=0
 for tr in traces[1:]:
  for i,t in enumerate(tr):
   if t['pos']==0:
    assert t['ids']==traces[0][i]['ids'];continue
   ids=t['ids'][0];normal=t['local'][0]
   assert len(set(ids))==8 and ids[:5]==normal[:5] and abs(sum(t['weights'][0])-1)<1e-5
   count+=1;changed+=set(ids)!=set(normal)
 return dict(n=len(rows),WWW=compare(www),H2=compare(h2),repeat=compare(dup),time_R_O=[sum(x)/len(rows) for x in zip(*times)],unequal_placebo=miss,changed=changed,decisions=count)
if __name__=='__main__':
 d=audit();print(d);Path('fase2/results/audit.json').write_text(json.dumps(d,indent=2))
