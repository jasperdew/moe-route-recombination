from decode2 import *
def value(s):
 # Anchored scalar or explicit final RHS plus an optional unit phrase. No arithmetic inferred.
 v=s.strip().rsplit('=',1)[-1].strip()
 if '=' in s and not s.rsplit('=',1)[0].strip():return
 match=re.fullmatch(r'\$?('+num+r')(?:%| +[A-Za-z][A-Za-z ]{0,47})?\.?',v)
 if not match or re.search(r'\b(or|and|plus|minus|times|over|per|to|more|less)\b',v,re.I):return
 return strict(match[1])
def allowed(s):
 ids=list(range(34,44))
 if not s:ids.append(31)
 if s and s[-1].isdigit():
  ids.append(0)
  if '.' not in s:ids.append(32)
 return ids
def extract(v,loose=False):
 if v['cut'] or len(v['fields'])!=4 or any('FINAL:' in s for s in v['fields']):return
 return (value if loose else strict)(v['fields'][-1])
def generate(m,q,tok,route=None,cap=192,pair=False,numeric=True):
 """Force labels only. Preserve every sampled id, including the original line terminator."""
 start=time.perf_counter();rng=np.random.default_rng(tok)
 x=m.encode(q);n=len(x);cache=[];tokens=[];proposals=[];fields=[];forced=0
 labels=['A = ','B = '] if pair else ['FACT: ','FACT: ']
 labels+=['Calculation: ','FINAL: ']
 def sample(z):
  v=mx.softmax(z/0.7,axis=-1);o=mx.argsort(-v);cdf=mx.cumsum(v[o])
  j=mx.minimum(mx.sum(cdf<0.95),len(v)-1)
  return int(o[mx.minimum(mx.sum(cdf<rng.random()*cdf[j]),len(v)-1)].item())
 for j,label in enumerate(labels):
  prefix=m.t.encode(label,add_special_tokens=False).ids
  content=[];done=False
  while len(tokens)<cap:
   z=m.step(x,cache,len(tokens),route,False,None)[0]
   if prefix:
    i=prefix.pop(0);forced+=1;mx.eval(z)
   else:
    if numeric and j==3:
     valid=allowed(m.t.decode(content,skip_special_tokens=False))
     i=valid[sample(z[mx.array(valid)])]
    elif not content:
     i=sample(mx.where(mx.array(m.block_first),-mx.inf,z))
    else:i=sample(z)
    content.append(i)
    line=first_line(m.t.decode(content,skip_special_tokens=False))
    if line is not None:
     done=True;fields.append(line.strip())
     if len(fields)!=4:i=203
   tokens.append(i);x=[i]
   if done:break
  proposals.append(content)
  if not done:break
 return dict(prompt=q,fields=fields,raw=proposals,tokens=tokens,inp=n,out=len(tokens),cut=len(fields)!=4,forced=forced,route=route,token_seed=tok,seconds=time.perf_counter()-start,peak=mx.get_peak_memory())
class Engine(Compact):
 def __init__(self):
  super().__init__()
  self.block_first=[i<3 or not self.t.decode([i],skip_special_tokens=False).strip() or chr(10) in self.t.decode([i],skip_special_tokens=False) for i in range(len(self.emb))]
