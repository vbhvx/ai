# Chapter 05 — Retrieval-Augmented Generation (RAG)

[← Chapter 04 — Embeddings, Vector Search & Retrieval](04-embeddings-vector-search-and-retrieval.md) · [Roadmap Hub](README.md) · [Next: Chapter 06 — LLM Application Engineering & Prompting →](06-llm-application-engineering-and-prompting.md)

> **Deep Reference:** [Section 05 Overview](../docs/05-retrieval-augmented-generation-architecture/README.md) · [05.1 Ingestion & Chunking](../docs/05-retrieval-augmented-generation-architecture/05.1-ingestion-parsing-and-chunking-pipelines.md) · [05.2 Query & Hybrid Retrieval](../docs/05-retrieval-augmented-generation-architecture/05.2-query-understanding-and-hybrid-retrieval.md) · [05.3 Reranking & Citations](../docs/05-retrieval-augmented-generation-architecture/05.3-reranking-context-assembly-and-citations.md) · [05.4 Multi-Tenant Governance](../docs/05-retrieval-augmented-generation-architecture/05.4-multi-tenant-security-and-rag-governance.md)

---

## Overview & Mental Model

RAG replaces brittle parametric memorization with **runtime evidence grounding**: fetch only authorized, up-to-date source spans, verify relevance with a high-precision reranker, pack them cleanly inside the context budget, and force every generated claim to cite verifiable spans or abstain.

- **Mental model:** Think of RAG as an **investigative paralegal + courtroom brief**. The **ingestion pipeline** organizes binders with tabs, tables, and redactions; **query understanding + hybrid retrieval** pulls 50–100 candidate pages across lexical and semantic indexes filtered by **clearance (ACLs)**; the **reranker** acts like a senior associate selecting the 6 sharpest pages; and the **LLM** drafts an answer citing exact paragraph IDs—saying *"insufficient evidence"* rather than inventing facts.

```mermaid
flowchart LR
  Docs["PDFs, HTML, Code, SQL"] --> Parse["Layout Parse + PII Scrub + ACLs"]
  Parse --> Index["Hybrid Index (Dense + BM25)"]
  User["User Query + Auth Token"] --> Rewrite["Query Rewrite & Intent Route"]
  Rewrite --> ACL["Pre-Retrieval ACL Filter"]
  ACL --> Index
  Index --> Rerank["Cross-Encoder Rerank + MMR"]
  Rerank --> Pack["Parent Expansion & Budget Pack"]
  Pack --> Gen["Cited Generation or Abstain"]
```

---

## 05.1 Ingestion, Parsing, and Chunking Pipelines

Deep reference: [05.1 Ingestion, parsing, and chunking pipelines](../docs/05-retrieval-augmented-generation-architecture/05.1-ingestion-parsing-and-chunking-pipelines.md)

### Document parsers (PDF layout, tables, HTML, OCR, code ASTs)
- Naive `pdftotext` scrambles multi-column PDFs and flattens tables into unreadable gibberish—causing the majority of silent RAG failures.
- Use layout-aware parsers (Docling, Unstructured, VLM/OCR pipelines) that preserve reading order, emit Markdown/HTML tables, and parse source code via **Tree-sitter ASTs** (splitting cleanly at class/function boundaries rather than mid-line).

### Chunking strategies (fixed-token, recursive, semantic, parent-child hierarchical)
- **Fixed-token:** Simple, fast, predictable, but slices mid-sentence and breaks tables.
- **Recursive structural:** Splits along natural boundaries (`# Headings` $\to$ `\n\n` $\to$ sentences $\to$ tokens). Best general default.
- **Semantic chunking:** Splits where adjacent sentence embedding similarity drops; expensive at ingest and inconsistently sized.
- **Parent-child (small-to-big):** Index crisp small child chunks (150–300 tokens) for accurate vector matching, then swap in the larger parent section (800–1500 tokens) at generation time so the LLM sees full surrounding context.

### Chunk size vs overlap trade-offs and contextual retrieval headers
- Small chunks (128–256 tokens) sharpen embedding specificity (less topic dilution) but lose surrounding logic; large chunks (1024+ tokens) keep context but dilute vector similarity. Overlap (10–15%) prevents boundary clipping.
- **Contextual retrieval headers:** Prepend document title, section path, and a 1–2 sentence situational summary (e.g., *"From Acme Q3 2026 Security Policy > Auth > MFA:"*) to every chunk *before* embedding and BM25 indexing—eliminating orphaned pronoun/reference chunks.

