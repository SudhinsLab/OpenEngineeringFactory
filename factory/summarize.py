import csv
import statistics
import sys

def rows(path):
    with open(path) as f:
        data = list(csv.DictReader(f))
    assert len(data) == 120
    return data

data = rows(sys.argv[1])
for arm in "ABCD":
    group = [r for r in data if r["arm"] == arm]
    print(arm, *[sum(int(r[k]) for r in group) for k in ("accepted", "violation", "regression")],
          round(statistics.median(float(r["ms"]) for r in group), 3),
          [r["case"] for r in group if r["rep"] == "0" and r["accepted"] == "1"])
if len(sys.argv) > 2:
    def stable(rs):
        return [{k: v for k, v in r.items() if k != "ms"} for r in rs]
    if stable(data) != stable(rows(sys.argv[2])):
        sys.exit("non-timing fields differ")
