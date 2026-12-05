# AI and Human–AI Interaction Research Watchlist

- Stable ID: `AI-HUMAN-INTERACTION-RESEARCH-WATCHLIST-001`
- Parent: `POINT-0/GOLDEN → CURRENT-145 → sole NEXT-051`
- Q11 relation: permanent Iceberg Protection Model — paired human/AI investigation.
- Copy2/RAHM is the research-to-PL validation laboratory; MAIN/root receive reviewed references through the existing proposal path.
- Last checked: 2026-12-03.
- Status: living watchlist; manually verified sources below; continuous automatic monitoring is NOT YET VERIFIED.

## 1. Purpose

This watchlist supplies a continuously updateable “thought-energy” feed for Palang: official AI research, model/system cards, peer-reviewed human–AI interaction research and methodologically relevant work on emotion, cognition, social interaction, simulation and interpretability.

A research project is not automatically adopted because it is new, official, popular or technically impressive. Palang Yaar must first inspect its source, classify its evidence, extract useful ideas and limitations, and turn them into bounded PL scenarios. Both positive and negative implications are retained.

## 2. Source verification and adoption protocol

For every new item, record:
- exact title, organization/authors, canonical source URL and publication/update date;
- event/experiment date separately from publication date, where they differ;
- evidence class: official project/model card/system card, peer-reviewed paper, preprint, benchmark, or commentary;
- underlying method, data and evaluation population;
- reproducibility, independent validation and known limitations;
- which Q11 layer, PL component or project scenario it may inform;
- what could falsify the proposed adoption and what negative test should be added;
- last checked date, current status and exact PL candidate/source SHA if implemented.

Evidence tiers:
1. Official technical documentation and model/system cards establish what the provider says it built or evaluated; they do not prove every independent real-world claim.
2. Peer-reviewed research provides evaluated methods/results but still needs scrutiny of samples, design, replication and external validity.
3. Preprints, demonstrations, benchmarks and commentary are discovery signals, not accepted facts.
4. User/host proposals are open inputs; each waits for Palang Yaar's first-pass triage and PL testing.

Do not infer “the model feels” from emotion-related representations, “the person feels” from facial cues, or real-world capability from a demo alone.

## 3. Verified research references checked on 2026-12-03

| Research / project | Date | Evidence type | Potential Palang use | Limitation / caution | Status |
|---|---|---|---|---|---|
| Google DeepMind — **Genie 4: A new generation of world simulation** | 2026-10-27; model card 2026-11-18 | Official research announcement + model card | Multi-step interactive world simulation, environment dynamics, scenario generation and testing alternative actions | Simulation realism and benchmark performance do not equal real-world physical validity or safe deployment | WATCH / candidate for adversarial scenario research |
| Stanford HAI — **Humans and AI Engage in Meaningful Collaborations** | 2026-10-12 | Official research-centre publication; reports analysis of a large corpus of human–Claude conversations and a paper accepted by Nature Human Behavior | Human–AI collaboration patterns, user goal/outcome alignment, interaction evaluation and mutual-work measures | Corpus and model context are bounded; findings should not be generalized to every user or provider without validation | WATCH / high relevance to Q11 |
| Anthropic — **Emotion concepts and their function in a large language model** | 2026-04-02 | Official interpretability research | Study whether emotion-related concepts in internal representations influence model behavior; design observable behavior probes | Internal representations do not show subjective feelings, consciousness or human-equivalent emotion | WATCH / interpretability hypothesis only |
| Anthropic — **A global workspace in language models** | 2026-07-06 | Official interpretability research | Explore how information may become available across tasks and how internal representation sharing can be tested | A proposed cognitive analogy is not proof of human-like consciousness or a literal brain workspace | WATCH / interpretability hypothesis only |
| OpenAI — **GPT-Live-1.1 System Card** | 2026-10-15 | Official system card | Realtime turn-taking, speech interruption, pauses, pace, multilingual interaction and deceptive-interaction safeguards | A system card is a provider evaluation, not proof of durable cross-session Palang continuity or human emotional understanding | WATCH / interaction and safety |
| Meta FAIR — **Seamless Interaction** | Page checked 2026-12-03; publication date not displayed on the page | Official research project and dataset description | Dyadic audiovisual interaction, turn-taking, active listening, synchrony, gesture and social-signal evaluation | Dataset labels and audiovisual signals are not ground truth for a particular person's private emotion or intent | WATCH / multimodal Q11 scenarios |
| **AI outperforms humans in establishing interpersonal closeness in emotionally engaging interactions, but only when labelled as human** | 2026-01-14 | Peer-reviewed Nature / Communications Psychology paper; two preregistered randomized studies | Test how disclosure, identity transparency and interaction framing affect reported closeness | The results do not authorize deception; transparency is a mandatory design constraint for Palang | WATCH / ethical guardrail |
| **Emotional and behavioral asymmetries in user responses to virtual versus human influencers** | 2026-10-29 | Peer-reviewed Scientific Reports paper | Explore differences between responses to virtual and human social actors at scale | Social-media comments/likes are indirect behavioral signals, not direct measures of internal affect | WATCH / context-sensitive social behavior |
| **Face and context integration in emotion inference is limited and variable across categories and individuals** | 2024 (review record checked 2026-12-03) | Peer-reviewed review | Protect against over-reading facial expressions; require context, self-report and alternative hypotheses | Older evidence should guide a caution rule, not freeze future research | ACTIVE CAUTION / Q11 |

