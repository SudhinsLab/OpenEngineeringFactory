# Public source manifest and decision matrix

Inspected 2026-12-17. Unless dated or tagged below, these are moving web
snapshots with publication date and commit unresolved. License labels are
repository indications, not clearance for reuse. U means rights not established.
No source was vendored. Links are the evidence, not a local mirror. Inspection
depth is explicit. Stop after a design choice has a credible alternative and
a condition for revisiting it.

|Source and type|Mechanism inspected|Decision now and evidence that would change it|
|---|---|---|
|[OpenAI, Harness engineering](https://openai.com/index/harness-engineering/) 2026-02-11, engineering account, U|Mechanical architectural checks, knowledge linting|Enforce state transitions. Add broader lint if documentation drift appears.|
|[Anthropic, Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) 2025-11-26, engineering account, U|Progress files and Git log for session continuity|Persist history. Add session summaries if resumption still requires transcript access.|
|[StrongDM Attractor](https://github.com/strongdm/attractor/blob/main/attractor-spec.md) main, specification, Apache-2.0|DOT workflow graph|A fixed transition function suffices until branching tasks need composition.|
|[OpenAI Symphony](https://github.com/openai/symphony/blob/main/SPEC.md) main, specification, Apache-2.0|Per-issue workspaces and retry reconciliation|Adopt one state directory per task. Revisit dispatch when queues compete. Implementation retrieval inconclusive.|
|[Gas Town](https://github.com/gastownhall/gastown) and [Gas City](https://github.com/gastownhall/gascity), project descriptions, MIT each|Persistent work tracking and orchestration SDK with additional service dependencies|Avoid mandatory runtime until parallel throughput outweighs setup. No performance comparison.|
|[AGENTS.md](https://agents.md/) convention and [Agent Skills](https://agentskills.io/specification) format, U|Project directions versus packaged instructions and metadata|Ship simple instructions. Package reusable training only after repetition. Neither authorizes writes.|
|[ACP overview](https://agentclientprotocol.com/protocol/overview) protocol, U|JSON-RPC messages|Use portable files until interactive cancellation or streaming is needed. No ACP compatibility claim.|
|[in-toto](https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias) USENIX Security 2019, peer-reviewed, abstract and metadata, U|Supply chain integrity across actors|Local receipts depend on filesystem trust. Require authenticated attestations before crossing trust domains. No implementation audit.|
|[SLSA provenance](https://slsa.dev/spec/v1.1/provenance) v1.1 specification, U|Association of outputs with build context|Bind task, inputs and result. Adopt interoperable provenance before distribution.|
|[SWE-bench](https://arxiv.org/abs/2310.06770) preprint v3 2024-11-11 abstract, U, and [grading implementation](https://raw.githubusercontent.com/SWE-bench/SWE-bench/main/swebench/harness/grading.py) main, [MIT repo](https://github.com/SWE-bench/SWE-bench)|Inspected get_eval_tests_report and fail-to-pass / pass-to-pass computations. New success and preservation are distinct signals.|Exercise both. Use a larger issue harness when a sandbox and live budget exist.|

The dated snapshots do not pin remote bytes. Resolve upstream revisions and
rights before integrating any external implementation. Vendor narratives and
project descriptions provide design leads, not comparative reliability evidence.

## Later additions · inspected 2026-12-17

|Source, version and inspection|Decision and condition for revision|
|---|---|
|[Cemri et al., Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657v3), v3 2025-10-26, preprint abstract, U|Treat coordination as a possible failure source. Score lost previously correct cases. Expand to trace taxonomy if failed trials accumulate.|
|[Kim et al., Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296v3), v3 2026-04-08, preprint abstract, U|Avoid a universal role count. Change defaults only on matched task-specific gains. No imported performance estimates.|
|[W3C PROV-DM](https://www.w3.org/TR/prov-dm/), Recommendation 2013-04-30, conceptual model, U|Separate artifacts, activities and actors. Use fields and references now. Add a conformant graph export if downstream audit tools require one.|
|[A2A specification](https://a2a-protocol.org/v0.3.0/specification/) v0.3.0, contextId examples, publication date unresolved, U|Keep run and task identity distinct. A broker could map them to protocol context and task. No wire compatibility. Add transport when remote delivery is necessary.|
|[mini-SWE-agent](https://github.com/SWE-agent/mini-swe-agent), MIT repository, [default.py](https://raw.githubusercontent.com/SWE-agent/mini-swe-agent/main/src/minisweagent/agents/default.py) main snapshot, date and commit unresolved|Inspected run, step, cost and step guards, trajectory save. Leave provider cost guards to runtime adapters. Use the existing runtime when tool trajectories or enforceable provider budgets become necessary.|

No third-party implementation or benchmark data was copied. The review
covered source excerpts and abstract-level evidence, not full replications.
