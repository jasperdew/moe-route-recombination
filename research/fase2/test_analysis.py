import unittest
from analysis2 import *
class Analysis(unittest.TestCase):
 def test_mech(self):
  p=[['3 * 4 = 12','1'],['8','2 * 5 = 10'],['4','9']]
  a={'A':12,'B':10,'gold':22};b={k:0 for k in ['fresh','neutral','maskone1','maskone2','maskone3','maskdrop1','maskdrop2','maskdrop3']}
  b.update(hidden=1,rotate=1)
  self.assertTrue(mechanism(p,a,'WWW',b)['strong'])
  b['maskone2']=1;self.assertFalse(mechanism(p,a,'WWW',b)['strong'])
  b['maskone2']=0;p[0][1]='10';self.assertFalse(mechanism(p,a,'WWW',b)['complement'])
  p[0][1]='22';self.assertFalse(mechanism(p,a,'WWW',b)['strong'])
  self.assertFalse(mechanism(p,a,'XWW',b)['complement'])
 def test_pair(self):
  a=contrast([{'family':str(i),'a':1,'b':0} for i in range(6)],'a','b')
  self.assertEqual(a['p'],.03125)
  self.assertIsNone(a['ci'])
  self.assertEqual(contrast([],'a','b'),{'n':0})
 def test_mask(self):
  self.assertEqual(value('3 + 6 = 9'),9)
