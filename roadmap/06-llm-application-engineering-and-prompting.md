# Chapter 06 — LLM Application Engineering and Prompt Architecture

[← Chapter 05 — Retrieval-Augmented Generation (RAG)](05-retrieval-augmented-generation.md) · [Roadmap Hub](README.md) · [Next: Chapter 07 — AI Agents, Tool Use & Orchestration →](07-ai-agents-tool-use-and-orchestration.md)

> **Deep Reference:** [Section 06 Overview](../docs/06-llm-application-engineering-and-prompt-architecture/README.md) · [06.1 Prompt Contracts](../docs/06-llm-application-engineering-and-prompt-architecture/06.1-prompt-contracts-and-structured-outputs.md) · [06.2 Context & Caching](../docs/06-llm-application-engineering-and-prompt-architecture/06.2-context-engineering-and-prompt-caching.md) · [06.3 Routing & Cost](../docs/06-llm-application-engineering-and-prompt-architecture/06.3-model-routing-fallbacks-and-cost-engineering.md)

---

## Overview & Mental Model

Production LLM engineering treats prompts and model calls as **typed, versioned RPCs** rather than ad-hoc strings. Reliability comes from strict schema contracts, deterministic prefix layout for KV cache hits, and tiered routing so frontier models only handle work that rules and small models cannot solve.

- **Mental model:** Think of an LLM endpoint as a **stateless, probabilistic CPU** with an expensive L1 cache (KV prefix cache). Your **prompt contract** is the ABI/type signature, **constrained decoding** guarantees valid syntax at the hardware logit layer, **context engineering** packs the L1 cache cleanly (static instructions first, volatile user input last), and **tiered routing** acts as a fast L1/L2 branch predictor before escalating to an expensive frontier core.

```mermaid
flowchart LR
  Req["Incoming Request"] --> Rules["Deterministic Rules / Regex"]
  Rules -->|Matched| FastOut["Zero-Token Response"]
  Rules -->|Ambiguous| Clf["Small Classifier / SLM"]
  Clf -->|High Confidence| SmallOut["Cheap Verified Output"]
  Clf -->|Low Confidence| Frontier["Frontier LLM + Prefix Cache + CFG Schema"]
  Frontier --> Val["Pydantic Validation & Retry"]
```

---

## 06.1 Prompt Contracts and Structured Outputs

Deep reference: [06.1 Prompt contracts and structured outputs](../docs/06-llm-application-engineering-and-prompt-architecture/06.1-prompt-contracts-and-structured-outputs.md)

### System vs developer vs user prompt separation
- Modern APIs enforce a **privilege hierarchy**: `system`/`developer` instructions define immutable role, schema, and safety boundaries; `user` and retrieved `tool` messages carry untrusted data. Never interpolate raw user strings into the system prompt (`08.2`).

### Few-shot example selection (static vs dynamic similarity-based)
- **Static few-shots:** Fixed 2–5 examples defining edge-case formatting and abstention rules; great for KV prefix caching.
- **Dynamic few-shots:** Retrieve top-$k$ similar labeled examples at runtime via embeddings; boosts domain accuracy on diverse classification/SQL tasks, at the cost of breaking prefix cache reuse after the static system header.

### Structured outputs: JSON Schema, Pydantic validation, and retry-with-error
- Define output contracts in **Pydantic / JSON Schema** with tight enums, field descriptions, and `Optional` vs required invariants.
- Validate parsed objects against both syntactic schema and **semantic business rules** (e.g., `end_date >= start_date`, cited ID exists); on failure, feed the exact validation error back into a bounded 1–2 turn repair retry.

### Constrained decoding (CFG / regex / FSM token masking)
- Compiled finite-state machines (Outlines, Guidance, XGrammar, vLLM guided decoding) inspect the current partial output and **mask invalid token logits to $-\infty$** before sampling—guaranteeing 100% syntactically valid JSON/regex/SQL in a single pass.
- **Watch out:** Overly rigid schemas that skip a `"reasoning"` field *before* `"label"` can hurt accuracy because the model cannot think out loud before committing to the classification token! Always place scratchpad/rationale fields *first* in schema property order.

### Prompt versioning, templating, and regression diffs
- Store prompts as versioned Jinja/YAML artifacts in git (or a prompt registry) tagged with `prompt_id@semver`, model ID, and temperature. Never edit production prompts in-place without running offline eval regression diffs (`09.1`).

---

## 06.2 Context Engineering and Prompt Caching

Deep reference: [06.2 Context engineering and prompt caching](../docs/06-llm-application-engineering-and-prompt-architecture/06.2-context-engineering-and-prompt-caching.md)

### Context window budgeting (system, memory, retrieved chunks, tools, output)
- Treat context as a hard memory budget:
  `Total_Window >= System_Prompt + Tool_Schemas + Memory_Summary + Retrieved_Docs + Conversation_History + Max_Output_Tokens`.
- Always reserve explicit `max_tokens` headroom for output and tool-call JSON so long inputs never silently truncate model responses mid-object.

