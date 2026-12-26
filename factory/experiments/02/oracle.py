"""Finite Boolean expression interpreter. No eval, imports or candidate calls."""
import ast
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent


def queue(dirty, manual, busy, cached, expired, frozen, local):
    if not dirty and not manual:
        return False
    if busy and not (local and manual and not cached):
        return False
    if frozen and not (manual and local):
        return False
    if cached and not expired and not manual:
        return dirty and local
    return True


def merge(pinned, archived, edited, remote, conflict, synced, stale, locked):
    if locked:
        if pinned and not conflict:
            return True
        if not (edited and conflict and not remote):
            return False
    if pinned:
        return True
    if archived and not (edited and remote and conflict):
        return False
    if remote and conflict:
        return True
    return edited and (stale or not synced)


def expr(node, env):
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not expr(node.operand, env)
    if isinstance(node, ast.BoolOp):
        values = [expr(v, env) for v in node.values]
        return (all if isinstance(node.op, ast.And) else any)(values)
    raise ValueError("outside grammar")


def score(task, data):
    fn = {"queue": queue, "merge": merge}[task]
    names = fn.__code__.co_varnames[:fn.__code__.co_argcount]
    signature = (HERE / "tasks" / (task + ".txt")).read_text().splitlines()[1]
    result = dict(total=2**len(names), errors=None, interface=False, wrong=[])
    try:
        if len(data) > 4096 or b"#" in data:
            return result
        source = data.decode("ascii")
        if source.splitlines()[0] != signature:
            return result
        tree = ast.parse(source)
        function, = tree.body
        ret, = function.body
        if not isinstance(ret, ast.Return):
            return result
        wrong = []
        for i, bits in enumerate(product((False, True), repeat=len(names))):
            if expr(ret.value, dict(zip(names, bits))) != fn(*bits):
                wrong.append(i)
        result.update(interface=True, errors=len(wrong), wrong=wrong)
    except (ValueError, KeyError, AttributeError, IndexError, SyntaxError, RecursionError):
        pass
    return result
