# Full role workflow for exact JSON tables

For the SQL quick path see the [operator guide](guide.md). Run all commands
from the `factory` directory. Run
`python3 -Es flow_demo.py` to exercise a disposable local mission including
research, a failed check, correction and retained advice. All actors in
that demonstration are scripted. No provider account is required.

For a real exact-table task, use the [mission](../factory/starter/mission.json)
and [task](../factory/starter/task.json) as templates. Set REPO to a trusted project
with main and the existing regular JSON file. Edit the trusted mission
and task to agree on actual objectives and acceptance conditions.

```sh
CTRL="$(mktemp -d)/control"
factory() { python3 -Es flow.py "$CTRL" "$@"; }
factory init "$REPO" "$MISSION" "$TASK"
factory next
factory packet
```

Give only the projected packet to the assigned participant. Return its
nested reply object with filled body fields. Use `factory receive reply.json`.
For research supply `--artifact observation.txt` and its SHA-256 in the
artifact field. The worker must deliver a direct child in the trusted
repository changing only the specified file. Never run untrusted code.
Use `factory operator REV ACTION 'Reason'` with the current revision and
inspect next after every action. Use close after acceptance to skip learning.
Only adopt approved lessons via --adopt with the original trusted directory.

To replay the archived experiment E03 run `python3 -Es replay_terminal.py`.

## Executable contracts

The definitions in flow.py and oef.py are normative. [Example input](../factory/experiments/03/raw/implement-packet.json),
[reply](../factory/experiments/03/raw/implement-reply.json) and [full record](../factory/experiments/03/raw/final.json)
are actual machine-readable artifacts. UTF-8 JSON, exact keys. Role text
uses 1–400 printable characters, trimmed, without leading angle bracket.
Names are lowercase identifiers. A binding includes run UUID, event count,
current role and SHA-256 of the entire state under oef.encode. Treat the
binding as opaque, copying it exactly across languages. It is not a signature.

|Stage|Required information|Authority and transition|
|---|---|---|
|Strategy|version 1, objective, exclude, stop, risk, research, roles with session/model|Operator freezes strategy and v2 task on main. Empty research skips the lab if no proposal.|
|Supervise|plan, criteria, escalation|Advice cannot overwrite frozen expected values. Inconsistent advice calls for cancellation.|
|Research|hypothesis, observation, limitation, artifact, outcome|supported / refuted / inconclusive. Operator use requires supported evidence. Park preserves negative results and cancels proposal-dependent work.|
|Implement|commit, summary, remaining|Submission consumes the active attempt. Operator check uses the original Git gate.|
|Review|verdict, finding, coverage|pass permits a decision. revise or escalate requires operator intervention. No agent can accept.|
|Decide|operator accept, retry or cancel with reason|Accept rechecks evidence and Git, promoting an approved proposal. Retry clears candidate and review.|
|Learn|lesson, counterexample, evidence digest|Operator retain or discard. Explicit adoption in a later mission imports advice only. No policy rewrite.|

Use `factory operator REV ACTION 'Reason'`. Cancel before acceptance to
stop work. A rejected gate permits retry only within the task attempt cap.
Each operator action specifies the current revision. On interruption fetch
packet again. No need for chat history. If parsing or I/O fails inspect
status. Exit 0 means successful transition or read, 1 means attention
required (retry, escalation or blocked), 2 means refused or invalid.
Inspect the actual stage even after success, including cancellation.
A checked-out file is never proof of acceptance. Pin the accepted commit
and recheck main before any separately authorized integration.

**Single session.** For routine JSON work set review to self and assign
the same session across roles. Leave research and proposal empty when
unnecessary. Role names remain explicit. For elevated
risk, use a distinct reviewer session. Same-model and unknown-model labels
remain visible. Elevation does not establish authentication or make
consequential use safe. Live authorization remains with the human.
