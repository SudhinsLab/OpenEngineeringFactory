# OpenEngineeringFactory · Clarify technical report

> This historical report documents the 17 December 2026 study of one
> OEF component. See the [project overview](.github/README.md) for the
> current development scope and the [original report](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/v0.5.0-rc.1/TECHNICAL_REPORT.md)
> for the text as released.

**Open Engineering Factory · M5 · 0.5.0-rc.1 · 17 December 2026**
Research closure. Project-authored engineering report. No peer review or independent M5 verdict.

## Abstract

When a ticket admits several readings, a reviewer may be able to select
a draft without resolving all of them. Clarify checks that possibility
against a finite set of owner-specified policies. It also finds a minimum
conflict, chooses a question or proposes a common output under restricted
constraints. The implementation agreed with exhaustive checks on small
constructed domains. On three audit tasks a short intersection script
found the same repairs, and the best fixed question order matched the
adaptive planner. The work establishes a reproducible procedure for the
declared model. It does not establish a benefit for people or agents.

## Scope of the research

Open Engineering Factory began with a broader question about one person's
ability to coordinate engineering across AI sessions. Early prototypes
separated work submission, verification and authority to integrate a Git
change. The decisive limitation was the quality of the acceptance rule.
An additional review could leave the same omission untouched.

The standalone result is a narrower decision library. There is no agent
runtime, Git integration, release authority or learning system in this
distribution. The original implementation history, operational traces and
audit sources are retained separately in the private research record.
Earlier results below are summaries. Only the standalone tests and examples
can be rerun from this distribution alone.

## Model and methods

Let each policy permit the submissions passing every check. A policy
with no passing submission permits only rework. A decision needs no
question if the remaining policies share an action. Otherwise the planner
tries each supplied Boolean question that partitions the policies into
two nonempty groups. It minimizes one plus the larger child depth.
Unsolvable branches have infinite cost. If none of the splits can
succeed, the result is blocked. Searching subsets by increasing size
gives a smallest group without a common submitted action.

The depth argument follows by induction because every split reduces
group size. It assumes truthful answers and equal question costs. It
measures the worst case over listed policies, with at most 12 policies
and 12 questions. It excludes time spent discovering and encoding them.

For an alternative output the program intersects allowed tuples for
each disjoint block. For each submitted draft it picks the tuple in
each intersection that changes the fewest top-level fields. The sum
of those local minima is attainable because the blocks share no
fields. A second evaluation checks the assembled target. An empty
intersection precludes a common target in this model. Nested values
count as one field. Cross-block dependencies must be grouped explicitly.

These calculations answer different questions. Submitted drafts can
require clarification even when a new common draft is available. The
owner decides whether any proposed edit is acceptable. See the
[reference architecture](ARCHITECTURE.md) for precise interfaces and limits.

## Evidence and counterexamples

|Stage|Observed evidence|Interpretation|
|---|---|---|
|E01 · Git replay|Ten distinct fixtures repeated three times. With exact checks the report-only, evidence, review and final arms recorded 27, 6, 3 and 0 invalid acceptances per 30 presentations. With an incomplete predicate the final arm still recorded 3.|Scripted decisions and repeated fixtures. Changing the predicate changed the result. These are not estimates of real failure rates.|
|E02 · paired review|Both original submissions passed all 128 and 256 respective inputs. Neither same-session nor fresh review changed them.|No defective draft remained for the reviewers to repair.|
|E03 · terminal handoff|A worker removed two disagreements in 64 cases before a fresh session reviewed the result. A local replay reproduced the archived checks.|One bounded example of a handoff. No causal effect attributable to review.|
|E04-R2 · operator comparison|Zero live attempts. The study lacked an isolated execution environment and was deferred.|No human coordination, time, cost or productivity estimate.|
|E05 · decision enumeration|For 512 three-policy by three-draft matrices, 170 needed zero questions, 300 needed one and 42 needed two in the worst case. All 1,536 modeled paths reached a valid terminal action. Six conflicts required all three policies.|Enumeration covers the chosen finite space. The 1,536 paths are not independent trials.|
|E05 · baseline challenge|Adaptive choice improved on alphabetical order in 166 matrices and on the best per-instance static permutation in zero. A separate eight-row selector took two adaptive versus three static questions.|The stronger comparison and selector were post hoc. The constructed example shows possibility only.|
|E05 · independent fields|1,296 binary-field comparisons agreed with exhaustive output enumeration.|Minimum edit count under the modeled objective only.|

