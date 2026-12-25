import unittest
from external_check.run import *
class Check(unittest.TestCase):
 def test_selection(self):
  fs=sample48()
  self.assertEqual(len(fs),48)
  self.assertEqual(len(set(z['id'] for z in fs)),48)
  self.assertTrue(min(f['id'] for f in fs)>=24)
  self.assertEqual(set(Counter(map(stratum,fs)).values()),{4})
  self.assertEqual(len(grid(fs,['eq','fields'])),1056)
 def test_blind(self):
  f={q['id']:['12 13 25','34 15 49'] for q in draw()};z=readouts(f)
  self.assertEqual(len(z),768)
  for t in z:
   self.assertNotIn('49',t['prompt'])
   self.assertNotIn('25',t['prompt'])
   self.assertEqual(t['force'],'')
 def test_end(self):
  self.assertEqual(cut(' + 12 = 34<|im_end|>'),(' + 12 = 34',True))
  self.assertEqual(cut(' + 12 = 34\n\nAfter'),(' + 12 = 34',True))
  self.assertEqual(cut(' + 12 = 34'),(' + 12 = 34',False))
 def test_projection(self):
  self.assertEqual(expression(' .  '),[])
  self.assertEqual(expression(' + 52 = 67.  '),[52,67])
  self.assertEqual(expression(' + 52 = 67x'),'invalid')
