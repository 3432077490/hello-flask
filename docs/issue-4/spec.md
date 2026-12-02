# Spec: Issue #4 — 贪吃蛇

> 来源：Issue Agent 发布的 Spec（Issue #4 评论，2026-12-02），本文件为其仓内落盘副本。
> Developability: ready | 目标分支：main

## Objective
- 构建：浏览器可玩的经典贪吃蛇小游戏页面，接入 hello-flask 项目
- 价值：为项目访客提供即开即玩的功能页
- 用户：项目访客（浏览器端）
- 成功标准：验收四条全过（可玩/变长计分/判负可重开/不影响既有功能）

## Scope
### In Scope
- 游戏页（HTML/CSS/JS 静态资源）与 /game 路由
- 经典玩法：方向键控制、吃食物变长计分、撞墙/撞自身判负、可重新开始
### Out of Scope
- 排行榜、持久化存档、音效、移动端触控（可后续迭代）

## Technical Approach
- 纯前端单页实现（HTML5 Canvas + 原生 JS），rAF + 固定节拍（accumulator）游戏循环
- Flask 仅新增路由与静态资源，不动既有业务逻辑

## Commands
- 测试：`python -m pytest test_app.py -v`
- JS 语法校验（本地一次性）：`node --check static/game/game.js`
- 运行（由 sre 一次性验证，编码阶段不长驻运行）

## Testing Strategy
- seam 取 Flask HTTP 路由层（`app.test_client()`），与既有 test_app.py 同构：
  - /game 返回 200 text/html 且含 canvas 挂载点
  - /static/game.css、/static/game/game.js 静态资源可访问（200 + 正确 MIME）
  - 既有用例全量回归（首页/API/health 不受影响）
- JS 玩法逻辑（碰撞/计分/重开）无仓内 JS 测试设施，由 QA 代码审查 + sre 一次性运行验证覆盖

## Boundaries
- Always: 路由级测试先行（红→绿）、不触碰 MOODS/records 等既有业务逻辑
- Never: 引入新依赖、加入 localStorage 等持久化、夹带本地验证脚本进 PR

## Acceptance Criteria
- [ ] /game 页面可正常游玩（方向键控制生效）
- [ ] 吃食物蛇变长并计分
- [ ] 撞墙/撞自身判负并有结束提示，可重新开始
- [ ] 原有功能（首页/既有路由）不受影响
- [ ] 运行验证由 sre 以一次性验证模式执行，编码阶段不长驻运行

## Open Questions
- 无
