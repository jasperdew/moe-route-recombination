import unittest
from binding.execution import *
class Run(unittest.TestCase):
 def test_shape(self):
  q=draw()[0];enc=lambda s:list(s.replace('short','S').replace('long','L').replace('given','G'))
  for job in [0,1]+READS:
   plan=layout(q,job,enc)
   self.assertEqual(''.join(k for k,t in plan if t is None),'AABBTT')
   self.assertEqual([j for j,(k,t) in enumerate(plan) if k=='cue'],[1,2])
  def diff(a,b):
   x=layout(q,'row.'+a+'.fwd',enc);y=layout(q,'row.'+b+'.fwd',enc)
   return sum(i!=j for i,j in zip(x,y))
  self.assertEqual(diff('given','short'),2)
  self.assertEqual(diff('short','flipA'),1)
 def test_jobs(self):
  q=draw()[0]
  self.assertEqual(len(set(jobs(q))),60)
  self.assertTrue(all(isinstance(j,int) for a,j in jobs(q)[:6]))
