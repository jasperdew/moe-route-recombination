import unittest
from design import *
class Design(unittest.TestCase):
 def test_sets(self):
  items,keys=build()
  self.assertEqual(len(items['test']),192)
  self.assertEqual(len(items['control']),48)
  self.assertEqual(len(set(x['id'] for v in items.values() for x in v)),sum(map(len,items.values())))
  self.assertEqual(sum('A' in keys[x['id']] for x in items['test']),96)
  self.assertFalse(any('answer' in x for v in items.values() for x in v))
  self.assertEqual(build(),(items,keys))
 def test_math(self):
  items,keys=build()
  for x in items['test']:
   if x['kind']=='pair':
    a=keys[x['id']]
    self.assertEqual(a['A']+a['B'],a['gold'])
    self.assertNotEqual(a['A'],a['B'])
 def test_parse(self):
  self.assertIsNone(strict('2+3=5'))
  self.assertEqual(strict('5'),5)
  self.assertEqual(last('2 + 3 = 5'),5)
  self.assertIsNone(last('2+3'))
  self.assertIsNone(last('5 and 6'))
  self.assertEqual(last('$1,200.20'),Decimal('1200.20'))
 def test_verify(self):
  self.assertTrue(verify('4 * 3 = 12'))
  for x in ['1/0=2','3 ** 5=243','7=7','3*2=7','123456789012345678901*1=3','open("f")=1']:
   self.assertFalse(verify(x))
