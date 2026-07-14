# 上游 Skill 适配协议

上游 Skill 已定义任务拆分、阶段顺序、文件路径和验收标准时，本 Skill 作为执行路由层。

## 权责

上游 Skill 拥有：目标、Scale、子任务、阶段门、产物、业务验收和质量门。

本 Skill 拥有：profile、model、thinking、permission、执行面、Worker 生命周期、运行时并发容量、单写者、独立 Verifier 和审计。

不得重新执行上游 Scale、改写阶段依赖、跳过 verifier/reviewer 等质量门，或创建第二套状态真源。

## 执行

1. 读取上游计划、账本、阶段门和输出路径。
2. 对当前可运行任务逐项选择专业 custom agent 或四档基础 profile。
3. 仅为当前依赖已经满足且彼此独立的任务创建 Worker；后续阶段到达时再增量创建。
4. 有工作区产物时绑定匹配项目，并分配互斥所有权。
5. 按 [Worker 生命周期](thread-lifecycle.md) 创建、确认、读取和追问。
6. 主 Agent 验证产物，更新原账本；轻量 App Thread 只有结果采纳后才归档。

上游已经定义 verifier/reviewer 或 Gate 时直接复用，不再创建第二套验证流程。上游没有独立验收且任务满足 [验证闭环](verification-loop.md) 条件时，才增加 fresh-context Verifier。

在原账本增加：

```json
{
  "task_name": null,
  "role": null,
  "profile": null,
  "execution_surface": null,
  "thread_or_session_id": null,
  "model": null,
  "thinking": null,
  "permission": null,
  "attempt": 0,
  "plan_version": null,
  "gate_results": [],
  "failure_signature": null,
  "adoption_status": "pending",
  "adopted": false,
  "archived": false
}
```

并发数量由当前阶段可运行工作和运行时资源上限决定，不为未来阶段预设固定累计额度；必须确保后续质量门仍能获得资源。
