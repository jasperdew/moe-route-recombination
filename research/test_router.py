import unittest
import torch
from transformers.models.granitemoe.modeling_granitemoe import GraniteMoeTopKGating
import router as r
class Route(unittest.TestCase):
 def test_gate(self):
  torch.manual_seed(3)
  gate=GraniteMoeTopKGating(32,32,8)
  x=torch.randn(11,32)
  base=gate(x)
  for pos in [0,97]:
   for a,b in zip(base,r.gating(gate,x,pos,7)):self.assertTrue(torch.equal(a,b) if torch.is_tensor(a) else a==b)
  for pos in (1,96):
   out=r.gating(gate,x,pos,7)
   ids,w=r.unpack(out)
   top=base[-1].topk(8).indices
   self.assertTrue((top[:,:5]==ids[:,:5]).all())
   self.assertFalse(torch.equal(top,ids))
   self.assertTrue(all(len(set(row.tolist()))==8 for row in ids))
   self.assertTrue(torch.allclose(w,base[-1].gather(1,ids).softmax(1)))
   self.assertTrue(torch.equal(ids,r.unpack(r.gating(gate,x,pos,7))[0]))
   self.assertFalse(torch.equal(ids,r.unpack(r.gating(gate,x,pos,8))[0]))
 def test_mild(self):
  g=GraniteMoeTopKGating(32,32,8)
  o=r.gating(g,torch.randn(5,32),1,7,True)
  ids,_=r.unpack(o)
  a=o[-1].topk(12).indices
  self.assertTrue((a[:,:6]==ids[:,:6]).all() and all(set(i.tolist())<=set(j.tolist()) for i,j in zip(ids,a)))
