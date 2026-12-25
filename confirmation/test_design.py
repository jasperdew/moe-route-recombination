import unittest
from confirmation.design import *
class Tests(unittest.TestCase):
 def test_new(self):
  old=excluded();qs=draw()
  self.assertEqual(len(qs),96)
  self.assertEqual(len({tuple(sorted(truth(q))) for q in qs}),96)
  for q in qs:
   self.assertNotIn(tuple(sorted(truth(q))),old)
   self.assertEqual(len(jobs(q)),28)
   for i in [0,1]:
    for j in [0,1]:
     expr=expression(q,i,j)
     self.assertEqual(sum(map(int,expr.replace(' ','').replace('-','+-').split('+'))),truth(q)[j])
 def test_blind(self):
  q=draw()[0];p=['12 34 46','20 33 53']
  for job in READS:
   src=prompt(q,p,job)
   self.assertEqual(src,prompt(dict(q,a=None,b=None),p,job))
   self.assertNotIn('46',src);self.assertNotIn('53',src)
   self.assertEqual(src.count('x_x'),2 if 'mask' in job else 0)
  for fmt in ['row','field']:
   for view in ['fwd','rev']:
    k=f'{fmt}.short.{view}'
    self.assertEqual(prompt(q,p,k),original(q,p,k))
 def test_counterfactual(self):
  p=['12 34 46','20 33 53']
  for j,cell in [('editA',(0,0)),('editB',(1,1)),('foilA',(1,0)),('foilB',(0,1))]:
   q=draw()[0]
   a=prompt(q,p,'field.short.fwd');b=prompt(q,p,'field.short.'+j)
   x=p[cell[0]].split()[cell[1]]
   self.assertEqual(a.replace(x,str(int(x)+1)),b)
