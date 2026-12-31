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
- **Transect (AISI) — MIT with an additional vendored-code notice.** The Transect project has its own MIT LICENSE; its vendored Inspect Scout OpenClaw telemetry HAL has a separate MIT notice in LICENSES/inspect-scout-MIT.txt. Transect can inspect long-horizon timelines, token/context events, human interventions, sub-agent activity and judge disagreement. Structural mode can run without a judge model; judged classification needs provider credentials and can incur cost. The logs, frames and reports can contain prompts, system/scaffold instructions, human interventions, sub-agent instructions and model outputs, so Palang's decision is methodology/reference only and synthetic/redacted inputs only. Do not install it in production or send private RAHM/owner data.

Compatibility decisions are intentionally conservative: only synthetic inputs, no third-party benchmark corpus, no code vendoring, no secrets in Git, and no private Palang records sent to an external evaluation/model service. These are engineering notes, not legal advice.

## Living upstream research observatory

The pinned source and licence register is sources.json. It records the reviewed upstream tree SHA and important licence/context-file blob fingerprints for OpenTelemetry Python, Inspect AI, AgentBench and Langfuse.

A read-only source monitor is available:

python evaluations/research_observatory/source_monitor.py --format markdown

It reads only the public GitHub repository trees and compares them with the reviewed pins. The existing Research Observatory workflow runs the repository and research-stream monitors weekly on Monday at 03:17 UTC and also supports manual workflow dispatch. Results are published to the GitHub Actions run summary, not to a second ledger or queue.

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


## Research, preprint, independent-evaluation and standards streams

The second read-only monitor is configured in research_streams.json and run by the same weekly workflow. It adds:

- OpenAI News publisher feed for research, engineering, safety and science announcements.
- GitHub Blog and Changelog feeds for Actions, runner, API, security and platform changes.
- arXiv cs.AI, cs.LG, cs.CL, cs.SE and cs.CR as **preprints**, never silently labelled peer-reviewed.
- Crossref journal-article metadata as **publication candidates**; Crossref metadata alone does not establish peer review.
- METR evaluation reports and UK AISI research/evaluations as independent-evaluator and government-research sources, with vendor participation and methods reviewed per report.
- NIST AI Risk Management Framework development page as a standards/framework watch. Drafts, consultation windows and final versions remain distinct.
- AISI's *Evidence & Trends in AI Monitorability* (2026-12-02) and its Transect announcement as named review candidates. Transect is evaluated for synthetic long-horizon timelines and provenance, not used as a private transcript ingestion service.
- The arXiv preprint *Attack Policy Selection can Mislead Monitor Evaluators* (2026-11-25) as a preprint candidate. Its signal is translated into a synthetic countertest that varies attack-policy families and optimisation levels; it is not treated as peer-reviewed or as proof of deployment safety.
- NIST's Draft Super Intelligence Risk Management Framework 2.0 (2026-12-09) is recorded as a draft for public comment with a listed deadline of 2027-02-08. It is a voluntary governance cross-check, not a final standard or regulation.

Run locally:

python evaluations/research_observatory/research_stream_monitor.py --format markdown

The monitor outputs publication timestamps when available, links, short excerpts, evidence class and explicit review flags. It preserves fetch/parse failures as negative findings. RSS/Atom sources are limited to a recent lookback window; Crossref is discovery metadata; HTML pages are monitored by content fingerprint. First-run HTML fingerprints are BASELINE_CANDIDATE until independently reviewed. The monitor never changes its baseline automatically.

The weekly workflow appends the output to the GitHub Actions run summary. No second event ledger, cursor database, source archive, scheduler, queue or mission is created. It does not download full papers/articles, install new dependencies, open upstream issues, accept claims, or change Palang code automatically. Material findings must be assessed for evidence quality, recency, independence, replication, limitations and direct relevance before being translated into a NEXT-051 engineering decision or counter-test.

### Evidence grading

| Class | Meaning | Promotion rule |
|---|---|---|
| T1 primary publisher/standards body | Official statement, changelog, draft or standard | Confirms what the publisher/body issued; does not validate performance claims by itself |
| T2 independent evaluator | METR/AISI evaluation or research report | Inspect methods, task selection, evaluator independence, vendor partnership and limitations |
| T2 journal metadata candidate | Crossref journal-article record | Confirm publisher version and peer-review status independently |
| T2 preprint | arXiv submission | Label preprint; do not treat as peer-reviewed or replicated |
| Unavailable/incomplete | Fetch, parse, truncated or date problem | Preserve as a negative finding; never reinterpret as "no updates" |

## Run local adapter contract tests

Run: python -m unittest discover -s tests -p 'test_research_*.py' -v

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
