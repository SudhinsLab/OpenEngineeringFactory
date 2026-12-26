"""Recompute E02 without invoking a model or executing a submission."""
import json
from oracle import HERE, score

for row in json.loads((HERE / "times.json").read_text()):
    task, arm = row["task"], row["arm"]
    d = HERE / "raw" / task / arm
    draft = (d.parent / "A/solution.py.txt").read_bytes()
    source = (d / "solution.py.txt").read_bytes()
    expected = (HERE / "tasks" / (task + ".txt")).read_bytes() + (HERE / "rules.txt").read_bytes()
    if arm != "A":
        expected += (HERE / "review.txt").read_bytes() + draft
    if expected != (d / "input.txt").read_bytes():
        raise ValueError("input drift")
    result = score(task, source)
    initial = score(task, draft)
    lost = (len(set(result["wrong"]) - set(initial["wrong"]))
            if result["interface"] and initial["interface"] else None)
    print(json.dumps(dict(task=task, arm=arm, accepted=result["errors"] == 0,
                          changed=source != draft, lost=lost, code_bytes=len(source),
                          input_bytes=len(expected), note_bytes=(d / "note.txt").stat().st_size,
                          elapsed_proxy=round(row["last_write"] - row["dispatch_marker"], 3),
                          **result), sort_keys=True))
