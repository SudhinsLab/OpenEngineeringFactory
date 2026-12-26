"""Read-only E03 audit. Reconstruct Git, recompute report and check both packet bindings."""
import subprocess
from pathlib import Path
import tempfile
import flow
import oef
import revision_check
from prepare_trial import prepare, EXP

RAW = EXP / "raw"


def replay(root):
    # Reuse the archived run id ONLY in this disposable replay.
    repo = root / "repo"
    prepare(root)
    oef.require(oef.digest((RAW/"final.json").read_bytes()) ==
                "157dbc0efb0c3d5e3121e9b58ad476400f0175d6131d171ddbb114ebfc80f5f5",
                "archived state changed")
    final = oef.read(RAW/"final.json")
    g = final["gate"]
    oef.require(g["base"] == oef.base(repo) and g["task"] == oef.read(EXP/"task.json")
                and final["mission"] == oef.read(EXP/"mission.json"), "baseline mismatch")
    data = (RAW / "candidate.txt").read_bytes()
    (repo / "match.py").write_bytes(data)
    oef.git(repo, "add", "match.py")
    tree = oef.git(repo, "write-tree").decode().strip()
    commit = (RAW / "commit.txt").read_bytes()
    oef.require(commit.startswith(("tree " + tree + "\n").encode()), "tree mismatch")
    oid = subprocess.check_output(["git", "-C", repo, "hash-object", "-t", "commit",
                                   "-w", "--stdin"], input=commit).decode().strip()
    worker = oef.read(RAW / "implement-reply.json")
    oef.require(worker["body"]["commit"] == oid, "commit mismatch")
    oef.require(oid == g["candidate"] and oef.git(repo,"rev-parse",oid+"^").decode().strip()
                == g["base"], "wrong commit")
    results = revision_check.report(data)
    expected = dict(baseline=g["base"],commit=oid,sha256=oef.digest(data),
                    contract=oef.digest(oef.encode(g["task"])), check="revision-v1",
                    report=oef.digest(oef.encode(results)),result="pass")
    oef.require(not results["failures"] and results == oef.read(RAW/"report.json")
                and expected == g["evidence"], "historical evidence mismatch")
    for role, index, phase in (("implement",1,"active"),("review",3,"verified")):
        gate = dict(g,history=g["history"][:index],phase=phase,reviewer=None,promoted=False)
        if role=="implement":
            gate.update(candidate=None,evidence=None)
        prefix = dict(final,stage=role,events=final["events"][:index],advice=None,gate=gate)
        packet = flow.packet(prefix)
        reply = oef.read(RAW/(role+"-reply.json"))
        oef.require(packet == oef.read(RAW/(role+"-packet.json"))
                    and reply == dict(binding=packet["binding"],body=final["events"][index]["body"]),
                    "archive binding mismatch")
    print("E03 archive verified",oid,results)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        replay(Path(tmp))
