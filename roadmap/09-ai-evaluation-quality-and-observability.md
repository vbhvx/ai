# Chapter 09 — AI Evaluation, Quality, and Observability

[← Chapter 08 — Agent Execution, Sandboxing & Security](08-agent-execution-sandboxing-and-security.md) · [Roadmap Hub](README.md) · [Next: Chapter 10 — Inference Serving & GPU Systems →](10-inference-serving-and-gpu-systems.md)

> **Deep Reference:** [Section 09 Overview](../docs/09-ai-evaluation-quality-and-observability/README.md) · [09.1 Offline Evals & Judge](../docs/09-ai-evaluation-quality-and-observability/09.1-offline-evaluation-and-llm-as-a-judge.md) · [09.2 RAG & Agent Evals](../docs/09-ai-evaluation-quality-and-observability/09.2-rag-and-agent-trajectory-evaluation.md) · [09.3 Online & Observability](../docs/09-ai-evaluation-quality-and-observability/09.3-online-evaluation-and-ai-observability.md)

---

## Overview & Mental Model

Because LLM systems are stochastic, changing a prompt, chunk size, embedding model, or temperature can silently regress 20% of edge cases while looking fine on three manual spot checks. Evaluation and observability turn AI from "vibes-based engineering" into a **measurable feedback loop**.

- **Mental model:** Evaluation is a **continuous CI/CD + telemetry flywheel**. **Offline evals** (deterministic checks + calibrated LLM judges on golden slices) block bad prompt/model commits before deploy; **RAG & trajectory evals** separate *retrieval* failures from *reasoning* and *tool* failures; and **online observability** (OpenTelemetry spans + user signals + shadow runs) turns production surprises directly back into new golden regression cases.

```mermaid
flowchart LR
  Prod["Production Traces (OTel GenAI)"] --> Signals["Implicit/Explicit Signals & Drift"]
  Signals --> Curate["Error Clustering -> New Golden Cases"]
  Curate --> Offline["Offline Eval Suite (Code + Calibrated Judge)"]
  Offline -->|Pass CI Gate| Deploy["Shadow / Canary Rollout"]
  Offline -->|Fail Gate| Fix["Tune Prompt / Retrieval / Router"]
  Deploy --> Prod
```

---

## 09.1 Offline Evaluation and LLM-as-a-Judge

Deep reference: [09.1 Offline evaluation and LLM-as-a-judge](../docs/09-ai-evaluation-quality-and-observability/09.1-offline-evaluation-and-llm-as-a-judge.md)

### Golden datasets, stratified failure slices, and adversarial suites
- Build curated datasets (50–500+ cases per workflow) stratified across **happy paths**, **rare edge cases**, **unanswerable/abstention cases**, and **adversarial prompt injections**. Always isolate evaluation sets from few-shot examples (`01.4` zero leakage).

### Deterministic assertions (schema, regex, unit tests, execution)
- **Code-based graders first!** Verify JSON schema validity, exact tool names, cited ID existence, SQL syntax/execution against a fixture DB, unit test pass rates, latency, and token bounds before invoking any LLM judge.

### LLM-as-a-judge calibration, pairwise comparison, and position/verbosity bias
- LLM judges unlock scalable grading of open-ended criteria (tone, completeness, faithfulness), but exhibit systematic biases:
  - **Position bias:** Preferring Answer A over Answer B (mitigate by evaluating both `(A, B)` and `(B, A)` orderings and requiring agreement).
  - **Verbosity & self-enhancement bias:** Preferring longer prose or outputs styled like the judge's own model family.
