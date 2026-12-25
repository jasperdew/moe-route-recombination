"""Integrity check without running the model or inspecting accuracy."""
import hashlib,json
from pathlib import Path
p=Path('fase2')
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else json.dumps(x,sort_keys=True).encode()).hexdigest()
cfg=json.loads((p/'lock.json').read_text())
for path,h in cfg['files'].items():assert sha(Path(path).read_bytes())==h,path
total=0
for stage in ('control','test'):
 expected=json.loads((p/f'data/{stage}.json').read_text())
 n=0
 for item in expected:
  f=p/f"runs/{stage}_{item['id']}.json"
  if not f.exists():continue
  x=json.loads(f.read_text());row=x['data']
  assert x['sha']==sha(row) and x['version']==sha(cfg) and row['row']==item
  calls=len(row['calls']);assert calls=={'pair':25,'gsm':19,'hidden':8}[item['kind']]
  n+=1;total+=calls
 print(stage,n,'/',len(expected))
print('calls',total,'/ 4608')
