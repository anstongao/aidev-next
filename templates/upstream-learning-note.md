# 上游更新学习与采纳笔记（`mattpocock/skills`）

- **日期**: YYYY-MM-DD
- **基线变更**: `<old_sha>` -> `<candidate_sha>`（版本: `<version>`）
- **状态**: `candidate_pending_approval | approved_and_locked | rejected`

## 1. 事实变更摘要（Source Facts）
- **新增路径**: `<list>`
- **移除路径**: `<list>`
- **变更路径**: `<list>`
- **调用权 / 实验状态变化**: `<user/model or experimental flags changed>`

## 2. 核心方法论解析（为什么这个改动有效）
- **原始路径与提交**: `<path> @ <sha>`
- **解决什么工程痛点**: <具体说明>
- **底层原理**: <为什么这条工程原则起作用>
- **实际项目示例**: <通用或具体研发场景示例>
- **适用边界与约束**: <什么时候不该用>

## 3. 兼容性审查与控制层影响（Inference & Decision）
- **受影响的 `overlays/` 或 `.agents/` 文件**: `<none / exact list>`
- **是否需要修改控制规则**: `不需要 | 需要（附精确补丁）`
- **新实验技能审查（`in-progress`）**: `<保持隔离 / 申请试用>`
- **验证状态**: 结构校验 `EXECUTED / NOT EXECUTED`；语义审查 `EXECUTED / NOT EXECUTED`

## 4. 采纳决策与后续行动
- **采纳结论**: `待用户审批 | 已批准更新 upstream-lock.json`
- **自测题（可选）**: <1 道帮助内化该工程原则的迁移思考题>
