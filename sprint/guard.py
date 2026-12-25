"""One local worker, with backoff on memory pressure, swap activity or load."""
import time,os,subprocess,re,sys

def resources():
 def run(*cmd):return subprocess.check_output(cmd,text=True)
 mem=int(re.search(r'(\d+)%',run('memory_pressure','-Q'))[1])
 vm=run('vm_stat')
 free=int(re.search(r'Pages free:\s+(\d+)',vm)[1])*int(re.search(r'page size of (\d+)',vm)[1])/2**30
 swap=int(re.search(r'Swapouts:\s+(\d+)',vm)[1])
 normal=int(run('sysctl','-n','kern.memorystatus_vm_pressure_level'))==1
 return mem,free,swap,normal,os.getloadavg()[0]

def main():
 stop=time.time()+int(os.environ.get('SPRINT_SECONDS','14400'))
 job=None;stable=0;last=resources()[2]
 try:
  while time.time()<stop:
   mem,free,swap,normal,load=resources();delta=swap-last;last=swap
   if job is not None:
    result=job.poll()
    if result is not None:return result
    if not normal or mem<32 or (mem<45 and free<2) or delta>512 or load>7.5:
     job.terminate();job.wait();job=None;stable=0;print('paused',mem,round(free,1),delta,load,flush=True)
   else:
    ok=normal and (mem>=55 or (mem>=40 and free>=7)) and delta==0 and load<6
    stable=stable+1 if ok else 0
    if stable>=3:
     print('launch',mem,round(free,1),load,flush=True)
     job=subprocess.Popen(['nice','-n','19',sys.executable,'-u','-m',*sys.argv[1:]])
   time.sleep(3 if job is not None else 10)
 finally:
  if job is not None and job.poll() is None:job.terminate();job.wait()
 return 124
if __name__=='__main__':sys.exit(main())
