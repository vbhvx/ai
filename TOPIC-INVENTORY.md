# Topic Inventory

Generated from `SOURCE/AI-KNOWLEDGE-BASE.md` on 2026-12-17.

| Level | Count |
|---|---|
| Sections | 14 |
| Topics | 47 |
| Subtopics | 245 |

## Per-section totals

| Section | Title | Topics | Subtopics |
|---|---|---|---|
| S00 | How to Use This Knowledge Base | 3 | 27 |
| S01 | Math, Data, and Machine Learning Foundations | 4 | 20 |
| S02 | Deep Learning and Transformer Internals | 4 | 20 |
| S03 | Pre-Training, Post-Training, and Model Adaptation | 4 | 20 |
| S04 | Embeddings, Vector Search, and Retrieval Foundations | 3 | 15 |
| S05 | Retrieval-Augmented Generation (RAG) Architecture | 4 | 20 |
| S06 | LLM Application Engineering and Prompt Architecture | 3 | 15 |
| S07 | AI Agents, Tool Use, and Multi-Agent Orchestration | 4 | 20 |
| S08 | Agent Execution, Sandboxing, and AI Security | 3 | 15 |
| S09 | AI Evaluation, Quality, and Observability | 3 | 15 |
| S10 | Inference Serving, GPU Systems, and AI Infrastructure | 3 | 15 |
| S11 | Multimodal, Reasoning, and Emerging Patterns | 2 | 8 |
| S12 | AI System Design Case Studies | 4 | 20 |
| S13 | AI Tooling, Practical Projects, and Mastery | 3 | 15 |

## S00 — How to Use This Knowledge Base

Source line 1 · Folder: `docs/00-how-to-use-this-knowledge-base/`

### S00.1 — Learning structure

Source line 2 · File: [`00.1-learning-structure.md`](docs/00-how-to-use-this-knowledge-base/00.1-learning-structure.md)

- `S00.1.01` Foundations → mathematical optimization, generalization, and data hygiene _(L3)_
- `S00.1.02` Model internals → attention, transformers, tokenization, and adaptation _(L4)_
- `S00.1.03` Retrieval and prompting → embeddings, ANN search, RAG, and structured outputs _(L5)_
- `S00.1.04` Agents and safety → tool orchestration, memory, sandboxing, and threat defense _(L6)_
- `S00.1.05` Production AI systems → evaluation, telemetry, GPU serving, and cost engineering _(L7)_
- `S00.1.06` Practice → design, benchmark, evaluate, and ship end-to-end AI systems _(L8)_

### S00.2 — Documentation standards

Source line 9 · File: [`00.2-documentation-standards.md`](docs/00-how-to-use-this-knowledge-base/00.2-documentation-standards.md)

- `S00.2.01` Definitions and purpose _(L10)_
- `S00.2.02` Problem being solved _(L11)_
- `S00.2.03` Mental models and analogies _(L12)_
- `S00.2.04` Internal mechanisms and component responsibilities _(L13)_
- `S00.2.05` Architecture and sequence diagrams _(L14)_
- `S00.2.06` Interfaces, contracts, and data structures _(L15)_
- `S00.2.07` Implementation examples _(L16)_
- `S00.2.08` Alternatives and trade-offs _(L17)_
- `S00.2.09` Failure modes and recovery _(L18)_
- `S00.2.10` Security and privacy considerations _(L19)_
- `S00.2.11` Performance and scaling considerations _(L20)_
- `S00.2.12` Testing and operational concerns _(L21)_
- `S00.2.13` Real-world examples and project applications _(L22)_
- `S00.2.14` Open questions and references _(L23)_

### S00.3 — Evidence and implementation status

Source line 24 · File: [`00.3-evidence-and-implementation-status.md`](docs/00-how-to-use-this-knowledge-base/00.3-evidence-and-implementation-status.md)

- `S00.3.01` Implemented and verified _(L25)_
- `S00.3.02` Configured but not verified at runtime _(L26)_
- `S00.3.03` Partially implemented _(L27)_
- `S00.3.04` Proposed design _(L28)_
- `S00.3.05` Not implemented _(L29)_
- `S00.3.06` Not applicable _(L30)_
- `S00.3.07` Unknown / requires investigation _(L31)_

## S01 — Math, Data, and Machine Learning Foundations

Source line 32 · Folder: `docs/01-math-data-and-machine-learning-foundations/`

### S01.1 — ML problem formulation and metrics

Source line 33 · File: [`01.1-ml-problem-formulation-and-metrics.md`](docs/01-math-data-and-machine-learning-foundations/01.1-ml-problem-formulation-and-metrics.md)

