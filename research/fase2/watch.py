"""Stop only the child started by this runner when the Mac is under pressure."""
import time,sys,subprocess,re,os,signal,json
from pathlib import Path
def available():
 s=subprocess.check_output(['memory_pressure','-Q'],text=True)
 return int(re.search(r'(\d+)%',s)[1])
def guard(cmd):
 log=Path('fase2/logs/pressure.jsonl')
 started=time.monotonic()
 p=None;stable=0;recover=True;interruptions=0
 try:
  while True:
   if time.time()>=float(os.environ.get('MOE_DEADLINE','inf')):raise TimeoutError('compute budget')
   mem=available()
   with log.open('a') as f:f.write(json.dumps([time.time(),cmd,mem])+'\n')
   if p is None:
    stable=stable+1 if mem>=30 else 0
    if recover and stable<3:
     time.sleep(20);continue
    p=subprocess.Popen(['nice','-n','16',sys.executable,'-u',*cmd])
   if mem<12:
    p.terminate();p.wait();p=None;stable=0
    interruptions+=1
    print('memory pause',time.time(),mem,flush=True)
    time.sleep(min(600,60*interruptions));continue
   try:return p.wait(timeout=15)
   except subprocess.TimeoutExpired:pass
 finally:
  if p is not None and p.poll() is None:p.terminate();p.wait()
if __name__=='__main__':sys.exit(guard(sys.argv[1:]))
