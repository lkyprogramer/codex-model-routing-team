# Worker 任务包

每个 Worker 的初始提示必须独立可执行，不依赖完整聊天记录。

```markdown
# 任务身份
你是本任务的独立 Worker。禁止创建任何 subagent、后台任务或新 Thread。

## 路由
- 业务角色：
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
- 用户偏好：
- 与其他 Worker 的接口：

## 验收
- 完成标准：
- 必须运行的验证：
- 缺失信息时：报告缺口，不猜测、不扩大范围
```

主 Agent 必须把业务角色与执行 profile 分开记录。专业 custom agent 的 name 是 profile；App/CLI 独立 Worker 的角色来自任务包，不得声称加载了预制 Agent Type。

只读任务包必须明确禁止文件修改、外部写入和状态变更。写任务必须声明互斥文件或模块所有权。
