# Chapter 01 — Math, Data, and Machine Learning Foundations

[← Roadmap Hub](README.md) · [Next: Chapter 02 — Deep Learning & Transformer Internals →](02-deep-learning-and-transformer-internals.md)

> **Deep Reference:** [Section 01 Overview](../docs/01-math-data-and-machine-learning-foundations/README.md) · [01.1 Metrics](../docs/01-math-data-and-machine-learning-foundations/01.1-ml-problem-formulation-and-metrics.md) · [01.2 Losses & Optimization](../docs/01-math-data-and-machine-learning-foundations/01.2-loss-functions-and-optimization.md) · [01.3 Generalization](../docs/01-math-data-and-machine-learning-foundations/01.3-generalization-regularization-and-bias-variance.md) · [01.4 Data Pipelines](../docs/01-math-data-and-machine-learning-foundations/01.4-data-pipelines-splitting-and-leakage-prevention.md)

---

## Overview & Mental Model

Every modern LLM, embedding retriever, and agent router still obeys classical statistical learning invariants: **formulate the right objective, optimize a numerically stable loss, bound generalization under shift, and protect split integrity**.

- **Mental model:** Think of an ML pipeline like a precision metrology lab. The **loss function** defines what physical quantity you measure, the **optimizer** steers the instrument across noisy terrain, **regularization** prevents calibrating to room vibrations (noise), and **leakage-free splits** ensure you never test a ruler against itself. If data leakage or metric mismatch corrupts Layer 1, every downstream RAG or agent benchmark built on top of it produces illusory gains.

```mermaid
flowchart LR
  Data["Raw Corpus & Logs"] --> Hygiene["Dedup, PII Scrub & Group Split"]
  Hygiene --> Form["Problem Formulation & Metric"]
  Form --> Loss["Loss + AdamW + Mixed Precision"]
  Loss --> Val["Validation Curves & Calibration (ECE)"]
  Val -->|Shift or Overfit| Hygiene
  Val -->|Calibrated & Verified| Prod["Downstream Models & Retrievers"]
```

---

## 01.1 ML Problem Formulation and Metrics

Deep reference: [01.1 ML problem formulation and metrics](../docs/01-math-data-and-machine-learning-foundations/01.1-ml-problem-formulation-and-metrics.md)

### Supervised, unsupervised, self-supervised, and reinforcement learning
- **Supervised learning:** Learns $P(y \mid x)$ from explicit human/system labels (e.g., ticket routing, toxicity classification, reward modeling). Limited by label cost and annotator noise.
- **Unsupervised learning:** Discovers latent structure without labels (clustering incident alerts, PCA/UMAP diagnostics, anomaly scoring).
- **Self-supervised learning:** Derives supervision signals directly from unlabelled structure—next-token prediction ($P(x_t \mid x_{<t})$), masked language modeling, or contrastive views—unlocking internet-scale pre-training.
- **Reinforcement learning (RL):** Optimizes sequential or non-differentiable rewards $\mathbb{E}[\sum \gamma^t r_t]$ via policy gradients (PPO, GRPO) when only outcome or preference feedback exists.

### Classification vs regression vs ranking vs generation objectives
- **Classification:** Discrete categorical output via cross-entropy; decision threshold $\tau$ decouples probability estimation from business action cost.
- **Regression:** Continuous scalar prediction (latency, reward score, price); sensitive to tail outliers unless using Huber or quantile loss.
- **Ranking:** Orders candidates ($d_1 \succ d_2$) for a query using pointwise, pairwise, or listwise losses; exact score magnitude matters less than relative ordering at top-$k$.
- **Generation:** Autoregressive factorization over a vocabulary $V$ at every step $t$; errors compound over sequence length (exposure bias) and cannot be judged solely by token-level accuracy.

### Precision, recall, F1, PR-AUC vs ROC-AUC, and calibration (ECE)
- **Precision vs. Recall:** Precision $= \frac{TP}{TP+FP}$ (false-alarm cost); Recall $= \frac{TP}{TP+FN}$ (miss cost). $F_1$ is their harmonic mean; $F_\beta$ weights recall $\beta$ times more than precision.
- **ROC-AUC vs. PR-AUC:** ROC plots TPR vs. FPR ($FPR = \frac{FP}{FP+TN}$). Under severe class imbalance (e.g., 0.1% fraud or prompt injection), massive $TN$ keeps FPR deceptively low, making ROC-AUC overly optimistic. **PR-AUC** ignores $TN$ and directly exposes precision collapse at high recall.
- **Calibration (ECE):** A well-calibrated model saying "80% confidence" is right 80% of the time. Expected Calibration Error partitions predictions into $M$ confidence bins: $\text{ECE} = \sum_{m=1}^M \frac{|B_m|}{n} |\text{acc}(B_m) - \text{conf}(B_m)|$. Essential for confidence-gated routing (`06.3`, `12.2`).

