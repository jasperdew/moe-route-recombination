import unittest
from budget import *
class Budget(unittest.TestCase):
 def test_limit(self):
  r=[dict(Rparts=1,cost={'Rparts':{'seconds':8}}),dict(Rparts=1,cost={'Rparts':{'seconds':12}})]
  self.assertEqual(limit(r,'Rparts',10),(1,1))
 def test_groups(self):
  rows=[dict(group='a',a=1,b=1),dict(group='a',a=1,b=0),dict(group='b',a=0,b=1)]
  self.assertEqual(pair(rows,'a','b')['groups'],2)
 def test_lock(self):
  cfg=configuration('test',False,False,False)
  self.assertEqual(cfg['stage'],'test')
  self.assertIn('protocol.md',cfg['files'])
 @unittest.skipUnless(Path("runs/smoke/config.json").exists(), "Requires optional local run or reference data")
 def test_verify(self):
  self.assertEqual(check_config('smoke')['stage'],'smoke')
