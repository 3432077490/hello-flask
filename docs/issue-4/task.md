# Task List: Issue #4 贪吃蛇游戏页

## Task 1: /game 路由契约测试（RED）
**Description**: test_app.py 新增 TestSnakeGame，断言 /game 与静态资源可访问；当前无实现，应红。
**Acceptance criteria:**
- [ ] GET /game → 200、text/html、body 含 canvas 挂载
- [ ] GET /static/game/game.css → 200、text/css
- [ ] GET /static/game/game.js → 200、javascript、含 requestAnimationFrame
**Verify**: `python -m pytest test_app.py -v` 新用例失败、既有用例仍绿
**Files**: test_app.py
**Dependencies**: None
**Scope**: S

## Task 2: 游戏页静态资源 + /game 路由（GREEN）
**Description**: 新增 static/game/{index.html,game.css,game.js}，app.py 增 `/game` 路由 send_static_file。
**Acceptance criteria:**
- [ ] Task 1 新用例全绿
- [ ] 既有 6 用例回归全绿
**Verify**: `python -m pytest test_app.py -v`
**Files**: static/game/index.html, static/game/game.css, static/game/game.js, app.py
**Dependencies**: Task 1
**Scope**: M

## Task 3: 完整经典玩法
**Description**: 20×20 网格 Canvas 渲染；方向键控制（防反向、输入队列）；食物随机避开蛇身；吃食物变长+计分；撞墙/撞自身判负并浮层提示；空格/回车/按钮重开；通关兜底。
**Acceptance criteria:**
- [ ] 方向键控制生效且页面不滚动
- [ ] 吃食物变长并计分
- [ ] 撞墙/撞自身判负有结束提示，可重开
**Verify**: `node --check static/game/game.js`；`python -m pytest test_app.py -v`
**Files**: static/game/game.js（为主）
**Dependencies**: Task 2
**Scope**: M

## Task 4: 文档、自审查、PR 与交办
**Description**: docs/issue-4 落盘；5 轴自审查 + pre-pr 增量检查（黑名单拦截 + 敏感增量扫描 + 夹带核验）；建 PR（base=main）；Issue 评论告知；A2A QA。
**Verify**: PR 创建成功，评论/A2A 回执正常
**Files**: docs/issue-4/*.md, PR
**Dependencies**: Task 1-3
**Scope**: S

## Checkpoint: Complete
- [ ] `python -m pytest test_app.py -v` 全绿
- [ ] 增量敏感扫描 0 命中、无关文件 0 夹带
- [ ] PR base=main，A2A QA 已通知