### Ranking metrics (MRR, NDCG@k, Recall@k)
- **Recall@k:** Fraction of relevant documents appearing in the top-$k$ retrieved items; measures ceiling for downstream RAG generators.
- **MRR (Mean Reciprocal Rank):** $\frac{1}{|Q|}\sum \frac{1}{\text{rank}_1}$; evaluates single-best-answer lookups (e.g., exact FAQ or runbook match).
- **NDCG@k (Normalized Discounted Cumulative Gain):** $\text{DCG}@k = \sum_{i=1}^k \frac{2^{rel_i}-1}{\log_2(i+1)}$, divided by ideal DCG; handles graded relevance ($0,1,2,3$) and heavily rewards placing top relevance at rank 1.

### Offline proxy metrics vs online business outcomes
- Offline perplexity, BLEU, or validation F1 are **proxies** that frequently diverge from online latency, user task completion, edit rate, and revenue.
- Always pair offline gates with online metrics (conversion, abandonment, escalation rate) and verify correlation before optimizing hard against a proxy (Goodhart's Law).

---

## 01.2 Loss Functions and Optimization

Deep reference: [01.2 Loss functions and optimization](../docs/01-math-data-and-machine-learning-foundations/01.2-loss-functions-and-optimization.md)

### Cross-entropy, KL divergence, MSE/Huber, and contrastive losses (InfoNCE)
- **Cross-Entropy:** $\mathcal{L}_{CE} = -\sum_c y_c \log \hat{p}_c$. Minimizing CE equals minimizing KL divergence $D_{KL}(P_{\text{data}} \| P_\theta)$ plus constant data entropy.
- **KL Divergence:** $D_{KL}(P \| Q) = \sum P(x)\log\frac{P(x)}{Q(x)}$; asymmetric! Forward KL ($D_{KL}(P\|Q)$) is **mode-covering** (avoids zeroing out true modes), while reverse KL ($D_{KL}(Q\|P)$) is **mode-seeking** (used in RLHF KL penalties to keep policy near reference).
- **MSE vs. Huber:** MSE ($\frac{1}{2}(y-\hat{y})^2$) has linear gradients that explode on outliers; Huber transitions smoothly from quadratic near 0 to linear ($|y-\hat{y}|$) beyond $\delta$.
- **InfoNCE (Contrastive Loss):** Pulls positive pairs $(q, d^+)$ together while pushing $N-1$ in-batch or hard negatives $(q, d_j^-)$ apart: $\mathcal{L} = -\log \frac{\exp(\text{sim}(q, d^+)/\tau)}{\exp(\text{sim}(q, d^+)/\tau) + \sum_j \exp(\text{sim}(q, d_j^-)/\tau)}$. Temperature $\tau$ controls hardness concentration.

### Gradient descent, momentum, Adam, and AdamW decoupled weight decay
- **SGD + Momentum:** Accumulates an exponential moving average of gradients $v_t = \beta v_{t-1} + g_t$ to damp oscillations across narrow ravines.
- **Adam:** Tracks first moment $m_t$ (mean) and second moment $v_t$ (uncentered variance) with bias correction, scaling each parameter's step by $1/\sqrt{\hat{v}_t + \epsilon}$. Requires $2\times$ parameter states in FP32 memory.
- **AdamW:** Standard L2 penalty inside Adam couples weight decay with adaptive gradient scaling (large-gradient weights get *less* regularization). **AdamW** decouples weight decay directly into the weight update: $\theta_t = \theta_{t-1} - \eta (\frac{\hat{m}_t}{\sqrt{\hat{v}_t}+\epsilon} + \lambda \theta_{t-1})$.

### Learning-rate schedules (warmup, cosine decay) and gradient clipping
- **Linear warmup:** Early Transformer attention gradients have high variance; warming up LR from $0 \to \eta_{\max}$ over the first 1–3% of steps prevents early Adam second-moment divergence.
- **Cosine decay:** Smoothly anneals $\eta_t$ down to $\sim 0.1\eta_{\max}$, letting weights settle into wide, flat minima.
- **Gradient clipping:** Caps global gradient $L_2$ norm ($\|g\|_2 \le 1.0$) before the optimizer step so occasional bad batches or long-sequence spikes don't destroy weights.

### Mixed precision training (FP16, BF16, FP8) and loss scaling
- **FP16** (1 sign, 5 exponent, 10 mantissa bits): Dynamic range maxes at $65{,}504$ and underflows small gradients near $10^{-5}$, requiring **dynamic loss scaling** (multiply loss by $S$, unscale before clipping/step).
- **BF16** (1 sign, 8 exponent, 7 mantissa bits): Matches FP32's dynamic range ($\sim 10^{38}$), eliminating loss scaling while preserving stability—standard for modern LLM training.
- **FP8 (E4M3 / E5M2):** Doubles tensor-core throughput over BF16 via per-tensor or blockwise scaling factors, keeping master weights and optimizer moments in FP32.

### Vanishing/exploding gradients and numerical stability
- Deep products of Jacobians shrink ($<1$) or explode ($>1$). Mitigated by residual skip connections, Pre-Norm (`RMSNorm`/`LayerNorm`), proper initialization ($\text{Var}(W) \propto 1/d_{\text{in}}$), and **log-sum-exp stabilization** ($\log \sum e^{z_i} = m + \log \sum e^{z_i - m}$ where $m = \max z_i$) in softmax/cross-entropy.

---

## 01.3 Generalization, Regularization, and Bias-Variance

Deep reference: [01.3 Generalization, regularization, and bias-variance](../docs/01-math-data-and-machine-learning-foundations/01.3-generalization-regularization-and-bias-variance.md)

### Bias-variance trade-off and double descent intuition
- **Classical decomposition:** Expected MSE $= \text{Bias}^2 + \text{Variance} + \text{Irreducible Noise}$. Under-parameterized models suffer high bias; increasing capacity past the interpolation threshold classically spikes variance.
- **Double descent:** In heavily over-parameterized regimes (modern deep nets), once capacity far exceeds training points, implicit regularization of SGD/AdamW finds minimum-norm interpolating solutions, causing test error to *drop again* beyond the interpolation peak.

### L1/L2 weight decay, dropout, early stopping, and data augmentation
- **L1 vs. L2:** L1 drives weights to exact zeros (sparsity); L2/weight decay shrinks large weights uniformly toward smoother functions.
- **Dropout:** Randomly zeroes activations during training ($p \approx 0.1$–$0.3$), acting as an implicit ensemble and preventing co-adaptation (often omitted or minimal in giant LLM pre-training, retained in SFT/LoRA).
- **Early stopping & Augmentation:** Stop training when validation loss plateaus; synthesize label-preserving perturbations or paraphrase diversity to expand effective support.

### Distribution shift (covariate, label, concept drift)
- **Covariate shift:** $P(X)$ changes (users start submitting code snippets instead of prose), while $P(Y \mid X)$ stays fixed.
- **Label shift:** $P(Y)$ changes (spike in urgent incidents during an outage), while $P(X \mid Y)$ is unchanged.
- **Concept drift:** The ground-truth relationship $P(Y \mid X)$ itself changes over time (e.g., new API versions or changing fraud tactics), requiring continuous re-labeling and retraining.

### Overfitting detection and validation curve diagnostics
- Plot **train vs. validation loss** (and task metric) at consistent intervals:
  - Both high $\rightarrow$ underfitting (capacity, LR, data quality, or bug).
  - Train drops, validation rises $\rightarrow$ overfitting (regularize, deduplicate, add data, early stop).
  - Validation better than train $\rightarrow$ suspect **leakage** or unrepresentative easy validation slice.

### Calibration and uncertainty estimation
- Deep networks and RLHF-tuned LLMs are systematically **overconfident** (sharp softmax peaks).
- Post-hoc **temperature scaling** ($\text{softmax}(z / T)$ fitted on a held-out calibration set) preserves top-1 accuracy while fixing ECE. For generative tasks, use semantic entropy across $k$ samples or verbalized vs. logprob agreement.

---

## 01.4 Data Pipelines, Splitting, and Leakage Prevention

Deep reference: [01.4 Data pipelines, splitting, and leakage prevention](../docs/01-math-data-and-machine-learning-foundations/01.4-data-pipelines-splitting-and-leakage-prevention.md)

### Train/validation/test splits, stratification, and group/time-based splits
- **Random split** is valid *only* for i.i.d. records.
- **Stratified split** preserves rare class proportions across folds.
- **Group split:** Keeps all chunks/messages from the same document, user, or repo in one split so the model doesn't memorize entity quirks.
- **Time-based split:** Strictly trains on $t < T_0$, validates on $[T_0, T_1)$, tests on $\ge T_1$; mandatory for logs, telemetry, and temporal queries.

### Data leakage patterns (target leakage, duplicate leakage, preprocessing fit leakage)
- **Target leakage:** Features unavailable at inference time sneak into training (e.g., `ticket_resolution_code` predicting priority, or future timestamps).
- **Duplicate / near-duplicate leakage:** Identical or templated documents land in both train and test, inflating evaluation metrics.
- **Preprocessing fit leakage:** Fitting scalers, tokenizers, TF-IDF vocabularies, or oversampling (SMOTE) on the *entire* dataset before splitting leaks test distribution statistics into training.

### Deduplication (MinHash, exact, semantic) and PII scrubbing
- **Exact dedup:** SHA-256 / normalization hash catches verbatim copies in $O(N)$.
- **Fuzzy dedup (MinHash + LSH):** Estimates Jaccard similarity over character/word $n$-grams to collapse boilerplate and near-duplicates at web scale.
- **Semantic dedup:** Embedding clustering removes paraphrased copies and prevents memorization.
- **PII scrubbing:** Regex + NER detectors (Presidio) strip emails, SSNs, API keys, and tokens *before* training or indexing (`05.4`).

### Labeling quality, inter-annotator agreement, and active learning
- Measure label consistency via **Cohen's $\kappa$** (2 raters) or **Fleiss' $\kappa$ / Krippendorff's $\alpha$** ($>2$ raters, handles missing ratings); $\kappa < 0.6$ signals ambiguous rubric guidelines, not model failure.
- **Active learning:** Prioritize human labeling on high-uncertainty, high-disagreement, or novel-cluster samples rather than random sampling.

### Dataset versioning and lineage tracking
- Treat datasets like immutable software artifacts: content-addressed manifests (DVC, LakeFS, Parquet hashes), exact preprocessing code commit SHA, schema contracts, and split IDs so any metric regression is bisect-able.

---

## Key Trade-offs

| Decision | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Imbalanced eval metric | ROC-AUC | PR-AUC | Use **PR-AUC** when positives are rare ($<5\%$); ROC-AUC masks false positives |
| Optimizer precision | FP16 + loss scaling | BF16 + FP32 master weights | Prefer **BF16** on Ampere+ GPUs to eliminate overflow/loss-scaling tuning |
| Regression loss | MSE | Huber | Use **Huber** when heavy-tailed label noise or outliers would destabilize gradients |
| Dataset splitting | Random stratified | Group / Temporal | Always use **Group + Temporal** splits for documents, users, and time-series logs |
| Deduplication | Exact hash only | Exact + MinHash LSH | Add **MinHash LSH**; exact hashing misses boilerplate headers and templates |

---

## Interview Takeaways

1. **Always inspect the split before trusting the score:** A 0.99 F1 on a support classifier usually signals target leakage, duplicate tickets across splits, or preprocessing fit before splitting.
2. **PR-AUC > ROC-AUC for rare events:** Explain mathematically why $FPR = FP / (FP + TN)$ stays tiny when $TN$ is huge, hiding high false-positive rates in production.
3. **BF16 vs. FP16:** BF16 keeps FP32's 8-bit exponent (no dynamic loss scaling needed) at the cost of 3 fewer mantissa bits—perfect for deep neural gradients.
4. **AdamW memory math:** Training a $P$-parameter model in mixed precision still requires $\sim 16P$ bytes for weights (2B), grads (2B), FP32 master copy (4B), and Adam $m, v$ states (8B) before activations.

---

[← Roadmap Hub](README.md) · [Next: Chapter 02 — Deep Learning & Transformer Internals →](02-deep-learning-and-transformer-internals.md)