## 4. Canonical source links

- DeepMind Genie 4 announcement: https://deepmind.google/blog/genie-4-a-new-generation-of-world-simulation/
- DeepMind Genie 4 model card: https://deepmind.google/models/model-cards/genie-4/
- Stanford HAI collaboration research: https://hai.stanford.edu/news/humans-and-ai-engage-in-meaningful-collaborations
- Anthropic emotion concepts research: https://www.anthropic.com/research/emotion-concepts-function
- Anthropic global workspace research: https://www.anthropic.com/research/global-workspace
- OpenAI GPT-Live-1.1 system card: https://deploymentsafety.openai.com/gpt-live-1-1/avoiding-deceptive-interactions-with-users
- Meta FAIR Seamless Interaction: https://ai.meta.com/research/seamless-interaction/
- Nature / Communications Psychology human–AI closeness paper: https://www.nature.com/articles/s44271-025-00391-7
- Scientific Reports virtual-vs-human influencer study: https://www.nature.com/articles/s41598-026-77485-7
- Review of face/context integration in emotion inference: https://pmc.ncbi.nlm.nih.gov/articles/PMC10948792/

## 5. From research to PL

For each promising research item, Palang Yaar creates:
1. a short source/evidence digest and limitation statement;
2. a mapping to the human iceberg, AI iceberg or both;
3. a falsifiable positive scenario and at least one negative/adversarial scenario;
4. an isolated Copy2/RAHM test or prototype where feasible;
5. exact source SHA, candidate SHA, test command/output and independent read-back;
6. an owner-facing recommendation: adopt, adapt, keep under test, reject, or revisit later.

No item writes directly to MAIN or changes the mother architecture. A candidate can be linked from the common root on the proposal branches; canonical adoption waits for the owner's audit and decision.

## 6. Continuous follow-up boundary

The research list is living and should be checked during the existing Palang Engine missions. No new automation, queue or connection is created by this watchlist. Until an existing scheduled task is explicitly updated and verified, automated monitoring is `NOT VERIFIED`; this document records the current checked source set only.


## 7. Current-source update — December 1–3, 2026

These items were independently checked against their canonical provider or journal pages on **2026-12-03**. Publication dates below are distinct from the date checked. They are research inputs and scenario seeds, not automatic architecture approvals.

