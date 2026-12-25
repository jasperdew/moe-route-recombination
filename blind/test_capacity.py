from collections import Counter
import unittest
from blind.capacity import *
class Capacity(unittest.TestCase):
 def test_donors(self):
  self.assertEqual(len(fixtures()),24)
  self.assertEqual(len(set(x['pair'] for x in fixtures())),24)
  self.assertEqual(Counter(tuple(x['positions']) for x in fixtures()),Counter({(i,j):4 for i in range(3) for j in range(3) if i!=j}))
  for x in fixtures():
   self.assertEqual(len(set(x['a'])),3);self.assertEqual(len(set(x['b'])),3)
   src=[a+b for a,b in zip(x['a'],x['b'])]
   for k in ('forward','switched'):
    self.assertNotIn(target(x,k),src)
   self.assertEqual(x['pair'],target(x,'forward'))
   self.assertNotEqual(target(x,'forward'),target(x,'switched'))
   self.assertEqual(stimulus(x,'forward').splitlines()[:2],stimulus(x,'switched').splitlines()[:2])
 def test_gate(self):
  d=[{k:target(x,k) for k in TASKS} for x in fixtures()]
  self.assertEqual(score(d)['both'],24)
  for r in d:r['switched']=r['forward']
  self.assertEqual(score(d)['both'],0)
  with self.assertRaises(AssertionError):score(d[:-1])
