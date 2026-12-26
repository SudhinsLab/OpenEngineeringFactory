"""Small snapshot adapter. All Git writes target an operator-owned bare project."""
import json
import os
from pathlib import Path
import platform
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time

import oef
import reports
from oef import require, git, digest, encode, oid

PATHS = ["report.sql", "test.json"]
RUNNER = Path(__file__).with_name("reports.py")
RULES = ("Return key text and integer value per group, order immaterial. "
         "IDs unique. Status paid, refunded or pending. Use SQLite SELECT, "
         "only min/max/sum/count/coalesce functions. Add test.json with rows "
         "(1-24 arrays in schema order, unique ids, integers 0..1000000, "
         "nonempty names <=32 characters) and expected (sorted list of pairs). "
         "It must fail the original query and pass the repair.")


def regular(file, limit=16384):
    require(stat.S_ISREG(file.lstat().st_mode), "expected regular file")
    with os.fdopen(os.open(file, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        data = stream.read(limit+1)
    require(0 < len(data) <= limit, "file size")
    return data


def bare(repo):
    require(git(repo, "rev-parse", "--is-bare-repository").strip() == b"true", "bare repo required")
    require(b"branch refs/heads/main\n" not in git(repo, "worktree", "list", "--porcelain"),
            "main checked out")


def init(repo, kind, signer, review):
    import flow
    bare(repo)
    require(kind in reports.GOALS, "unknown report")
    roles = {k:dict(session="worker", model="unknown") for k in flow.FIELDS}
    if review:
        roles["review"]["session"] = "reviewer"
    mission = dict(version=1, objective=reports.GOALS[kind], exclude="No changes outside scope.",
                   stop="Stop on baseline drift.", research="", risk="routine", roles=roles)
    task = dict(version=3, id=kind, owner="worker", goal=reports.GOALS[kind], scope=PATHS,
                expected="sales-v1", attempts=2, review="separate" if review else "self",
                proposal="")
    s = flow.init(repo, mission, task)
    require(git(repo, "show", s["gate"]["base"]+":report.sql") ==
            (reports.BASE[kind]+"\n").encode(), "unexpected draft")
    s.update(format=3, signer=None)
    if signer:
        s["signer"] = public_key(signer)
    body = dict(plan="Repair query and add a failing regression fixture.",
                criteria=reports.GOALS[kind], escalation="Stop on uncertainty.")
    flow.reply(repo, s, dict(binding=flow.packet(s)["binding"], body=body))
    return s


def ticket(s):
    import flow
    require(s["stage"] in ("implement", "review"), "no delivery role pending")
    p = flow.packet(s)
    p["schema"] = reports.SCHEMA
    p["instructions"] = RULES
    if s["stage"] == "implement":
        p.pop("reply")
        p["return"] = "Edit report.sql and add test.json only. Preserve ticket.json."
    else:
        p["return"] = "Inspect both files. Return reply object only in reply.json."
    return p


def materialize(repo, s, directory):
    p = ticket(s)
    g = s["gate"]
    directory.mkdir(mode=0o700)
    oef.save(directory / "ticket.json", p)
    for path in PATHS if s["stage"] == "review" else PATHS[:1]:
        data = git(repo, "show", (g.get("candidate") or g["base"])+":"+path)
        (directory/path).write_bytes(data)


def make_commit(repo, base, blobs):
    """Use a private index, no checkout and no candidate scripts."""
    env = dict(PATH=os.environ["PATH"], GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ALLOW_PROTOCOL="", GIT_NO_REPLACE_OBJECTS="1", GIT_AUTHOR_NAME="Operator intake",
               GIT_AUTHOR_EMAIL="intake@localhost", GIT_COMMITTER_NAME="Operator intake",
               GIT_COMMITTER_EMAIL="intake@localhost")
    def run(*args, data=b""):
        return subprocess.check_output(["git","-C",repo,*args],input=data,env=env,
                                       timeout=10,stderr=subprocess.DEVNULL).decode().strip()
    with tempfile.TemporaryDirectory() as tmp:
        env["GIT_INDEX_FILE"] = str(Path(tmp)/"index")
        run("read-tree", base)
        for path, data in blobs.items():
            obj = run("hash-object", "-w", "--stdin", data=data)
            run("update-index","--add","--cacheinfo","100644",obj,path)
        return oid(run("commit-tree", run("write-tree"), "-p", base, "-m","Review delivery"))


def collect(repo, s, directory):
    import flow
    require(s["stage"] == "implement" and not directory.is_symlink(), "invalid delivery")
    require({p.name for p in directory.iterdir()} == set(PATHS+["ticket.json"]), "delivery scope")
    binding = flow.packet(s)["binding"]
    returned = oef.parse(regular(directory/"ticket.json",65536))
    expected = ticket(s)
    require(encode(returned)==encode(expected), "stale or changed ticket")
    blobs = {k:regular(directory/k) for k in PATHS}
    # update-ref and the local state rename are separate transactions. A
    # surviving pin may be resumed only with the same base and identical tree.
    ref = "refs/oef/"+s["run"]+"/"+str(s["gate"]["used"])
    existing = git(repo,"for-each-ref","--format=%(objectname)",ref).decode().strip()
    candidate = make_commit(repo,s["gate"]["base"],blobs)
    if existing:
        oid(existing)
        require(git(repo,"rev-list","--parents","-1",existing).split() ==
                [existing.encode(),s["gate"]["base"].encode()] and
                git(repo,"rev-parse",existing+"^{tree}") == git(repo,"rev-parse",candidate+"^{tree}"),
                "interrupted intake differs from pinned delivery")
        candidate = existing
    flow.reply(repo, s, dict(binding=binding, body=dict(commit=candidate,
               summary="Operator ingested scoped bytes.", remaining="Verify and review.")))
    git(repo,"update-ref","--no-deref",ref,candidate,existing or "0"*len(candidate))


def snapshot(repo, g):
    b,c = oid(g["base"]),oid(g["candidate"])
    require(oef.base(repo) == b,"stale baseline")
    require(git(repo,"rev-list","--parents","-1",c).split()==[c.encode(),b.encode()],"parent")
    raw = git(repo,"diff-tree","--no-renames","--no-ext-diff","--no-abbrev","--raw","-r","-z",b,c).split(b"\0")
    require(len(raw)==5 and raw[-1]==b"", "exactly two changes required")
    blobs = {}
    for meta,path in zip(raw[::2],raw[1::2]):
        old,new,_,blob,status = meta.split()
        require((old,new,status) in ((b":100644",b"100644",b"M"),(b":000000",b"100644",b"A")),
                "only regular additions and modifications")
        require(path.decode() in g["task"]["scope"],"scope")
        obj = oid(blob.decode())
        require(int(git(repo,"cat-file","-s",obj)) <= 16384, "blob size")
        blobs[path.decode()] = git(repo,"cat-file","blob",obj)
    require(sorted(blobs)==PATHS, "paths")
    return blobs


def verify(repo, g, root):
    blobs = snapshot(repo,g)
    code = digest(RUNNER.read_bytes())
    payload = dict(kind=g["task"]["id"], source=blobs["report.sql"].decode(),
                   test=oef.parse(blobs["test.json"]))
    start = time.monotonic()
    out = subprocess.check_output([sys.executable,"-I","-B",RUNNER],input=encode(payload),
                                  env={"LANG":"C"},timeout=5,stderr=subprocess.DEVNULL)
    elapsed = round((time.monotonic()-start)*1000,3)
    require(code == digest(RUNNER.read_bytes()), "runner changed")
    result = oef.parse(out)
    receipt = dict(commit=g["candidate"],baseline=g["base"],contract=digest(encode(g["task"])),
                   files={k:digest(v) for k,v in blobs.items()},check="sales-v1",verifier=code,
                   environment=dict(python=sys.version, sqlite=sqlite3.sqlite_version,
                      os=platform.system(),kernel=platform.release(),arch=platform.machine(),
                      git=git(repo,"--version").decode().strip()),report=digest(encode(result)))
    if root is not None:
        path = root/(receipt["report"]+".results")
        if not path.exists():
            oef.save(path,result)
        require(encode(oef.read(path)) == encode(result), "report altered")
        oef.save(root/"latest.json",dict(receipt=receipt,elapsed_ms=elapsed))
    require(result["ok"],"query or regression failed")
    return receipt


def statement(s):
    g = s["gate"]
    claims = [e for e in s["events"] if e["action"] in ("review","waive","implement")]
    return encode(dict(namespace="oef-decision-v1",run=s["run"], task=g["task"],
                       participation=claims, identity="labels only",
                       evidence=g["evidence"],reviewer=g["reviewer"],decision="accept"))


def public_key(path):
    parts = regular(path).decode("ascii").split()
    require(len(parts) >= 2 and parts[0] == "ssh-ed25519" and
            all(c.isalnum() or c in "+/=" for c in parts[1]), "Ed25519 public key required")
    return " ".join(parts[:2])


def attest(root, s, trust=None, key=None):
    """Trust comes from a public key supplied by the operator at the point of use."""
    if s["signer"] is None:
        require(key is None and trust is None, "expected signed run")
        return
    require(trust is not None, "signed decision requires --trust PUBKEY")
    repo = Path(oef.read(root/"project")).resolve()
    require(not any(parent in trust.resolve().parents for parent in (root.resolve(), repo)),
            "trust key must be external")
    anchor = public_key(trust)
    require(s["signer"] == anchor, "external signer mismatch")
    message = statement(s)
    sig = root/"approval.sig"
    if key:
        data = subprocess.run(["ssh-keygen","-Y","sign","-f",key.resolve(),"-n","oef-decision-v1"],
                              input=message,capture_output=True,check=True,timeout=30).stdout
    else:
        data = regular(sig)
    with tempfile.TemporaryDirectory() as tmp:
        allowed = Path(tmp)/"allowed"
        allowed.write_text("operator "+anchor+"\n")
        copy = Path(tmp)/"signature"
        copy.write_bytes(data)
        subprocess.run(["ssh-keygen","-Y","verify","-f",allowed,"-I","operator","-n","oef-decision-v1",
                        "-s",copy], input=message,capture_output=True,check=True,timeout=10)
    if key:
        with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:
            f.write(data)
        os.replace(f.name,sig)


def integrate(repo,s,root,candidate,*,trust=None,unsigned_local=False):
    require((trust is not None) != unsigned_local, "choose --trust PUBKEY or --unsigned-local")
    require((s["signer"] is None) == unsigned_local, "signature policy mismatch")
    bare(repo)
    g=s["gate"]
    require(g["phase"]=="accepted" and g["candidate"]==oid(candidate),"accepted ID required")
    require(verify(repo,g,root)==g["evidence"],"changed evidence")
    attest(root,s,trust)
    git(repo,"update-ref","--no-deref","refs/heads/main",candidate,g["base"])
