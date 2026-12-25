"""Recompute both sets of results from a clean clone without model inference."""
from pathlib import Path
import tempfile,subprocess,sys,json
root=Path(__file__).resolve().parents[1]
def run(*args):
 return subprocess.run([sys.executable,*args],cwd=root,text=True,capture_output=False,stdout=subprocess.PIPE,check=True).stdout
def main():
 if sys.flags.optimize:raise SystemExit('Run with assertions enabled')
 for name in ('blind','natural','replication_audit'):
  run('-m','unittest','discover','-s',name)
 with tempfile.TemporaryDirectory() as work:
  for name in ['granite','minimind','qwen']:
   summary=run('-m','blind.granite') if name=='granite' else run('-m','blind.transfer',name)
   f=Path(work)/name;f.write_text(summary)
   independent=json.loads(run('replication_audit/blind_audit.py',name,'--compare',str(f)))
   capacity=json.loads(run('-m','blind.capacity',name))
   print(name,independent['n'],'tasks, scores agree. Diagnostic counts',capacity)
  text=run('-m','blind.tables')
  if text!=(root/'docs/BLIND-TABLES.md').read_text():raise SystemExit('Stale tables')
 print('All checks completed. The retrospective natural-language audit requires the original private generations.')
if __name__=='__main__':main()
