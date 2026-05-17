"""Inforiver-style BI dashboard. Light theme. Single self-contained HTML."""
import json, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATASET = json.loads((ROOT / "outputs" / "dataset.json").read_text(encoding="utf-8"))
generated = datetime.datetime.now().strftime("%d %b %Y · %H:%M")

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Retail Sales Performance · Snapshot View</title>
<style>
  /* ============================================================
     DESIGN TOKENS — light BI palette
     ============================================================ */
  :root {
    --bg:           #f3f6fb;
    --surface:      #ffffff;
    --surface-alt:  #f7f9fc;
    --border:       #dfe4ec;
    --border-light: #ecf0f5;
    --shadow-card:  0 1px 2px rgba(28, 40, 60, 0.04), 0 2px 8px -3px rgba(28, 40, 60, 0.06);

    --text:         #243044;
    --text-mid:     #4a5468;
    --text-mute:    #8893a6;
    --text-soft:    #b0b8c5;

    --primary:      #4f70b6;
    --primary-deep: #355496;
    --primary-soft: #c4d2ed;
    --primary-faint:#e3ebf7;
    --primary-bg:   #4f70b6;

    --good:         #7ea84a;
    --good-soft:    #cbe09a;
    --bad:          #d9605b;
    --bad-soft:     #f0bdbb;
    --warn:         #e3a953;

    --donut-fill:   #b9c8e3;
    --donut-track:  #ecf0f5;

    --font-display: "Georgia", "Iowan Old Style", "Times New Roman", serif;
    --font-sans:    "Segoe UI", -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    --font-mono:    "SF Mono", "JetBrains Mono", Consolas, "Courier New", monospace;

    --radius:       6px;
    --radius-lg:    8px;
  }

  /* ============================================================
     RESET
     ============================================================ */
  *, *::before, *::after { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    font-size: 13px;
    line-height: 1.4;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
  }
  button { font-family: inherit; cursor: pointer; }
  ::selection { background: var(--primary-soft); }

  /* ============================================================
     APP SHELL
     ============================================================ */
  .app {
    display: grid;
    grid-template-columns: 184px 1fr;
    min-height: 100vh;
    max-width: 1680px;
    margin: 0 auto;
  }

  /* ============================================================
     SIDEBAR
     ============================================================ */
  .sidebar {
    background: var(--surface);
    border-right: 1px solid var(--border);
    padding: 22px 14px 22px;
    display: flex; flex-direction: column;
    position: sticky; top: 0; height: 100vh;
  }
  .logo-block {
    display: flex; justify-content: center;
    padding: 6px 0 22px;
    border-bottom: 1px solid var(--border-light);
  }
  .logo-mark {
    width: 56px; height: 56px;
    background: linear-gradient(135deg, #6b8ad0 0%, #4d6ab0 100%);
    border-radius: 10px;
    display: grid; place-items: center;
    color: #fff;
    box-shadow: 0 4px 12px -4px rgba(91, 123, 185, 0.35);
    position: relative;
  }
  .logo-mark svg { width: 32px; height: 32px; opacity: 0.95; }
  .nav-label {
    font-size: 10px; color: var(--text-mute);
    text-transform: uppercase;
    letter-spacing: 0.18em;
    padding: 22px 12px 12px;
    border-bottom: 1px solid var(--border-light);
    margin-bottom: 8px;
  }
  .nav { display: flex; flex-direction: column; gap: 2px; }
  .nav-item {
    background: transparent; border: 0;
    text-align: center; padding: 10px 14px;
    color: var(--text-mid); font-size: 13px;
    font-weight: 500; border-radius: 6px;
    transition: all 120ms ease;
    white-space: nowrap;
  }
  .nav-item:hover { background: var(--surface-alt); color: var(--text); }
  .nav-item.active {
    background: var(--primary);
    color: #fff;
    box-shadow: 0 2px 6px -2px rgba(91, 123, 185, 0.4);
  }
  .sidebar-foot {
    margin-top: auto;
    padding-top: 18px;
    border-top: 1px solid var(--border-light);
    display: flex; align-items: center; gap: 6px;
    color: var(--text-mute); font-size: 10px;
    letter-spacing: 0.04em;
  }
  .sidebar-foot::before {
    content: ""; display: inline-block;
    width: 14px; height: 14px;
    background: linear-gradient(135deg, #c5d962 0%, #7ea84a 50%, #5b7bb9 100%);
    border-radius: 3px;
  }

  /* ============================================================
     MAIN
     ============================================================ */
  .main { padding: 22px 28px 32px; min-width: 0; }

  /* HEADER */
  .topbar {
    display: grid;
    grid-template-columns: 1fr auto;
    align-items: start;
    margin-bottom: 14px;
  }
  .title-wrap h1 {
    margin: 0;
    font-family: var(--font-display);
    font-weight: 500;
    font-size: 28px;
    color: var(--text);
    letter-spacing: -0.2px;
  }
  .title-wrap h1 .big-r {
    font-size: 40px;
    font-family: var(--font-display);
    color: var(--text);
    margin-right: -2px;
    vertical-align: -2px;
  }
  .title-wrap h1 .pipe {
    color: var(--text-soft);
    font-weight: 300;
    margin: 0 10px;
    vertical-align: 1px;
  }
  .title-wrap h1 .sub {
    color: var(--text-mid);
    font-weight: 400;
    font-style: normal;
  }
  .action-row {
    display: flex; gap: 4px;
    margin-top: 8px;
    padding-left: 4px;
  }
  .icon-btn {
    background: transparent; border: 0;
    color: var(--text-mute);
    width: 28px; height: 28px;
    border-radius: 4px;
    display: grid; place-items: center;
    transition: all 100ms ease;
  }
  .icon-btn:hover { color: var(--text); background: var(--surface-alt); }
  .icon-btn svg { width: 14px; height: 14px; }

  /* Year tabs */
  .year-tabs {
    display: flex; gap: 6px;
    align-self: start;
  }
  .year-tab {
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text-mid);
    padding: 8px 22px;
    border-radius: 5px;
    font-size: 13px;
    font-weight: 500;
    transition: all 120ms ease;
    box-shadow: var(--shadow-card);
  }
  .year-tab:hover { color: var(--text); border-color: var(--text-soft); }
  .year-tab.active {
    background: var(--primary);
    color: #fff;
    border-color: var(--primary);
    box-shadow: 0 2px 8px -2px rgba(91, 123, 185, 0.4);
  }

  /* ============================================================
     CONTENT GRID
     ============================================================ */
  .content {
    display: grid;
    grid-template-columns: 1fr 360px;
    gap: 18px;
  }

  /* Card primitive */
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow-card);
  }
  .card h3 {
    font-family: var(--font-display);
    font-size: 15px;
    font-weight: 600;
    color: var(--text);
    margin: 0 0 2px;
  }
  .card .question {
    font-size: 12px;
    color: var(--text-mid);
    margin: 0 0 14px;
  }

  /* ============================================================
     KPI CARDS ROW
     ============================================================ */
  .kpi-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 12px;
    margin-bottom: 18px;
  }
  .kpi-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px 18px;
    box-shadow: var(--shadow-card);
    display: flex; flex-direction: column;
    min-height: 240px;
  }
  .kpi-name {
    text-align: center;
    font-size: 14px;
    color: var(--text-mid);
    font-weight: 500;
    margin: 0 0 8px;
  }
  .kpi-value {
    text-align: center;
    font-size: 30px;
    font-weight: 700;
    color: var(--text);
    line-height: 1.1;
    letter-spacing: -0.4px;
    margin: 0 0 4px;
  }
  .kpi-compare {
    text-align: center;
    font-size: 11.5px;
    color: var(--text-mid);
    margin: 0 0 12px;
    line-height: 1.3;
  }
  .kpi-compare .py-label { color: var(--text-mute); font-size: 10.5px; letter-spacing: 0.02em; }
  .kpi-compare .py-val { color: var(--text-mid); font-weight: 500; }
  .kpi-compare .sep { color: var(--text-soft); margin: 0 6px; }
  .kpi-compare .delta { font-weight: 600; }
  .kpi-compare .delta.up { color: var(--good); }
  .kpi-compare .delta.down { color: var(--bad); }
  .kpi-compare .delta .arrow { display: inline-block; font-size: 9px; margin-right: 2px; }

  .kpi-mini {
    flex: 1;
    display: flex; flex-direction: column;
    justify-content: space-between;
    gap: 8px;
    min-height: 0;
  }
  .kpi-mini svg { display: block; width: 100%; height: 82px; }
  .kpi-bubble-row {
    display: flex; align-items: flex-end; justify-content: space-around;
    gap: 4px;
    height: 28px;
    padding: 0 4px;
  }
  .kpi-bubble {
    border-radius: 50%;
    background: var(--primary-soft);
    flex-shrink: 0;
    transition: background 150ms ease;
  }
  .kpi-bubble:hover { background: var(--primary); }
  .kpi-by-label {
    font-size: 11px;
    color: var(--text-mid);
    text-align: center;
  }
  .kpi-by-label strong { color: var(--text); font-weight: 600; }

  /* Special: Return Orders donut */
  .donut-wrap {
    flex: 1;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    gap: 4px; padding-top: 6px;
  }
  .donut { width: 130px; height: 130px; position: relative; }
  .donut .donut-text {
    position: absolute; inset: 0;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    pointer-events: none;
    gap: 1px;
  }
  .donut .donut-label { font-size: 10.5px; color: var(--text-mid); line-height: 1; }
  .donut .donut-val { font-size: 21px; font-weight: 700; color: var(--text); line-height: 1.1; }
  .donut-legend {
    display: flex; gap: 14px; margin-top: 4px;
    font-size: 10.5px; color: var(--text-mid);
  }
  .donut-legend span { display: flex; align-items: center; gap: 5px; }
  .donut-legend .lg-dot { width: 8px; height: 8px; border-radius: 50%; background: var(--primary); }
  .donut-legend .lg-dot.alt { background: var(--primary-soft); }

  /* ============================================================
     TIME CHART CARD (lower-left big area)
     ============================================================ */
  .time-card { padding: 16px 18px 14px; }
  .metric-tabs {
    display: flex; gap: 8px;
    margin-bottom: 8px;
  }
  .metric-tab {
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text-mid);
    padding: 7px 22px;
    border-radius: 100px;
    font-size: 12px;
    font-weight: 500;
    transition: all 120ms ease;
  }
  .metric-tab:hover { color: var(--text); border-color: var(--text-soft); }
  .metric-tab.active {
    background: var(--primary);
    color: #fff;
    border-color: var(--primary);
    box-shadow: 0 2px 6px -2px rgba(91, 123, 185, 0.35);
  }
  .time-chart-wrap { padding-top: 6px; }
  .time-chart { width: 100%; height: 340px; display: block; }

  /* ============================================================
     RIGHT RAIL PANELS
     ============================================================ */
  .right-rail {
    display: flex; flex-direction: column;
    gap: 14px;
  }
  .right-panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 18px 16px;
    box-shadow: var(--shadow-card);
  }
  .right-panel h3 .pipe {
    color: var(--text-soft);
    font-weight: 300;
    font-family: var(--font-display);
    margin: 0 5px;
  }
  .right-panel h3 .accent { color: var(--text); font-weight: 600; }
  .right-panel svg { display: block; width: 100%; height: 200px; }

  /* ============================================================
     SVG primitives
     ============================================================ */
  .axis-line { stroke: var(--text-soft); stroke-width: 1; }
  .grid-line { stroke: var(--border-light); stroke-width: 1; stroke-dasharray: 2,3; }
  .tick-label { font-family: var(--font-sans); font-size: 11px; fill: var(--text-mute); }
  .axis-label { font-family: var(--font-sans); font-size: 11px; fill: var(--text-mid); font-weight: 500; }
  .value-label { font-family: var(--font-sans); font-size: 11px; fill: var(--text); font-weight: 600; }
  .mini-bar { fill: var(--primary); transition: fill 120ms ease; }
  .mini-bar:hover { fill: var(--primary-deep); }
  .area-line { fill: none; stroke: var(--primary); stroke-width: 1.2;
               stroke-linejoin: round; stroke-linecap: round; }
  .area-fill { fill: var(--primary); fill-opacity: 0.16; }
  .ref-line { stroke: var(--text-mute); stroke-width: 1; stroke-dasharray: 4,4; opacity: 0.6; }
  .lolli-stem { stroke: var(--primary); stroke-width: 1.4; }
  .lolli-dot { fill: var(--primary); }
  .wf-bar { fill: var(--primary); }
  .wf-bar.total { fill: var(--primary-deep); }
  .wf-connector { stroke: var(--text-soft); stroke-width: 1; stroke-dasharray: 2,3; }
  .div-bar-main { fill: var(--primary); }
  .div-bar-pos { fill: #c5d962; }
  .div-bar-neg { fill: var(--bad); }

  /* ============================================================
     TOOLTIP
     ============================================================ */
  #tooltip {
    position: fixed; pointer-events: none;
    background: var(--text);
    color: #fff;
    border-radius: 4px;
    padding: 7px 10px;
    font-size: 11px;
    font-family: var(--font-sans);
    line-height: 1.5;
    box-shadow: 0 8px 20px -4px rgba(0,0,0,0.18);
    z-index: 100; opacity: 0;
    transition: opacity 100ms ease;
    max-width: 220px;
  }
  #tooltip.show { opacity: 1; }
  #tooltip .tt-label {
    color: rgba(255,255,255,0.65); font-size: 10px;
    text-transform: uppercase; letter-spacing: 0.06em;
    margin-bottom: 3px;
  }
  #tooltip .tt-row {
    display: flex; justify-content: space-between; gap: 14px;
  }
  #tooltip .tt-row span:last-child { font-weight: 600; }

  /* ============================================================
     RESPONSIVE
     ============================================================ */
  @media (max-width: 1280px) {
    .content { grid-template-columns: 1fr; }
    .right-rail {
      display: grid; grid-template-columns: 1fr 1fr 1fr;
      gap: 12px;
    }
  }
  @media (max-width: 980px) {
    .app { grid-template-columns: 1fr; }
    .sidebar { position: relative; height: auto;
               flex-direction: row; gap: 12px; padding: 12px; }
    .sidebar .logo-block { border: 0; padding: 0; }
    .sidebar .nav-label { display: none; }
    .sidebar .nav { flex-direction: row; }
    .sidebar-foot { display: none; }
    .topbar { grid-template-columns: 1fr; gap: 12px; }
    .year-tabs { flex-wrap: wrap; }
    .kpi-row { grid-template-columns: 1fr 1fr; }
    .right-rail { grid-template-columns: 1fr; }
  }
  @media (max-width: 600px) {
    .kpi-row { grid-template-columns: 1fr; }
    .title-wrap h1 { font-size: 22px; }
    .title-wrap h1 .big-r { font-size: 30px; }
  }

  /* PRINT */
  @media print {
    body { background: #fff; }
    .sidebar { display: none; }
    .app { grid-template-columns: 1fr; }
    .card, .right-panel, .kpi-card { box-shadow: none; }
  }
</style>
</head>
<body>

<div class="app">

  <!-- ============================================================
       SIDEBAR
       ============================================================ -->
  <aside class="sidebar">
    <div class="logo-block">
      <div class="logo-mark" aria-label="Brand">
        <svg viewBox="0 0 32 32" fill="none">
          <path d="M16 4 L28 11 L28 21 L16 28 L4 21 L4 11 Z" stroke="#fff" stroke-width="1.6" stroke-linejoin="round" fill="rgba(255,255,255,0.08)"/>
          <path d="M16 4 L16 16 L28 11 M16 16 L4 11 M16 16 L16 28" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/>
        </svg>
      </div>
    </div>
    <div class="nav-label">Navigate</div>
    <nav class="nav">
      <button class="nav-item active" data-view="home">Home</button>
      <button class="nav-item" data-view="delivery">Delivery &amp; Return</button>
      <button class="nav-item" data-view="product">Product</button>
    </nav>
    <div class="sidebar-foot">
      <span>Data Analyst Agent</span>
    </div>
  </aside>

  <!-- ============================================================
       MAIN
       ============================================================ -->
  <main class="main">

    <div class="topbar">
      <div class="title-wrap">
        <h1>
          <span class="big-r">R</span><span>etail Sales Performance</span>
          <span class="pipe">|</span><span class="sub">Snapshot View</span>
        </h1>
        <div class="action-row">
          <button class="icon-btn" title="Pin"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M8 2v6m0 0 4 2H4l4-2zm0 8v4" stroke-linecap="round"/></svg></button>
          <button class="icon-btn" title="Copy"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="5" y="5" width="9" height="9" rx="1.5"/><path d="M3 11V3a1 1 0 0 1 1-1h7" stroke-linecap="round"/></svg></button>
          <button class="icon-btn" title="Filter"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M2 3h12M4 7h8m-6 4h4" stroke-linecap="round"/></svg></button>
          <button class="icon-btn" title="Full screen" id="print-btn"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M3 6V3h3M13 6V3h-3M3 10v3h3M13 10v3h-3" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
          <button class="icon-btn" title="More"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="4" cy="8" r="1"/><circle cx="8" cy="8" r="1"/><circle cx="12" cy="8" r="1"/></svg></button>
        </div>
      </div>
      <div class="year-tabs" id="year-tabs"></div>
    </div>

    <div class="content">
      <div class="content-left">

        <!-- KPI ROW -->
        <div class="kpi-row" id="kpi-row"></div>

        <!-- TIME CHART -->
        <div class="card time-card">
          <div class="metric-tabs" id="metric-tabs">
            <button class="metric-tab active" data-metric="sales">Sales</button>
            <button class="metric-tab" data-metric="profit">Profit</button>
            <button class="metric-tab" data-metric="orders">Order</button>
            <button class="metric-tab" data-metric="returns">Return Order</button>
          </div>
          <div class="time-chart-wrap">
            <svg class="time-chart" id="time-chart"></svg>
          </div>
        </div>
      </div>

      <!-- RIGHT RAIL -->
      <aside class="right-rail">
        <div class="right-panel">
          <h3><span class="accent">Sales</span><span class="pipe">|</span><span class="accent">Segment</span></h3>
          <p class="question">Which customer segment generates the most revenue?</p>
          <svg id="segment-chart"></svg>
        </div>
        <div class="right-panel">
          <h3><span class="accent">Sales</span><span class="pipe">|</span><span class="accent">Category</span></h3>
          <p class="question">Which product category generates the most revenue?</p>
          <svg id="category-chart"></svg>
        </div>
        <div class="right-panel">
          <h3><span class="accent">Sales</span><span class="pipe">|</span><span class="accent">Region</span></h3>
          <p class="question">Which region are we performing best in?</p>
          <svg id="region-chart"></svg>
        </div>
      </aside>
    </div>

  </main>
</div>

<div id="tooltip" role="tooltip" aria-hidden="true"></div>

<script id="dataset" type="application/json">__DATASET__</script>
<script>
"use strict";

const DATA = JSON.parse(document.getElementById("dataset").textContent);
const STATE = { year: DATA.meta.years[DATA.meta.years.length - 1].toString(),
                metric: "sales" };

const METRIC_META = {
  sales:   { name: "Sales",        fmt: fmtINRk,  donut: false },
  profit:  { name: "Profit",       fmt: fmtINRk,  donut: false },
  orders:  { name: "Orders",       fmt: fmtInt,   donut: false },
  returns: { name: "Return Orders",fmt: fmtInt,   donut: true  },
};

// ============================================================
// Formatters — Indian numbering, but compact k/L/Cr style
// ============================================================
function fmtINRk(v) {
  if (v == null || isNaN(v)) return "—";
  const a = Math.abs(v);
  if (a >= 1e7) return "₹" + (v / 1e7).toFixed(1) + "Cr";
  if (a >= 1e5) return "₹" + (v / 1e5).toFixed(1) + "L";
  if (a >= 1e3) return "₹" + (v / 1e3).toFixed(1) + "k";
  return "₹" + Math.round(v);
}
function fmtInt(v) { return v == null || isNaN(v) ? "—" : Math.round(v).toLocaleString("en-IN"); }
function fmtPct(v, d=1) { return (v >= 0 ? "" : "") + v.toFixed(d) + "%"; }
function fmtAbsINRk(v) {
  const sign = v < 0 ? "-" : "";
  return sign + fmtINRk(Math.abs(v)).replace("-", "");
}

// ============================================================
// SVG helpers
// ============================================================
const NS = "http://www.w3.org/2000/svg";
function svgEl(tag, attrs = {}, parent) {
  const el = document.createElementNS(NS, tag);
  for (const k in attrs) if (attrs[k] != null) el.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(el);
  return el;
}
function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); }

