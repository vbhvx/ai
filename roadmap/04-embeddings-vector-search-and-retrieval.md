# Chapter 04 — Embeddings, Vector Search, and Retrieval Foundations

[← Chapter 03 — Pre-Training, Post-Training & Adaptation](03-pre-training-post-training-and-adaptation.md) · [Roadmap Hub](README.md) · [Next: Chapter 05 — Retrieval-Augmented Generation (RAG) →](05-retrieval-augmented-generation.md)

> **Deep Reference:** [Section 04 Overview](../docs/04-embeddings-vector-search-and-retrieval-foundations/README.md) · [04.1 Representations](../docs/04-embeddings-vector-search-and-retrieval-foundations/04.1-dense-sparse-and-hybrid-representations.md) · [04.2 Similarity & Indexes](../docs/04-embeddings-vector-search-and-retrieval-foundations/04.2-vector-similarity-and-index-fundamentals.md) · [04.3 Graph ANN & Vector DBs](../docs/04-embeddings-vector-search-and-retrieval-foundations/04.3-graph-based-ann-and-vector-databases.md)

---

## Overview & Mental Model

Before an LLM can reason over private or live knowledge, retrieval systems must turn documents and queries into searchable representations and locate top-$k$ neighbors in milliseconds across millions or billions of vectors.

- **Mental model:** Searching a massive library works best with **two complementary indexes**: a **lexical index (BM25/SPLADE)** for exact part numbers, error codes, and rare identifiers, and a **semantic vector index (HNSW / DiskANN)** for paraphrases and conceptual similarity. Exact $O(N \cdot d)$ brute-force scans die above ~100k vectors, so production search trades tiny recall loss for $100\times$ speed using **clustering (IVF)**, **compression (PQ/SQ)**, or **navigable small-world graphs (HNSW)**.

```mermaid
flowchart LR
  Query["User Query"] --> Dense["Bi-Encoder Dense Vec"]
  Query --> Sparse["BM25 / SPLADE Lexical"]
  Dense --> HNSW["HNSW or DiskANN + Filters"]
  Sparse --> Inv["Inverted Index"]
  HNSW --> RRF["Reciprocal Rank Fusion (RRF)"]
  Inv --> RRF
  RRF --> TopK["Top-K Candidates -> Reranker (Sec 05)"]
```

---

## 04.1 Dense, Sparse, and Hybrid Representations

Deep reference: [04.1 Dense, sparse, and hybrid representations](../docs/04-embeddings-vector-search-and-retrieval-foundations/04.1-dense-sparse-and-hybrid-representations.md)

### Bi-encoder dense embeddings vs sparse lexical BM25
- **Bi-encoder (dense):** Encodes query $E(q)$ and document $E(d)$ independently into $\mathbb{R}^d$ ($d \approx 384\dots 3072$). Fast at query time (doc vectors precomputed), excels at synonyms and conceptual meaning, but compresses an entire chunk into one vector—blurring exact entities (`ERR_4092`, SKU IDs).
- **BM25 (sparse):** Exact term-frequency with saturation and inverse document frequency (IDF) weighting. Zero GPU cost, unbeatable for exact acronyms, names, code symbols, and IDs, but blind to synonyms ("car" vs. "automobile").

### Learned sparse retrieval (SPLADE) and late interaction (ColBERT)
- **SPLADE:** Uses an MLM head to project text into a sparse vocabulary-sized vector ($|V| \approx 30\text{k}$), automatically adding learned synonym expansions while staying compatible with inverted indexes.
- **ColBERT (late interaction):** Keeps **per-token** vectors for both query and document and scores $\sum_{i \in q} \max_{j \in d} q_i^T d_j$ (MaxSim). Preserves fine-grained token matching (nearly cross-encoder quality at much lower latency), at the cost of $10$–$100\times$ larger index storage unless quantized.

### Embedding model selection, dimensions, and Matryoshka representations
- Choose models matching domain, language, and sequence length (512 vs. 8192 tokens) using domain-relevant evals—not generic MTEB leaderboards alone.
- **Matryoshka Representation Learning (MRL):** Trains early dimensions of a vector (e.g., first 256 of 1536 dims) to carry the coarsest semantic signal. Allows fast first-pass search on truncated 256-d vectors ($6\times$ less RAM) followed by rescoring with full 1536-d vectors.

