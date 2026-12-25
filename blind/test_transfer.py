import unittest
from blind.transfer import *

class Transfer(unittest.TestCase):
 def setUp(self):
  self.q=draw(1)[0];g=truth(self.q)
  a,b=('1' if digit!='1' else '2' for digit in g)
  self.p=[g[0]+b,a+g[1],a+b]
  self.d=dict(zip(['o0','o1','o2','r1','r2'],self.p+self.p[1:]))
 def test_isolation(self):
  other=dict(self.d,r2=truth(self.q))
  z=families('minimind',self.d,other)
  self.assertEqual(z,dict(O=self.p,R=self.p,N=self.p,T=self.p[:2]+[truth(self.q)]))
  self.assertFalse('T' in families('qwen',self.d,other))
  names=schedule(self.q,z)
  self.assertEqual(len(names),29)
  self.assertTrue('NC0' in names and 'TC1' not in names and 'TV' in names)
  self.assertEqual(prompt(self.q,'NC1',z),read(change(self.q,1),self.p))
  self.assertEqual(prompt(self.q,'RM1',z),read(self.q,self.p,'mask1'))
  self.assertEqual(prompt(self.q,'U',z),answer(problem(self.q)))
 def test_evidence(self):
  z={'N':self.p};g=truth(self.q);d={k:self.p[0] for k in schedule(self.q,z)}
  d.update(N=g,NV=g,NM2=g,NC0=truth(change(self.q,0)),NC1=truth(change(self.q,1)))
  self.assertTrue(metrics(self.q,z,d)['N_specific'])
  d['NM1']=g
  self.assertFalse(metrics(self.q,z,d)['N_dependent'])
 def test_trace(self):
  tr=[[pos,[1,2],[1,3]] for _ in range(8) for pos in (14,19)]
  self.assertEqual(dispatch(tr,14,19),16)
  for bad in (tr[1:],tr[::-1],[[14,[1,2],[1,1]]]+tr[1:]):
   with self.assertRaises(AssertionError):dispatch(bad,14,19)
 def test_copy(self):
  self.assertEqual(len(copies()),24)
  self.assertEqual(len(set(copies())),24)
 def test_keys(self):
  self.assertEqual(keys(self.q,'NC0'),keys(self.q,'F'))
