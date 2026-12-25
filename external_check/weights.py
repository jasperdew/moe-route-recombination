"""Fetch exact public files without credentials. Verify Hub git blobs or LFS SHA-256."""
from pathlib import Path
import hashlib,sys
REV='7ae557604adf67be50417f59c2c2f167def9a775'
FILES={
  "config.json": "0dbb161213629a23f0fc00ef286e6b1e366d180f",
  "generation_config.json": "dfc11073787daf1b0f9c0f1499487ab5f4c93738",
  "merges.txt": "20024bfe7c83998e9aeaf98a0cd6a2ce6306c2f0",
  "model.safetensors": "fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe",
  "tokenizer.json": "443909a61d429dff23010e5bddd28ff530edda00",
  "tokenizer_config.json": "07bfe0640cb5a0037f9322287fbfc682806cf672",
  "vocab.json": "4783fe10ac3adce15ac8f358ef5462739852c569"
}
def valid(file,b):
 ref=FILES[file]
 return (hashlib.sha256(b).hexdigest() if len(ref)==64 else hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest())==ref
def check(path):
 if len(FILES[path.name])==64:
  with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()==FILES[path.name]
 return valid(path.name,path.read_bytes())
def download(folder):
 import requests,time
 folder.mkdir(exist_ok=True,parents=True)
 for file in sorted(FILES,key=lambda k:len(FILES[k])):
  path=folder/file
  if path.exists() and check(path):continue
  url=f'https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/{REV}/{file}'
  tmp=path.with_suffix('.partial')
  with requests.get(url,timeout=60,stream=True) as resp:
   if not resp.ok:raise ValueError((file,resp.status_code))
   with tmp.open('wb') as stream:
    for block in resp.iter_content(256*1024):
     stream.write(block);time.sleep(.07)
  tmp.replace(path)
  if not check(path):raise ValueError('digest '+file)
  print(file,'verified',flush=True)
if __name__=='__main__':download(Path(sys.argv[1]))
