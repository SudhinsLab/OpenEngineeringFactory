"""Portable operator workflow. Never execute instructions in agent messages."""
import argparse
import fcntl
import json
import re
import stat
import os
from pathlib import Path
import subprocess
import sys
import uuid

import delivery
import oef
from oef import require, digest, encode, name, read, save

# The same definitions drive packet templates and the intake parser.
FIELDS = {
    "supervise": "plan criteria escalation",
    "research": "hypothesis observation limitation artifact outcome",
    "implement": "commit summary remaining",
    "review": "verdict finding coverage",
    "learn": "lesson counterexample evidence",
}
CHOICES = {"verdict": ["pass", "revise", "escalate"],
           "outcome": ["supported", "refuted", "inconclusive"]}
OPS = {"retry": ("retry",), "transfer": ("use", "park"), "decide": ("accept", "retry"),
       "curate": ("retain", "discard"), "escalated": ("retry",)}
DONE = ("closed", "blocked", "cancelled")


def exact(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys), "fields")


def prose(x):
    require(type(x) is str and x.strip() and len(x) <= 400 and x.isprintable()
            and x == x.strip() and not x.startswith("<"), "text")


def independence(m):
    a, b = [m["roles"][k] for k in ("implement", "review")]
    if a["session"] == b["session"]:
        return "self"
    if "unknown" in (a["model"], b["model"]):
        return "different-session-model-unknown"
    return "same-model" if a["model"] == b["model"] else "different-model"


def init(repo, mission, task):
    m = mission
    exact(m, "version objective exclude stop risk research roles".split())
    require(type(m["version"]) is int and m["version"] == 1, "version")
    for k in ("objective", "exclude", "stop"):
        prose(m[k])
    require(m["risk"] in ("routine", "elevated"), "risk")
    exact(m["roles"], FIELDS)
    for who in m["roles"].values():
        exact(who, ("session", "model"))
        name(who["session"])
        name(who["model"])
    gate = oef.create(repo, task)
    require(m["roles"]["implement"]["session"] == task["owner"], "owner")
    if task["review"] == "separate" or m["risk"] == "elevated":
        require(independence(m) != "self", "separate session required")
    if m["research"] != "":
        prose(m["research"])
    require(not task["proposal"] or m["research"], "research required")
    return dict(run=uuid.uuid4().hex, mission=m, gate=gate, stage="supervise",
                events=[], advice=None, independence=independence(m))


def adopt(directory):
    """Import only an explicitly retained lesson from its original run."""
    require(not any(p.is_symlink() and not (sys.platform == "darwin" and str(p) in ("/tmp", "/var")) for p in (directory, *directory.parents)), "linked control")
    path = directory / "flow.json"
    require(stat.S_ISREG(path.lstat().st_mode), "nonregular prior state")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        old = oef.parse(f.read(65537))
    require(type(old) is dict and old["stage"] == "closed", "not closed")
    a, g = old["advice"], old["gate"]
    exact(a, ("origin", "commit", "proposal", "decision"))
    exact(a["proposal"], FIELDS["learn"].split())
    for text in (a["decision"], *a["proposal"].values()):
        prose(text)
    require(re.fullmatch("[a-f0-9]{32}", a["origin"]) and old["run"] == a["origin"],
            "adopt from original run only")
    require(g["phase"] == "accepted" and oef.oid(a["commit"]) == g["candidate"],
            "missing acceptance")
    ev = g["evidence"]
    require(type(ev) is dict and ev["commit"] == a["commit"] and
            ev["baseline"] == oef.oid(g["base"]) and
            ev["contract"] == digest(encode(g["task"])) and
            a["proposal"]["evidence"] == digest(encode(ev)), "lesson evidence")
    tail = [{k:v for k,v in event.items() if k != "actor"} for event in old["events"][-2:]
            if type(event) is dict]
    require(tail == [
        dict(action="learn", body=a["proposal"], next="curate"),
        dict(action="retain", body=dict(reason=a["decision"]), next="closed")
    ] and g["history"][-1]["action"] == "accept", "retention history")
    return a