### Metadata extraction (source, timestamps, ACL tags, section paths)
- Store structured metadata alongside every chunk: `doc_id`, `chunk_id`, `source_uri`, `updated_at`, `tenant_id`, `acl_principals`, `heading_path`, and `content_hash`. Enables temporal filtering, exact citations, and hard security boundaries.

### Incremental sync, content hashing, and deletion propagation
- Never re-embed unchanged corpora nightly. Track `(doc_id, content_hash)` per file/section: skip unchanged hashes, upsert modified chunks, and **explicitly delete stale chunk IDs** when source documents are edited or removed (or you will cite deleted policies!).

---

## 05.2 Query Understanding and Hybrid Retrieval

Deep reference: [05.2 Query understanding and hybrid retrieval](../docs/05-retrieval-augmented-generation-architecture/05.2-query-understanding-and-hybrid-retrieval.md)

### Query rewriting, expansion, and multi-query decomposition
- Raw conversational queries (*"Why did it fail again yesterday?"*) fail retrieval without context.
- **Contextual rewriting** resolves coreference using conversation history into standalone search queries; **multi-query decomposition** splits compound questions (*"Compare SLA and pricing of Tier A vs Tier B"*) into independent sub-queries merged before reranking.

### HyDE (Hypothetical Document Embeddings) and step-back prompting
- **HyDE:** Prompt an LLM to generate a plausible hypothetical answer passage and embed *that* instead of the short user question—bridging the vocabulary gap between terse questions and declarative docs. Trade-off: adds generation latency and risks hallucinated jargon steering retrieval astray on specialized IDs.
- **Step-back prompting:** Abstracts a specific edge-case question into the underlying principle/policy query to fetch foundational rules alongside specific details.

### Intent classification and structured-SQL vs vector-index routing
- Vector search cannot reliably compute `COUNT(*)`, `SUM()`, `AVG()`, or exact multi-field aggregations (*"How many P1 outages happened in us-east-1 in Q2?"*).
- Route analytical/tabular queries to a **Text-to-SQL / structured API path**, exact lookups to **BM25/SQL**, and unstructured prose questions to **hybrid RAG**.

### Hybrid dense + BM25 execution and RRF merging
- Run dense bi-encoder ANN and sparse BM25 in parallel (fetching e.g. top-50 from each), merge via **Reciprocal Rank Fusion (RRF)** (`04.1`), and pass the combined top-40–100 deduplicated candidates to reranking.

### Handling freshness, temporal filters, and exact identifier queries
- Extract explicit time windows (*"last week"*, *"2026 policy"*) into hard metadata filters or time-decay boosts (`exp(-λ * age)`), and ensure exact IDs (`INC-4821`, `CVE-2025-1234`) bypass aggressive stemming in BM25.

---

## 05.3 Reranking, Context Assembly, and Citations

Deep reference: [05.3 Reranking, context assembly, and citations](../docs/05-retrieval-augmented-generation-architecture/05.3-reranking-context-assembly-and-citations.md)

### Two-stage retrieval: fast recall + cross-encoder reranking
- Bi-encoders compress doc and query separately, missing subtle token interactions (negation, exact conditionals).
- **Stage 1 (Fast recall):** Retrieve top-50–100 in <20 ms.
- **Stage 2 (Cross-encoder reranker):** Feeds `[CLS] query [SEP] chunk [SEP]` jointly through full self-attention—dramatically lifting NDCG@5 and precision while running on only ~50 candidates (~30–100 ms on GPU).

### Diversity deduplication (MMR) and lost-in-the-middle positioning
- **MMR (Maximal Marginal Relevance):** Penalizes chunks nearly identical to already-selected chunks so 5 slots aren't wasted on 5 overlapping copies of the same paragraph.
- **Lost-in-the-middle:** LLMs attend strongly to the **start** and **end** of context and under-attend to the middle. Place highest-scoring chunks at the very beginning and very end of the evidence block, or keep total packed chunks lean ($k \le 5\text{–}8$).

### Token budget packing and parent-document expansion
- Enforce deterministic token budgets (`system + query + packed_chunks + reserved_output <= context_limit`). Deduplicate overlapping child hits before expanding to parent sections so the same parent text isn't injected twice.

