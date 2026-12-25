import unittest
from benchmark.format_probe import *
class Probe(unittest.TestCase):
 def test_new(self):
  old={p for i in range(12) for p in twins(21+2*i,54-i)}
  fresh={p for a,b in PAIRS for p in twins(a,b)}
  self.assertFalse(old&fresh)
  self.assertEqual(len(fresh),32)
  for a,b in fresh:
   self.assertTrue(a!=b and a+b<100)
   self.assertNotIn(str(a+b),blind(a,b,foil=11))
 def test_positions(self):
  f=schemas(list)
  self.assertEqual(len(set(map(len,f.values()))),1)
  for frame in f.values():
   self.assertEqual(sum(v is None for k,v in frame),6)
  self.assertEqual([i for i,(k,v) in enumerate(f['equation']) if v is None][-2:],[i for i,(k,v) in enumerate(f['fields']) if v is None][-2:])
 def test_scorer(self):
  self.assertEqual(digits('early','58 45 13'),58)
  self.assertEqual(digits('fields','45 13 58'),58)
  self.assertEqual(digits('equation','45 13 58'),58)
