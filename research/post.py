from core import *
from bounds import interval
from stats import pair
import math
def same(x,y):
 def lines(s):return [l for l in s.splitlines() if l.startswith('FACT:')]
 return len(lines(x))==2 and lines(x)==lines(y)
def explore():
 rows=json.loads(Path('runs/test.json').read_text())
 for x in rows:
  d=json.loads(Path('runs/test',x['id']+'.json').read_text())['result']
  c=d['calls']
  sources=[c[k]['text'] for k in ('O1','R2','R3')]
  y=c['Rparts']['text']
  x['firstmatch']=same(sources[d['order'][0]],y)
  x['match']=any(same(s,y) for s in sources)
  x['hasnumber']=number(x['answer']) in [number(v) for s in sources for _,t in facts(s) for v in re.findall(NUM,t)]
  x['allequal']=len({x['values'][k] for k in ('O1','R2','R3')})==1
 def f(xs):
  return dict(n=len(xs),first=sum(r['firstmatch'] for r in xs),match=sum(r['match'] for r in xs),hasnumber=sum(r['hasnumber'] for r in xs),parts=sum(r['Rparts'] for r in xs),fresh=sum(r['Fresh'] for r in xs),equal=sum(r['allequal'] for r in xs))
 www=[x for x in rows if x['R']=='WWW']
 w=[x for x in www if x['Rparts']]
 wins=sum(x['Rparts']-x['Fresh']==1 for x in www)
 losses=sum(x['Fresh']-x['Rparts']==1 for x in www)
 p=(wins+losses)/len(www)
 n20=math.ceil(20/p)
 return dict(all=f(rows),www=f(www),wins=f(w),hasC=f([x for x in rows if 'C' in x['R']]),unanimous=f([x for x in www if x['allequal']]),bounds=interval(wins,losses,len(www)),target20=n20,additional=math.ceil((n20-len(www))*len(rows)/len(www)),Rpass_vs_O=pair(rows,'Rpass','Opass'),Rrepeat_vs_O=pair(rows,'Rrepeat','Orepeat'))
if __name__=='__main__':
 d=explore();print(d);Path('logs/post.json').write_text(json.dumps(d,indent=2))
