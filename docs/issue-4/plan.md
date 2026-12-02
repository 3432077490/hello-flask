# Implementation Plan: Issue #4 贪吃蛇游戏页

## Overview
在 hello-flask（Flask 单文件应用，现有首页为 render_template_string 内联页，无 static/ 目录）中新增 `/game` 贪吃蛇游戏页：纯前端 Canvas + 原生 JS 实现，Flask 侧仅新增一个路由与静态资源目录。

## Architecture Decisions
- **游戏资源放 `static/game/`（index.html + game.css + game.js）**：Spec 指定静态资源承载；Flask 默认 static 目录自动托管 CSS/JS，无需新增配置。
- **`/game` 路由用 `app.send_static_file("game/index.html")` 直接返回静态页（200，非 302 跳转）**：满足「/game 可正常游玩」验收；不动既有首页 `render_template_string` 风格。
- **游戏循环 rAF + 固定节拍 accumulator（TICK_MS=150）**：Spec 关键设计决策；渲染与逻辑解耦，速度可控。
- **方向输入队列（≤2）+ 180° 反向拦截**：经典规则防自杀误操作与同 tick 多键击穿。
- **无持久化**：得分仅内存展示，Out of Scope 明确排除存档/排行榜。

## Task List（垂直切片）

### Slice 1（红→绿）：/game 路由 + 静态资源可访问
- 红：test_app.py 新增 TestSnakeGame（/game 200 + canvas 挂载、CSS/JS 200 + MIME），先失败
- 绿：static/game/{index.html,game.css,game.js} + app.py `/game` 路由，测试转绿
- 提交：`test(#4)` → `feat(#4)`

### Slice 2：完整玩法实现（同 slice 1 的静态资源内）
- 网格渲染、方向键（preventDefault 防滚动）、食物随机（避开蛇身）、吃食物变长计分、撞墙/撞自身判负 + 结束提示 + 空格/回车/按钮重开、填满棋盘通关兜底
- node --check 语法校验 + 既有用例回归
- 提交：`feat(#4)` 玩法完善

### Checkpoint: Complete
- pytest 全绿（含既有 6 用例回归）
- 自审查 5 轴 + pre-pr 增量检查通过 → 建 PR（base=main）→ A2A QA

## Risks and Mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| 方向键滚动页面 | Low | 游戏进行中对方向键/空格 preventDefault |
| 本地 flask 3.1.3 ≠ requirements 3.0.3 | Low | 仅用 send_static_file 等稳定 API，行为一致 |
| JS 玩法无自动化测试设施 | Med | 路由级测试 + node --check + QA 审查 + sre 一次性运行验证 |

## Open Questions
- 无
