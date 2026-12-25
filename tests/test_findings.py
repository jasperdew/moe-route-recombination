import unittest
from benchmark.findings import diagnostics,load,transfer_summary
class Findings(unittest.TestCase):
 def test_summary(self):
  d=diagnostics(load('crossed'))
  self.assertEqual(d['arithmetic'],[704,704,87])
  self.assertEqual(d['copy'],95)
  self.assertEqual(d['changed'],[5,6])
  self.assertEqual(d['repairs'],[0,0])
  self.assertEqual(d['damage'],[1,3])
  self.assertEqual(d['cancellation'],[['q3','sham_by_source',[24,28],[32,20],52]])
 def test_transfer(self):
  self.assertEqual(transfer_summary(load('transfer')),[1,0])
 def test_new_replays(self):
  from benchmark.bridge import analyze as bridge
  from benchmark.format_probe import analyze as fmt
  for key,score in [('bridge',bridge),('format',fmt)]:
   v=load(key);self.assertEqual(score(v['records']),v['summary'])
  d=load('bridge')['summary']
  self.assertEqual(sum(r['equation']['correct_of_eight'] for r in d.values()),15)
  self.assertEqual(sum(r['equation']['strict'] for r in d.values()),1)
  self.assertEqual(sum(r['fields']['correct_of_eight'] for r in d.values()),0)