def packet(s):
    role = s["stage"]
    g = s["gate"]
    binding = dict(run=s["run"], revision=len(s["events"]), role=role,
                   snapshot=digest(encode(s)))
    p = dict(binding=binding, strategy=s["mission"], task=g["task"], baseline=g["base"],
             candidate=g.get("candidate"), evidence=g["evidence"], attempts_used=g["used"],
             independence=s["independence"], context=s["events"], advice=s["advice"])
    if s.get("format") == 3:
        p["context"] = projection(s, role)
        p["declared_role"] = s["mission"]["roles"].get(role)
        p["strategy"] = {k: s["mission"][k] for k in ("objective", "exclude", "stop", "risk")}
        if role == "research":
            p["strategy"]["research"] = s["mission"]["research"]
        if role == "review":
            p.pop("evidence")
            p.pop("advice")
        p["identity_basis"] = "assignment only, no identity authentication"
        if role=="learn":
            p["operator"]=["close"]
    if role in FIELDS:
        p["reply"] = dict(binding=binding, body={k: "<" + "|".join(CHOICES.get(k, [k])) + ">"
                                               for k in FIELDS[role].split()})
        if role == "learn":
            p["reply"]["body"]["evidence"] = digest(encode(g["evidence"]))
    elif role not in DONE:
        p["operator"] = list(OPS.get(role, ("check",)))
    return p


def projection(s, role):
    # The reviewer gets criteria and the diff identifiers, not worker advocacy.
    needed = {"review": ("supervise",), "implement": ("supervise", "use", "retry", "review"),
              "learn": ("review", "accept"), "research": ("supervise",)}
    latest = {e["action"]: e for e in s["events"]}
    return [latest[k] for k in needed.get(role, ()) if k in latest]


def changed(s, action, body, stage):
    if s.get("format") == 3:
        for record in s["gate"]["history"]:
            if record.get("evidence"):
                record["evidence_ref"] = digest(encode(record.pop("evidence")))
    s["events"].append(dict(action=action, body=body, next=stage))
    s["stage"] = stage


def begin(repo, s):
    oef.transition(repo, s["gate"], "start")
    return "implement"


def reply(repo, s, msg, artifact=None):
    """Call only inside a transaction. Binding is freshness, not authentication."""
    role = s["stage"]
    require(role in FIELDS, "operator only")
    exact(msg, ("binding", "body"))
    require(encode(msg["binding"]) == encode(packet(s)["binding"]), "stale packet")
    b = msg["body"]
    exact(b, FIELDS[role].split())
    for k, v in b.items():
        prose(v)
        if k in CHOICES:
            require(v in CHOICES[k], "choice")
    g = s["gate"]
    require(oef.base(repo) == g["base"] or role == "learn", "stale base")
    if role == "supervise":
        nxt = "research" if s["mission"]["research"] else begin(repo, s)
    elif role == "research":
        require(artifact and len(artifact) <= 1048576 and
                b["artifact"] == digest(artifact), "research artifact")
        nxt = "transfer"
    elif role == "implement":
        oef.transition(repo, g, "submit", b["commit"])
        nxt = "verify"
    elif role == "review":
        if b["verdict"] == "pass":
            oef.transition(repo, g, "review", s["mission"]["roles"][role]["session"])
            nxt = "decide"
        else:
            nxt = "escalated"
    else:
        require(b["evidence"] == digest(encode(g["evidence"])), "lesson evidence")
        nxt = "curate"
    changed(s, role, b, nxt)


