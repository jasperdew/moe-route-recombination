import unittest, numpy as np
from core import parse
from structured import Schema,fast_model
from tokenizers import Tokenizer
class Format(unittest.TestCase):
 def test_schema(self):
  t=Tokenizer.from_file('cache/model/tokenizer.json')
  for syn in (False,True):
   s=Schema(t,syn)
   target='FACT: A=12\nFACT: B=8\nFINAL: 20' if syn else 'FACT: 3*4=12\nFACT: 2*4=8\nFINAL: 20'
   ids=t.encode(target).ids+[0]
   for i in ids:
    allowed=s.allowed()
    self.assertTrue(allowed is None or i in allowed,(allowed,i))
    s.accept(i)
   self.assertTrue(s.done)
   self.assertEqual(parse(s.text()),20)
 def test_grammar(self):
  t=Tokenizer.from_file('cache/model/tokenizer.json')
  s=Schema(t,False)
  for i in t.encode('FACT: 1\nFACT: 2\nFINAL: ').ids:s.accept(i)
  self.assertNotIn(0,s.allowed())
  self.assertNotIn(t.encode('x').ids[0],s.allowed())
  s.accept(t.encode('-').ids[0]);self.assertNotIn(0,s.allowed())
  s.accept(t.encode('7').ids[0]);self.assertIn(0,s.allowed())
 def test_equiv(self):
  import json
  with open('logs/fast.json') as f:d=json.load(f)
  self.assertTrue(d['same_ids'])
  self.assertLess(d['maxerr'],.5)
  self.assertGreater(d['cos'],.999)
