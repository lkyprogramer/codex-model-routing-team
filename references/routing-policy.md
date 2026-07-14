# 路由策略

## 先选角色，再选执行档位

先检查已加载 custom agents 的 `name` 与 `description`。任务明确匹配专业角色时优先使用该角色，例如 `reviewer`、`docs-researcher`、`sql-pro`；基础 profile 不是封闭白名单。

没有专业角色匹配时使用下表。表内模型与推理强度是基础 profile 的唯一事实源。

| Profile | Model | Thinking | Permission | 适用工作 |
| --- | --- | --- | --- | --- |
| `explorer` | `gpt-5.6-terra` | `high` | `read-only` | 代码搜索、仓库探索、日志和测试分析、证据整理 |
| `worker` | `gpt-5.6-terra` | `xhigh` | `workspace-write` | 常规实现、测试、文档和边界明确的修复 |
| `deep-worker` | `gpt-5.6-sol` | `high`，必要时 `xhigh` | 按任务选择 `read-only` 或 `workspace-write` | 复杂调试、架构、安全、数据一致性和高风险多步骤推理 |
| `default` | `gpt-5.6-terra` | `high` | 默认 `workspace-write`，只读任务应收紧 | 无法归入其他类型、但不应继承主 Agent 高成本配置的普通子任务 |

## Deep-worker 升级条件

默认使用 `Sol/high`。仅在至少满足一项且主 Agent 能说明原因时使用 `Sol/xhigh`：

- 多个高风险约束相互作用，普通分析仍存在关键歧义。
- 涉及安全边界、数据一致性、并发竞态或不可逆迁移决策。
- 前一次有价值的执行已经收敛问题，但仍缺关键裁决。

不得因为主 Agent 当前使用 Ultra，就把 Worker 提升到 Ultra。

## 动态数量

- 只为互相独立、边界清晰、能明显提高速度或质量的子任务创建 Worker。
- 数量由可独立工作量、并行收益、剩余任务和协调成本动态决定，不设置固定累计上限或固定每波数量。
- `agents.max_threads`、宿主 Thread 上限或其他运行时限制只作为并发资源安全上限。
- 可以先创建一个高信息增益 Worker 验证执行面，再按结果增量补充。
- 新增 Worker 的预期收益低于协调成本时立即停止扩张。
- 默认 `agents.max_depth = 1`；所有 Worker 的任务包都禁止继续派生任务。

## 权限与所有权

- `read-only` 是硬权限要求，不得仅凭提示词声称已实现。
- 写任务按文件、模块、章节或 worktree 分配互斥所有权；同一文件同一时刻只允许一个写入者。
- `deep-worker` 的权限按实际工作决定，不因模型更强而自动获得写权限。
- `danger-full-access` 不属于自动路由 profile。确实需要时返回主 Agent 按当前授权处理。
- App Thread 接口不能表达所需 sandbox 时，切换到能强制权限的原生 custom agent 或 CLI Worker。

## Maker / Verifier 路由

- Researcher：优先领域只读 custom agent，否则 `explorer = Terra/high/read-only`。
- Maker：常规实现使用 `worker = Terra/xhigh/workspace-write`；复杂高风险实现使用 `deep-worker = Sol/high|xhigh`。
- Verifier：优先 `reviewer`、领域审查 agent 或 `verify-claims`。没有专业角色时使用 CLI `default --sandbox read-only`；高风险裁决可使用 CLI `deep-worker --sandbox read-only`。
- 独立性来自 fresh context、原始证据和不同职责，不强制为了形式切换模型。
- App Thread 无法提供硬只读权限时，不得作为要求只读的 Verifier。

## 失败升级

普通 Worker 信息不足时优先在同一 Worker 中追问一次。Verification loop 的 Gate FAIL 必须回到 Maker 修复，再由独立 Verifier 复核。仍缺关键结果时，按以下顺序选择一项：

1. 补充任务包中的缺失证据或验收标准。
2. 在同一 profile 内提升 thinking。
3. 从 `worker` 升到 `deep-worker`。
4. 由主 Agent 接管。

不要无变化重复创建，也不要用旧模型静默替代不可用的指定模型。
