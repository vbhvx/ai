# Execution Plan

_Generated 2026-12-17 from `SOURCE/AI-KNOWLEDGE-BASE.md`._

## 1. Audit result

- **14 sections, 47 topics, 245 subtopics.**

## 2. Sections

| # | Section | Topics | Subtopics | Prereqs | Stage | Folder |
|---|---|---|---|---|---|---|
| 00 | How to Use This Knowledge Base | 3 | 27 | — | 2 | [`docs/00-how-to-use-this-knowledge-base/`](docs/00-how-to-use-this-knowledge-base/README.md) |
| 01 | Math, Data, and Machine Learning Foundations | 4 | 20 | 00 | 2 | [`docs/01-math-data-and-machine-learning-foundations/`](docs/01-math-data-and-machine-learning-foundations/README.md) |
| 02 | Deep Learning and Transformer Internals | 4 | 20 | 01 | 2 | [`docs/02-deep-learning-and-transformer-internals/`](docs/02-deep-learning-and-transformer-internals/README.md) |
| 03 | Pre-Training, Post-Training, and Model Adaptation | 4 | 20 | 02 | 3 | [`docs/03-pre-training-post-training-and-model-adaptation/`](docs/03-pre-training-post-training-and-model-adaptation/README.md) |
| 04 | Embeddings, Vector Search, and Retrieval Foundations | 3 | 15 | 01, 02 | 3 | [`docs/04-embeddings-vector-search-and-retrieval-foundations/`](docs/04-embeddings-vector-search-and-retrieval-foundations/README.md) |
| 05 | Retrieval-Augmented Generation (RAG) Architecture | 4 | 20 | 04 | 4 | [`docs/05-retrieval-augmented-generation-architecture/`](docs/05-retrieval-augmented-generation-architecture/README.md) |
| 06 | LLM Application Engineering and Prompt Architecture | 3 | 15 | 02, 05 | 4 | [`docs/06-llm-application-engineering-and-prompt-architecture/`](docs/06-llm-application-engineering-and-prompt-architecture/README.md) |
| 07 | AI Agents, Tool Use, and Multi-Agent Orchestration | 4 | 20 | 06 | 5 | [`docs/07-ai-agents-tool-use-and-multi-agent-orchestration/`](docs/07-ai-agents-tool-use-and-multi-agent-orchestration/README.md) |
| 08 | Agent Execution, Sandboxing, and AI Security | 3 | 15 | 06, 07 | 5 | [`docs/08-agent-execution-sandboxing-and-ai-security/`](docs/08-agent-execution-sandboxing-and-ai-security/README.md) |
| 09 | AI Evaluation, Quality, and Observability | 3 | 15 | 05, 06, 07 | 6 | [`docs/09-ai-evaluation-quality-and-observability/`](docs/09-ai-evaluation-quality-and-observability/README.md) |
| 10 | Inference Serving, GPU Systems, and AI Infrastructure | 3 | 15 | 02, 03, 06 | 6 | [`docs/10-inference-serving-gpu-systems-and-ai-infrastructure/`](docs/10-inference-serving-gpu-systems-and-ai-infrastructure/README.md) |
| 11 | Multimodal, Reasoning, and Emerging Patterns | 2 | 8 | 02, 10 | 6 | [`docs/11-multimodal-reasoning-and-emerging-patterns/`](docs/11-multimodal-reasoning-and-emerging-patterns/README.md) |
| 12 | AI System Design Case Studies | 4 | 20 | 05, 06, 07, 08, 09, 10 | 7 | [`docs/12-ai-system-design-case-studies/`](docs/12-ai-system-design-case-studies/README.md) |
| 13 | AI Tooling, Practical Projects, and Mastery | 3 | 15 | 09, 10, 12 | 7 | [`docs/13-ai-tooling-practical-projects-and-mastery/`](docs/13-ai-tooling-practical-projects-and-mastery/README.md) |

## 3. Overlap map (canonical homes)

| Concept | Canonical topic | Also appears in |
|---|---|---|
| KV cache & prompt prefix caching | 10.1 | 02.3, 06.2, 10.2 |
| Hybrid retrieval & RRF | 04.1 | 05.2 |
| Retrieval & generation evaluation metrics | 09.2 | 01.1, 05.4 |
| Prompt injection & untrusted input defense | 08.2 | 07.3 |
| Sandboxed execution & repair loops | 08.1 | 08.3, 12.3 |
| Token rate limiting & cost modeling | 10.3 | 06.3, 09.3 |

## 4. Stages

| Stage | Sections | Topics | Subtopics | Status |
|---|---|---|---|---|
| 1 | Audit, structure, trackers | — | — | ✅ Done 2026-12-17 |
| 2 | 00, 01, 02 | 11 | 67 | ✅ Done 2026-12-17 |
| 3 | 03, 04 | 7 | 35 | ✅ Done 2026-12-17 |
| 4 | 05, 06 | 7 | 35 | ✅ Done 2026-12-17 |
| 5 | 07, 08 | 7 | 35 | ✅ Done 2026-12-17 |
| 6 | 09, 10, 11 | 8 | 38 | ✅ Done 2026-12-17 |
| 7 | 12, 13 | 7 | 35 | ✅ Done 2026-12-17 |
