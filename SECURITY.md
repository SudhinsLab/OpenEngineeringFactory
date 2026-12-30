# OpenEngineeringFactory · Security policy

The guidance below covers the standalone Clarify component. For the
agent handoff and Git workflow, see the [architecture security policy](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/architecture/SECURITY.md).

## Private reporting

Use **Security → Advisories → Report a vulnerability** in the official
GitHub repository that distributes OEF Clarify. See the
[GitHub reporting instructions](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately).
Provide the affected version, digest, impact and a minimal synthetic
reproducer. Never put sensitive details in an issue, pull request or
public discussion. If the private button is unavailable, ask the
maintainer to enable private reporting without disclosing any findings.
For a privately supplied review copy, use the existing private channel.

## Trust assumptions

Clarify assumes a trusted operator, Python installation, working
directory, storage and invocation. Inputs are staged immutable data for
the duration of a run. Keep candidate programs, test collection and
review files separate. The CLI has no sandbox or authenticated store.
Never run it inside a worker-controlled checkout or use it for automatic
release decisions.

|Failure|Mitigation and residual risk|
|---|---|
|A worker invents observations|Collect evidence externally under a trusted evaluator. This program cannot establish who produced the observations.|
|Operator files change|Recompute with --verify against a separately retained record. Anyone who controls both inputs and record can substitute both. Scope hashes provide no signature, freshness or rollback protection.|
|File substitution or malicious input|Stage regular files on trusted storage. Final-component symlinks are refused. Parent paths, hard links and concurrent changes are outside protection. Input limits do not provide OS resource isolation.|
|A rule or interpretation is missing|Use an external owner checklist, independent examples and negative tests. The program can accept incomplete models for review.|
|Private feedback leaks|Keep reports, summaries, scopes, targets and answers private. Even field names and digests can reveal values by inference. Review every hint and restrict repeated queries.|
|An output becomes an instruction|Treat every output as data. Never execute it, apply it blindly or rely on exit zero to authorize a change.|

For independent review, construct fresh tasks before looking at expected
outcomes. Include a rule shared by two fields, a deliberate dependency
omission, two indistinguishable policies and a stale candidate. Compare
against a checklist and a direct table intersection. Record setup effort
and every incorrect recommendation. Submit changes with a minimal
synthetic reproducer and a failing regression test. Share sensitive
findings privately with the distributing maintainer. Keep private user
data, personal identifiers, credentials and real owner reports out of
public issues and fixtures.

## Owner checks and support policy

Before interpreting the result, check the following.

1. Confirm all plausible interpretations and coupled fields with the owner.
   Keep mandatory consent outside the editable rules.
2. Verify original artifact hashes and measurement record origin separately.
   Reject a missing record whenever external observations are required.
3. Inspect the proposed edits for risk. One change to a critical field may
   be worse than two clerical changes. Field count assigns no safety weight.
4. Review the report before requesting a hint. Review the exact projection
   before sharing. A caller can replay repeatedly. Disable feedback or
   enforce query limits externally when inference matters.

Active development has ended. The only version in scope for private
reports is 0.5.0-rc.1. No response deadline, ongoing maintenance or
patch schedule is promised. Earlier prototypes are outside this scope.
The test environment was macOS arm64, CPython 3.9.6 and POSIX sh.
Compatibility on other systems is unverified.
