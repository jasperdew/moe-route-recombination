import unittest
import stats as s
import csv
from pathlib import Path
class Stats(unittest.TestCase):
 def test_pair(self):
  with open('briefing/synthetisch.csv') as f: r=[dict(group=x['group'],a=int(x['routed_parts']),b=int(x['fresh'])) for x in csv.DictReader(f) if x['routed']=='WWW']
  y=s.pair(r,'a','b')
  self.assertEqual(y['table'],[[1,1],[2,0]])
  self.assertEqual(y['groups'],3)
  self.assertEqual(y['delta'],25)
  self.assertIsNone(y['p'])
  self.assertEqual(s.pair([],'a','b')['n'],0)
  self.assertEqual(s.pair([dict(a=1,b=0,group=i) for i in range(6)],'a','b')['p'],.03125)
 def test_tie(self):
  self.assertEqual(s.vote([None,3,7]),3)
  self.assertEqual(s.vote([5,7,7]),7)
 def test_score(self):
  self.assertEqual(s.code(None,0),'X')
  self.assertEqual(s.code(0,0),'C')
  self.assertEqual(s.code(1,0),'W')
 def test_power(self):
  self.assertGreater(s.power(.2,.3)['questions'],300)
 @unittest.skipUnless(Path("refs/deltas.csv").exists(), "Requires optional local run or reference data")
 def test_replay(self):
  self.assertAlmostEqual(s.replay()['c0']['avg'],-.12272727)
