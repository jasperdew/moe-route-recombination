"""Reconstruct every prompt from earlier predictions. No runtime/model dependencies."""
from divergence.execution import *
from sprint.analysis import paired
def unpack(item,version,q,arm,job,prompt):
 row=item['row'];name=f'{arm}-{job}'
 assert item['q']==q['id'] and item['name']==name and item['version']==version and digest(row)==item['sha']
 assert row['prompt']==digest(prompt.encode()) and re.fullmatch('[0-9]{2} [0-9]{2} [0-9]{2}',row['text'])
 i=job if isinstance(job,int) else None
 stim=schedule(arm,i) if i is not None else set()
 key,route=seeds(q,arm,i)
 assert row['seed']==key and row['route']==(route if stim else None) and row['stim']==sorted(stim)
 assert (row['inp'],row['out'])==((55,48) if i is not None else (78,28))
 if stim:assert row['changed']==changes(row['trace'],True)
 else:assert not row['trace'] and row['changed']==0
 return row
def metrics(q,pair,answers):
 z=evaluate(q,pair,answers['full'])
 z.update(assess_controls(q,pair,answers))
 z['novel_selection']=z['recovered'] and not z['short_rule_exact']
 z['blind_strict']=z['blind_recovered'] and evaluate(q,pair,answers['blind_reverse'])['recovered'] and all(not evaluate(q,pair,answers[f'blind_mask{i}'])['total_correct'] for i in [0,1])
 for k in modes:
  z[k+'_exact']=evaluate(q,pair,answers[k])['exact']
 z['both_masked_correct']=evaluate(q,pair,answers['none'])['total_correct']
 z['either_total']=any(int(s[-2:])==sum(truth(q)) for s in pair)
 return z
def summarize(entries,replay):
 assert len(entries)==2944 and len(replay)==4
 for r in replay:assert changes(r['trace'],True)==r['changed']>0 and max(r['max_deltas'])>0
 db={(r['q'],r['name']):r for r in entries};v=check()
 stats={a:[] for a in (*arms,'planted')};cost={};lengths={};examples={}
 for q in tasks():
  calls={};pair={'planted':control_pair(q)}
  for arm,job in alljobs(q,'test'):
   name=f'{arm}-{job}';item=db[q['id'],name]
   if isinstance(job,int):prompt=candidate(q,job)
   else:
    if arm not in pair:pair[arm]=[calls[f'{arm}-{i}'] for i in (0,1)]
    prompt=synthesis(q,pair[arm],job)
   r=unpack(item,v,q,arm,job,prompt);calls[name]=r['text']
   assert lengths.setdefault(isinstance(job,int),r['inp'])==r['inp']
   group=arm if (job in (0,1,'full') and arm!='planted') else ('planted' if arm=='planted' else 'diagnostics')
   d=cost.setdefault(group,dict(calls=0,inp=0,out=0,seconds=0.,changed=0,interventions=0))
   d['calls']+=1
   for k in ('inp','out','seconds','changed'):d[k]+=r[k]
   d['interventions']+=len(r['trace'])
  examples[q['id']]={}
  for a in stats:
   ans={k:calls[f'{a}-{k}'] for k in modes}
   t=metrics(q,pair[a],ans);stats[a].append(t)
   examples[q['id']][a]={k:t[k] for k in ('opportunity','exact','recovered','strict','blind_strict','blind_recovered','short_rule_exact')}
 for k in ['inp','out','calls']:assert len({cost[a][k] for a in arms})==1
 contrasts={}
 for k in ('opportunity','recovered','strict','exact','blind_strict','short_rule_exact'):
  contrasts[k]={other:paired(*[[int(t[k]) for t in stats[arm]] for arm in ('target',other)]) for other in ['ordinary','sham']}
 return dict(stats={a:report(z) for a,z in stats.items()},cost=cost,contrasts=contrasts,examples=examples)
def report_all(folder=None):
 path=ROOT/'results/divergence.json'
 if folder:
  files=sorted(Path(folder).glob('div-*.json'))
  data=json.loads((Path(folder)/'replay.json').read_text())
  data['entries']=[json.loads(p.read_text()) for p in files]
 else:data=json.loads(path.read_text())
 assert check()==data['version']
 ans=summarize(data['entries'],data['replay'])
 if folder:
  with path.open('x') as out:json.dump(data,out,sort_keys=True,separators=(',',':'));out.write('\n')
 return ans
if __name__=='__main__':print(json.dumps(report_all(*sys.argv[1:]),indent=2,sort_keys=True))
