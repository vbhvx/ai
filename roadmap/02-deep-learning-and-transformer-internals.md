# Chapter 02 — Deep Learning and Transformer Internals

[← Chapter 01 — Math, Data & ML Foundations](01-math-data-and-ml-foundations.md) · [Roadmap Hub](README.md) · [Next: Chapter 03 — Pre-Training, Post-Training & Adaptation →](03-pre-training-post-training-and-adaptation.md)

> **Deep Reference:** [Section 02 Overview](../docs/02-deep-learning-and-transformer-internals/README.md) · [02.1 Neural Blocks](../docs/02-deep-learning-and-transformer-internals/02.1-neural-building-blocks-and-normalization.md) · [02.2 Attention](../docs/02-deep-learning-and-transformer-internals/02.2-attention-and-self-attention-mechanics.md) · [02.3 Architecture & KV Cache](../docs/02-deep-learning-and-transformer-internals/02.3-transformer-architecture-and-kv-caching.md) · [02.4 Tokenization](../docs/02-deep-learning-and-transformer-internals/02.4-tokenization-and-vocabulary-design.md)

---

## Overview & Mental Model

A modern Transformer is a **residual information bus** modified in alternating passes by **attention** (cross-token routing) and **gated MLPs** (per-token feature computation).

- **Mental model:** Imagine a sequence of $L$ tokens as $L$ parallel conveyor belts moving upward through $N_{\text{layers}}$ workstations. **RMSNorm** stabilizes signal amplitude before each workstation, **Self-Attention** lets each token read weighted summaries from earlier tokens on the other belts, **SwiGLU MLPs** act like associative key-value memory banks per token, and the **residual stream** lets gradients and untouched features skip cleanly from bottom to top. During inference, the **KV cache** saves previous tokens' key/value projections so we never recompute past belts.

```mermaid
flowchart TB
  In["Token IDs -> BPE Embedding + RoPE"] --> Norm1["Pre-Norm (RMSNorm)"]
  Norm1 --> Attn["Causal GQA Attention + FlashAttention"]
  Attn --> Add1["Residual Add (+)"]
  In --> Add1
  Add1 --> Norm2["Pre-Norm (RMSNorm)"]
  Norm2 --> FFN["SwiGLU MLP or MoE Router"]
  FFN --> Add2["Residual Add (+)"]
  Add1 --> Add2
  Add2 --> Head["Final RMSNorm -> LM Head Logits"]
```

---

## 02.1 Neural Building Blocks and Normalization

Deep reference: [02.1 Neural building blocks and normalization](../docs/02-deep-learning-and-transformer-internals/02.1-neural-building-blocks-and-normalization.md)

### Linear layers, residual skip connections, and MLP / SwiGLU blocks
- **Linear layers:** Dense matrix multiplies $y = xW^T + b$ (modern LLMs typically omit biases in projections for simplicity and speed).
- **Residual connections:** $x_{l+1} = x_l + F(x_l)$ creates a direct gradient highway ($\frac{\partial x_L}{\partial x_l} = I + \dots$), preventing vanishing gradients in 80+ layer models.
- **SwiGLU MLP:** Replaces standard 2-layer $W_2 \sigma(W_1 x)$ with gated bilinear interaction $\text{SwiGLU}(x) = (\text{SiLU}(x W_{\text{gate}}) \odot (x W_{\text{up}})) W_{\text{down}}$. Uses three matrices instead of two, so hidden width is scaled to $\frac{2}{3} \cdot 4d_{\text{model}}$ (often rounded to a hardware-friendly multiple of 128/256) to hold parameter count constant while boosting expressivity.

### Activation functions (ReLU, GELU, SiLU)
- **ReLU:** $\max(0, x)$—fast and sparse, but suffers "dead neurons" for $x < 0$.
- **GELU:** $x \cdot \Phi(x)$—smooth probabilistic gating used in GPT-2/BERT; avoids zero-gradient kinks near 0.
- **SiLU (Swish):** $x \cdot \sigma(x)$—smooth, non-monotonic near 0, standard inside SwiGLU blocks (Llama, Qwen, Mistral).

