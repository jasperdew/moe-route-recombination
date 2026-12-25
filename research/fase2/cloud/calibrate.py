"""Offline-only CUDA preflight. Does not provision a machine or download data."""
import os
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
import sys,json,time,statistics
from pathlib import Path
import torch,transformers
from transformers import AutoModelForCausalLM,AutoTokenizer
from adapter import Intervention
C=Path(__file__).parent
@torch.inference_mode()
def measure(folder,output):
 if not torch.cuda.is_available():raise SystemExit('CUDA required. No cloud resource is created.')
 if output.exists():raise FileExistsError(output)
 spec={x['sha']:x for x in [json.loads(p.read_text()) for p in C.glob('*Instruct*.json') if not p.name.endswith('-config.json')]}
 source=spec[folder.name]
 if folder.parent.parent.name!='models--'+source['id'].replace('/','--'):raise ValueError('use a pinned HF snapshot directory')
 config=json.loads((folder/'config.json').read_text())
 assert config==json.loads((C/(source['id'].split('/')[1]+'-config.json')).read_text())
 start=time.monotonic()
 tok=AutoTokenizer.from_pretrained(folder,local_files_only=True,trust_remote_code=False)
 m=AutoModelForCausalLM.from_pretrained(folder,local_files_only=True,trust_remote_code=False,torch_dtype=torch.bfloat16,device_map={'':'cuda:0'},attn_implementation='eager',use_safetensors=True).eval()
 log=dict(model=source['id'],revision=folder.name,device=torch.cuda.get_device_name(),torch=torch.__version__,transformers=transformers.__version__,load=time.monotonic()-start,times=[])
 batch=tok.apply_chat_template([dict(role='user',content='Compute 21 times 14. Explain briefly.')],tokenize=True,add_generation_prompt=True,return_tensors='pt').cuda()
 x=batch[:,-1:]
 def fixed():return m(x,use_cache=False).logits
 base=fixed()
 with Intervention(m,True) as a:
  a.set(None,1);assert torch.equal(base,fixed());default=a.records
  assert all(set(j['ids'])==set(j['dispatch']) for j in default) and len(default)==config['num_hidden_layers']
  a.set(5341,1);r=fixed()
  assert not torch.equal(base,r) and len(a.records)==len(default)
  for j in a.records:
   assert j['ids'][:5]==j['base'][:5] and set(j['ids'])==set(j['dispatch']) and len(set(j['ids']))==8
  log.update(normal=default,intervention=a.records,delta=float((base-r).abs().max()))
  a.set(5341,1);assert torch.equal(r,fixed())
  a.set(5341,97);assert torch.equal(base,fixed())
 with Intervention(m) as a:
  for i,s in enumerate([None,1,None,2,None,3,None,4]):
   ids=batch.repeat(1,1+300//batch.shape[1])[:,:300]
   a.set(s,0);torch.cuda.synchronize();t=time.monotonic()
   y=m(ids,use_cache=True);torch.cuda.synchronize();t1=time.monotonic()
   for p in range(1,97):
    a.set(s,p)
    y=m(y.logits[:,-1:].argmax(-1),past_key_values=y.past_key_values,use_cache=True)
   torch.cuda.synchronize();t2=time.monotonic()
   log['times'].append(dict(warmup=i<2,seed=s,prefill=t1-t,decode=t2-t1))
   del y
   if t2-start>4800:raise TimeoutError('Calibration process only. Terminate GPU independently.')
 log['peak_gib']=torch.cuda.max_memory_allocated()/2**30
 for k,n in [('prefill',300),('decode',96)]:
  log[k+'_tps']=n/statistics.median(j[k] for j in log['times'] if not j['warmup'])
 with output.open('x') as f:json.dump(log,f,indent=2)
if __name__=='__main__':measure(Path(sys.argv[1]),Path(sys.argv[2]))
