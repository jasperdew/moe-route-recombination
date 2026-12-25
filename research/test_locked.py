import unittest
from locked import *
class Lock(unittest.TestCase):
 def test_expand(self):
  t=extend()
  old=json.loads(Path('data/split.json').read_text())
  self.assertEqual(t[:300],old['test'])
  self.assertEqual(len(t),420)
  self.assertEqual(len({x['group'] for x in t+old['dev']+old['pilot']}),630)
 @unittest.skipUnless(Path("runs/pilot/config.json").exists(), "Requires optional local run or reference data")
 def test_pad(self):
  from structured import fast_model
  from tokenizers import Tokenizer
  m=object.__new__(fast_model)
  m.t=Tokenizer.from_file('cache/model/tokenizer.json')
  for p in Path('runs/pilot').glob('train*.json'):
   d=json.loads(p.read_text())['result']['calls']
   prompt=neutral(m,d)
   self.assertEqual(len(m.encode(prompt)),d['Rparts']['inp'])
   self.assertTrue(prompt.startswith(d['Fresh']['prompt']))
 def test_stop(self):
  with self.assertRaises(ValueError):validate([dict(id='A')],dict(n=2,ids=['A','B']))
