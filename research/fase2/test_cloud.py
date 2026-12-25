import unittest,torch
from cloud.adapter import Intervention
from transformers import OlmoeConfig,OlmoeForCausalLM,Qwen3MoeConfig,Qwen3MoeForCausalLM
class Cloud(unittest.TestCase):
 @torch.inference_mode()
 def test_models(self):
  torch.set_num_threads(1)
  for A,B,n,renorm in [(OlmoeConfig,OlmoeForCausalLM,64,False),(Qwen3MoeConfig,Qwen3MoeForCausalLM,128,True)]:
   torch.manual_seed(73)
   cfg=A(vocab_size=128,hidden_size=32,intermediate_size=32,moe_intermediate_size=16,num_hidden_layers=2,num_attention_heads=4,num_key_value_heads=2,head_dim=8,num_experts=n,num_experts_per_tok=8,norm_topk_prob=renorm,pad_token_id=1,eos_token_id=2,bos_token_id=3)
   m=B(cfg).eval();x=torch.tensor([[52]])
   def run():return m(x,use_cache=False).logits
   orig=run()
   with Intervention(m,trace=True) as adapter:
    self.assertTrue(torch.equal(orig,run()))
    for pos in [0,97]:
     adapter.set(441,pos);self.assertTrue(torch.equal(orig,run()))
    for pos in [1,96]:
     adapter.set(441,pos);a=run()
     self.assertFalse(torch.equal(orig,a));self.assertEqual(len(adapter.records),2)
     for r in adapter.records:
      self.assertEqual(set(r['dispatch']),set(r['ids']))
      self.assertEqual(len(set(r['ids'])),8)
      self.assertEqual(r['base'][:5],r['ids'][:5])
      self.assertTrue(set(r['ids'][5:])<=set(r['ranked'][5:32]))
      self.assertAlmostEqual(sum(r['weights']),1 if renorm else r['mass'],places=6)
     adapter.set(441,pos);self.assertTrue(torch.equal(a,run()))
     adapter.set(442,pos);self.assertFalse(torch.equal(a,run()))
   self.assertTrue(torch.equal(orig,run()))
if __name__=='__main__':unittest.main()