- `S01.1.01` Supervised, unsupervised, self-supervised, and reinforcement learning _(L34)_
- `S01.1.02` Classification vs regression vs ranking vs generation objectives _(L35)_
- `S01.1.03` Precision, recall, F1, PR-AUC vs ROC-AUC, and calibration (ECE) _(L36)_
- `S01.1.04` Ranking metrics (MRR, NDCG@k, Recall@k) _(L37)_
- `S01.1.05` Offline proxy metrics vs online business outcomes _(L38)_

### S01.2 — Loss functions and optimization

Source line 39 · File: [`01.2-loss-functions-and-optimization.md`](docs/01-math-data-and-machine-learning-foundations/01.2-loss-functions-and-optimization.md)

- `S01.2.01` Cross-entropy, KL divergence, MSE/Huber, and contrastive losses (InfoNCE) _(L40)_
- `S01.2.02` Gradient descent, momentum, Adam, and AdamW decoupled weight decay _(L41)_
- `S01.2.03` Learning-rate schedules (warmup, cosine decay) and gradient clipping _(L42)_
- `S01.2.04` Mixed precision training (FP16, BF16, FP8) and loss scaling _(L43)_
- `S01.2.05` Vanishing/exploding gradients and numerical stability _(L44)_

### S01.3 — Generalization, regularization, and bias-variance

Source line 45 · File: [`01.3-generalization-regularization-and-bias-variance.md`](docs/01-math-data-and-machine-learning-foundations/01.3-generalization-regularization-and-bias-variance.md)

- `S01.3.01` Bias-variance trade-off and double descent intuition _(L46)_
- `S01.3.02` L1/L2 weight decay, dropout, early stopping, and data augmentation _(L47)_
- `S01.3.03` Distribution shift (covariate, label, concept drift) _(L48)_
- `S01.3.04` Overfitting detection and validation curve diagnostics _(L49)_
- `S01.3.05` Calibration and uncertainty estimation _(L50)_

### S01.4 — Data pipelines, splitting, and leakage prevention

Source line 51 · File: [`01.4-data-pipelines-splitting-and-leakage-prevention.md`](docs/01-math-data-and-machine-learning-foundations/01.4-data-pipelines-splitting-and-leakage-prevention.md)

- `S01.4.01` Train/validation/test splits, stratification, and group/time-based splits _(L52)_
- `S01.4.02` Data leakage patterns (target leakage, duplicate leakage, preprocessing fit leakage) _(L53)_
- `S01.4.03` Deduplication (MinHash, exact, semantic) and PII scrubbing _(L54)_
- `S01.4.04` Labeling quality, inter-annotator agreement, and active learning _(L55)_
- `S01.4.05` Dataset versioning and lineage tracking _(L56)_

## S02 — Deep Learning and Transformer Internals

Source line 57 · Folder: `docs/02-deep-learning-and-transformer-internals/`

### S02.1 — Neural building blocks and normalization

Source line 58 · File: [`02.1-neural-building-blocks-and-normalization.md`](docs/02-deep-learning-and-transformer-internals/02.1-neural-building-blocks-and-normalization.md)

- `S02.1.01` Linear layers, residual skip connections, and MLP / SwiGLU blocks _(L59)_
- `S02.1.02` Activation functions (ReLU, GELU, SiLU) _(L60)_
- `S02.1.03` LayerNorm vs RMSNorm and Pre-Norm vs Post-Norm stability _(L61)_
- `S02.1.04` Backpropagation, autograd graphs, and activation checkpointing _(L62)_
- `S02.1.05` Weight initialization and gradient flow _(L63)_

### S02.2 — Attention and self-attention mechanics

Source line 64 · File: [`02.2-attention-and-self-attention-mechanics.md`](docs/02-deep-learning-and-transformer-internals/02.2-attention-and-self-attention-mechanics.md)

- `S02.2.01` Scaled dot-product attention ($Q, K, V$) and causal masking _(L65)_
- `S02.2.02` Multi-Head Attention (MHA) representation subspaces _(L66)_
- `S02.2.03` Multi-Query Attention (MQA) and Grouped-Query Attention (GQA) _(L67)_
- `S02.2.04` FlashAttention IO-aware tiling and SRAM vs HBM bandwidth _(L68)_
- `S02.2.05` Sparse, sliding-window, and linear attention variants _(L69)_

### S02.3 — Transformer architecture and KV caching

Source line 70 · File: [`02.3-transformer-architecture-and-kv-caching.md`](docs/02-deep-learning-and-transformer-internals/02.3-transformer-architecture-and-kv-caching.md)

- `S02.3.01` Decoder-only vs encoder-only vs encoder-decoder topologies _(L71)_
- `S02.3.02` Positional encodings (sinusoidal, RoPE, ALiBi) and context-length extrapolation _(L72)_
- `S02.3.03` Mixture-of-Experts (MoE) routing, load balancing, and capacity factors _(L73)_
- `S02.3.04` Key-Value (KV) cache mechanics during autoregressive decoding _(L74)_
- `S02.3.05` KV cache memory footprint math and context bottlenecks _(L75)_

