# Task List: Issue #12 贪吃蛇手动开始游戏 + 删除底部冗余链接

## Task 1: 待机开局与链接删除契约测试（RED）
**Description**: test_app.py 新增 TestSnakeIdleGate：① 待机开局契约——/game 响应含「开始游戏」待机文案，game.js 含 "idle" 状态、prepareIdle 待机布景与「开始游戏」开局入口；② 链接删除契约——/game 响应不含「返回首页」与 class="back"，game.css 不含 .back 规则。当前无实现，应红。
**Acceptance criteria:**
- [ ] GET /static/game/game.js → 含 "idle"、prepareIdle、「开始游戏」
- [ ] GET /game → 含「开始游戏」待机文案；不含「返回首页」/ class="back"
- [ ] GET /static/game/game.css → 不含 .back 规则
**Verify**: `python -m pytest test_app.py -v` 新用例失败、既有 17 用例仍绿
**Files**: test_app.py
**Dependencies**: None
**Scope**: S

## Task 2: idle 待机态实现 + 冗余链接删除（GREEN）
**Description**: game.js 新增 prepareIdle()（布蛇/食物/showOverlay「开始游戏」），初始化改调 prepareIdle()；keydown 在 idle 态方向键不开局、空格/回车与按钮开局，over/won 重开行为不变。index.html 删 `<p class="back">`、tip 改待机开局文案；game.css 删 .back 死样式。
**Acceptance criteria:**
- [ ] Task 1 新用例全绿
- [ ] 既有 17 用例回归全绿
**Verify**: `python -m pytest test_app.py -v`
**Files**: static/game/game.js、static/game/index.html、static/game/game.css
**Dependencies**: Task 1
**Scope**: S

## Task 3: 文档落盘
**Description**: docs/issue-12/{spec,plan,task}.md 提交入库。
**Verify**: git status 干净、仅白名单文件
**Files**: docs/issue-12/*.md
**Dependencies**: Task 1-2
**Scope**: S

## Task 4: 自审查、PR 与交办
**Description**: 5 轴自审查 + pre-pr 增量检查（黑名单拦截 + 敏感增量扫描）；建 PR（base=main）；Issue 评论告知；A2A QA。
**Verify**: PR 创建成功，评论/A2A 回执正常
**Files**: PR
**Dependencies**: Task 1-3
**Scope**: S

## Checkpoint: Complete
- [ ] `python -m pytest test_app.py -v` 全绿（17 既有 + 2 新增）
- [ ] 增量敏感扫描 0 命中、无关文件 0 夹带
- [ ] PR base=main，A2A QA 已通知
