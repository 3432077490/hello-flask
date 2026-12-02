# Task List: Issue #8 猜数字小游戏页

## Task 1: /guess 路由契约测试（RED）
**Description**: test_app.py 新增 TestGuessGame，覆盖页面可达、随机范围、反馈逻辑、重开重置、非法输入不计数；当前无实现，应红。
**Acceptance criteria:**
- [ ] GET /guess → 200、text/html、含表单与「猜数字」标识
- [ ] 开局后 session 目标数 ∈ [1,100]；?new=1 重开后目标重随机、次数清零
- [ ] 预置目标 50：guess=60 →「大了」、guess=40 →「小了」、guess=50 →「猜中」且显示共猜次数
- [ ] 非法/越界输入有提示且不计数；猜中后再猜提示本局已结束
**Verify**: `python -m pytest test_app.py -v` 新用例失败、既有用例仍绿
**Files**: test_app.py
**Dependencies**: None
**Scope**: S

## Task 2: /guess 路由与页面实现（GREEN）
**Description**: app.py 增 `/guess` 路由（会话开局/猜测/重开）+ GUESS_HTML 服务端渲染模板 + secret_key。
**Acceptance criteria:**
- [ ] Task 1 新用例全绿
- [ ] 既有 8 用例回归全绿
**Verify**: `python -m pytest test_app.py -v`
**Files**: app.py
**Dependencies**: Task 1
**Scope**: M

## Task 3: 文档落盘
**Description**: docs/issue-8/{spec,plan,task}.md 提交入库。
**Verify**: git status 干净、仅白名单文件
**Files**: docs/issue-8/*.md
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
