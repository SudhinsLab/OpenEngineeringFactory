# OpenEngineeringFactory (OEF) · Clarify
# Compare proposed JSON outputs against the policies supplied by the operator.
"""Read-only decision support for finite sets of JSON observations."""
import argparse
from functools import lru_cache
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import sys

LIMIT = 65536
FORMAT = "oef-clarify-3"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(encode(value).encode("ascii")).hexdigest()


def unique(items):
    result = dict(items)
    require(len(items) == len(result), "duplicate key")
    return result


def invalid(_):
    raise ValueError("use integers, strings, booleans or null")


def read(path, limit=LIMIT):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "regular file required")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    return parse(raw, limit)


def parse(raw, limit=LIMIT):
    require(type(raw) is bytes and len(raw) <= limit, "bounded bytes required")
    return json.loads(raw.decode("utf8"), object_pairs_hook=unique,
                      parse_int=lambda s: int(s) if len(s) <= 64 else invalid(s),
                      parse_float=invalid, parse_constant=invalid)


def names(mapping, low, high):
    require(type(mapping) is dict and low <= len(mapping) <= high and
            all(re.fullmatch(r"[a-zA-Z0-9_.-]{1,64}", key) for key in mapping),
            "invalid names or count")
    return tuple(sorted(mapping))


def exact(mapping, keys):
    require(type(mapping) is dict and set(mapping) == set(keys), "wrong fields")


def atom(value):
    token = encode(value)
    require(len(token) <= 512, "bounded JSON value required")
    return token


def conflict(rows, options):
    """Minimum cardinality empty intersection, lexical tie break."""
    for size in range(2, len(rows) + 1):
        for group in combinations(rows, size):
            if not set.intersection(*(options[r] for r in group)):
                return list(group)
    return []


def plan(rows, actions, columns):
    """Empty candidate sets share a distinct rework action."""
    options = {r: actions[r] or {None} for r in rows}

    @lru_cache(None)
    def solve(group):
        common = set.intersection(*(options[r] for r in group))
        if common:
            return 0, None, sorted(common)
        choices = []
        for key in sorted(columns):
            left = tuple(r for r in group if columns[key][r])
            if not left or len(left) == len(group):
                continue
            right = tuple(r for r in group if not columns[key][r])
            depths = [solve(part)[0] for part in (left, right)]
            if None not in depths:
                choices.append((1 + max(depths), key))
        if not choices:
            return None, None, []
        depth, question = min(choices)
        return depth, question, []

    depth, question, common = solve(rows)
    status = ("blocked" if depth is None else "ask" if depth else
              "rework" if common == [None] else "review")
    result = dict(status=status, depth=depth, question=question,
                  candidates=common if status == "review" else [],
                  conflict=[] if common else conflict(rows, options))
    if status == "blocked":
        groups = {}
        for r in rows:
            groups.setdefault(tuple(c[r] for c in columns.values()), []).append(r)
        result["indistinguishable"] = next(w for g in groups.values()
                                            if (w := conflict(g, options)))
    return result


