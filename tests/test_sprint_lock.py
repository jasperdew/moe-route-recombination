import unittest,copy
from sprint.lock import validate, signature
class TestLock(unittest.TestCase):
 def test_mutation(self):
  d=signature('dev')
  self.assertEqual(d['n'],1056)
  self.assertEqual(signature('main')['n'],4224)
  self.assertEqual(signature('sign')['n'],1056)
  self.assertTrue(validate('dev',dict(d,time='now',frames={})))
  for k in d:
   bad=copy.deepcopy(d);bad[k]=None
   with self.assertRaises(ValueError):validate('dev',bad)
