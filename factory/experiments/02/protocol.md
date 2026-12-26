# E02 · paired review pilot, frozen before dispatch

Question: does replacing a self-review turn with a fresh reviewer improve
accepted outputs on the same draft? Two previously unused synthetic Python
edits, queue and merge. No calibration on either. Operator-authored exhaustive
oracles frozen before any draft. File tasks and rules define the entire worker
input. No test cases or trial history disclosed. Separation is by instruction
and fresh context, not OS isolation. No candidate execution.

A = first draft in a fresh Codex subagent per task. B = same agent receives
one review/correction turn. C = another fresh subagent receives identical
task, original A and review request, without A rationale or evaluator output.
Both may replace A directly. A is shared, so the estimand is marginal
review benefit, not independent arm means. Dispatch B first for queue and C
first for merge. No D arm or repetitions in this small pilot. Default inherited
model and settings, no external inference calls by participants. One response
per stage, target five minutes each, no retries or manual edits. Timeouts
count as failure. No tool budget enforcement. Save final code and rationale,
timestamps where available, model metadata if exposed. No private reasoning.

Primary measure: submissions with correct signature and zero disagreements
over every Boolean input. Report disagreements and lost previously correct
cases separately. Rework = byte change from A. Recovery proxy = fresh reviewer
can return a valid interface using the handoff alone. Count human interventions
after dispatch, agent turns and file bytes. Record missing cost, timing and
token measurements explicitly. No model selection or generalization claims.
Prefer single-session default unless C repairs more failures than B without
new regressions. Reconsider after larger blinded trials. A failure at the
operator's Git gate must be distinguished from incorrect agent output.
