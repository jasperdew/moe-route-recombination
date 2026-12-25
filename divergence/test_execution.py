import unittest
from divergence.execution import *
class Execution(unittest.TestCase):
 def test_sequences(self):
  q=tasks()[0]
  def enc(s):return [34+int(k) if k.isdigit() else ord(k)+100 for k in s]
  for i in (0,1,None):
   plan=layout(q if i is not None else None,i,enc)
   self.assertEqual(''.join(k for k,t in plan if t is None),'AABBTT')
   self.assertEqual([j for j,(k,t) in enumerate(plan) if k=='cue'],[1,2])
   self.assertEqual([t for k,t in plan if isinstance(t,str)],list('0123'))
   for arm in arms:
    if i is not None:self.assertEqual(sum(k in schedule(arm,i) for k,t in plan),0 if arm=='ordinary' else 2)
 def test_blind_seeds(self):
  for q in tasks():
   for i in (0,1):
    seedset={seeds(q,arm,i) for arm in arms}
    self.assertEqual(len(seedset),1)
   self.assertNotEqual(seeds(q,'ordinary',0),seeds(q,'ordinary',1))
 def test_audit(self):
  z=list(range(8))
  self.assertEqual(changes([[z,z]]*48,False),0)
  self.assertEqual(changes([[z,z[:5]+[9,10,11]]]*48,True),48)
  for bad in ([2]*8,z[::-1],z[:5]+[7,8,32]):
   with self.assertRaises(AssertionError):changes([[z,bad]]*48,True)
 def test_control(self):
  q=tasks()[0]
  self.assertEqual(len(set(alljobs(q,'test'))),46)
 def test_blind_attribution(self):
  q=tasks()[0];pair=control_pair(q)
  for variant in ['blind_reverse','blind_mask0','blind_mask1']:
   p=synthesis(q,pair,variant)
   self.assertNotIn('short',p);self.assertEqual(p.count('(given)'),4)
   self.assertEqual(p.count('x_x'),0 if variant.endswith('reverse') else 2)
