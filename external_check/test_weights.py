import unittest
from external_check.weights import valid,FILES
class Weights(unittest.TestCase):
 def test_hash(self):
  self.assertFalse(valid('config.json',b'wrong'))
  self.assertFalse(valid('model.safetensors',b'wrong'))
  self.assertEqual(len(FILES),7)
