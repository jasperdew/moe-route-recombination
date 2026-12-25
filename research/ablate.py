"""Exploratory post-selection only. Never feeds back to the locked benchmark."""
from integrity import encode,t
from core import *
def cases():
 scores=json.loads(Path('runs/test.json').read_text())
 assert len(scores)==420
 for x in scores:
  if x['R']=='WWW' and x['Rparts']:
   yield json.loads(Path('runs/test',x['id']+'.json').read_text())['result']
def prompts(row):
 a=row['calls']
 prefix=a['Fresh']['prompt']+'\n\nNotes:\n'
 parts=['\n'.join('FACT: '+s for _,s in facts(a[k]['text'])) for k in ('O1','R2','R3')]
 out={}
 for mask in range(1,8):
  name=''.join(str(i+1) for i in range(3) if mask>>i&1)
  text=prefix+'\n\n'.join(parts[i] for i in row['order'] if mask>>i&1 and parts[i])
  out[name]=text
  if mask!=7:
   pad=prefix+'\n\n'.join((parts[i] if mask>>i&1 else ' x'*len(t.encode(parts[i],add_special_tokens=False).ids)) for i in row['order'] if parts[i])
   # Adjust the number of placeholders while preserving position of surviving notes.
   for _ in range(8):
    delta=a['Rparts']['inp']-len(encode(pad))
    if not delta:break
    at=pad.find(' x x x')
    if delta>0:pad=pad[:at]+' x'*delta+pad[at:]
    else:
     import re
     match=max(re.finditer(r'(?: x)+',pad),key=lambda m:len(m[0]))
     cut=min(-delta,len(match[0])//2-1)
     pad=pad[:match.start()]+pad[match.start()+2*cut:]
   assert len(encode(pad))==a['Rparts']['inp']
   out['pad'+name]=pad
 assert out['123']==a['Rparts']['prompt']
 return out
if __name__=='__main__':
 from structured import fast_model,generate
 m=fast_model()
 folder=Path('runs/ablate');folder.mkdir(exist_ok=True)
 h=digest([digest(Path(x).read_bytes()) for x in ('lock.json','ablate.py','structured.py','quant.py')])
 for row in cases():
  k=row['id'];p=folder/(k+'.json')
  if not p.exists():
   arms=prompts(row)
   names=list(arms);random.Random(seed(k,'ablation')).shuffle(names)
   outputs={key:dict(generate(m,arms[key],seed(k,'synth')),prompt=arms[key]) for key in names}
   save(p,outputs,h)
  a=read(p,h)
  print(k,{j:str(parse(v['text'],v['cut'])) for j,v in a.items()},flush=True)
