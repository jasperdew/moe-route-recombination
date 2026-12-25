import unittest
from benchmark.cross import *
class Cross(unittest.TestCase):
 def test_sets(self):
  v=tasks()
  self.assertEqual(len(v),32)
  self.assertEqual(len({(q['a'],q['b']) for q in v}),32)
  for q in v:
   a,b=truth(q);self.assertTrue(10<=a<50 and 10<=b<50 and a!=b)
   self.assertEqual(len(str(a+b)),2)
   self.assertNotIn(str(a+b),question(q))
   self.assertEqual(question(q),question(dict(q,gold='bad')))
 def test_route(self):
  self.assertEqual(schedule('target',2),{'A'})
  self.assertEqual(schedule('target',3),{'B'})
  self.assertEqual(schedule('sham',3),{'cue'})
  self.assertEqual(schedule('ordinary',3),set())
  self.assertEqual(schedule('target',1),set())
 def test_inputs(self):
  p=['12 34 46','20 33 53','24 34 58']
  for mode in ('by_source','by_field','conflict'):
   s=notes(p,mode)
   self.assertNotIn('46',s);self.assertNotIn('53',s)
   self.assertNotIn('58',s);self.assertIn('33',s)
  self.assertNotIn('12',notes(p,'by_field',omit=0))
 def test_logic(self):
  self.assertTrue(opportunity(['12 13 14','14 35 45','12 31 43'],12,35))
  for p in [['12 35 14','14 35 45','12 31 43'],['12 13 47','14 35 45','12 31 43'],['12 13 14','47 35 45','12 31 43']]:
   self.assertFalse(opportunity(p,12,35))
 def test_swaps(self):
  v=twins(22,33)
  self.assertEqual(len(v),4)
  self.assertEqual([x+y for x,y in v],[55,58,60,63])
  self.assertEqual(len({x+y for x,y in v}),4)
 def test_frames(self):
  from benchmark.runner import frame
  def enc(s):return list(s.encode())
  f=frame(enc,False)
  self.assertEqual([tag for tag,tok in f if tok is None],['A','A','B','B','sum','sum'])
  self.assertEqual(sum(tag=='cue' for tag,_ in f),2)
  self.assertEqual([t for t,k in frame(enc,True) if k is None],['sum','sum'])
 def test_scaffold(self):
  from benchmark.runner import frame
  q=tasks(1,True)[0]
  enc=lambda s:list(s.encode())
  f=frame(enc,False,q)
  label=bytes(t for tag,t in f if isinstance(t,int)).decode()
  self.assertIn(' '.join(map(str,q['a']))+' = ',label)
  self.assertNotIn('= '+str(truth(q)[0]),label)
  self.assertTrue(all(tag=='fixed' for tag,t in f if isinstance(t,str)))
 def test_harder(self):
  for q in tasks():
   for t,y in zip((q['a'],q['b']),truth(q)):
    self.assertEqual(len(t),5)
    self.assertEqual((t[0]*t[2] if t[1]=='*' else t[0]+t[2])-t[4],y)
    self.assertIn(f"{t[4]} pens are removed",question(q))
