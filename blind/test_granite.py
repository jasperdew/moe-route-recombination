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
 def test_complete_row(self):
  q=draw()[0];p={a:['11']*3 for a in 'ORSP'}
  from unittest.mock import patch
  def record(k):
   s,r=keys(q,k)
   return dict(pred='11',out=12,prompt=digest(render(q,k,p).encode()),seed=s,route=r if indices(k) else None,
               trace=[],changed=0,raw=100,inp=100,prob=[.2,.3],seconds=1.)
  with patch('blind.granite.changes',return_value=0):
   validate([q],[dict(id=q['id'],calls={k:record(k) for k in todo(q,False)})])