### S02.4 — Tokenization and vocabulary design

Source line 76 · File: [`02.4-tokenization-and-vocabulary-design.md`](docs/02-deep-learning-and-transformer-internals/02.4-tokenization-and-vocabulary-design.md)

- `S02.4.01` Byte-Pair Encoding (BPE), WordPiece, and Unigram LM _(L77)_
- `S02.4.02` Byte-level BPE, UTF-8 fallback, and special control tokens _(L78)_
- `S02.4.03` Fertility / compression ratio across code, English, and non-Latin scripts _(L79)_
- `S02.4.04` Impact of vocabulary size on embedding matrix and softmax cost _(L80)_
- `S02.4.05` Tokenization edge cases (trailing spaces, numbers, prompt boundaries) _(L81)_

## S03 — Pre-Training, Post-Training, and Model Adaptation

Source line 82 · Folder: `docs/03-pre-training-post-training-and-model-adaptation/`

### S03.1 — Scaling laws and pre-training dynamics

Source line 83 · File: [`03.1-scaling-laws-and-pre-training-dynamics.md`](docs/03-pre-training-post-training-and-model-adaptation/03.1-scaling-laws-and-pre-training-dynamics.md)

- `S03.1.01` Kaplan vs Chinchilla compute-optimal scaling laws _(L84)_
- `S03.1.02` Compute budgets (FLOPs $\approx 6ND$), token-to-parameter ratios, and over-training for inference _(L85)_
- `S03.1.03` Distributed training (DDP, FSDP/ZeRO, Tensor & Pipeline Parallelism) _(L86)_
- `S03.1.04` Synthetic data mixing and curriculum scheduling _(L87)_
- `S03.1.05` Checkpoint fault tolerance and loss-spike recovery _(L88)_

### S03.2 — Supervised fine-tuning and PEFT

Source line 89 · File: [`03.2-supervised-fine-tuning-and-peft.md`](docs/03-pre-training-post-training-and-model-adaptation/03.2-supervised-fine-tuning-and-peft.md)

- `S03.2.01` Instruction tuning, chat templates, and loss masking on assistant turns _(L90)_
- `S03.2.02` Full fine-tuning vs Parameter-Efficient Fine-Tuning (PEFT) _(L91)_
- `S03.2.03` LoRA (Low-Rank Adaptation) matrix decomposition and rank selection _(L92)_
- `S03.2.04` QLoRA (4-bit NF4 base + BF16 adapters) memory savings _(L93)_
- `S03.2.05` Catastrophic forgetting and multi-task dataset balancing _(L94)_

### S03.3 — Alignment, preference optimization, and RL

Source line 95 · File: [`03.3-alignment-preference-optimization-and-rl.md`](docs/03-pre-training-post-training-and-model-adaptation/03.3-alignment-preference-optimization-and-rl.md)

- `S03.3.01` Reward modeling and Bradley-Terry preference formulation _(L96)_
- `S03.3.02` RLHF with PPO (policy, reference, critic, reward models) _(L97)_
- `S03.3.03` Direct Preference Optimization (DPO) and offline preference pairs _(L98)_
- `S03.3.04` Verifiable-reward RL (GRPO / RLVR) for math and coding _(L99)_
- `S03.3.05` Reward hacking, sycophancy, and refusal calibration _(L100)_

### S03.4 — Quantization and model distillation

Source line 101 · File: [`03.4-quantization-and-model-distillation.md`](docs/03-pre-training-post-training-and-model-adaptation/03.4-quantization-and-model-distillation.md)

- `S03.4.01` Post-Training Quantization (PTQ): GPTQ, AWQ, SmoothQuant _(L102)_
- `S03.4.02` Quantization-Aware Training (QAT) _(L103)_
- `S03.4.03` FP8, INT8, INT4 formats and activation outlier handling _(L104)_
- `S03.4.04` Knowledge distillation (logit matching and synthetic trace distillation) _(L105)_
- `S03.4.05` Accuracy-throughput-VRAM trade-offs _(L106)_

## S04 — Embeddings, Vector Search, and Retrieval Foundations

Source line 107 · Folder: `docs/04-embeddings-vector-search-and-retrieval-foundations/`

### S04.1 — Dense, sparse, and hybrid representations

Source line 108 · File: [`04.1-dense-sparse-and-hybrid-representations.md`](docs/04-embeddings-vector-search-and-retrieval-foundations/04.1-dense-sparse-and-hybrid-representations.md)

- `S04.1.01` Bi-encoder dense embeddings vs sparse lexical BM25 _(L109)_
- `S04.1.02` Learned sparse retrieval (SPLADE) and late interaction (ColBERT) _(L110)_
- `S04.1.03` Embedding model selection, dimensions, and Matryoshka representations _(L111)_
- `S04.1.04` Domain mismatch and fine-tuning embeddings with hard negatives _(L112)_
- `S04.1.05` Hybrid fusion (Reciprocal Rank Fusion vs learned score normalization) _(L113)_