### Domain mismatch and fine-tuning embeddings with hard negatives
- Out-of-the-box embeddings struggle on specialized jargon (legal clauses, internal microservices, medical codes).
- Fine-tune bi-encoders with **InfoNCE + hard negatives** (documents that look lexically close to the query or ranked high by BM25, yet are wrong—often mined by a stronger cross-encoder). Watch out for **false negatives** during mining!

### Hybrid fusion (Reciprocal Rank Fusion vs learned score normalization)
- Dense cosine scores ($\in [0.4, 0.9]$) and unbounded BM25 scores ($\in [0, 45]$) live on incompatible scales.
- **RRF (Reciprocal Rank Fusion):** Score-free rank combination: $\text{RRF}(d) = \sum_{r \in R} \frac{1}{k + \text{rank}_r(d)}$ (typically $k=60$). Robust out of the box with zero tuning.
- **Weighted linear / learned normalization:** Min-max or $z$-score calibration ($\alpha \cdot \tilde{s}_{\text{dense}} + (1-\alpha) \cdot \tilde{s}_{\text{sparse}}$) can outperform RRF when score magnitudes carry confidence, if calibrated per corpus.

---

## 04.2 Vector Similarity and Index Fundamentals

Deep reference: [04.2 Vector similarity and index fundamentals](../docs/04-embeddings-vector-search-and-retrieval-foundations/04.2-vector-similarity-and-index-fundamentals.md)

### Cosine similarity, dot product, and Euclidean ($L_2$) distance equivalence
- $\cos(u, v) = \frac{u \cdot v}{\|u\|_2 \|v\|_2}$ and $\|u - v\|_2^2 = \|u\|_2^2 + \|v\|_2^2 - 2(u \cdot v)$.
- When vectors are **L2-normalized** ($\|u\|_2 = \|v\|_2 = 1$), cosine similarity, inner product, and negative squared $L_2$ distance produce the **exact same ranking**—allowing fast dot-product SIMD kernels instead of norm divisions.

### Curse of dimensionality and recall vs latency vs memory trade-offs
- In high dimensions ($d=1536$), random points concentrate on hypersphere shells and distances between nearest and farthest points shrink relatively, breaking classic space-partitioning trees ($k$-d trees degrade to brute force).
- Every ANN index sits on a three-way Pareto frontier: **Recall@k vs. Query Latency (QPS) vs. RAM/Disk Footprint**.

### Flat exact search vs Approximate Nearest Neighbor (ANN)
- **Flat (brute force):** Scans every vector—100% recall, zero index build cost, optimal below ~50k–100k vectors or inside small tenant partitions.
- **ANN:** Accepts 1–5% recall miss to cut search complexity from $O(N \cdot d)$ to sublinear $O(\log N \cdot d)$, enabling single-digit millisecond P99 at 10M+ vectors.

### Inverted file indexes (IVF) and cluster probing (`nprobe`)
- Partitions vector space into $K$ Voronoi cells via $k$-means (`nlist`, e.g., $4\sqrt{N}$). At query time, compares query against $K$ centroids and scans only the closest **`nprobe`** clusters. Increasing `nprobe` monotonically raises recall at the cost of linear latency growth.

### Product Quantization (PQ) and Scalar Quantization (SQ8 / binary)
- **SQ8:** Quantizes each float32 component to 1 byte (int8) $\rightarrow$ **$4\times$ memory reduction**, minimal recall drop.
- **Binary quantization (BQ):** 1 bit per dimension ($\text{sign}(x)$) $\rightarrow$ **$32\times$ compression** + ultra-fast Hamming/popcount distance; best on high-dim ($d \ge 1024$) normalized vectors with oversampling + rescoring.
- **PQ:** Splits a $d$-dim vector into $m$ sub-vectors, quantizing each sub-vector to 1 byte (256 centroids per subspace) $\rightarrow$ **$16$–$64\times$ compression**, computing distances via fast precomputed lookup tables (ADC). Always rescore top candidates with uncompressed vectors if possible.

---

## 04.3 Graph-Based ANN and Vector Databases

Deep reference: [04.3 Graph-based ANN and vector databases](../docs/04-embeddings-vector-search-and-retrieval-foundations/04.3-graph-based-ann-and-vector-databases.md)

### HNSW (Hierarchical Navigable Small World) multi-layer graph traversal
- Builds a hierarchy of proximity graphs (like a multi-level skip list): sparse long-range highway edges at upper layers for coarse jumps, dense short-range neighborhood edges at layer 0 for fine convergence.
- Key knobs: **`M`** (edges per node, controls RAM & connectivity), **`efConstruction`** (build search width), **`efSearch`** (query beam width trading latency for recall). Achieves top recall/QPS, **but requires holding vectors + graph edges in RAM** (expensive at billion scale).

