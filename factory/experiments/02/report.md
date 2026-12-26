# E02 · Does a fresh reviewer improve a correct draft?

**Result.** Both first drafts were correct under the frozen oracle. Neither
review produced a change. The pilot cannot estimate repair effectiveness.

## Protocol and provenance

[Pre-registration](protocol.md) and oracle were committed before the first draft in the
private development history, which is not published. Four fresh-context
Codex sessions ran six turns on 2026-12-17. One original worker per task
returned for self-review. Two other workers received only the review inputs.
The dispatch wrapper limited work to the assigned temporary directory,
one turn, no network and completion-only responses. Identical task inputs
and the original code were supplied to both review arms. The same-session
worker additionally retained its initial context. All six file pairs were
archived before grading. No edits to submissions. Session names
in times.json are local aliases. Runtime default model and reasoning settings
were inherited. Exact model build, sampling settings and tokens unavailable.

## Results and overhead

|Task|Inputs per artifact|Draft errors|Self-review errors|Fresh review errors|Draft / self / fresh seconds|
|---|---:|---:|---:|---:|---|
|Queue|128|0|0|0|16.500 / 12.836 / 24.652|
|Merge|256|0|0|0|20.344 / 16.857 / 22.716|

Each path accepted 2/2. Neither review changed bytes or lost a correct case.
Both fresh sessions returned a conforming function without transcript access.
This is a handoff proxy, not recovery of a long project. Reviews each used
one extra response per task and the same additional file inputs (1,555
and 1,876 bytes). B and C timings are incremental. Durations use operator
dispatch markers to last file writes, include scheduling and overlap, and
exclude final response time. No operator repair, test feedback, human
interventions after dispatch or timeouts. Manual coordination by the lead
assistant was required. Human minutes, usage charges and compute unknown.

## Reproduction and limitations

Run `python3 experiments/02/grade.py` from the `factory` directory. Compare stdout to
[scores.jsonl](scores.jsonl). The script checks exact input construction,
parses a restricted Boolean syntax and computes the entire truth table.
The operator wrote the tasks and independent reference functions together.
Held out means unseen in development and hidden from participant prompts.
Files were not OS-isolated and prior exposure in training is unknown.
Shared drafts and small finite tasks preclude a general efficacy claim.
Do not count truth rows as independent trials. No evidence that C merits a
default override here. Longer tasks with defective drafts are still needed.

To repeat live, create a fresh directory per task and arm, copy only the
task and rules concatenated as input.txt for A. Capture the two output files
specified there. Append review.txt and the original source to the same input
for B and C. Use the same session for B and a fresh one for C. Alternate
dispatch as in the protocol. Preserve the originals, record timing markers
and grade in a disposable copy using the existing raw layout. Future
comparative studies require new tasks since these are now visible.
