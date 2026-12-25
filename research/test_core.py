import unittest,tempfile
from pathlib import Path
import core as c
class Core(unittest.TestCase):
 def test_parse(self):
  for t,v in [('FINAL: -1,200.50',-1200.5),('FINAL: +0',0),('FINAL: 0.125',.125)]:
   self.assertEqual(c.parse(t+'\n'),v)
   self.assertIsNone(c.parse(t,True))
  for t in ['FINAL: 1\nFINAL: 2','FINAL: 2\nx','FINAL: 1,20','FINAL: $2','FINAL: 1e5','nothing','']:
   self.assertIsNone(c.parse(t))
 def test_no_eval(self):
  self.assertTrue(c.safe('3*(5-1)/2=6'))
  for t in ['5*2=8','2**4=16','1/0=2','open("f")=2','4=4=4']:self.assertFalse(c.safe(t))
 def test_facts(self):
  t='FACT: 3+1=4\nFACT: 10-2=8\nFINAL: 8'
  self.assertEqual(c.facts(t,'filter'),[(1,'3+1=4')])
  self.assertEqual(len(c.facts(t,'safe')),2)
 def test_groups(self):
  self.assertEqual(c.group('I have 3 cats.'),c.group('I have 200 cats.'))
  self.assertEqual(c.split([('a','1'),('b','2'),('c','2')],[('d','1')]),['b'])
 def test_seeds(self):
  self.assertEqual(c.seed('q','tokens',2),c.seed('q','tokens',2))
  self.assertEqual(len({c.seed('q',r,i) for i in range(4) for r in ['tokens','router','order','synth']}),16)
 def test_resume(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'q'
   c.save(p,{'x':1},'a')
   self.assertEqual(c.read(p,'a'),{'x':1})
   with self.assertRaises(ValueError):c.read(p,'b')
 def test_combine(self):
  self.assertTrue(c.complement(['FACT: A=5\nFACT: B=7\nFINAL: 12','FACT: A=6\nFACT: B=8\nFINAL: 14','FINAL: 10'],5,8))
  self.assertFalse(c.complement(['FACT: A=5\nFACT: B=8\nFINAL: 12','FINAL: 1','FINAL: 2'],5,8))
