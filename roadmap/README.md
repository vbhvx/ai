# AI Engineering Study-Notes Roadmap (`00`–`13`)

> **Master Study Hub:** Distilled, first-principles study notes paired with deep technical reference docs in [`../docs/`](../docs/00-how-to-use-this-knowledge-base/README.md).  
> **Curriculum Source:** [`SOURCE/AI-KNOWLEDGE-BASE.md`](../SOURCE/AI-KNOWLEDGE-BASE.md) · **14 sections · 47 topics · 245 subtopics** · **Index:** [`INDEX.md`](../INDEX.md)

**Quick Navigation:** [Start with Chapter 01 →](01-math-data-and-ml-foundations.md) · [Deep Reference Docs (`00`) →](../docs/00-how-to-use-this-knowledge-base/README.md)

---

## Overview & Methodology (Section `00`)

This roadmap organizes AI engineering as a **layered systems stack** rather than a grab bag of prompting tricks. Each chapter corresponds one-to-one with a section of the curriculum (`01`–`13`), while this hub anchors **Section `00` (How to Use This Knowledge Base)** so every engineering claim, benchmark, and project reference follows consistent rigor.

### `00.1` Six-Layer Learning Progression
1. **Layer 1 — Foundations (`01`):** Mathematical objectives, loss landscapes, generalization, and leakage-free data pipelines.
2. **Layer 2 — Model Internals (`02`–`03`):** Transformer forward/backward passes, attention variants, KV caches, tokenization, scaling laws, PEFT, alignment, and quantization.
3. **Layer 3 — Retrieval & Prompting (`04`–`06`):** Dense/sparse/hybrid vectors, HNSW/DiskANN indexes, RAG ingestion/reranking/ACLs, structured outputs, prefix caching, and model routing.
4. **Layer 4 — Agents & Safety (`07`–`08`):** State-machine execution loops, MCP tool contracts, agent memory, HITL gates, microVM sandboxes, prompt injection defense, and zero-trust credential boundaries.
5. **Layer 5 — Production AI Systems (`09`–`11`):** Offline/online evals, LLM-as-a-judge, OpenTelemetry GenAI traces, prefill vs. decode GPU bottlenecks, PagedAttention, continuous batching, gateways, multimodal pipelines, and test-time compute.
6. **Layer 6 — Practice & Synthesis (`12`–`13`):** End-to-end system design case studies, Python AI stack tooling, progressive portfolio builds, and interview drills.

Deep reference: [00.1 Learning structure](../docs/00-how-to-use-this-knowledge-base/00.1-learning-structure.md)

### `00.2` Documentation Standards
Every concept across the roadmap and `../docs/` is studied along a repeatable engineering checklist:
- **Purpose & Problem:** What failure mode or bottleneck forces this mechanism to exist?
- **First-Principles Mechanics:** Equations, memory/FLOPs math, data structures, and component interfaces.
- **Trade-offs & Failure Modes:** Latency vs. cost vs. recall vs. safety, plus concrete recovery paths.
- **Operational & Security Boundaries:** Multi-tenant isolation, untrusted inputs, SLOs, and verification harnesses.

Deep reference: [00.2 Documentation standards](../docs/00-how-to-use-this-knowledge-base/00.2-documentation-standards.md)

### `00.3` Evidence Honesty Summary
In AI engineering, mixing up an RFC, a YAML config, and a benchmarked runtime creates brittle systems and false confidence. Every system claim and project capability in this knowledge base uses the seven-state taxonomy from [00.3 Evidence and implementation status](../docs/00-how-to-use-this-knowledge-base/00.3-evidence-and-implementation-status.md):

