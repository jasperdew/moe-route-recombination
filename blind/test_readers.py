import importlib.util
import unittest
from blind.readers import *

class Fake:
 def tokens(self,s):return list(s.encode())
 def encode(self,s):return self.tokens(s)
 def logits(self,ids):
  import torch
  t=torch.zeros(len(ids),128)
  t[:,49]=100
  return t
 def routed(self,ids,pos,keys):
  traces=[[[p,[1,2],[1,3]] for _ in range(8) for p in pos] for key in keys]
  return self.logits(ids),traces
class Reader(unittest.TestCase):
 def test_batches(self):
  qs=draw(3);src={q['id']:dict.fromkeys(CANDS,'11') for q in qs}
  for name in MODELS:
   first=jobs(Fake(),qs,src,name,None)
   again=jobs(Fake(),qs,src,name,None)
   self.assertEqual(first,again)
   self.assertEqual(sum(map(len,first)),len(qs)*len(candidates(name)))
   second=jobs(Fake(),qs,src,name,src)
   for batch in second:
    self.assertEqual(len({len(x['ids']) for x in batch}),1)
    self.assertTrue(len(batch)<=BATCH)
   self.assertEqual(sum(map(len,second)),len(qs)*(14 if name=='minimind' else 11))
 @unittest.skipUnless(importlib.util.find_spec('torch'),'optional runtime')
 def test_routing(self):
  q=draw(1)[0];m=Fake()
  unit=[item(m,q,k,{}) for k in ['r1','r2']]
  rows=decode(m,unit)
  self.assertEqual(len(rows),2)
  self.assertEqual([x['pred'] for x in rows],['11','11'])
  self.assertEqual(dispatch(rows[1]['trace'],rows[1]['inp']+11,rows[1]['inp']+17),16)
  self.assertEqual(rows[1]['route'],keys(q,'r2')[1])
  self.assertFalse(decode(m,[item(m,q,'o1',{})])[0]['trace'])
