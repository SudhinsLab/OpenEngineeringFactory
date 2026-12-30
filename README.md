# OpenEngineeringFactory (OEF)

OEF helps one person coordinate planning, implementation and review
across AI agents. The operator decides which changes to accept.

[Explore the multi-agent architecture](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/architecture) · [Run the workflow](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/architecture/docs/guide.md) · [Project overview](.github/README.md)

## Clarify decisions when agents disagree

This directory contains OEF Clarify, the component that compares proposed
outputs against explicit requirements.

When two proposed changes disagree, would either work under every
interpretation of the ticket? Could a small change satisfy both? If the
choice still matters, which question should the owner answer first?

Clarify compares bounded JSON observations locally. It works with drafts
from people or different coding assistants. The owner defines the rules
and supplies the evidence. No model, account, network or installation is
required. It never runs the submitted changes, grants approval or merges.

OpenEngineeringFactory is under active development. The
[Clarify 0.5.0-rc.1 release](https://github.com/SudhinsLab/OpenEngineeringFactory/tree/v0.5.0-rc.1)
records one completed research milestone from 17 December 2026.
Read the [final technical report](TECHNICAL_REPORT.md) for experiments
and negative results, and the [release record](RELEASE.md) for verification.
There is no independent verdict on this candidate or measured improvement
in agent reliability, productivity or coordination time.

## Try it in a minute

Use Python 3.9 or later. Run these commands from the extracted directory
in a POSIX shell. Use a fresh private directory for outputs.

```sh
d=starter/clarify/image
work=$(mktemp -d)
preview_case() {
    python3 -Es clarify.py "$d/contract.json" "$d/base.json" web="$d/web.json" print="$d/print.json" "$@"
}
preview_case > "$work/report.json"
preview_case --verify "$work/report.json" --summary
preview_case --draft > "$work/shared.json"
preview_case shared="$work/shared.json" --summary
```

The example is fictional. Two clients accept different image settings.
Neither submitted configuration works for both. The smallest shared
revision keeps the print draft's width and PNG format and enables alpha.
The recomputed result lists the new configuration for review. After owner review, `preview_case --verify "$work/report.json" --hint`
projects field names and a candidate label. Review this locally before
sharing. Even one field name may reveal a decision.

## When the owner must decide

In a rounding task, the available rules disagree about half cents.
A second question about refunds is irrelevant to the two outputs.
This example simulates an owner choosing half-up.

```sh
d=starter/clarify
work=$(mktemp -d)
rounding_case() {
    python3 -Es clarify.py "$d/report.json" "$d/base.json" even="$d/even.json" up="$d/up.json" "$@"
}
rounding_case > "$work/prior.json"
rounding_case --verify "$work/prior.json" --summary
rounding_case --verify "$work/prior.json" --respond yes > "$work/answers.json"
rounding_case --answers "$work/answers.json" --summary
```

Stop if neither answer captures the requirement. Revise the rules and
start again. Use fresh output filenames. Shell redirection can truncate
an input before the program starts.

## Embed the library

With this directory on the trusted Python import path:

```python
import json
from pathlib import Path
from clarify import evaluate

folder = Path("starter/clarify/image")
report = json.loads(evaluate(
    (folder / "contract.json").read_bytes(),
    (folder / "base.json").read_bytes(),
    {k: (folder / (k + ".json")).read_bytes() for k in ("web", "print")}
))
assert report["common_output"]["target"] == {"alpha": True}
```

A successful call or a review outcome never authorizes release. Use
only evidence collected by an independent trusted evaluator for code.
See [Protocol and migration](ARCHITECTURE.md) for answers and records.

## Audit and use

- [Architecture and contract](ARCHITECTURE.md) covers the algorithm,
  field rules, report, constraints and migration.
- [Evidence and limitations](EVIDENCE.md) explains the finite experiments
  and prior work. There is no claim of measured human savings.
- [Security and review](SECURITY.md) explains trust assumptions, private
  output and contribution guidance.

Run `python3 -Es -m unittest -v test_distribution` from this directory.
SHA256SUMS covers the 19 standalone component files in this checkout.
The GitHub project overview is separate. Use the tagged files and their
own manifest when reproducing the original release.
On macOS run `shasum -a 256 -c SHA256SUMS`. On Linux use
`sha256sum -c SHA256SUMS`. Check the external archive digest separately.

The standalone component includes original code, documentation and synthetic
fixtures. The Python interpreter is an external prerequisite. No
third-party packages are bundled. See the [attribution record](NOTICE). The standalone distribution is licensed under
[Apache-2.0](LICENSE). See [CHANGELOG.md](CHANGELOG.md).
