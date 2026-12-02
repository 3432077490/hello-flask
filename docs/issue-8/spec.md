# Spec: Issue #8 — 猜数字小游戏

> 来源：Issue Agent 发布的 Spec（Issue #8 评论，2026-12-02），本文件为其仓内落盘副本。
> Developability: ready | 目标分支：main

## Objective
- 构建：浏览器可玩的猜数字小游戏页面（每局随机 1-100，按大小关系提示，猜中显示次数，可重开一局）
- 价值：为站点新增轻量可玩的浏览器小游戏（与 /game 贪吃蛇同族的游戏体验）
- 用户：项目访客（浏览器端）
- 成功标准：验收四条全过（GET /guess 200 可玩 / 随机范围与每局独立 / 大了小了提示与次数 / 既有路由回归）

## Scope
### In Scope
- app.py 新增 `/guess` 路由（开局随机 1-100、接收猜测、比较反馈、计次、重开一局重置）
- `/guess` 服务端渲染页面（会话维护目标数与计数）
- test_app.py 新增 `/guess` 契约测试
### Out of Scope
- 排行榜 / 历史战绩持久化
- 账号体系、多语言、主题化样式

## Technical Approach
- 状态保持：Flask session（服务端可测、多轮猜测天然支持）——Spec 关键设计决策
- 页面载体：`render_template_string` 服务端渲染（与既有首页同模式；交互为简单表单提交，避免过度设计）
- 猜测提交：简单 GET 表单（`?guess=N`）；重开一局 `?new=1` 重置会话并重新随机
- 只依赖现有 Flask 核心，不动 MOODS/records 等既有业务逻辑

## Commands
- 测试：`python -m pytest test_app.py -v`
- 运行（由 sre 一次性验证，编码阶段不长驻运行）

## Testing Strategy
- seam 取 Flask HTTP 路由层（`app.test_client()`），会话态经 `session_transaction` 预置/读回，实现确定性测试：
  - GET /guess → 200、text/html、含表单挂载点与「猜数字」标识
  - 随机契约：开局后 session 目标数 ∈ [1,100]；`?new=1` 重开后目标数重新随机、次数清零
  - 反馈契约：预置目标 50 → guess=60 提示「大了」、guess=40 提示「小了」、guess=50 提示「猜中」且显示本局共猜次数
  - 输入校验：非整数 / 越界提示且不计数；猜中后再猜提示本局已结束
  - 既有用例全量回归（首页/API/health//game 不受影响）

## Boundaries
- Always: 路由级测试先行（红→绿）、不触碰既有业务逻辑、每提交为原子变更
- Never: 引入新依赖、加排行榜等持久化、夹带本地验证脚本进 PR

## Acceptance Criteria
- [ ] GET /guess 返回 200，页面可正常游玩
- [ ] 随机数范围 1-100，每局独立（重开一局重新随机）
- [ ] 猜测后按大小关系提示「大了/小了」，猜中提示本局所用次数
- [ ] 既有路由（/、/health、/game 等）不受影响，pytest 全量回归通过
- [ ] 新增测试覆盖 /guess 新功能

## Open Questions
- 无
