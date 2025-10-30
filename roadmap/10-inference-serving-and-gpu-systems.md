# Chapter 10 — Inference Serving, GPU Systems, and AI Infrastructure

[← Chapter 09 — AI Evaluation, Quality & Observability](09-ai-evaluation-quality-and-observability.md) · [Roadmap Hub](README.md) · [Next: Chapter 11 — Multimodal & Reasoning Systems →](11-multimodal-and-reasoning-systems.md)

> **Deep Reference:** [Section 10 Overview](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/README.md) · [10.1 Prefill & Decode](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.1-prefill-decode-and-hardware-bottlenecks.md) · [10.2 Batching & PagedAttention](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.2-batching-pagedattention-and-acceleration.md) · [10.3 Inference Gateways](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.3-inference-gateways-and-production-operations.md)

---

## Overview & Mental Model

LLM inference is actually **two completely different hardware workloads** sharing one model: **Prefill** (parallel matrix-multiply across all input tokens, **compute-bound**) and **Decode** (autoregressive generation of 1 token at a time per request, **memory-bandwidth-bound**). Production GPU systems maximize utilization by batching decode steps continuously without starving prefill latency.

- **Mental model:** Think of an inference GPU as a factory with two bottlenecks: **Prefill** is a bulk press stamping all prompt tokens simultaneously (limited by Tensor Core FLOPs/s), while **Decode** is reading the entire multi-gigabyte model weights + KV cache from HBM for every single output token (limited by GB/s memory bandwidth). **Continuous batching** keeps the HBM bus busy across dozens of concurrent requests, **PagedAttention** eliminates KV memory fragmentation like OS virtual memory, and **Inference Gateways** protect those GPUs with TPM rate limits, prefix/semantic caches, and fallback routing.

```mermaid
flowchart LR
  Client["Client Request"] --> GW["AI Gateway (TPM Limit, Cache, Route)"]
  GW -->|"Prefix Cache Hit"| KV["Reuse Radix KV Blocks"]
  GW -->|"New Prompt"| Pre["Prefill Pool / Chunked Prefill (Compute-Bound)"]
  Pre --> KV
  KV --> Dec["Decode Engine (HBM-BW Bound + PagedAttention + Continuous Batching)"]
  Dec -->|"SSE Tokens"| Client
```

---

## 10.1 Prefill, Decode, and Hardware Bottlenecks

Deep reference: [10.1 Prefill, decode, and hardware bottlenecks](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.1-prefill-decode-and-hardware-bottlenecks.md)