### S04.2 — Vector similarity and index fundamentals

Source line 114 · File: [`04.2-vector-similarity-and-index-fundamentals.md`](docs/04-embeddings-vector-search-and-retrieval-foundations/04.2-vector-similarity-and-index-fundamentals.md)

- `S04.2.01` Cosine similarity, dot product, and Euclidean ($L_2$) distance equivalence _(L115)_
- `S04.2.02` Curse of dimensionality and recall vs latency vs memory trade-offs _(L116)_
- `S04.2.03` Flat exact search vs Approximate Nearest Neighbor (ANN) _(L117)_
- `S04.2.04` Inverted file indexes (IVF) and cluster probing (`nprobe`) _(L118)_
- `S04.2.05` Product Quantization (PQ) and Scalar Quantization (SQ8 / binary) _(L119)_

### S04.3 — Graph-based ANN and vector databases

Source line 120 · File: [`04.3-graph-based-ann-and-vector-databases.md`](docs/04-embeddings-vector-search-and-retrieval-foundations/04.3-graph-based-ann-and-vector-databases.md)

- `S04.3.01` HNSW (Hierarchical Navigable Small World) multi-layer graph traversal _(L121)_
- `S04.3.02` DiskANN / Vamana SSD-backed graphs for billion-scale vectors _(L122)_
- `S04.3.03` Filtered vector search (pre-filtering, post-filtering, single-stage HNSW predicates) _(L123)_
- `S04.3.04` Vector DB architectures (pgvector, Qdrant, Milvus, Pinecone, OpenSearch) _(L124)_
- `S04.3.05` Index mutability, deletes, compaction, and shard sizing _(L125)_

## S05 — Retrieval-Augmented Generation (RAG) Architecture

Source line 126 · Folder: `docs/05-retrieval-augmented-generation-architecture/`

### S05.1 — Ingestion, parsing, and chunking pipelines

Source line 127 · File: [`05.1-ingestion-parsing-and-chunking-pipelines.md`](docs/05-retrieval-augmented-generation-architecture/05.1-ingestion-parsing-and-chunking-pipelines.md)

- `S05.1.01` Document parsers (PDF layout, tables, HTML, OCR, code ASTs) _(L128)_
- `S05.1.02` Chunking strategies (fixed-token, recursive, semantic, parent-child hierarchical) _(L129)_
- `S05.1.03` Chunk size vs overlap trade-offs and contextual retrieval headers _(L130)_
- `S05.1.04` Metadata extraction (source, timestamps, ACL tags, section paths) _(L131)_
- `S05.1.05` Incremental sync, content hashing, and deletion propagation _(L132)_

### S05.2 — Query understanding and hybrid retrieval

Source line 133 · File: [`05.2-query-understanding-and-hybrid-retrieval.md`](docs/05-retrieval-augmented-generation-architecture/05.2-query-understanding-and-hybrid-retrieval.md)

- `S05.2.01` Query rewriting, expansion, and multi-query decomposition _(L134)_
- `S05.2.02` HyDE (Hypothetical Document Embeddings) and step-back prompting _(L135)_
- `S05.2.03` Intent classification and structured-SQL vs vector-index routing _(L136)_
- `S05.2.04` Hybrid dense + BM25 execution and RRF merging _(L137)_
- `S05.2.05` Handling freshness, temporal filters, and exact identifier queries _(L138)_

### S05.3 — Reranking, context assembly, and citations

Source line 139 · File: [`05.3-reranking-context-assembly-and-citations.md`](docs/05-retrieval-augmented-generation-architecture/05.3-reranking-context-assembly-and-citations.md)

- `S05.3.01` Two-stage retrieval: fast recall + cross-encoder reranking _(L140)_
- `S05.3.02` Diversity deduplication (MMR) and lost-in-the-middle positioning _(L141)_
- `S05.3.03` Token budget packing and parent-document expansion _(L142)_
- `S05.3.04` Grounded citations, span provenance, and "no-answer" abstention _(L143)_
- `S05.3.05` Caching embeddings, retrieval results, and rerank scores _(L144)_

### S05.4 — Multi-tenant security and RAG governance

Source line 145 · File: [`05.4-multi-tenant-security-and-rag-governance.md`](docs/05-retrieval-augmented-generation-architecture/05.4-multi-tenant-security-and-rag-governance.md)

- `S05.4.01` Pre-retrieval ACL filtering vs post-retrieval authorization _(L146)_
- `S05.4.02` Document-level permissions propagation from upstream sources _(L147)_
- `S05.4.03` PII redaction before indexing and tenant-isolated namespaces _(L148)_
- `S05.4.04` Evaluation of retrieval coverage vs generation faithfulness _(L149)_
- `S05.4.05` Compliance audit trails and right-to-be-forgotten deletes _(L150)_