def compile_rules(policy, fields):
    """Compile each independent check to ordered fields and allowed tuples."""
    allow = policy["allow"]
    tables = policy.get("tables", {})
    names(allow, 0, len(fields))
    names(tables, 0, len(fields) // 2)
    result = {}
    occupied = set(allow)
    for k, values in allow.items():
        require(type(values) is list and 1 <= len(values) <= 16, "allowed values")
        result[k] = ((k,), {(atom(v),) for v in values})
    for name, entries in tables.items():
        require(type(entries) is list and 1 <= len(entries) <= 64, "table size")
        keys = names(entries[0], 2, 16)
        require(occupied.isdisjoint(keys), "overlapping fields")
        occupied.update(keys)
        tuples = set()
        for entry in entries:
            exact(entry, keys)
            tuples.add(tuple(atom(entry[k]) for k in keys))
        require(len(tuples) == len(entries), "duplicate table row")
        result["@" + name] = (keys, tuples)
    require(occupied == set(fields), "uncovered or unexpected field")
    return result


def violations(rule, data):
    return {name for name, (keys, allowed) in rule.items()
            if tuple(atom(data[k]) for k in keys) not in allowed}


def shared_draft(rows, rules, candidates):
    """Each disjoint block can be optimized independently under Hamming loss."""
    blocks = {}
    impossible = []
    for name in sorted(rules[rows[0]]):
        keys = rules[rows[0]][name][0]
        shared = set.intersection(*(rules[r][name][1] for r in rows))
        if not shared:
            impossible.append(name)
        blocks[keys] = shared
    if impossible:
        return dict(incompatible=impossible)

    def changes(data):
        result = {}
        for keys, values in blocks.items():
            current = tuple(atom(data[k]) for k in keys)
            def cost(row):
                return sum(a != b for a, b in zip(row, current)), row
            chosen = min(values, key=cost)
            for k, old, new in zip(keys, current, chosen):
                if old != new:
                    result[k] = json.loads(new)
        return result

    edits = {c: changes(data) for c, data in candidates.items()}
    name = min(edits, key=lambda c: (len(edits[c]), c))
    draft = {**candidates[name], **edits[name]}
    require(all(not violations(rules[r], draft) for r in rows), "target mismatch")
    return dict(candidate=name, replacements=len(edits[name]), target=edits[name])


def check_record(record, task, base, candidates):
    """Match external measurements. Trust in their issuer is out of band."""
    if record is None:
        return None
    exact(record, ["task", "evaluator", "version", "environment", "base", "candidates"])
    require(record["task"] == task, "record task mismatch")
    for key in ("evaluator", "version", "environment"):
        require(type(record[key]) is str and re.fullmatch(r"[a-zA-Z0-9._-]{1,128}", record[key]),
                "record metadata")
    exact(record["candidates"], candidates)
    def check_item(item, data):
        exact(item, ["artifact", "observation"])
        require(type(item["artifact"]) is str and re.fullmatch("[0-9a-f]{64}", item["artifact"]),
                "artifact SHA-256 required")
        require(item["observation"] == digest(data), "observation differs from record")
    check_item(record["base"], base)
    for name in candidates:
        check_item(record["candidates"][name], candidates[name])
    return {k:v for k,v in record.items() if k != "candidates"}


def evaluate(contract, baseline, candidates, *, answers=None, record=None):
    """Public API. Accept UTF-8 JSON bytes and a name-to-bytes dict. Return JSON bytes."""
    try:
        require(type(candidates) is dict and all(type(k) is str for k in candidates), "names")
        names(candidates, 1, 12)
        result = analyze(parse(contract), parse(baseline),
                         {k: parse(v) for k, v in candidates.items()},
                         optional_object(answers, parse), optional_object(record, parse))
        return encode(result).encode("ascii")
    except (RecursionError, TypeError) as exc:
        raise ValueError("invalid input") from exc


def optional_object(value, loader):
    if value is None:
        return None
    data = loader(value)
    require(type(data) is dict, "object required")
    return data


def analyze(contract, base, candidates, answers=None, record=None):
    exact(contract, ["task", "questions", "policies"])
    require(type(contract["task"]) is str, "task")
    names({contract["task"]: 1}, 1, 1)
    fields = names(base, 1, 128)
    ids = names(candidates, 1, 12)
    questions = contract["questions"]
    qs = names(questions, 0, 12)
    require(all(type(s) is str and s.strip() and len(s) <= 256
                for s in questions.values()), "question text")
    policies = contract["policies"]
    rows = names(policies, 1, 12)
    for data in [base, *candidates.values()]:
        exact(data, fields)
        for v in data.values():
            atom(v)
    columns = {q: {} for q in qs}
    rules = {}
    layout = None
    for r in rows:
        item = policies[r]
        require(type(item) is dict, "policy")
        exact(item, ["answers", "allow", "tables"] if "tables" in item else ["answers", "allow"])
        exact(item["answers"], qs)
        for q, v in item["answers"].items():
            require(type(v) is bool, "boolean answer required")
            columns[q][r] = v
        rules[r] = compile_rules(item, fields)
        shape = {name: keys for name, (keys, _) in rules[r].items()}
        require(layout is None or layout == shape, "different policy layouts")
        layout = shape
    context = check_record(record, contract["task"], base, candidates)
    # Normalize only set-like membership. Arrays within values remain ordered.
    normalized = {r: {k: [keys, sorted(values)] for k, (keys, values) in blocks.items()}
                  for r, blocks in rules.items()}
    scope = digest([FORMAT, contract["task"], questions, columns, normalized, base, context])
    if answers is None:
        answers = dict(scope=scope, answers={})
    exact(answers, ["scope", "answers"])
    require(answers["scope"] == scope, "stale scope")
    for q in names(answers["answers"], 0, 12):
        v = answers["answers"][q]
        require(q in columns and type(v) is bool, "unknown question or answer")
        rows = tuple(r for r in rows if columns[q][r] == v)
    require(rows, "answers contradict policy set")
    matrix, actions = {}, {}
    for r in rows:
        before = violations(rules[r], base)
        matrix[r], actions[r] = {}, set()
        for c in ids:
            after = violations(rules[r], candidates[c])
            matrix[r][c] = dict(fixed=sorted(before-after), lost=sorted(after-before),
                                remaining=sorted(before & after))
            if not after:
                actions[r].add(c)
    decision = plan(rows, actions, columns)
    if decision["question"]:
        decision["prompt"] = questions[decision["question"]]
    target = shared_draft(rows, rules, candidates)
    if "candidate" in target:
        draft = {**candidates[target["candidate"]], **target["target"]}
        target["equals_baseline"] = encode(draft) == encode(base)
    next_step = decision["status"]
    if target.get("replacements") and not target["equals_baseline"]:
        next_step = "inspect-draft"
    return dict(next_step=next_step, format=FORMAT, task=contract["task"], scope=scope,
                record_sha256=digest(record) if record is not None else None,
                evidence={c: digest(candidates[c]) for c in ids},
                answers=answers["answers"], matrix=matrix, decision=decision,
                common_output=target)


def worker_hint(report):
    """Project only a draft identity and field names, never the owner's answers."""
    require(report["next_step"] == "inspect-draft", "no alternative draft")
    target = report["common_output"]
    name = target["candidate"]
    return dict(format="oef-fields-2", candidate=name, reconsider=sorted(target["target"]))


def summary(report):
    decision, target = report["decision"], report["common_output"]
    print("Task", report["task"], "| next:", report["next_step"])
    print("Considering submitted drafts only:", decision["status"])
    if decision["candidates"]:
        print("For review:", ", ".join(decision["candidates"]))
    if decision["conflict"]:
        print("Smallest conflict:", ", ".join(decision["conflict"]))
    if decision["question"]:
        print("Worst-case questions:", decision["depth"], "|", ascii(decision["prompt"]))
    if "indistinguishable" in decision:
        print("Cannot distinguish:", ", ".join(decision["indistinguishable"]))
    if "incompatible" in target:
        print("No common value for:", ", ".join(target["incompatible"]))
    elif target["replacements"]:
        print("Alternative draft from", target["candidate"], "| replace:", encode(target["target"]))
        if target["equals_baseline"]:
            print("Warning: this restores the baseline.")
    elif target["equals_baseline"]:
        print("Warning: the selected draft equals the baseline.")
    print("Modeled checks only. No approval granted.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--version", action="version", version="OEF Clarify 0.5.0-rc.1")
    parser.add_argument("contract")
    parser.add_argument("baseline")
    parser.add_argument("candidates", nargs="+", metavar="name=file")
    parser.add_argument("--answers")
    parser.add_argument("--record", help="operator-retained measurement record")
    parser.add_argument("--verify", help="compare a prior report with a fresh computation")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--respond", choices=["yes", "no"], help="answer the verified question")
    mode.add_argument("--hint", action="store_true", help="emit limited field names for rework")
    mode.add_argument("--summary", action="store_true", help="show a short local explanation")
    mode.add_argument("--draft", action="store_true", help="emit common JSON target only")
    args = parser.parse_args()
    require(len(args.candidates) <= 12, "too many candidates")
    require(all("=" in x for x in args.candidates), "expected name=file")
    paths = unique([x.split("=", 1) for x in args.candidates])
    names(paths, 1, 12)
    require(args.verify != "" and args.answers != "", "empty input path")
    answers = optional_object(args.answers, read)
    candidates = {k: read(v) for k, v in paths.items()}
    result = analyze(read(args.contract), read(args.baseline), candidates, answers,
                     optional_object(args.record, read))
    require(not (args.respond or args.hint) or args.verify, "verify prior report first")
    if args.verify:
        require(encode(read(args.verify, 2 * 1024 * 1024)) == encode(result), "report differs")
    if args.respond:
        q = result["decision"]["question"]
        require(q, "no pending question")
        print(encode(dict(scope=result["scope"],
                          answers={**result["answers"], q: args.respond == "yes"})))
    elif args.hint:
        print(encode(worker_hint(result)))
    elif args.summary:
        summary(result)
    elif args.draft:
        target = result["common_output"]
        require("candidate" in target, "no common output")
        require(not target["equals_baseline"], "refusing to emit an unchanged baseline")
        draft = encode({**candidates[target["candidate"]], **target["target"]})
        require(len(draft) < LIMIT, "oversize draft")
        print(draft)
    elif args.verify:
        print("Reproduced. No approval granted.")
    else:
        print(encode(result))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RecursionError, TypeError) as exc:
        sys.exit("Invalid input: " + ascii(str(exc))[:256])
