import unittest
from binding.scoring import *
class Scoring(unittest.TestCase):
 def test_demand(self):
  q=draw()[0];a,b=truth(q);p=[f'{a} {b+1} {a+b+1}',f'{a+1} {b} {a+b+1}']
  ans={k:'11 11 22' for k in READS}
  correct=f'{a} {b} {a+b}'
  ans['row.short.fwd']=correct
  z=metrics(q,p,ans);self.assertEqual(z['short_recovered'],1);self.assertFalse(z['short_strict'])
  ans['row.short.rev']=correct
  self.assertTrue(metrics(q,p,ans)['short_strict'])
  self.assertFalse(metrics(q,p,ans)['selective'])
  ans['row.flipA.fwd']=p[1];ans['row.flipB.fwd']=p[0]
  self.assertTrue(metrics(q,p,ans)['selective'])
  ans['row.short.mask1']=correct
  self.assertFalse(metrics(q,p,ans)['short_strict'])
  self.assertFalse(metrics(q,p,ans)['selective'])
 def test_missing(self):
  with self.assertRaises((ValueError,AssertionError)):summarize([],[])
