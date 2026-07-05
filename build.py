#!/usr/bin/env python3
"""Assemble the standalone OPC · 京彩 Day Console web app from the
opc-design/ mockup sources: link-based sidebar, per-page active state,
placeholder pages for routes without dedicated designs, shared JS."""
import re, os, shutil, pathlib

SRC = pathlib.Path(__file__).resolve().parent.parent / "opc-design"
OUT = pathlib.Path(__file__).resolve().parent

ICONS = {
    "dash":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="8" height="8" rx="1.5"/><rect x="13" y="3" width="8" height="5" rx="1.5"/><rect x="13" y="10" width="8" height="11" rx="1.5"/><rect x="3" y="13" width="8" height="8" rx="1.5"/></svg>',
    "inbox":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 13l3-8h12l3 8v6H3z"/><path d="M3 13h5l1.5 3h5L16 13h5"/></svg>',
    "mine":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="10" r="3"/><path d="M6.5 19c1-3 3-4.2 5.5-4.2s4.5 1.2 5.5 4.2"/></svg>',
    "issues": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="18" rx="1.5"/><rect x="14" y="3" width="7" height="11" rx="1.5"/></svg>',
    "proj":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2l9 5.5v9L12 22l-9-5.5v-9L12 2z"/></svg>',
    "auto":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2L4 14h6l-1 8 9-12h-6l1-8z" stroke-linejoin="round"/></svg>',
    "agent":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="5" y="7" width="14" height="12" rx="3"/><path d="M12 7V3M8 12h.01M16 12h.01M9 16h6"/></svg>',
    "squad":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="9" cy="8" r="3.2"/><circle cx="17" cy="10" r="2.4"/><path d="M3.5 19c.8-3 3-4.5 5.5-4.5s4.7 1.5 5.5 4.5M15.5 19c.4-1.8 1.6-3 3.5-3"/></svg>',
    "usage":  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 20V10M10 20V4M16 20v-8M22 20H2" stroke-linecap="round"/></svg>',
    "gear":   '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19 12a7 7 0 00-.1-1.2l2-1.5-2-3.4-2.3 1a7 7 0 00-2-1.2L14.2 3h-4l-.4 2.5a7 7 0 00-2 1.2l-2.3-1-2 3.4 2 1.5A7 7 0 005.4 12c0 .4 0 .8.1 1.2l-2 1.5 2 3.4 2.3-1a7 7 0 002 1.2l.4 2.5h4l.4-2.5a7 7 0 002-1.2l2.3 1 2-3.4-2-1.5c.06-.4.1-.8.1-1.2z"/></svg>',
}

# key, icon, label, count, href
NAV = [
    ("dash",   "仪表盘",     "",    "index.html"),
    ("inbox",  "收件箱",     "3",   "inbox.html"),
    ("mine",   "我的 issue", "",    "my-issues.html"),
    (None,     "工作区",     "",    None),
    ("issues", "Issues",     "128", "issues.html"),
    ("proj",   "项目",       "6",   "projects.html"),
    ("auto",   "自动化",     "4",   "autopilots.html"),
    ("agent",  "智能体",     "9",   "agents.html"),
    ("squad",  "小队",       "3",   "squads.html"),
    ("usage",  "用量",       "",    "usage.html"),
]

