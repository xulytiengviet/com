"""Check out exact reference revisions explicitly and verify shared interfaces."""
import argparse,json,os,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
def run(cmd,cwd=None,env=None):
    return subprocess.run(cmd,cwd=cwd,env=env,check=True,text=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("workspace");p.add_argument("--fetch",action="store_true",help="explicitly clone missing public repositories");p.add_argument("--distill-smoke",action="store_true",help="requires installed Torch in this Python");a=p.parse_args()
    lock=json.loads((ROOT/"specs/replication.lock.json").read_text(encoding="utf8"))
    ws=pathlib.Path(a.workspace).resolve();ws.mkdir(parents=True,exist_ok=True)
    for x in lock["repositories"]:
        dest=ws/x["name"]
        if not dest.exists():
            if not a.fetch:raise FileNotFoundError(dest)
            run(["git","clone","--no-checkout",x["url"],str(dest)])
            run(["git","checkout","--detach",x["commit"]],dest)
        actual=subprocess.check_output(["git","rev-parse","HEAD"],cwd=dest,text=True).strip()
        if actual!=x["commit"]:raise ValueError("revision mismatch: "+x["name"])
        if subprocess.check_output(["git","status","--porcelain"],cwd=dest,text=True).strip():raise ValueError("dirty checkout: "+x["name"])
    env=dict(os.environ,PYTHONPATH=str(ws/"com"))
    run([sys.executable,"-m","com.interop","verify"],ws/"com",env)
    run([sys.executable,"-m","unittest","discover","-s","tests","-p","test_com_bridge.py","-v"],ws/"TinyKk",env)
    run([sys.executable,"-c","from vinano.com_bridge import verify; verify()"],ws/"ViNano",env)
    if a.distill_smoke:run([sys.executable,"-m","unittest","discover","-s","tests","-p","test_com_bridge.py","-v"],ws/"ViNano",env)
    print("reference interfaces checked; no teacher checkpoint or model quality claim")
if __name__=="__main__":main()
