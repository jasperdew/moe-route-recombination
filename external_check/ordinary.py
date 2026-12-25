"""Cross-model readout of the ordinary estimate pairs in the final layout test."""
from external_check.run import blocks,layouts,decode,calibration,save,FILES,verifyfile
from confirmation.design import draw,prompt,READS
from confirmation.scoring import metrics,seeds
from sprint.lock import ROOT
from sprint.design import digest
from sprint.analysis import paired
from collections import Counter
import json,time,sys
from pathlib import Path
def grid(qs,pairs):
 return [dict(id=q['id']+'/'+mode,mode=mode,prompt=prompt(q,pairs[q['id']],mode),
              seed=seeds(q,'target',None)[0],force='') for q in qs for mode in READS]
def sources(qs):
 data=json.loads((ROOT/'results/confirmation.json').read_text())
 assert len(data['entries'])==2688
 db={(r['q'],r['name']):r['row']['text'] for r in data['entries']}
 return {q['id']:[db[q['id'],f'ordinary-{i}'] for i in [0,1]] for q in qs}
def lock():
 files=['external_check/ordinary.py','external_check/ORDINARY.md','confirmation/lock.json','external_check/lock.json']
 return dict(files={k:digest((ROOT/k).read_bytes()) for k in files},grid=digest(draw()),calls=1152)
def check():
 from external_check.run import check as model_check
 from confirmation.execution import check as task_check
 task_check();model_check()
 d=json.loads((ROOT/'external_check/lock-ordinary.json').read_text());assert lock()==d;return digest(d)
def launch(folder):
 import torch
 from transformers import AutoModelForCausalLM,AutoTokenizer
 version=check();torch.set_num_threads(1);torch.set_num_interop_threads(1)
 source=Path('cache/qwen')
 for f in FILES:assert verifyfile(source/f)
 folder.mkdir(exist_ok=True,parents=True)
 t=AutoTokenizer.from_pretrained(str(source),local_files_only=True,trust_remote_code=False)
 plan=layouts(t)['row.short.fwd'];plans={m:plan for m in READS}
 qs=draw();jobs=grid(qs,sources(qs));units=blocks(t,jobs)
 m=AutoModelForCausalLM.from_pretrained(str(source),torch_dtype=torch.float32,local_files_only=True,trust_remote_code=False,attn_implementation='eager').eval()
 with torch.inference_mode():
  audit=calibration(m,t);print('calibrated',len(units),flush=True)
  meta=dict(version=version,grid=digest(jobs),calibration=audit,plan=plan)
  path=folder/'meta.json'
  if path.exists():assert meta==json.loads(path.read_text())
  else:save(path,meta)
  for i,unit in enumerate(units):
   p=folder/f'q-{i:04d}.json'
   if not p.exists():
    rec=decode(m,t,unit,plans);save(p,dict(batch=rec,sha=digest(rec),version=version))
    if i%10==0:print(i,len(units),round(rec['with_tail'],2),flush=True)
    time.sleep(3*rec['with_tail'])
   obj=json.loads(p.read_text());assert obj['version']==version and obj['sha']==digest(obj['batch'])
   assert [r['id'] for r in obj['batch']['records']]==[q['id'] for q in unit]
def summarize(qs,pairs,obs):
 assert len(qs)==len(pairs)==96 and len(obs)==1152
 vals=[]
 for q in qs:
  out={}
  for k in READS:
   s=obs[q['id']+'/'+k];out[k]=' '.join([s[:2],s[2:4],s[4:]])
  vals.append(metrics(q,pairs[q['id']],out))
 return dict(totals={k:sum(z[k] for z in vals) for k in vals[0]},contrasts={k:paired(*[[int(z[p+'_'+k]) for z in vals] for p in ['field','row']]) for k in ['clean_strict','strict','exact']})
def report(folder=None):
 path=ROOT/'results/ordinary-dense.json'
 if folder:
  d=Path(folder);data=json.loads((d/'meta.json').read_text())
  data['batches']=[json.loads(p.read_text()) for p in sorted(d.glob('q-*.json'))]
 else:data=json.loads(path.read_text())
 qs=draw();pairs=sources(qs);jobs=grid(qs,pairs);assert data['version']==check() and data['grid']==digest(jobs)
 assert len(data['calibration'])==8 and all(v[2]<.1 and v[3]==v[4] and v[5]==v[6] for v in data['calibration'])
 obs={};cost={g:Counter() for g in ['field','row','edits']}
 for item in data['batches']:
  b=item['batch'];assert item['version']==data['version'] and digest(b)==item['sha']
  names={r['id'].split('/')[1] for r in b['records']};assert len(names)==1
  fmt,_,view=names.pop().split('.');group=fmt if view in ('fwd','rev','mask0','mask1') else 'edits'
  n=len(b['records']);assert b['out']==31
  cost[group].update(calls=n,inp=n*b['prefill'],out=n*b['out'],seconds=b['seconds'])
  for r in b['records']:
   idx=r['id'];assert idx not in obs and len(r['digits'])==6 and r['digits'].isdigit()
   obs[idx]=r['digits']
 assert set(obs)=={j['id'] for j in jobs}
 for key in ['calls','inp','out']:assert cost['field'][key]==cost['row'][key]
 result=summarize(qs,pairs,obs)
 if folder:
  with path.open('x') as out:json.dump(data,out,sort_keys=True,separators=(',',':'));out.write('\n')
 return dict(cost=cost,**result)
if __name__=='__main__':
 if sys.argv[1:] and sys.argv[1]=='run':launch(Path(sys.argv[2]))
 else:print(json.dumps(report(*sys.argv[1:]),indent=2,sort_keys=True))
