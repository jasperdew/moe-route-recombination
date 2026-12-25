import unittest
from benchmark.bridge import *
class Bridge(unittest.TestCase):
 def test_shape(self):
  for k in CASES:
   frames=make(k,list);self.assertEqual(len(set(map(len,frames.values()))),1)
   for f in frames.values():
    self.assertFalse(any(t is not None and t.isdigit() for _,t in f))
    self.assertEqual(sum(t==None for _,t in f),sum(WIDTHS[k]))
    self.assertTrue(all(t==None for _,t in f[-CASES[k][0]:]))
 def test_answers(self):
  self.assertEqual(decode(1263,'50 70 14 02 40 50 0'),[50,70,140,240,500])
  self.assertEqual(decode(965,'11 03 00 36 37 4'),[110,300,36,374])
  self.assertEqual(decode(1287,'48 24 12 84'),[48,24,12,84])
