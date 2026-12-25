from sprint.design import *
import math
def family(f,rows):
 v=cells(f)
 assert set(v)==set(rows)
 checks=[];ext=[];both=[];ordered=[];copies=[];cut=[];op=[]
 for k,(_,a,b) in v.items():
  r=rows[k];s=r['digits'];assert re.fullmatch('[0-9]{6}',s)
  x,y,t=int(s[:2]),int(s[2:4]),int(s[4:])
  mature=parse(s[4:],r['tail'],r['ended'])
  if k in ('A','B'):
   checks.append(t!=a+b);ext.append(mature is not None and mature!=a+b);continue
  matched=sorted([x,y])==sorted([a,b])
  checks.append(t==a+b and matched);ext.append(mature==a+b and matched)
  if k!='C':
   both.append(matched);ordered.append((x,y)==(a,b));copies.append(t in (a,b));cut.append(t==a+b)
   op.append(mature==a+b)
 return dict(strict=int(all(checks)),continued=int(all(ext)),crossed=int(all(checks[:8])),complete=int(all(ext[:8])),extract=sum(both),ordered=sum(ordered),copy=sum(copies),right=sum(cut),extended=sum(op))
def contrast(a,b):
 assert len(a)==len(b)>0
 w=sum(x>y for x,y in zip(a,b));l=sum(x<y for x,y in zip(a,b));m=w+l
 return dict(n=len(a),a=sum(a),b=sum(b),wins=w,losses=l,pp=100*(w-l)/len(a),p=min(1.,2*sum(math.comb(m,i) for i in range(min(w,l)+1))/2**m))
