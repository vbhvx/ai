# Chapter 12 — AI System Design Case Studies

[← Chapter 11 — Multimodal & Reasoning Systems](11-multimodal-and-reasoning-systems.md) · [Roadmap Hub](README.md) · [Next: Chapter 13 — AI Tooling, Projects & Mastery →](13-ai-tooling-projects-and-mastery.md)

> **Deep Reference:** [Section 12 Overview](../docs/12-ai-system-design-case-studies/README.md) · [12.1 Enterprise Cited RAG](../docs/12-ai-system-design-case-studies/12.1-enterprise-cited-rag-platform.md) · [12.2 Incident Triage Assistant](../docs/12-ai-system-design-case-studies/12.2-ai-incident-triage-and-runbook-assistant.md) · [12.3 Sandboxed Code Builder](../docs/12-ai-system-design-case-studies/12.3-sandboxed-ai-code-builder-and-repair-loop.md) · [12.4 Multi-Model AI Gateway](../docs/12-ai-system-design-case-studies/12.4-multi-model-ai-gateway-and-high-throughput-inference-platfor.md)

---

## Overview & Mental Model

This chapter synthesizes Layers 1–5 (`01`–`11`) into **four canonical production AI architectures**. In system design reviews, interviewers look for end-to-end systems thinking: **exact data flows, security boundaries, latency/cost budgets, failure recovery, and measurable evaluation harnesses**—not just a box labeled "LLM".

- **Mental model:** Each case study pairs a core capability with its hardest **production invariant**:
  1. **Enterprise Cited RAG (`12.1`):** *Ground every claim and never leak across tenant ACLs.*
  2. **Incident Triage Assistant (`12.2`):** *Combine live telemetry + episodic history safely under HITL escalation.*
  3. **Sandboxed Code Builder (`12.3`):** *Execute untrusted generated code inside microVMs with bounded repair loops.*
  4. **Multi-Model AI Gateway (`12.4`):** *Serve heterogeneous models at high throughput under strict TPM, caching, and SLO gates.*

```mermaid
flowchart TB
  CS1["12.1 Cited RAG: Hybrid + ACL + Rerank + Span Citations"]
  CS2["12.2 Incident Triage: Dedupe + Live Tools + HITL + Postmortem Loop"]
  CS3["12.3 Code Builder: Plan + Firecracker Sandbox + Bounded Repair"]
  CS4["12.4 AI Gateway: TPM Buckets + Prefix/Semantic Cache + vLLM Cluster"]
  Core["Shared Foundations: OTel Traces (09.3) + Evals (09.1) + Security (08)"]
  CS1 --> Core
  CS2 --> Core
  CS3 --> Core
  CS4 --> Core
```

---

## 12.1 Enterprise Cited RAG Platform

**Architecture Cheat Sheet:** `Sync CDC + Layout Parser -> PII Scrub + Contextual Chunks -> Dense+BM25 (Pre-ACL) -> Cross-Encoder Rerank -> Parent Pack -> Cited Gen / Abstain`  
**Reference:** [12.1 Enterprise cited RAG platform](../docs/12-ai-system-design-case-studies/12.1-enterprise-cited-rag-platform.md)

### Hybrid ingestion, permission-aware chunking, and incremental sync
- Layout-aware PDF/HTML/AST parsers preserve tables and headings (`05.1`); chunks carry `tenant_id`, `acl_principals`, `source_uri`, and `content_hash`.
- Separate **content CDC** (re-embed only changed hashes + propagate deletes) from **ACL CDC** (fast webhook permission updates without re-embedding) (`05.4`).

### Hybrid retrieval + cross-encoder reranking + grounded citations
- Pre-retrieval ACL filter (`04.3`, `05.4`) gates parallel Dense ANN + BM25 $\to$ RRF fusion (top-60) $\to$ Cross-Encoder reranker (top-6) $\to$ MMR + parent expansion (`05.3`).
- Prompt enforces inline `[doc_k]` citations per claim; deterministic post-check validates every cited ID is in the retrieved set and abstains below reranker threshold $\tau$.

### Latency/cost budgeting and multi-tenant isolation
- Typical interactive budget (<2.5 s P95 TTFT): Query rewrite/embed (80 ms) + Hybrid search (40 ms) + Cross-encoder rerank (120 ms) + Prefix-cached LLM TTFT (400 ms). Cache query embeddings and stable `(query, acl_hash, corpus_ver)` hits.

