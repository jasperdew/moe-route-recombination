import unittest
from cloud.prep import *
class Prep(unittest.TestCase):
 def test_manifest(self):
  v,k=prepare()
  self.assertEqual(len(v),1200)
  self.assertEqual(len({j['id'] for j in v}),1200)
  self.assertEqual(len({j['family'] for j in v if j['kind']=='gsm'}),600)
  for j in v:
   self.assertNotIn('gold',j)
   if j['kind']=='multi':
    r=k[j['id']];a,b,c,d,e,f=r['inputs'];x=a*b+c;y=d*e-f
    self.assertEqual(r['gold'],[x+y,x-y,x*y,2*x+y][r['op']])
  self.assertEqual((v,k),prepare())
 def test_cost(self):
  self.assertEqual(calls(600),44400)
  self.assertLess(estimate(600,2)['euros'],estimate(600,1)['euros'])
  self.assertGreater(estimate(600,1)['euros'],estimate(60,1)['euros'])
  self.assertEqual(estimate(600,1)['hours'],sum(estimate(600,1)['model_hours'])+4)
  self.assertGreater(required(.2,.05),600)
  self.assertLess(required(.1,.05),400)
