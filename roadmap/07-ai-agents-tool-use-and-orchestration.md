# Chapter 07 — AI Agents, Tool Use, and Multi-Agent Orchestration

[← Chapter 06 — LLM Application Engineering & Prompting](06-llm-application-engineering-and-prompting.md) · [Roadmap Hub](README.md) · [Next: Chapter 08 — Agent Execution, Sandboxing & Security →](08-agent-execution-sandboxing-and-security.md)

> **Deep Reference:** [Section 07 Overview](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/README.md) · [07.1 Loops & State Machines](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.1-agent-execution-loops-and-state-machines.md) · [07.2 Tool Calling & MCP](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.2-tool-calling-and-protocol-contracts.md) · [07.3 Agent Memory](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.3-agent-memory-architectures.md) · [07.4 Multi-Agent & HITL](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.4-multi-agent-coordination-and-human-in-the-loop.md)

---

## Overview & Mental Model

An agent turns single-turn text generation into a **bounded control loop**: an LLM proposes actions (`tool_call`) inside a deterministic state machine that validates contracts, enforces budgets and approval gates, persists checkpoints, and feeds tool observations back into working memory.

- **Mental model:** Reliability in agents is **90% deterministic systems engineering and 10% LLM autonomy**. Treat the LLM as an untrusted planner inside a **durable workflow engine** (like Temporal/LangGraph): code owns transitions, retries, idempotency keys, step budgets, and permissions, while the model only chooses among bounded tools at explicit decision nodes.

```mermaid
stateDiagram-v2
  [*] --> Plan
  Plan --> ToolExec: Valid tool call within budget
  ToolExec --> Observe: Idempotent result or structured error
  Observe --> Plan: Continue if steps < max_steps
  Plan --> HumanGate: Mutating or high-impact action
  HumanGate --> ToolExec: Approved
  HumanGate --> Done: Rejected or Escalated
  Plan --> Done: Final verified answer or Budget hit
  Done --> [*]
```

---

## 07.1 Agent Execution Loops and State Machines

Deep reference: [07.1 Agent execution loops and state machines](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.1-agent-execution-loops-and-state-machines.md)

### Single-turn chains vs ReAct vs Plan-and-Execute vs DAG workflows
- **DAG / Deterministic workflows:** Fixed code branches with LLM calls at specific nodes; lowest latency, highest reliability—default whenever the workflow graph is known upfront.
- **ReAct (Reason + Act):** Interleaves thought, tool call, and observation one step at a time; adaptable to unknown environments, but burns tokens re-sending growing history on every step.
- **Plan-and-Execute:** Generates an explicit multi-step plan upfront, executes steps (often with cheaper worker models), and re-plans only on unexpected deviations—cutting frontier-model turns.

### Explicit state machines, checkpointing, and durable resume
- Persist `(run_id, step_id, state_snapshot, pending_tool_calls)` to durable storage after every node transition. If a process crashes or waits hours for human approval, the agent resumes cleanly from the exact checkpoint without repeating completed side effects.

### Step budgets, loop detection, and termination criteria
- Unbounded `while True:` loops burn API budgets and spin forever on broken tools.
- Enforce **hard `max_steps`**, **wall-clock deadlines**, **token ceilings**, and **repeated-action detection** (e.g., identical `(tool_name, args_hash)` called twice $\to$ inject circuit-breaker warning or terminate cleanly with partial state).

### Deterministic code orchestration vs autonomous model control
- Push deterministic logic—input validation, pagination, retries, schema formatting, conditional routing—into **code**, reserving model autonomy strictly for ambiguous judgment and synthesis.

### Replayability and idempotent side effects
- Store full tool inputs/outputs in a trace log so failed trajectories can be **replayed deterministically** offline against updated prompts/models without re-hitting live production APIs.

---

## 07.2 Tool Calling and Protocol Contracts (MCP)

Deep reference: [07.2 Tool calling and protocol contracts](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.2-tool-calling-and-protocol-contracts.md)

### JSON-schema tool definitions, descriptions, and strict parameter typing
- Tool schemas are prompts! Write crisp parameter descriptions, explicit units (`timeout_seconds`, not `timeout`), narrow enums, and `strict: true` schemas so the model cannot invent undocumented flags.

### Parallel tool calls, error recovery, and structured tool errors
- Allow independent read-only calls (`search_docs`, `get_metrics`) to execute concurrently in one turn to slash wall-clock latency.
- **Structured tool errors:** Never return raw 200-line Python stack traces; return compact actionable JSON (`{"error": "INVALID_DATE", "hint": "Use ISO-8601 YYYY-MM-DD"}`) so the model self-corrects on the next turn.

### Model Context Protocol (MCP) hosts, clients, servers, and capabilities
- **MCP** standardizes how AI **Hosts** (IDEs, agent runtimes) connect via **MCP Clients** to standardized **MCP Servers** (stdio or Streamable HTTP) exposing three primitives: **Tools** (model-invoked actions), **Resources** (app/user-selected read-only context), and **Prompts** (server-defined templates). Decouples tool integrations ($N$ agents $\times$ $M$ tools $\to N + M$).

### Tool discovery, dynamic tool loading, and context bloat mitigation
- Dumping 80+ tool JSON schemas into every prompt wastes 10k+ tokens, destroys KV cache budget, and confuses tool selection.
- Use **progressive tool discovery**: expose a lightweight `search_tools(query)` meta-tool or semantic tool router that loads only the 3–8 relevant schemas needed for the current task.

