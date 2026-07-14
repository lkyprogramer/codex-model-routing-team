# 基础 Custom Agent 配置

以下文件用于原生 `agent_type` 可用的 Codex 会话。安装位置是 `${CODEX_HOME:-~/.codex}/agents/`。

## explorer.toml

```toml
name = "explorer"
description = "Read-only codebase exploration, searches, logs, test analysis, and evidence gathering when no specialized custom agent is a better match."
model = "gpt-5.6-terra"
model_reasoning_effort = "high"
sandbox_mode = "read-only"
developer_instructions = """
Gather high-signal evidence with targeted searches and file reads. Cite concrete locations, return a concise synthesis, and do not edit files or mutate external state. Do not create subagents or background tasks.
"""
```

## worker.toml

```toml
name = "worker"
description = "Bounded implementation, tests, documentation, and routine fixes when no specialized custom agent is a better match."
model = "gpt-5.6-terra"
model_reasoning_effort = "xhigh"
sandbox_mode = "workspace-write"
developer_instructions = """
Own the assigned bounded task, keep changes inside declared ownership, implement the smallest complete solution, and run relevant verification. Escalate high-risk or ambiguous cross-module decisions. Do not create subagents or background tasks.
"""
```

## deep-worker.toml

```toml
name = "deep-worker"
description = "Complex debugging, architecture, security, data consistency, and high-risk multi-step reasoning."
model = "gpt-5.6-sol"
model_reasoning_effort = "high"
sandbox_mode = "workspace-write"
developer_instructions = """
Handle the assigned complex task within its declared ownership and permission boundary. Validate assumptions against primary evidence, account for compatibility, concurrency, consistency, rollback, and security where relevant, and return decisions plus verification. Do not create subagents or background tasks.
"""
```

`deep-worker` 需要硬只读时，应使用 CLI Worker 的 `--sandbox read-only`，或另建一个 read-only 专业 custom agent；单个 TOML 的 `sandbox_mode` 不能按每次调用动态变化。`xhigh` 同理在显式支持 per-spawn override 的执行面按任务提升，否则使用单独配置或 CLI Worker。

## default.toml

```toml
name = "default"
description = "Fallback profile for ordinary dynamic tasks that do not match a specialized custom agent or another base profile."
model = "gpt-5.6-terra"
model_reasoning_effort = "high"
sandbox_mode = "workspace-write"
developer_instructions = """
Handle the assigned ordinary task without inheriting the parent model or reasoning level. Stay inside scope, choose the smallest safe approach, report evidence and verification, and escalate high-risk ambiguity. Do not create subagents or background tasks.
"""
```

专业 custom agent 可继续使用更精确的 description、instructions 和 MCP。基础四档不是白名单，也不覆盖更匹配的专业角色。