### KV-prefix prompt caching (static prefix ordering, cache hit rates)
- Providers and serving engines (`10.2`) cache the **KV tensors of exact token prefixes** (typically in 64- or 128-token blocks), cutting TTFT by $2$–$5\times$ and input token cost by 50–90%.
- **Golden rule of prefix layout:** Put **strictly static** content first (System Prompt $\to$ Tool Definitions $\to$ Static Few-Shots $\to$ Shared Corpus), and put **dynamic/volatile** content strictly at the end (Timestamps, User ID, Retrieved Chunks, Current Query). Inserting a timestamp or random UUID at line 1 destroys 100% of prefix cache hits!

### Conversation summarization, sliding windows, and state compression
- Unbounded chat history bloats cost and degrades attention ("context rot"). Combine a **sliding window** of recent raw turns with **incremental rolling summarization** or structured JSON state extraction (`facts_learned`, `open_tasks`) for older turns.

### Long-context needle-in-a-haystack failure modes
- Even "1M-token" models degrade on multi-hop reasoning, dense distraction, and middle-of-context retrieval (lost-in-the-middle). Large context windows do **not** eliminate the need for selective retrieval (`05.3`) and context pruning.

### Token counting and truncation invariants
- Count tokens using the **target model's exact tokenizer** (`02.4`) before dispatch—never estimate by `len(text) / 4` (which breaks badly on code, JSON, and non-Latin text). Truncate oldest history or lowest-ranked chunks deterministically while preserving system instructions and the latest user turn.

---

## 06.3 Model Routing, Fallbacks, and Cost Engineering

Deep reference: [06.3 Model routing, fallbacks, and cost engineering](../docs/06-llm-application-engineering-and-prompt-architecture/06.3-model-routing-fallbacks-and-cost-engineering.md)

### Tiered routing (deterministic rules → small model → frontier model)
- Never pay frontier-model latency and price for tasks solvable without an LLM:
  1. **Tier 0:** Regex, blocklists, exact cache, deterministic parsers ($0 tokens, <1 ms).
  2. **Tier 1:** Fast encoder classifier or small 3B–8B model for routine extraction/triage (~$10\text{–}30\times$ cheaper).
  3. **Tier 2:** Frontier model escalated *only* when Tier 1 confidence is low or task complexity demands deep reasoning.

### Semantic routing and complexity classifiers
- **Semantic routers** embed incoming requests and match against labeled intent centroids in <10 ms to dispatch specialized prompts or skip RAG entirely; **cascade routers** inspect small-model logprob entropy/verifier checks before escalating.

### Multi-provider failover, hedging, and rate-limit quota pooling
- Guard against provider 429s and 5xx outages with **circuit breakers**, exponential backoff with jitter, and **cross-provider/cross-region fallback** (requiring schema-compatible prompts across vendors). Use **hedged requests** sparingly on tail latency spikes for critical interactive paths.

### Streaming UX (SSE token streaming, partial JSON, cancellation)
- Stream tokens via **Server-Sent Events (SSE)** so users perceive instant responsiveness (TTFT) even on 10-second generations. For structured outputs, use incremental partial-JSON parsers (`partialjson`) to render UI cards progressively, and propagate client `AbortSignal` / disconnect cancellation straight to the inference engine (`10.3`) to stop paying for abandoned generations.

### Cost-per-task modeling and unit economics
- Model **cost per completed user task**, not just $/1M tokens:
  `Task_Cost = Σ_turns (Input_Tokens * (1 - Cache_Hit) * P_in + Cached_Tokens * P_cache + Output_Tokens * P_out)`.
- Remember output tokens typically cost **$3$–$5\times$ more than input tokens**, and hidden reasoning tokens (`11.2`) count as output tokens!

---

## Key Trade-offs

| Pattern | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Structured JSON | Prompt + retry | Constrained CFG decoding | Use **CFG decoding** for guaranteed syntax + keep a `"reasoning"` field *before* final enum |
| Prompt layout | Dynamic context first | Static prefix first | Always sort **static $\to$ volatile** to maximize KV prefix cache hit rate |
| Routing | Single frontier model | Deterministic $\to$ SLM $\to$ Frontier cascade | **Tiered cascades** routinely cut LLM spend 60–85% at equal task quality |
| Long history | Raw append-only chat | Sliding window + structured state | Compress old turns into structured state to prevent context rot & cost blowup |

---

## Interview Takeaways

1. **The #1 prompt-caching bug:** Putting `Current date/time: ...` or per-user memory at the top of the system prompt invalidates the entire KV prefix cache on every request. Move dynamic state to the tail!
2. **Constrained decoding subtlety:** Masking logits enforces *syntax*, not *truth*—forcing an immediate `{ "answer": "yes" | "no" }` without letting the model emit a `"rationale"` key first degrades reasoning accuracy.
3. **Never use an LLM where Tier 0 code suffices:** Exact ID parsing, schema validation, math, and deterministic routing belong in Python/SQL—saving latency, cost, and variance.
4. **Streaming cancellation saves real money:** Propagating HTTP client disconnects to abort GPU decode loops prevents burning output tokens nobody will read.

---

[← Chapter 05 — Retrieval-Augmented Generation (RAG)](05-retrieval-augmented-generation.md) · [Roadmap Hub](README.md) · [Next: Chapter 07 — AI Agents, Tool Use & Orchestration →](07-ai-agents-tool-use-and-orchestration.md)
