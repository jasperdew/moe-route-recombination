import unittest
from blind.scoring import *
class Scores(unittest.TestCase):
 def test_eligible(self):
  self.assertTrue(opportunity('12',['13','42','56']))
  self.assertFalse(opportunity('12',['12','43','51']))
  self.assertFalse(opportunity('12',['41','21','29']))
 def test_baselines(self):
  self.assertEqual(vote(['31','41','45']), '41')
  self.assertEqual(vote(['35','71','28']), '35')
  self.assertIn(select(['15','31','23'],'11'),['15','31'])
 def test_causal(self):
  q=draw()[0];a,b=truth(q);x='1' if a!='1' else '2';y='1' if b!='1' else '2'
  p=[a+y,x+b,x+y]
  preds={'R':a+b,'V':a+b,'M0':x+b,'M1':a+y,'M2':a+b,'F':x+y,'U':x+y,'X':x+y,'C0':truth(change(q,0)),'C1':truth(change(q,1))}
  self.assertTrue(causal(q,p,preds)['strong'])
  preds['M1']=a+b
  self.assertFalse(causal(q,p,preds)['strong'])
 def test_budget(self):
  q=draw()[0];self.assertEqual(len(todo(q,False)),17);self.assertEqual(len(todo(q,True)),22)
