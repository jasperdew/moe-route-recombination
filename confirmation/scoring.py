"""Reconstruct every prompt and count all 96 assigned items in each arm."""
import re
from confirmation.execution import *
from sprint.analysis import paired
def unpack(item,version,q,arm,job,source):
 row=item['row']
 assert item['q']==q['id'] and item['name']==f'{arm}-{job}' and item['version']==version and digest(row)==item['sha']
 assert row['prompt']==digest(source.encode()) and re.fullmatch('[0-9]{2} [0-9]{2} [0-9]{2}',row['text'])
 i=job if isinstance(job,int) else None
 stim=schedule(arm,i) if i is not None else set()
 key,route=seeds(q,arm,i)
 assert row['seed']==key and row['route']==(route if stim else None) and row['stim']==sorted(stim)
 assert (row['inp'],row['out'])==((63,56) if i is not None else (78,31))
 if stim:assert row['changed']==changes(row['trace'],True)
 else:assert not row['trace'] and row['changed']==0
 return row
def metrics(q,pair,answers):
 assert set(answers)==set(READS)
 v={k:evaluate(q,pair,s) for k,s in answers.items()}
 base=v['row.short.fwd']
 z={k:base[k] for k in ('www','coverage','individual','separate','leak','opportunity','short_rule_exact','short_rule_recovered','complete_candidate','short_hits','long_hits')}
 u=[list(map(int,t.split())) for t in pair]
 z['fits']=all(a+b<=99 for a,b,t in u)
 z['consistent']=all(a+b==t for a,b,t in u)
 z['overflows']=sum(a+b>99 for a,b,t in u)
 z['clean_opportunity']=z['consistent'] and z['opportunity']
 for fmt in ['field','row']:
  tag=fmt+'.short.'
  f,r=v[tag+'fwd'],v[tag+'rev']
  z[fmt+'_exact']=f['exact']
  z[fmt+'_both_exact']=f['exact'] and r['exact']
  z[fmt+'_recovered']=f['recovered']
  z[fmt+'_both']=f['recovered'] and r['recovered']
  z[fmt+'_strict']=z[fmt+'_both'] and all(not v[tag+'mask'+k]['total_correct'] for k in '01')
  z[fmt+'_clean_strict']=z[fmt+'_strict'] and z['consistent']
 a,b=truth(q)
 for k in EDITS:
  x=a+int(k=='editA');y=b+int(k=='editB')
  z[k]=answers['field.short.'+k]==f'{x} {y} {x+y}'
 z['selective']=z['field_clean_strict'] and z['short_rule_exact'] and all(z[k] for k in EDITS)
 return z
def summarize(entries,replay):
 assert len(entries)==2688 and len(replay)==4
 for r in replay:assert changes(r['trace'],True)==r['changed']>0 and max(r['max_deltas'])>0
 db={(r['q'],r['name']):r for r in entries};v=check()
 stats={a:[] for a in arms};cost={}
 for q in draw():
  calls={};pair={}
  for arm,job in jobs(q):
   name=f'{arm}-{job}';item=db[q['id'],name]
   if isinstance(job,int):source=problem(q,job)
   else:
    if arm not in pair:pair[arm]=[calls[f'{arm}-{i}'] for i in (0,1)]
    source=prompt(q,pair[arm],job)
   r=unpack(item,v,q,arm,job,source);calls[name]=r['text']
   grp='candidates' if isinstance(job,int) else job
   d=cost.setdefault(arm,{}).setdefault(grp,dict(calls=0,inp=0,out=0,seconds=0.,changed=0,interventions=0))
   d['calls']+=1
   for k in ('inp','out','seconds','changed'):d[k]+=r[k]
   d['interventions']+=len(r['trace'])
  for a in arms:stats[a].append(metrics(q,pair[a],{k:calls[f'{a}-{k}'] for k in READS}))
 def cmp(a,k,b,l):return paired([int(t[k]) for t in stats[a]],[int(t[l]) for t in stats[b]])
 contrasts={arm:cmp(arm,'field_clean_strict',arm,'row_clean_strict') for arm in arms}
 secondary={arm:cmp(arm,'field_strict',arm,'row_strict') for arm in arms}
 fits={}
 for arm in arms:
  subset=[z for z in stats[arm] if z['fits']]
  fits[arm]=paired(*[[int(z[k+'_strict']) for z in subset] for k in ['field','row']]) if subset else None
 routing={key:cmp('target',key,'ordinary',key) for key in ('opportunity','clean_opportunity','field_clean_strict','field_exact','row_exact','selective')}
 totals={arm:{key:sum(t[key] for t in values) for key in values[0]} for arm,values in stats.items()}
 return dict(totals=totals,contrasts=contrasts,secondary=secondary,fits=fits,routing=routing,cost=cost)
def report_all(folder=None):
 path=ROOT/'results/confirmation.json'
 if folder:
  files=sorted(Path(folder).glob('confirm-*.json'))
  data=json.loads((Path(folder)/'replay.json').read_text())
  data['entries']=[json.loads(p.read_text()) for p in files]
 else:data=json.loads(path.read_text())
 assert check()==data['version']
 ans=summarize(data['entries'],data['replay'])
 if folder:
  with path.open('x') as out:json.dump(data,out,sort_keys=True,separators=(',',':'));out.write('\n')
 return ans
if __name__=='__main__':print(json.dumps(report_all(*sys.argv[1:]),indent=2,sort_keys=True))
