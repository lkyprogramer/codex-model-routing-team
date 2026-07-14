# 可选 Maker / Verifier 验证闭环

仅在非平凡实现、存在可判定验收条件，且独立复核能明显降低误报完成风险时启用。简单任务、强顺序任务、无法定义有效 Gate 或协调成本高于收益时，由主 Agent 直接完成并验证。

## 1. 先收敛未知项与 Gate

主 Agent 在派遣 Maker 前维护：

- `plan_version`：当前方案版本。
- `known_unknowns`：会改变实现或验收的待查事实。
- `acceptance_gates`：逐项可判定的完成条件、证据来源和责任人。

把互相独立的 unknown 交给 `explorer` 或更匹配的只读专业 custom agent。Researcher 只返回事实、来源和未解决缺口，不修改方案或实现。主 Agent 对高影响事实抽样复核，解决冲突后更新 `plan_version` 和 Gate。

Gate 类型：

- `objective`：测试、构建、schema、数据核对、重放、日志或可复现命令能够判定。
- `perceptual`：视觉、语音、文案人味等感知质量；机器检查只做预筛，必须包含人类感官 Gate。
- `human-decision`：产品取舍、付费、发布、不可逆动作或无法被技术证据替代的裁决。

## 2. Maker 执行

Maker 使用 `worker` 或 `deep-worker`，拥有明确且互斥的写入范围。Maker 返回：

```text
maker_claim, changed_artifacts, commands_run, observed_results,
known_failures, unverified_assumptions
```

`maker_claim` 只是待验证声明，不是完成证据。主 Agent 不因 Maker 自报 done 而关闭 Gate。

## 3. Fresh-context Verifier

Verifier 必须只读且与 Maker 上下文独立：

- 优先选择 description 匹配的 `reviewer`、领域审查 agent 或 `verify-claims` 工作流。
- 没有专业角色时，使用 CLI `default --sandbox read-only`；高风险裁决可使用 CLI `deep-worker --sandbox read-only`。
- 原生 spawn 必须使用 context-free 或部分历史 fork；不得把 Maker 的完整推理历史复制给 Verifier。
- App Thread 没有硬 sandbox 时，不用于要求强制只读的 Verifier。

Verifier 只接收：原始需求、当前 `plan_version`、acceptance gates、原始 diff/产物、可重跑命令，以及标记为 untrusted 的 Maker claim。不得接收“预期应该 PASS”的结论暗示。

Verifier 对每个 Gate 返回：

```text
gate_id, result=PASS|FAIL|BLOCKED, evidence, failure_signature,
reproduction_or_command, residual_risk
```

规则：

- 独立重跑关键检查；不能只转述 Maker 日志。
- 只判断和报告，不修改文件、不替 Maker 修复。
- 只有明确写入 acceptance gate 的风格、命名或产品要求才能阻塞交付；其他偏好进入 `suggestions_non_blocking`。
- 没有证据时不得 PASS；环境或权限阻断时返回 BLOCKED，并说明最小解阻动作。

## 4. 失败回路与停止条件

Gate FAIL 后，主 Agent 提取 `failure_signature`，让 Maker 只修复失败条件及其依赖边界，再由 fresh-context Verifier 重跑失败 Gate 和受影响 Gate。

- 连续两轮 `failure_signature` 没有实质改善时停止空转，交回主 Agent 或用户裁决。
- 新证据改变根因时可以继续，但必须记录变化原因。
- 任何轮次的历史 PASS 都不能覆盖最终 FAIL；禁止“取最好一轮”放行。
- 感知质量的机器 proxy 即使全部 PASS，也不能替代未完成的人类感官 Gate。

## 5. 状态与收尾

复用上游 plan、task ledger 或 `agent_team/state.json`，不要创建第二真源。至少记录：

```json
{
  "plan_version": null,
  "known_unknowns": [],
  "acceptance_gates": [],
  "verification_rounds": [],
  "failure_signature": null,
  "adoption_status": "accepted_without_rework | accepted_after_rework | rejected | pending"
}
```

主 Agent 抽核 Verifier 证据，完成最终集成验证，并报告哪些 Gate 已通过、失败、阻塞或等待人类判断。把可复用教训记录为 retrospective 或 eval case；只有用户明确要求时才修改 Skill 本身。