const tt = document.getElementById("tooltip");
function tip(html, x, y) {
  tt.innerHTML = html; tt.classList.add("show"); tt.setAttribute("aria-hidden", "false");
  const pad = 12; const r = tt.getBoundingClientRect();
  let px = x + pad, py = y + pad;
  if (px + r.width > innerWidth - 8) px = x - r.width - pad;
  if (py + r.height > innerHeight - 8) py = y - r.height - pad;
  tt.style.left = px + "px"; tt.style.top = py + "px";
}
function hideTip() { tt.classList.remove("show"); tt.setAttribute("aria-hidden", "true"); }

// ============================================================
// YEAR TABS
// ============================================================
function renderYearTabs() {
  const wrap = document.getElementById("year-tabs");
  wrap.innerHTML = "";
  DATA.meta.years.forEach(y => {
    const b = document.createElement("button");
    b.className = "year-tab" + (String(y) === STATE.year ? " active" : "");
    b.textContent = y;
    b.dataset.year = y;
    b.addEventListener("click", () => {
      STATE.year = String(y);
      renderAll();
    });
    wrap.appendChild(b);
  });
}

// ============================================================
// KPI CARDS
// ============================================================
function renderKPIs() {
  const row = document.getElementById("kpi-row");
  row.innerHTML = "";
  const yd = DATA.years[STATE.year];
  const py = DATA.py_deltas[STATE.year];

  ["sales", "profit", "orders", "returns"].forEach(metric => {
    const meta = METRIC_META[metric];
    const card = document.createElement("div");
    card.className = "kpi-card";
    card.dataset.metric = metric;
    const val = yd.kpi[metric];

    // Compare line
    let cmpHTML = "";
    if (py && py[metric]) {
      const prev = py[metric].prev;
      const dpct = py[metric].delta_pct;
      const dir = dpct >= 0 ? "up" : "down";
      const arrow = dpct >= 0 ? "▲" : "▼";
      const pyLabelMap = { sales: "PY Sales", profit: "PY Profit", orders: "PY Orders", returns: "PY Returns" };
      cmpHTML = `
        <p class="kpi-compare">
          <span class="py-label">${pyLabelMap[metric]}:</span>
          <span class="py-val">${meta.fmt(prev)}</span>
          <span class="sep">|</span>
          <span class="delta ${dir}">
            <span class="arrow">${arrow}</span>${dpct >= 0 ? "+" : ""}${dpct.toFixed(1)}%
          </span>
        </p>`;
    } else {
      cmpHTML = `<p class="kpi-compare"><span class="py-label">No PY data available</span></p>`;
    }

    card.innerHTML = `
      <p class="kpi-name">${meta.name}</p>
      <div class="kpi-value">${meta.fmt(val)}</div>
      ${cmpHTML}
      <div class="kpi-mini">
        ${metric === "returns" ? renderDonutHTML(yd) : `
          <svg class="kpi-mini-bar"></svg>
          <p class="kpi-by-label">${meta.name} by <strong>Weekday</strong></p>
          <div class="kpi-bubble-row"></div>
        `}
      </div>
    `;
    row.appendChild(card);

    if (metric === "returns") {
      drawDonut(card.querySelector(".donut"), yd);
    } else {
      drawMiniBar(card.querySelector(".kpi-mini-bar"), yd.month[metric], DATA.meta.month_names, meta);
      drawBubbles(card.querySelector(".kpi-bubble-row"), yd.weekday[metric], DATA.meta.weekday_names, meta);
    }
  });
}

