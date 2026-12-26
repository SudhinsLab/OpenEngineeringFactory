# OpenEngineeringFactory

**Let AI agents do engineering work without letting them approve it.**

OpenEngineeringFactory (OEF) is a small reference architecture for one person
who works with several AI agents. An agent receives a task as plain files and
returns files. OEF turns them into one exact Git commit, checks it, and waits for
your decision. It works with any chat or terminal agent because the interface is
a folder.

> **Research preview.** The code works and is tested, but it supports only two
> narrow kinds of tasks. It is not ready for production use.

```mermaid
flowchart LR
  T[You define the task] --> W[Agent edits files]
  W --> C[OEF checks the exact commit]
  C -->|fail| W
  C -->|pass| R[Optional second agent reviews]
  R --> D[You decide]
  D --> M[main advances]
```

## Try it

You need Python 3.9 or later, Git 2.28 or later, and Linux or macOS. There is
nothing to install and no model account is needed.

```sh
git clone https://github.com/SudhinsLab/OpenEngineeringFactory.git
cd OpenEngineeringFactory/factory
python3 -Es pilot.py
```

The scripted demo repairs a SQL query in a temporary repository, checks it,
approves it and advances the temporary `main` branch. The last line starts with
`Integrated`. To hand a task to a real agent, follow the
[operator guide](docs/guide.md).

## What it does

- **Freezes the task.** Goal, allowed files and baseline are fixed before work starts.
- **Refuses stale work.** Every reply is bound to the current state.
- **Checks independently.** The agent never chooses or runs the verifier.
- **Keeps you in charge.** No agent message can approve or integrate a change.
- **Survives handoffs.** A new session can continue without the old chat history.

## What it does not do

- It does not start agents, schedule them or isolate them from your computer.
- It handles exact JSON tables and one example SQL repair, not arbitrary code.
- It has not been shown to save time or improve reliability. In a
  [small pilot](factory/experiments/02/report.md), a second reviewer changed
  nothing because both first drafts were already correct.

## In this repository

|Folder|Contents|
|---|---|
|[`factory/`](factory/)|The reference implementation, demos, tests and experiments|
|[`clarify/`](clarify/)|OEF Clarify 0.5.0-rc.1, a separate library for comparing drafts when requirements are ambiguous|
|[`docs/`](docs/)|[Operator guide](docs/guide.md), [role workflow](docs/workflow.md), [papers](docs/papers/) and [sources](docs/sources.md)|

Start with [ARCHITECTURE.md](ARCHITECTURE.md) for the design. The Clarify files
are the unchanged files of tag `v0.5.0-rc.1`, moved into their own folder.

## Where it could go

- An adapter that runs a project's own tests inside a sandbox
- More task types behind the same contract
- Example handoffs for common coding agents

These are ideas, not commitments. Issues and small pull requests are welcome.
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache-2.0](LICENSE). AI assistance was used in development and review. See
[NOTICE](NOTICE). This project is not affiliated with other projects that use the
name OEF.
