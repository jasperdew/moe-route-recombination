"""Publish only structured arithmetic measurements and derived diagnostics.

The primary analysis runs against private raw checkpoints before projection.
Compare every summary field again using the public independent implementation.
"""
from pathlib import Path
import json,re,sys
from sprint.lock import ROOT
from sprint.design import digest
from sprint.analysis import report
from replication_audit.sprint_audit import audit,compare

def project(r):
 m=re.fullmatch(r'(?:\s*\+\s*([0-9]{1,3})\s*=\s*([0-9]{1,3}))?\s*[.!]?',r['tail'])
 expr='invalid' if not m else ([int(m[1]),int(m[2])] if m[1] else [])
 return dict(id=r['id'],digits=r['digits'],ended=r['ended'],tail_count=len(r['tail_ids']),
             top_digit=34<=r['next_ids'][4]<=43,expression=expr,
             top_match=all(t==34+int(c) for t,c in zip(r['next_ids'][4:],r['digits'][4:])))

def export(stage,private):
 p=ROOT/'results'/f'sprint-{stage}.json'
 original=report(stage);obj=json.loads(p.read_bytes())
 compare(original,audit(stage))
 obj['schema']='numeric-v1'
 for group in obj['batches']:
  group['raw_digest']=group['sha']
  group['batch']['records']=[project(r) for r in group['batch']['records']]
  group['sha']=digest(group['batch'])
 summary=ROOT/'results'/f'sprint-{stage}-summary.json'
 work=Path(private)/f'{stage}-share.json'
 work.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
 compare(original,audit(stage,work))
 backup=Path(private)/f'{stage}-unprojected.json'
 if backup.exists():raise FileExistsError(backup)
 p.rename(backup);work.rename(p)
 summary.write_text(json.dumps(original,indent=2,sort_keys=True)+'\n')
 return original['n']
if __name__=='__main__':print(export(*sys.argv[1:]))