- **Calibration:** Measure judge agreement against **human expert labels** (Cohen's $\kappa$ / Spearman $\rho$); iterate the judge rubric until alignment exceeds target (e.g., $\kappa > 0.75$) *before* trusting automated scores.

### Reference-based vs reference-free rubrics
- **Reference-based:** Compares model output against a gold reference answer (crisper grading, lower variance, harder to maintain as answers evolve).
- **Reference-free:** Grades purely against input context + binary/integer criteria (`1–5` anchored rubric with concrete failure examples). Pairwise preference or binary pass/fail per criterion beats vague 1–10 Likert scales.

### CI regression gates and variance handling (pass@k, majority vote)
- Run fast deterministic + small-slice checks on every PR and full suites nightly.
- Track stochastic variance across $k$ trials: **`pass@k`** (at least 1 of $k$ succeeds—measures capability ceiling in coding/search) vs. **`pass^k`** (all $k$ trials succeed—measures production reliability!).

---

## 09.2 RAG and Agent Trajectory Evaluation

Deep reference: [09.2 RAG and agent trajectory evaluation](../docs/09-ai-evaluation-quality-and-observability/09.2-rag-and-agent-trajectory-evaluation.md)

### Retrieval metrics (Recall@k, MRR, NDCG) vs generation metrics
- Always evaluate **retriever and generator independently** (`01.1`, `05.4`):
  - **Context Recall / Recall@k:** Did the needed ground-truth facts appear in retrieved chunks?
  - **MRR / NDCG@k:** Were the best chunks ranked near the top (critical for lost-in-the-middle)?
  - **Context Precision:** What fraction of packed chunks were actually relevant rather than distracting noise?

### Faithfulness (groundedness), answer relevance, and context precision
- **Faithfulness:** Break the generated answer into atomic claims and verify each claim is entailed **solely by the retrieved context** (catching hallucinations even when the answer happens to be factually true in general world knowledge!).
- **Answer Relevance:** Does the response actually answer the user's question directly without dodging or fluff?

### Agent trajectory evaluation (tool selection, argument accuracy, step efficiency)
- Evaluating only the final string misses silent agent failures (calling a destructive tool and undoing it, or burning 18 steps on a 2-step lookup).
- Score **trajectory graphs**: exact/subset tool match, argument correctness, unnecessary retry loops, policy compliance, and step count vs. optimal reference trajectory.

### Goal completion rate vs token cost and wall-clock latency
- Track the **Pareto frontier** of `(Task Success Rate, P95 Latency, Cost per Completed Task)`: a prompt change raising success from 84% $\to$ 86% while tripling tokens and latency may be a net regression.

### Failure taxonomy and error-analysis clustering
- Regularly read 50–100 failed production/eval traces manually (**open coding**), group them into an explicit failure taxonomy (`parser_drop`, `acl_miss`, `wrong_tool_args`, `hallucinated_param`, `judge_false_negative`), and target the largest failure bucket first.

---

## 09.3 Online Evaluation and AI Observability

Deep reference: [09.3 Online evaluation and AI observability](../docs/09-ai-evaluation-quality-and-observability/09.3-online-evaluation-and-ai-observability.md)

### OpenTelemetry GenAI semantic conventions and trace spans
- Instrument every AI workflow as a distributed trace tree (`user_request` $\to$ `query_rewrite` $\to$ `vector_search` $\to$ `rerank` $\to$ `llm_call` $\to$ `tool_exec`) using OpenTelemetry GenAI attributes (`gen_ai.system`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, prompt/schema versions).

### Token usage, TTFT, TPOT, cache hit rate, and cost attribution per tenant
- Capture per-request streaming timings (**TTFT**, **TPOT**), **KV-prefix cache hit ratio**, retry counts, and **tenant/feature cost tags** so finance and SREs can spot runaway agent loops or tenant cost spikes in real time.

### Online A/B testing, shadow deployments, and interleaving
- **Shadow deployments:** Mirror live production traffic asynchronously to a candidate model/prompt and grade offline without impacting users.
- **Canary & Online A/B:** Route a small randomized user slice to the new variant, measuring end-to-end business outcomes (`task_resolved`, `cost`, `latency`) with statistical power checks.

### Implicit/explicit user signals (thumbs, edits, retries, abandonment)
- Explicit thumbs-up/down suffer <5% response rate and selection bias. Pair them with **implicit behavioral signals**: user copy-paste/accept rate, immediate follow-up rewrites (*"No, I meant..."*), code diff acceptance vs. manual edits, and stream cancellation/abandonment.

### Prompt/model version correlation and drift alerting
- Tag every trace with immutable `prompt_version`, `index_version`, and `model_snapshot` (provider silent weights/API updates happen!). Alert on sudden shifts in refusal rate, JSON validation failure spikes, retrieval empty-set rates, or judge scores on sampled live traffic.

---

## Key Trade-offs

| Decision | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Grading | Pure LLM-as-a-judge | Deterministic assertions + calibrated judge | Exhaust **deterministic assertions** first; calibrate judges against human labels |
| Judge format | 1–10 scalar score | Binary pass/fail or swapped pairwise | **Binary criteria / swapped pairwise** minimizes judge variance and position bias |
| Reliability metric | `pass@k` | `pass^k` | Use **`pass@k`** for search/coding retries; **`pass^k`** for unattended production reliability |
| Rollout testing | Direct A/B only | Shadow traffic $\to$ Canary A/B | **Shadow** first to catch crashes, schema breaks, and latency spikes with zero user impact |

---

## Interview Takeaways

1. **Always split RAG evals into Retrieval vs. Generation:** Never tune prompts to fix a Context Recall problem, and never swap vector DBs to fix a Faithfulness hallucination when the right chunk was already in context.
2. **`pass@k` vs. `pass^k`:** Knowing this distinction immediately signals production maturity—users want an agent that works *every* time (`pass^5`), not one that passes once out of 5 lucky samples (`pass@5`).
3. **LLM-as-a-judge is NOT ground truth:** Explain position bias (swap A/B), verbosity bias, and measuring human-judge agreement ($\kappa$) before gating CI deploys on it.
4. **Telemetry drives the golden dataset:** Production error traces (abandoned streams, user re-asks, tool errors) are the highest-signal source for growing regression eval suites.

---

[← Chapter 08 — Agent Execution, Sandboxing & Security](08-agent-execution-sandboxing-and-security.md) · [Roadmap Hub](README.md) · [Next: Chapter 10 — Inference Serving & GPU Systems →](10-inference-serving-and-gpu-systems.md)
