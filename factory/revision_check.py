"""E03 protected check with an intentionally tiny expression interpreter."""
import ast
import itertools
import oef


def value(n, env):
    if isinstance(n, ast.Name):
        return env[n.id]
    if isinstance(n, ast.Constant) and n.value in (None, ""):
        return n.value
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
        return not value(n.operand, env)
    if isinstance(n, ast.Compare) and len(n.ops) == 1 and isinstance(n.ops[0], (ast.Eq, ast.NotEq)):
        same = value(n.left, env) == value(n.comparators[0], env)
        return same if isinstance(n.ops[0], ast.Eq) else not same
    if isinstance(n, ast.BoolOp):
        items = [value(v, env) for v in n.values]
        result = items[0]
        for other in items[1:]:
            result = (result and other) if isinstance(n.op, ast.And) else (result or other)
        return result
    raise ValueError("grammar")


def report(data):
    oef.require(len(data) <= 4096 and data.startswith(b"def matches(a, b):\n")
                and b"#" not in data, "source")
    fn, = ast.parse(data.decode("ascii")).body
    ret, = fn.body
    oef.require(isinstance(ret, ast.Return), "return")
    inputs = [None, "", " ", "v", "V", "v ", "0", "é"]
    failures = []
    for i, (a, b) in enumerate(itertools.product(inputs, repeat=2)):
        expected = a == b and a not in (None, "")
        if value(ret.value, dict(a=a, b=b)) is not expected:
            failures.append(i)
    return dict(cases=len(inputs)**2, failures=failures)
