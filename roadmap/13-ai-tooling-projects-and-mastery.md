# Chapter 13 — AI Tooling, Practical Projects, and Mastery

[← Chapter 12 — AI System Design Case Studies](12-ai-system-design-case-studies.md) · [Roadmap Hub](README.md)

> **Deep Reference:** [Section 13 Overview](../docs/13-ai-tooling-practical-projects-and-mastery/README.md) · [13.1 Python AI Stack](../docs/13-ai-tooling-practical-projects-and-mastery/13.1-python-ai-engineering-stack-and-tooling.md) · [13.2 Progressive Projects](../docs/13-ai-tooling-practical-projects-and-mastery/13.2-progressive-ai-engineering-projects.md) · [13.3 Interviews & Mastery](../docs/13-ai-tooling-practical-projects-and-mastery/13.3-ai-system-design-interviews-and-mastery.md)

---

## Overview & Mental Model

Reading architecture notes without building, benchmarking, and breaking real pipelines creates passive familiarity rather than engineering judgment. This final chapter connects the **Python AI production stack**, **eight progressive portfolio projects** (tracked strictly under `00.3` evidence rules), and an **8-stage mastery & interview readiness rubric**.

- **Mental model:** Move through a deliberate **Learn $\to$ Build $\to$ Measure $\to$ Defend** cycle. Start with reproducible `uv` environments and typed Pydantic contracts, ship small deterministic-first tools (`Trim #31`) before complex multi-step RAG (`AiKnow #32`), agents (`Sortwise #33`), sandboxes (`Kiln #19`, `Proofline #37`, `Shipshape #38`), and eval/workflow infrastructure (`Gauge #35`, `Weave #36`), and verify every claim with reproducible benchmarks.

```mermaid
flowchart LR
  Stack["13.1 Stack: uv + PyTorch + vLLM + Pydantic + OTel"] --> P1["Trim #31 (Tiered Classifier)"]
  P1 --> P2["AiKnow #32 (Cited RAG)"]
  P2 --> P3["Sortwise #33 (Incident Triage)"]
  P3 --> P4["Kiln #19 / Proofline #37 / Shipshape #38 (Sandboxed Builders)"]
  P4 --> P5["Gauge #35 / Weave #36 (Evals & Orchestration)"]
  P5 --> Mastery["13.3 System Design Interviews & 8-Stage Rubric"]
```

---

## 13.1 Python AI Engineering Stack and Tooling

Deep reference: [13.1 Python AI engineering stack and tooling](../docs/13-ai-tooling-practical-projects-and-mastery/13.1-python-ai-engineering-stack-and-tooling.md)

### PyTorch, Hugging Face Transformers, vLLM, and llama.cpp
- **PyTorch:** Autograd, `torch.compile`, FSDP, and custom Triton/CUDA kernels for training, fine-tuning, and model research (`02`, `03`).
- **Hugging Face `transformers` / `peft` / `datasets`:** Standardized model loading, tokenizers, LoRA/QLoRA training, and dataset streaming.
- **vLLM / SGLang:** Production GPU inference engines delivering PagedAttention, continuous batching, Radix prefix caching, FP8/AWQ, and OpenAI-compatible serving (`10.2`).
- **llama.cpp:** Portable C/C++ GGUF runtime for CPU/Apple Silicon/edge quantized local inference and grammar-constrained decoding.

### Vector DB clients, orchestration (LangGraph / custom state machines), and MCP SDKs
- **Vector clients:** `qdrant-client`, `psycopg`/`pgvector`, `pymilvus`, or OpenSearch clients with explicit connection pooling and timeout budgets (`04.3`).
- **Orchestration:** Explicit typed Python state machines or **LangGraph** when durable checkpointing, cycles, and HITL interrupts are needed—avoiding opaque framework magic for simple 2-step DAGs (`07.1`).
- **MCP SDKs:** Official Python/TypeScript MCP SDKs for building standardized tool/resource servers decoupled from host UIs (`07.2`).

### Evaluation harnesses, synthetic test generators, and OTel tracing
- **Evals & synthetic data:** `pytest`-integrated eval runners, `ragas` / custom deterministic+judge scorers, and seeded synthetic edge-case generators (`09.1`, `09.2`).
- **Observability:** OpenTelemetry (`opentelemetry-sdk` + GenAI semantic attributes) exporting spans/metrics to Jaeger, Tempo, Langfuse, or Phoenix (`09.3`).

