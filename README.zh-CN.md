# Codex 模型路由团队

[English](README.md)

让主 Agent 负责规划、集成和验收，把独立工作按明确 profile 路由到成本与能力匹配的 Codex Worker。支持原生 custom agent、Codex App 后台 Thread，以及纯 CLI 独立 Worker。

对具有明确验收 Gate 的非平凡实现，可选启用独立验证闭环：Researcher 收敛未知项，Maker 实现，fresh-context 只读 Verifier 独立重跑 Gate，主 Agent 根据证据集成。简单任务不强制增加这一流程。

## 基础 Profile

| Profile | Model | Thinking | Permission |
| --- | --- | --- | --- |
| `explorer` | `gpt-5.6-terra` | `high` | `read-only` |
| `worker` | `gpt-5.6-terra` | `xhigh` | `workspace-write` |
| `deep-worker` | `gpt-5.6-sol` | `high` / `xhigh` | 按任务选择 |
| `default` | `gpt-5.6-terra` | `high` | 默认 `workspace-write`，可收紧为只读 |

专业 custom agent 优先于基础 profile；这四档是动态任务的兜底，不是白名单。Worker 数量由任务结构和并行收益动态决定，`agents.max_threads` 或宿主限制只作为并发安全边界。

## 为什么需要多个执行面

Codex 原生工具暴露 `agent_type` 时，Skill 会按确切 custom agent name 路由。MultiAgentV2 未暴露 `agent_type` 时，`task_name` 不能证明 profile 绑定，此时改用：

- Codex App：`create_thread(model, thinking, ...)` 独立后台任务。
- 纯 CLI：`scripts/run_cli_worker.py` 启动带显式 model、thinking 和 sandbox 的 `codex exec` Worker。

因此后台 Worker 不会隐式继承主 Agent 的 Sol Ultra。

## 安装

```bash
npx skills add lkyprogramer/codex-model-routing-team -g -a codex --skill codex-model-routing-team -y
```

## 使用

```text
使用 $codex-model-routing-team 并行探索三个独立调用链，优先使用已有专业 custom agents，其余使用 explorer。
```

```text
使用 $codex-model-routing-team 分别实现两个互不重叠模块；普通实现使用 worker，关键架构裁决使用 deep-worker。
```

```text
使用 $codex-model-routing-team 实现这个变更，并在完成后创建 fresh-context 只读 verifier，按 acceptance gates 独立重跑关键验证。
```

纯 CLI 独立 Worker 示例：

```bash
python3 scripts/run_cli_worker.py \
  --profile explorer \
  --cwd /absolute/project/path \
  --prompt-file /absolute/task-packet.md \
  --events /absolute/worker-events.jsonl \
  --last-message /absolute/worker-result.md
```

完整流程见 [SKILL.md](SKILL.md)，路由与生命周期规则见 [references](references/)。

## 验证

```bash
python3 -m unittest discover -s tests -v
python3 scripts/run_cli_worker.py --profile explorer --cwd . --prompt test --dry-run
```

## License

[MIT](LICENSE)
