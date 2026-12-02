# Implementation Plan: Issue #12 贪吃蛇手动开始游戏 + 删除底部冗余链接

## Overview
在 game.js 状态机新增 idle 待机初始态（复用既有 overlay 作为开局闸门），页面加载只布景不步进；index.html 删除 .back 底部链接并更新 tip 文案；game.css 清理 .back 死样式；test_app.py 新增契约用例（先红后绿）。app.py 路由零改动。

## Architecture Decisions
- **idle 态实现**：state 新增 "idle" 字面量；新增 prepareIdle() 布蛇/食物 + showOverlay（「开始游戏」）；reset() 语义保持 = 开局 running，既有开局/重开路径零改动
- **开局入口**：idle 态仅 空格/回车/restartBtn 触发 reset() 开局；方向键不触发开局（防误触）；over/won 后方向键重开行为保持现状
- **overlay 复用**：沿用 #4 交付的 hidden/display:flex 机制，不改样式钩子
- **rAF 循环**：维持仅 running 步进（idle 只 draw 不步进），节拍/计分/失焦追帧限制零改动
- **.back 清理**：game.css 的 .back 规则仅被 /game 页本次删除的 `<p class="back">` 引用（/guess 页的 .back 为其页内联样式，不受影响），随本 Issue 一并清理

## Task List

### Phase 1: 契约测试（RED）
- [ ] Task 1: test_app.py 新增 TestSnakeIdleGate（待机开局 + 链接删除契约，先红）

### Checkpoint: RED 确认
- [ ] 新用例失败、既有 17 用例仍绿

### Phase 2: 实现（GREEN）
- [ ] Task 2: game.js idle 待机态 + index.html 删链接改文案 + game.css 清死样式

### Checkpoint: GREEN 确认
- [ ] 19 用例（17 既有 + 2 新增）全绿

### Phase 3: 收尾
- [ ] Task 3: 文档落盘
- [ ] Task 4: 自审查、pre-pr 增量检查、建 PR、A2A QA

## Risks and Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| overlay hidden 与 display:flex 冲突复发（#4 曾踩） | Med | 复用既有 overlay 机制不改样式钩子；契约用例覆盖待机语义 |
| idle 态误吞按键导致开局 | Low | idle 仅空格/回车/按钮开局，方向键不触发 |
| .back 死样式残留 | Low | 确认无引用后清理，契约用例断言 css 无 .back |

## Open Questions
- 无