### DiskANN / Vamana SSD-backed graphs for billion-scale vectors
- Uses a single-layer Vamana graph with long-range edges stored on NVMe SSD, keeping only PQ-compressed vectors in RAM. Minimizes SSD random IOPS via beam search and async page reads—scaling to billions of vectors at $10\times$ lower RAM cost than HNSW.

### Filtered vector search (pre-filtering, post-filtering, single-stage HNSW predicates)
- **Post-filtering:** Run ANN for top-$k$, then drop disallowed ACL/metadata items $\rightarrow$ **catastrophic under selective filters** (e.g., 1% match rate returns 0 results!).
- **Pre-filtering:** Evaluate metadata bitset first, then brute-force flat scan matching IDs $\rightarrow$ fast when selectivity is high (few matches), slow when 90% of corpus matches.
- **Single-stage filtered HNSW:** Checks metadata bitset *during* graph traversal (falling back to exact scan below selectivity threshold) to avoid graph-disconnection dead ends.

### Vector DB architectures (pgvector, Qdrant, Milvus, Pinecone, OpenSearch)
- **pgvector (PostgreSQL):** Unifies relational ACL joins, transactions, and HNSW/IVFFlat in one DB—ideal up to tens of millions of vectors when ACID consistency and simple ops win.
- **Dedicated engines (Qdrant, Milvus, Weaviate):** Segment-based storage, payload indexes, quantization + hybrid dense/sparse + distributed sharding for 100M+ scale.
- **Search engines (OpenSearch/Elasticsearch):** First-class BM25 + Lucene HNSW in existing observability/enterprise search stacks.
- **Managed serverless (Pinecone, Turbopuffer):** Zero cluster ops, object-storage-backed cold/warm tiers.

### Index mutability, deletes, compaction, and shard sizing
- HNSW doesn't delete nodes in place cleanly—deleting breaks graph navigation paths! Engines mark **tombstone bitsets** and periodically run **background segment compaction/rebuilds** (watch out for write amplification and CPU spikes during compaction).
- Size shards so active working indexes fit comfortably in page cache / RAM with headroom for merges and concurrent queries.

---

## Key Trade-offs

| Decision | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Representation | Dense only | Hybrid (Dense + BM25 + RRF) | Default to **Hybrid + RRF**; fixes exact SKU/ID/error-code blind spots |
| Index type | HNSW in RAM | DiskANN / IVF-PQ | **HNSW (+SQ8)** up to ~50M vectors for lowest P99; **DiskANN/PQ** when RAM cost dominates |
| Filtered search | Post-filter | Single-stage / adaptive pre-filter | Never rely on fixed-`k` post-filtering for multi-tenant ACLs or selective filters |
| Vector store | `pgvector` | Dedicated Vector DB | Pick **`pgvector`** for transactional joins & $<20\text{M}$ vectors; dedicated engine for billion-scale or heavy hybrid filtering |

---

## Interview Takeaways

1. **Why cosine = dot product on normalized embeddings:** Normalization removes magnitude, unifying ranking order and enabling raw inner-product SIMD acceleration.
2. **Filtered HNSW failure mode:** Explain why post-filtering collapses to empty results under 1% tenant selectivity, and why naive pre-filtering disconnects the HNSW graph unless adaptive fallback or graph-aware traversal is used.
3. **HNSW RAM back-of-the-envelope:** 10M vectors $\times$ 1536 dims $\times$ 4 bytes = **61.4 GB** raw vectors alone, plus ~1–2 GB for graph links (`M=16`). SQ8 + 512-d Matryoshka cuts that to **~5.1 GB** ($12\times$ savings!).
4. **ColBERT vs. Bi-encoder vs. Cross-encoder:** Bi-encoder = 1 vector/doc (fastest, coarsest); ColBERT = token vectors/doc (late interaction MaxSim); Cross-encoder = full joint attention over $(q, d)$ (highest accuracy, used only as top-$N$ reranker).

---

[← Chapter 03 — Pre-Training, Post-Training & Adaptation](03-pre-training-post-training-and-adaptation.md) · [Roadmap Hub](README.md) · [Next: Chapter 05 — Retrieval-Augmented Generation (RAG) →](05-retrieval-augmented-generation.md)
