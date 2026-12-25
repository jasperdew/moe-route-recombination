"""Run all score checks from the public checkout. No network, weights or inference."""
import json,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def run(*args,save=None):
 result=subprocess.run([sys.executable,*args],cwd=root,stdout=subprocess.PIPE,text=True,check=True)
 if save:save.write_text(result.stdout)
 return result.stdout
def main():
 with tempfile.TemporaryDirectory() as work:
  for suite in ['tests','divergence','binding','external_check','confirmation','replication_audit']:
   run('-m','unittest','discover','-s',suite)
  for stage in ['dev','main','sign']:
   run('replication_audit/sprint_audit.py',stage,'--compare',f'results/sprint-{stage}-summary.json')
   print(stage,'agrees')
  for module,name in [('divergence.scoring','divergence'),('binding.scoring','binding'),('confirmation.scoring','confirmation'),('external_check.score','dense'),('external_check.transfer','transfer'),('external_check.ordinary','ordinary'),('confirmation.continuation','continuation')]:
   report=Path(work)/(name+'.json');run('-m',module,save=report)
   run('replication_audit/'+name+'_audit.py',*(['--compare'] if name!='continuation' else []),str(report))
   print(name,'agrees')
  run('replication_audit/confirmation_audit.py','--historical')
  run('replication_audit/transfer_audit.py','--shared')
  run('-m','sprint.boundary','main')
  print('All checks completed.')
if __name__=='__main__':main()
