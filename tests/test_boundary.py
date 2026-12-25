import unittest
from sprint.boundary import inspect, line
class TestBoundary(unittest.TestCase):
 def test_false_equation(self):
  self.assertFalse(line(27,69,'27 + 68 = 96'))
  self.assertFalse(line(27,69,'27 + 69 = 95'))
  self.assertFalse(line(27,69,'96 + 00 = 96'))
  self.assertTrue(line(27,69,'69 + 27 = 96'))
  self.assertTrue(line(27,69,'96.'))
 def test_local(self):
  d=inspect('dev')['fields']
  self.assertEqual(d['rescued_valid'],158)
  self.assertEqual(d['correct_by_position']['25'],192)
  self.assertEqual(d['correct_by_position']['17'],34)
