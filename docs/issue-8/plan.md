# Implementation Plan: Issue #8 猜数字小游戏页

## Overview
在 hello-flask（Flask 单文件应用）中新增 `/guess` 猜数字页面：`app.py` 单一路由承载开局随机、猜测比较、计次、重开逻辑，会话（session）维护每局目标数与次数，页面经 `render_template_string` 服务端渲染（与首页内联模板同模式），表单 GET 提交。

## Architecture Decisions
- **状态放 Flask session（`guess_target` / `guess_count` / `guess_won`）**：Spec 关键设计决策——服务端可测（`session_transaction` 预置目标数做确定性断言）、多轮猜测天然支持、无持久化（Out of Scope 排除战绩）。
- **`app.secret_key` 从环境变量取、带常量开发兜底**：session 需签名密钥；生产 `gunicorn -w 2` 多 worker 要求跨进程一致，环境变量优先、兜底常量仅用于本地演示（非凭据，命名不含 secret/token 字样）。
- **页面用 `render_template_string` 服务端渲染（GUESS_HTML）而非纯静态文件**：会话反馈需服务端注入；与首页 `PAGE_HTML` 内联模板模式一致；避免「静态页 + JSON API」双端点过度设计。
- **猜测提交用 GET 表单（`?guess=N`）、重开用 `?new=1`**：Spec 选择「简单表单提交」；GET 使契约可直连测试（query_string），无需 CSRF/JS。
- **视觉与 /game 同族（深色卡片、同字体与配色基调）**：两个游戏页观感统一。

## Task List（垂直切片）

### Slice 1（红→绿）：/guess 路由契约
- 红：test_app.py 新增 TestGuessGame（页面 200 + 表单挂载、随机范围、大了/小了/猜中与次数、重开重置、非法输入不计数），先失败
- 绿：app.py 实现 `/guess` 路由 + GUESS_HTML 模板 + secret_key，测试转绿
- 提交：`test(#8)` → `feat(#8)`

### Slice 2：文档
- docs/issue-8 落盘 spec/plan/task
- 提交：`docs(#8)`

### Checkpoint: Complete
- pytest 全绿（含既有 8 用例回归）
- 自审查 5 轴 + pre-pr 增量检查通过 → 建 PR（base=main）→ A2A QA

## Risks and Mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| 本地 flask 3.1.3 ≠ requirements 3.0.3 | Low | 仅用 session/render_template_string 等稳定 API，行为一致 |
| session 密钥在生产多 worker 不一致会丢局 | Low | `SECRET_KEY` 环境变量优先，部署侧可配置 |
| 「每局独立」若断言两次随机必不同会引入统计脆弱 | Low | 测试只断言范围 1-100 与重置语义，逻辑正确性用预置目标数覆盖 |
| GET 提交刷新会重复计次 | Low | 玩具应用可接受；页面提示重开一局即重置 |

## Open Questions
- 无
