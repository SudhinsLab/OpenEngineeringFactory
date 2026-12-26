"""Operator-owned checks for a narrow SQL reporting contract."""
import json
import sqlite3
import sys
from collections import defaultdict

SCHEMA = "sales(id INTEGER, customer TEXT, region TEXT, day INTEGER, cents INTEGER, status TEXT)"
GOALS = {
    "smoke": "Per customer count all rows."
}
BASE = {
    "smoke": "SELECT customer, count(*) FROM sales WHERE status='paid' GROUP BY customer"
}
CASES = [
    [],
    [[1,"ada","north",1,100,"paid"]],
    [[1,"ada","north",1,100,"paid"], [2,"ada","south",2,40,"refunded"],
     [3,"ben","north",3,75,"pending"]],
    [[4,"cleo","south",5,0,"refunded"], [2,"cleo","north",5,10,"paid"],
     [9,"dan","south",8,60,"pending"], [7,"cleo","north",1,10,"paid"]]
]


def oracle(kind, rows):
    """Expected rows, computed in Python and independently of the submitted SQL."""
    if kind != "smoke":
        raise ValueError("unknown report")
    counts = defaultdict(int)
    for _, customer, *_ in rows:
        counts[customer] += 1
    return [[k, v] for k, v in sorted(counts.items())]


def authorize(action, a, b, db, trigger):
    if (action == sqlite3.SQLITE_SELECT or
        (action == sqlite3.SQLITE_READ and a == "sales" and db == "main") or
        (action == sqlite3.SQLITE_FUNCTION and b in ("min","max","count","sum","coalesce"))):
        return sqlite3.SQLITE_OK
    return sqlite3.SQLITE_DENY


def query(source, rows):
    con = sqlite3.connect(":memory:", cached_statements=0)
    try:
        con.execute("PRAGMA temp_store=MEMORY")
        con.execute("PRAGMA trusted_schema=OFF")
        con.execute("CREATE TABLE " + SCHEMA)
        con.executemany("INSERT INTO sales VALUES (?,?,?,?,?,?)", rows)
        con.execute("PRAGMA query_only=ON")
        con.set_authorizer(authorize)
        con.set_progress_handler(lambda: 1, 150000)
        result = con.execute(source).fetchmany(34)
        if len(result) > 32 or any(len(r) != 2 or type(r[0]) is not str or
                                   type(r[1]) is not int for r in result):
            raise ValueError("result shape")
        return sorted(map(list, result))
    finally:
        con.close()


def validate(rows):
    if type(rows) is not list or not 1 <= len(rows) <= 24:
        raise ValueError("rows")
    ids = set()
    for row in rows:
        if type(row) is not list or len(row) != 6:
            raise ValueError("row")
        i,c,r,d,v,s = row
        if not (all(type(x) is int and 0 <= x <= 1000000 for x in (i,d,v))
                and all(type(x) is str and 0 < len(x) <= 32 for x in (c,r))
                and s in ("paid","refunded","pending") and i not in ids):
            raise ValueError("row value")
        ids.add(i)


def grade(kind, source, test):
    passed = []
    for rows in CASES:
        try:
            passed.append(query(source, rows) == oracle(kind, rows))
        except (sqlite3.Error, ValueError, OverflowError):
            passed.append(False)
    regression = False
    try:
        rows = test["rows"]
        validate(rows)
        expected = oracle(kind, rows)
        regression = (set(test) == {"rows","expected"} and
                      json.dumps(test["expected"]) == json.dumps(expected) and
                      query(source, rows) == expected and query(BASE[kind], rows) != expected)
    except (sqlite3.Error, KeyError, TypeError, ValueError, OverflowError):
        pass
    return dict(passed=passed, regression=regression, ok=all(passed) and regression)


if __name__ == "__main__":
    print(json.dumps(grade(**json.load(sys.stdin))))