| Status Label | Epistemic Standard | Promotion Requirement |
|---|---|---|
| **Implemented and verified** | Code/pipeline exists and ran end-to-end | Observed passing test, trace, or benchmark output |
| **Configured but not verified at runtime** | Manifests/flags/routes exist in config | Needs live integration probe to verify |
| **Partially implemented** | Happy-path scaffolding exists; invariants missing | Explicitly list working vs. stubbed paths |
| **Proposed design** | Architecture spec, ADR, or conceptual blueprint | No code exists yet; treat as design reference |
| **Not implemented** | Explicitly absent from the system | Prevents assuming guardrails/features exist |
| **Not applicable** | Out of scope by design (e.g., GPU KV cache on CPU BM25) | Include one-line rationale |
| **Unknown / requires investigation** | Insufficient evidence in code or logs | Default state until inspected or executed |

---

## Learning-Path Dependency Graph

```mermaid
flowchart LR
  S00["00 Methodology & Evidence"] --> S01["01 Math, Data & ML Foundations"]
  S01 --> S02["02 Transformers & Internals"]
  S01 --> S04["04 Embeddings & Vector Search"]
  S02 --> S03["03 Pre/Post-Training & Adaptation"]
  S02 --> S04
  S02 --> S06["06 LLM Apps & Prompting"]
  S02 --> S10["10 Inference & GPU Systems"]
  S02 --> S11["11 Multimodal & Reasoning"]
  S03 --> S10
  S04 --> S05["05 RAG Architecture"]
  S05 --> S06
  S05 --> S09["09 Eval & Observability"]
  S06 --> S07["07 Agents & Orchestration"]
  S06 --> S08["08 Sandboxing & Security"]
  S06 --> S09
  S06 --> S10
  S07 --> S08
  S07 --> S09
  S10 --> S11
  S05 --> S12["12 System Design Case Studies"]
  S06 --> S12
  S07 --> S12
  S08 --> S12
  S09 --> S12
  S10 --> S12
  S09 --> S13["13 Tooling, Projects & Mastery"]
  S10 --> S13
  S12 --> S13
```

---

## Complete 14-Chapter Index (`00`–`13`)

