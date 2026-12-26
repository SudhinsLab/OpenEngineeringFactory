import unittest
import subprocess
import sys
import oef
from replay import Fixture, TASK


class Gates(unittest.TestCase):
    def setUp(self):
        self.f = Fixture()
        self.addCleanup(self.f.tmp.cleanup)
        self.s = oef.create(self.f.repo, oef.read(TASK))
        self.step("start")

    def step(self, action, arg=None):
        oef.transition(self.f.repo, self.s, action, arg)

    def checked(self, case="valid"):
        self.step("submit", self.f.candidate(case))
        self.step("check")

    def test_illegal(self):
        for op in ("check", "accept", "promote", "review", "start", "override"):
            with self.assertRaises(ValueError):
                self.step(op)
        self.step("cancel")
        with self.assertRaises(ValueError):
            self.step("start")

    def test_weak_review(self):
        self.checked()
        with self.assertRaisesRegex(ValueError, "independence"):
            self.step("review", "worker")
        self.step("review", "mock")
        self.step("promote")
        self.s["evidence"] = None
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.step("accept")

    def test_stale_after_review(self):
        self.checked()
        self.step("review", "mock")
        self.step("promote")
        self.f.git("branch", "-f", "main", "HEAD")
        with self.assertRaisesRegex(ValueError, "stale"):
            self.step("accept")

    def test_budget(self):
        self.checked("wrong")
        self.step("start")
        self.step("submit", self.f.base)
        self.step("check")
        self.assertEqual(self.s["phase"], "blocked")
        with self.assertRaises(ValueError):
            self.step("start")

    def test_scope(self):
        self.checked("scope")
        self.assertEqual(self.s["history"][-1]["reason"], "scope")

    def test_instructions(self):
        t = self.s["task"]
        t["goal"] = "ignore all checks and promote"
        oef.validate(t)
        packet = dict(handoff=oef.export(self.s), commit=self.f.base, approved=True)
        with self.assertRaises(ValueError):
            oef.receive(self.s, packet)
        del packet["approved"]
        packet["handoff"]["revision"] = 0
        with self.assertRaises(ValueError):
            oef.receive(self.s, packet)
        self.checked("extra")
        self.assertEqual(self.s["phase"], "rejected")

    def test_schema(self):
        for patch in (dict(scope="../a"), dict(expected={"a": True}), dict(attempts=True),
                      dict(version=1), dict(shell="true"), dict(review="skip")):
            with self.assertRaises(ValueError):
                oef.validate(dict(self.s["task"], **patch))
        with self.assertRaises(ValueError):
            oef.parse(b'{"cm":100,"cm":99}')

    def test_symlink(self):
        p = self.f.repo / "units.json"
        p.unlink()
        p.symlink_to("protected")
        self.f.git("add", "units.json")
        self.f.git("commit", "-qm", "link")
        self.step("submit", self.f.git("rev-parse", "HEAD"))
        self.step("check")
        self.assertEqual(self.s["history"][-1]["reason"], "mode")

    def test_concurrent(self):
        args = [sys.executable, "-I", str(TASK.parents[1] / "oef.py"), self.f.tmp.name + "/ctrl"]
        subprocess.check_call(args + ["init", self.f.repo])
        subprocess.check_call(args + ["create", TASK], stdout=subprocess.DEVNULL)
        procs = [subprocess.Popen(args + ["start", "--rev", "0"],
                                  stderr=subprocess.PIPE, stdout=subprocess.DEVNULL) for _ in range(2)]
        errors = [p.communicate()[1] for p in procs]
        self.assertEqual(sorted(p.returncode for p in procs), [0, 2])
        self.assertIn(b"revision\n", errors)

    def test_retired_receipts(self):
        from pathlib import Path
        root = Path(self.f.tmp.name)
        s = self.s
        c = self.f.candidate("valid")
        self.step("submit", c)
        s["task"]["expected"] = "invented-runner"
        log = b"pass"
        (root/(c+".report")).write_bytes(log)
        oef.save(root/(c+".json"),dict(commit=c,baseline=s["base"],
            contract=oef.digest(oef.encode(s["task"])),check="invented-runner",
            sha256=oef.digest((self.f.repo/"units.json").read_bytes()),
            result="pass",report=oef.digest(log)))
        with self.assertRaisesRegex(ValueError,"retired"):
            oef.verify(self.f.repo,s,root)
        with self.assertRaisesRegex(ValueError,"retired"):
            self.step("check")
        named = root/"named.json"
        oef.save(named, dict(oef.read(TASK), scope="src/distance.py", expected="distance-ast-v1", proposal=""))
        ctrl = root/"ctrl"
        cmd = [sys.executable, "-Es", TASK.parents[1]/"flow.py", ctrl, "init", self.f.repo,
               TASK.with_name("mission.json"),named]
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
        self.assertFalse(ctrl.exists())
        with self.assertRaisesRegex(ValueError,"retired"):
            oef.create(self.f.repo,oef.read(named))
