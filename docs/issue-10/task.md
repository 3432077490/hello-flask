# Task List: Issue #10 统一三页面顶部导航栏

## Task 1: 三页导航契约测试（RED）
**Description**: test_app.py 新增 TestSiteNavigation：三页导航存在（site-nav + 三链接 href/文案）、当前页高亮绑定（/、/guess 服务端渲染 nav-active↔href；/game JS 高亮脚本存在）、窄屏 wrap 契约（三页均含 flex-wrap:wrap）；当前无实现，应红。
**Acceptance criteria:**
- [ ] GET /、/game、/guess → 200 且各含 site-nav 与三枚链接（href=/、/game、/guess 与 心情记录/贪吃蛇/猜数字）
- [ ] / 响应：nav-active 绑定 href="/"；/guess 响应：nav-active 绑定 href="/guess"
- [ ] /game 响应：含 location.pathname 高亮脚本；/static/game/game.css 含 .site-nav flex-wrap:wrap
- [ ] / 与 /guess 页内联样式均含 flex-wrap:wrap
**Verify**: `python -m pytest test_app.py -v` 新用例失败、既有用例仍绿
**Files**: test_app.py
**Dependencies**: None
**Scope**: M

## Task 2: 三视图导航实现（GREEN）
**Description**: PAGE_HTML（浅色）、GUESS_HTML（深色）注入 nav + 内联样式，静态页 index.html 注入 nav + 内联高亮 JS，game.css 新增深色导航样式；均置于各页主列容器首子元素。
**Acceptance criteria:**
- [ ] Task 1 新用例全绿
- [ ] 既有 13 用例回归全绿
**Verify**: `python -m pytest test_app.py -v`
**Files**: app.py、static/game/index.html、static/game/game.css
**Dependencies**: Task 1
**Scope**: M

## Task 3: 文档落盘
**Description**: docs/issue-10/{spec,plan,task}.md 提交入库。
**Verify**: git status 干净、仅白名单文件
**Files**: docs/issue-10/*.md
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
