from study import *
from core import parse
from collections import Counter
import math
def contrast(rows,a,b):
 n=len(rows)
 if not n:return {'n':0}
 groups={}
 for r in rows:groups.setdefault(r['family'],[]).append(int(r[a])-int(r[b]))
 d=[v for g in groups.values() for v in g];w=d.count(1);l=d.count(-1);m=len(groups)
 p=min(1.,2*sum(math.comb(w+l,i) for i in range(min(w,l)+1))/2**(w+l)) if m==n else None
 ci=None
 if m>=10 and w+l:
  x=np.array([[sum(g),len(g)] for g in groups.values()])
  z=np.random.default_rng(250126).multinomial(m,[1/m]*m,size=10000)@x
  ci=np.percentile(100*z[:,0]/z[:,1],[2.5,97.5]).tolist()
 return dict(n=n,groups=m,w=w,l=l,delta=100*(w-l)/n,p=p,ci=ci)
def mechanism(parts,a,codes,b):
 ix=[[i+1 for i,g in enumerate(parts) if len(g)>j and value(g[j])==a[k]] for j,k in enumerate('AB')]
 leak=any(strict(x)==a['gold'] for g in parts for s in g for x in re.findall(r'[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?',s))
 comp=codes=='WWW' and all(ix) and set(ix[0]).isdisjoint(ix[1])
 unique=comp and list(map(len,ix))==[1,1]
 strong=unique and not leak and b['hidden'] and b['rotate'] and not any(b[n] for n in ['fresh','neutral','maskone1','maskone2','maskone3']+['maskdrop'+str(g[0]) for g in ix])
 return dict(sources=ix,leak=leak,complement=comp,unique=unique,strong=bool(strong))
def score(row,keys):
 x=row['row'];k=x['id'];a=keys[k];c=row['calls'];pair=x['kind']=='pair'
 v={j:extract(z) if 'fields' in z else parse(z['text'],z['cut']) for j,z in c.items()}
 b={j:int(t==Decimal(a.get(j,a['gold']))) for j,t in v.items()}
 status={j:'X' if v[j] is None else 'C' if b[j] else 'W' for j in c}
 r=dict(id=k,family=x['family'],kind=x['kind'],status=status,**b)
 if x['kind']=='hidden':
  assert len({z['inp'] for j,z in c.items() if j!='fresh'})==1
  r['joint']=int(b['both'] and b['reverse'] and b['changeA'] and b['changeB'] and not any(b[j] for j in ['left','right','fresh','neither']))
  r['joint_valid']=int(r['joint'] and 'X' not in status.values())
  return r
 assert c['hidden']['inp']==c['neutral']['inp'] and c['relay']['inp']==c['retry']['inp']
 assert all(z['inp']==c['hidden']['inp'] for j,z in c.items() if j.startswith('mask'))
 assert all((z['route'] is not None)==(j in ('R2','R3')) for j,z in c.items())
 for i in ['2','3']:assert c['R'+i]['token_seed']==c['O'+i]['token_seed']
 for tag,pool in [('R',SOURCES),('O',('O1','O2','O3'))]:
  codes=''.join(status[j] for j in pool)
  r[tag+'WWW']=int(codes=='WWW');r[tag+'pass']=int('C' in codes)
  wrong=[v[j] for j in pool if status[j]=='W']
  r[tag+'repeat']=int(len(wrong)>len(set(wrong)))
 r['joint']=r['RWWW']*r['OWWW']
 r['copy']=int(v['full'] is not None and v['full'] in [v[j] for j in SOURCES])
 r['kept']=sum(len(lines(c[j],pair,'checked').splitlines()) for j in SOURCES)
 if pair:
  parts=[[s if len(s)<=160 and 'FINAL:' not in s else '' for s in c[j]['fields'][:2]] for j in SOURCES]
  r.update(mechanism(parts,a,''.join(status[j] for j in SOURCES),b))
  r['strong_valid']=int(r['strong'] and all(status[j]!='X' for j in ['fresh','neutral','maskone1','maskone2','maskone3']+['maskdrop'+str(g[0]) for g in r['sources']]))
  r['recovered']=int(r['complement'] and b['hidden'])
  r['clean']=int(r['recovered'] and not r['leak'])
 return r
def report(rows,stage):
 ident=[s['id'] for s in rows];assert len(ident)==len(set(ident))
 names=rows[0]['status']
 totals={j:sum(r[j] for r in rows) for j in rows[0] if isinstance(rows[0][j],int)}
 invalid={j:sum(r['status'][j]=='X' for r in rows) for j in names}
 out=dict(n=len(rows),sums=totals,invalid=invalid)
 if stage=='hidden':return out
 for tag in ['all','RWWW','joint','complement']:
  subset=[r for r in rows if tag=='all' or r.get(tag)]
  if not subset:continue
  out[tag]={a+'-'+b:contrast(subset,a,b) for a,b in [('hidden','fresh'),('hidden','neutral'),('hidden','ordinary'),('hidden','full'),('checked','hidden'),('conflict','hidden'),('transfer','sham'),('transfer','hidden'),('Rrepeat','Orepeat'),('Rpass','Opass'),('O1','legacy'),('free','full')]}
  out[tag]['correct']={j:sum(r[j] for r in subset) for j in names}
 return out
def analyze():
 cfg=json.loads((D/'lock.json').read_text());h=sha(cfg)
 assert files()==cfg['files']
 keys=json.loads((D/'data/keys.json').read_text());out={}
 for stage in ('control','test'):
  rows=[];cost={};raw=json.loads((D/'data'/f'{stage}.json').read_text())
  assert len(raw)==cfg['controls' if stage=='control' else 'n']
  for x in raw:
   r=read(D/'runs'/f"{stage}_{x['id']}.json",h);assert r['row']==x
   c=r['calls'];assert len(c)=={'pair':25,'gsm':19,'hidden':8}[x['kind']]
   rows.append(score(r,keys));t=cost.setdefault(x['kind'],{})
   pools={j:[j] for j in c}
   if stage=='test':
    for j in ('fresh','neutral','hidden','full','ordinary','checked','conflict','transfer','sham'):
     pools['total_'+j]=list(('O1','O2','O3') if j=='ordinary' else SOURCES)+({'transfer':['relay'],'sham':['retry']}.get(j,[]))+[j]
   for j,group in pools.items():
    u=t.setdefault(j,Counter())
    for i in group:
     u.update({w:c[i][w] for w in ('inp','out','seconds')});u['calls']+=1
  dump(D/'results'/f'{stage}.json',rows)
  for kind,t in cost.items():
   out[kind]=report([r for r in rows if r['kind']==kind],kind)
   out[kind]['cost']=t
 dump(D/'results/summary.json',out)
 print('Checked',h,{k:v['n'] for k,v in out.items()})
if __name__=='__main__':analyze()
