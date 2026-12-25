import unittest
from sprint.design import *
class Design(unittest.TestCase):
 def test_sets(self):
  v=make(186003)
  self.assertEqual(v,make(186003))
  self.assertEqual(len(v),216)
  used=old()
  for f in v:
   p=pairs(f);self.assertEqual(len(set(a+b for a,b in p)),4)
   self.assertEqual(len(cells(f)),11)
   for a,b in p:
    k=tuple(sorted((a,b)))
    self.assertNotIn(k,used);used.add(k)
    self.assertTrue(a!=b and a+b<99 and a>=10 and b>=10)
   for name,(prompt,x,y) in cells(f).items():
    self.assertNotIn(str(x+y),prompt)
  for split in (v[:24],v[24:]):
   for j in range(3):self.assertEqual(sum(f['style']==j for f in split),len(split)//3)
   self.assertEqual(sum((f['a']%10+f['b']%10)>=10 for f in split),len(split)//2)
 def test_grammar(self):
  self.assertEqual(parse('14',' + 53 = 67.'),67)
  self.assertEqual(parse('14',''),14)
  self.assertIsNone(parse('14',' + 53'))
  self.assertIsNone(parse('14',' or 67'))
  self.assertIsNone(parse('14',' + 53 = 67',False))
 def test_frames(self):
  from sprint.frames import frames,clamps
  class Fake:
   def encode(self,s):return list(s.replace('plus','p'))
  z=frames(Fake().encode)
  self.assertEqual(len(set(map(len,z.values()))),1)
  self.assertEqual(sum(a!=b for a,b in zip(z['eq'],z['pipe'])),1)
  rows=clamps(186003,24)
  for a,b in rows:
   self.assertTrue(a-b>=10 and a+b<99 and a-b!=b)
 def test_aggregate(self):
  from sprint.measure import family
  f=make(186003)[0]
  r={k:{'digits':f'{a:02d}{b:02d}{a+b:02d}','tail':'','ended':True} for k,(_,a,b) in cells(f).items()}
  self.assertFalse(family(f,r)['strict'])
  r['A']['digits']=r['B']['digits']='000000'
  self.assertTrue(family(f,r)['strict'])
  r['00']['digits']=r['00']['digits'][:4]+str(f['a'])
  r['00']['tail']=f" + {f['b']} = {f['a']+f['b']}"
  self.assertFalse(family(f,r)['strict'])
  self.assertTrue(family(f,r)['continued'])
