import unittest
from decode2 import *
class Decode(unittest.TestCase):
 def test_line(self):
  self.assertEqual(first_line('2 + 3 = 5\nMore text'),'2 + 3 = 5')
  self.assertIsNone(first_line('2 + 3 = 5'))
  self.assertEqual(first_line('2 + 3 = 5<|end_of_text|>'),'2 + 3 = 5')
 def test_seeds(self):
  self.assertNotEqual(key('id','token',1),key('id','route',1))
  self.assertEqual(key('id','token',1),key('id','token',1))
 def test_cap(self):
  from tokenizers import Tokenizer
  class Dummy:
   t=Tokenizer.from_file('cache/model/tokenizer.json')
   def encode(self,q):return [1,2]
   def step(self,x,cache,p,r,*args):
    if p==0:assert len(cache)==0
    cache.append(1)
    return mx.array([[0.,100.,0.]])
  for r in (3,None):
   d=generate(Dummy(),'q',10,r,cap=14)
   self.assertEqual(d['out'],14);self.assertTrue(d['cut'])
