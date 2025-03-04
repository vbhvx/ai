# Chapter 03 — Pre-Training, Post-Training, and Adaptation

[← Chapter 02 — Deep Learning & Transformer Internals](02-deep-learning-and-transformer-internals.md) · [Roadmap Hub](README.md) · [Next: Chapter 04 — Embeddings, Vector Search & Retrieval →](04-embeddings-vector-search-and-retrieval.md)

> **Deep Reference:** [Section 03 Overview](../docs/03-pre-training-post-training-and-model-adaptation/README.md) · [03.1 Scaling Laws](../docs/03-pre-training-post-training-and-model-adaptation/03.1-scaling-laws-and-pre-training-dynamics.md) · [03.2 SFT & PEFT](../docs/03-pre-training-post-training-and-model-adaptation/03.2-supervised-fine-tuning-and-peft.md) · [03.3 Alignment & RL](../docs/03-pre-training-post-training-and-model-adaptation/03.3-alignment-preference-optimization-and-rl.md) · [03.4 Quantization & Distillation](../docs/03-pre-training-post-training-and-model-adaptation/03.4-quantization-and-model-distillation.md)

---

## Overview & Mental Model

Turning raw text into a deployed assistant follows a four-stage pipeline: **Pre-training** builds broad world knowledge and next-token prediction; **SFT/PEFT** teaches instruction formatting and domain behavior; **Alignment/RL** shapes preference and reasoning quality; and **Quantization/Distillation** compresses the model to fit production latency and VRAM budgets.

- **Mental model:** Pre-training is **general education** (compute-intensive, $6ND$ FLOPs), SFT is **role onboarding** (teaching format and assistant boundaries via masked loss), RL/DPO is **judgment & verification coaching** (rewarding helpfulness or verifiable correctness), and quantization is **packing a reference library onto a pocket drive** without losing critical facts.

```mermaid
flowchart LR
  Raw["Web + Code + Synthetic Data"] --> Pre["Pre-Training (6ND FLOPs, FSDP/TP)"]
  Pre --> SFT["SFT / LoRA / QLoRA (Assistant-Turn Mask)"]
  SFT --> Align["Alignment: DPO or RLVR (GRPO)"]
  Align --> Compress["PTQ (AWQ/GPTQ/FP8) or Distillation"]
  Compress --> Serve["Serving Engine (Sec 10)"]
```

---

## 03.1 Scaling Laws and Pre-Training Dynamics

Deep reference: [03.1 Scaling laws and pre-training dynamics](../docs/03-pre-training-post-training-and-model-adaptation/03.1-scaling-laws-and-pre-training-dynamics.md)

### Kaplan vs Chinchilla compute-optimal scaling laws
- **Kaplan (2020):** Suggested scaling model size $N$ much faster than dataset size $D$ ($N \propto C^{0.73}, D \propto C^{0.27}$), producing under-trained large models.
- **Chinchilla (2022):** Demonstrated $N$ and $D$ should scale **equally** ($\approx 20$ tokens per parameter) to minimize loss for a fixed *training* compute budget $C$.

### Compute budgets (FLOPs $\approx 6ND$), token-to-parameter ratios, and over-training for inference
- Forward pass costs $\approx 2ND$ FLOPs; backward pass costs $\approx 4ND$ FLOPs $\Rightarrow C \approx 6ND$ total FLOPs.
- **Inference-optimal over-training:** Chinchilla ignores serving cost! Modern models (Llama-3-8B trained on 15T tokens = $\sim 1875\times$ params!) intentionally "over-train" smaller parameter counts far beyond 20:1 so serving stays fast and cheap for billions of inference queries.

### Distributed training (DDP, FSDP/ZeRO, Tensor & Pipeline Parallelism)
- **DDP:** Replicates full model on every GPU, splits batch, all-reduces gradients. Fails once model+optimizer exceeds single-GPU VRAM.
- **ZeRO / FSDP:** Shards optimizer states (ZeRO-1), + gradients (ZeRO-2), + parameters (ZeRO-3/FSDP) across GPUs, all-gathering weights on demand.
- **Tensor Parallelism (TP):** Splits individual weight matrices across NVLink-connected GPUs within a single node; requires ultra-fast interconnect due to per-layer all-reduces.
- **Pipeline Parallelism (PP):** Assigns contiguous layer blocks to different nodes; uses micro-batching (1F1B) to minimize pipeline "bubble" idle time.

### Synthetic data mixing and curriculum scheduling
- High-quality web tokens are finite. Mixing curated synthetic textbooks, rewritten code, and verified reasoning traces boosts sample efficiency, while **curriculum scheduling** shifts mixtures toward cleaner, longer-context, high-reasoning data (annealing phase) near the end of training.

### Checkpoint fault tolerance and loss-spike recovery
- Large GPU clusters fail daily. Async checkpointing to fast storage plus deterministic data-loader offsets prevents losing progress.
- **Loss spikes:** Often triggered by corrupted/degenerate batches or precision overflow; recover by rolling back to the prior healthy checkpoint, skipping the offending batch, or tightening gradient clipping/LR.