An omitted legacy-client requirement moved a disputed version change
to review. Restoring it made the shared output a complete rollback.
In the standalone image example, removing the relationship between
format and transparency also admits a draft the full model rejects.
Both show why a valid computation can still give unsuitable guidance.

## Audit record

The first two model-assisted technical reviews concerned the private
workflow. AUDIT-001 found limits in gate scope, session identity and
trust boundaries. AUDIT-002 identified a confounded direct-work baseline,
a replaceable signing key reference, legacy receipt handling and missing
failure accounting. The later private prototype separated the baseline,
required an independently supplied key for signed decisions, retired the
legacy named receipt path and recorded failed returns. Same-account
isolation remained unresolved.

AUDIT-003 conditionally recommended the earlier M4 component for a
limited research preview after remediation. On three synthetic cases
the direct checklist, a 58-line intersection script, an exhaustive
reference search and Clarify agreed on repairs. Adaptive and best fixed
depths were respectively 2/2 for configuration, 1/1 for API behavior
and 1/1 for manufacturing. The manufacturing encoding omitted a process
dependency. The 200 repetitions per arm measured computing time on the
same cases. They supplied no additional independent requirements.

M5 addressed ordering-sensitive answers, standalone instructions,
licensing and projection scope. It added a byte API and an optional
measurement record. The auditor did not independently verify M5.
The maintainers replayed the audit controls with two expectation
changes for array ordering and the previously failing tutorial.
The rerun passed 600 generated contracts, 1,024 four-policy cases
and 100 permutations. The same three task comparisons remained tied.
These counts must not be added to overlapping standalone cases.

## Standalone verification

The 15 tests include 3,600 coupled binary-pair comparisons and 1,024
four-policy configurations. The former cover every ordered pair of
nonempty subsets of four binary tuples and every ordered pair of
submissions. The latter cover four specific question layouts and four
action masks per policy. The tests compare feasibility and edit counts
with enumeration, and planning depth with a separate bounded search.

The suite checks answer reuse, observation substitution, rollback,
projection and parsing. A CSV example shows how two files can give
identical observed values despite differing bytes. A record distinguishes
artifacts only if its source is trusted. Replacing both evidence and
record can go undetected. A single projected field can reveal an answer.
One consequential edit can outrank two harmless edits.

Run the commands in [README.md](README.md) and see
[EVIDENCE.md](EVIDENCE.md) for test names. A passing test run verifies
these cases on the tested interpreter. It cannot certify completeness
of input rules, external data, or authenticity of the operator.

## Conclusions and data boundary

**Supported within scope.** The library compares supplied data, explains
conflicts and modeled regressions, finds a minimum-depth question strategy
when one exists, computes minimum-field alternatives for disjoint blocks,
and replays a report against supplied inputs.

**Unverified.** Whether agents become more reliable, people spend less
time coordinating, total costs fall, reviews improve quality or a team
benefits from this workflow. The studies do not establish adoption,
generalization to real projects or a benefit over simpler tools.

The research phase is closed. This release candidate is a record of the
tested component. The archive excludes private project data, hidden
evaluators, participant records and historical source control.

## Related work

- [Javdani et al., AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html)
  studied overlapping decision regions and adaptive information gathering.
- [Ji et al., PLDI 2020](https://xiongyingfei.github.io/papers/PLDI20.pdf)
  studied question selection and minimax branch approximations in
  interactive synthesis. Here the stopping condition is a shared action.
- [Liang et al., 2020 preprint](https://arxiv.org/abs/2004.08746)
  investigated developer questions for interactive patch filtering.
- [CPMpy documentation](https://cpmpy.readthedocs.io/en/latest/api/tools/explain/mus.html)
  describes constraint explanations. Clarify minimizes a subset of policies
  without a common action.
