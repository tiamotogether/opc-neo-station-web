# OPC · Neo Station — 京彩 Day Console（独立前端演示版）

GAEA-618 v3 设计的独立实现：浅色优先、色系对齐「京彩大创」主视觉、全中文界面。
纯静态（HTML/CSS/原生 JS），无框架、无构建依赖，可部署于任意静态托管。

## 页面

- `index.html` 仪表盘（纵览数据：态势卡 / 吞吐柱状图 / 状态分布环图 / 智能体运行量 / 动态 / 项目进度）
- `issues.html` Issues 看板 · `issue-detail.html` Issue 详情（GAEA-618）
- `agents.html` 智能体舰队 · `login.html` 登录页（设计稿预览，现网登录页按要求保留不替换）
- `inbox / my-issues / projects / autopilots / squads / usage / settings` 空态占位（功能逻辑保留，演示站聚焦视觉走查）

侧栏按现网 `app-sidebar.tsx` 真实导航恢复；仅有的两处删改（按需求）：运行时 / Skills 页面移出导航（逻辑保留），配置分区取消、设置移至侧栏底部。

## 开发与测试

```bash
python3 -m http.server 8642      # 本地预览
npm install && npm test          # 浏览器冒烟测试（puppeteer-core + 本机 Chrome）
```

测试覆盖：12 个页面加载无控制台报错、侧栏导航完整性与链接可达性、关键内容渲染、点击路径（仪表盘 → Issues → 详情）。

设计令牌见 `assets/theme.css`（京彩蓝 #1E5EDB / 天青 #35A2E8 / 彩带橙 #FDBA2D→#F0582A，仅用于智能体活动信号）。
