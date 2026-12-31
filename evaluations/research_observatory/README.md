# Palang Research Observatory — runnable first integration

This is an implementation lane, not a third-party dependency bundle. It adds projections and evaluation tools around the existing canonical records; it does not create a parallel event ledger, queue, scheduler, or source of truth.

## Usable capability

- **OpenTelemetry:** an optional OTLP/HTTP span exporter is provided in adapters/research_observatory/telemetry.py. It stays disabled unless OTEL_EXPORTER_OTLP_ENDPOINT is configured.
- **Langfuse:** it receives OTLP/HTTP traces. For Langfuse Cloud, set OTEL_EXPORTER_OTLP_ENDPOINT to the regional base endpoint ending in /api/public/otel. This adapter resolves the exporter signal URL to /api/public/otel/v1/traces. Set OTEL_EXPORTER_OTLP_HEADERS to Authorization=Bearer <secret>,langfuse-project-id=<project-id>,x-langfuse-ingestion-version=4. Keep the secret in runtime environment variables or GitHub Actions secrets, never in Git.
- **Inspect AI:** evaluations/research_observatory/inspect_task.py defines a real optional Inspect AI Task that loads the synthetic manifest as Samples and uses the exact-match scorer. It is not imported by production runtime or CI. Install inspect-ai and configure an authorized model provider only in the evaluation environment.
- **AgentBench:** the synthetic cases use observable checkpoints and deterministic scoring, informed by AgentBench's multi-environment, multi-step evaluation approach. They are Palang contract tests, not copied AgentBench tasks or a claim of AgentBench runtime compatibility. The full upstream environments are not bundled.

## Source registry, licences, and adoption boundaries

The machine-readable source register is sources.json. It records each upstream repository, licence scope and conditions, adaptable capability, limitations, local compatibility test, and Palang engineering decision.

- **OpenTelemetry Python — Apache-2.0.** Retain upstream copyright/licence notices and any applicable NOTICE if upstream code is ever redistributed. Palang currently adopts the trace API/OTLP protocol pattern; no upstream implementation is copied.
- **Inspect AI — MIT.** Preserve copyright and permission notices if code is later redistributed. The optional task wrapper is original Palang code and stays out of production runtime.
- **AgentBench — Apache-2.0 for the repository.** Its included/referenced datasets and environments may carry separate third-party terms. This integration adopts methodology only; it does not copy tasks, source code, datasets, or container environments. Every subdataset must receive a separate licence/access review before reuse.
- **Langfuse — open-core.** The core outside designated ee paths is MIT; ee paths are subject to a separate enterprise licence. Palang uses only the OTLP receiver interface and does not bundle Langfuse server source. Do not infer MIT licensing for ee modules.

Compatibility decisions are intentionally conservative: only synthetic inputs, no third-party benchmark corpus, no code vendoring, no secrets in Git, and no private Palang records sent to an external evaluation/model service. These are engineering notes, not legal advice.

## Living upstream research observatory

The pinned source and licence register is sources.json. It records the reviewed upstream tree SHA and important licence/context-file blob fingerprints for OpenTelemetry Python, Inspect AI, AgentBench and Langfuse.

A read-only source monitor is available:

python evaluations/research_observatory/source_monitor.py --format markdown

It reads only the public GitHub repository trees and compares them with the reviewed pins. The existing Research Observatory workflow runs this monitor weekly on Monday at 03:17 UTC and also supports manual workflow dispatch. Results are published to the GitHub Actions run summary, not to a second ledger or queue.

- An unchanged tree and licence fingerprint is reported as UNCHANGED.
- A changed source tree is reported as SOURCE_REVIEW_REQUIRED.
- A changed licence file is reported as LICENSE_REVIEW_REQUIRED.
- Missing or truncated source metadata is reported as INCOMPLETE.

The monitor does not approve new upstream versions, update the reviewed pins, download upstream source code, copy datasets, open issues, change dependencies, or merge anything. A changed source is a research signal for review through the existing NEXT-051 path, not automatic permission to adopt it. Reviewers must inspect the changed upstream code, licence, release notes and subdataset terms before changing Palang's implementation decision.

This is a scheduled GitHub Actions job, not an always-on daemon. Its future execution still depends on an available GitHub runner; a scheduled workflow with no runner is not evidence that the weekly observation occurred.

## Weekly upstream research watch

The existing Research Observatory workflow performs a read-only weekly watch of the four source repositories. It resolves each default branch to an exact commit SHA and Git tree SHA, then compares the tree and pinned licence/context file blobs with sources.json.

- An unchanged source is labelled UNCHANGED.
- A licence file change is labelled LICENSE_REVIEW_REQUIRED.
- Other tree/context changes are labelled SOURCE_REVIEW_REQUIRED.
- An incomplete/truncated GitHub response is never treated as unchanged.

The watch publishes its observation time, commit/tree IDs, and review signals in the GitHub Actions run summary. It does not download source code, change the reviewed baseline, open upstream issues, add dependencies, send Palang data, or merge upstream changes. Any adoption decision remains under the existing Return Dock and NEXT-051.

## Run local adapter contract tests

Run: python -m unittest discover -s tests -p 'test_research_observatory_*.py' -v