## S06 — LLM Application Engineering and Prompt Architecture

Source line 151 · Folder: `docs/06-llm-application-engineering-and-prompt-architecture/`

### S06.1 — Prompt contracts and structured outputs

Source line 152 · File: [`06.1-prompt-contracts-and-structured-outputs.md`](docs/06-llm-application-engineering-and-prompt-architecture/06.1-prompt-contracts-and-structured-outputs.md)

- `S06.1.01` System vs developer vs user prompt separation _(L153)_
- `S06.1.02` Few-shot example selection (static vs dynamic similarity-based) _(L154)_
- `S06.1.03` Structured outputs: JSON Schema, Pydantic validation, and retry-with-error _(L155)_
- `S06.1.04` Constrained decoding (CFG / regex / FSM token masking) _(L156)_
- `S06.1.05` Prompt versioning, templating, and regression diffs _(L157)_

### S06.2 — Context engineering and prompt caching

Source line 158 · File: [`06.2-context-engineering-and-prompt-caching.md`](docs/06-llm-application-engineering-and-prompt-architecture/06.2-context-engineering-and-prompt-caching.md)

- `S06.2.01` Context window budgeting (system, memory, retrieved chunks, tools, output) _(L159)_
- `S06.2.02` KV-prefix prompt caching (static prefix ordering, cache hit rates) _(L160)_
- `S06.2.03` Conversation summarization, sliding windows, and state compression _(L161)_
- `S06.2.04` Long-context needle-in-a-haystack failure modes _(L162)_
- `S06.2.05` Token counting and truncation invariants _(L163)_

### S06.3 — Model routing, fallbacks, and cost engineering

Source line 164 · File: [`06.3-model-routing-fallbacks-and-cost-engineering.md`](docs/06-llm-application-engineering-and-prompt-architecture/06.3-model-routing-fallbacks-and-cost-engineering.md)

- `S06.3.01` Tiered routing (deterministic rules → small model → frontier model) _(L165)_
- `S06.3.02` Semantic routing and complexity classifiers _(L166)_
- `S06.3.03` Multi-provider failover, hedging, and rate-limit quota pooling _(L167)_
- `S06.3.04` Streaming UX (SSE token streaming, partial JSON, cancellation) _(L168)_
- `S06.3.05` Cost-per-task modeling and unit economics _(L169)_

## S07 — AI Agents, Tool Use, and Multi-Agent Orchestration

Source line 170 · Folder: `docs/07-ai-agents-tool-use-and-multi-agent-orchestration/`

### S07.1 — Agent execution loops and state machines

Source line 171 · File: [`07.1-agent-execution-loops-and-state-machines.md`](docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.1-agent-execution-loops-and-state-machines.md)

- `S07.1.01` Single-turn chains vs ReAct vs Plan-and-Execute vs DAG workflows _(L172)_
- `S07.1.02` Explicit state machines, checkpointing, and durable resume _(L173)_
- `S07.1.03` Step budgets, loop detection, and termination criteria _(L174)_
- `S07.1.04` Deterministic code orchestration vs autonomous model control _(L175)_
- `S07.1.05` Replayability and idempotent side effects _(L176)_

### S07.2 — Tool calling and protocol contracts (MCP)

Source line 177 · File: [`07.2-tool-calling-and-protocol-contracts.md`](docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.2-tool-calling-and-protocol-contracts.md)

- `S07.2.01` JSON-schema tool definitions, descriptions, and strict parameter typing _(L178)_
- `S07.2.02` Parallel tool calls, error recovery, and structured tool errors _(L179)_
- `S07.2.03` Model Context Protocol (MCP) hosts, clients, servers, and capabilities _(L180)_
- `S07.2.04` Tool discovery, dynamic tool loading, and context bloat mitigation _(L181)_
- `S07.2.05` Idempotency keys and dry-run / read-only vs mutating tools _(L182)_

### S07.3 — Agent memory architectures

Source line 183 · File: [`07.3-agent-memory-architectures.md`](docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.3-agent-memory-architectures.md)

- `S07.3.01` Working memory (scratchpads, artifacts, rolling context) _(L184)_
- `S07.3.02` Short-term session state and checkpoint stores _(L185)_
- `S07.3.03` Long-term semantic memory (vector/graph stores) and episodic memory _(L186)_
- `S07.3.04` Memory extraction, consolidation, conflict resolution, and decay _(L187)_
- `S07.3.05` Preventing memory poisoning and stale-fact hallucinations _(L188)_

### S07.4 — Multi-agent coordination and human-in-the-loop

Source line 189 · File: [`07.4-multi-agent-coordination-and-human-in-the-loop.md`](docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.4-multi-agent-coordination-and-human-in-the-loop.md)

