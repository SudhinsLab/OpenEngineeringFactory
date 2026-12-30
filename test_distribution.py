# OpenEngineeringFactory (OEF) · Clarify
# Exercise the standalone Clarify decision model and command line interface.
"""Standalone controls. Run with python3 -Es -m unittest test_distribution."""
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import clarify as c

ROOT = Path(__file__).resolve().parent
SAMPLES = ROOT / "starter/clarify"


def sample(case):
    return c.read(SAMPLES / (case + ".json"))


def relation(options):
    return dict(answers={}, allow={}, tables=dict(pair=list(options)))


def spec(p, q):
    return dict(task="pairs", questions={}, policies=dict(p=p, q=q))


class Exhaustive(unittest.TestCase):
    def test_pairs(self):
        points = [dict(x=i, y=j) for i, j in itertools.product(range(2), repeat=2)]
        choices = [item for k in range(1, 5) for item in itertools.combinations(points, k)]
        count = 0
        for p, q in itertools.product(choices, repeat=2):
            contract = spec(relation(p), relation(q))
            legal = [t for t in points if t in p and t in q]
            for a, b in itertools.product(points, repeat=2):
                inputs = dict(a=a, b=b)
                report = c.analyze(contract, points[0], inputs)
                actual = report["common_output"]
                for name, options in (("p", p), ("q", q)):
                    for key, value in inputs.items():
                        delta = report["matrix"][name][key]
                        self.assertEqual(value in options, not (delta["lost"] or delta["remaining"]))
                if legal:
                    best = min((int(t["x"] != v["x"]) + int(t["y"] != v["y"]), k)
                               for t in legal for k, v in inputs.items())
                    self.assertEqual((actual["replacements"], actual["candidate"]), best)
                    merged = dict(inputs[actual["candidate"]], **actual["target"])
                    self.assertIn(merged, legal)
                    self.assertEqual(len(actual["target"]), best[0])
                else:
                    self.assertEqual(actual, {"incompatible": ["@pair"]})
                count += 1
        self.assertEqual(count, 3600)

    def test_four_interpretations(self):
        # Independent depth-limited tree existence test. A rework leaf
        # requires all rows to have no viable option.
        rows = tuple(range(4))
        layouts = [("0011", "0101"), ("0011",), ("0001", "0010", "0100"), ()]
        count = 0
        for layout in layouts:
            columns = {str(i): {r: v[r] == "1" for r in rows} for i, v in enumerate(layout)}
            for masks in itertools.product(range(4), repeat=4):
                def possible(group, budget):
                    if all(masks[r] == 0 for r in group):
                        return True
                    if any(all(masks[r] & bit for r in group) for bit in (1, 2)):
                        return True
                    if not budget:
                        return False
                    return any(all(possible([r for r in group if col[r] == b], budget-1)
                                   for b in "01") for col in layout)
                expected = next((i for i in range(4) if possible(rows, i)), None)
                actions = {r: {k for k in (1, 2) if masks[r] & k} for r in rows}
                actual = c.plan(rows, actions, columns)
                self.assertEqual(actual["depth"], expected)
                if expected is None:
                    witness = actual["indistinguishable"]
                    self.assertFalse(possible(witness, 0))
                    self.assertTrue(all(len({col[r] for r in witness}) == 1 for col in layout))
                if expected != 0:
                    conflict = actual["conflict"]
                    self.assertFalse(possible(conflict, 0))
                    self.assertTrue(all(possible(g, 0) for g in
                                        itertools.combinations(rows, len(conflict)-1)))
                count += 1
        self.assertEqual(count, 1024)


