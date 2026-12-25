"""Exploratory follow-up. Manually extracted evidence from three selected cases."""
from pathlib import Path
import time,os,json,random,sys
from benchmark.cross import seed

# Width, values to perturb, and sign-correct residual in the hidden-input task.
CASES={1287:(2,48,24,12),1263:(3,140,240,50+70),965:(3,110,300,-36)}
def target(k,i,j):
 _,a,b,c=CASES[k]
 return a+3*i+b+5*j+c
def variants(k):
 _,a,b,c=CASES[k]
 def prompt(i,j,rev=False,omit='',foil=17):
  instruction,aa,bb={
   1287:('Find the sum of all five ages. One younger brother is 12.','Total for the three sisters','Older brother'),
   1263:('Find attendance over all seven days. Day one had 50 visitors.','Day two had 70 visitors. Day three','Days four to seven combined'),
   965:('Find net distance south after three legs.','Last southbound leg','Northbound leg was 36 miles. First southbound leg')
  }[k]
  facts=[f'Source A. {aa} = {a+3*i}.',f'Source B. {bb} = {b+5*j}.']
  visible=[v for letter,v in zip('AB',facts) if letter not in omit]
  return instruction+'\n'+'\n'.join(visible[::-1] if rev else visible)+f'\nIgnore file code {foil}. Give only the numerical result.'
 d={}
 for i,j in ((0,0),(1,0),(0,1),(1,1)):
  for rev in (False,True):d[('rev' if rev else 'base')+str(i)+str(j)]=(prompt(i,j,rev),target(k,i,j))
 for name,omit in [('dropA','A'),('dropB','B'),('neither','AB')]:
  d[name]=(prompt(0,0,omit=omit),target(k,0,0))
 d['foil']=(prompt(0,0,foil=19),target(k,0,0))
 return d
def check(k,values):
 success={key:int(values[key])==val for key,(_,val) in variants(k).items()}
 hit=all(success[key] for key in success if key.startswith(('base','rev')))
 return dict(baseline=success['base00'],correct_of_eight=sum(success[key] for key in success if key.startswith(('base','rev'))),both_orders=hit,strict=hit and success['foil'] and not any(success[j] for j in ('dropA','dropB','neither')))
def output_frame(width):
 def fields(enc,only,problem=None):
  return [('fixed',t) for t in enc('Answer = ')]+[('sum',None)]*width
 return fields

def run(out):
 from benchmark import runner
 from quant import Compact,mx
 runner.deadline=time.monotonic()+180
 runner.safe()
 m=Compact();runner.m=m;runner.mx=mx
 # Only this separate process changes field width. The frozen study never imports this file.
 results={}
 for k in CASES:
  width=CASES[k][0];v=variants(k);rows={}
  runner.frame=output_frame(width)
  goal=max(len(m.encode(p)) for p,_ in v.values())
  for label in random.Random(seed('positions',k)).sample(list(v),len(v)):
   p,_=v[label]
   row=runner.invoke(p,True,set(),seed('diagnostic',k),0,goal)
   rows[label]=dict(digits=row['text'].replace(' ',''),inp=row['inp'],padded=goal,out=row['out'],seconds=row['seconds'])
  results[k]=dict(calls=rows,scores=check(k,{j:r['digits'] for j,r in rows.items()}))
 with Path(out).open('x') as f:json.dump(results,f,indent=2)
if __name__=='__main__':run(sys.argv[1])
