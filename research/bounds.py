"""Simultaneous binomial bounds for the two discordant cells, iid units only."""
import math
def upper(k,n):
 if k==n:return 1.
 lo,hi=0.,1.
 for _ in range(60):
  p=(lo+hi)/2
  cdf=math.fsum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1))
  if cdf>.0125:lo=p
  else:hi=p
 return hi
def interval(w,l,n):
 return [100*(1-upper(n-w,n)-upper(l,n)),100*(upper(w,n)+upper(n-l,n)-1)]
