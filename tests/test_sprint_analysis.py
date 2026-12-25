import unittest
from sprint.analysis import *
class Analysis(unittest.TestCase):
 def test_intervals(self):
  self.assertAlmostEqual(bounds(0,20)[1],1-.0125**(1/20))
  self.assertAlmostEqual(bounds(20,20)[0],.0125**(1/20))
  self.assertAlmostEqual(bounds(12,35)[0],1-bounds(23,35)[1])
  self.assertEqual(paired([1]*9,[0]*9)['p'],2/512)
  self.assertLess(paired([0]*12,[1]*12)['ci'][1],0)
 def test_gate(self):
  self.assertTrue(gate([2,1,0]))
  self.assertFalse(gate([8,0,0]))
  self.assertFalse(gate([2,1,-1]))
 def test_records(self):
  spec=check('dev')
  with self.assertRaises(ValueError): unpack(spec,dict(version=digest(spec),batches=[]))
 def test_counterfactual(self):
  rows={r['id']:dict(digits=r['force']+str(int(r['force'][:2])+int(r['force'][2:])),tail='',ended=True) for r in challenge(186003,96)}
  d=sign(rows,186003)
  self.assertEqual(d['edit']['source']['written'],96)
  self.assertEqual(d['edit']['written']['written'],96)
  self.assertEqual(d['switch']['base'],0)
  self.assertEqual(d['base']['eq']['sum'],96)
  self.assertEqual(d['contrasts']['eq_pipe']['p'],1.)
