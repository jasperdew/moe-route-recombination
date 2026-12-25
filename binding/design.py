"""Follow-up on a new set after observing row copying on the two-view study."""
from divergence.study import truth,tasks,schedule,arms,synthesis,evaluate
from sprint.design import seed
import random,re
READS=[f'row.{lab}.{v}' for lab in ['short','given'] for v in ['fwd','rev','mask0','mask1']]
READS += [f'{fmt}.{lab}.{v}' for fmt,lab in [('field','short'),('field','given'),('group','given')] for v in ['fwd','rev']]
READS += ['row.flipA.fwd','row.flipB.fwd','row.plain.fwd','row.plain.rev']
def draw():
 rng=random.Random(632911)
 used={tuple(sorted(truth(q))) for q in tasks()+tasks('development')}
 out=[]
 for block in range(12):
  strata=list(range(8));rng.shuffle(strata)
  for s in strata:
   for _ in range(50000):
    x,y=[[rng.randint(10,29) for _ in range(2)] for j in range(2)]
    a,b=sum(x),sum(y);p=tuple(sorted((a,b)))
    if any((w[0]%10+w[1]%10>=10)!=bool(s&(1<<i)) for i,w in enumerate((x,y))):continue
    if a==b or p in used or a+b>=99 or set(x+y)&{a,b,a+b}:continue
    for vec,t in [(x,a),(y,b)]:
     while True:
      u,v,w,r=[rng.randint(11,39) for _ in range(4)]
      k=u+v-w+r-t
      if not 10<=k<40 or u+v-w<10 or set([u,v,w,r,k])&{a,b,a+b} or len({u,v,w,r,k})<5:continue
      vec.extend([u,v,w,r,k]);break
    out.append(dict(id=f'bind-{len(out):02d}',a=x,b=y,reverse=bool(s&4)))
    used.add(p);break
   else:raise ValueError('stratum')
 return out
def expression(q,i,j):
 u,v,a,b,c,d,e=q['ab'[j]]
 return f'{u} + {v}' if i==j else f'{a} + {b} - {c} + {d} - {e}'
def problem(q,i):
 return 'Calculate A, B and their sum.\nA = '+expression(q,i,0)+'\nB = '+expression(q,i,1)
def prompt(q,pair,mode):
 assert mode in READS
 fmt,lab,view=mode.split('.')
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
def labels(q,job):
 if isinstance(job,int):
  a='Values:\nA = '+expression(q,job,0)+' = '
  b='\nB = '+expression(q,job,1)+' = '
 else:
  role=job.split('.')[1]
  if role=='plain':return ['Values:\nA = ','\nB = ','\nSum = {A} + {B} = ']
  tags={'short':['short','short'],'given':['given','given'],'flipA':['long','short'],'flipB':['short','long']}[role]
  a=f'A ({tags[0]}) = ';b=f'\nB ({tags[1]}) = '
 return [a,b,'\nSum = {A} + {B} = ']
def jobs(q):
 rng=random.Random(seed('order',q['id']))
 v=[(a,i) for a in arms for i in [0,1]]
 w=[(a,k) for a in arms for k in READS]
 rng.shuffle(v);rng.shuffle(w)
 return v+w