function renderDonutHTML(yd) {
  const rate = yd.return_rate;
  return `
    <div class="donut-wrap">
      <div class="donut">
        <svg viewBox="0 0 100 100"></svg>
        <div class="donut-text">
          <div class="donut-label">Returned</div>
          <div class="donut-val">${rate.toFixed(1)}%</div>
        </div>
      </div>
      <div class="donut-legend">
        <span><span class="lg-dot"></span>Orders</span>
        <span><span class="lg-dot alt"></span>Returned</span>
      </div>
    </div>
  `;
}
function drawDonut(donutEl, yd) {
  const svg = donutEl.querySelector("svg");
  const rate = yd.return_rate;
  const cx = 50, cy = 50, r = 40, sw = 8;
  // background ring
  svgEl("circle", { cx, cy, r, fill: "none", stroke: "var(--donut-track)", "stroke-width": sw }, svg);
  // arc for returned %
  const circ = 2 * Math.PI * r;
  const dash = (rate / 100) * circ;
  svgEl("circle", {
    cx, cy, r, fill: "none", stroke: "var(--primary)", "stroke-width": sw,
    "stroke-dasharray": `${dash} ${circ - dash}`,
    "stroke-dashoffset": circ * 0.25,
    "stroke-linecap": "round",
    transform: `rotate(-90 ${cx} ${cy})`,
  }, svg);
}
function drawMiniBar(svg, vals, labels, meta) {
  clear(svg);
  const W = 220, H = 70;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("preserveAspectRatio", "none");
  const pad = { l: 6, r: 6, t: 6, b: 10 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  const max = Math.max(...vals, 1);
  const avg = vals.reduce((a,b) => a+b, 0) / vals.length;
  const bw = innerW / vals.length * 0.65;
  const gap = innerW / vals.length * 0.35;
  // baseline
  svgEl("line", { x1: pad.l, y1: pad.t + innerH, x2: pad.l + innerW, y2: pad.t + innerH,
    stroke: "var(--text-soft)", "stroke-width": 0.7 }, svg);
  // avg ref line
  const avgY = pad.t + innerH - (avg / max) * innerH;
  svgEl("line", { x1: pad.l, y1: avgY, x2: pad.l + innerW, y2: avgY, class: "ref-line" }, svg);

  vals.forEach((v, i) => {
    const x = pad.l + i * (bw + gap) + gap / 2;
    const h = (v / max) * innerH;
    const y = pad.t + innerH - h;
    const rect = svgEl("rect", { class: "mini-bar", x, y, width: bw, height: h, rx: 1 }, svg);
    rect.addEventListener("mousemove", (e) => {
      tip(`<div class="tt-label">${labels[i]}</div>
           <div class="tt-row"><span>${meta.name}</span><span>${meta.fmt(v)}</span></div>`,
           e.clientX, e.clientY);
    });
    rect.addEventListener("mouseleave", hideTip);
  });
}
function drawBubbles(container, vals, labels, meta) {
  container.innerHTML = "";
  const max = Math.max(...vals, 1);
  vals.forEach((v, i) => {
    const sz = 6 + (v / max) * 18; // 6-24 px
    const b = document.createElement("div");
    b.className = "kpi-bubble";
    b.style.width = b.style.height = sz + "px";
    b.style.opacity = (0.55 + (v / max) * 0.45).toFixed(2);
    b.title = `${labels[i]}: ${meta.fmt(v)}`;
    b.addEventListener("mousemove", (e) => {
      tip(`<div class="tt-label">${labels[i]}</div>
           <div class="tt-row"><span>${meta.name}</span><span>${meta.fmt(v)}</span></div>`,
           e.clientX, e.clientY);
    });
    b.addEventListener("mouseleave", hideTip);
    container.appendChild(b);
  });
}

// ============================================================
// TIME CHART — area (with daily series)
// ============================================================
function renderTimeChart() {
  const svg = document.getElementById("time-chart");
  clear(svg);
  const yd = DATA.years[STATE.year];
  const m = STATE.metric;
  const dates = yd.daily.dates;
  const vals = yd.daily[m];
  if (!dates.length) return;
  const rect = svg.getBoundingClientRect();
  const W = rect.width || 800, H = 340;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 56, r: 20, t: 14, b: 36 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  const max = Math.max(...vals, 1) * 1.05;

  // gridlines + y-axis labels
  const yticks = niceTicks(0, max, 7);
  yticks.forEach(t => {
    const y = pad.t + innerH - (t / max) * innerH;
    svgEl("line", { x1: pad.l, y1: y, x2: pad.l + innerW, y2: y, class: "grid-line" }, svg);
    const lbl = svgEl("text", { x: pad.l - 8, y: y + 4, "text-anchor": "end", class: "tick-label" }, svg);
    lbl.textContent = METRIC_META[m].fmt(t).replace("₹", "");
  });

  // dashed average reference line (Inforiver-style)
  const avg = vals.reduce((a, b) => a + b, 0) / vals.length;
  const avgY = pad.t + innerH - (avg / max) * innerH;
  svgEl("line", { x1: pad.l, y1: avgY, x2: pad.l + innerW, y2: avgY,
    stroke: "var(--text-mute)", "stroke-width": 1, "stroke-dasharray": "5,4", opacity: 0.55 }, svg);
  const avgLbl = svgEl("text", { x: pad.l + innerW - 4, y: avgY - 5, "text-anchor": "end",
    class: "tick-label", "font-weight": 500, fill: "var(--text-mid)" }, svg);
  avgLbl.textContent = "Avg: " + METRIC_META[m].fmt(avg);

  const xs = dates.map((_, i) => pad.l + (i / Math.max(dates.length - 1, 1)) * innerW);
  const ys = vals.map(v => pad.t + innerH - (v / max) * innerH);

  // area
  let dA = `M${xs[0]},${pad.t + innerH} `;
  xs.forEach((x, i) => dA += `L${x},${ys[i]} `);
  dA += `L${xs[xs.length-1]},${pad.t + innerH} Z`;
  svgEl("path", { class: "area-fill", d: dA }, svg);
  // line
  let dL = `M${xs[0]},${ys[0]}`;
  xs.forEach((x, i) => { if (i>0) dL += ` L${x},${ys[i]}`; });
  svgEl("path", { class: "area-line", d: dL }, svg);

  // x-axis: month labels
  let prevMonth = "";
  dates.forEach((d, i) => {
    const mo = d.slice(0, 7);
    if (mo !== prevMonth) {
      prevMonth = mo;
      const dt = new Date(d);
      const lbl = svgEl("text", { x: xs[i], y: pad.t + innerH + 18, "text-anchor": "middle", class: "tick-label" }, svg);
      lbl.textContent = dt.toLocaleString("en-US", { month: "short" }) + " " + STATE.year;
    }
  });

  // hover crosshair + tooltip
  const cx = svgEl("line", { x1: 0, y1: pad.t, x2: 0, y2: pad.t + innerH,
    stroke: "var(--primary)", "stroke-width": 1, "stroke-dasharray": "3,3", opacity: 0 }, svg);
  const cy = svgEl("circle", { r: 4, fill: "var(--primary)", stroke: "#fff", "stroke-width": 1.5, opacity: 0 }, svg);
  const overlay = svgEl("rect", { x: pad.l, y: pad.t, width: innerW, height: innerH, fill: "transparent" }, svg);
  overlay.style.cursor = "crosshair";
  overlay.addEventListener("mousemove", (e) => {
    const r = svg.getBoundingClientRect();
    const scale = W / r.width;
    const xPix = (e.clientX - r.left) * scale;
    let best = 0, bestDx = Infinity;
    for (let i = 0; i < xs.length; i++) {
      const dx = Math.abs(xs[i] - xPix);
      if (dx < bestDx) { bestDx = dx; best = i; }
    }
    cx.setAttribute("x1", xs[best]); cx.setAttribute("x2", xs[best]);
    cy.setAttribute("cx", xs[best]); cy.setAttribute("cy", ys[best]);
    cx.setAttribute("opacity", 0.65); cy.setAttribute("opacity", 1);
    const dt = new Date(dates[best]);
    tip(`<div class="tt-label">${dt.toLocaleDateString("en-US", { day:"numeric", month:"short", year:"numeric" })}</div>
         <div class="tt-row"><span>${METRIC_META[m].name}</span><span>${METRIC_META[m].fmt(vals[best])}</span></div>`,
        e.clientX, e.clientY);
  });
  overlay.addEventListener("mouseleave", () => {
    cx.setAttribute("opacity", 0); cy.setAttribute("opacity", 0); hideTip();
  });
}

function niceTicks(min, max, n=7) {
  const range = max - min;
  const step = niceNum(range / (n - 1), true);
  const niceMin = Math.floor(min / step) * step;
  const niceMax = Math.ceil(max / step) * step;
  const out = [];
  for (let v = niceMin; v <= niceMax + 1e-9; v += step) out.push(v);
  return out;
}
function niceNum(x, round) {
  const exp = Math.floor(Math.log10(x));
  const frac = x / Math.pow(10, exp);
  let nf;
  if (round) {
    if (frac < 1.5) nf = 1; else if (frac < 3) nf = 2; else if (frac < 7) nf = 5; else nf = 10;
  } else {
    if (frac <= 1) nf = 1; else if (frac <= 2) nf = 2; else if (frac <= 5) nf = 5; else nf = 10;
  }
  return nf * Math.pow(10, exp);
}

// ============================================================
// RIGHT RAIL — segment (waterfall)
// ============================================================
function renderSegmentChart() {
  const svg = document.getElementById("segment-chart");
  clear(svg);
  const yd = DATA.years[STATE.year];
  const segs = yd.segment.slice().sort((a,b) => b.sales - a.sales);
  if (!segs.length) return;
  const rect = svg.getBoundingClientRect();
  const W = rect.width || 360, H = 200;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 38, r: 16, t: 32, b: 36 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  // Waterfall: each segment is a stacked step contributing to running total
  const total = segs.reduce((a, s) => a + s.sales, 0);
  // We'll display each segment + a final "Total" bar at the end
  const cols = segs.map(s => ({ label: s.customer_segment, value: s.sales, type: "step" }));
  cols.push({ label: "Total", value: total, type: "total" });
  const max = total * 1.1;
  const barCount = cols.length;
  const bw = innerW / barCount * 0.6;
  const gap = innerW / barCount * 0.4;

  // gridlines
  niceTicks(0, max, 4).forEach(t => {
    const y = pad.t + innerH - (t / max) * innerH;
    svgEl("line", { x1: pad.l, y1: y, x2: pad.l + innerW, y2: y, class: "grid-line" }, svg);
    const lbl = svgEl("text", { x: pad.l - 6, y: y + 4, "text-anchor": "end", class: "tick-label" }, svg);
    lbl.textContent = fmtINRk(t).replace("₹", "");
  });

  let running = 0;
  cols.forEach((c, i) => {
    const x = pad.l + i * (bw + gap) + gap / 2;
    let yTop, h;
    if (c.type === "total") {
      h = (c.value / max) * innerH;
      yTop = pad.t + innerH - h;
    } else {
      h = (c.value / max) * innerH;
      yTop = pad.t + innerH - ((running + c.value) / max) * innerH;
      running += c.value;
    }
    const rectEl = svgEl("rect", {
      class: c.type === "total" ? "wf-bar total" : "wf-bar",
      x, y: yTop, width: bw, height: h, rx: 1.5,
    }, svg);
    rectEl.addEventListener("mousemove", (e) => {
      tip(`<div class="tt-label">${c.label}</div>
           <div class="tt-row"><span>Sales</span><span>${fmtINRk(c.value)}</span></div>
           ${c.type === "total" ? "" : `<div class="tt-row"><span>Share</span><span>${(c.value/total*100).toFixed(1)}%</span></div>`}`,
          e.clientX, e.clientY);
    });
    rectEl.addEventListener("mouseleave", hideTip);
    // value label above bar
    const v = svgEl("text", { x: x + bw/2, y: yTop - 5, "text-anchor": "middle", class: "value-label" }, svg);
    v.textContent = fmtINRk(c.value).replace("₹", "");
    // x-label below
    const lbl = svgEl("text", { x: x + bw/2, y: pad.t + innerH + 16, "text-anchor": "middle", class: "axis-label" }, svg);
    lbl.textContent = c.label;
  });
  // connector dashed line to total
  const totalY = pad.t + innerH - (total / max) * innerH;
  svgEl("line", { x1: pad.l, y1: totalY, x2: pad.l + innerW, y2: totalY, class: "ref-line" }, svg);
}

// ============================================================
// RIGHT RAIL — category (lollipop)
// ============================================================
function renderCategoryChart() {
  const svg = document.getElementById("category-chart");
  clear(svg);
  const yd = DATA.years[STATE.year];
  // Show all 7 categories with lollipop visualization
  const cats = yd.category.slice().sort((a, b) => b.sales - a.sales);
  if (!cats.length) return;
  const rect = svg.getBoundingClientRect();
  const W = rect.width || 360, H = 200;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 38, r: 16, t: 26, b: 60 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  const max = Math.max(...cats.map(c => c.sales)) * 1.15;
  const colW = innerW / cats.length;

  niceTicks(0, max, 4).forEach(t => {
    const y = pad.t + innerH - (t / max) * innerH;
    svgEl("line", { x1: pad.l, y1: y, x2: pad.l + innerW, y2: y, class: "grid-line" }, svg);
    const lbl = svgEl("text", { x: pad.l - 6, y: y + 4, "text-anchor": "end", class: "tick-label" }, svg);
    lbl.textContent = fmtINRk(t).replace("₹", "");
  });

  cats.forEach((c, i) => {
    const cx = pad.l + colW * i + colW / 2;
    const y = pad.t + innerH - (c.sales / max) * innerH;
    // stem
    svgEl("line", { x1: cx, y1: pad.t + innerH, x2: cx, y2: y, class: "lolli-stem" }, svg);
    // dot
    const dot = svgEl("circle", { cx, cy: y, r: 6, class: "lolli-dot" }, svg);
    dot.addEventListener("mousemove", (e) => {
      tip(`<div class="tt-label">${c.category}</div>
           <div class="tt-row"><span>Sales</span><span>${fmtINRk(c.sales)}</span></div>
           <div class="tt-row"><span>Profit</span><span>${fmtINRk(c.profit)}</span></div>
           <div class="tt-row"><span>Orders</span><span>${fmtInt(c.orders)}</span></div>`,
          e.clientX, e.clientY);
    });
    dot.addEventListener("mouseleave", hideTip);
    // value above
    const v = svgEl("text", { x: cx, y: y - 12, "text-anchor": "middle", class: "value-label" }, svg);
    v.textContent = fmtINRk(c.sales).replace("₹", "");
    // category label rotated
    const g = svgEl("g", { transform: `translate(${cx}, ${pad.t + innerH + 12}) rotate(-28)` }, svg);
    const lbl = svgEl("text", { class: "axis-label", "text-anchor": "end", x: 0, y: 0 }, g);
    lbl.textContent = c.category;
  });
}

// ============================================================
// RIGHT RAIL — region (diverging bars with delta)
// ============================================================
function renderRegionChart() {
  const svg = document.getElementById("region-chart");
  clear(svg);
  const yd = DATA.years[STATE.year];
  const py = DATA.py_deltas[STATE.year];
  const regions = yd.region.slice().sort((a, b) => b.sales - a.sales);
  if (!regions.length) return;
  const rect = svg.getBoundingClientRect();
  const W = rect.width || 360, H = 200;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 52, r: 38, t: 14, b: 14 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  // Need to leave room for delta segment + its label on right
  const maxSales = Math.max(...regions.map(r => r.sales));
  const maxDelta = py ? Math.max(...regions.map(r => Math.abs(r.delta_abs || 0))) : 0;
  // Split: main bar takes 70%, delta zone 22%, padding around 8% for labels
  const mainW = innerW * 0.70;
  const deltaW = innerW * 0.20;
  const deltaGap = innerW * 0.04;
  const barH = innerH / regions.length * 0.6;
  const gap = innerH / regions.length * 0.4;

  regions.forEach((r, i) => {
    const y = pad.t + i * (barH + gap) + gap / 2;
    const w = (r.sales / maxSales) * mainW;
    // region label
    const lbl = svgEl("text", { x: pad.l - 8, y: y + barH/2 + 4, "text-anchor": "end", class: "axis-label" }, svg);
    lbl.textContent = r.region;
    // main bar
    const main = svgEl("rect", {
      class: "div-bar-main", x: pad.l, y, width: w, height: barH, rx: 1.5,
    }, svg);
    main.addEventListener("mousemove", (e) => {
      tip(`<div class="tt-label">${r.region}</div>
           <div class="tt-row"><span>Sales</span><span>${fmtINRk(r.sales)}</span></div>
           <div class="tt-row"><span>Orders</span><span>${fmtInt(r.orders)}</span></div>
           ${py ? `<div class="tt-row"><span>PY Sales</span><span>${fmtINRk(r.py_sales || 0)}</span></div>` : ""}`,
          e.clientX, e.clientY);
    });
    main.addEventListener("mouseleave", hideTip);
    // value inside or after bar
    const insideOK = w > 60;
    const vt = svgEl("text", {
      x: insideOK ? pad.l + w - 8 : pad.l + w + 5,
      y: y + barH/2 + 4,
      "text-anchor": insideOK ? "end" : "start",
      class: "value-label",
      fill: insideOK ? "#fff" : "var(--text)",
    }, svg);
    vt.textContent = fmtINRk(r.sales).replace("₹", "");

    // delta segment
    if (py && maxDelta > 0) {
      const da = r.delta_abs || 0;
      const dw = (Math.abs(da) / maxDelta) * deltaW;
      const dx = pad.l + mainW + deltaGap;
      const cls = da >= 0 ? "div-bar-pos" : "div-bar-neg";
      const dBar = svgEl("rect", { class: cls, x: dx, y, width: dw, height: barH, rx: 1.5 }, svg);
      dBar.addEventListener("mousemove", (e) => {
        tip(`<div class="tt-label">${r.region} vs PY</div>
             <div class="tt-row"><span>Delta</span><span>${da >= 0 ? "+" : ""}${fmtINRk(da)}</span></div>`,
            e.clientX, e.clientY);
      });
      dBar.addEventListener("mouseleave", hideTip);
      const dlbl = svgEl("text", { x: dx + dw + 4, y: y + barH/2 + 4, class: "value-label", fill: da >= 0 ? "var(--good)" : "var(--bad)" }, svg);
      dlbl.textContent = (da >= 0 ? "+" : "") + fmtINRk(da).replace("₹", "");
    }
  });
}

// ============================================================
// MASTER RENDER
// ============================================================
function renderAll() {
  renderYearTabs();
  renderKPIs();
  renderTimeChart();
  renderSegmentChart();
  renderCategoryChart();
  renderRegionChart();
  // metric tabs active state
  document.querySelectorAll("#metric-tabs .metric-tab").forEach(b => {
    b.classList.toggle("active", b.dataset.metric === STATE.metric);
  });
}

// ============================================================
// EVENT WIRING
// ============================================================
document.getElementById("metric-tabs").addEventListener("click", e => {
  const b = e.target.closest("[data-metric]"); if (!b) return;
  STATE.metric = b.dataset.metric;
  renderTimeChart();
  document.querySelectorAll("#metric-tabs .metric-tab").forEach(x => {
    x.classList.toggle("active", x.dataset.metric === STATE.metric);
  });
});
document.getElementById("print-btn").addEventListener("click", () => window.print());

// nav (decorative — single dashboard view)
document.querySelectorAll(".nav-item").forEach(it => {
  it.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach(x => x.classList.remove("active"));
    it.classList.add("active");
  });
});

let _resizeTO;
window.addEventListener("resize", () => {
  clearTimeout(_resizeTO);
  _resizeTO = setTimeout(renderAll, 120);
});

renderAll();
</script>
</body>
</html>
"""

# Inject
data_blob = json.dumps(DATASET, separators=(",", ":")).replace("</", "<\\/")
out_html = HTML.replace("__DATASET__", data_blob)

OUT = ROOT / "outputs" / "dashboard.html"
OUT.write_text(out_html, encoding="utf-8")
print(f"# wrote {OUT}  size={OUT.stat().st_size:,} bytes")

import json as _json
with (ROOT / "trace.jsonl").open("a", encoding="utf-8") as f:
    f.write(_json.dumps({
        "agent": "report-builder",
        "status": "done",
        "output": "outputs/dashboard.html",
        "rebuild": "v3-inforiver-style",
        "size_bytes": OUT.stat().st_size,
        "ts": datetime.datetime.now(datetime.UTC).isoformat(),
    }) + "\n")
