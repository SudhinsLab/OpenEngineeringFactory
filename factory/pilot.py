"""Generate disposable bare baselines and a known-answer smoke exercise."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import oef
import reports

HERE = Path(__file__).resolve().parent


def setup(repo, kind):
    repo.mkdir()
    env = dict(PATH=os.environ["PATH"],GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="Fixture",GIT_AUTHOR_EMAIL="fixture@localhost",
               GIT_COMMITTER_NAME="Fixture",GIT_COMMITTER_EMAIL="fixture@localhost",
               GIT_AUTHOR_DATE="2001-01-01T00:00:00+0000",GIT_COMMITTER_DATE="2001-01-01T00:00:00+0000")
    def run(*args, data=b""):
        return subprocess.check_output(["git","-C",repo,*args],input=data,env=env).decode().strip()
    run("init","--bare","-q","-b","main")
    obj = run("hash-object","-w","--stdin",data=(reports.BASE[kind]+"\n").encode())
    tree = run("mktree",data=f"100644 blob {obj}\treport.sql\n".encode())
    run("update-ref","refs/heads/main",run("commit-tree",tree,"-m","Defective draft"))
    return oef.base(repo)


def cli(root, *args, rc=0):
    p = subprocess.run([sys.executable,"-Es",HERE/"flow.py",root/"control",*args],
                       text=True,capture_output=True)
    if p.returncode != rc:
        raise RuntimeError(args,p.stdout,p.stderr)
    return p.stdout


def smoke(root):
    setup(root/"repo","smoke")
    print(cli(root,"quick",root/"repo","smoke",root/"work").strip())
    (root/"work/report.sql").write_text("SELECT customer, count(*) FROM sales GROUP BY customer")
    oef.save(root/"work/test.json",dict(rows=[[1,"U","N",1,5,"pending"]],expected=[["U",1]]))
    print(cli(root,"collect",root/"work").strip())
    candidate = oef.read(root/"control/flow.json")["gate"]["candidate"]
    print(cli(root,"approve",candidate).strip())
    print(cli(root,"integrate",candidate,"--unsigned-local").strip())
    oef.require(oef.base(root/"repo")==candidate,"integration failed")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        smoke(Path(tmp))
