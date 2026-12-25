"""Exploratory numeric overlap with one canonical GSM8K derivation, no model runs."""
from decimal import Decimal
import re,csv,json
from pathlib import Path
from collections import Counter
import itertools
def nums(s):
 return {Decimal(x.replace(',','')) for x in re.findall(r'(?<![0-9.])(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)?',s)}
def inspect_case(q,ans,notes):
 steps=re.findall('<<([^<>]+)>>',ans)
 target=Decimal(ans.split('####')[-1].strip().replace(',',''))
 found=[nums(s) for s in notes];shown=set().union(*found)
 intermediates=set().union(*(nums(s.split('=')[-1]) for s in steps[:-1]))-nums(q)-{target}
 last=nums(steps[-1].split('=')[0])&intermediates if steps and nums(steps[-1].split('=')[-1])=={target} else set()
 def split(vals):
  return any({a,b}<=shown and not any({a,b}<=s for s in found) for a,b in itertools.combinations(vals,2))
 return dict(eligible=len(intermediates)>=2,any_match=bool(intermediates&shown),split=split(intermediates),last_eligible=len(last)>=2,last_split=split(last),clean=split(intermediates) and target not in shown,leak=target in shown,values=sorted(map(str,intermediates)),operands=sorted(map(str,last)))
import random,sys
def draw(rows,n=12):
 pool=[r for r in rows if r['joint'] and r['last_eligible']]
 rng=random.Random(5992)
 sample=[r for r in pool if r['last_split']]+rng.sample([r for r in pool if not r['last_split']],n)
 rng.shuffle(sample)
 return sample

def screen(root,folder):
 import pyarrow.parquet as pq
 items=pq.read_table(root/'data/test.parquet',use_threads=False).to_pylist();out=[];notes={}
 with (root/'runs/test.csv').open() as f:
  for row in csv.DictReader(f):
   k=row['id'];d=json.loads((root/'runs/test'/f'{k}.json').read_text())['result'];c=d['calls']
   item=items[int(k.split('-')[1])]
   assert item['question']==d['question']
   for method,arm in [('routed','Rparts'),('ordinary','Oparts')]:
    shown=c[arm]['prompt'].split('\n\nNotes:\n',1)[-1].split('\n\n') if '\n\nNotes:\n' in c[arm]['prompt'] else []
    notes[k,method]=shown
    out.append(dict(id=k,route=method,www=row[method]=='WWW',joint=row['routed']==row['ordinary']=='WWW',**inspect_case(item['question'],item['answer'],shown)))
 folder.mkdir(exist_ok=True,parents=True)
 (folder/'screen.json').write_text(json.dumps(out,indent=2))
 with (folder/'review.txt').open('w') as f:
  for i,r in enumerate(draw(out)):
   k=r['id'];v=items[int(k.split('-')[1])]
   print(i, v['question'], re.findall('<<([^<>]+)>>',v['answer']),file=f)
   for line in notes[k,r['route']]: print(' ',line.replace('FACT: ','').replace('\n',' | '),file=f)
if __name__=='__main__':screen(Path(sys.argv[1]),Path(sys.argv[2]))
