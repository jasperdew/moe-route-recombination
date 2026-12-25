import unittest
from external_check.transfer import *
class Transfer(unittest.TestCase):
 def test_grid(self):
  qs=draw()
  rows=grid(qs,{f['id']:['12 14 26','22 35 57'] for f in qs})
  self.assertEqual(len(rows),1152)
  self.assertEqual(len({r['id'] for r in rows}),1152)
  self.assertEqual(len({r['seed'] for r in rows}),96)
  self.assertTrue(all('57' not in r['prompt'] and '26' not in r['prompt'] for r in rows))
 def test_charge(self):
  with self.assertRaises((ValueError,AssertionError)):summarize([],[],{})
