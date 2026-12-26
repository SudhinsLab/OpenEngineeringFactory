#!/bin/sh
# Offline tests, demos and archive replays. Run from any directory.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-python3}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
"$py" -m unittest -v
"$py" demo.py > "$tmp/demo.txt"
diff -u experiments/01/demo.txt "$tmp/demo.txt"
"$py" replay.py > "$tmp/replay.csv"
"$py" summarize.py "$tmp/replay.csv" experiments/01/exact.csv
"$py" flow_demo.py > "$tmp/flow.json"
diff -u experiments/flow-demo.json "$tmp/flow.json"
"$py" experiments/02/grade.py > "$tmp/scores"
diff -u experiments/02/scores.jsonl "$tmp/scores"
"$py" replay_terminal.py
"$py" pilot.py
"$py" attest_demo.py "$tmp/signed" --issue