### LayerNorm vs RMSNorm and Pre-Norm vs Post-Norm stability
- **LayerNorm:** Centers by mean $\mu$ and scales by variance $\sigma^2$ across hidden dims $d$.
- **RMSNorm:** Drops mean-centering and only normalizes by root mean square $\text{RMS}(x) = \sqrt{\frac{1}{d}\sum x_i^2}$ with learnable gain $\gamma$. Equally effective in Transformers while cutting normalization compute and memory traffic by ~15–30%.
- **Pre-Norm vs. Post-Norm:** Post-Norm ($x_{l+1} = \text{Norm}(x_l + F(x_l))$) breaks gradient flow on the main residual path and requires fragile warmup. **Pre-Norm** ($x_{l+1} = x_l + F(\text{Norm}(x_l))$) keeps the residual stream unscaled, enabling stable deep training (though activation norms grow with depth unless capped).

### Backpropagation, autograd graphs, and activation checkpointing
- **Autograd:** Records forward tensor ops as a DAG and applies reverse-mode chain rule during `.backward()`. Every saved intermediate activation consumes GPU HBM.
- **Activation checkpointing (gradient checkpointing):** Drops intermediate activations inside Transformer blocks during forward pass and **recomputes** them from saved block inputs during backward pass—trading ~33% extra compute FLOPs for dramatic HBM savings (enabling larger batches/contexts).

### Weight initialization and gradient flow
- Scale weights by $1/\sqrt{d_{\text{in}}}$ (Xavier/Kaiming) and scale residual output projections ($W_O, W_{\text{down}}$) by $1/\sqrt{2 N_{\text{layers}}}$ so residual stream variance doesn't explode linearly with depth.

---

## 02.2 Attention and Self-Attention Mechanics

Deep reference: [02.2 Attention and self-attention mechanics](../docs/02-deep-learning-and-transformer-internals/02.2-attention-and-self-attention-mechanics.md)

### Scaled dot-product attention ($Q, K, V$) and causal masking
- $\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}} + M\right) V$.
- Dividing by $\sqrt{d_k}$ keeps dot-product variance at $\sim 1$ when $Q, K$ have unit variance, preventing softmax saturation and tiny gradients.
- **Causal mask $M$:** Upper-triangular $-\infty$ prevents token $t$ from attending to future tokens $> t$ during parallel training.

### Multi-Head Attention (MHA) representation subspaces
- Splits $d_{\text{model}}$ into $H$ independent heads ($d_k = d_{\text{model}}/H$), allowing different heads to specialize simultaneously (syntactic dependencies, induction heads, coreference, punctuation). Each head maintains its own $Q, K, V$ projections.

### Multi-Query Attention (MQA) and Grouped-Query Attention (GQA)
- **MHA** stores $H$ KV heads per token—causing huge KV-cache memory pressure during decode.
- **MQA:** Shares **1** single KV head across all $H$ query heads; cuts KV cache by $H\times$ but slightly degrades quality.
- **GQA:** Sweet-spot compromise—groups $H_q$ query heads to share $H_{kv}$ KV heads (e.g., 32 Q heads sharing 8 KV heads = $4\times$ KV cache reduction with near-MHA quality).

### FlashAttention IO-aware tiling and SRAM vs HBM bandwidth
- Standard attention materializes the $O(L^2)$ attention score matrix in slow GPU **HBM**, bottlenecking on memory bandwidth.
- **FlashAttention:** Tiles $Q, K, V$ into fast on-chip **SRAM**, computes online softmax with running max/sum rescaling (`m, l` statistics), and writes only the final output back to HBM—preserving **exact** mathematical attention while turning $O(L^2)$ HBM IO into $O(L)$ and enabling 100k+ contexts.

