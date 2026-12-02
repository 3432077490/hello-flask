# Implementation Plan: Issue #10 统一三页面顶部导航栏

## Overview
在 hello-flask 的三个独立页面视图（`app.py` PAGE_HTML / GUESS_HTML 两个内联模板 + `static/game/index.html` 静态页）顶部注入同一结构的导航栏 `<nav class="site-nav">`（三链接：心情记录 /、贪吃蛇 /game、猜数字 /guess），当前页高亮 `nav-active`，浅/深色样式各自取页内现有色板，窄屏 flex + wrap 收缩。不动任何路由、后端逻辑与游戏 JS。

## Architecture Decisions
- **导航标记结构三页完全一致**：`<nav class="site-nav">` 内三枚 `class="nav-link"` 链接，当前页链接追加 `nav-active`（+ `aria-current="page"` 无障碍标注）。结构一致 = 同 DOM 结构、同 class 命名、同链接顺序；差异仅在配色。
- **注入位置 = 各页主列容器第一个子元素**：/ 页 `.container`、/guess 页 `.guess-container`、/game 页 `.game-container` 顶部。三页 body 布局各异（/guess 的 body 为水平 flex 居中，nav 若作 body 直接子元素会破坏既有布局），放容器首子元素对三页统一且零布局侵入。
- **高亮判定按页机制**（Spec 决策「服务端为主，静态页 JS 判定」的具体落法）：
  - / 与 /guess：模板为该路由独占渲染，`nav-active` 由模板直接标注（服务端渲染即定，值恒定，无需再引模板变量——与服务端变量语义等价的最小实现）。
  - /game：静态文件无渲染管线，页内导航后置小段内联 JS 按 `location.pathname` 比对 href 加 `nav-active`；不触碰 game.js（游戏逻辑零改动）。
- **配色取各页既有色板**：/（浅色）导航卡 #fff + 主色 #3168e0 填充高亮，hover #e8eaf6；/guess 与 /game（深色）导航卡 #1a2130、高亮 #58d68d 填充（与两页 CTA 按钮同主色）、hover 深底反白。深色两页样式数值一致，仅分别内联于 GUESS_HTML 与 game.css（样式不跨页耦合，各自独立可演化）。
- **窄屏不溢出**：`.site-nav{display:flex;flex-wrap:wrap}` + `.nav-link{flex:1;min-width:0;text-align:center}`，≤360px 视口三链接等分一行，极端窄时 wrap 换行不溢出。
- **测试 seam 取 HTTP 层**（`app.test_client()`，与既有三组契约测试同模式）：导航存在性/互链/高亮绑定用页面响应断言（正则绑定 `nav-active` 与对应 href）；窄屏契约断言三页样式均含 `flex-wrap:wrap`（/ 与 /guess 内联样式在响应体内，/game 走 `/static/game/game.css` 响应）；/game 的 JS 高亮断言脚本关键字（`location.pathname`、`nav-active`）。

## Task List（垂直切片）

### Slice 1（红→绿）：三页导航契约
- 红：test_app.py 新增 TestSiteNavigation（三页导航存在+互链、当前页高亮绑定、窄屏 wrap 契约），先失败
- 绿：三视图注入 nav + 三处样式 + /game 内联高亮 JS，测试转绿
- 提交：`test(#10)` → `feat(#10)`

### Slice 2：文档
- docs/issue-10 落盘 spec/plan/task
- 提交：`docs(#10)`

### Checkpoint: Complete
- pytest 全绿（含既有 13 用例回归）
- 自审查 5 轴 + pre-pr 增量检查通过 → 建 PR（base=main）→ A2A QA

## Risks and Mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| /guess body 为水平 flex，nav 放错层级破坏居中布局 | Med | nav 放 .guess-container 首子元素，不动 body 布局 |
| JS 高亮在无 JS 环境失效 | Low | 链接照常可点（导航可用性不依赖 JS）；HTTP 契约断言脚本存在 |
| 全局 `*{margin:0}` 等既有选择器与新样式叠加 | Low | 新样式仅用新 class（site-nav/nav-link/nav-active），零选择器冲突 |
| 360px 视口验证依赖浏览器 | Low | wrap 契约入测试断言；视觉验证交 sre/人工复核 |

## Open Questions
- 无
