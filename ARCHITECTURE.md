# Architecture

OpenEngineeringFactory separates the ability to propose a change from the
authority to accept it. Agents exchange files. A person decides. Git and
deterministic checks sit between the two.

```mermaid
flowchart TD
  O[Operator freezes task and baseline] --> W[Agent receives a small file package]
  W --> I[Intake checks ticket and builds a commit]
  I --> G[Verifier checks the exact commit]
  G -->|fail| R[Retry or block]
  R -->|new ticket| W
  G -->|pass| V{Separate review?}
  V -->|yes| Q[Reviewer receives a reduced package]
  V -->|no| A[Operator decides]
  Q -->|pass| A
  Q -->|revise| R
  A --> S[Optional signature]
  S --> T[Check again and compare main]
  T -->|unchanged| F[Advance main]
  T -->|moved| X[Issue a new task]
```

## Parts

|Part|Responsibility|
|---|---|
|[`oef.py`](factory/oef.py)|Task contract, state transitions and the Git gate for exact JSON tables|
|[`flow.py`](factory/flow.py)|Roles, packets, operator decisions and the command line|
|[`delivery.py`](factory/delivery.py)|File intake, commit construction, signatures and integration|
|[`reports.py`](factory/reports.py)|Example verifier for one SQL repair with a regression test|
|[`clarify/`](clarify/)|Independent library that compares drafts under ambiguous rules|

`clarify` offers decision support only. It has no route into approval or Git
integration, and `factory` does not import it.

## Roles

A task can pass through five roles: supervise, research, implement, review and
learn. One session may hold several of them. The record then says that the
review was a self-review. No role can approve. Approval, retry, transfer of
research and cancellation are operator actions.

## Contracts

- **Task.** Names the goal, allowed files, expected result, attempts and review
  policy. The baseline commit is frozen when the task is created.
- **Packet.** Gives a role only the context it needs. The reviewer does not see
  the implementer's claims or the check result. Every reply repeats a
  binding made of run, revision, role and state digest. A stale reply is refused.
  A binding proves freshness, not identity.
- **Evidence.** Binds the task, baseline, commit, file digests, verifier digest,
  result and tool versions. Approval and integration compute it again.
- **Decision.** Records the operator action and, if requested, an OpenSSH
  signature in the namespace `oef-decision-v1`.
- **Integration.** Uses `git update-ref` with the expected old value against a
  bare repository. If main moved, nothing changes.
- **Lesson.** May be retained after acceptance and explicitly adopted later. It
  is advice. It never changes a rule or a check.

State is one JSON file of at most 64 KiB, written atomically and guarded by a
local lock. The code definitions in `flow.py` and `oef.py` are normative.

## Deliberate limits

- It does not start, schedule or isolate agents.
- It verifies two kinds of work: exact JSON tables and one registered SQL repair.
- It does not run arbitrary project tests. That needs a sandbox, which is not
  provided.
- The lock covers one control folder on one machine. There is no server.
- Signatures cover a decision. They do not prove that a person was present or
  that the verifier was uncompromised.

See [SECURITY.md](SECURITY.md) for trust assumptions and the
[papers](docs/papers/) for the experiments behind these choices.