### Compute-bound prefill vs memory-bandwidth-bound autoregressive decode
- **Prefill:** Processes all $L_{\text{in}}$ prompt tokens in parallel as dense GEMMs (`[L_in, d] x [d, d]`). Arithmetic intensity is high ($\propto L_{\text{in}}$), saturating Tensor Cores (**compute-bound**).
- **Decode:** Generates 1 token per request per forward pass (`[B, d] x [d, d]`). At batch size $B=1$, you read all $W$ weight bytes from HBM to perform only $\sim 2W$ FLOPs (arithmetic intensity $\approx 1$ FLOP/byte vs. H100's $\sim 295$ FLOP/byte ridge point!). Thus decode is overwhelmingly **HBM-bandwidth-bound** until $B$ grows large.

### Arithmetic intensity, Tensor Cores, and HBM bandwidth limits
- **Roofline model:** $\text{Achievable TFLOP/s} = \min(\text{Peak Compute}, \text{Arithmetic Intensity} \times \text{HBM Bandwidth})$.
- Example (H100 SXM: ~989 TFLOP/s FP16, ~3.35 TB/s HBM3): At $B=1$ on a 70B FP16 model (140 GB weights), reading weights once takes $\ge \frac{140\text{ GB}}{3.35\text{ TB/s}} \approx 41.8\text{ ms}$ ($\le 24\text{ tok/s}$ physical ceiling!). Increasing batch size $B$ amortizes that single weight read across $B$ tokens simultaneously.

### Time To First Token (TTFT), Time Per Output Token (TPOT), and throughput
- **TTFT:** Latency from request arrival to first streamed token (driven by queueing + prefill compute).
- **TPOT (Inter-Token Latency):** Milliseconds per generated output token during decode (human reading speed comfort $\le 30\text{–}50\text{ ms/tok}$).
- **Goodput / Throughput:** Total output tokens/sec delivered *while meeting both TTFT and TPOT SLOs*.

### KV cache capacity math and max batch-size limits
- Available KV memory $= \text{GPU\_VRAM} - \text{Weights} - \text{CUDA\_Graph\_Activations\_Overhead}$.
- **Max concurrent sequences** $= \lfloor \text{KV\_VRAM} / (\text{Avg\_Seq\_Len} \times \text{KV\_Bytes\_Per\_Token}) \rfloor$.
- Example (80 GB H100, Llama-3-8B FP16 = 16 GB weights, ~56 GB left for KV at 128 KiB/tok from `02.3`): holds $\sim 458\text{k}$ total cached tokens $\Rightarrow$ ~114 concurrent 4k-token requests, or only ~14 concurrent 32k-token requests!

### Disaggregated prefill and decode serving pools
- Colocating prefill and decode on the same GPU causes **prefill-decode interference**: one incoming 32k-token prompt stalls decode TPOT for every active streaming user!
- **Disaggregation** (Splitwise, DistServe, Mooncake, Dynamo) runs dedicated **Prefill workers** (optimized for high compute/TTFT) that transfer computed KV blocks over RDMA/NVLink to **Decode workers** (optimized for high batch size/TPOT).

---

## 10.2 Batching, PagedAttention, and Acceleration

Deep reference: [10.2 Batching, PagedAttention, and acceleration](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.2-batching-pagedattention-and-acceleration.md)

### Static vs dynamic vs continuous (iteration-level) batching
- **Static / Dynamic request-level batching:** Waits for the slowest longest sequence in the batch to finish `EOS` before returning or admitting new requests—wasting up to 50%+ GPU cycles on padding/idle slots.
- **Continuous (iteration-level) batching (Orca/vLLM):** Schedules at **every single forward step**! Finished requests exit immediately and queued requests enter on the very next decode iteration, maximizing GPU utilization.

### PagedAttention virtual memory blocks and prefix sharing (RadixAttention)
- Pre-allocating contiguous max-length KV buffers wastes **60–80%** of VRAM to internal/external fragmentation.
- **PagedAttention (vLLM):** Splits each sequence's KV cache into non-contiguous fixed-size **KV blocks** (e.g., 16 tokens/block) mapped via a block table—achieving $<4\%$ memory waste and copy-on-write beam/parallel sampling.
- **RadixAttention (SGLang) / Automatic Prefix Caching:** Organizes cached KV blocks in a **radix tree** indexed by token prefix hashes, letting requests with shared system prompts, tool schemas, or RAG docs reuse precomputed KV blocks in $O(1)$ without recomputing prefill.

### Chunked prefill to protect decode SLOs from long prompts
- Breaks a massive incoming prompt (e.g., 32k tokens) into smaller chunks (e.g., 512–2048 tokens) interleaved with ongoing 1-token decode steps in the same batch—capping TPOT spikes without needing separate GPU pools.

### Speculative decoding (draft model, Medusa, Eagle)
- Exploits decode's idle Tensor Cores: a tiny fast **draft model** (or lightweight Medusa/Eagle prediction heads) speculates $\gamma$ candidate tokens cheaply, and the **target model** verifies all $\gamma + 1$ positions in **one single parallel forward pass** (same HBM weight read!).
- Exact rejection sampling guarantees **mathematically identical output distribution** to the target model while delivering $1.8$–$3\times$ speedup on predictable text (code, JSON, RAG summarization).

### Tensor parallelism (NVLink) vs pipeline parallelism vs replica scaling
- **Data Parallel / Replicas:** Best throughput scaling whenever the model fits on 1 GPU (`FP8`/`W4A16` reduces GPU count!).
- **Tensor Parallelism (TP):** Splits attention heads & MLP columns across GPUs *within one node* over **NVLink** (`TP=2/4/8`); cuts latency via parallel compute + fast all-reduce, never span TP over slow Ethernet.
- **Pipeline Parallelism (PP):** Splits layers across nodes when model exceeds 1 node; increases total throughput, adds inter-node latency.

---

## 10.3 Inference Gateways and Production Operations

Deep reference: [10.3 Inference gateways and production operations](../docs/10-inference-serving-gpu-systems-and-ai-infrastructure/10.3-inference-gateways-and-production-operations.md)

### Token-bucket rate limiting by TPM (tokens/min) and RPM
- Standard HTTP RPM limits fail for LLMs: 10 requests with 50k tokens each saturate a cluster faster than 1,000 short 100-token requests.
- Gateways enforce dual **TPM + RPM token buckets** per tenant: reserve `estimated_input_tokens + max_output_tokens` upfront, then **reconcile actual usage** post-stream so noisy neighbors cannot starve shared capacity.

### Semantic caching (embedding lookup) vs exact prompt-prefix caching
- **Exact / Prefix KV caching:** Exact byte/token-prefix match—zero semantic risk, cuts prefill compute & TTFT.
- **Semantic caching:** Embeds the user query and returns a cached full response if cosine similarity $> 0.95$—cuts cost/latency to near zero for repetitive FAQs, **but dangerous** for stateful, personalized, or temporal queries unless scoped strictly by `(tenant_id, acl_hash, prompt_version, ttl)`.

### Multi-region routing, cold-start weights streaming, and MIG/fractional GPUs
- Route geographically for latency and quota failover; accelerate autoscaling cold starts using local NVMe caches, tensor-deserializer streaming (`Run:ai Model Streamer` / `safetensors` zero-copy), and **NVIDIA MIG** hardware partitions for isolated smaller SLMs/rerankers.

### Model registries, canary rollouts, and shadow traffic
- Pin exact immutable weights digests, tokenizer configs, and quantization recipes in a registry; roll out engine/quantization changes behind shadow traffic and 1–5% canaries gated on schema error rates, TPOT, and eval judges (`09.3`).

### Provider failover and SLA/SLO error-budget management
- Define explicit **TTFT P95**, **TPOT P95**, and **availability SLOs**. When error budgets burn, shed non-critical batch workloads, degrade gracefully from frontier to smaller models, or fail over across regions/providers automatically.

---

## Key Trade-offs

| Optimization | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Long-prompt interference | Single pool + Chunked prefill | Disaggregated Prefill/Decode | Start with **Chunked prefill**; disaggregate at high scale when long-context prefill ruins decode TPOT |
| Parallelism | Tensor Parallelism (`TP=8`) | Quantize (`FP8/AWQ`) + Replicas | Fit on **fewer GPUs via FP8/W4A16 + replicas** first; use TP only for latency SLOs or VRAM limits |
| Caching | Semantic response cache | Exact KV prefix cache | **Prefix KV caching** is safe everywhere; use **semantic caching** only for stateless global FAQs |
| Acceleration | Larger batch size | Speculative decoding | **Speculative decoding** shines at low/medium concurrency; at very high batch sizes, verify pass saturates compute |

---

## Interview Takeaways

1. **Roofline arithmetic intensity explains everything in serving:** Prefill = dense matrix-matrix (compute-bound, scales with FLOPs); Decode = matrix-vector per sequence (HBM-bandwidth-bound, scales with memory bandwidth & weight quantization).
2. **PagedAttention + Continuous Batching + Prefix Caching** are the three foundational wins behind vLLM/SGLang—eliminating KV fragmentation, padding stalls, and redundant system-prompt prefills.
3. **Never size GPUs by model weights alone:** A 70B FP16 model = 140 GB weights, leaving only 20 GB for KV cache on $2\times 80\text{ GB}$ H100s unless quantized to FP8/INT4 or scaled to $4\times$ GPUs.
4. **Gateways rate-limit by TPM, not just RPM:** Always reserve estimated tokens upfront and reconcile actual output tokens when the stream closes or cancels.

---

[← Chapter 09 — AI Evaluation, Quality & Observability](09-ai-evaluation-quality-and-observability.md) · [Roadmap Hub](README.md) · [Next: Chapter 11 — Multimodal & Reasoning Systems →](11-multimodal-and-reasoning-systems.md)
