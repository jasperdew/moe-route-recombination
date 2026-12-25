import unittest
from dispatch import verify_dispatch
class Dispatch(unittest.TestCase):
 def test_boundary(self):
  r=dict(pos=1,local=list(range(8)),ids=[0,1,2,3,4,8,9,10],weights=[.125]*8)
  self.assertTrue(verify_dispatch(r,r['ids'],True))
  self.assertRaises(AssertionError,verify_dispatch,r,r['local'],True)
  self.assertRaises(AssertionError,verify_dispatch,dict(r,pos=97),r['ids'],True)
  self.assertRaises(AssertionError,verify_dispatch,dict(r,pos=0),r['ids'],True)
