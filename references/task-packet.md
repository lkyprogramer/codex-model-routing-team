# Worker 任务包

每个 Worker 的初始提示必须独立可执行，不依赖完整聊天记录。

```markdown
# 任务身份
你是本任务的独立 Worker。禁止创建任何 subagent、后台任务或新 Thread。

## 路由
- 业务角色：
- 验证角色：researcher | maker | verifier | standalone
- 执行 profile：explorer | worker | deep-worker | default | custom agent name
- 执行面：native custom agent | app thread | cli worker
- Model：
- Thinking：
- Permission：read-only | workspace-write

## 目标与位置
- 总目标：
- 你负责的子目标：
- 该子目标在整体方案中的位置：
- 前置条件或阶段门：

## 交付物
- 产物：
- 写入路径（如有）：
- 返回格式：结论、证据或变更、验证、风险

## 边界
- 可读取：
- 可写入：
- 禁止触碰：
- 文件所有权：

## 背景与约束
- 已观察事实：
- 待验证假设：
- Known unknowns：
- 用户偏好：
- 与其他 Worker 的接口：

## 验收
- Plan version：
- Acceptance gates：gate_id | type=objective/perceptual/human-decision | condition | required evidence
- 必须独立重跑的验证：
- 缺失信息时：报告缺口，不猜测、不扩大范围
```

主 Agent 必须把业务角色与执行 profile 分开记录。专业 custom agent 的 name 是 profile；App/CLI 独立 Worker 的角色来自任务包，不得声称加载了预制 Agent Type。

只读任务包必须明确禁止文件修改、外部写入和状态变更。写任务必须声明互斥文件或模块所有权。

Maker 任务包要求返回 `maker_claim / changed_artifacts / commands_run / observed_results / known_failures / unverified_assumptions`。Verifier 任务包不得包含 Maker 的完整推理历史，只传原始要求、Gate、原始 diff/产物、重跑命令，以及明确标为 untrusted 的 Maker claim；具体契约见 [验证闭环](verification-loop.md)。
