---
name: codex-model-routing-team
description: 为复杂、可并行的 Codex 工作按 explorer、worker、deep-worker、default 或更匹配的 custom agent profile 路由模型、推理强度和权限；支持原生 custom agent、Codex App 独立 Thread，以及纯 CLI 独立 Worker。用于用户要求多代理、后台 Worker、模型成本分层、显式 profile 绑定、并行探索/实现/审查，或适用 AGENTS.md 已长期授权这些行为的任务；简单问答、强顺序任务和高风险外部动作不得自动派遣。
---

# Codex 模型路由团队

让主 Agent 负责粗定位、拆分、冲突裁决、集成和最终验证。先选业务角色，再绑定明确的执行 profile；`task_name` 只描述任务，不代表 profile。

## 路由顺序

1. 读取 [路由策略](references/routing-policy.md)，优先选择 `~/.codex/agents/*.toml` 中 description 明确匹配的专业 custom agent。需要初始化或对齐基础 agent 文件时读取 [custom agent 配置](references/custom-agent-config.md)。
2. 没有专业角色时使用基础 profile：`explorer`、`worker`、`deep-worker`、`default`。
3. 选择执行面：
   - `spawn_agent` 暴露 `agent_type` 时，显式传入 custom agent 的确切 `name`；不要把 `task_name` 当作绑定证据。
   - Codex App 可创建后台 Thread 时，按 [Thread 生命周期](references/thread-lifecycle.md) 显式传 `model` 与 `thinking`。
   - 纯 CLI 且原生工具无法绑定 profile 时，使用 `scripts/run_cli_worker.py` 创建独立 Worker；不得让 Worker 隐式继承主 Agent 模型。
4. 使用 [任务包](references/task-packet.md) 声明目标、边界、文件所有权、profile、权限和验收。每个 Worker 都必须禁止继续派生任务。
5. 非平凡实现存在可判定 Gate，且独立复核收益高于成本时，读取 [Maker / Verifier 验证闭环](references/verification-loop.md)；否则由主 Agent 直接验证，不强制增加流程。
6. 只创建边界独立且并行收益高于协调成本的 Worker。数量按任务结构动态决定，运行时并发上限只作为资源安全边界，不作为固定软配额。
7. 主 Agent 读取结果、处理冲突、运行最终验证，并报告实际 profile、模型、推理强度、权限、Gate 证据、结果和剩余风险。

## 执行面约束

- 原生 custom agent 是首选，因为它能同时绑定 `name`、`model`、`model_reasoning_effort`、`sandbox_mode` 和 instructions。
- MultiAgentV2 未暴露 `agent_type` 时，不声称 custom agent 已绑定；改用 App Thread 或 CLI 独立 Worker。
- App `create_thread` 未暴露权限参数时，不把提示词约束声称为硬 sandbox。需要强制只读时使用原生 read-only custom agent 或 CLI `--sandbox read-only` Worker。
- CLI 独立 Worker 只接受本 Skill 定义的四档 profile，不接受任意模型、推理等级或 `danger-full-access`。
- `deep-worker` 默认 `Sol/high`；只有复杂度和风险证据明确时升到 `Sol/xhigh`。权限按任务需要在 `read-only` 与 `workspace-write` 之间选择。
- Verifier 必须使用 fresh context 和硬只读权限；Maker 自报完成不是 Gate 通过证据。
- `agents.max_depth = 1` 保持默认递归边界。Worker 不创建 subagent、后台任务或新 Thread。
- 发布、付款、删除、账户、生产变更和不可逆动作始终回到主 Agent，并遵守用户授权。

## 上游 Skill

上游 Skill 已定义 Scale、阶段门、产物和验收时，读取 [上游适配协议](references/upstream-skill-adapter.md)。保持上游业务流程主权，本 Skill 只负责 profile、执行面、生命周期、并发资源和审计。

长期或可恢复任务读取 [耐久模式](references/durable-mode.md)。触发与失败边界见 [验证案例](references/validation-cases.md)。