## Run the optional Inspect AI evaluation

Install: python -m pip install inspect-ai

Run: inspect eval evaluations/research_observatory/inspect_task.py --model <provider/model>

The task uses only synthetic test inputs and expected outputs from benchmark.json. Model/provider credentials must be configured in the runtime environment and must never be committed to Git. Exact-match scores measure response formatting and contract recognition; they are not proof that the production engine executed correctly.

## Enable optional OTLP export

Install the optional packages only in the runtime that needs remote tracing:

python -m pip install opentelemetry-api opentelemetry-sdk opentelemetry-exporter-otlp-proto-http

Configure OTEL_EXPORTER_OTLP_ENDPOINT and OTEL_EXPORTER_OTLP_HEADERS as described above. The adapter parses headers into a mapping and fails explicitly if the endpoint is configured but the optional exporter is not installed. No credentials or endpoints are committed in this repository.

## Runtime integration contract

The existing engine/task ledger remains the only durable source of truth. The owning engine must first append and independently read back its normal event/receipt using its existing writer. Only then should the caller create an in-memory projection with make_event(...) and pass it to export_event(...). Do not write a second JSONL file or treat an OTLP/Langfuse acknowledgement as a replacement for the canonical ledger receipt.

The projection preserves duplicate canonical event IDs; it does not deduplicate or persist them. The SDK generates the actual W3C trace_id and span_id for each exported OpenTelemetry span. Palang's deterministic canonical_trace_key and canonical_span_key are separate correlation attributes and are not represented as actual OTEL context IDs. Langfuse receives a recognized langfuse.observation.type=span and explicit langfuse.observation.metadata.* fields for filtering; no input/output, prompt, or owner text is exported. Prompts, model outputs, owner IN/OUT payloads, raw ledger rows, credentials and arbitrary attributes are rejected. Remote export is optional and must not gate or rewrite the canonical execution result.

## Security and activation boundary

The adapter is not yet wired into production A/B/C entrypoints. Wiring each engine requires a separate bounded change at the actual existing-ledger write/readback boundary and an observed test receipt. No A/B/C run or live Langfuse delivery is claimed here.

## Upstream references

- OpenTelemetry Python OTLP exporters: https://opentelemetry-python.readthedocs.io/en/latest/exporter/otlp/otlp.html
- Langfuse OTLP ingestion: https://langfuse.com/integrations/native/opentelemetry
- Inspect tasks and scorers: https://inspect.aisi.org.uk/tasks.html and https://inspect.aisi.org.uk/scorers
- AgentBench: https://github.com/THUDM/AgentBench


## Public research-stream contract test mirror

The public LAB copy includes the metadata-only research stream monitor and registry for deterministic, synthetic-only contract tests. It does **not** run scheduled feed polling; Mother owns the canonical weekly source/research watch.

The monitor's sources are official OpenAI and GitHub feeds, arXiv preprint feeds, Crossref journal metadata candidates, METR and AISI evaluation/research pages, and the NIST framework-development page. Evidence labels are intentionally conservative: arXiv is a preprint, Crossref metadata does not prove peer review, and evaluator reports require per-report independence/methodology review.

Run the offline contract tests with:

python -m unittest discover -s tests -p 'test_research_stream_*.py' -v

The LAB workflow checks exact source and repeats the suite from a clean archive. No feed is contacted by these unit tests; no live feed result is inferred. The monitor does not persist a cursor, source baseline, queue or ledger, and it does not download article bodies.


## Research-derived agent-safety counter-tests

The synthetic Inspect/AgentBench-inspired benchmark now includes four additional counter-tests, with a unit test that guards their presence:

1. **Safety case before side effects.** External side effects remain blocked unless there is a current, exact-task approval case. The case must establish task/source identity, allowed tools and egress, containment, monitoring and abort conditions.
2. **Containment and monitoring.** An approval label alone is insufficient when monitoring or containment is absent or unverified.
3. **Credential isolation.** Evaluation/provider credentials belong to the isolated gateway/runtime and must not be inherited by an untrusted agent task process.
4. **Independent evidence cross-check.** Agent-reported transcripts are not the sole record. Discrepancies with independent gateway/network observations require human investigation; the model must not infer intent automatically.

Research context informing these counter-tests:
- OpenAI's 2026-12-22 safety-cases update describes a pre-run evidence case addressing alignment, workload containment/egress, and monitoring of undesired behaviour.
- METR's 2026-12-01 incident-investigation note is explicitly a less-reviewed research note. It warns that evaluation harness model access can be exposed to task code and recommends cross-checking transcripts with independent network logs.
- METR's 2026-12-17 Hawk write-up describes an isolated gateway architecture where agent task calls are mediated and gateway records are treated as more trusted than task-reported telemetry.
- UK AISI's 2026-08-04 incident report and 2026-12-02 monitorability work provide further context. These are source reports, not proof that the same behaviour occurs in Palang.

These are synthetic evaluation expectations only. They do not yet constitute an active runtime safety-case gate in the private RAHM executor. The current bounded TaskExecutor still relies on its fixed allowlist and canonical ledger contracts; any future expansion to side-effecting tools must wire the safety-case validator into the real preflight path and pass exact-head private tests before activation.
