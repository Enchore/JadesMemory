"""Validate built artifacts in isolated environments using fictional data only."""
import hashlib,json,os,shutil,subprocess,sys,tarfile,tempfile,venv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def run(args,*,cwd,env=None,timeout=240):
    result=subprocess.run([str(x) for x in args],cwd=cwd,env=env,timeout=timeout)
    if result.returncode:raise RuntimeError("ci_command_failed")

def hashes(root):
    return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}

def main():
    with tempfile.TemporaryDirectory(prefix="jadesmemory-ci-") as tmp:
        base=Path(tmp);stage=base/"source";stage.mkdir();dist=base/"dist"
        manifest=json.loads((ROOT/"release-files.json").read_text(encoding="utf-8"))
        for name in [x["path"] for x in manifest["files"]]+["release-files.json"]:
            target=stage/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
        run([sys.executable,"-m","build","--no-isolation","--outdir",dist],cwd=stage)
        archive=next(dist.glob("*.tar.gz"));unpacked=base/"unpacked";unpacked.mkdir()
        with tarfile.open(archive) as stream:
            if any(Path(m.name).is_absolute() or ".." in Path(m.name).parts or m.issym() or m.islnk() for m in stream.getmembers()):raise ValueError("unsafe_archive")
            stream.extractall(unpacked,filter="data")
        source=next(unpacked.iterdir())
        for kind,pattern in [("wheel","*.whl"),("sdist","*.tar.gz")]:
            environment=base/kind;venv.EnvBuilder(with_pip=True).create(environment)
            scripts=environment/("Scripts" if os.name=="nt" else "bin")
            python=scripts/("python.exe" if os.name=="nt" else "python")
            env={**os.environ,"PYTHONPATH":"","PYTHONNOUSERSITE":"1","PYTHONDONTWRITEBYTECODE":"1","PYTHONIOENCODING":"utf-8","JADESMEMORY_TEST_INSTALLED":"1","JADESMEMORY_REQUIRE_SYMLINK":"1"}
            if os.name=="nt":
                run([python,"-m","pip","install","--require-hashes","-r",source/"constraints/windows-py311.lock"],cwd=base,env=env)
            else:
                run([python,"-m","pip","install","pip==26.3","setuptools==84.1.0","wheel==0.46.2"],cwd=base,env=env)
            artifact=next(dist.glob(pattern))
            run([python,"-m","pip","install","--no-build-isolation",str(artifact)+"[mcp,test]"],cwd=base,env=env)
            run([python,"-B",source/"scripts/run_tests.py"],cwd=source,env=env)
            vault=base/(kind+"-vault")
            code="import sys;sys.path.insert(0,"+repr(str(source/"scripts"))+");from generate_demo import generate;generate("+repr(str(vault))+")"
            run([python,"-B","-c",code],cwd=base,env=env)
            config=base/(kind+".json");config.write_text(json.dumps({"vault_path":str(vault),"ledger_path":"System/memory-ledger.json","state_path":"System/sync-state.json","note_roots":["Notes"]}),encoding="utf-8")
            cli=scripts/("jadesmemory.exe" if os.name=="nt" else "jadesmemory")
            before=hashes(vault)
            run([cli,"--config",config,"status"],cwd=base,env=env)
            dashboard=subprocess.run([str(cli),"--config",str(config),"dashboard"],cwd=base,env=env,capture_output=True,text=True,timeout=20)
            if dashboard.returncode or "memory_count: 3" not in dashboard.stdout:raise RuntimeError("dashboard_failed")
            invalid=base/(kind+"-invalid.json");invalid.write_text("{}",encoding="utf-8")
            result=subprocess.run([str(cli),"--config",str(invalid),"status"],cwd=base,env=env,capture_output=True,text=True,timeout=20)
            if result.returncode!=2 or "configuration" not in result.stderr:raise RuntimeError("config_error_failed")
            run([python,"-m","pip","check"],cwd=base,env=env)
            run([python,"-m","pip","uninstall","-y","jadesmemory"],cwd=base,env=env)
            if hashes(vault)!=before:raise RuntimeError("uninstall_changed_vault")
            print(kind+": installed-origin tests, strict symlink, stdio, CLI, dashboard and uninstall passed",flush=True)
    return 0
if __name__=="__main__":raise SystemExit(main())