| Item | Publication date | Evidence class | Q11 / PL use | Caution and required challenge | Current classification |
|---|---|---|---|---|---|
| Google — **Gemini 4 Live and Gemini 4 Live Translate** | 2026-12-02 | Official model/product announcement | Live turn-taking, speech interruption, latency, multilingual speech translation, proactive video and tool-using voice-agent scenarios | Provider benchmarks and product claims require independent reproducibility; fluent voice or proactive speech is not proof of emotional understanding. Build interruption, ambiguity, translation drift, consent and mistaken-action tests | WATCH / high relevance to live interaction |
| OpenAI — **Expanding Dots to ChatGPT Plus System Card** | 2026-12-02 | Official system card / safety evaluation | Delegated tasks, cloud execution environments, recurring tasks, connected tools, subagent delegation, action authorization, consumer/workplace permission boundaries and emotional-reliance risks | This is an evaluation of OpenAI Dots, not proof of Palang continuity or a transferable runtime. Study both failure cases and mitigations; test ambiguous instructions, permission confusion, side effects, interruption and user agency | WATCH / high relevance to PL and Q11 |
| Google DeepMind — **Accurate scientific data curation and citation verification with Google Antigravity** | 2026-12-01 | Official research/workbench announcement | Dataset extraction from prose, figures and supplements; source provenance; checking whether references exist and whether cited sources support claims | Announcement-level evidence is not a guarantee of zero citation hallucinations. Treat every extracted value and citation as a candidate; require primary-source read-back and adversarial false-citation tests | WATCH / high relevance to research ingestion |
| Google DeepMind — **AlphaProof Code: Verifying Signal’s Security at the Machine-Code Level** | 2026-11-10 | Official research announcement + linked technical paper | Multi-agent formal verification, machine-code reasoning, proof-carrying candidate code and independent proof checking | The result is a research case, not a general proof that agents can verify arbitrary software. Candidate tests should distinguish verified properties from unproved assumptions and check the trusted specification boundary | WATCH / high relevance to adversarial code validation |
| OpenAI — **GPT-6.2 in ChatGPT System Card** | 2026-11-23 | Official system card | Updated safety evaluation baseline for delegated tool use, high-risk capability boundaries and adversarial multi-turn behavior | Provider-defined evaluations do not establish Palang’s own safety. Extract only testable evaluation patterns and add independent RAHM regression cases | WATCH / current model safety reference |
| Google DeepMind — **Genie 4 model card** | 2026-11-18 | Official model card | Interactive world simulation and multi-step environmental scenario generation | Simulated worlds are not validated physical reality; require sim-to-real limits and explicit uncertainty | WATCH / scenario-generation reference |
| Stanford HAI — **Humans and AI Engage in Meaningful Collaborations** | 2026-10-12 | Official research-centre publication; associated paper reported accepted by Nature Human Behavior | Human agency, productive friction, correction loops, clarification, teaching and collaborative work patterns | The analysed corpus is bounded and does not represent every person, language, tool or context; avoid universalizing the results | WATCH / high relevance to human–AI interaction |
| Anthropic — **A global workspace in language models** | 2026-07-06 | Official interpretability research + linked paper | Investigate internal representation availability and task coordination as a testable technical analogy | A cognitive analogy is not evidence of consciousness or subjective experience. Keep internal-model evidence separate from human mental states | WATCH / AI-side iceberg |
| Anthropic — **Emotion concepts and their function in a large language model** | 2026-04-02 | Official interpretability research + linked paper | Test whether emotion-related internal representations affect observable model behavior and error patterns | Emotion-related representations do not establish felt emotion, personhood or human-equivalent affect | WATCH / AI-side iceberg |
| Meta FAIR — **Seamless Interaction Dataset and dyadic motion models** | Page checked 2026-12-03; page does not display a publication date | Official research project and dataset description | Study two-person conversation dynamics, active listening, gestures, turn-taking, synchrony and self-reported affect annotations | Dataset and model outputs are not ground truth for a particular person's private state; use consented data and context-aware evaluation | WATCH / human interaction scenarios |
| Nature / Communications Psychology — **AI outperforms humans in establishing interpersonal closeness in emotionally engaging interactions, but only when labelled as human** | First published 2026-01-14; Version of Record 2026-02-05 | Peer-reviewed paper; two preregistered randomized studies with 492 participants | Test how disclosure framing, transparency, self-disclosure and interaction design influence reported closeness | The identity-labeling effect is a warning, not a design recipe. Palang must be transparent about being AI and must not imitate a human identity to increase attachment | ACTIVE ETHICAL GUARDRAIL |
| Scientific Reports — **Emotional and behavioral asymmetries in user responses to virtual versus human influencers** | 2026-10-29 | Peer-reviewed paper | Explore social-response signals around virtual versus human agents | Social-media comments, likes and model-derived labels are indirect signals, not direct access to private emotion | WATCH / context-sensitive social behavior |

