/* OPC · 京彩 Day Console — demo interactivity (no framework, no build) */
(function () {
  "use strict";

  /* Rotate "live" agent log lines (elements carrying data-live JSON arrays). */
  document.querySelectorAll(".js-live").forEach(function (el) {
    var lines;
    try { lines = JSON.parse(el.getAttribute("data-live")); } catch (e) { return; }
    if (!Array.isArray(lines) || lines.length < 2) return;
    var i = 0;
    setInterval(function () {
      i = (i + 1) % lines.length;
      el.textContent = lines[i];
    }, 2600);
  });

  /* Dashboard throughput chart: per-bar hover tooltip. */
  var chart = document.getElementById("tp-chart");
  var tip = document.getElementById("tp-tip");
  if (chart && tip) {
    var DAYS = ["6/21","6/22","6/23","6/24","6/25","6/26","6/27","6/28","6/29","6/30","7/01","7/02","7/03","7/04"];
    var VALS = [2, 3, 1, 4, 3, 5, 2, 6, 4, 3, 5, 4, 6, 3];
    var bars = chart.querySelectorAll('rect[rx="4"]');
    var panel = tip.offsetParent;
    var defaultHTML = tip.innerHTML;
    bars.forEach(function (bar, i) {
      bar.style.cursor = "pointer";
      bar.addEventListener("mouseenter", function () {
        tip.innerHTML = '<span class="dot"></span>' + DAYS[i] + "<br><b>完成 " + VALS[i] + " 个</b>";
        var b = bar.getBoundingClientRect();
        var p = panel.getBoundingClientRect();
        tip.style.right = "auto";
        tip.style.left = Math.max(8, b.left - p.left + b.width / 2 - 46) + "px";
        tip.style.top = Math.max(8, b.top - p.top - 54) + "px";
      });
    });
    chart.addEventListener("mouseleave", function () {
      tip.innerHTML = defaultHTML;
      tip.style.left = "auto";
      tip.style.right = "44px";
      tip.style.top = "20px";
    });
  }

  /* Stamp today's date on the dashboard header if present. */
  var d = document.querySelector(".dash-date");
  if (d) {
    var now = new Date();
    var wd = ["周日","周一","周二","周三","周四","周五","周六"][now.getDay()];
    var pad = function (n) { return String(n).padStart(2, "0"); };
    d.textContent = now.getFullYear() + "-" + pad(now.getMonth() + 1) + "-" + pad(now.getDate()) + " · " + wd + " · 工作区纵览";
  }
})();
