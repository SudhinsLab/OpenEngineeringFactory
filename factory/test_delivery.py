from pathlib import Path
import sqlite3
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import delivery
import flow
import oef
from pilot import cli, setup
import reports


class Delivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.repo = root / "repo"
        self.base = setup(self.repo,"smoke")
        self.ctrl = root / "control"
        self.work = root / "work"

    def start(self,*args):
        cli(self.root,"quick",self.repo,"smoke",self.work,*args)
        (self.work/"report.sql").write_text("SELECT customer, count(*) FROM sales GROUP BY customer")
        oef.save(self.work/"test.json",dict(rows=[[1,"U","N",1,5,"pending"]],expected=[["U",1]]))

    def submit(self):
        cli(self.root,"collect",self.work)
        self.s = oef.read(self.ctrl/"flow.json")
        self.c = self.s["gate"]["candidate"]

    def test_signed(self):
        key = self.root/"key"
        subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-C","fixture","-f",key],check=True)
        trust = self.root/"key.pub"
        self.start("--signer",trust)
        self.submit()
        cli(self.root,"approve",self.c,rc=2)
        cli(self.root,"approve",self.c,"--key",key,"--trust",trust)
        s = oef.read(self.ctrl/"flow.json")
        delivery.attest(self.ctrl,s,trust)
        s["gate"]["evidence"]["environment"]["python"]="different"
        with self.assertRaises(subprocess.CalledProcessError):
            delivery.attest(self.ctrl,s,trust)
        (self.ctrl/"approval.sig").write_bytes(b"bad")
        cli(self.root,"integrate",self.c,"--trust",trust,rc=2)
        self.assertEqual(oef.base(self.repo),self.base)

    def test_changed_verifier(self):
        self.start()
        self.submit()
        replacement = self.root/"different.py"
        replacement.write_bytes(delivery.RUNNER.read_bytes()+b"\n")
        g=self.s["gate"]
        with patch.object(delivery,"RUNNER",replacement):
            self.assertNotEqual(delivery.verify(self.repo,g,self.ctrl),g["evidence"])
        path=self.ctrl/(g["evidence"]["report"]+".results")
        oef.save(path,{"ok":True})
        cli(self.root,"approve",self.c,rc=2)

    def test_review(self):
        self.start("--review")
        self.submit()
        cli(self.root,"approve",self.c,rc=2)
        dest=self.root/"review"
        cli(self.root,"handoff",dest)
        p=oef.read(dest/"ticket.json")
        self.assertNotIn("evidence",p)
        self.assertNotIn("summary",str(p))
        p["reply"]["body"]=dict(verdict="pass",finding="good",coverage="fixture")
        oef.save(dest/"reply.json",p["reply"])
        cli(self.root,"receive",dest/"reply.json")
        cli(self.root,"approve",self.c)
        cli(self.root,"integrate",self.c,"--unsigned-local")
        self.assertEqual(oef.base(self.repo),self.c)

    def test_race_at_update(self):
        self.start()
        self.submit()
        cli(self.root,"approve",self.c)
        s=oef.read(self.ctrl/"flow.json")
        other=delivery.make_commit(self.repo,self.base,{"report.sql":b"SELECT 42"})
        def intervene(*args):
            oef.git(self.repo,"update-ref","refs/heads/main",other,self.base)
        with patch.object(delivery,"attest",side_effect=intervene):
            with self.assertRaises(subprocess.CalledProcessError):
                delivery.integrate(self.repo,s,self.ctrl,self.c,unsigned_local=True)
        self.assertEqual(oef.base(self.repo),other)
        cli(self.root,"integrate",self.c,"--unsigned-local",rc=2)

    def test_scope_and_retry(self):
        self.start()
        outside=self.work/"extra"
        outside.write_text("not allowed")
        cli(self.root,"collect",self.work,rc=2)
        outside.unlink()
        (self.work/"report.sql").write_text("SELECT 1")
        cli(self.root,"collect",self.work,rc=1)
        cli(self.root,"operator","3","retry","Fix query.")
        cli(self.root,"collect",self.work,rc=2)
        self.assertEqual(oef.base(self.repo),self.base)

    def test_sql_boundary(self):
        path=self.ctrl
        for sql in ("ATTACH DATABASE '"+str(path)+"' AS outside",
                    "SELECT load_extension('unavailable')", "DROP TABLE sales",
                    "PRAGMA database_list","SELECT * FROM sqlite_schema"):
            with self.assertRaises(sqlite3.DatabaseError):
                reports.query(sql,[])
        self.assertFalse(path.exists())

    def test_operator_records_not_identity_proofs(self):
        self.start()
        cli(self.root,"collect",self.work,"--actor","wrong","model",rc=2)
        cli(self.root,"collect",self.work,"--actor","worker","model")
        s=oef.read(self.ctrl/"flow.json")
        self.assertEqual(s["events"][1]["actor"]["basis"],"operator-recorded")

    def test_changed_ticket(self):
        self.start()
        t=oef.read(self.work/"ticket.json")
        t["instructions"]="new rules"
        oef.save(self.work/"ticket.json",t)
        cli(self.root,"collect",self.work,rc=2)

    def test_key_substitution_and_policy_stripping(self):
        for k in ("owner","other"):
            subprocess.run(["ssh-keygen","-q","-t","ed25519","-N","","-C","fixture",
                            "-f",self.root/k],check=True)
        trust=self.root/"owner.pub"
        self.start("--signer",trust)
        self.submit()
        cli(self.root,"approve",self.c,"--key",self.root/"owner","--trust",trust)
        cli(self.root,"integrate",self.c,rc=2)
        cli(self.root,"integrate",self.c,"--unsigned-local",rc=2)
        path=self.ctrl/"flow.json"
        s=oef.read(path)
        # Reproduce the original attack on an isolated fixture with a second valid key.
        s["signer"]=delivery.public_key(self.root/"other.pub")
        oef.save(path,s)
        delivery.attest(self.ctrl,s,self.root/"other.pub",self.root/"other")
        (self.ctrl/"allowed").write_text("operator "+s["signer"]+"\n")
        cli(self.root,"integrate",self.c,"--trust",trust,rc=2)
        s["signer"]=None
        oef.save(path,s)
        cli(self.root,"integrate",self.c,"--trust",trust,rc=2)
        self.assertEqual(oef.base(self.repo),self.base)

    def test_interrupted_intake(self):
        self.start()
        state = oef.read(self.ctrl/"flow.json")
        delivery.collect(self.repo,state,self.work)  # process dies before save
        pinned = state["gate"]["candidate"]
        query = self.work/"report.sql"
        original = query.read_bytes()
        query.write_bytes(original+b" ")
        cli(self.root,"collect",self.work,rc=2)
        query.write_bytes(original)
        self.submit()
        self.assertEqual(pinned,self.c)