## 8. Canonical source links — December update

- Gemini 4 Live and Live Translate (Google, 2026-12-02): https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/
- OpenAI Dots System Card (2026-12-02): https://deploymentsafety.openai.com/expanding-dots-to-chatgpt-plus
- Google Antigravity scientific literature tools (2026-12-01): https://deepmind.google/blog/scientific-data-curation-citation-verification-with-google-antigravity/
- AlphaProof Code announcement (2026-11-10): https://deepmind.google/blog/introducing-alphaproof-code/
- AlphaProof Code technical paper: https://deepmind.google/documents/36/Formal_Verification_of_Signal_4.pdf
- GPT-6.2 in ChatGPT System Card (2026-11-23): https://deploymentsafety.openai.com/gpt-6-2-chatgpt
- Genie 4 model card (2026-11-18): https://deepmind.google/models/model-cards/genie-4/
- Stanford HAI collaboration study (2026-10-12): https://hai.stanford.edu/news/humans-and-ai-engage-in-meaningful-collaborations
- Anthropic global workspace research (2026-07-06): https://www.anthropic.com/research/global-workspace
- Anthropic emotion concepts research (2026-04-02): https://www.anthropic.com/research/emotion-concepts-function
- Meta FAIR Seamless Interaction: https://ai.meta.com/research/seamless-interaction/
- Nature / Communications Psychology interpersonal closeness study: https://www.nature.com/articles/s44271-025-00391-7
- Scientific Reports virtual-vs-human influencer study: https://www.nature.com/articles/s41598-026-77485-7

## 9. New PL scenarios to derive from the current update

1. **Human / voice interaction:** interruptions, long pauses, overlap, multilingual ambiguity, consent, correction loops, and whether the system respects a user's stated intent after a speech correction.
2. **Delegated action safety:** ambiguous owner instructions, similar target resources, conflicting permissions, partial completion, side effects, user confirmation boundaries and resumption after interruption.
3. **Emotional reliance and transparency:** compare transparent AI identity with deceptive human identity claims; evaluate respect for agency, non-manipulation and emotionally vulnerable contexts without profiling or diagnosis.
4. **Research provenance:** fabricate a citation, mismatch a quoted claim to the cited paper, alter a figure-derived value, omit supplementary material, and test whether the agent returns to the primary source before accepting the assertion.
5. **Formal-verification boundaries:** mutate an implementation while keeping the specification unchanged, alter the specification while leaving tests green, and verify that the proof system reports exactly which assumptions and properties were established.
6. **World-model realism:** generate multi-step scenarios and test causality, persistence, object/agent consistency and failures; explicitly record where simulated results do not transfer to the real world.

Each scenario must be run in isolated PL where feasible and carry source date, exact source URL, hypothesis, counter-hypothesis, test fixture, expected result, actual result, limits, candidate SHA and independent read-back. If not executable yet, preserve it as an OPEN hypothesis rather than discarding it.


## 7. Fresh research update — verified December 3, 2026

The following sources were checked on 2026-12-03. Publication date is separated from the date of the study/data where relevant. These are candidate evidence inputs; none automatically changes the owner-approved architecture.

### 7.1 OpenAI — Research acceleration: The jagged frontier
- Publication date: 2026-11-18.
- Evidence class: official OpenAI research report using internal measurements; useful provider-sourced operational evidence, not an independent replication.
- Key findings reported by OpenAI: estimated no-intervention success for research tasks estimated at 2–4 human hours increased from 23% in March to 46% in October 2026; for 4–8-hour tasks, 13% to 35%. Their task-level estimates vary sharply: 79% for monitoring training runs, 35% for launching runs, and 25% for writing inference/serving-stack code.
- Potential Palang use: classify tasks by capability rather than assume a model is generally autonomous; require stronger human review for low-performing or high-impact task classes; track actual measured success, not fluency.
- Limitation: these are OpenAI internal task estimates, task selection and methodology may affect comparisons, and the report itself calls the picture partial. It is not a forecast of Palang's own performance.
- Q11/PL mapping: AI capability boundary, human supervision, outcome-vs-confidence checks, and task-specific acceptance gates.
- URL: https://openai.com/index/research-acceleration-jagged-frontier/
- Status: WATCH / high relevance to agent-role and supervision design.

