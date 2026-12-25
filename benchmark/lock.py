"""Record immutable input and software digests. Never touch the earlier study locks."""
from pathlib import Path
import hashlib,json,datetime,sys
from benchmark.cross import tasks
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def snapshot():
 sources=['benchmark/'+s for s in ('runner.py','score.py','cross.py','PROTOCOL.md','lock.py')]
 names=['core.py','quant.py','model.py','requirements.lock','manifest.json']
 local={k:sha(Path(k).read_bytes()) for k in names}
 assert all(sha((ROOT/'research'/k).read_bytes())==v for k,v in local.items())
 return {'study':{k:sha((ROOT/k).read_bytes()) for k in sources},'inference':local,
         'questions_sha256':sha(json.dumps(tasks(),sort_keys=True).encode())}
def check():
 d=json.loads((ROOT/'benchmark/lock.json').read_text())
 assert snapshot()==d['inputs'],'Code or question drift'
 return d
if __name__=='__main__':
 p=ROOT/'benchmark/lock.json'
 if sys.argv[1]=='freeze':
  cfg=dict(inputs=snapshot(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
  with p.open('x') as f:json.dump(cfg,f,indent=2)
 print(check()['utc'])
