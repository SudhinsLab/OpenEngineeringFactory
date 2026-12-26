# Portable engineering decisions across agent sessions

Architecture report · Open Engineering Factory · 17 December 2026
Working paper, not peer reviewed. Prepared for publication on 26 December
2026. Private references were removed and the later amendments condensed.

## Abstract

A single operator can transfer a bounded task between agents without a
central scheduler by separating the authority to decide from the ability
to propose work. We implement an operator-owned state record, revision-bound
JSON messages, a Git acceptance component and a controlled mechanism for
retaining advice. A matched pilot with real coding agents found no change
after either self-review or a new reviewer on two already correct drafts.
A separate terminal trial transferred a revision-comparison repair between
fresh contexts. The experiments establish a narrow feasibility result.
Neither measures production labor savings or justifies a universal team size.

## Introduction and questions

The original component asks whether a commit satisfies one frozen check.
Engineering coordination also requires knowing who sets the goal, what
was tried, what evidence remains weak, who can stop the work, and what
may change next time. We ask three questions.

1. Can an agent resume a bounded role without its predecessor's transcript?
2. When can a second session improve the outcome relative to self-review?
3. Can research findings and failures survive a handoff without acquiring
   authority to change policy?

The unit of governance is a decision about a specific change. The unit of
comparison is an accepted task, not the number of messages exchanged.

## Prior evidence and related work

Informal observations from one private project suggested the synthetic
missing-revision task. That material is not published and supports no claim here.

PROV-DM [1] distinguishes entities, activities and agents. We use a local
subset of those ideas without claiming interoperability. A2A [2] offers
task and context identifiers for distributed transport. Local revision
checking is useful even with file delivery. Agent failure and scaling
research [3,4] motivates isolating reviewer effects rather than assuming
a team advantage. A small existing terminal harness [5] demonstrates
runtime-specific step and cost controls. This prototype leaves those
controls to the host and enforces a submission cap locally. See the
[source matrix](../sources.md) for inspection depth and alternatives.

## Architecture and methods

Figure 1. Decisions are recorded outside the candidate repository. The
verification path is independent of the worker's prose.

```mermaid
flowchart TD
  H[Human strategy and scope] --> S[Supervisor packet]
  S --> Q{Research needed?}
  Q -->|yes| L[Lab evidence and limits]
  L --> D{Operator transfer}
  D -->|use| W[Implementation]
  D -->|park required proposal| X[Stop and preserve]
  D -->|park optional research| W
  Q -->|no| W
  W --> G[Git and protected check]
  G -->|fail| T{Retry available?}
  T -->|yes| W
  T -->|no| X
  G -->|pass| R[Review packet]
  R -->|revise| T
  R -->|pass| A[Operator decision and recheck]
  A --> C[Curated advice]
  C -->|explicit future adoption| S
```

The operator freezes a mission, task and Git base. The current record
determines which response is legal. The message carries a run UUID, event
count, role and state digest. A malformed, missing or stale binding cannot
advance the record. A valid binding does not prove sender identity. Each
agent receives a projection of durable context and a reply template.
The operator can cancel before acceptance. A retry consumes another attempt
and invalidates previous verification. A separate proposal requires a
supported result and transfer decision. The artifact digest is checked
again at acceptance. A lesson references verified evidence and a
counterexample. Retention and future adoption are separate decisions.

The reference uses Python, local locking, atomic file replacement and Git
plumbing. The original verification engine remains unchanged. One command
process handles each transition. The operator can delegate through a file
or paste a packet into a chat. A future adapter can broker the same
messages without becoming an approval authority. Model labels and session
separation are recorded as assertions. Routine table edits allow explicit
self-review. Code tasks require a separate named reviewer and protected
receipt. The [operating guide](../workflow.md) defines the executable boundary.

## Evaluation and claim register

