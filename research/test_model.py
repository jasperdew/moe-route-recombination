import unittest,numpy as np,mlx.core as mx
import model as m
class Verify(unittest.TestCase):
 def test_select(self):
  z=mx.array(np.arange(32,dtype='f')[None,:]/20)
  for pos in (0,1,96,97):
   i,w=m.choose(z,pos,123,False)
   ids=i.tolist()[0]
   self.assertEqual(len(set(ids)),8)
   self.assertEqual(ids[:5],[31,30,29,28,27])
   self.assertEqual(ids==list(range(31,23,-1)),pos in (0,97))
   np.testing.assert_allclose(np.array(w),np.array(mx.softmax(z[:,ids],axis=-1)),atol=1e-6)
 def test_empty_cache_and_cap(self):
  class Dummy:
   def encode(self,q):return [1,2]
   def step(self,x,cache,p,r,mild,trace):
    if not p:self_empty.append(len(cache))
    cache.append(1)
    return mx.array([[-100.,0.,-100.]])
   def decode(self,ids):return str(ids)
  self_empty=[]
  for r in [None,55]:
   out=m.generate(Dummy(),'q',42,r,limit=4)
   self.assertEqual((out['out'],out['cut']),(4,True))
  self.assertEqual(self_empty,[0,0])
