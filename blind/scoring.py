"""Offline scorer. All comparisons use assigned items unless labelled conditional."""
from blind.design import *
from sprint.analysis import paired
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
CANDS=['o0','o1','o2','r1','r2','s1','s2','p1','p2']
READS=['O','R','S','P','F','X','V','U']
EXTRA=['M0','M1','M2','C0','C1']
def todo(q,extra):return CANDS+READS+(EXTRA if extra else [])
def pools(preds):
 return {a:[preds['o0'],preds[a.lower()+'1'],preds[a.lower()+'2']] for a in 'ORSP'}
def opportunity(g,p):
 return g not in p and all(any(s[i]==v for s in p) for i,v in enumerate(g))
def vote(p):
 return ''.join(Counter(t).most_common(1)[0][0] for t in zip(*p))
def select(p,x):
 return max(p,key=lambda s:sum(a==b for a,b in zip(s,x)))
def causal(q,p,d):
 g=truth(q);e=opportunity(g,p);a=e and d['R']==g
 rev=a and d['V']==g
 dep=rev and all(any(s[j]==g[j] and d['M'+str(i)]!=g for i,s in enumerate(p)) for j in [0,1])
 unique=dep and all(sum(s[j]==g[j] for s in p)==1 for j in [0,1])
 edits=dep and all(d['C'+str(j)]==truth(change(q,j)) for j in [0,1])
 strong=edits and all(d[k]!=g for k in ('F','U','X'))
 stable=unique and all(d['M'+str(i)]==g for i,s in enumerate(p) if s[0]!=g[0] and s[1]!=g[1])
 return dict(recovered=a,reversed=rev,dependent=dep,unique=unique,edited=edits,strong=strong,
             specific=strong and stable and read(q,p)!=read(q,p,'swap') and read(q,p)!=read(q,p,'reverse'))
def render(q,k,p):
 if k in CANDS:return answer(problem(q,int(k[1]) if k[0]=='p' else 0))
 if k=='U':return answer(problem(q))
 if k in 'ORSP':return read(q,p[k])
 if k[0]=='C':return read(change(q,int(k[1])),p['R'])
 mode={'V':'reverse','F':'fresh','X':'swap'}.get(k,'mask'+k[1:])
 return read(q,p['R'],mode)
def measure(q,calls):
 g=truth(q);d={k:r['pred'] for k,r in calls.items()};ps=pools(d)
 z={k:d[k]==g for k in READS}
 for a,p in ps.items():
  v=[p[i] for i in q['order']]
  z.update({a+'_wrong':g not in p,a+'_opportunity':opportunity(g,p),a+'_oracle':g in p,
            a+'_vote':vote(v)==g,a+'_choose':select(v,d[a])==g,
            a+'_repeat':len(set(p))<3,a+'_four':vote(v+[d['U']])==g})
 z.update(causal(q,ps['R'],d))
 return z
def summary(qs,rows):
 assert len(qs)==len(rows)>0 and [q['id'] for q in qs]==[r['id'] for r in rows]
 vals=[measure(q,r['calls']) for q,r in zip(qs,rows)]
 def comp(a,b,idx=None):
  seq=vals if idx is None else [vals[i] for i in idx]
  return paired(*[[int(v[k]) for v in seq] for k in (a,b)]) if seq else None
 contrasts={k:comp('R',k) for k in ['F','U','X','O','P','S','R_vote','R_four','R_choose','V']}
 contrasts['coverage']=comp('R_opportunity','O_opportunity')
 contrasts['conditional']=comp('R','F',[i for i,v in enumerate(vals) if v['R_wrong']])
 contrasts['both_wrong']=comp('R','O',[i for i,v in enumerate(vals) if v['R_wrong'] and v['O_wrong']])
 parts={}
 for kind in ['logic','plan','docs']:
  ix=[i for i,q in enumerate(qs) if q['kind']==kind]
  parts[kind]={k:sum(vals[i][k] for i in ix) for k in vals[0]}
  parts[kind]['contrast']=comp('R','F',ix)
 return dict(n=len(vals),totals={k:sum(r[k] for r in vals) for k in vals[0]},effects=contrasts,domains=parts,
             examples=[qs[i]['id'] for i,v in enumerate(vals) if v['dependent']])