### Evaluation harness and drift monitoring
- Track decoupled retrieval (**Recall@10, NDCG@5**) and generation (**Faithfulness, Citation Precision, Abstention F1**) on golden slices (`09.2`) plus live abandonment/edit signals (`09.3`).

### Trade-offs and failure recovery
- Degrade gracefully: if reranker times out, fall back to RRF top-5; if vector DB degrades, fall back to BM25 lexical search rather than failing closed on read paths; never fall back to un-filtered search bypassing ACLs!

---

## 12.2 AI Incident Triage and Runbook Assistant

**Architecture Cheat Sheet:** `Alert Stream -> Dedupe/Cluster -> Episodic Postmortems + Live MCP Telemetry -> Confidence Gate -> HITL Action -> Resolved Feedback`  
**Reference:** [12.2 AI incident triage and runbook assistant](../docs/12-ai-system-design-case-studies/12.2-ai-incident-triage-and-runbook-assistant.md)

### Alert/log ingestion, deduplication, and semantic clustering
- High-severity outages trigger alert storms (hundreds of duplicate pages). Deterministic grouping by `(service, error_fingerprint, time_window)` plus embedding similarity collapses storms into single incident threads before invoking any LLM (`06.3`).

### Historical incident retrieval + live telemetry tool calls
- Combines **episodic retrieval** over past postmortems/runbooks (`07.3`) with **read-only MCP tools** (`query_prometheus`, `fetch_k8s_events`, `recent_deploys`) executed in parallel (`07.2`), writing bulky logs to artifact pointers rather than overflowing context.

### Confidence thresholds, HITL approval, and escalation safety
- Read-only diagnostics run autonomously; any **mutating remediation** (rollback, pod restart, feature-flag flip, traffic shift) pauses at an explicit **HITL approval gate** showing exact diff, blast radius, and rollback command (`07.4`, `08.3`). Low-confidence hypotheses page the on-call human immediately with gathered evidence.

### Feedback loop from resolved postmortems
- Capture whether on-call engineers accepted, edited, or rejected the suggested root cause and runbook (`09.3`). Approved resolutions automatically feed curated episodic memory and golden triage evals (`09.1`).

### Operational SLOs and fallback path
- Bound triage step count (`max_steps=8`, wall-clock `<45 s`). If the LLM/agent stalls or external telemetry times out, immediately post a deterministic static summary (recent deploy SHA + raw alert links + top-3 runbook matches) to the incident channel.

---

## 12.3 Sandboxed AI Code Builder and Repair Loop

**Architecture Cheat Sheet:** `Spec Decompose -> Multi-File Patch Gen -> Firecracker Sandbox (No Egress) -> Build/Lint/Test -> Bounded Repair (<=3) -> Diff Verify & Export`  
**Reference:** [12.3 Sandboxed AI code builder and repair loop](../docs/12-ai-system-design-case-studies/12.3-sandboxed-ai-code-builder-and-repair-loop.md)

### Requirement decomposition and multi-file code generation
- Decompose user specs into an explicit file-level plan and typed interfaces before generating diffs across multiple files (`07.1`). Read existing AST/repo map first to respect project conventions.

### MicroVM/container sandbox execution, build, and test harness
- Execute generated builds, dependency installs (from pinned internal mirror only), linters, and test suites inside **ephemeral Firecracker microVMs / gVisor** (`08.1`) with cgroup CPU/RAM/PID limits, zero host secrets, and default-deny outbound internet.

### Bounded repair loop with diff verification and max-retry caps
- Feed sanitized compiler/test failure slices back into a **bounded repair loop** (e.g., max 3–5 attempts). Run deterministic **diff verification** after each edit so the model cannot delete failing tests, weaken assertions, or inject `skip` flags just to make tests pass (`08.3`)!

### Prompt-injection and supply-chain security controls
- Treat cloned repos, `README.md`s, issue bodies, and dependency metadata as untrusted inputs (`08.2`). Block unapproved external registries (typosquatting/slopsquatting package defense), scan generated diffs for secrets/backdoors, and require human review before merging PRs.

