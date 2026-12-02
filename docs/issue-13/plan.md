# Implementation Plan: Issue #13 删除 /guess 页底部冗余返回链接

## Overview
在 `app.py` 的 `GUESS_HTML` 内联模板中删除底部冗余返回链接 `<p class="back">`（「← 返回首页 Mood Tracker · 贪吃蛇」）及其 3 条关联内联 CSS 规则（`.back` / `.back a` / `.back a:hover`）。三页顶部导航（PR #11 交付的 site-nav）已覆盖全部跳转需求，底部链接为冗余导航。不动路由、session 游戏逻辑与 `.tip` 游戏说明。

## Architecture Decisions
- **纯删除、零新增代码**：仅移除 GUESS_HTML 中 1 行 HTML（`.back` 段落）与 3 行 CSS（`.back` 系选择器），不引入任何新选择器/标记，避免与既有样式体系产生新耦合。
- **CSS 与 HTML 同步移除**：`.back` 系 3 条规则只服务于被删段落，遗留即成死样式；HTML/CSS 一并删除保证零残留（页面不再出现 ".back" 字样）。
- **`.tip`（游戏说明）与 `.restart` 原样保留**：Issue 明确保留底部游戏说明文字；删除范围逐行核对，仅动 `.back` 相关 4 行。
- **顶部导航跳转兜底**：site-nav 三入口（心情记录 /、贪吃蛇 /game、猜数字 /guess）已在页首提供 Mood Tracker 跳转，删除底部链接不影响可达性。
- **测试 seam 取 HTTP 层**（`app.test_client()`，与既有 TestGuessGame 契约测试同模式）：断言 GET /guess 响应体不含 `class="back"`、`.back` 选择器与「返回首页」文案；同时断言 `.tip` 游戏说明与 site-nav 仍存在（防误删邻行）。

## Task List（垂直切片）

### Slice 1（红→绿）：底部返回链接删除契约
- 红：test_app.py 的 TestGuessGame 新增 test_guess_bottom_back_link_removed，对当前实现应失败
- 绿：GUESS_HTML 删除 `.back` 段落 + 3 条 `.back` CSS，测试转绿
- 提交：`test(#13)` → `feat(#13)`

### Slice 2：文档
- docs/issue-13 落盘 spec/plan/task
- 提交：`docs(#13)`

### Checkpoint: Complete
- pytest 全绿（含既有 17 用例回归）
- 自审查 5 轴 + pre-pr 增量检查通过 → 建 PR（base=main）→ A2A QA

## Risks and Mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| 误删相邻 .tip / .restart 行 | Med | 删除范围逐行核对（仅 .back 相关 4 行），测试断言 .tip 仍在 |
| .back CSS 残留成死样式 | Low | 测试断言响应不含 ".back" 字样 |
| 底部跳转能力损失 | Low | site-nav 顶部导航已在页首覆盖全部三页互链 |

## Open Questions
- 无
