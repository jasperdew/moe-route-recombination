"""Rejoin the previously masked grades to their strategies."""
from benchmark.screen import draw
from pathlib import Path
import json,csv,sys
def review(rows):
 with Path(__file__).with_name('judgments.csv').open() as f:labels=list(csv.DictReader(f))
 assert len(rows)==840 and len(labels)==24
 chosen=draw(rows)
 assert len(chosen)==len(labels)
 out=[]
 for j,(r,v) in enumerate(zip(chosen,labels)):
  assert int(v['slot'])==j
  out.append({**v,**{k:r[k] for k in ('id','route','last_split')}})
 return out
if __name__=='__main__':
 rows=json.loads(Path(sys.argv[1]).read_text())
 linked=review(rows)
 for arm in ('ordinary','routed'):
  group=[r for r in rows if r['joint'] and r['route']==arm]
  print(arm,len(group),sum(r['last_eligible'] for r in group),sum(r['last_split'] for r in group))
  for hit in [True,False]:
   print('screen',hit,{grade:sum(v['route']==arm and v['grade']==grade and v['last_split']==hit for v in linked) for grade in ('yes','ambiguous','no')})
 Path(sys.argv[2]).write_text(json.dumps(linked,indent=2)+'\n')
