import unittest
from external_check import ordinary,transfer
class Ordinary(unittest.TestCase):
 def test_sources(self):
  qs=ordinary.draw()
  a=ordinary.sources(qs);b=transfer.sources(qs)
  self.assertEqual(len(a),96)
  self.assertTrue(any(a[k]!=b[k] for k in a))
  self.assertEqual([x['seed'] for x in ordinary.grid(qs,a)],[x['seed'] for x in transfer.grid(qs,b)])
  self.assertTrue(all(a[k][0][:2]==b[k][0][:2] for k in a))
