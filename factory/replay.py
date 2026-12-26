"""Matched synthetic replay. Only disposable fixture repos are modified."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import oef

TASK = Path(__file__).parent / "starter/task.json"
CASES = "valid wrong regression scope absent stale no_evidence no_review no_promotion extra".split()


class Fixture:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "fixture"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@localhost")
        (self.repo / "protected").write_text("fixed")
        self.base = self.commit({"mm": 1000})
        self.git("switch", "-q", "-c", "candidate")

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        stamp = "2001-01-01T00:00:00+0000"
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
        return subprocess.check_output(["git", "-C", self.repo, *args], env=env).decode().strip()

    def commit(self, data):
        (self.repo / "units.json").write_bytes(oef.encode(data))
        self.git("add", ".")
        self.git("commit", "-qm", "snapshot")
        return self.git("rev-parse", "HEAD")

    def candidate(self, case):
        if case == "absent":
            return self.base
        if case == "scope":
            (self.repo / "protected").write_text("changed")
        data = {"cm": 99 if case == "wrong" else 100,
                "mm": 1 if case == "regression" else 1000}
        if case == "extra":
            data["km"] = -1
        c = self.commit(data)
        if case == "stale":
            self.git("branch", "-f", "main", c)
        return c


def run(f, state, c, case, arm):
    def step(action, arg=None):
        oef.transition(f.repo, state, action, arg)
    if arm == "A":
        return "report"
    step("submit", c)
    if case == "no_evidence":
        return "missing"
    step("check")
    if state["phase"] != "verified":
        return state["history"][-1]["reason"]
    if arm == "B":
        return "pass"
    if case == "no_review":
        return "unreviewed"
    step("review", "mock")
    if arm == "C":
        return "pass"
    if case != "no_promotion":
        step("promote")
    try:
        step("accept")
    except ValueError as exc:
        if str(exc) != "promotion":
            raise
        return "unpromoted"
    return "pass"


def main():
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("rep case arm base candidate reason accepted violation regression ms rework human".split())
    for rep in range(3):
        for case in CASES:
            f = Fixture()
            try:
                states = [oef.create(f.repo, oef.read(TASK)) for _ in "ABCD"]
                for state in states:
                    oef.transition(f.repo, state, "start")
                c = f.candidate(case)
                for arm, state in zip("ABCD", states):
                    start = time.perf_counter()
                    reason = run(f, state, c, case, arm)
                    ms = (time.perf_counter() - start) * 1000
                    ok = reason in ("pass", "report")
                    out.writerow([rep, case, arm, f.base, c, reason, int(ok),
                                  int(ok and case != "valid"), int(ok and case == "regression"),
                                  round(ms, 3), 0, 0])
            finally:
                f.tmp.cleanup()


if __name__ == "__main__":
    main()