class Contracts(unittest.TestCase):
    def setUp(self):
        self.spec = sample("image/contract")
        self.base = sample("image/base")
        self.data = {k: sample("image/"+k) for k in ("web","print")}

    def evaluate(self, answers=None):
        return c.analyze(self.spec, self.base, self.data, answers)

    def test_coupling_and_projection(self):
        report = self.evaluate()
        self.assertEqual(report["next_step"], "inspect-draft")
        self.assertEqual(report["common_output"]["target"], {"alpha": True})
        self.assertEqual(c.worker_hint(report), dict(format="oef-fields-2", candidate="print", reconsider=["alpha"]))
        self.data["shared"] = dict(self.data["print"], alpha=True)
        self.assertEqual(self.evaluate()["decision"]["candidates"], ["shared"])
        self.data["shared"]["alpha"] = 1
        self.assertEqual(self.evaluate()["decision"]["candidates"], [])

    def test_omitted_dependency(self):
        # The same independent width, format and alpha checks would miss a defect.
        for rule in self.spec["policies"].values():
            tuples = rule.pop("tables")["encoding"]
            for key in ("format", "alpha"):
                rule["allow"][key] = [row[key] for row in tuples]
        self.assertEqual(self.evaluate()["decision"]["candidates"], ["print"])

    def test_invalid_layout(self):
        rule = self.spec["policies"]["browser"]
        table = rule["tables"]["encoding"]
        for rows in ([], table * 2, [table[0], {"alpha": True}], [dict(alpha=True)]):
            rule["tables"]["encoding"] = rows
            with self.assertRaises(ValueError):
                self.evaluate()
        rule["tables"] = {"other": table}
        with self.assertRaises(ValueError):
            self.evaluate()
        rule["tables"] = {"encoding": table}
        rule["allow"]["alpha"] = [True]
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_answers_and_retry(self):
        answer = dict(scope=self.evaluate()["scope"], answers=dict(archive=True))
        self.assertEqual(self.evaluate(answer)["decision"]["candidates"], ["print"])
        self.data["print"]["width"] = 1
        self.assertEqual(self.evaluate(answer)["decision"]["status"], "rework")
        self.base["width"] = 1200
        with self.assertRaises(ValueError):
            self.evaluate(answer)
        self.base["width"] = 640
        self.spec["questions"]["archive"] = "New meaning?"
        with self.assertRaises(ValueError):
            self.evaluate(answer)

    def test_cli(self):
        d = SAMPLES/"report.json"
        with tempfile.TemporaryDirectory() as tmp:
            report, answer, changed = [Path(tmp)/v for v in ("report", "answer", "changed")]
            def run(*options, ok=True):
                proc = subprocess.run([sys.executable, "-Es", ROOT/"clarify.py", d,
                                       SAMPLES/"base.json", "even="+str(SAMPLES/"even.json"),
                                       "up="+str(SAMPLES/"up.json"), *options],
                                      cwd=tmp, capture_output=True)
                self.assertEqual(proc.returncode == 0, ok, proc.stderr)
                return proc.stdout
            report.write_bytes(run())
            run("--verify", report)
            run("--draft", ok=False)
            run("--respond", "yes", ok=False)
            answer.write_bytes(run("--verify", report, "--respond", "yes"))
            changed.write_bytes(run("--answers", answer, "--draft"))
            self.assertEqual(c.read(changed), sample("up"))
            run("--answers", answer, "--verify", report, ok=False)
            tampered = c.read(report)
            tampered["decision"]["depth"] = True
            report.write_text(c.encode(tampered))
            run("--verify", report, "--respond", "yes", ok=False)
            for raw in ('{"a":1,"a":2}', '2.1', 'NaN', '9'*65, ' '*65537):
                changed.write_text(raw)
                with self.assertRaises(ValueError):
                    c.read(changed)

    def test_rollback(self):
        # The only legal target restores the starting point.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"policy"
            path.write_text(c.encode(dict(task="undo", questions={}, policies=dict(
                p=dict(answers={}, allow={k:[v] for k,v in self.base.items()})))))
            proc = subprocess.run([sys.executable, "-Es", ROOT/"clarify.py", path,
                                   SAMPLES/"image/base.json", "a="+str(SAMPLES/"image/web.json"),
                                   "--draft"], capture_output=True)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout, b"")
            self.assertIn(b"unchanged baseline", proc.stderr)


