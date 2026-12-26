import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import flow
from flow_demo import HERE
import oef
from replay import TASK, Fixture


class Boundaries(unittest.TestCase):
    def setUp(self):
        self.f = Fixture()
        self.addCleanup(self.f.tmp.cleanup)
        self.root = Path(self.f.tmp.name)
        self.old = self.root / "prior"
        self.old.mkdir()
        self.final = oef.read(HERE / "experiments/03/raw/final.json")

    def refused(self, old):
        target = self.root / "new"
        p = subprocess.run([sys.executable, HERE / "flow.py", target, "init", self.f.repo,
                            TASK.with_name("mission.json"), TASK, "--adopt", old], capture_output=True)
        self.assertEqual(p.returncode, 2, p.stderr)
        self.assertFalse(target.exists())

    def test_bad_advice(self):
        path = self.old / "flow.json"
        for a in (True, {}, "go", {"pad": "x"*65000}):
            oef.save(path, dict(stage="closed", advice=a))
            self.refused(self.old)
        for k, v in (("commit", "0"*40), ("extra", True), ("decision", "other"),
                     ("proposal", {}), ("origin", None)):
            state = dict(self.final, advice=dict(self.final["advice"], **{k:v}))
            oef.save(path, state)
            self.refused(self.old)
        self.final["gate"]["evidence"]["report"] = "0"*64
        oef.save(path, self.final)
        self.refused(self.old)

    def test_symlinks(self):
        path = self.old / "flow.json"
        oef.save(path, self.final)
        link = self.root / "alias"
        link.symlink_to(self.old)
        self.refused(link)
        path.rename(self.root / "original")
        path.symlink_to(self.root / "original")
        self.refused(self.old)

    def test_newline_limit(self):
        path = self.old / "edge"
        oef.save(path, "x"*65533)
        self.assertEqual(path.stat().st_size, 65536)
        with self.assertRaises(ValueError):
            oef.save(path, "x"*65534)
        self.assertEqual(len(oef.read(path)), 65533)

    def test_no_lesson(self):
        s = self.final
        s["stage"] = "learn"
        s["events"] = s["events"][:-2]
        s["advice"] = None
        flow.decide(self.f.repo, s, "close", "No lesson.", self.old)
        self.assertEqual(s["stage"], "closed")
        self.assertIsNone(s["advice"])

    def test_blind_projection(self):
        s = dict(self.final, stage="review", format=3)
        p = flow.packet(s)
        self.assertNotIn("evidence", p)
        self.assertNotIn("summary", json.dumps(p))
        self.assertNotIn("advice", p)
        self.assertIn("candidate", p)
