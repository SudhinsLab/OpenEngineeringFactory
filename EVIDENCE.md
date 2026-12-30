# OpenEngineeringFactory · Evidence for Clarify

These results concern the decision model. The [coordination experiments](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/architecture/docs/papers)
address the broader workflow.

The binary-pair and four-interpretation tests are deterministic software
checks. They exercise synthetic examples chosen to make complete enumeration
possible. They do not measure human effort, model quality or field adoption.

## Reproduce

Run `python3 -Es -m unittest -v test_distribution`. The two exhaustive
tests assert both correctness and the number of cases reached.

|Test|Scope|Result on the review build|
|---|---|---|
|test_pairs|15 nonempty subsets of four binary pairs per interpretation, two interpretations and two ordered drafts|3,600 comparisons agreed on feasibility and, when feasible, minimum edits. Returned targets satisfied both input tables.|
|test_four_interpretations|Four question layouts, four possible action masks for each of four interpretations|1,024 comparisons agreed with a separate depth-limited tree search, including unsolvable cases. Conflict minimality and blocked witnesses checked.|
|test_omitted_dependency|Allow formats and transparency values independently|A draft that failed the actual tuple rules reached review. This is a counterexample to assuming independent fields are sufficient.|
|test_coupling_and_projection|Coupled image example|One edit produces a shared draft. A numeric value cannot substitute for a Boolean. Only named hint fields are projected.|
|test_invalid_layout, test_answers_and_retry, test_cli, test_rollback|Malformed tables, stale inputs, retries, modified reports and baseline restoration|Invalid inputs refused. Changed submissions were reassessed. Rollback emission was refused.|

For four interpretations the control checks possible trees of depth
zero through three without using the planner recurrence to choose a
question. For binary pairs the control tries every possible output.
The same project authored the controls and the implementation. Independent
replication is pending. Repeating cases does not increase sample diversity.

## Why this design

[Decision region determination](https://proceedings.mlr.press/v33/javdani14.html)
already models decisions shared across hypotheses. [Interactive patch
filtering](https://arxiv.org/abs/2004.08746) already uses developer
questions. [Ask, Relax, or Act?](https://arxiv.org/abs/2610.03102)
investigates choosing interventions under ambiguity. The engineering
contribution under review is a small replayable combination of finite
decision routing, conflict witnesses, constrained alternatives and a
limited feedback projection. No priority claim is made.

A simpler static order can match adaptive questioning. In an earlier
internal enumeration of all 512 three-interpretation, three-draft
matrices with one isolating question per row, the best fixed order per
matrix always matched the adaptive worst-case depth. After one split
at most one nonsingleton branch remains. This earlier experiment is
context only and is outside the standalone tests.

## When to skip it

Prefer a direct check when one clear rule determines the outcome.
Do not enumerate hypothetical requirements solely to run this program.
If requirements are incomplete, coupled beyond the table limits, or
dependent on unmeasured runtime behavior, seek domain review. An actual
deployment must account for the cost of authoring and maintaining the
contract. No operator study has evaluated this preview.

## Closest alternatives and independent negative results

[Ji et al., PLDI 2020](https://xiongyingfei.github.io/papers/PLDI20.pdf)
describe minimax branch and the SampleSy approximation. The
[IntSy implementation identified during independent review](https://github.com/jiry17/IntSy/tree/36333489b77ff2fbe84e6440be1f6b84eb61f29e)
is a close antecedent for choosing a question by the largest remaining
answer group. Clarify optimizes recursive worst-case depth to a shared
action over explicit interpretations. These objectives can choose
different questions. [CPMpy SMUS](https://cpmpy.readthedocs.io/en/latest/api/tools/explain/mus.html)
finds smallest unsatisfiable constraint sets. Here the minimized object
is a set of policies without a shared submitted action, including rework.
A solver comparison needs an encoding that preserves that distinction.
The present implementation uses no external solver.

An independent technical audit of the earlier private 0.4.0-rc.1 compared
a direct checklist, a 58-line intersection script, an exhaustive reference
search and Clarify. All four produced the same minimum repairs on three
synthetic tasks. The adaptive planner tied the best static order every time.

|Task|Adaptive depth|Best fixed depth|One-field shared edit|
|---|---:|---:|---|
|Configuration migration|2|2|timeout to 30|
|API compatibility|1|1|precision to 2|
|Manufacturing example|1|1|feed to 20|

These results describe the encoded examples only. In particular the
manufacturing fixture dropped process identity from the cutting table.
It cannot validate physical settings. No superiority or question saving
follows. The audit inputs remain separate from this standalone package.
The new format has not received an independent audit.

## Protocol regression controls

The distribution also exercises set permutations, substantive edits,
ordered nested arrays, report replay before hints, inference from a
single projected field, the unweighted risk counterexample, and the
limits of record substitution. The CSV test measures inert in-memory
fixtures with the Python standard library. Two different encodings have
the same observed contents. Only a separate artifact binding distinguishes
them. This is a technical example, not an external deployment.