def decide(repo, s, action, reason, root, *, trust=None, key=None):
    role, g = s["stage"], s["gate"]
    prose(reason)
    require(role not in DONE, "terminal")
    if (role == "transfer" and action == "use") or (
            role == "decide" and action == "accept"
            and any(e["action"] == "use" for e in s["events"])):
        artifact = next(e["body"]["artifact"] for e in s["events"] if e["action"] == "research")
        with (root / artifact).open("rb") as stream:
            require(digest(stream.read(1048577)) == artifact, "research evidence changed")
    if role == "learn" and action == "close":
        nxt = "closed"
    elif action == "cancel":
        require(g["phase"] != "accepted", "already accepted")
        oef.transition(repo, g, "cancel")
        nxt = "cancelled"
    elif role == "verify" and action == "check":
        oef.transition(repo, g, "check", control=root)
        nxt = {"blocked": "blocked", "rejected": "retry", "verified": "review"}[g["phase"]]
    elif role == "retry" and action == "retry":
        nxt = begin(repo, s)
    else:
        require(action in OPS.get(role, ()), "authority")
        if role == "transfer":
            outcome = s["events"][-1]["body"]["outcome"]
            if action == "use":
                require(outcome == "supported", "unsupported transfer")
            elif g["task"]["proposal"]:
                oef.transition(repo, g, "cancel")
                changed(s, action, dict(reason=reason), "cancelled")
                return
            nxt = begin(repo, s)
        elif action == "retry":
            oef.transition(repo, g, "reject", "operator")
            nxt = "blocked" if g["phase"] == "blocked" else begin(repo, s)
        elif action == "accept":
            if g["task"]["proposal"]:
                oef.transition(repo, g, "promote")
            oef.transition(repo, g, "accept", control=root)
            if g["task"]["version"] == 3:
                delivery.attest(root, s, trust, key)
            nxt = "learn"
        else:
            if action == "retain":
                s["advice"] = dict(origin=s["run"], commit=g["candidate"],
                                   proposal=s["events"][-1]["body"], decision=reason)
            nxt = "closed"
    body = dict(reason=reason)
    if action == "check":
        body.update(result=g["phase"], failure=g["history"][-1]["reason"],
                    evidence=g["evidence"])
    changed(s, action, body, nxt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path)
    sub = parser.add_subparsers(dest="op", required=True)
    new = sub.add_parser("init")
    for arg in ("repo", "mission", "task"):
        new.add_argument(arg, type=Path)
    new.add_argument("--adopt", type=Path, help="prior trusted control directory")
    quick = sub.add_parser("quick")
    quick.add_argument("repo", type=Path)
    quick.add_argument("kind", choices=list(delivery.reports.GOALS))
    quick.add_argument("outbox", type=Path)
    quick.add_argument("--signer", type=Path)
    quick.add_argument("--review", action="store_true")
    sub.add_parser("next")
    sub.add_parser("handoff").add_argument("outbox", type=Path)
    collect = sub.add_parser("collect")
    collect.add_argument("folder", type=Path)
    collect.add_argument("--actor", nargs=2, metavar=("SESSION","MODEL"))
    approve = sub.add_parser("approve")
    approve.add_argument("candidate")
    approve.add_argument("--key", type=Path)
    approve.add_argument("--trust", type=Path)
    integrate = sub.add_parser("integrate")
    integrate.add_argument("candidate")
    auth = integrate.add_mutually_exclusive_group(required=True)
    auth.add_argument("--trust", type=Path)
    auth.add_argument("--unsigned-local", action="store_true")
    sub.add_parser("packet")
    sub.add_parser("status")
    r = sub.add_parser("receive")
    r.add_argument("file", type=Path)
    r.add_argument("--actor", nargs=2, metavar=("SESSION","MODEL"))
    r.add_argument("--artifact", type=Path)
    d = sub.add_parser("operator")
    d.add_argument("revision", type=int)
    d.add_argument("action")
    d.add_argument("reason")
    a = parser.parse_args()
    root = a.control.resolve()
    path = root / "flow.json"
    if a.op in ("init","quick"):
        repo = a.repo.resolve()
        require(root != repo and root not in repo.parents and repo not in root.parents,
                "external state")
        if a.op == "quick":
            require(not a.outbox.exists(), "use a new delivery directory")
            s = delivery.init(repo,a.kind,a.signer,a.review)
        else:
            s = init(repo, read(a.mission), read(a.task))
            require(s["gate"]["task"]["version"] == 2, "use quick")
        s["format"] = 3
        if getattr(a,"adopt",None):
            s["advice"] = adopt(a.adopt)
        oef.checked_bytes(s)
        oef.checked_bytes(str(repo))
        root.mkdir(mode=0o700)
        save(root / "project", str(repo))
        save(path, s)
        if a.op == "quick":
            delivery.materialize(repo,s,a.outbox)
    else:
        with (root / "lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            s = read(path)
            repo = read(root / "project")
            if getattr(a,"actor",None):
                require(s.get("format")==3 and s["stage"] in FIELDS,"actor stage")
                session,model = map(name,a.actor)
                who = s["mission"]["roles"][s["stage"]]
                require(who["session"]==session and who["model"] in (model,"unknown"),
                        "actor differs from assignment")
                s_actor = dict(session=session,model=model,basis="operator-recorded")
            if a.op in ("handoff","collect","approve","integrate"):
                g = s["gate"]
                require(g["task"]["version"] == 3, "v3 quick task required")
                if a.op == "handoff":
                    delivery.materialize(repo,s,a.outbox)
                if a.op == "collect":
                    delivery.collect(repo,s,a.folder)
                    if a.actor:
                        s["events"][-1]["actor"] = s_actor
                    decide(repo,s,"check","Automatic intake verification.",root)
                if a.op == "approve":
                    require(g.get("candidate") == oef.oid(a.candidate), "expected exact candidate")
                    if g["task"]["review"] == "self" and s["stage"] == "review":
                        oef.transition(repo,g,"review",g["task"]["owner"])
                        changed(s,"waive",dict(reason="Operator accepts without separate review."),"decide")
                    require(s["stage"] == "decide", "review or check required")
                    require(delivery.verify(repo,g,root) == g["evidence"],"changed evidence")
                    decide(repo,s,"accept","Operator accepted named snapshot.",root,trust=a.trust,key=a.key)
                    decide(repo,s,"close","No lesson requested.",root)
                if a.op == "integrate":
                    delivery.integrate(repo,s,root,a.candidate,trust=a.trust,unsigned_local=a.unsigned_local)
                    print("Integrated",a.candidate)
                    return 0
            elif a.op == "receive":
                data = None
                if a.artifact:
                    require(s["stage"] == "research", "unexpected artifact")
                    with a.artifact.open("rb") as stream:
                        data = stream.read(1048577)
                reply(repo, s, read(a.file), data)
                if a.actor:
                    s["events"][-1]["actor"] = s_actor
                if data:
                    with (root / digest(data)).open("wb") as stream:
                        stream.write(data)
            elif a.op == "operator":
                require(a.revision == len(s["events"]), "revision")
                decide(repo, s, a.action, a.reason, root)
            if a.op in ("receive", "operator", "collect", "approve"):
                require(len(encode(s)) <= 65536, "state size")
                save(path, s)
    if a.op in ("quick","handoff","collect","approve","next"):
        g = s["gate"]
        stage = s["stage"]
        hint = {"implement":"collect FOLDER", "decide":"approve ID", "retry":"operator REV retry REASON",
                "review":"approve ID or handoff FOLDER" if g["task"]["review"]=="self" else "handoff FOLDER",
                "learn":"operator REV close REASON or packet", "closed":"closed",
                "blocked":"issue a new task", "cancelled":"stopped"}.get(stage,"packet")
        if stage == "closed" and g["task"]["version"] == 3:
            hint = "integrate ID (--trust PUBKEY or --unsigned-local)"
        if g["task"]["version"]==3 and stage=="closed" and oef.base(repo)==g["candidate"]:
            hint="already at main"
        print(g["task"]["id"],stage,"rev",len(s["events"]),"attempt",g["used"],
              "of",g["task"]["attempts"],"candidate",g.get("candidate"),"next",hint)
        if stage in ("blocked","retry"):
            print("reason",g["history"][-1]["reason"])
    else:
        print(json.dumps(s if a.op == "status" else packet(s), indent=2))
    if a.op in ("operator", "receive", "collect") and s["stage"] in ("retry", "blocked", "escalated"):
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.SubprocessError:
        print("Git, verifier or signature failed. Inspect next, signer and current main before retry.", file=sys.stderr)
        sys.exit(2)
    except FileNotFoundError as e:
        print("Missing input:", Path(e.filename).name if e.filename else "file", file=sys.stderr)
        sys.exit(2)
    except (ValueError, KeyError, IndexError, TypeError, RecursionError, OSError) as e:
        print("refused:", str(e) if type(e) is ValueError else "invalid input or operation", file=sys.stderr)
        sys.exit(2)
