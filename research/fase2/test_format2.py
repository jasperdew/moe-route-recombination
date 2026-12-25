import unittest
from finalform import *
class Format(unittest.TestCase):
 def test_numbers(self):
  self.assertEqual(value('3 * 7 = 21 pencils.'),21)
  self.assertEqual(value('15 + 5 = 20'),20)
  self.assertEqual(value('21'),21)
  self.assertEqual(value('$1,235.98'),Decimal('1235.98'))
  self.assertEqual(value('24 + 5 = 29 postcards in lot A'),29)
  for s in ('3 * 7','3 or 7','2 3','4/8','12-3','none','2 + 3 = 5 or 8','1,23','3 kg = ?','2.3.5','1e6'):
   self.assertIsNone(value(s),s)
 def test_grammar(self):
  self.assertNotIn(0,allowed(''))
  self.assertIn(0,allowed('18'))
  self.assertNotIn(0,allowed('18.'))
  self.assertNotIn(32,allowed('18.3'))
 def test_valid(self):
  self.assertIsNone(extract({'cut':True,'fields':['','','','3']}))
  self.assertEqual(extract({'cut':False,'fields':['','','','3']}),3)
