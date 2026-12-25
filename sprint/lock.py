"""Write once before inference. No weights or runtime imports for offline scoring."""
from datetime import datetime,timezone
import sys
from sprint.run import setup,frames,digest,json,Path
ROOT=Path(__file__).resolve().parents[1]
def signature(stage):
 key=186003
 jobs=setup(stage,key)
 listed=['sprint/'+k+'.py' for k in ('design','frames','engine','lock','run','measure')]
 listed+=['research/'+k for k in ('model.py','core.py','quant.py','manifest.json','requirements.lock')]
 listed+=['benchmark/format_probe.py','benchmark/cross.py','results/crossed.json','sprint/DEV.md']
 if stage!='dev':listed+=['sprint/PROTOCOL.md','sprint/analysis.py']
 return dict(stage=stage,key=key,n=len(jobs),batch=4,grid=digest(jobs),
             files={p:digest((ROOT/p).read_bytes()) for p in listed})
def validate(stage,spec):
 for k,v in signature(stage).items():
  if spec.get(k)!=v:raise ValueError('lock mismatch '+k)
 return True
def path(stage):return ROOT/'sprint'/('lock-'+stage+'.json')
def check(stage):
 spec=json.loads(path(stage).read_text());validate(stage,spec)
 return spec
def freeze(stage):
 from tokenizers import Tokenizer
 spec=signature(stage)
 for k,v in spec['files'].items():
  if k.startswith('research/'):assert digest(Path(k[9:]).read_bytes())==v
 for k,v in json.loads(Path('manifest.json').read_text()).items():
  if k.startswith('cache/model/'):
   import hashlib
   with open(k,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==v
 t=Tokenizer.from_file('cache/model/tokenizer.json')
 spec.update(time=datetime.now(timezone.utc).isoformat(),frames=frames(lambda s:t.encode(s,add_special_tokens=False).ids))
 with path(stage).open('x') as out:json.dump(spec,out,indent=2,sort_keys=True);out.write('\n')
 print(stage,spec['n'],spec['time'],digest(check(stage)))
if __name__=='__main__':freeze(sys.argv[1])