---

## 03.2 Supervised Fine-Tuning and PEFT

Deep reference: [03.2 Supervised fine-tuning and PEFT](../docs/03-pre-training-post-training-and-model-adaptation/03.2-supervised-fine-tuning-and-peft.md)

### Instruction tuning, chat templates, and loss masking on assistant turns
- Formats conversations with explicit delimiters (`<|system|>`, `<|user|>`, `<|assistant|>`) via Jinja chat templates.
- **Loss masking:** Set target labels to `-100` on system/user/tool-output tokens so cross-entropy trains **only on assistant-generated tokens**—preventing the model from wasting capacity memorizing user prompts.

### Full fine-tuning vs Parameter-Efficient Fine-Tuning (PEFT)
- **Full SFT:** Updates 100% of weights; maximizes adaptability for large domain shifts, but demands massive VRAM ($16\times$ params in AdamW) and risks catastrophic forgetting.
- **PEFT:** Freezes base weights and trains $<1$–$5\%$ adapter parameters—enabling multi-tenant hot-swapping of specialized adapters on one shared base model.

### LoRA (Low-Rank Adaptation) matrix decomposition and rank selection
- Freezes $W_0 \in \mathbb{R}^{d \times k}$ and injects low-rank update $\Delta W = \frac{\alpha}{r} B A$, where $A \in \mathbb{R}^{r \times k}$ and $B \in \mathbb{R}^{d \times r}$ ($r \ll \min(d, k)$, e.g. $r=8\dots 64$).
- Initialize $B = 0$ so $\Delta W = 0$ at step 0; **merge $\Delta W$ into $W_0$ at inference** for zero latency overhead! Applying LoRA to *all* linear layers (attention + MLP) consistently outperforms attention-only LoRA.

### QLoRA (4-bit NF4 base + BF16 adapters) memory savings
- Quantizes frozen $W_0$ to **4-bit NormalFloat (NF4)** (information-theoretically optimal for normally distributed weights) with **double quantization** of scaling constants and paged optimizer states, while running forward/backward adapter math in BF16. Fits 70B fine-tuning onto a single 48–80 GB GPU.

### Catastrophic forgetting and multi-task dataset balancing
- Narrow SFT erodes general capabilities and instruction adherence. Mitigate via **replay mixing** (blend 5–20% general instruction/code data), conservative learning rates, and packing/temperature-balanced sampling across tasks.

---

## 03.3 Alignment, Preference Optimization, and RL

Deep reference: [03.3 Alignment, preference optimization, and RL](../docs/03-pre-training-post-training-and-model-adaptation/03.3-alignment-preference-optimization-and-rl.md)

### Reward modeling and Bradley-Terry preference formulation
- Humans struggle to score absolute quality consistently, but reliably compare pairs $(y_w \succ y_l)$.
- **Bradley-Terry model:** $P(y_w \succ y_l \mid x) = \sigma(r_\phi(x, y_w) - r_\phi(x, y_l))$, trained via binary cross-entropy to produce a scalar reward model $r_\phi$.

