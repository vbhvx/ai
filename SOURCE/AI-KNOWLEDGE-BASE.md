00. How to Use This Knowledge Base
00.1 Learning structure
- Foundations → mathematical optimization, generalization, and data hygiene
- Model internals → attention, transformers, tokenization, and adaptation
- Retrieval and prompting → embeddings, ANN search, RAG, and structured outputs
- Agents and safety → tool orchestration, memory, sandboxing, and threat defense
- Production AI systems → evaluation, telemetry, GPU serving, and cost engineering
- Practice → design, benchmark, evaluate, and ship end-to-end AI systems
00.2 Documentation standards
- Definitions and purpose
- Problem being solved
- Mental models and analogies
- Internal mechanisms and component responsibilities
- Architecture and sequence diagrams
- Interfaces, contracts, and data structures
- Implementation examples
- Alternatives and trade-offs
- Failure modes and recovery
- Security and privacy considerations
- Performance and scaling considerations
- Testing and operational concerns
- Real-world examples and project applications
- Open questions and references
00.3 Evidence and implementation status
- Implemented and verified
- Configured but not verified at runtime
- Partially implemented
- Proposed design
- Not implemented
- Not applicable
- Unknown / requires investigation
01. Math, Data, and Machine Learning Foundations
01.1 ML problem formulation and metrics
- Supervised, unsupervised, self-supervised, and reinforcement learning
- Classification vs regression vs ranking vs generation objectives
- Precision, recall, F1, PR-AUC vs ROC-AUC, and calibration (ECE)
- Ranking metrics (MRR, NDCG@k, Recall@k)
- Offline proxy metrics vs online business outcomes
01.2 Loss functions and optimization
- Cross-entropy, KL divergence, MSE/Huber, and contrastive losses (InfoNCE)
- Gradient descent, momentum, Adam, and AdamW decoupled weight decay
- Learning-rate schedules (warmup, cosine decay) and gradient clipping
- Mixed precision training (FP16, BF16, FP8) and loss scaling
- Vanishing/exploding gradients and numerical stability
01.3 Generalization, regularization, and bias-variance
- Bias-variance trade-off and double descent intuition
- L1/L2 weight decay, dropout, early stopping, and data augmentation
- Distribution shift (covariate, label, concept drift)
- Overfitting detection and validation curve diagnostics
- Calibration and uncertainty estimation
01.4 Data pipelines, splitting, and leakage prevention
- Train/validation/test splits, stratification, and group/time-based splits
- Data leakage patterns (target leakage, duplicate leakage, preprocessing fit leakage)
- Deduplication (MinHash, exact, semantic) and PII scrubbing
- Labeling quality, inter-annotator agreement, and active learning
- Dataset versioning and lineage tracking
02. Deep Learning and Transformer Internals
02.1 Neural building blocks and normalization
- Linear layers, residual skip connections, and MLP / SwiGLU blocks
- Activation functions (ReLU, GELU, SiLU)
- LayerNorm vs RMSNorm and Pre-Norm vs Post-Norm stability
- Backpropagation, autograd graphs, and activation checkpointing
- Weight initialization and gradient flow
02.2 Attention and self-attention mechanics
- Scaled dot-product attention ($Q, K, V$) and causal masking
- Multi-Head Attention (MHA) representation subspaces
- Multi-Query Attention (MQA) and Grouped-Query Attention (GQA)
- FlashAttention IO-aware tiling and SRAM vs HBM bandwidth
- Sparse, sliding-window, and linear attention variants
02.3 Transformer architecture and KV caching
- Decoder-only vs encoder-only vs encoder-decoder topologies
- Positional encodings (sinusoidal, RoPE, ALiBi) and context-length extrapolation
- Mixture-of-Experts (MoE) routing, load balancing, and capacity factors
- Key-Value (KV) cache mechanics during autoregressive decoding
- KV cache memory footprint math and context bottlenecks
02.4 Tokenization and vocabulary design
- Byte-Pair Encoding (BPE), WordPiece, and Unigram LM
- Byte-level BPE, UTF-8 fallback, and special control tokens
- Fertility / compression ratio across code, English, and non-Latin scripts
- Impact of vocabulary size on embedding matrix and softmax cost
- Tokenization edge cases (trailing spaces, numbers, prompt boundaries)
03. Pre-Training, Post-Training, and Model Adaptation
03.1 Scaling laws and pre-training dynamics
- Kaplan vs Chinchilla compute-optimal scaling laws
- Compute budgets (FLOPs $\approx 6ND$), token-to-parameter ratios, and over-training for inference
- Distributed training (DDP, FSDP/ZeRO, Tensor & Pipeline Parallelism)
- Synthetic data mixing and curriculum scheduling
- Checkpoint fault tolerance and loss-spike recovery
03.2 Supervised fine-tuning and PEFT
- Instruction tuning, chat templates, and loss masking on assistant turns
- Full fine-tuning vs Parameter-Efficient Fine-Tuning (PEFT)
- LoRA (Low-Rank Adaptation) matrix decomposition and rank selection
- QLoRA (4-bit NF4 base + BF16 adapters) memory savings
- Catastrophic forgetting and multi-task dataset balancing
03.3 Alignment, preference optimization, and RL
- Reward modeling and Bradley-Terry preference formulation
- RLHF with PPO (policy, reference, critic, reward models)
- Direct Preference Optimization (DPO) and offline preference pairs
- Verifiable-reward RL (GRPO / RLVR) for math and coding
- Reward hacking, sycophancy, and refusal calibration
03.4 Quantization and model distillation
- Post-Training Quantization (PTQ): GPTQ, AWQ, SmoothQuant
- Quantization-Aware Training (QAT)
- FP8, INT8, INT4 formats and activation outlier handling
- Knowledge distillation (logit matching and synthetic trace distillation)
- Accuracy-throughput-VRAM trade-offs
04. Embeddings, Vector Search, and Retrieval Foundations
04.1 Dense, sparse, and hybrid representations
- Bi-encoder dense embeddings vs sparse lexical BM25
- Learned sparse retrieval (SPLADE) and late interaction (ColBERT)
- Embedding model selection, dimensions, and Matryoshka representations
- Domain mismatch and fine-tuning embeddings with hard negatives
- Hybrid fusion (Reciprocal Rank Fusion vs learned score normalization)
04.2 Vector similarity and index fundamentals
- Cosine similarity, dot product, and Euclidean ($L_2$) distance equivalence
- Curse of dimensionality and recall vs latency vs memory trade-offs
- Flat exact search vs Approximate Nearest Neighbor (ANN)
- Inverted file indexes (IVF) and cluster probing (`nprobe`)
- Product Quantization (PQ) and Scalar Quantization (SQ8 / binary)
04.3 Graph-based ANN and vector databases
- HNSW (Hierarchical Navigable Small World) multi-layer graph traversal
- DiskANN / Vamana SSD-backed graphs for billion-scale vectors
- Filtered vector search (pre-filtering, post-filtering, single-stage HNSW predicates)
- Vector DB architectures (pgvector, Qdrant, Milvus, Pinecone, OpenSearch)
- Index mutability, deletes, compaction, and shard sizing
05. Retrieval-Augmented Generation (RAG) Architecture
05.1 Ingestion, parsing, and chunking pipelines
- Document parsers (PDF layout, tables, HTML, OCR, code ASTs)
- Chunking strategies (fixed-token, recursive, semantic, parent-child hierarchical)
- Chunk size vs overlap trade-offs and contextual retrieval headers
- Metadata extraction (source, timestamps, ACL tags, section paths)
- Incremental sync, content hashing, and deletion propagation
05.2 Query understanding and hybrid retrieval
- Query rewriting, expansion, and multi-query decomposition
- HyDE (Hypothetical Document Embeddings) and step-back prompting
- Intent classification and structured-SQL vs vector-index routing
- Hybrid dense + BM25 execution and RRF merging
- Handling freshness, temporal filters, and exact identifier queries
05.3 Reranking, context assembly, and citations
- Two-stage retrieval: fast recall + cross-encoder reranking
- Diversity deduplication (MMR) and lost-in-the-middle positioning
- Token budget packing and parent-document expansion
- Grounded citations, span provenance, and "no-answer" abstention
- Caching embeddings, retrieval results, and rerank scores
05.4 Multi-tenant security and RAG governance
- Pre-retrieval ACL filtering vs post-retrieval authorization
- Document-level permissions propagation from upstream sources
- PII redaction before indexing and tenant-isolated namespaces
- Evaluation of retrieval coverage vs generation faithfulness
- Compliance audit trails and right-to-be-forgotten deletes
06. LLM Application Engineering and Prompt Architecture
06.1 Prompt contracts and structured outputs
- System vs developer vs user prompt separation
- Few-shot example selection (static vs dynamic similarity-based)
- Structured outputs: JSON Schema, Pydantic validation, and retry-with-error
- Constrained decoding (CFG / regex / FSM token masking)
- Prompt versioning, templating, and regression diffs
06.2 Context engineering and prompt caching
- Context window budgeting (system, memory, retrieved chunks, tools, output)
- KV-prefix prompt caching (static prefix ordering, cache hit rates)
- Conversation summarization, sliding windows, and state compression
- Long-context needle-in-a-haystack failure modes
- Token counting and truncation invariants
06.3 Model routing, fallbacks, and cost engineering
- Tiered routing (deterministic rules → small model → frontier model)
- Semantic routing and complexity classifiers
- Multi-provider failover, hedging, and rate-limit quota pooling
- Streaming UX (SSE token streaming, partial JSON, cancellation)
- Cost-per-task modeling and unit economics
07. AI Agents, Tool Use, and Multi-Agent Orchestration
07.1 Agent execution loops and state machines
- Single-turn chains vs ReAct vs Plan-and-Execute vs DAG workflows
- Explicit state machines, checkpointing, and durable resume
- Step budgets, loop detection, and termination criteria
- Deterministic code orchestration vs autonomous model control
- Replayability and idempotent side effects
07.2 Tool calling and protocol contracts (MCP)
- JSON-schema tool definitions, descriptions, and strict parameter typing
- Parallel tool calls, error recovery, and structured tool errors
- Model Context Protocol (MCP) hosts, clients, servers, and capabilities
- Tool discovery, dynamic tool loading, and context bloat mitigation
- Idempotency keys and dry-run / read-only vs mutating tools
07.3 Agent memory architectures
- Working memory (scratchpads, artifacts, rolling context)
- Short-term session state and checkpoint stores
- Long-term semantic memory (vector/graph stores) and episodic memory
- Memory extraction, consolidation, conflict resolution, and decay
- Preventing memory poisoning and stale-fact hallucinations
07.4 Multi-agent coordination and human-in-the-loop
- Orchestrator-worker, router-specialist, and peer swarm topologies
- Context isolation between subagents and handoff contracts
- Human-in-the-loop (HITL) approval gates for high-impact actions
- Interruptibility, steering, and async notification patterns
- Bounded autonomy policies and escalation paths
08. Agent Execution, Sandboxing, and AI Security
08.1 Sandboxed code and tool execution
- OS containers vs gVisor vs KVM microVMs (Firecracker)
- Filesystem isolation, ephemeral workspaces, and read-only mounts
- Network egress allowlists, DNS pinning, and metadata-IP blocking
- CPU, memory, PID, and wall-clock cgroup/rlimit caps
- Artifact extraction and post-execution cleanup
08.2 Prompt injection and untrusted input defense
- Direct vs indirect prompt injection (web pages, PDFs, emails, tool outputs)
- Data/instruction separation and privilege tagging
- Confused-deputy attacks against connected tools and OAuth scopes
- Defense-in-depth (input classifiers, structural delimiters, dual-LLM checks)
- Canaries and behavioral anomaly detection
08.3 Credential boundaries, exfiltration, and guardrails
- Zero-trust secret injection (proxy-injected tokens, never in model context)
- Tool allowlists, parameter validators, and egress DLP scanning
- Output guardrails (PII redaction, toxicity, schema/policy enforcement)
- Bounded repair loops for generated code and SQL
- Tamper-evident audit logs of prompts, tool calls, and approvals
09. AI Evaluation, Quality, and Observability
09.1 Offline evaluation and LLM-as-a-judge
- Golden datasets, stratified failure slices, and adversarial suites
- Deterministic assertions (schema, regex, unit tests, execution)
- LLM-as-a-judge calibration, pairwise comparison, and position/verbosity bias
- Reference-based vs reference-free rubrics
- CI regression gates and variance handling (pass@k, majority vote)
09.2 RAG and agent trajectory evaluation
- Retrieval metrics (Recall@k, MRR, NDCG) vs generation metrics
- Faithfulness (groundedness), answer relevance, and context precision
- Agent trajectory evaluation (tool selection, argument accuracy, step efficiency)
- Goal completion rate vs token cost and wall-clock latency
- Failure taxonomy and error-analysis clustering
09.3 Online evaluation and AI observability
- OpenTelemetry GenAI semantic conventions and trace spans
- Token usage, TTFT, TPOT, cache hit rate, and cost attribution per tenant
- Online A/B testing, shadow deployments, and interleaving
- Implicit/explicit user signals (thumbs, edits, retries, abandonment)
- Prompt/model version correlation and drift alerting
10. Inference Serving, GPU Systems, and AI Infrastructure
10.1 Prefill, decode, and hardware bottlenecks
- Compute-bound prefill vs memory-bandwidth-bound autoregressive decode
- Arithmetic intensity, Tensor Cores, and HBM bandwidth limits
- Time To First Token (TTFT), Time Per Output Token (TPOT), and throughput
- KV cache capacity math and max batch-size limits
- Disaggregated prefill and decode serving pools
10.2 Batching, PagedAttention, and acceleration
- Static vs dynamic vs continuous (iteration-level) batching
- PagedAttention virtual memory blocks and prefix sharing (RadixAttention)
- Chunked prefill to protect decode SLOs from long prompts
- Speculative decoding (draft model, Medusa, Eagle)
- Tensor parallelism (NVLink) vs pipeline parallelism vs replica scaling
10.3 Inference gateways and production operations
- Token-bucket rate limiting by TPM (tokens/min) and RPM
- Semantic caching (embedding lookup) vs exact prompt-prefix caching
- Multi-region routing, cold-start weights streaming, and MIG/fractional GPUs
- Model registries, canary rollouts, and shadow traffic
- Provider failover and SLA/SLO error-budget management
11. Multimodal, Reasoning, and Emerging Patterns
11.1 Vision, audio, and multimodal pipelines
- Vision-Language Models (patch tokenization, OCR-free document parsing)
- Speech-to-Text, Text-to-Speech, and full-duplex voice-agent latency budgets
- Multimodal embeddings and cross-modal retrieval
- Media preprocessing, frame sampling, and bandwidth control
11.2 Reasoning models and test-time compute
- Chain-of-thought, tree-of-thought, and verifier-guided search
- Test-time compute scaling vs pre-training scaling
- Reasoning token budgets, latency trade-offs, and hidden-trace handling
- Combining symbolic solvers/verifiers with neural generators
12. AI System Design Case Studies
12.1 Enterprise cited RAG platform
- Hybrid ingestion, permission-aware chunking, and incremental sync
- Hybrid retrieval + cross-encoder reranking + grounded citations
- Latency/cost budgeting and multi-tenant isolation
- Evaluation harness and drift monitoring
- Trade-offs and failure recovery
12.2 AI incident triage and runbook assistant
- Alert/log ingestion, deduplication, and semantic clustering
- Historical incident retrieval + live telemetry tool calls
- Confidence thresholds, HITL approval, and escalation safety
- Feedback loop from resolved postmortems
- Operational SLOs and fallback path
12.3 Sandboxed AI code builder and repair loop
- Requirement decomposition and multi-file code generation
- MicroVM/container sandbox execution, build, and test harness
- Bounded repair loop with diff verification and max-retry caps
- Prompt-injection and supply-chain security controls
- Streaming progress UX and artifact export
12.4 Multi-model AI gateway and high-throughput inference platform
- Unified OpenAI-compatible gateway, TPM quotas, and semantic/prefix cache
- Tiered routing, fallback cascades, and vLLM/PagedAttention cluster sizing
- Token-level observability and per-tenant cost attribution
- Canary model evaluation and circuit breakers
- Scaling math and bottlenecks
13. AI Tooling, Practical Projects, and Mastery
13.1 Python AI engineering stack and tooling
- PyTorch, Hugging Face Transformers, vLLM, and llama.cpp
- Vector DB clients, orchestration (LangGraph / custom state machines), and MCP SDKs
- Evaluation harnesses, synthetic test generators, and OTel tracing
- Reproducible environments (`uv`, lockfiles, GPU container images)
- Structured output libraries (Pydantic / Instructor)
13.2 Progressive AI engineering projects
- Tiered deterministic + LLM classifier (maps to Trim #31 — Proposed design / verify)
- Cited enterprise RAG platform (maps to AiKnow #32 — Proposed design)
- Incident triage agent (maps to Sortwise #33 — Proposed design / verify)
- Sandboxed code runner & app builder (maps to Kiln #19, Proofline #37, Shipshape #38 — Proposed design / verify)
- Agent evals & workflow orchestrator (maps to Gauge #35, Weave #36 — Proposed design)
13.3 AI system design interviews and mastery
- Framing AI vs non-AI components (when NOT to use an LLM)
- Latency, VRAM, and token unit-economics estimation drills
- Designing evals, safety boundaries, and fallback loops in interviews
- Reviewing AI failure modes (hallucination, injection, cost blowup)
- 8-stage mastery tracking rubric