def sidebar(active):
    rows = []
    for key, label, count, href in NAV:
        if key is None:
            rows.append(f'    <div class="nav-label">{label}</div>')
            continue
        cls = " active" if key == active else ""
        cnt = f' <span class="count">{count}</span>' if count else ""
        rows.append(f'    <a class="nav-item{cls}" href="{href}">\n      {ICONS[key]}\n      {label}{cnt}\n    </a>')
    nav = "\n".join(rows)
    return f'''<aside class="sidebar">
    <a class="brand" href="index.html" style="text-decoration:none">
      <div class="brand-mark"></div>
      <div><div class="brand-name">OPC</div><div class="brand-sub">NEO STATION</div></div>
    </a>

{nav}

    <div class="fleet">
      <div class="fleet-head"><span class="pulse"></span><span>舰队 · 2 执行中</span></div>
      <a class="fleet-row" href="agents.html" style="text-decoration:none">
        <div class="avatar agent working">DC</div>
        <div><div class="fleet-name">Dev_Claude</div><div class="fleet-task">GAEA-618 · 京彩主题落地</div></div>
      </a>
      <a class="fleet-row" href="agents.html" style="text-decoration:none">
        <div class="avatar agent working">GB</div>
        <div><div class="fleet-name">GPT-Boy</div><div class="fleet-task">GAEA-604 · API 联调</div></div>
      </a>
    </div>

    <div class="sidebar-bottom">
      <a class="nav-item{' active' if active == 'gear' else ''}" href="settings.html">
        {ICONS["gear"]}
        设置
      </a>
      <div class="account">
        <div class="avatar human">王</div>
        <div class="who"><b>王均起</b><span>OWNER</span></div>
      </div>
    </div>
  </aside>'''

ASIDE_RE = re.compile(r'<aside class="sidebar">.*?</aside>', re.S)

def convert(src_name, out_name, active, title, extra=None):
    s = (SRC / src_name).read_text(encoding="utf-8")
    s = ASIDE_RE.sub(sidebar(active), s, count=1)
    s = s.replace('href="theme.css"', 'href="assets/theme.css"')
    s = s.replace('<link rel="preconnect"', '<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">\n<link rel="preconnect"', 1)
    s = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", s, count=1)
    if extra:
        for old, new in extra:
            assert old in s, f"{src_name}: pattern not found: {old[:60]}"
            s = s.replace(old, new)
    s = s.replace("</body>", '<script src="assets/app.js"></script>\n</body>')
    (OUT / out_name).write_text(s, encoding="utf-8")
    print("built", out_name)

PLACEHOLDER = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>OPC · {title}</title>
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Noto+Sans+SC:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/theme.css">
<style>
  .page-pad {{ padding: 20px 24px; }}
  .page-title {{ font-family: var(--font-display); font-size: 21px; font-weight: 700; color: var(--ink-strong); }}
  .empty {{
    margin-top: 16px; border: 1.5px dashed var(--border-strong); border-radius: var(--radius-lg);
    background: var(--surface-card); padding: 64px 24px; text-align: center; box-shadow: var(--shadow-card);
  }}
  .empty .glyph {{ width: 56px; height: 56px; border-radius: 16px; background: var(--surface-subtle);
    display: grid; place-items: center; margin: 0 auto 16px; color: var(--jc-blue-600); }}
  .empty .glyph svg {{ width: 26px; height: 26px; }}
  .empty h2 {{ font-size: 15px; font-weight: 600; color: var(--ink-strong); }}
  .empty p {{ font-size: 12.5px; color: var(--ink-soft); margin-top: 8px; line-height: 1.7; }}
  .empty .chip {{ margin-top: 16px; }}
</style>
</head>
<body>
<div class="atmosphere"></div>
<div class="app">
  {sidebar}
  <div class="main">
    <div class="topbar">
      <span class="crumb"><b>GAEA_AI Neo Station</b> / {title}</span>
      <div style="margin-left:auto" class="search">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.5-4.5"/></svg>
        搜索 issue、成员、智能体…
        <span class="kbd">⌘K</span>
      </div>
      <a class="btn btn-primary" href="issues.html" style="text-decoration:none">＋ 新建 Issue</a>
    </div>
    <div class="page-pad">
      <div class="page-title">{title}</div>
      <div class="empty">
        <div class="glyph">{icon}</div>
        <h2>{title} · 功能逻辑保留</h2>
        <p>{desc}<br>本演示站聚焦京彩主题视觉走查，此页面以空态展示。</p>
        <span class="chip">演示数据 · v3 设计</span>
      </div>
    </div>
  </div>
