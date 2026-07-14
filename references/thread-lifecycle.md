# Worker 生命周期

## 选择执行面

按以下顺序选择第一个能同时满足 profile、权限和可观察性的执行面。

### 1. 原生 custom agent

当 `spawn_agent` 明确暴露 `agent_type` 或等价角色参数时：

1. 从已加载 custom agents 中选择确切 `name`。
2. 调用时显式传入该 name；`task_name` 只使用语义任务标签。
3. 创建后通过运行时元数据确认 `agent_role`、model、reasoning effort 和 sandbox；不可观察时如实标注未验证。
4. Worker 完成后由主 Agent 汇总和验证。

如果工具只暴露 `task_name`，不得把任务标签当成 profile 绑定。

### 2. Codex App 独立 Thread

原生工具无法显式绑定 profile，但 `codex_app__create_thread` 可用时：

1. 有工作区产物时先用 `codex_app__list_projects` 定位项目并选择 local 或 worktree；纯聊天交付才使用 projectless。
2. 从路由策略取得精确 model 与 thinking，调用 `create_thread`。
3. 立即用 `read_thread` 确认正式 `threadId`、cwd 和 turn 状态已经实体化。
4. 在创建时记录 `thread_id / role / profile / model / thinking / requested_permission`；不要依赖事后反查恢复路由信息。
5. 用 `send_message_to_thread` 在原 Thread 追问；结果被主 Agent 验证并采纳后才归档。

App Thread 是独立 Worker，不得称为原生 Subagent 或 custom agent。若 `create_thread` 没有 sandbox/permission 参数，`requested_permission` 只是任务约束，不是硬隔离；需要硬只读时切换到其他执行面。

### 3. 纯 CLI 独立 Worker

原生工具无法绑定 profile，且 App Thread 工具不可用或不能满足权限时，使用：

```bash
python3 <skill-dir>/scripts/run_cli_worker.py \
  --profile explorer \
  --cwd /absolute/project/path \
  --prompt-file /absolute/task-packet.md \
  --events /absolute/worker-events.jsonl \
  --last-message /absolute/worker-result.md
```

启动器显式传入 model、reasoning effort 与 sandbox，并通过参数数组调用 `codex exec`。`deep-worker` 可用 `--thinking xhigh`，并必须显式选择 `--sandbox read-only` 或 `workspace-write`。`default` 可用 `--sandbox read-only` 收紧权限。

CLI Worker 是独立 Codex session，不共享主任务完整历史。任务包必须自包含；主 Agent 保存事件和最终消息，负责结果整合与验证。

## Fresh-context Verifier

启用 [验证闭环](verification-loop.md) 时，Verifier 作为新的只读 Worker 创建：

- 原生 v1 使用确切 reviewer/领域审查 agent name，并采用 context-free 或部分历史 fork。
- App 使用独立 Thread；接口不能提供硬只读时切换到 CLI。
- CLI 使用独立 `codex exec` session，传入自包含 verifier task packet。
- 不 resume Maker session，不复制 Maker 完整对话，不把 Maker claim 当作期望答案。

Verifier 完成后记录逐 Gate 结果和证据。FAIL 退回 Maker；BLOCKED 交由主 Agent 解阻。重试仍创建 fresh-context Verifier，避免失败结论和修复过程污染后续判断。

## 并发与失败

- 先确认第一个真实 Worker 已实体化或已开始输出事件，再增量创建后续 Worker。
- 同时运行数不得超过当前宿主和 `agents.max_threads` 等资源上限。
- 创建失败时停止同类无变化重试，保留已成功 Worker，由主 Agent 接管失败项或更换有实质差异的执行面。
- 新 Worker 必须有新的独立价值；不得为了填满并发额度而派遣。

## 完成与审计

主 Agent 对每个 Worker 记录：

```text
task_name, role, profile, execution_surface, model, thinking,
permission, thread_or_session_id, status, output, adopted, archived,
plan_version, gate_results, evidence, failure_signature, adoption_status
```

最终交付必须说明哪些字段已由运行时观察确认，哪些只是请求值。
