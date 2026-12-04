"""Bounded test subprocess; kill only the process tree started here on timeout."""
import os,signal,subprocess,sys
from pathlib import Path

def bounded_run(command,cwd,timeout=180):
    options={"creationflags":subprocess.CREATE_NEW_PROCESS_GROUP} if os.name=="nt" else {"start_new_session":True}
    process=subprocess.Popen(command,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,**options)
    try:
        output,_=process.communicate(timeout=timeout)
        return process.returncode,output
    except subprocess.TimeoutExpired:
        if os.name=="nt":
            subprocess.run(["taskkill","/PID",str(process.pid),"/T","/F"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
        else:os.killpg(process.pid,signal.SIGKILL)
        try:process.communicate(timeout=10)
        except subprocess.TimeoutExpired:process.kill();process.communicate(timeout=5)
        return 124,"test_timeout_process_tree_terminated\n"

def main():
    code,output=bounded_run([sys.executable,"-B","-m","unittest","discover","-s","tests","-v"],Path(__file__).resolve().parents[1])
    print(output,end="");return code
if __name__=="__main__":raise SystemExit(main())
