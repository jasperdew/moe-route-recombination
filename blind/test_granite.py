import unittest
from blind.granite import *
class Granite(unittest.TestCase):
 def test_schedule(self):
  q=draw()[0]
  for k in ['o1','p1','r1','s1']:
   self.assertEqual(keys(q,k)[0],keys(q,'o1')[0])
  self.assertEqual(keys(q,'R')[0],keys(q,'F')[0])
  self.assertEqual(len(indices('r2')),2)
  self.assertEqual(len(indices('s1')),2)
  self.assertFalse(indices('R'))
 def test_render(self):
  q=draw()[0];p={a:['12','34','56'] for a in 'ORSP'}
  for k in todo(q,True):self.assertIsInstance(render(q,k,p),str)
  self.assertEqual(render(q,'F',p).count('0')-1,6)
  self.assertEqual(render(q,'C0',p),read(change(q,0),p['R']))
 def test_exact(self):
  with self.assertRaises((ValueError,AssertionError)):validate([],[])
