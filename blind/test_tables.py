import unittest
from blind.tables import *
class Analysis(unittest.TestCase):
 def test_donors(self):
  self.assertEqual(category('12',['12','23','11']),'complete')
  self.assertEqual(category('12',['13','22','11']),'split')
  self.assertEqual(category('12',['13','23','11']),'missing')
 def test_partition(self):
  q=draw(1)[0];g=truth(q);a,b=['2' if x=='1' else '1' for x in g]
  p=[g[0]+b,a+g[1],a+b]
  z=decompose([(q,p,g,a+b),(q,[a+b]*3,a+b,g),(q,[g]*3,g,g)])
  self.assertEqual(z['split']['won'],1)
  self.assertEqual(z['missing']['lost'],1)
  self.assertEqual(z['complete']['both'],1)
  self.assertEqual(z['all']['correct_parts'],8)
  self.assertEqual(z['all']['distinct'],5)
 def test_intervals(self):
  self.assertAlmostEqual(upper(0,384),1-.05**(1/384))
  self.assertEqual(upper(1,1),1.)
  self.assertIsNone(upper(0,0))
  self.assertAlmostEqual(upper(3,10),.6066242,places=6)
 def test_adjustment(self):
  self.assertEqual(adjust(.03,.02),(.04,.04))
  self.assertEqual(adjust(.05,.4),(.1,.4))
  self.assertEqual(adjust(.9,.95),(1,1))
 def test_cost(self):
  costs={k:dict(calls=2,inp=14,out=4,seconds=.1) for k in ['o0','o1','o2','N','F']}
  self.assertEqual(bill(costs,costs,'N','F'),dict(calls=8,inp=56,out=16,seconds=.4))
 def test_random_reassembly(self):
  self.assertEqual(paths('12',['13','22','32']),2)
  self.assertEqual(paths('12',['12']*3),9)
  self.assertEqual(paths('12',['11']*3),0)
  p=distribution([0,2,9])
  self.assertEqual(len(p),4)
  for a,b in zip(p,[0,7/9,2/9,0]):self.assertAlmostEqual(a,b)
 def test_single(self):
  q=draw(1)[0];g=truth(q);bad='11' if g!='11' else '22'
  z=single_summary([(q,{'o0':g,'o1':bad,'o2':bad,'F':g,'U':bad}, {})])
  self.assertEqual(z,[1,0,0,1,0])