### Sparse, sliding-window, and linear attention variants
- **Sliding-window attention:** Each token attends only to its last $W$ neighbors (e.g., $W=4096$), yielding $O(L \cdot W)$ compute and constant decode KV cache; stacked layers still propagate information $N_{\text{layers}} \times W$ tokens far.
- **Sparse / block-sparse / linear attention (Mamba/state-space hybrids):** Trade exact $O(L^2)$ global recall for $O(L)$ state updates—great for long streams, weaker on exact needle-in-a-haystack copying unless interleaved with full-attention layers.

---

## 02.3 Transformer Architecture and KV Caching

Deep reference: [02.3 Transformer architecture and KV caching](../docs/02-deep-learning-and-transformer-internals/02.3-transformer-architecture-and-kv-caching.md)

### Decoder-only vs encoder-only vs encoder-decoder topologies
- **Encoder-only (BERT, BGE, rerankers):** Bidirectional attention; ideal for embeddings, classification, and cross-encoder scoring.
- **Encoder-decoder (T5, Whisper):** Bidirectional encoder over source + causal decoder over target; strong for seq2seq/ASR.
- **Decoder-only (GPT, Llama, Claude):** Causal attention unifying pre-training, in-context learning, and prefix KV caching under one simple architecture.

### Positional encodings (sinusoidal, RoPE, ALiBi) and context-length extrapolation
- Attention is permutation-equivariant without position signals.
- **RoPE (Rotary Position Embedding):** Rotates $Q$ and $K$ pairs by position-dependent angles $m\theta_i$, making $Q_m^T K_n$ depend purely on **relative distance** $(m-n)$ with zero extra KV memory. Extended to longer contexts via **YaRN / NTK-aware base-frequency scaling** (e.g., $\theta_{\text{base}}: 10{,}000 \to 500{,}000+$).
- **ALiBi:** Subtracts linear distance penalties $-m |i - j|$ directly from attention logits; simple extrapolation, slightly less expressive than RoPE.

### Mixture-of-Experts (MoE) routing, load balancing, and capacity factors
- Replaces dense FFN with $E$ expert FFNs and a learned router $G(x) = \text{TopK}(\text{softmax}(x W_g))$ activating e.g. 2 of 8 or 8 of 64 experts per token.
- **Decouples total knowledge capacity (total params) from per-token FLOPs (active params).**
- Requires an auxiliary load-balancing loss (or bias-term dynamic routing) to prevent **routing collapse** (all tokens sent to 2 experts), while capacity factors bound dropped/padded tokens across distributed GPUs.

### Key-Value (KV) cache mechanics during autoregressive decoding
- Decoding step $t$ needs $K_{1..t}$ and $V_{1..t}$ for all $N_{\text{layers}}$. Instead of recomputing $K, V$ for tokens $1..t-1$ at every generated token ($O(L^2)$ work), we cache past $K, V$ tensors and compute only the single new token's $q_t, k_t, v_t$, appending $(k_t, v_t)$ to the cache.

### KV cache memory footprint math and context bottlenecks
- Exact KV cache formula per token across all layers:
  $$\text{Bytes/token} = 2 \times N_{\text{layers}} \times H_{kv} \times d_{\text{head}} \times \text{bytes\_per\_elem}$$
  *(Factor of 2 for K and V.)*
- **Example (Llama-3-8B, GQA $H_{kv}=8, d_{\text{head}}=128, N_{\text{layers}}=32$, FP16 = 2 bytes):**
  $2 \times 32 \times 8 \times 128 \times 2 = 131{,}072\text{ B} = \mathbf{128\text{ KiB/token}}$. At 32k context, **1 sequence = 4 GiB** just for KV cache; batch size 16 = 64 GiB! This is why GQA, FP8 KV quantization, and PagedAttention (`10.2`) are mandatory.

---

## 02.4 Tokenization and Vocabulary Design

Deep reference: [02.4 Tokenization and vocabulary design](../docs/02-deep-learning-and-transformer-internals/02.4-tokenization-and-vocabulary-design.md)

