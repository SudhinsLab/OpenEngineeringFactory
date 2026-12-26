"""Generate or check a disposable, self-issued SSH evidence example."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import delivery
import oef
from pilot import setup, cli


def issue(out):
    out.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        key = root/"signer"
        subprocess.run(["ssh-keygen","-q","-t","ed25519","-C","disposable","-N","","-f",key],
                       check=True)
        setup(root/"repo","smoke")
        cli(root,"quick",root/"repo","smoke",root/"work","--signer",root/"signer.pub")
        (root/"work/report.sql").write_text("SELECT customer, count(*) FROM sales GROUP BY customer")
        oef.save(root/"work/test.json",dict(rows=[[1,"U","N",1,5,"pending"]],expected=[["U",1]]))
        cli(root,"collect",root/"work")
        control = root/"control"
        candidate = oef.read(control/"flow.json")["gate"]["candidate"]
        cli(root,"approve",candidate,"--key",key,"--trust",root/"signer.pub")
        cli(root,"integrate",candidate,"--trust",root/"signer.pub")
        s = oef.read(control/"flow.json")
        raw = delivery.statement(s)
        (out/"statement.json").write_bytes(raw)
        (out/"statement.sig").write_bytes((control/"approval.sig").read_bytes())
        (out/"allowed").write_text("operator "+delivery.public_key(root/"signer.pub")+"\n")
        (out/"report.json").write_bytes((control/(s["gate"]["evidence"]["report"]+".results")).read_bytes())


def check(out):
    raw = (out/"statement.json").read_bytes()
    def verify(data):
        return subprocess.run(["ssh-keygen","-Y","verify","-f",out/"allowed","-I","operator",
            "-n","oef-decision-v1","-s",out/"statement.sig"],input=data,capture_output=True,timeout=10)
    good = verify(raw)
    oef.require(good.returncode == 0 and verify(raw+b" ").returncode != 0,"signature check")
    ev = oef.parse(raw)["evidence"]
    oef.require(ev["report"] == oef.digest(oef.encode(oef.read(out/"report.json"))),"report")
    oef.require(ev["verifier"] == oef.digest(delivery.RUNNER.read_bytes()),"verifier")
    print(good.stdout.decode().strip())
    print("Signed fixture verified. Modified message refused. Self-issued test key only.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--issue",action="store_true")
    args=p.parse_args()
    if args.issue:
        issue(args.folder)
    check(args.folder)
