import unittest
from benchmark.score import *
class Score(unittest.TestCase):
 def test_diagnostics(self):
  p=['12 14 26','22 35 57','24 31 55']
  self.assertEqual(indicators(p,12,35),dict(www=1,coverage=1,separate=1,opportunity=1,pass3=0,repeat=0))
  p[0]='12 35 47'
  self.assertEqual(indicators(p,12,35)['opportunity'],0)
 def test_control(self):
  b=dict(zip(['00','01','02','03','10','11','12','13','A','B','irrelevant'],[75,78,80,83]*2+[0,0,75]))
  self.assertTrue(control_result(b,0)['strict'])
  b['03']=82;self.assertFalse(control_result(b,0)['strict'])
 def test_pair(self):
  self.assertAlmostEqual(paired([1]*6,[0]*6)['p'],.03125)
  self.assertEqual(paired([1],[1])['p'],1)
 def test_row_validation(self):
  from benchmark.runner import validate
  with self.assertRaises(ValueError):validate('control0',{})
  with self.assertRaises(ValueError):validate('q0',{'calls':{},'q':tasks()[0]})