</div>
<script src="assets/app.js"></script>
</body>
</html>
'''

PLACEHOLDERS = [
    ("inbox.html",      "inbox",  "收件箱",   "通知与 @ 提及会聚合到这里，逻辑与现网一致。"),
    ("my-issues.html",  "mine",   "我的 issue", "指派给你的 issue 列表，筛选与排序逻辑与现网一致。"),
    ("projects.html",   "proj",   "项目",     "项目列表、资源与进度视图，逻辑与现网一致。"),
    ("autopilots.html", "auto",   "自动化",   "定时 / Webhook / 手动触发的自动化任务，逻辑与现网一致。"),
    ("squads.html",     "squad",  "小队",     "小队编组、负责人路由与成员管理，逻辑与现网一致。"),
    ("usage.html",      "usage",  "用量",     "Token 与运行用量统计，逻辑与现网一致。"),
    ("settings.html",   "gear",   "设置",     "工作区与账户设置（已按反馈移至侧栏底部）。运行时与技能配置逻辑保留，收敛入智能体页面。"),
]

def main():
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copy(SRC / "theme.css", OUT / "assets" / "theme.css")
    with open(OUT / "assets" / "theme.css", "a", encoding="utf-8") as f:
        f.write("\n/* app: sidebar/cards are anchors in the standalone build */\n"
                "a.nav-item, a.card, a.fleet-row, a.brand { text-decoration: none; }\n"
                "a.nav-item:hover { background: var(--surface-subtle); }\n"
                "a.card { color: inherit; }\n")

    convert("00-dashboard-light.html", "index.html", "dash", "OPC · 仪表盘", extra=[
        # make the throughput bars hoverable via JS hook
        ('<svg width="100%" height="212" viewBox="0 0 660 212">',
         '<svg id="tp-chart" width="100%" height="212" viewBox="0 0 660 212">'),
        ('<div class="tip" style="right:44px; top:20px">',
         '<div class="tip" id="tp-tip" style="right:44px; top:20px">'),
    ])
    convert("01-issues-board-light.html", "issues.html", "issues", "OPC · Issues", extra=[
        # GAEA-618 card links to the detail page
        ('<div class="card working">\n          <span class="id">GAEA-618</span>',
         '<a class="card working" href="issue-detail.html" style="text-decoration:none; display:block">\n          <span class="id">GAEA-618</span>'),
        ('<div class="livebar"><span class="dot"></span><code>$ tokens.css → 京彩蓝 #1E5EDB 写入 --brand…</code><span class="t">实时</span></div>\n        </div>',
         '<div class="livebar"><span class="dot"></span><code class="js-live" data-live=\'["$ tokens.css → 京彩蓝 #1E5EDB 写入 --brand…","$ pnpm --filter ui build · 通过","$ 六视图浅色渲染 · 4/6 完成"]\'>$ tokens.css → 京彩蓝 #1E5EDB 写入 --brand…</code><span class="t">实时</span></div>\n        </a>'),
    ])
    convert("02-issue-detail-light.html", "issue-detail.html", "issues", "OPC · GAEA-618", extra=[
        ('<span class="crumb"><b>GAEA_AI Neo Station</b> / Issues / GAEA-618</span>',
         '<span class="crumb"><b>GAEA_AI Neo Station</b> / <a href="issues.html" style="color:inherit">Issues</a> / GAEA-618</span>'),
    ])
    convert("03-agents-fleet-light.html", "agents.html", "agent", "OPC · 智能体舰队")
    convert("04-login-light.html", "login.html", "dash", "OPC · 登录", extra=[
        ('<button class="btn btn-primary btn-block">登 录</button>',
         '<a class="btn btn-primary btn-block" href="index.html" style="text-decoration:none">登 录</a>'),
    ])

    for out_name, key, title, desc in PLACEHOLDERS:
        html = PLACEHOLDER.format(title=title, sidebar=sidebar(key), icon=ICONS[key], desc=desc)
        (OUT / out_name).write_text(html, encoding="utf-8")
        print("built", out_name)

if __name__ == "__main__":
    main()