| # | Chapter (Study Notes) | Deep Reference (`../docs/`) | Topics | Subtopics | Core Focus |
|---|---|---|---|---|---|
| `00` | **This Hub** (`README.md`) | [00. How to Use This KB](../docs/00-how-to-use-this-knowledge-base/README.md) · [00.1](../docs/00-how-to-use-this-knowledge-base/00.1-learning-structure.md) · [00.2](../docs/00-how-to-use-this-knowledge-base/00.2-documentation-standards.md) · [00.3](../docs/00-how-to-use-this-knowledge-base/00.3-evidence-and-implementation-status.md) | 3 | 27 | Learning DAG, doc contract, evidence honesty |
| `01` | [01. Math, Data & ML Foundations](01-math-data-and-ml-foundations.md) | [01. Math, Data & ML](../docs/01-math-data-and-machine-learning-foundations/README.md) | 4 | 20 | Metrics, losses, optimization, generalization, leakage prevention |
| `02` | [02. Deep Learning & Transformer Internals](02-deep-learning-and-transformer-internals.md) | [02. Transformers](../docs/02-deep-learning-and-transformer-internals/README.md) | 4 | 20 | SwiGLU/RMSNorm, MHA/GQA/FlashAttention, RoPE, MoE, KV cache, BPE |
| `03` | [03. Pre-Training, Post-Training & Adaptation](03-pre-training-post-training-and-adaptation.md) | [03. Adaptation](../docs/03-pre-training-post-training-and-model-adaptation/README.md) | 4 | 20 | Chinchilla $6ND$, FSDP/TP, LoRA/QLoRA, PPO/DPO/GRPO, GPTQ/AWQ |
| `04` | [04. Embeddings, Vector Search & Retrieval](04-embeddings-vector-search-and-retrieval.md) | [04. Vector Search](../docs/04-embeddings-vector-search-and-retrieval-foundations/README.md) | 3 | 15 | Dense/BM25/SPLADE/ColBERT, Matryoshka, IVF/PQ, HNSW/DiskANN |
| `05` | [05. Retrieval-Augmented Generation (RAG)](05-retrieval-augmented-generation.md) | [05. RAG Architecture](../docs/05-retrieval-augmented-generation-architecture/README.md) | 4 | 20 | Parsing/chunking, HyDE, RRF, cross-encoder rerank, citations, ACLs |
| `06` | [06. LLM App Engineering & Prompting](06-llm-application-engineering-and-prompting.md) | [06. LLM App Eng](../docs/06-llm-application-engineering-and-prompt-architecture/README.md) | 3 | 15 | Prompt contracts, CFG constrained decoding, KV prefix cache, routing |
| `07` | [07. AI Agents, Tool Use & Orchestration](07-ai-agents-tool-use-and-orchestration.md) | [07. AI Agents](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/README.md) | 4 | 20 | ReAct/DAG state machines, MCP contracts, agent memory, HITL |
| `08` | [08. Agent Execution, Sandboxing & Security](08-agent-execution-sandboxing-and-security.md) | [08. AI Security](../docs/08-agent-execution-sandboxing-and-ai-security/README.md) | 3 | 15 | Firecracker/gVisor, prompt injection defense, zero-trust secrets |
| `09` | [09. AI Evaluation, Quality & Observability](09-ai-evaluation-quality-and-observability.md) | [09. Eval & Observability](../docs/09-ai-evaluation-quality-and-observability/README.md) | 3 | 15 | Golden sets, LLM-as-a-judge, RAGAS/trajectories, OTel GenAI |
| `10` | [10. Inference Serving & GPU Systems](10-inference-serving-and-gpu-systems.md) | [10. Inference & GPU](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/README.md) | 3 | 15 | Prefill vs. decode, PagedAttention, speculative decoding, gateways |
| `11` | [11. Multimodal & Reasoning Systems](11-multimodal-and-reasoning-systems.md) | [11. Multimodal & Reasoning](../docs/11-multimodal-reasoning-and-emerging-patterns/README.md) | 2 | 8 | VLMs, full-duplex voice, CoT/ToT, test-time compute scaling |
| `12` | [12. AI System Design Case Studies](12-ai-system-design-case-studies.md) | [12. Case Studies](../docs/12-ai-system-design-case-studies/README.md) | 4 | 20 | Cited RAG, incident triage, sandboxed code builder, AI gateway |
| `13` | [13. AI Tooling, Projects & Mastery](13-ai-tooling-projects-and-mastery.md) | [13. Tooling & Mastery](../docs/13-ai-tooling-practical-projects-and-mastery/README.md) | 3 | 15 | Python AI stack, 8 progressive projects, interviews, 8-stage rubric |

---

## Mastery Goals

By completing Chapters `01` through `13` and verifying each stage against an evaluation harness, you should be able to:
1. **Derive capacity, memory, and cost from first principles:** Compute transformer FLOPs ($6ND$), KV-cache VRAM footprints per sequence, HNSW memory budgets, and unit token economics before provisioning hardware.
2. **Eliminate silent failure modes:** Catch train/test leakage, tokenization boundary bugs, lost-in-the-middle degradation, indirect prompt injections, and LLM-judge position/verbosity biases.
3. **Architect bounded, observable production AI systems:** Combine deterministic rules, tiered routing, hybrid ACL-aware retrieval, state-machine orchestration, microVM sandboxes, and OTel trace spans under explicit SLOs.
4. **Ship and defend end-to-end designs:** Progress from a tiered classifier (`Trim #31`) through cited RAG (`AiKnow #32`), triage agents (`Sortwise #33`), sandboxed builders (`Kiln #19`, `Proofline #37`, `Shipshape #38`), and eval/workflow platforms (`Gauge #35`, `Weave #36`) with strict `00.3` evidence discipline.

---

**Next:** [Chapter 01 — Math, Data, and ML Foundations →](01-math-data-and-ml-foundations.md)