- `S07.4.01` Orchestrator-worker, router-specialist, and peer swarm topologies _(L190)_
- `S07.4.02` Context isolation between subagents and handoff contracts _(L191)_
- `S07.4.03` Human-in-the-loop (HITL) approval gates for high-impact actions _(L192)_
- `S07.4.04` Interruptibility, steering, and async notification patterns _(L193)_
- `S07.4.05` Bounded autonomy policies and escalation paths _(L194)_

## S08 — Agent Execution, Sandboxing, and AI Security

Source line 195 · Folder: `docs/08-agent-execution-sandboxing-and-ai-security/`

### S08.1 — Sandboxed code and tool execution

Source line 196 · File: [`08.1-sandboxed-code-and-tool-execution.md`](docs/08-agent-execution-sandboxing-and-ai-security/08.1-sandboxed-code-and-tool-execution.md)

- `S08.1.01` OS containers vs gVisor vs KVM microVMs (Firecracker) _(L197)_
- `S08.1.02` Filesystem isolation, ephemeral workspaces, and read-only mounts _(L198)_
- `S08.1.03` Network egress allowlists, DNS pinning, and metadata-IP blocking _(L199)_
- `S08.1.04` CPU, memory, PID, and wall-clock cgroup/rlimit caps _(L200)_
- `S08.1.05` Artifact extraction and post-execution cleanup _(L201)_

### S08.2 — Prompt injection and untrusted input defense

Source line 202 · File: [`08.2-prompt-injection-and-untrusted-input-defense.md`](docs/08-agent-execution-sandboxing-and-ai-security/08.2-prompt-injection-and-untrusted-input-defense.md)

- `S08.2.01` Direct vs indirect prompt injection (web pages, PDFs, emails, tool outputs) _(L203)_
- `S08.2.02` Data/instruction separation and privilege tagging _(L204)_
- `S08.2.03` Confused-deputy attacks against connected tools and OAuth scopes _(L205)_
- `S08.2.04` Defense-in-depth (input classifiers, structural delimiters, dual-LLM checks) _(L206)_
- `S08.2.05` Canaries and behavioral anomaly detection _(L207)_

### S08.3 — Credential boundaries, exfiltration, and guardrails

Source line 208 · File: [`08.3-credential-boundaries-exfiltration-and-guardrails.md`](docs/08-agent-execution-sandboxing-and-ai-security/08.3-credential-boundaries-exfiltration-and-guardrails.md)

- `S08.3.01` Zero-trust secret injection (proxy-injected tokens, never in model context) _(L209)_
- `S08.3.02` Tool allowlists, parameter validators, and egress DLP scanning _(L210)_
- `S08.3.03` Output guardrails (PII redaction, toxicity, schema/policy enforcement) _(L211)_
- `S08.3.04` Bounded repair loops for generated code and SQL _(L212)_
- `S08.3.05` Tamper-evident audit logs of prompts, tool calls, and approvals _(L213)_

## S09 — AI Evaluation, Quality, and Observability

Source line 214 · Folder: `docs/09-ai-evaluation-quality-and-observability/`

### S09.1 — Offline evaluation and LLM-as-a-judge

Source line 215 · File: [`09.1-offline-evaluation-and-llm-as-a-judge.md`](docs/09-ai-evaluation-quality-and-observability/09.1-offline-evaluation-and-llm-as-a-judge.md)

- `S09.1.01` Golden datasets, stratified failure slices, and adversarial suites _(L216)_
- `S09.1.02` Deterministic assertions (schema, regex, unit tests, execution) _(L217)_
- `S09.1.03` LLM-as-a-judge calibration, pairwise comparison, and position/verbosity bias _(L218)_
- `S09.1.04` Reference-based vs reference-free rubrics _(L219)_
- `S09.1.05` CI regression gates and variance handling (pass@k, majority vote) _(L220)_

### S09.2 — RAG and agent trajectory evaluation

Source line 221 · File: [`09.2-rag-and-agent-trajectory-evaluation.md`](docs/09-ai-evaluation-quality-and-observability/09.2-rag-and-agent-trajectory-evaluation.md)

- `S09.2.01` Retrieval metrics (Recall@k, MRR, NDCG) vs generation metrics _(L222)_
- `S09.2.02` Faithfulness (groundedness), answer relevance, and context precision _(L223)_
- `S09.2.03` Agent trajectory evaluation (tool selection, argument accuracy, step efficiency) _(L224)_
- `S09.2.04` Goal completion rate vs token cost and wall-clock latency _(L225)_
- `S09.2.05` Failure taxonomy and error-analysis clustering _(L226)_

### S09.3 — Online evaluation and AI observability

Source line 227 · File: [`09.3-online-evaluation-and-ai-observability.md`](docs/09-ai-evaluation-quality-and-observability/09.3-online-evaluation-and-ai-observability.md)

