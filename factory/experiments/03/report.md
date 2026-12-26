# E03 · Can a fresh terminal session finish a bound Git handoff?

**Result.** A Codex worker committed a correction on a disposable topic
branch. An independently started Codex reviewer inspected the change and
recommended acceptance. The trial operator recorded acceptance for the
synthetic exercise only. No product integration or publication.

[Protocol](protocol.md), input, verifier and instructions were frozen in
the private development history, which is not published, before the trial.
The operator prepared the fixture and supplied supervision. The worker and
reviewer used shell tools under separate session contexts, with the same
default provider family. Exact build and token settings were not exposed.
The operator supplied the final decision and curated advice. No claim of
independence from common model errors or of human approval.

## Evidence

|Measure|Observation|
|---|---|
|Baseline|2 disagreements among 64 pairs, indices 0 and 9 (None/None and empty/empty)|
|Worker|One direct child 3a6370aae7d5512de9f46c36bd1cffa02183d93f, only match.py, zero disagreements|
|Review|Fresh packet, no worker transcript, valid pass verdict with input-domain limitation|
|Recovery and rework|Both replies bound correctly, no retry or human correction. Fresh context could review a concrete snapshot.|
|Resource proxy|Worker 27.016 s and review 24.670 s from file markers to replies, one turn each. API cost, tokens and human time unknown.|

The verifier inspects a small syntax tree without executing candidate code.
The seeded error was repaired by the worker before review. No attribution
of improvement to the reviewer is possible. The reviewer saw worker claims
and verifier evidence. The finite set is not proof over all strings.
No access to other files was requested, but OS separation was absent.

## Reproduction

Run `python3 replay_terminal.py` from the `factory` directory. The script creates
a new fixture, reconstructs the Git tree and commit from archived text,
recreates the run binding only in that temporary directory, checks both
packets, recomputes the receipt and compares final state. The original
operator decisions are replayed, not independently rediscovered. The first
replay attempt skipped the acceptance event due to a fixed offset. The
replay now resumes at the length of the reconstructed history. No live
agent output or original acceptance was changed. See [raw](raw/) and the
[live terminal walkthrough](../../../docs/workflow.md) for a new run.
