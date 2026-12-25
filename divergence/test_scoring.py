import unittest
from divergence.scoring import *
class Scoring(unittest.TestCase):
 def test_missing(self):
  with self.assertRaises((ValueError,AssertionError)):summarize([],[])
 def test_controls(self):
  q=tasks()[0];pair=control_pair(q);ans={k:'11 11 22' for k in modes}
  ans['full']=ans['reverse']=short_rule(pair);ans['swap']=short_rule(pair,True)
  z=metrics(q,pair,ans)
  self.assertTrue(z['strict'])
  self.assertTrue(z['follows_swap'])
  self.assertFalse(z['blind_recovered'])
  self.assertFalse(z['novel_selection'])
  self.assertTrue(z['recovered'])
  self.assertEqual(z['short_hits'],2)
 def test_control_recompute(self):
  q=tasks()[0];pair=control_pair(q);ans={k:short_rule(pair) for k in modes}
  z=metrics(q,pair,ans)
  self.assertFalse(z['strict'])
  self.assertFalse(z['blind_strict'])
  self.assertTrue(z['blind_recovered'])
