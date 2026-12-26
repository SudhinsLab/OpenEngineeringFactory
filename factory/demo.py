"""One real CLI process per step. No LLM. All identities are illustrative."""
import json
from pathlib import Path
import subprocess
import sys
import oef
from replay import Fixture, TASK


def demo():
    f = Fixture()
    try:
        root = Path(f.tmp.name)
        def call(*args, expected=0):
            p = subprocess.run([sys.executable, "-I", str(TASK.parents[1] / "oef.py"),
                                str(root / "control"), *map(str, args)],
                               text=True, capture_output=True)
            if p.returncode != expected:
                raise RuntimeError(args, p.stderr, p.stdout)
            value = json.loads(p.stdout) if p.stdout else {}
            print(args[0], value.get("phase", p.stderr.strip() or "ok"))
            return value
        call("init", f.repo)
        call("validate", TASK)
        call("create", TASK)
        call("start", "--rev", 0)
        call("submit", f.candidate("extra"), "--rev", 1)
        call("check", "--rev", 2, expected=1)
        s = call("status")
        assert s["history"][-1]["reason"] == "criteria"
        call("start", "--rev", 3)
        handoff = call("export")
        f.git("switch", "-q", "-c", "retry", f.base)
        packet = root / "reply.json"
        packet.write_bytes(oef.encode(dict(handoff=handoff, commit=f.candidate("valid"))))
        call("import", packet, "--rev", 4)
        call("check", "--rev", 4, expected=2)
        call("check", "--rev", 5)
        call("review", "mock", "--rev", 6)
        call("accept", "--rev", 7, expected=2)
        call("promote", "--rev", 7)
        call("accept", "--rev", 8)
        s = call("status")
        assert s["used"] == 2 and s["phase"] == "accepted"
        print(json.dumps(s, indent=2))
    finally:
        f.tmp.cleanup()


if __name__ == "__main__":
    demo()
