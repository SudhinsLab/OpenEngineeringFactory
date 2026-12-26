"""Local operator console. Run from a trusted checkout with python3 -I."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate key")
    return dict(pairs)


def parse(data):
    require(len(data) <= 65536, "oversize")
    return json.loads(data.decode("utf8"), object_pairs_hook=unique)


def read(path):
    with open(path, "rb") as stream:
        return parse(stream.read(65537))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False).encode()


def name(value):
    require(isinstance(value, str) and re.fullmatch("[a-z][a-z0-9_-]{0,47}", value), "name")
    return value


def oid(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{40}([0-9a-f]{24})?", value), "oid")
    return value


def table(obj):
    require(type(obj) is dict and 0 < len(obj) <= 128, "table")
    for k, v in obj.items():
        name(k)
        require(type(v) is int and abs(v) < 2**53, "integer")


def validate(t):
    require(type(t) is dict and set(t) == set(
        "version id owner goal scope expected attempts review proposal".split()), "fields")
    if type(t["version"]) is int and t["version"] == 3:
        import delivery
        require(t["scope"] == delivery.PATHS and t["expected"] == "sales-v1"
                and t["goal"] == delivery.reports.GOALS[t["id"]]
                and t["owner"] == "worker" and t["proposal"] == ""
                and type(t["attempts"]) is int and t["attempts"] == 2
                and t["review"] in ("self", "separate"), "unsupported v3 contract")
        return t
    require(type(t["version"]) is int and t["version"] == 2, "version")
    name(t["id"])
    name(t["owner"])
    require(isinstance(t["scope"], str) and re.fullmatch(
        r"(?:[a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.][a-zA-Z0-9_]+", t["scope"])
        and len(t["scope"]) <= 200, "scope")
    require(type(t["expected"]) is dict, "v2 named verifiers retired")
    require(t["scope"].endswith(".json"), "scope")
    table(t["expected"])
    require(type(t["attempts"]) is int and 1 <= t["attempts"] <= 5, "budget")
    require(t["review"] in ("self", "separate"), "review")
    for k in ("goal", "proposal"):
        require(isinstance(t[k], str) and len(t[k]) <= 500, "text")
    require(t["goal"].strip() and (not t["proposal"] or t["proposal"].strip()), "empty")
    return t


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_NO_REPLACE_OBJECTS="1", GIT_OPTIONAL_LOCKS="0", GIT_ALLOW_PROTOCOL="")
    return subprocess.check_output(["git", "-C", repo, *args], env=env,
                                   stderr=subprocess.DEVNULL, timeout=10)


def base(repo):
    return oid(git(repo, "rev-parse", "--verify", "refs/heads/main").decode().strip())


def verify(repo, s, control=None):
    validate(s["task"])
    if s["task"]["version"] == 3:
        import delivery
        return delivery.verify(repo, s, control)
    t, b, c = s["task"], s["base"], s["candidate"]
    require(base(repo) == b, "stale")
    require(git(repo, "rev-list", "--parents", "-1", oid(c)).split() ==
            [c.encode(), b.encode()], "parent")
    raw = git(repo, "diff-tree", "-r", "--raw", "--no-abbrev", "--no-renames",
              "--no-ext-diff", "-z", b, c).split(b"\0")
    require(len(raw) == 3 and raw[1] == t["scope"].encode(), "scope")
    old, new, _, blob, status = raw[0].split()
    require((old, new, status) == (b":100644", b"100644", b"M"), "mode")
    blob = oid(blob.decode())
    require(int(git(repo, "cat-file", "-s", blob)) <= 65536, "oversize")
    data = git(repo, "cat-file", "blob", blob)
    actual = parse(data)
    table(actual)
    require(t["expected"] == actual, "criteria")
    return dict(commit=c, baseline=b, sha256=digest(data), contract=digest(encode(t)),
                check="integer-exact-v2")


def transition(repo, s, action, arg=None, control=None):
    """Apply inside a transaction. Failed verification is a durable result."""
    t, phase = validate(s["task"]), s["phase"]
    require(phase not in ("accepted", "cancelled", "blocked"), "terminal")
    if action == "cancel":
        s["phase"] = "cancelled"
    elif action == "start":
        require(phase in ("ready", "rejected"), "state")
        require(base(repo) == s["base"], "stale")
        s.update(phase="active", used=s["used"] + 1, evidence=None,
                 candidate=None, reviewer=None, promoted=False)
    elif action == "submit":
        require(phase == "active", "state")
        s.update(candidate=oid(arg), phase="submitted")
    elif action == "check":
        require(phase == "submitted", "state")
        try:
            s.update(evidence=verify(repo, s, control), phase="verified")
        except (ValueError, RecursionError, subprocess.CalledProcessError) as err:
            reason = str(err) if type(err) is ValueError else "invalid input or object"
            s.update(phase="rejected", failure=reason)
    elif action == "reject":
        require(phase in ("submitted", "verified", "reviewed"), "state")
        s.update(phase="rejected", failure=name(arg))
    elif action == "review":
        require(phase == "verified", "evidence")
        require(t["review"] == "self" or name(arg) != t["owner"], "independence")
        s.update(phase="reviewed", reviewer=name(arg))
    elif action == "promote":
        require(phase == "reviewed" and t["proposal"] and not s["promoted"], "proposal")
        s.update(promoted=True)
    elif action == "accept":
        require(phase == "reviewed", "review")
        require(not t["proposal"] or s["promoted"], "promotion")
        require(s["evidence"] and s["evidence"] == verify(repo, s, control), "evidence")
        s.update(phase="accepted")
    else:
        raise ValueError("action")
    if s["phase"] == "rejected" and s["used"] >= t["attempts"]:
        s["phase"] = "blocked"
    s["history"].append(dict(action=action, arg=arg, phase=s["phase"],
                             evidence=s["evidence"], reason=s.pop("failure", None)))


def create(repo, task):
    return dict(task=validate(task), base=base(repo), used=0, phase="ready",
                history=[], evidence=None)


def export(s):
    return dict(task=s["task"], base=s["base"], revision=len(s["history"]),
                phase=s["phase"], candidate=s.get("candidate"))


def receive(s, packet):
    require(type(packet) is dict and set(packet) == {"handoff", "commit"} and
            encode(packet["handoff"]) == encode(export(s)), "handoff")
    return oid(packet["commit"])


def checked_bytes(obj):
    raw = encode(obj) + b"\n"
    require(len(raw) <= 65536, "state exceeds 65536 bytes including newline")
    return raw


def save(path, obj):
    raw = checked_bytes(obj)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("control", type=Path)
    p.add_argument("action", choices="init validate create status export import start submit check review reject promote accept cancel".split())
    p.add_argument("value", nargs="?")
    p.add_argument("--rev", type=int, help="required for state transitions")
    a = p.parse_args()
    root, op, v = a.control.resolve(), a.action, a.value
    require((v is not None) == (op in "init validate create import submit review reject".split()), "argument")
    if op == "validate":
        validate(read(v))
        return 0
    if op == "init":
        repo = Path(v).resolve()
        require(repo not in root.parents and root not in repo.parents and root != repo, "external state")
        base(repo)
        root.mkdir(mode=0o700)
        save(root / "project", str(repo))
        return 0
    path = root / "state"
    with (root / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        repo = read(root / "project")
        if op == "create":
            require(not path.exists(), "occupied")
            s = create(repo, read(v))
            require(s["task"]["version"] == 2, "use flow.py quick for v3")
        else:
            s = read(path)
            if op in ("status", "export"):
                print(json.dumps(s if op == "status" else export(s), indent=2))
                return 0
            require(a.rev == len(s["history"]), "revision")
            if op == "import":
                op, v = "submit", receive(s, read(v))
            transition(repo, s, op, v, root)
        require(len(encode(s)) <= 65536, "state size")
        save(path, s)
        print(json.dumps(export(s)))
        return int(s["phase"] in ("rejected", "blocked"))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, TypeError, RecursionError, OSError, subprocess.SubprocessError) as e:
        print(str(e) if type(e) is ValueError else "invalid data or local operation failed",
              file=sys.stderr)
        sys.exit(2)
