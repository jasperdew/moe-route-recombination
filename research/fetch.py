from pathlib import Path
import hashlib,subprocess,json
def fetch(url,file,sha=None):
 p=Path(file)
 p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists():
  t=p.with_suffix(p.suffix+'.part')
  subprocess.run(['curl','-fsSL','--retry','3','--max-time','1800','-o',str(t),url],check=True)
  t.replace(p)
 with p.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
 print(file,p.stat().st_size,digest,flush=True)
 if sha and digest!=sha: raise ValueError(file)
 return digest
m={}
for s in ('train','test'):
 f=f'data/{s}.parquet'
 m[f]=fetch(f'https://huggingface.co/datasets/openai/gsm8k/resolve/740312add88f781978c0658806c59bc2815b9866/main/{s}-00000-of-00001.parquet',f)
for name in 'config.json generation_config.json tokenizer_config.json special_tokens_map.json added_tokens.json tokenizer.json model.safetensors'.split():
 f='cache/model/'+name
 m[f]=fetch('https://huggingface.co/ibm-granite/granite-3.1-1b-a400m-instruct/resolve/0da7a48b0276d500ce5922fd2b33944091fc6c09/'+name,f,'ac02591061f1344027a7e7b11dbb4143f75f166c47dc09b742f5de3ab1dde1d1' if name.endswith('safetensors') else None)
p=Path('manifest.json')
if p.exists(): assert json.loads(p.read_text())==m
else:p.write_text(json.dumps(m,indent=2))
