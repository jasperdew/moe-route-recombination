"""New question set using the frozen binding driver and identical tokenizer frames."""
from confirmation.design import *
from binding.execution import call,model,replay,seeds,changes
from sprint.design import digest
from sprint.lock import ROOT
from sprint.run import save
from pathlib import Path
import time,sys,json
def lock():
 files=['confirmation/'+s for s in ('execution.py','design.py','scoring.py','PROTOCOL.md')]
 files+=list(json.loads((ROOT/'binding/lock.json').read_text())['files'])+['binding/lock.json','benchmark/cross.py','sprint/frames.py','results/crossed.json']
 return dict(files={s:digest((ROOT/s).read_bytes()) for s in files},grid=digest(draw()),n=96,calls=2688)
def check():
 obj=json.loads((ROOT/'confirmation/lock.json').read_text())
 assert obj==lock()
 return digest(obj)
render=prompt
def run(folder):
 from confirmation.scoring import unpack
 version=check();folder.mkdir(exist_ok=True,parents=True)
 from sprint.lock import check as verify
 import hashlib
 verify('dev')
 for p,v in lock()['files'].items():
  if p.startswith('research/'):assert digest(Path(p[9:]).read_bytes())==v
 for k,v in json.loads(Path('manifest.json').read_text()).items():
  if k.startswith('cache/model/'):
   with open(k,'rb') as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==v
 m=model();p=folder/'replay.json'
 if not p.exists():save(p,dict(version=version,replay=replay(m)))
 assert json.loads(p.read_text())['version']==version
 print('replay passed',flush=True)
 for q in draw():
  calls={};pair={}
  for arm,job in jobs(q):
   name=f'{arm}-{job}';p=folder/f"{q['id']}-{name}.json"
   if isinstance(job,int):
    i=job;prompt=problem(q,i)
   else:
    i=None
    if arm not in pair:pair[arm]=[calls[f'{arm}-{k}']['text'] for k in (0,1)]
    prompt=render(q,pair[arm],job)
   if not p.exists():
    row=call(m,q,arm,job,prompt)
    save(p,dict(version=version,name=name,q=q['id'],row=row,sha=digest(row)))
    time.sleep(3*row['seconds'])
   calls[name]=unpack(json.loads(p.read_text()),version,q,arm,job,prompt)
  print(q['id'],'complete',flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