### Grounded citations, span provenance, and "no-answer" abstention
- Tag every context chunk with `[doc_1]`, `[doc_2]` and instruct the model to cite inline `[doc_k]` for every factual claim, backed by programmatic verification that cited IDs actually exist in the retrieved set.
- **Abstention:** When max reranker score falls below a calibrated threshold $\tau$ (or evidence is contradictory), short-circuit or force *"I cannot verify this from the authorized documents"* rather than guessing.

### Caching embeddings, retrieval results, and rerank scores
- Cache query embeddings (exact normalized string hash), stable retrieval sets (keyed by `query_hash + acl_fingerprint + corpus_version`), and cross-encoder `(query, chunk_hash)` scores to cut P95 latency and API cost.

---

## 05.4 Multi-Tenant Security and RAG Governance

Deep reference: [05.4 Multi-tenant security and RAG governance](../docs/05-retrieval-augmented-generation-architecture/05.4-multi-tenant-security-and-rag-governance.md)

### Pre-retrieval ACL filtering vs post-retrieval authorization
- **Never** rely solely on post-retrieval filtering or LLM instructions (*"ignore confidential docs"*): post-filtering returns 0 results when top-20 hits belong to restricted folders, and prompt injection can leak unredacted context!
- Enforce **pre-retrieval ACL filtering** inside the vector/BM25 query predicate (`tenant_id = X AND acl_principals && user_groups`) plus isolated tenant collections/namespaces for strict isolation.

### Document-level permissions propagation from upstream sources
- Upstream permissions (Google Drive, Confluence, GitHub, SharePoint) change asynchronously. Maintain a fast **permission-sync webhook / CDC pipeline** (or external ReBAC like SpiceDB/OpenFGA) so revoked access takes effect immediately—don't wait for a nightly document re-index.

### PII redaction before indexing and tenant-isolated namespaces
- Redact secrets, tokens, and sensitive PII before generating embeddings or storing chunks unless explicitly required by the business use case; embeddings themselves can leak memorized phrases under inversion attacks.

### Evaluation of retrieval coverage vs generation faithfulness
- Always debug RAG in **two decoupled halves** (`09.2`):
  - **Retrieval failed** (Context Recall low): chunking, parser, embedding mismatch, or ACL over-filtering broke before the LLM even saw the answer.
  - **Generation failed** (Faithfulness / Answer Relevance low): the right chunk was in context, yet the LLM hallucinated, missed negation, or omitted citations.

### Compliance audit trails and right-to-be-forgotten deletes
- Log `(request_id, user_id, acl_snapshot, retrieved_chunk_ids, model_version, cited_ids)` for auditability, and index `doc_id` / `user_id` cleanly so GDPR/CCPA delete requests purge chunks, lexical terms, caches, and backups within SLA.

---

## Key Trade-offs

| Decision | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Chunking | Fixed-size tokens | Parent-child + contextual headers | Use **Parent-child + contextual headers** for structured enterprise docs |
| Retrieval | Single-stage dense | Hybrid (Dense + BM25) + Cross-encoder | **Hybrid + Rerank** is the production baseline for precision & recall |
| Access control | Post-retrieval check | Pre-retrieval ACL predicate / namespace | **Pre-retrieval ACL** is mandatory to prevent empty results and leaks |
| Unknown answers | Best-effort guess | Rerank threshold $\tau$ + abstention | Gate low-confidence retrievals with explicit **no-answer abstention** |

---

## Interview Takeaways

1. **Debug retrieval before tweaking the prompt:** 70%+ of "LLM hallucination" bugs in RAG are actually broken PDF tables, split definitions across chunks, or missing BM25 hybrid search.
2. **Pre-retrieval ACLs + async permission sync:** Decouple document content re-embedding from ACL group updates so access revocation propagates in seconds without re-vectorizing gigabytes of text.
3. **Why small-to-big (parent-child) + cross-encoder wins:** Small chunks sharpen bi-encoder recall; reranking filters false positives; parent expansion restores full reasoning context; lost-in-the-middle ordering keeps top facts at the edges.
4. **Vector search cannot count:** Always ask in an interview whether queries need aggregations/joins—if yes, add a structured SQL/API router alongside vector RAG.

---

[← Chapter 04 — Embeddings, Vector Search & Retrieval](04-embeddings-vector-search-and-retrieval.md) · [Roadmap Hub](README.md) · [Next: Chapter 06 — LLM Application Engineering & Prompting →](06-llm-application-engineering-and-prompting.md)
