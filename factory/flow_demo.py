"""Reproducible scripted operator exercise using separate CLI invocations."""
import json
from pathlib import Path
import subprocess
import sys
import oef
from replay import Fixture, TASK

HERE = TASK.parents[1]


def call(control, *args, rc=0):
    p = subprocess.run([sys.executable, HERE / "flow.py", control, *map(str, args)],
                       capture_output=True, text=True)
    if p.returncode != rc:
        raise RuntimeError(args, p.stderr, p.returncode)
    if not p.stdout:
        raise RuntimeError(p.stderr)
    return json.loads(p.stdout)


def send(ctrl, p, data, *args):
    reply = p["reply"]
    reply["body"].update(data)
    path = ctrl.parent / "reply.json"
    oef.save(path, reply)
    return call(ctrl, "receive", path, *args)


def op(ctrl, p, action, reason, rc=0):
    return call(ctrl, "operator", p["binding"]["revision"], action, reason, rc=rc)


def demo():
    f = Fixture()
    try:
        tmp = Path(f.tmp.name)
        ctrl = tmp / "control"
        mission = TASK.with_name("mission.json")
        task = oef.read(TASK)
        task["proposal"] = "Require equality to exclude extra unit keys."
        oef.save(tmp / "task", task)
        p = call(ctrl, "init", f.repo, mission, tmp / "task")
        p = send(ctrl, p, dict(plan="Replace the table.", criteria="Exact values and no extra keys.",
                               escalation="Stop if existing units differ."))
        expected = task["expected"]
        mutant = dict(expected, km=-1)
        data = oef.encode(dict(subset=expected.items() <= mutant.items(), exact=expected == mutant))
        artifact = tmp / "experiment"
        artifact.write_bytes(data)
        p = send(ctrl, p, dict(hypothesis="Exact equality detects extra keys.",
                               observation=data.decode(), artifact=oef.digest(data),
                               limitation="One mutation only.", outcome="supported"),
                 "--artifact", artifact)
        p = op(ctrl, p, "use", "The experiment covers the proposed check.")
        for case in ("extra", "valid"):
            if case == "valid":
                p = call(ctrl, "packet")
                if p["binding"]["role"] != "retry":
                    raise RuntimeError("expected rejection")
                p = op(ctrl, p, "retry", "Remove the invalid extra key.")
                f.git("switch", "-qc", "repair", f.base)
            p = send(ctrl, p, dict(commit=f.candidate(case), summary="Updated units.",
                                   remaining="Verify independently."))
            p = op(ctrl, p, "check", "Check snapshot.", rc=int(case == "extra"))
        p = send(ctrl, p, dict(verdict="pass", finding="No extra key.",
                               coverage="Compared both entries and the changed path."))
        p = op(ctrl, p, "accept", "Verified exact table and reviewed transfer.")
        p = send(ctrl, p, dict(lesson="Check unexpected keys.",
                               counterexample="A negative km entry passed a subset check."))
        p = op(ctrl, p, "retain", "Reuse only for closed tables.")
        future = call(tmp / "next", "init", f.repo, mission, tmp / "task", "--adopt", ctrl)
        state = call(ctrl, "status")
        if not future["advice"] or state["gate"]["phase"] != "accepted":
            raise RuntimeError("incomplete")
        print(json.dumps(dict(actions=[e["action"] for e in state["events"]],
                              candidate=p["candidate"], phase=state["gate"]["phase"],
                              attempts=p["attempts_used"], adopted=future["advice"]["proposal"],
                              research=data.decode()), indent=2))
    finally:
        f.tmp.cleanup()


if __name__ == "__main__":
    demo()
