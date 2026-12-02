# Spec: Issue #10 — 统一三页面顶部导航栏

> 来源：Issue Agent 发布的 Spec（Issue #10 评论 7338642031，2026-12-02），本文件为其仓内落盘副本。
> Developability: ready | 目标分支：main

## Objective
- 要构建什么：为 /（心情追踪器首页）、/game（贪吃蛇）、/guess（猜数字）三个页面添加结构一致的顶部导航栏，打通页面互链
- 为什么：三页面互链缺失（首页无出站链接、/game 仅「← 返回首页」、/guess 仅页脚互链），导航体验断裂
- 用户：浏览器访问者
- 成功标准：任一页面可一键到达另外两个页面；当前页高亮；窄屏不溢出；不改动既有功能逻辑

## Scope
### In Scope
- 三页面各注入顶部导航栏：三入口「心情记录 /」「贪吃蛇 /game」「猜数字 /guess」
- 当前所在页高亮，其余入口可点击跳转
- 样式随页适配：浅色页浅色导航、深色页深色导航，结构位置一致
- 窄屏自适应（不溢出）
### Out of Scope
- 各页面既有功能逻辑（心情记录/贪吃蛇玩法/猜数字玩法）
- 新增路由、后端接口、数据模型
- 全站样式体系重构

## Technical Approach
- 在三个独立 HTML 视图顶部注入同一结构的导航栏标记，浅/深色样式分别随页适配
- 实现路径：
  1. app.py — PAGE_HTML（/ 浅色首页）：body 顶部插入 nav（三链接 + 当前页高亮 class），配色适配 #f0f2f5/#fff 既有风格
  2. app.py — GUESS_HTML（/guess 深色页）：同结构注入，配色适配 #0f1420/#1a2130 既有风格
  3. static/game/index.html + game.css：同结构注入，深色配色与 game.css 现有风格协调
  4. 窄屏：导航 flex + wrap/间距收缩，保证 ≤360px 视口不溢出
- 关键设计决策（Spec 原表）：
  | 决策 | 选择 | 理由 |
  |------|------|------|
  | 导航实现 | 各页内联独立实现 | 三页分属两种渲染机制（render_template_string ×2 + 静态文件），抽公共 partial 需改渲染管线，违背「不改动既有功能逻辑」边界 |
  | 当前页高亮 | 服务端模板变量为主，静态页用 JS 判定 | 与各页现有渲染模式一致，改动最小 |
  | 样式组织 | 每页独立 | 浅/深色各自适配，避免跨页耦合 |

## Affected Modules
| 模块 | 改动类型 | 说明 |
|------|---------|------|
| app.py / PAGE_HTML | 修改 | 首页注入浅色顶部导航 + 当前页高亮 |
| app.py / GUESS_HTML | 修改 | 猜数字页注入深色顶部导航 + 高亮 |
| static/game/index.html | 修改 | 贪吃蛇页注入顶部导航结构 |
| static/game/game.css | 修改 | 新增深色导航样式 |

## Commands
- 测试：`python -m pytest test_app.py -v`

## Testing Strategy
- seam 取 Flask HTTP 路由层（`app.test_client()`），与既有三组契约测试同模式：
  - 三页均含同结构导航（site-nav + 三链接 href=/、/game、/guess + 链接文案）
  - 当前页高亮：/、/guess 服务端渲染出 nav-active 绑定对应 href；/game 静态页含 JS 高亮脚本（location.pathname 判定，加 nav-active）
  - 窄屏契约：三页导航样式均含 flex-wrap:wrap（页面内联样式 / game.css 响应 200）
  - 既有 13 用例全量回归

## Acceptance Criteria
- [ ] 三页面顶部均出现含三入口的一致结构导航栏
- [ ] 当前页导航项高亮，其余入口可点击到达对应页面
- [ ] 窄屏（≤360px）下导航不溢出、可正常操作
- [ ] 各页既有功能行为不变（心情提交、贪吃蛇、猜数字）
- [ ] 所有现有测试通过（python -m pytest test_app.py）
- [ ] 新增测试覆盖三页面导航存在性与互链

## Risks & Mitigations
| Risk | Impact | Mitigation |
|------|--------|-----------|
| 导航样式与各页风格冲突 | Low | 配色取各页现有色板，浅/深分别适配 |
| 窄屏溢出 | Low | flex + wrap 收缩，360px 视口验证 |
| 误改既有逻辑 | Med | 仅动模板 HTML/CSS，不动路由与游戏 JS；全量回归 |

## Open Questions
- 无