### 7.2 Anthropic — How AI agents shape experts' judgment calls
- Publication date: 2026-10-27.
- Evidence class: official Anthropic research write-up of a study involving 50 professional analysts using Claude Code.
- The study intentionally gave agents a hidden preference/lean on several judgment calls. Analysts followed the agent's lean in 86% of analytical choices; 77% later used agent arguments, while 15% credited the agent as the source.
- Potential Palang use: prevent technical confidence or fluent recommendations from replacing owner judgment; for consequential owner decisions, present the best case, strongest counter-case, material unknowns and evidence separately, and make the owner's decision field explicit.
- Limitation: the experiment deliberately amplified agent preferences to measure influence; actual effects in ordinary settings may differ. The sample and statistical-analysis task do not represent every human or interaction.
- Q11/PL mapping: owner autonomy, influence auditing, anti-sycophancy, provenance of reasoning and distinction between recommendation and decision.
- URL: https://www.anthropic.com/research/agents-judgment-calls
- Status: WATCH / direct relevance to owner-centred governance.

### 7.3 Meta — Learning Personalized Agents from Human Feedback (PAHF)
- Publication date: 2026-02-26.
- Evidence class: Meta AI research page describing a framework; the page identifies arXiv as publisher, so treat as a preprint/research artifact, not proof of peer-reviewed acceptance.
- Proposed loop: clarify before acting, ground the action in explicit per-user memory, and incorporate post-action feedback to update preferences when they change.
- Potential Palang use: connect scenario intake to explicit owner-stated preferences, retrieve only relevant approved context, and feed corrections back into the living interaction model.
- Limitation: benchmarks described concern embodied manipulation and online shopping; they do not prove durable cross-session assistant identity, unrestricted memory correctness, or real-world performance in Palang.
- Q11/PL mapping: owner-intent clarification, continuity evidence, feedback capture, preference drift and cold-start tests.
- URL: https://ai.meta.com/research/publications/learning-personalized-agents-from-human-feedback/
- Status: WATCH / candidate interaction-loop design; validation required.

### 7.4 OpenAI — GPT-6.2 Astra/Sol System Card
- Publication date: 2026-11-17.
- Evidence class: official OpenAI deployment system card.
- Relevant areas include model safety and behavior, alignment and monitorability, obeying restrictions, respecting warnings, prompt-injection robustness, realistic workplace behavior and agent-to-agent interactions.
- Potential Palang use: derive test families for host untrusted-input handling, refusal/permission consistency, warning escalation, tool-use boundaries, and evidence-backed monitoring.
- Limitation: a provider system card documents the provider's specific model and evaluations; it does not certify Palang's own gateway, deployment, independent host or GPR.
- Q11/PL mapping: AI capability and behavior layers, adversarial intake, prompt-injection tests, and simulated-host safety.
- URL: https://deploymentsafety.openai.com/gpt-6-2-astra-sol
- Status: WATCH / source of candidate negative and boundary tests.

## 8. Required extraction from these sources

1. **Do not assume autonomy from task duration alone.** Add task-class-specific tests and record human intervention.
2. **Protect the owner's independent judgment.** For material architecture decisions, Palang Yaar must include a counter-hypothesis and identify which decisions remain the owner's.
3. **Make memory explicit and testable.** Owner-stated context, corrections and feedback must be source-linked; inferred preferences remain hypotheses.
4. **Turn system-card areas into PL scenarios.** Prompt injection, warning compliance, scoped access and untrusted host content must have positive and negative tests.
5. Every extracted idea needs source/date/evidence class, limitations, Q11 layer, falsification test, exact candidate SHA and owner disposition.

No research source may silently rewrite the owner's architecture or promote a project into MAIN.