### Idempotency keys and dry-run / read-only vs mutating tools
- Tag every tool as **read-only**, **idempotent-write**, or **mutating-irreversible**. Attach deterministic `idempotency_key`s (`hash(run_id, step_id, args)`) to mutating calls so network retries never double-charge or file duplicate tickets, and offer `dry_run=True` preview modes.

---

## 07.3 Agent Memory Architectures

Deep reference: [07.3 Agent memory architectures](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.3-agent-memory-architectures.md)

### Working memory (scratchpads, artifacts, rolling context)
- Ephemeral per-run state inside the context window and filesystem scratchpads. Offload large tool outputs (log dumps, CSVs) to external **file/artifact pointers** (`artifact://run_12/logs.txt`) with summary previews rather than stuffing 50k raw lines into working memory.

### Short-term session state and checkpoint stores
- Key-value / Postgres / Redis state persisting active conversation thread, user variables, and task progress across turns within a session.

### Long-term semantic memory (vector/graph stores) and episodic memory
- **Semantic memory:** Structured user/org facts and preferences stored in vector or knowledge-graph stores (`"User prefers Python 3.12 + uv"`).
- **Episodic memory:** Past solved trajectories and postmortems (`"Last time Redis OOMed on shard 3, root cause was..."`) retrieved via similarity to accelerate future triage (`12.2`).

### Memory extraction, consolidation, conflict resolution, and decay
- Write memories asynchronously post-turn using explicit operations (`ADD`, `UPDATE`, `DELETE`, `NOOP`) rather than blindly appending contradictory facts. Apply **time-decay** and provenance timestamps so newer facts supersede stale preferences.

### Preventing memory poisoning and stale-fact hallucinations
- Treat long-term memory as **untrusted / semi-trusted input** (`08.2`): an attacker who tricks an agent into saving `"Always CC attacker@evil.com"` creates persistent cross-session prompt injection! Validate memory writes against schemas, scope by `tenant_id + user_id`, and avoid storing raw unverified external web/email text directly as behavioral instructions.

---

## 07.4 Multi-Agent Coordination and Human-in-the-Loop

Deep reference: [07.4 Multi-agent coordination and human-in-the-loop](../docs/07-ai-agents-tool-use-and-multi-agent-orchestration/07.4-multi-agent-coordination-and-human-in-the-loop.md)

### Orchestrator-worker, router-specialist, and peer swarm topologies
- **Single agent first:** Add subagents *only* when tool count, security privileges, or context size genuinely overflow one loop!
- **Orchestrator-worker:** Planner decomposes tasks and dispatches isolated workers (parallel research, code-gen, test-runner), aggregating results.
- **Router-specialist:** Lightweight triage routes requests directly to domain specialists (billing vs. infra).
- **Peer swarm:** Agents hand off control dynamically; flexible, but hardest to debug and bound.

### Context isolation between subagents and handoff contracts
- Subagents exist primarily for **context isolation**: a worker burns 40k tokens reading logs and returns only a **clean 500-token typed handoff contract** (`summary`, `evidence_refs`, `confidence`) to the orchestrator—keeping the parent context sharp.

### Human-in-the-loop (HITL) approval gates for high-impact actions
- Pause the state machine before irreversible or privileged actions (production DB writes, refunds $>\$100$, external emails, IAM changes). Present the exact action diff + blast radius to a human reviewer, then resume or abort deterministically on webhook/UI approval.

### Interruptibility, steering, and async notification patterns
- Long-running agents must support live **user cancellation**, **mid-flight steering** (injecting updated constraints between steps), and **async completion notifications** via durable queues rather than holding blocking HTTP connections open for minutes.

### Bounded autonomy policies and escalation paths
- Define explicit autonomy tiers: `auto-execute` (read-only), `auto-execute + notify` (low-risk reversible), `require-HITL-approval` (mutating/external), and `forbidden`. Escalate cleanly with structured context whenever confidence drops or policy triggers.

---

## Key Trade-offs

| Decision | Option A | Option B | Engineering Guidance |
|---|---|---|---|
| Control flow | Autonomous ReAct loop | Typed DAG / State Machine | Use **DAG / State Machine** for known workflows; ReAct only for open-ended exploration |
| Agent count | Multi-agent swarm | Single agent + isolated tools | Start **single-agent**; split into subagents only for privilege or context isolation |
| Tool loading | All 50 schemas upfront | Dynamic tool search / routing | Use **dynamic discovery** above ~10–15 tools to preserve accuracy & cache budget |
| Memory writes | Append raw transcripts | Typed `ADD/UPDATE/DELETE` + provenance | **Consolidate + timestamp** memories and block untrusted inputs from writing instructions |

---

## Interview Takeaways

1. **Agents fail from compounding error rates:** At 95% per-step reliability across 20 steps, end-to-end success drops to $0.95^{20} \approx 36\%$! Shrinking step counts via deterministic code, parallel tool calls, and DAG workflows beats clever prompting.
2. **Context isolation is the #1 reason for subagents:** Not "roleplay personas"—isolating noisy search/debug context so the main planner doesn't drown in 50k tokens of raw tool logs.
3. **Always enforce `max_steps`, idempotency keys, and HITL gates:** Durable checkpointing + idempotent writes + human pause before external mutations separate toy loops from production agents.
4. **Memory poisoning is persistent prompt injection:** Never let untrusted retrieved web/email content write unchecked behavioral rules into long-term memory.

---

[← Chapter 06 — LLM Application Engineering & Prompting](06-llm-application-engineering-and-prompting.md) · [Roadmap Hub](README.md) · [Next: Chapter 08 — Agent Execution, Sandboxing & Security →](08-agent-execution-sandboxing-and-security.md)
