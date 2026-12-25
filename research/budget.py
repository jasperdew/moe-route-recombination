from stats import *
def configuration(stage,mild,seq,short):
 cfg=dict(stage=stage,mild=mild,seq=seq,short=short,files={x:digest(Path(x).read_bytes()) for x in ('model.py','quant.py','structured.py','core.py','experiment.py','manifest.json','data/split.json','requirements.lock','protocol.md')})
 if stage=='test':
  for f in ('locked.py','data/heldout.json'):
   cfg['files'][f]=digest(Path(f).read_bytes())
 return cfg
def check_config(stage):
 p=Path('runs',stage,'config.json')
 d=json.loads(p.read_text())['result']
 cfg=configuration(stage,d['mild'],d['seq'],d['short'])
 if d!=cfg or read(p,digest(cfg))!=cfg:raise ValueError('drift')
 return cfg
def limit(rows,k,b):
 valid=[x for x in rows if x['cost'][k]['seconds']<=b]
 return sum(x[k] for x in valid),len(rows)-len(valid)
def compare(stage):
 check_config(stage)
 rows=json.loads(Path('runs/'+stage+'.json').read_text())
 out={}
 for k in ['Oparts','Rparts','Pparts','Sparts','vote4']:
  if k not in rows[0]:continue
  out[k]={b:limit(rows,k,b) for b in (2,4,6,8,10,15,20,30,60)}
 p=Path('logs',stage+'-cost.json');p.write_text(json.dumps(out,indent=2))
 return out
def freeze(n):
 dev=check_config('dev')
 a=json.loads(Path('logs/dev.json').read_text())
 assert a['n']>0
 p,s=a['pools']['P']['parts'],a['pools']['S']['parts']
 seq=s>p or (s==p and a['cost']['Sparts'][0]<a['cost']['Pparts'][0])
 from locked import extend
 assert n==420 and a['n']==150
 rows=extend()
 assert rows[:300]==json.loads(Path('data/split.json').read_text())['test']
 assert not Path('lock.json').exists()
 Path('data/heldout.json').write_text(json.dumps(rows,indent=2))
 lock=dict(n=n,config=configuration('test',dev['mild'],seq,False),comparator='Sparts' if seq else 'Pparts',primary='Rparts-Fresh | R=WWW',stop='exact n, geen inzage voor voltooiing, stop bij budget of geheugenlimiet',seed=1729,draws=10000,files={p:digest(Path(p).read_bytes()) for p in ['stats.py','budget.py','logs/dev.json','logs/pilot.json','besluit.md']},ids=[x['id'] for x in rows])
 with open('lock.json','x') as f:json.dump(lock,f,indent=2)
def evaluate():
 d=json.loads(Path('lock.json').read_text())
 for p,h in d['files'].items():assert digest(Path(p).read_bytes())==h
 args=[sys.executable,'guard.py','locked.py']
 import subprocess
 subprocess.run(args,check=True)
if __name__=='__main__':
 if sys.argv[1]=='lock':freeze(int(sys.argv[2]))
 elif sys.argv[1]=='evaluate':evaluate()
 else:compare(sys.argv[1])
