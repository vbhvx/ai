# Chapter 11 — Multimodal, Reasoning, and Emerging Patterns

[← Chapter 10 — Inference Serving & GPU Systems](10-inference-serving-and-gpu-systems.md) · [Roadmap Hub](README.md) · [Next: Chapter 12 — AI System Design Case Studies →](12-ai-system-design-case-studies.md)

> **Deep Reference:** [Section 11 Overview](../docs/11-multimodal-reasoning-and-emerging-patterns/README.md) · [11.1 Multimodal Pipelines](../docs/11-multimodal-reasoning-and-emerging-patterns/11.1-vision-audio-and-multimodal-pipelines.md) · [11.2 Reasoning & Test-Time Compute](../docs/11-multimodal-reasoning-and-emerging-patterns/11.2-reasoning-models-and-test-time-compute.md)

---

## Overview & Mental Model

Modern frontier systems extend beyond flat text-in/text-out along two axes: **multimodal perception** (mapping image patches, video frames, and audio waveforms into the Transformer's token stream) and **test-time reasoning compute** (trading extra inference tokens and verifier search for dramatic gains on hard math, coding, and planning tasks).

- **Mental model:** Multimodal models treat vision and audio as **foreign languages projected into the LLM's embedding space**—where resolution and frame rate translate directly into **token budgets and TTFT**. Meanwhile, reasoning models swap fixed one-pass reflexes ("System 1") for deliberate scratchpad search and verification ("System 2"), turning latency and output tokens into an adjustable accuracy knob.

```mermaid
flowchart LR
  Media["Images / PDFs / Audio"] --> Pre["Patch Tiling / VAD / Frame Sample"]
  Pre --> Enc["Vision / Audio Encoder + Projector"]
  Text["Text Prompt"] --> Tok["BPE Tokens"]
  Enc --> Backbone["Unified Transformer Backbone"]
  Tok --> Backbone
  Backbone --> Mode{"Task Complexity?"}
  Mode -->|Simple| Fast["Direct System-1 Answer"]
  Mode -->|Hard Math/Code| Reason["Reasoning Budget + Symbolic Verifier"]
```

---

## 11.1 Vision, Audio, and Multimodal Pipelines

Deep reference: [11.1 Vision, audio, and multimodal pipelines](../docs/11-multimodal-reasoning-and-emerging-patterns/11.1-vision-audio-and-multimodal-pipelines.md)

### Vision-Language Models (patch tokenization, OCR-free document parsing)
- **Patch tokenization:** ViT / native-resolution encoders split images into $14\times 14$ or $16\times 16$ pixel patches (often dynamically tiled for high-res aspect ratios) and project them via an MLP/resampler into the LLM's token stream. One high-res screenshot can consume **700–2,000+ visual tokens**!
- **OCR-free document parsing:** VLMs read scanned PDFs, charts, multi-column layouts, and handwritten forms end-to-end without brittle separate OCR + bounding-box heuristics—or pair with ColPali-style visual page retrieval (`05.1`).

### Speech-to-Text, Text-to-Speech, and full-duplex voice-agent latency budgets
- **Cascaded pipeline:** `VAD (Voice Activity Detection) -> Streaming ASR (Whisper/Deepgram) -> LLM -> Streaming TTS (sentence-chunked)`. Easy to debug, guard, and tool-call, typically **500–900 ms** turn-around.
- **Native speech-to-speech:** Processes audio tokens end-to-end (~250–400 ms latency) preserving prosody/emotion, harder to audit and constrain with structured tool contracts.
- **Full-duplex voice budget:** Humans interrupt and notice pauses $>300\text{–}500\text{ ms}$; requires streaming VAD **barge-in cancellation** (aborting LLM + TTS streams immediately when user speaks), speculative filler phrases, and tight TTFT SLOs.

### Multimodal embeddings and cross-modal retrieval
- Dual-encoder models (CLIP, SigLIP, ColPali) map images, document page screenshots, and text queries into a shared embedding space—enabling direct *"find slide showing Q3 churn bar chart"* search without brittle captions.

### Media preprocessing, frame sampling, and bandwidth control
- Never send raw 4K PNGs or 60 fps video to a VLM: resize to task-appropriate resolutions, deduplicate static video frames via perceptual hashing / scene-change detection, sample at 0.5–2 fps unless fine motion is needed, and strip EXIF metadata before storage.

---

## 11.2 Reasoning Models and Test-Time Compute

Deep reference: [11.2 Reasoning models and test-time compute](../docs/11-multimodal-reasoning-and-emerging-patterns/11.2-reasoning-models-and-test-time-compute.md)

Wait—let's check the exact filename for `11.2`! Earlier `find` showed:
`/Users/vaibhavsaini/Desktop/Projects/Built/6_AI/docs/11-multimodal-reasoning-and-emerging-patterns/11.2-reasoning-models-and-test-time-compute.md`
Aha! Good catch—the link must be `../docs/11-multimodal-reasoning-and-emerging-patterns/11.2-reasoning-models-and-test-time-compute.md` (not `.../README.md` inside `11.2`). Let's double check every link carefully as we write!

Let's continue drafting `11.2`:
### Chain-of-thought, tree-of-thought, and verifier-guided search
- **Chain-of-thought (CoT):** Serializing intermediate steps gives the Transformer extra computation per decision (avoiding premature commitment in 1 forward pass).
- **Tree-of-thought (ToT) / Best-of-$N$ / MCTS:** Explores multiple candidate reasoning branches in parallel, scoring intermediate states with a Process Reward Model (PRM) or deterministic verifier to prune dead ends.

### Test-time compute scaling vs pre-training scaling
- Pre-training scales $N$ and $D$ once upfront; **test-time compute scaling** allocates extra inference FLOPs dynamically *per query* (longer RL-trained reasoning traces + majority voting/search). On verifiable math/code, an 8B–32B model with test-time compute can match a much larger 1-pass frontier model—flipping cost trade-offs depending on query difficulty.

### Reasoning token budgets, latency trade-offs, and hidden-trace handling
- Reasoning tokens can easily hit **5k–20k output tokens** before emitting the final answer—multiplying both cost (priced as output tokens!) and TTFT to the user-visible answer.
- Set explicit **`reasoning_effort` / `thinking_budget` caps**, hide or summarize internal scratchpad traces cleanly (watching out for prompt-injection leaks inside reasoning traces), and route simple CRUD/FAQ queries *away* from reasoning models (`06.3`).

### Combining symbolic solvers/verifiers with neural generators
- **Neuro-symbolic loops:** Let the LLM translate messy natural language into formal artifacts (Python tests, SQL, Z3/SMT constraints, Lean proofs, JSON schemas), run a **deterministic symbolic solver/compiler**, and feed exact counterexamples back into a bounded loop (`08.3`). Guarantees soundness where pure neural CoT still hallucinates arithmetic or logic.

---

## Key Trade-offs

| Dimension | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Voice agents | Cascaded (`ASR -> LLM -> TTS`) | Native Speech-to-Speech | **Cascaded** for strict tool contracts & auditability; **Native** when $<400\text{ ms}$ prosody/duplex UX wins |
| Document parsing | Text OCR + layout heuristics | VLM / ColPali visual pages | Use **VLMs** for complex charts, scans, and multi-column PDFs; text parsers for clean HTML/Markdown |
| Compute allocation | Always-on reasoning model | Tiered router $\to$ capped reasoning | Route routine tasks to fast **System-1** models; reserve **System-2 reasoning** for hard planning/code |
| Verification | Pure neural CoT | Neural generator + symbolic solver | Always pair neural reasoning with **deterministic compilers/verifiers** whenever formal checks exist |

---

## Interview Takeaways

1. **Images are expensive token blocks:** Explain how dynamic high-res tiling turns 10 PDF page images into 15k+ input tokens, impacting both prefill TTFT and KV cache memory (`10.1`).
2. **Voice agent latency math:** Adding VAD (50 ms) + ASR (150 ms) + LLM TTFT (250 ms) + TTS first byte (150 ms) = 600 ms minimum; streaming sentence-by-sentence into TTS and supporting instant barge-in cancellation are essential.
3. **Never put a reasoning model on a simple classification or autocomplete path:** 8,000 hidden reasoning tokens at output-token pricing kills both unit economics and P95 UX latency.
4. **Neuro-symbolic > pure CoT:** Don't ask an LLM to multiply 8-digit numbers or solve scheduling constraints in prose—have it emit Python/SQL/Z3 and execute it deterministically in a sandbox.

---

[← Chapter 10 — Inference Serving & GPU Systems](10-inference-serving-and-gpu-systems.md) · [Roadmap Hub](README.md) · [Next: Chapter 12 — AI System Design Case Studies →](12-ai-system-design-case-studies.md)
