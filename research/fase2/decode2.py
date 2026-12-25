from design import *
from quant import Compact,mx,np,time
def first_line(s):
 m=re.search(r'\r?\n|<\|end_of_text\|>',s)
 if m:return s[:m.start()]
def generate(m,q,tok,route=None,cap=192,pair=False):
 """Force labels only. Preserve every sampled id, including the original line terminator."""
 start=time.perf_counter();rng=np.random.default_rng(tok)
 x=m.encode(q);n=len(x);cache=[];tokens=[];proposals=[];fields=[];forced=0
 labels=['A = ','B = '] if pair else ['Step 1: ','Step 2: ']
 labels+=['Calculation: ','FINAL: ']
 def sample(z):
  v=mx.softmax(z/0.7,axis=-1);o=mx.argsort(-v);cdf=mx.cumsum(v[o])
  j=mx.minimum(mx.sum(cdf<0.95),len(v)-1)
  return int(o[mx.minimum(mx.sum(cdf<rng.random()*cdf[j]),len(v)-1)].item())
 for label in labels:
  prefix=m.t.encode(label,add_special_tokens=False).ids
  content=[];done=False
  while len(tokens)<cap:
   z=m.step(x,cache,len(tokens),route,False,None)[0]
   if prefix:
    i=prefix.pop(0);forced+=1;mx.eval(z)
   else:
    i=sample(z);content.append(i)
    line=first_line(m.t.decode(content,skip_special_tokens=False))
    if line is not None:
     done=True;fields.append(line.strip())
     if len(fields)!=4:i=203
   tokens.append(i);x=[i]
   if done:break
  proposals.append(content)
  if not done:break
 return dict(prompt=q,fields=fields,raw=proposals,tokens=tokens,inp=n,out=len(tokens),cut=len(fields)!=4,forced=forced,route=route,token_seed=tok,seconds=time.perf_counter()-start,peak=mx.get_peak_memory())
def answer(v,loose=False):
 if v['cut'] or len(v['fields'])!=4 or any('FINAL:' in s for s in v['fields']):return
 return (last if loose else strict)(v['fields'][-1])
def instruction(pair):
 fields='Give separate arithmetic equations for lots A and B, in that order.' if pair else 'Give two short intermediate equations.'
 return fields+' Then write the complete calculation including its result. On the FINAL line write only the resulting number, no units or calculations. Use one line per field.'
