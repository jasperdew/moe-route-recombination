import unittest
from external_check.score import *
class Scores(unittest.TestCase):
 def test_missing(self):
  with self.assertRaises((AssertionError,ValueError)):summarize({}, {})
 def test_strict(self):
  q=draw()[0];a,b=truth(q);p=[f'{a} {b+1} {a+b+1}',f'{a+1} {b} {a+b+1}']
  ans={r:"11 22 33" for r in read_modes()}
  for v in ['fwd','rev']:ans['row.short.'+v]=f'{a} {b} {a+b}'
  z=one(q,p,ans);self.assertTrue(z['short_strict']);self.assertFalse(z['given_strict'])
  ans['row.short.mask1']=ans['row.short.rev']
  self.assertFalse(one(q,p,ans)['short_strict'])