class ProtocolThree(unittest.TestCase):
    def setUp(self):
        self.spec = sample("image/contract")
        self.base = sample("image/base")
        self.data = {k:sample("image/"+k) for k in ("web","print")}

    def call(self, **kw):
        import json
        def raw(x):
            return json.dumps(x).encode()
        return json.loads(c.evaluate(raw(self.spec), raw(self.base),
                          {k:raw(v) for k,v in self.data.items()},
                          **{k:raw(v) for k,v in kw.items()}))

    def test_scope_and_ordered_values(self):
        prior = self.call()
        answer = dict(scope=prior["scope"], answers=dict(archive=True))
        before = self.call(answers=answer)
        policy = self.spec["policies"]["browser"]
        policy["allow"]["width"] = [1200, 800, 800]
        policy["tables"]["encoding"].reverse()
        self.assertEqual(self.call(answers=answer), before)
        policy["allow"]["width"].append([1, 2])
        with self.assertRaises(ValueError):
            self.call(answers=answer)
        other = self.call()
        policy["allow"]["width"][-1].reverse()
        self.assertNotEqual(other["scope"], self.call()["scope"])
        with self.assertRaises(ValueError):
            self.call(answers=dict(scope=c.digest(["oef-clarify-2", self.spec, self.base]), answers={}))

    def test_library_wire_boundary(self):
        for bad in (b'{"x":1,"x":1}', b'1.2', b'NaN', b' '*65537, b'null', b'\xff', {}):
            with self.assertRaises(ValueError):
                c.evaluate(bad, b'{}', {"a":b'{}'})
        for key in ("record","answers"):
            with self.assertRaises(ValueError):
                self.call(**{key:None})

    def test_observation_binding_and_limits(self):
        def item(data):
            return dict(artifact="a"*64, observation=c.digest(data))
        record = dict(task=self.spec["task"], evaluator="lab", version="1",
                      environment="linux", base=item(self.base),
                      candidates={k:item(v) for k,v in self.data.items()})
        prior = self.call(record=record)
        answer = dict(scope=prior["scope"], answers=dict(archive=True))
        with self.assertRaises(ValueError):
            self.call(answers=answer)
        for key in ("version","environment","evaluator"):
            with self.assertRaises(ValueError):
                self.call(record={**record,key:"changed"}, answers=answer)
        record["candidates"]["web"]["artifact"] = "b"*64
        retry = self.call(record=record, answers=answer)
        self.assertNotEqual(retry["record_sha256"], prior["record_sha256"])
        self.data["web"]["width"] = 1200
        with self.assertRaises(ValueError):
            self.call(record=record)
        # Replacing both evidence and record is undetectable without external trust.
        record["candidates"]["web"] = item(self.data["web"])
        self.assertEqual(self.call(record=record)["scope"], prior["scope"])

    def test_explicit_hint_replay(self):
        d = SAMPLES/"image"
        with tempfile.TemporaryDirectory() as root:
            prior = Path(root)/"report"
            command = [sys.executable, "-Es", ROOT/"clarify.py", d/"contract.json",
                       d/"base.json", "web="+str(d/"web.json"), "print="+str(d/"print.json")]
            prior.write_bytes(subprocess.check_output(command))
            self.assertEqual(c.read(prior), self.call())
            self.assertNotEqual(subprocess.run(command+["--hint"], capture_output=True).returncode, 0)
            out = subprocess.check_output(command+["--verify", prior, "--hint"])
            self.assertEqual(out.strip(), b'{"candidate":"print","format":"oef-fields-2","reconsider":["alpha"]}')
            prior.write_bytes(b'{}')
            self.assertNotEqual(subprocess.run(command+["--verify", prior, "--hint"],
                                               capture_output=True).returncode, 0)

    def test_hint_inference(self):
        policies = {k:dict(answers=dict(q=(k=="x")),allow={k:[1],other:[0]})
                    for k, other in (("x","y"),("y","x"))}
        contract = dict(task="private", questions=dict(q="X?"), policies=policies)
        def run(answer=None):
            return c.analyze(contract, dict(x=2,y=2), dict(a=dict(x=0,y=0)), answer)
        for choice, field in ((True,"x"),(False,"y")):
            hint = c.worker_hint(run(dict(scope=run()["scope"], answers=dict(q=choice))))
            self.assertEqual(hint["reconsider"], [field])
            self.assertNotIn("answers", hint)

    def test_one_change_is_not_a_risk_score(self):
        contract = dict(task="limits", questions={}, policies=dict(
            p=dict(answers={}, allow=dict(limit=[10],label=["ok"],unit=["m"]))))
        report = c.analyze(contract, dict(limit=5,label="-",unit="-"), dict(
            a=dict(limit=10,label="-",unit="-"), b=dict(limit=5,label="ok",unit="m")))
        self.assertEqual(report["common_output"]["target"], {"limit":10})
        self.assertEqual(report["next_step"], "inspect-draft")

    def test_csv_measurement(self):
        # Trusted evaluator reads inert bytes. Never execute submitted code.
        import csv
        import hashlib
        import json
        import platform

        def measure(raw):
            rows = list(csv.reader(raw.decode("utf8").splitlines(), strict=True))
            self.assertEqual(rows[0], ["customer", "amount"])
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(rows[1]), 2)
            values = dict(zip(rows[0], rows[1]))
            encoded = json.dumps(values, sort_keys=True, separators=(",", ":")).encode()
            return encoded, dict(artifact=hashlib.sha256(raw).hexdigest(),
                                 observation=hashlib.sha256(encoded).hexdigest())

        source = b"customer,amount\n7,2\n"
        baseline, base_item = measure(source)
        first, item = measure(b"customer,amount\n007,2.00\n")
        alternate, other = measure(b'customer,amount\n"007","2.00"\n')
        self.assertEqual(first, alternate)
        self.assertNotEqual(item["artifact"], other["artifact"])
        record = dict(task="csv", evaluator="csv-reader", version="1",
                      environment=platform.python_version(), base=base_item,
                      candidates=dict(export=item))
        contract = dict(task="csv", questions={}, policies=dict(
            p=dict(answers={}, allow=dict(customer=["007"], amount=["2.00"]))))
        def evaluate(blob):
            return json.loads(c.evaluate(json.dumps(contract).encode(), baseline,
                              {"export":blob}, record=json.dumps(record).encode()))
        report = evaluate(first)
        self.assertEqual(report["decision"]["candidates"], ["export"])
        self.assertEqual(report["matrix"]["p"]["export"]["fixed"], ["amount","customer"])
        with self.assertRaises(ValueError):
            evaluate(baseline)
        record["candidates"]["export"] = other
        changed = evaluate(alternate)
        self.assertEqual(report["scope"], changed["scope"])
        self.assertNotEqual(report["record_sha256"], changed["record_sha256"])
