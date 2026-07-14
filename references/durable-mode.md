# 耐久项目模式

## 进入条件

满足任一条件时使用：预计超过 30 分钟；有多个正式交付物；需要跨任务恢复；涉及外部、生产、账户或成本审批；用户明确要求持续 Agents Team。

## 状态真源

优先复用上游 Skill 已有的 plan、task ledger 或 run summary，并增加 Worker 路由与生命周期字段。只有没有上游状态系统时，才在项目根目录创建：

```text
agent_team/
  state.json
  task-board.md
  packets/
  handoffs/
```

`state.json` 至少记录：根任务目标、运行时并发上限、每个 Worker 的 task name、role、profile、执行面、thread/session id、model、thinking、permission、所有权、状态、尝试次数、输出、采纳与归档状态。

不设置固定累计 Worker 数。恢复时先读取账本，计算仍有独立价值的剩余工作和当前运行时容量，禁止重复创建已完成任务。

## 风险门与回滚

Worker 只能准备发布、付款、删除、账户、生产变更和不可逆操作所需材料；实际动作回到主 Agent 并遵守用户授权。

回滚范围只包括本 Skill 新建的 Worker、协调文件和未集成的 Worker 变更。不得删除用户既有工作；文件撤销按项目版本控制与所有权逐项执行。
