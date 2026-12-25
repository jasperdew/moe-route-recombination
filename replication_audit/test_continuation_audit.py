import unittest
if __package__:
 from .continuation_audit import classify
else:
 from continuation_audit import classify
class Numeric(unittest.TestCase):
 def test_truncation(self):
  self.assertEqual(classify((38,71,10),109,91),(1,1,True))
  self.assertEqual(classify((38,71,10),10,91),(1,0,False))
  self.assertEqual(classify((40,45,85),85,75),(0,0,True))
  self.assertEqual(classify((40,45,85),None,75),(0,0,False))
  with self.assertRaises(ValueError):classify((38,71,10),115,91)
