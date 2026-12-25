"""Conservative surface heuristics, separate from the blinded Codex sample."""
from core import *
from collections import Counter
import sys
def label(text):
 lines=[re.sub(r'(?<=\d)\s*x\s*(?=\d)','*',l.lower()) for _,l in facts(text)]
 if any(re.search(r'\b[xyz]\b',l) and '=' in l for l in lines):return 'E'
 if any(re.search(r'backward|work back|reverse|undo',l) for l in lines):return 'B'
 eqs=[l for l in lines if re.search(r'\d[^=]*[-+÷×*/][^=]*\d',l)]
 if len(eqs)>1 and eqs[0]!=eqs[1] and '=' in eqs[0]:
  v=re.findall(NUM,eqs[0].rsplit('=',1)[1])
  if v and v[0] not in re.findall(NUM,eqs[1].split('=')[0]):return 'S'
 if eqs:return 'D'
 return 'U'
def run(stage):
 d=json.loads(Path('runs/'+stage+'.json').read_text())
 out=[]
 for r in d:
  a=json.loads(Path('runs',stage,r['id']+'.json').read_text())['result']['calls']
  rec=dict(id=r['id'],labels={})
  for src in 'ORPS':
   if src not in r:continue
   pool=['O1' if src=='R' else src+'1',src+'2',src+'3']
   for k in pool:rec['labels'][k]=label(a[k]['text'])
   rec[src]=dict(all=len({rec['labels'][k] for k in pool}-{'U'}),correct_answer=len({rec['labels'][k] for k in pool if r[k]}-{'U'}))
  out.append(rec)
 Path('runs/'+stage+'-methods.json').write_text(json.dumps(out,indent=2))
 print({s:{key:dict(Counter(x[s][key] for x in out)) for key in ['all','correct_answer']} for s in 'ORPS' if s in out[0]})
 if stage=='pilot':
  m={x['id']:x['labels'] for x in out}
  a=json.loads(Path('runs/audit.json').read_text())
  print('Codex agreement',sum(m[x['id']][x['arm']]==x['method'] for x in a),len(a))
if __name__=='__main__':run(sys.argv[1])