### Byte-Pair Encoding (BPE), WordPiece, and Unigram LM
- **BPE:** Starts from characters/bytes and iteratively merges the highest-frequency adjacent pair up to target vocab size $|V|$. Deterministic greedy merge order.
- **WordPiece:** Merges pairs maximizing training-corpus likelihood gain ($\frac{P(ab)}{P(a)P(b)}$) rather than raw count (BERT).
- **Unigram LM:** Starts from a huge seed vocabulary and prunes tokens causing minimal likelihood drop (SentencePiece); supports subword regularization.

### Byte-level BPE, UTF-8 fallback, and special control tokens
- **Byte-level BPE:** Operates over raw 256 UTF-8 bytes as base tokens—guaranteeing **zero `<UNK>` out-of-vocabulary failures** for any Unicode, emoji, or binary text.
- **Special tokens:** `<|bos|>`, `<|eos|>`, `<|start_header_id|>`, `<|tool_call|>` are reserved atomic IDs bypassed by regex/BPE merging so chat templates parse unambiguously.

### Fertility / compression ratio across code, English, and non-Latin scripts
- **Fertility** = average tokens per word (or bytes per token). English prose averages ~1.3 tokens/word (~4 chars/token), while non-Latin scripts or poorly represented languages can jump $3$–$5\times$ higher—directly inflating latency, context-window consumption, and API cost for non-English users.

### Impact of vocabulary size on embedding matrix and softmax cost
- Embedding + LM-head tables cost $2 \times |V| \times d_{\text{model}}$ parameters (or $1\times$ if weight-tied). Expanding $|V|$ from 32k to 128k improves code/multilingual fertility, shrinks sequence length $L$, and speeds up decoding, at the cost of a heavier final softmax projection ($d_{\text{model}} \to |V|$) and higher memory footprint for small models.

### Tokenization edge cases (trailing spaces, numbers, prompt boundaries)
- **Trailing space trap:** `"Hello "` tokenizes differently from `"Hello"` + `" "`—never leave trailing whitespace on system prompts or few-shot prefixes.
- **Number splitting:** `"12345"` may split into `["123", "45"]`, warping arithmetic unless using single-digit or 3-digit grouping.
- **Prompt injection via special tokens:** User input containing literal `<|im_end|>` text must *never* be encoded as special control token IDs.

---

## Key Trade-offs

| Mechanism | Choice A | Choice B | Trade-off |
|---|---|---|---|
| Normalization | LayerNorm | RMSNorm | **RMSNorm** skips mean subtraction; faster with identical Transformer quality |
| KV sharing | MHA | GQA | **GQA** cuts KV cache $4$–$8\times$ with negligible accuracy loss; unlocks large batch sizes |
| FFN topology | Dense SwiGLU | Sparse MoE | **MoE** raises total knowledge at low active FLOPs, but multiplies VRAM footprint & routing complexity |
| Vocab size | 32k BPE | 128k+ BPE | **128k+** reduces sequence length for code/multilingual text, but adds embedding/softmax VRAM |

---

## Interview Takeaways

1. **Always compute KV cache before picking a GPU:** Show the exact $2 \cdot L_{\text{layers}} \cdot H_{kv} \cdot d_{\text{head}} \cdot 2\text{B}$ math and how GQA directly multiplies max concurrent batch size (`10.1`).
2. **FlashAttention does NOT approximate:** It gives bit-for-bit (up to fp rounding) exact attention while avoiding materializing the $N \times N$ matrix in HBM via online softmax tiling in SRAM.
3. **Why Pre-Norm + RoPE + SwiGLU + RMSNorm won:** Together they guarantee smooth gradient flow, relative position generalization, high FFN expressivity, and lower memory traffic.
4. **Tokenization leaks subtly into apps:** Trailing spaces break prefix boundaries, high fertility penalizes non-English cost/latency, and untrusted text must be tokenized with `encode(..., allowed_special=set())`.

---

[← Chapter 01 — Math, Data & ML Foundations](01-math-data-and-ml-foundations.md) · [Roadmap Hub](README.md) · [Next: Chapter 03 — Pre-Training, Post-Training & Adaptation →](03-pre-training-post-training-and-adaptation.md)