|Study and source|Method|Observation and limit|
|---|---|---|
|[E01](acceptance.md), acceptance report|Scripted gate ablation|An extra invalid key survived all role checks until the predicate changed. This motivated a separate evidence path.|
|[E02](../../factory/experiments/02/report.md), [scores](../../factory/experiments/02/scores.jsonl)|Matched A draft, B self-review, C fresh review, two tasks and six responses|All arms passed both tasks. Neither reviewer changed bytes. The two fresh reviews required additional turns and input, with no observed benefit. The ceiling precludes a repair estimate.|
|[E03](../../factory/experiments/03/report.md), [final state](../../factory/experiments/03/raw/final.json)|Fresh worker and reviewer, one scoped commit|Two baseline disagreements fell to zero on 64 synthetic pairs. The separate session returned a valid verdict. This tests handoff feasibility only.|
|[Scripted workflow](../../factory/experiments/flow-demo.json), [negative tests](../../factory/test_flow.py)|Mutation, restart, transfer and learning checks|One correction reached acceptance. Unsupported transfer, altered research and forged lesson references are refused in specific fixtures.|

For question 1, packet-only continuation worked on a small task. For
question 2, the predeclared criterion for preferring extra reviewers was
not met. This does not justify removing independent review when required
by risk. For question 3, the operator retained advice across runs without
changing the gate. The quality of the advice remains a human judgment.

## Threats, ethics and limitations

A single provider family, easy tasks, small samples and an orchestrator
that authored both tasks and checks limit external validity. Sessions
shared an OS account. The trials used fresh contexts by instruction,
without a hardened blinding barrier. The second reviewer could see a
candidate and related evidence. No human coordination time, token counts,
billing or counterfactual costs were available. File timestamps include
scheduling. The Git component accepts one changed regular file and one
child commit. Multi-repository planning, cross-machine locks, automated
dispatch, authenticated identity, secret removal, generalized testing and
policy deployment are outside the implementation. No production code,
private case data or customer records were given to trial agents.

## Conclusion and availability

Use a lightweight handoff first and require stronger controls when the
consequences demand them. The next comparison needs tasks where initial
drafts fail, independent hidden tests and observations of operator effort.
A fresh reviewer should be judged by corrections and regressions relative
to an equally budgeted self-review. The repository includes the synthetic
evidence, source, protocols and executable replay for E01 to E03. Run
`sh factory/verify.sh` from a trusted checkout.

## References

[1] [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), 2013.
[2] [A2A specification](https://a2a-protocol.org/v0.3.0/specification/), v0.3.0.
[3] [Cemri et al.](https://arxiv.org/abs/2503.13657v3), 2025 preprint.
[4] [Kim et al.](https://arxiv.org/abs/2512.08296v3), 2026 preprint revision.
[5] [mini-SWE-agent default agent](https://raw.githubusercontent.com/SWE-agent/mini-swe-agent/main/src/minisweagent/agents/default.py), main snapshot.

[BibTeX](references.bib)

## Amendment · Repairs with code and a test

The first prototype accepted one changed JSON table. A later adapter handles
one SQL query together with a regression fixture. Git builds the candidate from
the delivered bytes, so the worker needs no access to repository metadata. A
Python oracle and the SQLite authorizer [7] check data and query behavior.
A progress callback [8] bounds the work. Integration uses Git's
expected-old-value update [6], so a concurrent change to main is refused.

An operator can sign the decision with OpenSSH [9]. An earlier version trusted
a key cached in mutable local state. A second valid key could replace it. The
current version requires the public key from outside that state at both approval
and integration. This is local policy enforcement given trusted inputs. It does
not protect a compromised host.

A comparison of ordinary work, one session and a separate correcting session
was designed but never run. There are no live observations from it. Any
conclusion about productivity or human effort would be premature.

Official documentation inspected on 17 December 2026.

- [6] [Git update-ref](https://git-scm.com/docs/git-update-ref)
- [7] [SQLite authorizer](https://www.sqlite.org/c3ref/set_authorizer.html) and [security guidance](https://www.sqlite.org/security.html)
- [8] [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)
- [9] [OpenSSH ssh-keygen](https://man.openbsd.org/ssh-keygen)