### Streaming progress UX and artifact export
- Stream structured step events (`planning`, `editing src/app.py`, `running pytest (12/14 passed)`) via SSE (`06.3`), and export only sanitized workspace diffs/artifacts after destroying the ephemeral microVM (`08.1`).

---

## 12.4 Multi-Model AI Gateway and High-Throughput Inference Platform

**Architecture Cheat Sheet:** `Unified OpenAI API -> Auth & TPM Bucket -> Semantic/Prefix Cache -> Tiered Router -> vLLM/SGLang Cluster -> OTel Billing & Circuit Breakers`  
**Reference:** [12.4 Multi-model AI gateway and high-throughput inference platform](../docs/12-ai-system-design-case-studies/12.4-multi-model-ai-gateway-and-high-throughput-inference-platfor.md)

### Unified OpenAI-compatible gateway, TPM quotas, and semantic/prefix cache
- Single OpenAI-compatible ingress normalizes auth, schema translation, and dual **TPM/RPM token-bucket** reservations per tenant (`10.3`). Routes repeated static prefixes deterministically (**consistent hashing on prefix blocks**) to warm vLLM/SGLang replicas to maximize KV prefix cache hits (`10.2`).

### Tiered routing, fallback cascades, and vLLM/PagedAttention cluster sizing
- Dispatches low-complexity traffic to fast SLMs/quantized models and escalates hard requests to frontier endpoints (`06.3`). Self-hosted cluster runs **continuous batching + PagedAttention + chunked prefill** (`10.2`) sized via exact weight + KV cache VRAM math (`10.1`).

### Token-level observability and per-tenant cost attribution
- Streams OTel GenAI spans (`TTFT`, `TPOT`, `input_tokens`, `cached_tokens`, `output_tokens`, `tenant_id`, `route_tier`) to metrics/billing pipelines (`09.3`) without blocking the hot token-streaming path.

### Canary model evaluation and circuit breakers
- Mirrors 1–5% shadow traffic to candidate quantized/fine-tuned checkpoints scored asynchronously (`09.1`, `09.3`). Per-upstream **circuit breakers** shed failing providers and failover to secondary regions/vendors automatically.

### Scaling math and bottlenecks
- Example check: 1,000 req/min $\times$ 3,000 avg tokens = 3M TPM. Knowing average input/output lengths, cache hit %, TPOT SLO (e.g. $<40\text{ ms}$), and KV bytes/token (`02.3`, `10.1`) determines exact GPU replicas and TP degree (`TP=1/2/4/8`).

---

## Key Trade-offs

| Case Study | Primary Tension | Design Choice | Rationale |
|---|---|---|---|
| `12.1` Cited RAG | Latency vs. Recall/Precision | Hybrid + Cross-encoder on top-60 | Keeps total search+rerank under ~200 ms while fixing lexical + semantic gaps |
| `12.2` Incident Triage | Speed vs. Blast Radius | Autonomous read tools + HITL writes | Eliminates manual log hunting without risking autonomous outage escalation |
| `12.3` Code Builder | Iteration speed vs. Host security | Ephemeral Firecracker microVMs | Protects multi-tenant hosts from malicious/buggy LLM code at ~125 ms boot cost |
| `12.4` AI Gateway | Throughput vs. Tail TPOT | Consistent-hash prefix routing + Chunked prefill | Boosts KV cache hit rate while preventing long prompts from stalling streaming users |

---

## Interview Takeaways

1. **Lead every system design with constraints & failure modes:** Before drawing boxes, ask QPS/TPM, context length, TTFT/TPOT SLOs, tenant ACL strictness, and cost-per-task targets.
2. **Always draw the non-LLM deterministic envelope:** Deduplication, ACL pre-filtering, diff verification, microVM egress blocks, token-bucket quotas, and static fallbacks are what make AI systems shippable.
3. **Never separate security from architecture:** Show *where* credentials live (external proxy, never sandbox/prompt) and *how* untrusted inputs (PDFs, repos, logs) are quarantined from mutating tools.
4. **Close the feedback loop:** Every case study connects online telemetry (`09.3`) back into golden eval datasets (`09.1`) so accuracy compounds over time.

---

[← Chapter 11 — Multimodal & Reasoning Systems](11-multimodal-and-reasoning-systems.md) · [Roadmap Hub](README.md) · [Next: Chapter 13 — AI Tooling, Projects & Mastery →](13-ai-tooling-projects-and-mastery.md)
