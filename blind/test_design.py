import unittest
from blind.design import *
class Tests(unittest.TestCase):
 def test_grid(self):
  qs=draw()
  self.assertEqual(len(qs),384)
  self.assertEqual(len({problem(q) for q in qs}),384)
  self.assertEqual(qs,draw())
  self.assertEqual(set(Counter(q['kind'] for q in qs).values()),{128})
  for q in qs:
   self.assertRegex(truth(q),'^[1-9]{2}$')
   for k in (0,1,2):self.assertNotIn('short',problem(q,k))
   self.assertEqual(len({problem(q,k) for k in (0,1,2)}),3)
 def test_blind(self):
  q=draw()[0];p=['12','34','56']
  self.assertEqual(read(q,p),read(dict(q,gold='99'),p))
  for k in ['forward','reverse','fresh','swap','mask0','mask1','mask2']:
   s=read(q,p,k)
   self.assertTrue(s.startswith(problem(q)))
   self.assertEqual(s.count('0')-problem(q).count('0')-1,6 if k=='fresh' else 2 if k.startswith('mask') else 0)
 def test_control(self):
  for q in draw():
   for j in [0,1]:
    a=truth(q);b=truth(change(q,j))
    self.assertNotEqual(a[j],b[j]);self.assertEqual(a[1-j],b[1-j])