- `S09.3.01` OpenTelemetry GenAI semantic conventions and trace spans _(L228)_
- `S09.3.02` Token usage, TTFT, TPOT, cache hit rate, and cost attribution per tenant _(L229)_
- `S09.3.03` Online A/B testing, shadow deployments, and interleaving _(L230)_
- `S09.3.04` Implicit/explicit user signals (thumbs, edits, retries, abandonment) _(L231)_
- `S09.3.05` Prompt/model version correlation and drift alerting _(L232)_

## S10 — Inference Serving, GPU Systems, and AI Infrastructure

Source line 233 · Folder: `docs/10-inference-serving-gpu-systems-and-ai-infrastructure/`

### S10.1 — Prefill, decode, and hardware bottlenecks

Source line 234 · File: [`10.1-prefill-decode-and-hardware-bottlenecks.md`](docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.1-prefill-decode-and-hardware-bottlenecks.md)

- `S10.1.01` Compute-bound prefill vs memory-bandwidth-bound autoregressive decode _(L235)_
- `S10.1.02` Arithmetic intensity, Tensor Cores, and HBM bandwidth limits _(L236)_
- `S10.1.03` Time To First Token (TTFT), Time Per Output Token (TPOT), and throughput _(L237)_
- `S10.1.04` KV cache capacity math and max batch-size limits _(L238)_
- `S10.1.05` Disaggregated prefill and decode serving pools _(L239)_

### S10.2 — Batching, PagedAttention, and acceleration

Source line 240 · File: [`10.2-batching-pagedattention-and-acceleration.md`](docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.2-batching-pagedattention-and-acceleration.md)

- `S10.2.01` Static vs dynamic vs continuous (iteration-level) batching _(L241)_
- `S10.2.02` PagedAttention virtual memory blocks and prefix sharing (RadixAttention) _(L242)_
- `S10.2.03` Chunked prefill to protect decode SLOs from long prompts _(L243)_
- `S10.2.04` Speculative decoding (draft model, Medusa, Eagle) _(L244)_
- `S10.2.05` Tensor parallelism (NVLink) vs pipeline parallelism vs replica scaling _(L245)_

### S10.3 — Inference gateways and production operations

Source line 246 · File: [`10.3-inference-gateways-and-production-operations.md`](docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.3-inference-gateways-and-production-operations.md)

- `S10.3.01` Token-bucket rate limiting by TPM (tokens/min) and RPM _(L247)_
- `S10.3.02` Semantic caching (embedding lookup) vs exact prompt-prefix caching _(L248)_
- `S10.3.03` Multi-region routing, cold-start weights streaming, and MIG/fractional GPUs _(L249)_
- `S10.3.04` Model registries, canary rollouts, and shadow traffic _(L250)_
- `S10.3.05` Provider failover and SLA/SLO error-budget management _(L251)_

## S11 — Multimodal, Reasoning, and Emerging Patterns

Source line 252 · Folder: `docs/11-multimodal-reasoning-and-emerging-patterns/`

### S11.1 — Vision, audio, and multimodal pipelines

Source line 253 · File: [`11.1-vision-audio-and-multimodal-pipelines.md`](docs/11-multimodal-reasoning-and-emerging-patterns/11.1-vision-audio-and-multimodal-pipelines.md)

- `S11.1.01` Vision-Language Models (patch tokenization, OCR-free document parsing) _(L254)_
- `S11.1.02` Speech-to-Text, Text-to-Speech, and full-duplex voice-agent latency budgets _(L255)_
- `S11.1.03` Multimodal embeddings and cross-modal retrieval _(L256)_
- `S11.1.04` Media preprocessing, frame sampling, and bandwidth control _(L257)_

### S11.2 — Reasoning models and test-time compute

Source line 258 · File: [`11.2-reasoning-models-and-test-time-compute.md`](docs/11-multimodal-reasoning-and-emerging-patterns/11.2-reasoning-models-and-test-time-compute.md)

- `S11.2.01` Chain-of-thought, tree-of-thought, and verifier-guided search _(L259)_
- `S11.2.02` Test-time compute scaling vs pre-training scaling _(L260)_
- `S11.2.03` Reasoning token budgets, latency trade-offs, and hidden-trace handling _(L261)_
- `S11.2.04` Combining symbolic solvers/verifiers with neural generators _(L262)_

## S12 — AI System Design Case Studies

Source line 263 · Folder: `docs/12-ai-system-design-case-studies/`

### S12.1 — Enterprise cited RAG platform

Source line 264 · File: [`12.1-enterprise-cited-rag-platform.md`](docs/12-ai-system-design-case-studies/12.1-enterprise-cited-rag-platform.md)

- `S12.1.01` Hybrid ingestion, permission-aware chunking, and incremental sync _(L265)_
- `S12.1.02` Hybrid retrieval + cross-encoder reranking + grounded citations _(L266)_
- `S12.1.03` Latency/cost budgeting and multi-tenant isolation _(L267)_
- `S12.1.04` Evaluation harness and drift monitoring _(L268)_
- `S12.1.05` Trade-offs and failure recovery _(L269)_