### Reproducible environments (`uv`, lockfiles, GPU container images)
- Use **`uv`** (`uv.lock` + pinned `pyproject.toml`) for deterministic, fast dependency resolution; pin exact CUDA/cuDNN base images (`nvidia/cuda:12.x-runtime`), Python versions, and model revision SHAs so builds never drift across dev and prod.

### Structured output libraries (Pydantic / Instructor)
- Define strict **Pydantic v2** schemas with field validators and `Literal`/enum constraints; pair with provider structured-outputs / CFG guided decoding or **Instructor** for automatic validation-error retry loops (`06.1`).

---

## 13.2 Progressive AI Engineering Projects

Deep reference: [13.2 Progressive AI engineering projects](../docs/13-ai-tooling-practical-projects-and-mastery/13.2-progressive-ai-engineering-projects.md)

> **Evidence Honesty (`00.3`):** All project mappings below carry their curriculum status (*Proposed design* / *verify*) until implemented, executed, and backed by passing test suites and benchmark logs in their respective repositories.

### Tiered deterministic + LLM classifier (maps to Trim #31 — Proposed design / verify)
- **Curriculum focus:** `01.1`, `01.3`, `06.1`, `06.3`.
- **Architecture:** Tier 0 regex/rules $\to$ Tier 1 fast calibrated classifier/SLM $\to$ Tier 2 frontier escalation only below confidence threshold $\tau$, with Pydantic schema validation and PR-AUC / ECE / cost-per-item benchmarks.

### Cited enterprise RAG platform (maps to AiKnow #32 — Proposed design)
- **Curriculum focus:** `04`, `05`, `09.2`, `12.1`.
- **Architecture:** Layout-aware ingestion + contextual chunking, pre-retrieval tenant ACL filtering, hybrid Dense+BM25 + RRF + cross-encoder reranking, inline span citations with abstention, and separated Retrieval vs. Faithfulness evals.

### Incident triage agent (maps to Sortwise #33 — Proposed design / verify)
- **Curriculum focus:** `07.1`–`07.4`, `08.3`, `12.2`.
- **Architecture:** Alert storm deduplication, episodic postmortem retrieval + read-only MCP telemetry tools, bounded state machine, confidence-gated HITL approval before mutations, and fallback static summaries.

### Sandboxed code runner & app builder (maps to Kiln #19, Proofline #37, Shipshape #38 — Proposed design / verify)
- **Curriculum focus:** `08.1`–`08.3`, `12.3`.
- **Architecture:** Multi-file spec decomposition, isolated microVM/container execution (`noexec`/network egress deny/cgroup caps), zero-trust external credential proxy, bounded build/test repair loops with anti-cheating diff verification, and artifact export.

### Agent evals & workflow orchestrator (maps to Gauge #35, Weave #36 — Proposed design)
- **Curriculum focus:** `07.1`, `09.1`–`09.3`, `10.3`.
- **Architecture:** Durable DAG/state-machine orchestrator paired with golden datasets, swapped-pairwise calibrated LLM judges (`pass@k` vs. `pass^k`), OTel GenAI trace correlation, and CI regression gates.

---

## 13.3 AI System Design Interviews and Mastery

Deep reference: [13.3 AI system design interviews and mastery](../docs/13-ai-tooling-practical-projects-and-mastery/13.3-ai-system-design-interviews-and-mastery.md)

### Framing AI vs non-AI components (when NOT to use an LLM)
- Always start by carving out **deterministic code** (SQL queries, regex extraction, permission checks, rate limits, exact math, workflow state transitions). Use an LLM **only** where unstructured ambiguity, synthesis, or semantic judgment is genuinely required—and explicitly justify why simpler ML/rules fail.

### Latency, VRAM, and token unit-economics estimation drills
- Practice rapid back-of-the-envelope math cleanly on a whiteboard:
  - **VRAM:** $\text{Model\_Weights} + \text{KV\_Cache}(2 \cdot L \cdot H_{kv} \cdot d_h \cdot B \cdot S \cdot \text{bytes}) + \text{Overhead}$.
  - **Throughput:** Decode ceiling $\approx \text{HBM\_BW} / \text{Active\_Weight\_Bytes}$ at $B=1$, scaling with continuous batching until compute-bound.
  - **Cost:** $(\text{In\_Tok} \cdot (1-\text{Hit}) \cdot P_{\text{in}} + \text{Cached} \cdot P_{\text{cache}} + \text{Out\_Tok} \cdot P_{\text{out}}) \times \text{Avg\_Turns}$.