### RLHF with PPO (policy, reference, critic, reward models)
- Standard PPO juggles **four** models in memory: active **Policy** $\pi_\theta$, frozen **Reference** $\pi_{\text{ref}}$ (computes $\beta D_{KL}(\pi_\theta \| \pi_{\text{ref}})$ penalty so policy doesn't drift into gibberish), **Reward model** $r_\phi$, and **Critic/Value** network $V_\psi$ for advantage estimation. Powerful, but complex and VRAM-heavy.

### Direct Preference Optimization (DPO) and offline preference pairs
- Analytically solves the KL-constrained RLHF reward objective to eliminate the explicit reward model and online PPO loop:
  $$\mathcal{L}_{\text{DPO}} = -\log \sigma\left(\beta \left[\log\frac{\pi_\theta(y_w|x)}{\pi_{\text{ref}}(y_w|x)} - \log\frac{\pi_\theta(y_l|x)}{\pi_{\text{ref}}(y_l|x)}\right]\right)$$
- Runs cleanly as an offline supervised-style loss over $(x, y_w, y_l)$ pairs—much simpler, though slightly sensitive to off-policy distribution shift unless refreshed iteratively.

### Verifiable-reward RL (GRPO / RLVR) for math and coding
- **RLVR (RL with Verifiable Rewards):** Replaces fuzzy human preference models with deterministic ground-truth verifiers (unit tests pass, math answer matches, compiler succeeds).
- **GRPO (Group Relative Policy Optimization):** Samples a group of $G$ rollouts per prompt, scores each with the verifier, and uses group-normalized reward $(r_i - \bar{r})/\sigma_r$ as the advantage—**eliminating the separate Critic network** and powering modern reasoning models (`11.2`).

### Reward hacking, sycophancy, and refusal calibration
- **Reward hacking:** Policy exploits proxy flaws (generating verbose fluff because reward models equate length with quality).
- **Sycophancy:** Model agrees with user misconceptions to maximize approval ratings.
- **Refusal calibration:** Over-aligned models refuse benign queries ("how to kill a Python process"); balance helpfulness vs. safety via boundary-case preference pairs.

---

## 03.4 Quantization and Model Distillation

Deep reference: [03.4 Quantization and model distillation](../docs/03-pre-training-post-training-and-model-adaptation/03.4-quantization-and-model-distillation.md)

### Post-Training Quantization (PTQ): GPTQ, AWQ, SmoothQuant
- **GPTQ:** Uses approximate second-order Hessian information from a small calibration set to quantize weights layer-by-layer (INT4) while compensating remaining weights.
- **AWQ (Activation-Aware Weight Quantization):** Protects the top ~1% salient weight channels (identified by activation magnitudes, not weight magnitudes) via per-channel scaling—preserving accuracy cleanly in W4A16.
- **SmoothQuant:** Shifts quantization difficulty from spiky activations ($X$) into smoother weights ($W$) via $Y = (X \text{diag}(s)^{-1})(\text{diag}(s) W)$, enabling **W8A8** INT8 matrix multiplies.

### Quantization-Aware Training (QAT)
- Simulates quantization rounding noise (Straight-Through Estimator for gradients) *during* training or fine-tuning so weights adapt to low-bit grids. Recovers accuracy lost by PTQ at aggressive bitwidths ($\le 4$-bit), at higher training cost.

### FP8, INT8, INT4 formats and activation outlier handling
- **W4A16 (INT4 weights, FP16/BF16 activations):** Halves VRAM and speeds up **memory-bandwidth-bound decode** (`10.1`) by $\sim 2$–$3\times$ with $<1\%$ perplexity loss.
- **W8A8 (FP8 or INT8):** Halves both memory and accelerates **compute-bound prefill** on Tensor Cores; FP8 handles dynamic outlier ranges more gracefully than uniform INT8.
- **Outliers:** A tiny fraction of hidden channels exhibit magnitudes $10\text{–}100\times$ larger than average; groupwise quantization (e.g., group size 128) or channel scaling prevents clipping everything else to zero.

### Knowledge distillation (logit matching and synthetic trace distillation)
- Trains a compact **student** (e.g., 8B) to match a frontier **teacher** (e.g., 70B/405B):
  - **White-box:** Minimize KL divergence over soft teacher logits (temperature $T$).
  - **Black-box (synthetic trace distillation):** Generate high-quality reasoning/tool traces from the frontier teacher and fine-tune the student via SFT/RL.

### Accuracy-throughput-VRAM trade-offs
- Measure quality on **task-specific evals**, not just WikiText perplexity! Reasoning, multi-step tool calling, and long-context retrieval degrade much faster under naive 3–4-bit quantization than simple chat fluency.

---

## Key Trade-offs

| Axis | Approach A | Approach B | Guidance |
|---|---|---|---|
| Adaptation | Full Fine-Tuning | LoRA / QLoRA | Start with **LoRA/QLoRA**; move to Full SFT only for massive new-domain shifts |
| Alignment | PPO | DPO / GRPO | Use **DPO** for static style/preference pairs; **GRPO/RLVR** when deterministic verifiers exist |
| Compression | W4A16 (AWQ/GPTQ) | W8A8 (FP8) | **W4A16** maximizes batch/VRAM for low-concurrency decode; **FP8** speeds up high-throughput prefill + decode |
| Scaling | Chinchilla 20:1 tokens/param | Over-training (100:1+) | **Over-train** smaller models whenever serving cost dominates training cost |

---

## Interview Takeaways

1. **Know $6ND$ and serving amortization:** Explain why Chinchilla minimizes *training* loss for fixed FLOPs, whereas Llama-3-8B trains on 15T tokens to minimize *inference* cost across millions of users.
2. **Explain why LoRA works and costs zero at serving:** Low intrinsic rank of task adaptation + merging $W_0 + \frac{\alpha}{r}BA$ removes adapter runtime overhead.
3. **Compare PPO vs. DPO vs. GRPO:** PPO = 4 models + online RL; DPO = 2 models + offline pairwise loss; GRPO = removes Critic via group baseline + works natively with verifiable unit-test/math rewards.
4. **Why W4A16 speeds up LLM generation:** Autoregressive decoding is memory-bandwidth-bound (`10.1`); halving weight bytes read per token from FP16 $\to$ INT4 directly raises tokens/sec.

---

[← Chapter 02 — Deep Learning & Transformer Internals](02-deep-learning-and-transformer-internals.md) · [Roadmap Hub](README.md) · [Next: Chapter 04 — Embeddings, Vector Search & Retrieval →](04-embeddings-vector-search-and-retrieval.md)
