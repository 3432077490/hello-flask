# Task List: Issue #13 删除 /guess 页底部冗余返回链接

## Task 1: 底部返回链接删除契约测试（RED）
**Description**: test_app.py 的 TestGuessGame 新增 test_guess_bottom_back_link_removed：GET /guess 响应不含 class="back"、".back" 选择器与「返回首页」文案，且 .tip 游戏说明与 site-nav 仍在；当前实现含该链接，应红。
**Acceptance criteria:**
- [ ] GET /guess → 200 且响应体不含 `class="back"` 与 `.back`
- [ ] 响应体不含「返回首页」文案
- [ ] `class="tip"` 与「重开一局会重新随机目标数」仍在（防误删）
- [ ] `class="site-nav"` 仍在（跳转由顶部导航覆盖）
**Verify**: `python -m pytest test_app.py -v` 新用例失败、既有用例仍绿
**Files**: test_app.py
**Dependencies**: None
**Scope**: S

## Task 2: GUESS_HTML 删除实现（GREEN）
**Description**: app.py GUESS_HTML 删除 `<p class="back">` 段落与 3 条 `.back` CSS 规则（.back / .back a / .back a:hover）。
**Acceptance criteria:**
- [ ] Task 1 新用例全绿
- [ ] 既有 17 用例回归全绿
**Verify**: `python -m pytest test_app.py -v`
**Files**: app.py
**Dependencies**: Task 1
**Scope**: S

## Task 3: 文档落盘
**Description**: docs/issue-13/{spec,plan,task}.md 提交入库。
**Verify**: git status 干净、仅白名单文件
**Files**: docs/issue-13/*.md
**Dependencies**: Task 1-2
**Scope**: S

## Task 4: 自审查、PR 与交办
**Description**: 5 轴自审查 + pre-pr 增量检查（黑名单拦截 + 敏感增量扫描）；建 PR（base=main）；Issue 评论告知；A2A QA。
**Verify**: PR 创建成功，评论/A2A 回执正常
**Files**: PR
**Dependencies**: Task 1-3
**Scope**: S

## Checkpoint: Complete
- [ ] `python -m pytest test_app.py -v` 全绿
- [ ] 增量敏感扫描 0 命中、无关文件 0 夹带
- [ ] PR base=main，A2A QA 已通知
