"""New paired test after discovery of the field-order effect."""
from binding.design import expression,problem,draw as previous,prompt as original
from divergence.study import truth,tasks,schedule,evaluate
from sprint.design import seed,make,pairs,old
from sprint.frames import clamps
import random
arms=('ordinary','target')
EDITS={'editA':(0,0),'editB':(1,1),'foilA':(1,0),'foilB':(0,1)}
READS=[f'{fmt}.short.{view}' for fmt in ['row','field'] for view in ['fwd','rev','mask0','mask1']]
READS += ['field.short.'+kind for kind in EDITS]
def excluded():
 from benchmark.cross import tasks as inventory,truth as inv
 v=old()|{tuple(sorted(inv(q))) for q in inventory()}
 v.update(tuple(sorted(truth(q))) for q in previous()+tasks()+tasks('development'))
 v.update(tuple(sorted(z)) for q in make(186003) for z in pairs(q))
 v.update(tuple(sorted(z)) for z in clamps(186003,96))
 return v
def draw():
 rng=random.Random(531742)
 used=excluded()
 out=[]
 for block in range(12):
  strata=list(range(8));rng.shuffle(strata)
  for s in strata:
   for _ in range(50000):
    x,y=[[rng.randint(10,39) for _ in range(2)] for j in range(2)]
    a,b=sum(x),sum(y);p=tuple(sorted((a,b)))
    if any((w[0]%10+w[1]%10>=10)!=bool(s&(1<<i)) for i,w in enumerate((x,y))):continue
    if a==b or p in used or a+b>=99 or set(x+y)&{a,b,a+b}:continue
    for vec,t in [(x,a),(y,b)]:
     while True:
      u,v,w,r=[rng.randint(11,39) for _ in range(4)]
      k=u+v-w+r-t
      if not 10<=k<40 or u+v-w<10 or set([u,v,w,r,k])&{a,b,a+b} or len({u,v,w,r,k})<5:continue
      vec.extend([u,v,w,r,k]);break
    out.append(dict(id=f'confirm-{len(out):02d}',a=x,b=y,reverse=bool(s&4)))
    used.add(p);break
   else:raise ValueError('stratum')
 return out

def edit(pair,kind):
 i,j=EDITS[kind]
 values=[r.split() for r in pair]
 n=int(values[i][j]);new=n+1 if n<99 else 98
 values[i][j]=f'{new:02d}'
 return [' '.join(z) for z in values]
def prompt(q,pair,mode):
 assert mode in READS
 fmt,lab,view=mode.split('.')
 if view in EDITS:pair=edit(pair,view)
 cells={}
 for i in [0,1]:
  for j,k in enumerate('AB'):
   value='x_x' if view==f'mask{i}' else pair[i].split()[j]
   cells[i,j]=k+(' (short)' if i==j else ' (long)')+' = '+value
 grid={'row':[[(0,0),(0,1)],[(1,0),(1,1)]],
       'field':[[(0,0),(1,0)],[(0,1),(1,1)]],
       'group':[[(0,0),(1,1)],[(1,0),(0,1)]]}[fmt]
 if q['reverse']!=(view=='rev'):
  if fmt=='field':grid=[r[::-1] for r in grid]
  else:grid.reverse()
 return 'Two estimates per value. Prefer the short estimates. Give A, B and their sum.\n'+'\n'.join(', '.join(cells[k] for k in row) for row in grid)
def jobs(q):
 rng=random.Random(seed('order',q['id']))
 v=[(a,i) for a in arms for i in [0,1]]
 w=[(a,k) for a in arms for k in READS]
 rng.shuffle(v);rng.shuffle(w)
 return v+w
