/* Smoke tests for the OPC · 京彩 Day Console demo site.
 * Serves the built site over HTTP and drives real Chrome:
 *  1. every page loads with no console errors / failed requests (same-origin)
 *  2. the sidebar carries the full restored nav (9 items + bottom settings)
 *  3. every nav link resolves to a real page
 *  4. key content renders per page (charts, board columns, table, form)
 *  5. click-through: dashboard → Issues → issue detail works
 */
const http = require("http");
const path = require("path");
const fs = require("fs");
const puppeteer = require("puppeteer-core");

const ROOT = path.resolve(__dirname, "..");
const PORT = 8642;
const BASE = `http://127.0.0.1:${PORT}`;
const CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";

const MIME = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".png": "image/png", ".svg": "image/svg+xml" };

function serve() {
  return new Promise((resolve) => {
    const srv = http.createServer((req, res) => {
      let p = decodeURIComponent(req.url.split("?")[0]);
      if (p === "/") p = "/index.html";
      const file = path.join(ROOT, p);
      if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
        res.writeHead(404); res.end("not found"); return;
      }
      res.writeHead(200, { "content-type": MIME[path.extname(file)] || "application/octet-stream" });
      fs.createReadStream(file).pipe(res);
    });
    srv.listen(PORT, "127.0.0.1", () => resolve(srv));
  });
}

let passed = 0, failed = 0;
function check(name, ok, detail) {
  if (ok) { passed++; console.log(`  ✓ ${name}`); }
  else { failed++; console.log(`  ✗ ${name}${detail ? " — " + detail : ""}`); }
}

(async () => {
  const srv = await serve();
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: "new" });
  const page = await browser.newPage();
  await page.setViewport({ width: 1600, height: 1000 });

  // warm-up: first navigation on a cold headless profile can flake on the
  // external fonts CDN (ERR_SOCKET_NOT_CONNECTED); it is not an app defect.
  await page.goto(`${BASE}/index.html`, { waitUntil: "networkidle2", timeout: 30000 }).catch(() => {});

  const consoleErrors = [];
  const failedReqs = [];
  page.on("console", (m) => { if (m.type() === "error") consoleErrors.push(m.text()); });
  page.on("requestfailed", (r) => { if (r.url().startsWith(BASE)) failedReqs.push(r.url()); });

  const PAGES = [
    "index.html", "issues.html", "issue-detail.html", "agents.html", "login.html",
    "inbox.html", "my-issues.html", "projects.html", "autopilots.html",
    "squads.html", "usage.html", "settings.html",
  ];

  // 1+2+3: every page loads clean; sidebar complete; links resolve
  for (const p of PAGES) {
    consoleErrors.length = 0; failedReqs.length = 0;
    console.log(`\n[${p}]`);
    const resp = await page.goto(`${BASE}/${p}`, { waitUntil: "networkidle2", timeout: 30000 });
    check("HTTP 200", resp.status() === 200, `got ${resp.status()}`);
    check("无控制台报错", consoleErrors.length === 0, consoleErrors.join(" | "));
    check("无同源资源加载失败", failedReqs.length === 0, failedReqs.join(" | "));
    check("页面标题非空", (await page.title()).startsWith("OPC"));

    if (p !== "login.html") {
      const nav = await page.$$eval("aside.sidebar a.nav-item", (as) =>
        as.map((a) => ({ text: a.textContent.replace(/\s+/g, " ").trim(), href: a.getAttribute("href") })));
      check("侧栏共 10 个导航项（9 主导航 + 底部设置）", nav.length === 10, `got ${nav.length}`);
      const labels = nav.map((n) => n.text.split(" ")[0]);
      for (const want of ["仪表盘", "收件箱", "我的", "Issues", "项目", "自动化", "智能体", "小队", "用量", "设置"])
        check(`导航含「${want}」`, labels.some((l) => l.startsWith(want)));
      check("无 运行时/Skills 导航项", !labels.some((l) => /运行时|Skills/i.test(l)));
      const bottom = await page.$eval("aside.sidebar .sidebar-bottom a.nav-item", (a) => a.textContent.trim());
      check("设置位于侧栏底部", bottom.includes("设置"));
      for (const n of nav) {
        const st = await page.evaluate(async (u) => (await fetch(u)).status, `${BASE}/${n.href}`);
        check(`链接可达 ${n.href}`, st === 200, `status ${st}`);
      }
    }
  }

  // 4: key content per page
  console.log("\n[关键内容]");
  await page.goto(`${BASE}/index.html`, { waitUntil: "networkidle2" });
  check("仪表盘：4 张态势卡", (await page.$$(".panel.stat")).length === 4);
  check("仪表盘：吞吐柱状图 14 根柱", (await page.$$('#tp-chart rect[rx="4"]')).length === 14);
  check("仪表盘：状态分布环图 4 段", (await page.$$eval("svg circle[stroke-dasharray]", (c) => c.length)) === 4);
  const dateTxt = await page.$eval(".dash-date", (e) => e.textContent);
  check("仪表盘：日期由 JS 动态生成", /\d{4}-\d{2}-\d{2}/.test(dateTxt));

  await page.goto(`${BASE}/issues.html`, { waitUntil: "networkidle2" });
  const cols = await page.$$eval(".col-head .name", (es) => es.map((e) => e.textContent.trim()));
  check("看板：四列 待办/进行中/评审中/已完成", JSON.stringify(cols) === JSON.stringify(["待办", "进行中", "评审中", "已完成"]), cols.join(","));
  check("看板：智能体实时卡片存在", (await page.$$(".card.working")).length === 2);

  await page.goto(`${BASE}/agents.html`, { waitUntil: "networkidle2" });
  check("舰队页：表格 5 行", (await page.$$("tbody tr")).length === 5);
  check("舰队页：执行中状态徽标", (await page.$$eval(".st.work", (es) => es.length)) === 2);

  await page.goto(`${BASE}/login.html`, { waitUntil: "networkidle2" });
  check("登录页：登录按钮指向仪表盘", (await page.$eval("a.btn-primary", (a) => a.getAttribute("href"))) === "index.html");

  // 5: click-through navigation
  console.log("\n[点击路径]");
  await page.goto(`${BASE}/index.html`, { waitUntil: "networkidle2" });
  await Promise.all([page.waitForNavigation(), page.click('a.nav-item[href="issues.html"]')]);
  check("仪表盘 → Issues", page.url().endsWith("/issues.html"));
  await Promise.all([page.waitForNavigation(), page.click('a.card.working[href="issue-detail.html"]')]);
  check("Issues → GAEA-618 详情", page.url().endsWith("/issue-detail.html"));
  const h1 = await page.$eval(".issue-title", (e) => e.textContent);
  check("详情页标题正确", h1.includes("京彩浅色主题"));

  await browser.close();
  srv.close();
  console.log(`\n=== 结果: ${passed} 通过, ${failed} 失败 ===`);
  process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(1); });
