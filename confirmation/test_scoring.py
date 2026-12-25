import unittest
from confirmation.scoring import *
class Scores(unittest.TestCase):
 def test_false_prefix(self):
  q=dict(a=[20,15],b=[21,16]);p=['35 72 10','38 37 75']
  outputs={k:'11 11 22' for k in READS}
  outputs['field.short.fwd']=outputs['field.short.rev']='35 37 72'
  self.assertFalse(metrics(q,p,outputs)['opportunity'])
  p[0]='35 73 10'
  z=metrics(q,p,outputs);self.assertTrue(z['field_strict']);self.assertFalse(z['field_clean_strict'])
  p[0]='35 43 78'
  z=metrics(q,p,outputs);self.assertTrue(z['field_clean_strict']);self.assertFalse(z['selective'])
  for k in EDITS:outputs['field.short.'+k]={'editA':'36 37 73','editB':'35 38 73'}.get(k,'35 37 72')
  self.assertTrue(metrics(q,p,outputs)['selective'])
 def test_missing(self):
  with self.assertRaises((AssertionError,ValueError)):summarize([],[])
 def test_packet(self):
  q=dict(id='fixture')
  s='test';job='row.short.fwd'
  r=dict(text='12 34 46',seed=seeds(q,'ordinary',None)[0],route=None,stim=[],inp=78,out=31,trace=[],changed=0,prompt=digest(s.encode()))
  pkt=dict(q=q['id'],name='ordinary-'+job,version='1',sha=digest(r),row=r)
  self.assertEqual(unpack(pkt,'1',q,'ordinary',job,s),r)