### Designing evals, safety boundaries, and fallback loops in interviews
- Never end an architecture diagram at the happy path. Spend the last 25% of an interview explicitly detailing: (1) **offline CI evals + online drift signals**, (2) **Lethal Trifecta security boundaries (sandboxes, ACLs, proxy secrets)**, and (3) **graceful degradation when models, rerankers, or vector DBs fail**.

### Reviewing AI failure modes (hallucination, injection, cost blowup)
- Keep a mental checklist for any design critique:
  - *Hallucination* $\to$ hybrid retrieval + rerank + span citations + abstention + faithfulness evals.
  - *Prompt injection / exfiltration* $\to$ dual-LLM quarantine + pre-retrieval ACLs + no-egress sandboxes + external auth proxy.
  - *Cost / latency blowup* $\to$ tiered routing + static KV prefix layout + `max_steps` caps + TPM token buckets + streaming cancellation.

### 8-stage mastery tracking rubric

| Stage | Capability Milestone | Verification Standard (`00.3`) |
|---|---|---|
| **1. Foundations** | Formulate metrics (PR-AUC, NDCG, ECE) & zero-leakage splits | Passing leakage & calibration notebook/tests (`01`) |
| **2. Internals** | Derive GQA KV cache math, FlashAttention IO, BPE edge cases | Written sizing sheet + PyTorch block verification (`02`) |
| **3. Adaptation** | Run LoRA/QLoRA SFT with assistant masking & evaluate PTQ/DPO | Verified eval delta & VRAM measurement (`03`) |
| **4. Retrieval** | Build Hybrid (Dense+BM25+RRF) + HNSW/SQ8 with filtered ACLs | Measured Recall@10, MRR, P99 latency (`04`) |
| **5. Production RAG** | Ship layout parsing, cross-encoder rerank, citations & abstention | Separated Retrieval vs. Faithfulness suite (`05`) |
| **6. App Engineering** | Enforce Pydantic/CFG contracts, static KV prefixes & tiered routing | Prefix cache hit % & cost-per-task benchmark (`06`) |
| **7. Agents & Security** | Build durable state machine, MCP tools, microVM sandbox & auth proxy | Adversarial injection suite + HITL replay tests (`07`, `08`) |
| **8. Scale & Synthesis** | Size vLLM/PagedAttention clusters, OTel traces & defend full case studies | Load test under TTFT/TPOT SLOs + mock design review (`09`–`12`) |

---

## Key Trade-offs

| Choice | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Orchestration | Heavy agent framework | Explicit Python state machine / LangGraph | Prefer **minimal typed state machines** you can step-debug and replay deterministically |
| Model serving | Local CPU `llama.cpp` | GPU `vLLM` / Managed API | Use **`llama.cpp`** for local dev/edge; **`vLLM`/managed APIs** for multi-tenant concurrency |
| Portfolio order | Jump straight to multi-agent swarm | Tiered Classifier $\to$ RAG $\to$ Triage $\to$ Sandbox | Build **progressively** so evals and deterministic boundaries are muscle memory before agents |
| Interview focus | Prompt wording tricks | Data flow, evals, security & unit math | System design panels reward **constraints, math, failure modes, and safety boundaries** |

---

## Interview Takeaways

1. **"When NOT to use an LLM" is the highest-signal senior answer:** Proposing a regex + SQL lookup + calibrated LightGBM classifier before reaching for a frontier LLM proves cost and reliability discipline.
2. **Always pair every new feature with its verification gate:** Under `00.3` standards, an unmeasured prompt or un-tested fallback route does not exist yet in production.
3. **Know your numbers cold:** 128 KiB/token KV cache (8B GQA), ~3.35 TB/s H100 HBM3 bandwidth, $6ND$ training FLOPs, and $0.95^{20} \approx 36\%$ compounding agent failure rate.
4. **Build the stack end-to-end:** Shipping even small scoped versions of `Trim #31`, `AiKnow #32`, and an eval harness (`Gauge #35`) cements every abstraction in Chapters `01`–`12`.

---

[← Chapter 12 — AI System Design Case Studies](12-ai-system-design-case-studies.md) · [Roadmap Hub](README.md)
