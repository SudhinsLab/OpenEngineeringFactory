# What does a green handoff establish? A local Git acceptance experiment

Working technical report · 17 December 2026 · not peer reviewed. Prepared for
publication on 26 December 2026. Private references were removed. Results are unchanged.

## Abstract

We study a narrow question in AI-assisted engineering. Can an operator
reject an unsupported completion claim without granting a worker control of
the acceptance record? A prototype separates candidate commits from decisions
and checks a fixed Git snapshot. In scripted replay, one underspecified
predicate survived every review stage. Tightening that predicate removed the
observed false acceptance on the same fixtures. No live-agent productivity,
independence or general reliability effect was measured.

## Introduction and questions

A completion report may reference a real change while omitting another path
that violates the requirement. Adding reviewers helps only if they inspect a
different signal. RQ1 asks which planted defects survive snapshot verification.
RQ2 asks whether explicit review and research decisions compensate for an
incomplete technical oracle. RQ3 asks whether a rejected task can resume
without retaining approvals from a previous attempt.

## Related work

The in-toto paper [1] motivates reasoning about the chain of artifacts and
actors. SLSA [3] distinguishes provenance from the output itself. Our local
receipts provide a much weaker trust model. SWE-bench [2] and its grading
code separate repair from preservation. We retain this distinction in two
faults. Engineering accounts [4,5] motivate mechanical checks and persistent
progress. Neither account supplies a control group for this experiment.
The [comparison matrix](../sources.md) records inspection depth,
workflow alternatives and unresolved provenance.

## Origin of the fault cases

Informal observations from one private project informed the choice of faults.
They are not published. Treat the selection as the author's judgment, not as
evidence about how often these faults occur.

## Architecture and implementation

Figure 1 in the [specification](../../ARCHITECTURE.md) shows the authority
boundary. An operator stores a task outside a trusted Git repository.
The worker nominates an immutable object. The gate checks main, direct parent,
changed paths, mode and a content predicate. Final acceptance repeats the
check. A revision counter protects decisions across process restarts.
A separate Python example compares a syntax tree with a protected reference
and binds the report digest. This extension was tested separately and did
not produce the table results.

## Methods and evaluation setup

The [design](../../factory/experiments/01/protocol.md) was written before coding.
The commit order is recorded only in the unpublished development history.
A disposable repository starts with an existing conversion and protected
file. Each arm sees the same candidate and base within each matched block.
Ten cases run three times. The control is the only allowed acceptance under
the full oracle. A always credits a positive report. B requires technical
evidence. C also requires a simulated review label. D also requires a
simulated promotion when research is involved and rechecks at acceptance.
The missing-evidence, review and promotion cases withhold inputs. A–C are
scripted stopping points, not deployed agent configurations. B and C stop
before final acceptance. The replay driver itself marks absent evidence and
absent review as refusals. The CLI's corresponding transitions are tested
separately. A second analysis changes the content predicate after seeing
the first outcome. No held-out validation was performed.

## Results

Figure 2. Accepted outcomes / invalid acceptances by arm, each out of 30
presentations. Median milliseconds are the original recorded gate times
for the exact predicate, including refusals. They exclude setup and task work.

|Arm|Subset accepted / invalid|Exact accepted / invalid|Regression accepted, exact|Exact median ms|
|---|---:|---:|---:|---:|
|A report|30 / 27|30 / 27|3|0.006|
|B evidence|12 / 9|9 / 6|0|62.524|
|C review|9 / 6|6 / 3|0|62.972|
|D promotion|6 / 3|3 / 0|0|62.992|

All arms accepted the valid control each time. For RQ1 the technical gate
excluded the wrong value, regression, scope escape, absent change and stale
base. It still admitted an extra negative conversion because the required
pairs were present. For RQ2 neither simulated role corrected the omission.
The social checks remove precisely the missing decisions they require.
A broader lesson is to test the predicate against counterexamples before
adding approval steps. Rejecting every extra key would also block benign
extension where the table is intended to be open.

For RQ3 the CLI demonstration rejected the extra key, resumed from persisted
state, took one replacement submission and reached acceptance. It rejected
a stale revision and premature acceptance. This demonstrates process restart
at command boundaries, without testing power loss. Replay has zero human
interventions and zero rework by construction. Human effort in a real
workflow, token consumption and provider costs are unmeasured.

## Threats to validity, security and ethics

Repeats are deterministic, leaving just ten distinct cases. Counts do not
support confidence intervals for real tasks. The oracle favors the last arm
by definition. Fixed arm order, filesystem caching and short circuiting
confound timings. A mock approval has no semantic reviewer. The task gives
away the expected table. Same-user tampering defeats local storage and an
untrusted verifier can fabricate evidence. No live private data entered the
benchmark.

## Limitations and conclusion

This experiment supports feasibility for small, single-file changes in a
trusted local environment. It cannot determine whether a human saves time
or which agent arrangement to use. The next discriminating experiment uses
held-out changes, independent hidden tests and real review under the matched
budget in the protocol. Require authenticated review before consequential use.

## Data, code and claim register

This repository contains the synthetic inputs and observations in
[experiments/01](../../factory/experiments/01/). Run commands from `factory`. References use the
numbering below and [BibTeX](references.bib).

|Claim|Evidence and reproduction|
|---|---|
|Design order, cases, repeats, arm behavior|experiments/01/protocol.md and replay.py. The order of commits is not publicly verifiable.|
|Figure 2 and case outcomes|experiments/01/results.csv (subset predicate) and experiments/01/exact.csv (exact predicate). Run python3 summarize.py on each. Columns are arm, accepted, invalid, accepted regression, median ms, first-repeat accepted cases.|
|Restart and rework|experiments/01/demo.txt and demo.py, checked by sh verify.sh|
|Race check|test_oef.py, test_concurrent. The separate code receipt described above was later retired and is not included.|

## References

1. Torres-Arias et al. [in-toto](https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias), USENIX Security 2019.
2. Jimenez et al. [SWE-bench](https://arxiv.org/abs/2310.06770v3), preprint v3, 2024.
3. [SLSA Provenance v1.1](https://slsa.dev/spec/v1.1/provenance).
4. OpenAI. [Harness engineering](https://openai.com/index/harness-engineering/), 2026.
5. Anthropic. [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), 2025.
