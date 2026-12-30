# OpenEngineeringFactory (OEF)

**Coordinate AI agents across tools. Keep the final decision in human hands.**

OpenEngineeringFactory is an open-source research project for people who
plan, implement and review software with one or more AI agents. OEF keeps
the task, the proposed change and the evidence together so you can switch
agents without reconstructing the conversation.

[Explore the architecture](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/architecture) · [Try the workflow](#try-the-workflow) · [Read the operator guide](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/architecture/docs/guide.md)

## How it works

Imagine a reporting query that counts the wrong sales. You ask one agent
to repair it, then open a fresh session to review the change. How do you
know the reviewer saw the same version that passed the checks?

1. **Define the task.** Set the goal, the files that may change and the
   starting revision.
2. **Hand off the work.** Give each agent a role-specific packet. You can
   move between a desktop chat and a terminal agent using files.
3. **Check the proposal.** Factory binds the checks to an exact Git commit.
   If a reply belongs to an earlier attempt, the workflow rejects it.
4. **Decide.** Inspect the evidence and review findings. You can request
   another attempt, stop, or approve the candidate for integration.

## Try the workflow

The working examples live on the **[architecture branch](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/architecture)**.
Use macOS or Linux with Python 3.9+ and Git 2.28+. The demo runs offline
with scripted participants and needs no model account.

```sh
git clone --branch architecture --single-branch https://github.com/SudhinsLab/OpenEngineeringFactory.git
cd OpenEngineeringFactory/factory
python3 -BEs pilot.py
```

The demo repairs a SQL query and checks it in a temporary Git repository.
The final line starts with `Integrated`. Your own project stays untouched.

## Explore the project

| If you want to… | Start here |
|---|---|
| Assign planning, research, implementation and review to different sessions | [Role workflow](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/architecture/docs/workflow.md) |
| Check a proposed change before it reaches a Git branch | [OEF Factory](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/architecture/ARCHITECTURE.md) |
| Find a shared solution when two drafts disagree, or identify the question only you can answer | [OEF Clarify](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/architecture/clarify) |
| Examine the experiments and their limitations | [Research and evidence](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/architecture/docs/papers) |

## Scope and releases

The public reference workflow supports exact JSON tables and a sample SQL
repair. You run the agents and transfer their work. OEF assumes a trusted
local environment. The experiments have yet to establish time or cost savings.

OpenEngineeringFactory is under active development. The `main` branch
includes **OEF Clarify**, the component for comparing proposed outputs.
For the original standalone release,
see [v0.5.0-rc.1](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/v0.5.0-rc.1)
and the [technical report](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/v0.5.0-rc.1/TECHNICAL_REPORT.md).

[Apache-2.0](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/main/LICENSE) · [Security](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/main/SECURITY.md) · [Contributing](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/architecture/CONTRIBUTING.md)
