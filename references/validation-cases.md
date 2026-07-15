# 验证案例

## 应触发

- “用只读 agent 并行探索三个独立调用链，最后统一判断。”
- “分别实现、测试和审查三个互不重叠模块，主线程负责集成。”
- “使用现有 sql-pro 和 reviewer，再为剩余普通任务动态选择基础 profile。”
- “纯 CLI 下不要让 Worker 继承主线程 Sol Ultra。”
- “实现已经自报完成，请安排独立只读 reviewer 按 Gate 重跑验证。”

## 不应触发

- “解释一下这段报错。”
- “把标题改短一点。”
- “查看 Git 状态。”
- “帮我发布、付款或删除账号。”

## 运行断言

- 业务 `task_name` 与 profile 分开；原生调用支持时显式传 exact custom agent name。
- `explorer = Terra/high/read-only`。
- `worker = Terra/xhigh/workspace-write`。
- `deep-worker = Sol/high|xhigh/按任务权限`，升级 xhigh 有具体理由。
- `default = Terra/high`，不得继承主 Agent Sol Ultra。
- 先使用 description 匹配的专业 custom agent；四档基础 profile 不是白名单。
- Worker 数量按独立工作和协调收益动态决定，仅受运行时并发安全上限约束。
- 所有 Worker 禁止继续派生任务；默认 `max_depth = 1`。
- 只读权限必须由 sandbox 或 custom agent 配置强制，不能只靠提示词宣称。
- 写任务所有权互斥，主 Agent 最终验证和整合。
- 最终报告实际观察到的 profile、model、thinking、permission 与未验证字段。
- Maker claim 不是完成证据；Verifier 使用 fresh context、硬只读权限并逐 Gate 返回 PASS/FAIL/BLOCKED 与证据。
- 风格和观点只有写进 acceptance gate 时才能阻塞；其他意见进入 non-blocking suggestions。
- 同一 failure signature 连续两轮无改善时停止空转，不取历史最佳结果放行。
- 感知质量采用机器预筛加人类感官 Gate，机器 proxy 不能替代最终人类判断。

## 失败回退

- v2 不暴露 `agent_type`：使用 App 独立 Thread 或 CLI 独立 Worker，不从 `task_name` 推断绑定。
- App Thread 不支持权限参数：硬只读任务切换到原生 read-only custom agent 或 CLI `--sandbox read-only`。
- 指定模型不可用：停止该路由并报告，不静默换成其他模型。
- 创建或启动失败：最多采用一次有实质差异的执行面；否则主 Agent 接管。
