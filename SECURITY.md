# Security policy

## Report a vulnerability

Use **Security → Advisories → Report a vulnerability** in this repository. See
[GitHub's instructions](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately).
Include the version, the impact and a small synthetic example. Do not put
sensitive details in an issue or pull request. If the button is missing, open an
issue that asks for a private channel and says nothing about the finding.

The latest preview is in scope. There is no guaranteed response time. For
`clarify/` see also its own [security notes](clarify/SECURITY.md). This file
takes precedence for reporting.

## What you must trust

OEF assumes a trusted operator, checkout, Python, Git and local file system. Run
it from a location no agent can write to. An agent that runs under your own user
account can change any state, key or Git reference. File permissions do not help
against the same account.

OEF does not provide a sandbox. For work you do not trust, give the agent a
separate account, virtual machine or host and pass files through a channel you
control. This stronger setup has not been tested by the project.

|Risk|What OEF does|What remains|
|---|---|---|
|Instructions hidden in data|Runs no commands from replies and validates every field|A person or a later agent can still be misled|
|Changed files or stale work|Checks parent, paths, file modes, digests and state binding|A compromised verifier can lie|
|Concurrent change to main|Compares the expected old value before advancing|Anyone with repository access can bypass OEF|
|Replaced signing key|Requires the public key from outside the state|A compromised host or key source defeats this|
|Hostile SQL|Limits functions, reads and steps in an in-memory database|No limit on memory or native library bugs|
|Leaked secrets|Uploads nothing|No secret detection. Review packets before you share them|

A signature shows that a key approved exact bytes. It does not prove that a
person was present, that the review was independent or that the result is correct.
Do not use OEF as the only control for consequential changes.