### S12.2 — AI incident triage and runbook assistant

Source line 270 · File: [`12.2-ai-incident-triage-and-runbook-assistant.md`](docs/12-ai-system-design-case-studies/12.2-ai-incident-triage-and-runbook-assistant.md)

- `S12.2.01` Alert/log ingestion, deduplication, and semantic clustering _(L271)_
- `S12.2.02` Historical incident retrieval + live telemetry tool calls _(L272)_
- `S12.2.03` Confidence thresholds, HITL approval, and escalation safety _(L273)_
- `S12.2.04` Feedback loop from resolved postmortems _(L274)_
- `S12.2.05` Operational SLOs and fallback path _(L275)_

### S12.3 — Sandboxed AI code builder and repair loop

Source line 276 · File: [`12.3-sandboxed-ai-code-builder-and-repair-loop.md`](docs/12-ai-system-design-case-studies/12.3-sandboxed-ai-code-builder-and-repair-loop.md)

- `S12.3.01` Requirement decomposition and multi-file code generation _(L277)_
- `S12.3.02` MicroVM/container sandbox execution, build, and test harness _(L278)_
- `S12.3.03` Bounded repair loop with diff verification and max-retry caps _(L279)_
- `S12.3.04` Prompt-injection and supply-chain security controls _(L280)_
- `S12.3.05` Streaming progress UX and artifact export _(L281)_

### S12.4 — Multi-model AI gateway and high-throughput inference platform

Source line 282 · File: [`12.4-multi-model-ai-gateway-and-high-throughput-inference-platfor.md`](docs/12-ai-system-design-case-studies/12.4-multi-model-ai-gateway-and-high-throughput-inference-platfor.md)

- `S12.4.01` Unified OpenAI-compatible gateway, TPM quotas, and semantic/prefix cache _(L283)_
- `S12.4.02` Tiered routing, fallback cascades, and vLLM/PagedAttention cluster sizing _(L284)_
- `S12.4.03` Token-level observability and per-tenant cost attribution _(L285)_
- `S12.4.04` Canary model evaluation and circuit breakers _(L286)_
- `S12.4.05` Scaling math and bottlenecks _(L287)_

## S13 — AI Tooling, Practical Projects, and Mastery

Source line 288 · Folder: `docs/13-ai-tooling-practical-projects-and-mastery/`

### S13.1 — Python AI engineering stack and tooling

Source line 289 · File: [`13.1-python-ai-engineering-stack-and-tooling.md`](docs/13-ai-tooling-practical-projects-and-mastery/13.1-python-ai-engineering-stack-and-tooling.md)

- `S13.1.01` PyTorch, Hugging Face Transformers, vLLM, and llama.cpp _(L290)_
- `S13.1.02` Vector DB clients, orchestration (LangGraph / custom state machines), and MCP SDKs _(L291)_
- `S13.1.03` Evaluation harnesses, synthetic test generators, and OTel tracing _(L292)_
- `S13.1.04` Reproducible environments (`uv`, lockfiles, GPU container images) _(L293)_
- `S13.1.05` Structured output libraries (Pydantic / Instructor) _(L294)_

### S13.2 — Progressive AI engineering projects

Source line 295 · File: [`13.2-progressive-ai-engineering-projects.md`](docs/13-ai-tooling-practical-projects-and-mastery/13.2-progressive-ai-engineering-projects.md)

- `S13.2.01` Tiered deterministic + LLM classifier (maps to Trim #31 — Proposed design / verify) _(L296)_
- `S13.2.02` Cited enterprise RAG platform (maps to AiKnow #32 — Proposed design) _(L297)_
- `S13.2.03` Incident triage agent (maps to Sortwise #33 — Proposed design / verify) _(L298)_
- `S13.2.04` Sandboxed code runner & app builder (maps to Kiln #19, Proofline #37, Shipshape #38 — Proposed design / verify) _(L299)_
- `S13.2.05` Agent evals & workflow orchestrator (maps to Gauge #35, Weave #36 — Proposed design) _(L300)_

### S13.3 — AI system design interviews and mastery

Source line 301 · File: [`13.3-ai-system-design-interviews-and-mastery.md`](docs/13-ai-tooling-practical-projects-and-mastery/13.3-ai-system-design-interviews-and-mastery.md)

- `S13.3.01` Framing AI vs non-AI components (when NOT to use an LLM) _(L302)_
- `S13.3.02` Latency, VRAM, and token unit-economics estimation drills _(L303)_
- `S13.3.03` Designing evals, safety boundaries, and fallback loops in interviews _(L304)_
- `S13.3.04` Reviewing AI failure modes (hallucination, injection, cost blowup) _(L305)_
- `S13.3.05` 8-stage mastery tracking rubric _(L306)_
