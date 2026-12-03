# Spec: Issue #13 — 删除 /guess 页底部冗余返回链接

> 来源：Issue Agent 发布的 Spec（Issue #13 评论 7339972053，2026-12-02），本文件为其仓内落盘副本。
> Developability: ready | 基线：main @ ba01cfda4a67

## Objective
- 要做什么：删除 /guess 页底部冗余的「← 返回首页 Mood Tracker · 贪吃蛇」返回链接（`<p class="back">`）及其 3 条关联 CSS 样式
- 为什么：#10 / PR #11 已统一三页顶部导航栏（site-nav 覆盖全部跳转需求），底部链接成为冗余导航（同构清理见 #12 的 /game 页）
- 用户：浏览器访问者
- 成功标准：/guess 页底部不再出现该链接；游戏功能不受影响；`.tip` 游戏说明保留

## Scope
### In Scope
- app.py `GUESS_HTML` 删除底部返回链接 `<p class="back"><a href="/">← 返回首页 Mood Tracker</a> · <a href="/game">贪吃蛇</a></p>`
- 同步删除其 3 条关联样式规则（`.back` / `.back a` / `.back a:hover`，GUESS_HTML 内联 CSS）
- test_app.py 新增回归测试：GET /guess 响应不含 class="back" 返回链接
### Out of Scope
- 顶部导航栏 site-nav（PR #11 已交付，保持不动）
- 游戏逻辑（session、目标数、猜测计数）
- `.tip` 底部游戏说明文字与样式
- /game 贪吃蛇页的同构清理（#12 处理）

## Technical Approach
- 纯删除：去掉 HTML 中 `.back` 段落 + 3 条 `.back` CSS 规则，不加新代码
- 测试先行：先写能对当前行为变红的失败测试（GET /guess 不含 `.back`），再删除实现使其转绿

## Affected Modules
| 模块 | 改动类型 | 说明 |
|------|---------|------|
| app.py（GUESS_HTML） | 删除 | 移除 `.back` 链接段落 + 3 条 `.back` CSS |
| test_app.py | 新增 | TestGuessGame 增加删除契约回归测试 |

## Commands
- 测试：`python -m pytest test_app.py -v`

## Testing Strategy
- seam 取 Flask HTTP 路由层（`app.test_client()`，与既有 TestGuessGame 契约测试同模式）：
  - GET /guess 响应不含 `class="back"`、`.back` CSS 选择器与「返回首页」文案
  - `.tip` 游戏说明与 `site-nav` 顶部导航仍在（跳转需求由导航覆盖）
  - 既有用例全量回归

## Acceptance Criteria
- [ ] /guess 页底部不再出现 `<p class="back">` 返回链接（指向 Mood Tracker 等）
- [ ] 游戏功能（猜数字/重开一局/反馈）不受影响
- [ ] `.tip` 游戏说明文字保留
- [ ] TestGuessGame 新增回归测试用例并通过
- [ ] 全部既有测试通过
- [ ] 不改动游戏逻辑

## Risks & Mitigations
| Risk | Impact | Mitigation |
|------|--------|-----------|
| 误删相邻的 .tip / .restart | Med | 删除范围逐行核对，仅 .back 相关 3 行 CSS + 1 行 HTML |
| 页脚视觉留白变化 | Low | 纯删除，布局自然收缩，无样式残留 |

## Open Questions
- 无
