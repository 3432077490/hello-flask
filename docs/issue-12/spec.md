# Spec: Issue #12 — 贪吃蛇：改为手动开始游戏 + 删除底部冗余链接

> 来源：Issue Agent 发布的 Spec（Issue #12 评论 7339911483，2026-12-02），本文件为其仓内落盘副本。
> Developability: ready | 目标分支：main（ba01cfda）

## Objective
- 要构建什么：/game 贪吃蛇页进入后不再自动开局，先待机并显示「开始游戏」，点击（或空格/回车）后才启动；同时删除页面底部「← 返回首页 Mood Tracker」冗余链接
- 为什么：当前页面加载即自动开局，误触进入就已在跑；底部旧链接与顶部导航（PR #11 已合入）功能重复
- 用户是谁：浏览器访问者
- 成功标准：进入 /game 为待机态画面静止（蛇/食物可见、不步进），点「开始游戏」才开局；底部无返回链接；一局结束可再开；计分/节拍零改动

## Scope
### In Scope
- game.js 新增「idle 待机态」初始状态：加载即绘制静止画面 + 覆盖层显示「开始游戏」按钮，点击（或空格/回车）后开局
- 游戏结束/通关后的重开逻辑保持现状（空格 / 回车 / 按钮，含方向键重开行为不变）
- index.html：删除 `<p class="back">← 返回首页 Mood Tracker</p>`；tip 文案改为待机开局语义
- game.css：同步清理 `.back` 死样式（确认无引用后）

### Out of Scope
- 计分、节拍（150ms）、方向键判定、失焦追帧限制等既有玩法逻辑
- app.py 路由与后端接口
- 顶部导航（PR #11 已交付，不动）
- 其它页面（/ 与 /guess，含 /guess 页脚链接）

## Technical Approach
### 方案概述
在 game.js 状态机新增 idle 初始态，复用既有 overlay（#4 交付，hidden/display:flex 语义经 3ac6484 修复验证）作为开局闸门；HTML 删除冗余链接节点。

### 实现路径
1. static/game/game.js — state 增加 "idle"；初始化不再直接 reset()（reset 语义 = 开局 running），改为 prepareIdle()：布蛇/食物绘制静止画面并 showOverlay（「开始游戏」按钮）；idle 态下 restartBtn 点击与 空格/回车 触发 reset() 进入 running；rAF 循环维持仅 running 步进（idle 只 draw 不步进）
2. static/game/index.html — 删除 `<p class="back">`；tip 文案更新为待机开局说明
3. static/game/game.css — 清理 .back 规则（确认无引用后）
4. test_app.py — 新增契约用例（先红后绿）：game.js 含 idle 待机态与「开始游戏」入口；index.html 不含「返回首页」/.back 链接

### 关键设计决策
| 决策 | 选项 | 选择 | 理由 |
|------|------|------|------|
| 开局闸门实现 | 复用 overlay / 新增开始遮罩 | 复用 overlay | #4 已交付且 hidden/display:flex 已修复，改动最小 |
| idle 态开局触发 | 按钮+空格/回车 / 也含方向键 | 按钮+空格/回车 | 验收要求「点开始游戏才开始」，方向键开局违背待机防误触初衷 |
| 重开语义 | 维持现状 / 收敛 | 维持现状 | 需求明确「重开逻辑保持现有」 |

## Affected Modules
| 模块 | 改动类型 | 说明 |
|------|---------|------|
| static/game/game.js | 修改 | 新增 idle 状态与开局入口，重开逻辑不动 |
| static/game/index.html | 修改 | 删底部冗余链接 + tip 文案 |
| static/game/game.css | 微调 | 清理 .back 死样式 |
| test_app.py | 修改 | 新增契约用例（既有 17 用例回归须全绿） |
| app.py | 不改动 | /game 路由已就绪 |

依赖关系：纯静态资源 + 契约测试，无跨模块调用变更。

## Commands
- 测试：`python -m pytest test_app.py -v`

## Testing Strategy
- seam 取 Flask HTTP 路由层（`app.test_client()`），与既有三组契约测试同模式：
  - 待机开局契约：/game 页含「开始游戏」待机文案；game.js 含 "idle" 状态、prepareIdle 待机布景与「开始游戏」开局入口
  - 链接删除契约：/game 页不含「返回首页」与 class="back"；game.css 不含 .back 规则
  - 既有 17 用例全量回归

## Acceptance Criteria
- [ ] 打开 /game：待机态画面静止（蛇/食物可见、不步进），显示「开始游戏」
- [ ] 点「开始游戏」（或空格/回车）后开局，节拍/计分与现状一致
- [ ] 一局结束（over/won）后可再次开始（空格/回车/按钮，行为与现状一致）
- [ ] 页面底部不再出现「← 返回首页 Mood Tracker」链接
- [ ] 所有现有测试通过（python -m pytest test_app.py，17/17）
- [ ] 新增契约用例覆盖：待机开局语义 + 底部链接删除

## Risks & Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| overlay hidden 与 display:flex 冲突复发（#4 曾踩） | Med | 复用既有 overlay 机制不改样式钩子；契约用例覆盖待机可见性 |
| idle 态误吞按键导致开局 | Low | idle 仅空格/回车/按钮开局，方向键不触发 |
| .back 死样式残留 | Low | 确认无引用后随本 Issue 清理 |

## Open Questions
- 无
