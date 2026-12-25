import unittest
from benchmark.transfer import *
class Transfer(unittest.TestCase):
 def test_targets(self):
  self.assertEqual([target(k,0,0) for k in CASES],[84,500,374])
  for k in CASES:
   v=variants(k)
   self.assertEqual(len(v),12)
   self.assertEqual(len({t for p,t in v.values()}),4)
   for label,(p,t) in v.items():
    self.assertNotIn(str(t),p)
    self.assertEqual(len(str(t)),CASES[k][0])
   self.assertNotIn('Source A',v['dropA'][0])
   self.assertNotIn('Source B',v['dropB'][0])
 def test_gate(self):
  t={k:v for k,(p,v) in variants(1263).items()}
  self.assertFalse(check(1263,t)['strict'])
  t.update(dropA=0,dropB=0,neither=0)
  self.assertTrue(check(1263,t)['strict'])
  t['rev11']+=1
  self.assertFalse(check(1263,t)['strict'])
 def test_three_argument_frame(self):
  self.assertEqual(len(output_frame(3)(list,True,None)),len("Answer = ")+3)
