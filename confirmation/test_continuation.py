import unittest
from confirmation.continuation import *
class Tail(unittest.TestCase):
 def test_parse(self):
  self.assertEqual(value('10','9\n'),109)
  self.assertEqual(value('10','9.<|end_of_text|>'),109)
  self.assertEqual(value('10','<|end_of_text|>'),10)
  for s in ('9','9, so 109\n','99\n',' + 4 = 14\n'):
   self.assertIsNone(value('10',s))
 def test_valid(self):
  self.assertTrue(valid(['38 71 10','36 53 89'],[109,89],91))
  self.assertFalse(valid(['38 71 10','36 53 89'],[10,89],91))
  self.assertFalse(valid(['38 71 10','36 53 89'],[109,89],89))
