"""Secondary sensitivity check devised after dev and before the main run."""
from collections import Counter
import json,re,sys
from sprint.analysis import ROOT,check,unpack,make,cells,MODES
def line(a,b,text):
 s=text.strip()
 m=re.fullmatch(r'([0-9]{2})\s*\+\s*([0-9]{1,3})\s*=\s*([0-9]{1,3})\s*[.!]?',s)
 if m:
  x,y,t=map(int,m.groups())
  return sorted([x,y])==sorted([a,b]) and x+y==t
 return bool(re.fullmatch(str(a+b)+r'\s*[.!]?',s))
def inspect(stage):
 assert stage in ('dev','main')
 spec=check(stage);data=json.loads((ROOT/'results'/f'sprint-{stage}.json').read_text())
 if data.get('schema')=='numeric-v1':
  from replication_audit.sprint_audit import validate_data,plan
  rows=validate_data(spec,data,plan(stage))
 else:rows,_=unpack(spec,data)
 fs=make(spec['key']);fs=fs[:24] if stage=='dev' else fs[24:]
 output={}
 for m in MODES if stage=='dev' else ['fields','eq']:
  d=Counter();lengths=Counter();by=Counter();failure=Counter()
  for f in fs:
   for k,(_,a,b) in cells(f).items():
    r=rows[f"{f['id']}/{k}/{m}"];s=r['digits'][4:];expr=s+r['tail']
    if k in ('A','B','C'):
     from sprint.design import parse
     ans=parse(s,r['tail'],r['ended'])
     if ans is None:failure[k+'_invalid']+=1
     elif (ans==a+b)!=(k=='C'):failure[k+'_wrong_status']+=1
     continue
    valid=r['ended'] and line(a,b,expr)
    initial=int(s)==a+b
    # Position of the end of the validated answer, excluding its line terminator.
    pos=17+(r['tail_count'] if 'tail_count' in r else len(r['tail_ids']))-int(r['ended'])
    d['n']+=1;d['valid']+=valid;d['initial']+=initial
    d['wrong_prefix']+=not initial
    d['rescued_valid']+=valid and not initial
    d['lost']+=initial and not valid
    d['clean_equation']+=valid and '+' in expr
    d['copied_first_then_correct']+=valid and int(s)==a
    d['unrestricted_top1_matches_two_draws']+=r['top_match'] if 'top_match' in r else all(t==34+int(c) for t,c in zip(r['next_ids'][4:],s))
    lengths[str(pos) if r['ended'] else 'censored']+=1
    for j in range(17,30):by[str(j)]+=valid and pos<=j
  output[m]=dict(d,correct_by_position=dict(by),lengths=dict(lengths),control_failures=dict(failure))
 return output
if __name__=='__main__':print(json.dumps(inspect(sys.argv[1]),indent=2,sort_keys=True))
