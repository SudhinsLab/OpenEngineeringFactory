# OpenEngineeringFactory · Clarify decision model

[OEF's multi-agent workflow](https://github.com/SudhinsLab/OpenEngineeringFactory/blob/architecture/ARCHITECTURE.md)
covers role handoffs, verification and human approval. This document
describes the separate decision model for comparing JSON observations.

Version 0.5.0-rc.1 · Decision report oef-clarify-3 · 17 December 2026

## Scope and trust boundary

Clarify answers a finite decision problem. It takes an owner-written
contract, a baseline and measured submissions. For a configuration, the
submitted data can be the artifact itself. For code, a trusted external
evaluator must first derive comparable observations under the same test
conditions. A proposed observation does not establish that a corresponding
program exists. Do not feed participant assertions into a release gate.

```mermaid
flowchart TD
    O["Owner contract and baseline"] --> V["Validate data and scope"]
    E["Staged observations"] --> V
    A["Prior owner answers"] --> V
    V --> M["Compare each interpretation"]
    M --> P["Plan questions for existing drafts"]
    M --> T["Find nearest shared output"]
    T --> C["Recheck every surviving policy"]
    P --> R["Private report"]
    C --> R
    R --> H["Owner review"]
    R --> F["Optional field hint"]
```

The CLI and evaluate byte API are the supported boundaries. One process, one invocation, no
persistent service. The operator owns the files. There is no integration
credential or model invocation. Collecting answers is optional. Replaying a
decision recomputes every derived result. Nothing modifies an input path.

|Boundary in clarify.py|Responsibility|Failure behavior|
|---|---|---|
|read, names, exact, atom|Parse bounded data, distinguish types and check names|Reject malformed input|
|compile_rules|Partition every observation into independent checks|Reject overlap, gaps, layout drift or partial tuples|
|analyze, violations|Bind scope and retain applicable interpretations, compare each submission with baseline|Reject stale or contradictory answers|
|plan, conflict|Route submitted options and exhibit disagreement|Return blocked when no complete question strategy exists|
|shared_draft|Optimize proposed observations, then evaluate them again|List incompatible checks or stop on internal disagreement|
|main, worker_hint|Choose one output projection, optionally replay first|Reject a changed report, unavailable output or rollback emission|

## Wire contract

The `starter/clarify/image/contract.json` is a complete
input with a table. The `starter/clarify/report.json`
shows independent fields. JSON objects below have closed key sets except
for the named maps. All inputs are regular UTF-8 files. Duplicate keys,
floating point numbers, nonfinite constants and integer tokens longer
than 64 characters are rejected. Use integers for measured quantities
with a documented unit. Arrays preserve order. Nested objects compare as
whole values. Null is a value. Missing fields are invalid.

|Object|Required contents|
|---|---|
|Contract|task identifier, questions map, policies map|
|Questions|0–12 distinct identifiers mapped to nonblank strings of at most 256 characters|
|Policies|1–12 identifiers mapped to policy objects|
|Policy|answers and allow maps, optional tables map|
|Policy answers|One true or false for each question|
|Allow|Each independent field maps to 1–16 allowed values|
|Tables|Each named relation lists 1–64 unique allowed objects, each with the same 2–16 fields|
|Observations|Baseline and 1–12 named drafts share exactly 1–128 fields|
|Owner answers|scope string and answers map with a consistent subset of Boolean choices|

Identifiers use 1–64 ASCII letters, digits, dot, underscore or hyphen.
Use neutral names and distinguishable question texts. Every field occurs
exactly once per policy, either independently or inside one relation.
All policies have the same partition and relation names. Prefix @ names a
relation in the matrix. A relation contributes one check to the matrix,
while the repair distance counts its changed fields individually.
Dependencies spanning groups must be encoded together. Stop if that
exceeds the limits. Never flatten a relation to fit the format.

Input limit 65,536 bytes per file, replay report limit 2,097,152 bytes.
Each individual value is capped at 512 characters of canonical ASCII
JSON. Canonicalization uses Python json.dumps with sorted keys, ASCII
escaping, no whitespace between tokens and nonfinite numbers disabled.
No Unicode normalization is applied. Boolean true differs from integer 1.
This encoding is specific to this implementation.

## Decision procedure

For each remaining interpretation, calculate the set of submissions
passing every check. An empty set becomes the sole action rework, which
is unavailable to interpretations that already have a valid submission.
This prevents a trivial strategy that always returns rework.

1. If all rows share an action, list common submissions for review or
   return rework. Otherwise enumerate subsets in increasing size and
   report the first subset with no common action. This is a minimum
   cardinality witness. It need not be unique.
2. Consider each yes/no question that splits the rows. Each costs one.
   A split costs one plus the larger child depth. Ignore splits that
   leave an unsolvable child. Choose minimum cost then lexical question
   ID. Every split reduces the number of rows. Induction therefore gives
   minimum worst-case depth for these questions and truthful answers.
3. With no valid split, return blocked and a conflicting subset with an
   identical answer pattern. No sequence of supplied questions can tell
   those interpretations apart. The optimization concerns submitted
   options only. It does not minimize operator time.

A memoized search visits at most 2^P subsets for P policies. Each checks
at most Q partitions. The minimum conflict search also enumerates subsets.
This exponential bound motivates the 12-policy limit. Membership tests
use finite sets. No model probabilities or external solver are required.

## Alternative drafts

For each independent check, intersect allowed tuples over the remaining
policies. An empty intersection precludes a common output. Otherwise,
for each candidate choose an allowed shared tuple minimizing the number
of differing fields in each block. Resolve ties by the ordered tuple of
canonical JSON tokens, with field names sorted. Choose the candidate
with fewest changes, breaking ties by identifier.

The disjoint partition makes total distance additive. Each block's
minimum is a lower bound for any solution. Combining the minimizers
attains their sum. Recompute all checks on the assembled draft before
returning it. This final pass uses the same predicate as scoring.
The separate tests enumerate possible outputs independently.

This objective gives equal weight to all top-level fields. It ignores
implementation effort, risk and business value. Never change a requirement
or an owner-reserved choice to make a suggestion pass. Model mandatory
consent outside the tool. A missing interpretation can yield a plausible
but unsuitable recommendation.

## Output and lifecycle

Default stdout is one private JSON object. The matrix lists fixed, lost
and remaining failed checks for every surviving policy and candidate.
Decision contains status, depth, question, candidates and conflict, with
prompt or indistinguishable witness when relevant. Depth is null if
blocked. Common_output lists incompatible checks or a candidate,
replacement count, changed values and a baseline equality flag.

|next_step|Meaning|
|---|---|
|inspect-draft|A nontrivial, nonrollback alternative exists. Inspect it before deciding whether to ask about the original submissions.|
|review|At least one supplied option satisfies all remaining checks. Check external requirements independently.|
|ask|Answer a decision-relevant question for the submitted options.|
|rework|None of the current submissions satisfies any surviving policy.|
|blocked|Refine the contract, add a question or supply other drafts.|

A common output can still exist when submitted options are blocked.
The report retains both results. A baseline-equivalent suggestion never
overrides the submitted decision. The tool refuses to emit a baseline
through --draft. A submitted option may itself equal the baseline.

Scope is the SHA-256 digest of canonical JSON for the following ordered
array. Each entry is a complete JSON value.

1. Literal string oef-clarify-3 and then the task identifier.
2. Question map and then the map from question ID to policy ID to Boolean.
3. Normalized rules keyed by policy and check name. Each check is an
   array containing its sorted field names and the sorted unique tuples
   of canonical value strings in that field order. A scalar rule uses
   one-element tuples. Relation names carry the @ prefix.
4. Baseline observation object and then record context or null.

Sorting uses lexical token order. Allowed-list permutations, duplicate
allowed scalars and relation row permutations do not affect scope.
Duplicate table rows remain invalid. Nested value arrays retain order.
The contract is deliberately sensitive to wording, labels and the
partition of fields. It is not a general equivalence checker.

Evidence maps names
to SHA-256 of canonical candidate observations. The private report includes
format, scope, task, evidence and answers. --verify requires canonical
equality to a freshly computed report. --respond also needs a pending
question and verified report, and writes the new answer set to stdout.
For subsequent answers supply the current --answers on both invocations.
A candidate retry preserves owner answers under the same scope but requires
a new report. A change to interpretation, baseline or task invalidates the
answers. Use fresh task identifiers for unrelated work.

--summary is for private reading. --draft returns a complete JSON object
within the file limit. --hint requires --verify and returns only format oef-fields-2,
candidate label and reconsider field names when inspect-draft applies. Neither
output is an executable instruction. Successful computation exits zero,
including blocked and rework. Errors exit nonzero. There is no approved
status. Never use process success as acceptance.

## Compatibility and decisions

The previous experimental independent-field contracts remain readable.
Version 3 changes the answer scope and report format. Regenerate reports
and obtain new answers. Do not rewrite old scope hashes. The preview
keeps one portable Python file to avoid installation and hidden service
dependencies. A separate evaluator, storage broker and release authority
can evolve independently. Arbitrary code execution, mutable workflow
state and automatic project writes are deliberately outside this module.


## Measurement boundary

The public Python call is
`evaluate(contract, baseline, candidates, *, answers=None, record=None)`.
Every document is UTF-8 bytes. Candidates is a dict of identifiers to
document bytes. Return value is canonical report bytes without a newline.
Invalid inputs raise ValueError. Internal functions taking parsed objects
are outside this contract. CLI output adds a newline.

An optional --record or record parameter takes an object with exactly
task, evaluator, version, environment, base and candidates. Evaluator,
version and environment are 1–128 character ASCII identifiers using the
same alphabet as field names. Task must match. Base and each entry in
candidates consist of artifact and observation, both lowercase SHA-256
hex. Candidate names must match exactly. Artifact hashes identify the
original raw input files. Observation hashes identify the corresponding
canonical JSON observations. A trusted evaluator must verify actual
artifact bytes and retain its record separately.

The CLI checks observation hashes and artifact digest syntax. It never
reads original programs. Record context is the record minus candidates.
Changing the evaluator, its version, environment or baseline invalidates
answers. Candidate retries require a fresh report. The report field
record_sha256 covers the entire canonical record or is null when absent.
A caller requiring provenance must require a record and validate its
issuer independently. A matching record alone cannot prove authenticity.
See test_csv_measurement for two differently encoded files with identical
observations and test_observation_binding_and_limits for substitution.
