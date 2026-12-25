import unittest
from sprint.run import *
class Run(unittest.TestCase):
 def test_grid(self):
  fs=make(186003)[:24]
  v=grid(fs,MODES)
  self.assertEqual(len(v),1056)
  self.assertEqual(len(set(z['id'] for z in v)),1056)
  self.assertEqual(len(set(z['seed'] for z in v)),24)
  for z in v:self.assertNotIn('gold',z)
 def test_blind(self):
  f=make(186003)[0]
  self.assertEqual(grid([f],MODES),grid([dict(f,gold=42)],MODES))
 def test_clamp(self):
  z=challenge(186003,2)
  self.assertTrue(len(z)>0)
  for r in z:self.assertEqual(len(r['force']),4)
 def test_tail(self):
  self.assertEqual(cut(' + 53 = 67.\nNow'),(' + 53 = 67.',True))
  self.assertEqual(cut(' + 53 = 67.'),(' + 53 = 67.',False))
  self.assertEqual(cut('<|end_of_text|>'),('',True))
