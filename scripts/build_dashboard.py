"""Build outputs/dashboard.html — fully self-contained interactive dashboard."""
import json, datetime, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATASET = json.loads((ROOT / "outputs" / "dataset.json").read_text(encoding="utf-8"))
INSIGHTS = json.loads((ROOT / "outputs" / "insights.json").read_text(encoding="utf-8"))

# Embed dataset & insights as JSON for runtime use
data_blob = json.dumps(DATASET, separators=(",", ":"))
insights_blob = json.dumps(INSIGHTS, separators=(",", ":"))

generated = datetime.datetime.now().strftime("%d %b %Y · %H:%M")

HTML = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Retail Sales · Top Products Dashboard</title>
<style>
  /* ============================================================
     DESIGN TOKENS
     ============================================================ */
  :root {
    /* Dark (default) */
    --bg: #0a0a0a;
    --surface: #141414;
    --surface-raised: #1a1a1a;
    --surface-hover: #1f1f1f;
    --border: #262626;
    --border-strong: #333;
    --text: #f0ede8;
    --text-dim: #aaa6a0;
    --text-mute: #6b6864;
    --gold: #e8c97e;
    --gold-deep: #c9a961;
    --gold-soft: rgba(232, 201, 126, 0.12);
    --rose: #c95d3b;
    --green: #7da97a;
    --shadow: 0 1px 0 rgba(255,255,255,0.02) inset, 0 12px 24px -16px rgba(0,0,0,0.6);

    /* type */
    --font-display: "Iowan Old Style", "Apple Garamond", "Hoefler Text", "Times New Roman", Georgia, serif;
    --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    --font-mono: "SF Mono", "JetBrains Mono", "Fira Mono", Consolas, "Courier New", monospace;
  }
  [data-theme="light"] {
    --bg: #f5f2eb;
    --surface: #ffffff;
    --surface-raised: #fbf9f4;
    --surface-hover: #f0ece2;
    --border: #e3ddd0;
    --border-strong: #c9c3b4;
    --text: #1d1c1a;
    --text-dim: #5d5a55;
    --text-mute: #8d8a83;
    --gold: #8a6914;
    --gold-deep: #6a4f0a;
    --gold-soft: rgba(138, 105, 20, 0.08);
    --rose: #9f3d1b;
    --green: #4d7a4a;
    --shadow: 0 1px 0 rgba(0,0,0,0.02) inset, 0 8px 20px -14px rgba(0,0,0,0.18);
  }

  /* ============================================================
     RESET + BASE
     ============================================================ */
  *, *::before, *::after { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: var(--font-sans);
    font-size: 14px;
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    transition: background 200ms ease, color 200ms ease;
  }
  .page { max-width: 1280px; margin: 0 auto; padding: 0 32px 80px; }
  button { font-family: inherit; cursor: pointer; }
  ::selection { background: var(--gold-soft); color: var(--text); }

  /* ============================================================
     HEADER
     ============================================================ */
  header.masthead {
    padding: 36px 0 28px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 28px;
    display: grid;
    grid-template-columns: auto 1fr auto;
    gap: 32px;
    align-items: end;
  }
  .brand {
    display: flex; align-items: center; gap: 10px;
    font-family: var(--font-mono); font-size: 10px;
    letter-spacing: 0.22em; color: var(--text-dim);
    text-transform: uppercase;
  }
  .brand-mark {
    width: 28px; height: 28px; border: 1.5px solid var(--gold);
    border-radius: 50%; display: grid; place-items: center;
    font-family: var(--font-display); font-style: italic; font-size: 14px;
    color: var(--gold); font-weight: 600;
  }
  .masthead-mid h1 {
    font-family: var(--font-display); font-weight: 400;
    font-size: 44px; margin: 0; letter-spacing: -1px; line-height: 1.05;
    color: var(--text);
  }
  .masthead-mid h1 em {
    font-style: italic; color: var(--gold); font-weight: 500;
  }
  .meta-strip {
    display: flex; gap: 28px; margin-top: 14px;
    font-family: var(--font-mono); font-size: 11px;
    color: var(--text-dim);
  }
  .meta-strip strong { color: var(--text); font-weight: 600; }
  .meta-strip span::before {
    content: ""; display: inline-block; width: 4px; height: 4px;
    background: var(--gold); border-radius: 50%; margin-right: 8px;
    vertical-align: middle; opacity: 0.7;
  }
  .header-tools {
    display: flex; gap: 6px; align-items: center;
  }
  .icon-btn {
    background: var(--surface); border: 1px solid var(--border);
    color: var(--text-dim); width: 36px; height: 36px; border-radius: 4px;
    display: grid; place-items: center;
    transition: all 150ms ease;
  }
  .icon-btn:hover { color: var(--text); border-color: var(--border-strong); background: var(--surface-hover); }
  .icon-btn svg { width: 16px; height: 16px; }

  /* ============================================================
     CONTROL BAR
     ============================================================ */
  .controls {
    display: flex; flex-wrap: wrap; gap: 24px; align-items: center;
    padding: 14px 18px; background: var(--surface); border: 1px solid var(--border);
    border-radius: 6px; margin-bottom: 28px;
  }
  .ctrl-group { display: flex; align-items: center; gap: 10px; }
  .ctrl-label {
    font-family: var(--font-mono); font-size: 10px;
    color: var(--text-mute); text-transform: uppercase;
    letter-spacing: 0.18em;
  }
  .seg-btn-group { display: inline-flex; gap: 0; background: var(--bg); border: 1px solid var(--border); border-radius: 4px; padding: 2px; }
  .seg-btn {
    background: transparent; border: 0; color: var(--text-dim);
    font-family: var(--font-mono); font-size: 11px;
    padding: 6px 14px; border-radius: 3px;
    letter-spacing: 0.06em; text-transform: uppercase;
    transition: all 150ms ease;
  }
  .seg-btn:hover { color: var(--text); }
  .seg-btn.active {
    background: var(--gold); color: #1a1306;
    font-weight: 600;
  }
  .chip {
    background: var(--bg); border: 1px solid var(--border);
    color: var(--text-dim); padding: 6px 12px; border-radius: 100px;
    font-family: var(--font-mono); font-size: 11px;
    transition: all 150ms ease;
  }
  .chip:hover { color: var(--text); border-color: var(--border-strong); }
  .chip.active {
    background: var(--gold-soft); color: var(--gold);
    border-color: var(--gold);
  }
  .chip-dot {
    display: inline-block; width: 6px; height: 6px;
    border-radius: 50%; margin-right: 6px;
    background: currentColor; opacity: 0.7;
  }
  .reset-btn {
    background: transparent; border: 0; color: var(--text-mute);
    font-family: var(--font-mono); font-size: 11px;
    text-decoration: underline; text-underline-offset: 3px;
    margin-left: auto;
  }
  .reset-btn:hover { color: var(--text); }

  /* ============================================================
     KPI GRID
     ============================================================ */
  .kpi-grid {
    display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px;
    margin-bottom: 36px;
  }
  .kpi-card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 6px; padding: 18px 20px 16px;
    position: relative; overflow: hidden;
    transition: border-color 150ms ease, transform 150ms ease;
  }
  .kpi-card:hover { border-color: var(--border-strong); }
  .kpi-card::before {
    content: ""; position: absolute; left: 0; top: 14px; bottom: 14px;
    width: 2px; background: var(--gold); opacity: 0.55;
  }
  .kpi-label {
    font-family: var(--font-mono); font-size: 9.5px;
    color: var(--text-mute); text-transform: uppercase;
    letter-spacing: 0.18em; margin: 0 0 12px;
  }
  .kpi-value {
    font-family: var(--font-mono); font-size: 22px;
    color: var(--text); font-weight: 600; line-height: 1.1;
    letter-spacing: -0.3px;
  }
  .kpi-sub {
    margin-top: 8px; font-family: var(--font-mono); font-size: 10px;
    color: var(--text-mute); display: flex; align-items: center; gap: 6px;
  }
  .kpi-delta { color: var(--gold); font-weight: 600; }
  .kpi-delta.neg { color: var(--rose); }
  .kpi-spark { margin-top: 10px; height: 28px; }

  /* ============================================================
     SECTION
     ============================================================ */
  section { margin: 0 0 36px; }
  .sec-head {
    display: flex; align-items: baseline; gap: 16px;
    margin: 0 0 10px;
  }
  .sec-num {
    font-family: var(--font-mono); font-size: 11px;
    color: var(--gold); letter-spacing: 0.18em;
  }
  h2.sec-title {
    font-family: var(--font-display); font-weight: 400;
    font-size: 26px; margin: 0; letter-spacing: -0.4px;
    color: var(--text);
  }
  .sec-lede {
    font-family: var(--font-display); font-style: italic;
    font-size: 15px; color: var(--text-dim);
    max-width: 720px; margin: 4px 0 22px;
  }

  /* ============================================================
     HERO (Top N by metric)
     ============================================================ */
  .hero {
    display: grid; grid-template-columns: 1.4fr 1fr; gap: 20px;
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 6px; padding: 26px 28px;
  }
  .hero-chart-wrap { position: relative; }
  .hero-title-row {
    display: flex; align-items: baseline; justify-content: space-between;
    margin-bottom: 14px;
  }
  .hero-title {
    font-family: var(--font-display); font-size: 18px; color: var(--text);
    font-weight: 400; margin: 0;
  }
  .hero-sub {
    font-family: var(--font-mono); font-size: 10.5px;
    color: var(--text-mute); letter-spacing: 0.12em;
    text-transform: uppercase;
  }
  .hero-chart { width: 100%; height: 360px; }

  /* Drilldown panel */
  .drilldown {
    background: var(--surface-raised); border: 1px solid var(--border);
    border-radius: 4px; padding: 22px;
    display: flex; flex-direction: column;
  }
  .drill-eyebrow {
    font-family: var(--font-mono); font-size: 9.5px;
    color: var(--text-mute); text-transform: uppercase;
    letter-spacing: 0.18em; margin: 0 0 8px;
  }
  .drill-name {
    font-family: var(--font-display); font-size: 22px;
    color: var(--gold); margin: 0 0 4px;
  }
  .drill-meta {
    font-family: var(--font-mono); font-size: 11px;
    color: var(--text-dim); margin-bottom: 16px;
  }
  .drill-stats {
    display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
    margin-bottom: 16px;
  }
  .drill-stat-label {
    font-family: var(--font-mono); font-size: 9px;
    color: var(--text-mute); text-transform: uppercase;
    letter-spacing: 0.16em;
  }
  .drill-stat-value {
    font-family: var(--font-mono); font-size: 16px;
    color: var(--text); font-weight: 600;
  }
  .drill-trend-title {
    font-family: var(--font-mono); font-size: 10px;
    color: var(--text-mute); text-transform: uppercase;
    letter-spacing: 0.16em; margin: 6px 0 6px;
  }
  .drill-trend { width: 100%; height: 100px; }
  .drill-hint {
    font-family: var(--font-mono); font-size: 10.5px;
    color: var(--text-mute); margin-top: auto;
    padding-top: 12px; border-top: 1px dashed var(--border);
    font-style: italic;
  }

  /* ============================================================
     CARDS / CHARTS GRID
     ============================================================ */
  .chart-card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 6px; padding: 22px 24px;
  }
  .chart-card h3 {
    font-family: var(--font-display); font-weight: 400;
    font-size: 17px; margin: 0 0 2px; color: var(--text);
  }
  .chart-card .chart-cap {
    font-family: var(--font-mono); font-size: 10.5px;
    color: var(--text-mute); margin: 0 0 16px;
    letter-spacing: 0.06em;
  }
  .trend-wrap .trend-chart { width: 100%; height: 280px; }
  .three-up {
    display: grid; grid-template-columns: 1.2fr 1fr 1fr; gap: 20px;
  }
  .three-up .chart-card svg { width: 100%; height: 240px; }

  /* ============================================================
     TABLE
     ============================================================ */
  .table-card { padding: 22px 4px 8px; }
  .table-head-row {
    display: flex; align-items: center; gap: 16px;
    padding: 0 22px 14px; border-bottom: 1px solid var(--border);
    margin: 0 0 4px;
  }
  .table-head-row h3 { flex: 1; }
  .search {
    background: var(--bg); border: 1px solid var(--border);
    color: var(--text); padding: 7px 12px; border-radius: 4px;
    font-family: var(--font-mono); font-size: 12px;
    outline: none; width: 220px;
    transition: border-color 150ms ease;
  }
  .search:focus { border-color: var(--gold); }
  .table-scroll { overflow-x: auto; max-height: 480px; }
  table.ranking {
    width: 100%; border-collapse: collapse;
    font-family: var(--font-mono); font-size: 12px;
  }
  table.ranking th {
    position: sticky; top: 0; z-index: 2;
    background: var(--surface); padding: 12px 18px;
    text-align: left; font-weight: 400; font-size: 9.5px;
    color: var(--text-mute); text-transform: uppercase;
    letter-spacing: 0.16em; cursor: pointer;
    border-bottom: 1px solid var(--border);
    user-select: none;
    white-space: nowrap;
  }
  table.ranking th:hover { color: var(--text); }
  table.ranking th .sort-ind {
    color: var(--gold); margin-left: 6px;
    opacity: 0;
  }
  table.ranking th.sorted .sort-ind { opacity: 1; }
  table.ranking th.num, table.ranking td.num { text-align: right; }
  table.ranking td {
    padding: 10px 18px; border-bottom: 1px solid var(--surface-raised);
    color: var(--text); white-space: nowrap;
  }
  table.ranking tr { transition: background 100ms ease; }
  table.ranking tbody tr:hover {
    background: var(--surface-raised); cursor: pointer;
  }
  table.ranking tbody tr.highlight {
    background: var(--gold-soft);
  }
  table.ranking td.dim { color: var(--text-dim); }
  table.ranking td.rank { color: var(--gold); font-weight: 700; }
  .pill {
    display: inline-block; padding: 1px 8px; border-radius: 100px;
    font-size: 9.5px; font-weight: 600;
    border: 1px solid var(--border); color: var(--text-dim);
    text-transform: uppercase; letter-spacing: 0.08em;
  }
  .pill[data-cat="Electronics"] { color: #e8c97e; border-color: #6c5b30; background: rgba(232,201,126,0.06); }
  .pill[data-cat="Home & Kitchen"] { color: #d9a48d; border-color: #6c4a3c; }
  .pill[data-cat="Automotive"] { color: #b6c4d9; border-color: #3a4b62; }
  .pill[data-cat="Sports"] { color: #a8d9a0; border-color: #3f6238; }
  .pill[data-cat="Clothing"] { color: #d9b6c4; border-color: #5e3a4b; }
  .pill[data-cat="Beauty"] { color: #e6c7d9; border-color: #5e4053; }
  .pill[data-cat="Books"] { color: #c4c0b0; border-color: #4d4838; }

  /* mini sparkline cell */
  .mini-bar-cell {
    display: flex; align-items: center; gap: 8px;
  }
  .mini-bar-cell .mb-track {
    flex: 1; height: 4px; background: var(--surface-raised);
    border-radius: 2px; overflow: hidden;
  }
  .mini-bar-cell .mb-fill {
    height: 100%; background: var(--gold);
    border-radius: 2px;
  }
  .mini-bar-cell .mb-label { font-size: 10.5px; color: var(--text-dim); }

  /* ============================================================
     INSIGHTS
     ============================================================ */
  .insights-grid {
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px;
  }
  .insight-card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 6px; padding: 22px 24px; position: relative;
  }
  .insight-card::before {
    content: counter(ins, decimal-leading-zero);
    counter-increment: ins;
    position: absolute; top: 18px; right: 22px;
    font-family: var(--font-mono); font-size: 11px;
    color: var(--gold); letter-spacing: 0.1em;
  }
  .insights-grid { counter-reset: ins; }
  .insight-title {
    font-family: var(--font-display); font-size: 17px;
    color: var(--text); margin: 0 0 10px;
    padding-right: 28px; line-height: 1.3;
  }
  .insight-body {
    font-family: var(--font-display); font-size: 14px;
    color: var(--text-dim); margin: 0; line-height: 1.55;
  }

  /* ============================================================
     METHODOLOGY (collapsible)
     ============================================================ */
  details.method {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 6px; padding: 0;
    margin-bottom: 28px;
  }
  details.method summary {
    list-style: none; cursor: pointer;
    padding: 18px 24px; display: flex; align-items: center; gap: 10px;
    font-family: var(--font-mono); font-size: 11px;
    color: var(--text-dim); text-transform: uppercase;
    letter-spacing: 0.18em;
  }
  details.method summary::-webkit-details-marker { display: none; }
  details.method summary::after {
    content: "+"; margin-left: auto; font-family: var(--font-mono);
    color: var(--gold); font-size: 18px; transition: transform 200ms ease;
  }
  details.method[open] summary::after { content: "−"; }
  details.method[open] summary { border-bottom: 1px solid var(--border); }
  .method-body {
    padding: 22px 28px 26px;
    display: grid; grid-template-columns: 1fr 1fr; gap: 28px;
  }
  .method-body h4 {
    font-family: var(--font-mono); font-size: 10px;
    color: var(--gold); text-transform: uppercase;
    letter-spacing: 0.18em; margin: 0 0 12px; font-weight: 500;
  }
  .method-body ul {
    list-style: none; padding: 0; margin: 0;
    font-family: var(--font-mono); font-size: 11.5px;
    color: var(--text-dim); line-height: 1.85;
  }
  .method-body li { padding-left: 16px; position: relative; }
  .method-body li::before {
    content: "—"; position: absolute; left: 0; color: var(--text-mute);
  }

  /* ============================================================
     FOOTER
     ============================================================ */
  footer {
    border-top: 1px solid var(--border); padding-top: 18px;
    display: flex; justify-content: space-between; align-items: center;
    font-family: var(--font-mono); font-size: 10.5px;
    color: var(--text-mute);
  }
  footer .foot-brand { display: flex; align-items: center; gap: 8px; }
  footer .foot-dot { width: 6px; height: 6px; border-radius: 50%;
                     background: var(--gold); opacity: 0.7; }

  /* ============================================================
     TOOLTIP
     ============================================================ */
  #tooltip {
    position: fixed; pointer-events: none;
    background: var(--surface-raised); border: 1px solid var(--border-strong);
    border-radius: 4px; padding: 8px 11px;
    font-family: var(--font-mono); font-size: 11px;
    color: var(--text); box-shadow: 0 12px 32px -10px rgba(0,0,0,0.5);
    z-index: 100; opacity: 0;
    transition: opacity 100ms ease;
    max-width: 240px;
  }
  #tooltip.show { opacity: 1; }
  #tooltip .tt-label {
    color: var(--text-mute); font-size: 9.5px;
    text-transform: uppercase; letter-spacing: 0.16em;
    margin-bottom: 4px;
  }
  #tooltip .tt-row { display: flex; gap: 12px; justify-content: space-between; line-height: 1.5; }
  #tooltip .tt-row span:first-child { color: var(--text-dim); }
  #tooltip .tt-row span:last-child { color: var(--text); font-weight: 600; }

  /* ============================================================
     SVG primitives
     ============================================================ */
  .axis-line { stroke: var(--border-strong); stroke-width: 1; }
  .grid-line { stroke: var(--border); stroke-width: 1; stroke-dasharray: 2,4; opacity: 0.6; }
  .tick-label { font-family: var(--font-mono); font-size: 10px; fill: var(--text-mute); }
  .axis-label { font-family: var(--font-mono); font-size: 9.5px;
                fill: var(--text-mute); text-transform: uppercase; letter-spacing: 0.16em; }
  .bar { fill: var(--gold); opacity: 0.92;
         transition: opacity 150ms ease, fill 150ms ease; }
  .bar:hover { fill: var(--gold-deep); opacity: 1; cursor: pointer; }
  .bar.dim { opacity: 0.28; }
  .bar-label { font-family: var(--font-mono); font-size: 11px; fill: var(--text); }
  .bar-name { font-family: var(--font-display); font-size: 12.5px; fill: var(--text); }
  .area { fill: var(--gold); opacity: 0.18; }
  .line { fill: none; stroke: var(--gold); stroke-width: 1.6; stroke-linejoin: round; stroke-linecap: round; }
  .dot { fill: var(--gold); }
  .crosshair { stroke: var(--text-dim); stroke-width: 1; stroke-dasharray: 2,3; opacity: 0; }
  .crosshair.show { opacity: 0.6; }

  /* animation */
  @keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: none; } }
  .fade-in { animation: fadeIn 240ms ease-out both; }

  /* ============================================================
     RESPONSIVE
     ============================================================ */
  @media (max-width: 1100px) {
    .hero { grid-template-columns: 1fr; }
    .three-up { grid-template-columns: 1fr 1fr; }
    .insights-grid { grid-template-columns: 1fr 1fr; }
    .kpi-grid { grid-template-columns: repeat(3, 1fr); }
  }
  @media (max-width: 720px) {
    .page { padding: 0 18px 60px; }
    header.masthead { grid-template-columns: 1fr auto; }
    .brand { display: none; }
    .masthead-mid h1 { font-size: 30px; }
    .kpi-grid { grid-template-columns: 1fr 1fr; }
    .three-up { grid-template-columns: 1fr; }
    .insights-grid { grid-template-columns: 1fr; }
    .method-body { grid-template-columns: 1fr; }
  }

  /* ============================================================
     PRINT
     ============================================================ */
  @media print {
    html, body { background: #fff; color: #111; }
    .controls, .icon-btn, .reset-btn, details.method summary::after { display: none; }
    details.method[open] { page-break-inside: avoid; }
    details.method:not([open]) { display: none; }
    .chart-card, .kpi-card, .hero, .insight-card, details.method {
      background: #fff; border-color: #ccc;
    }
    .bar { fill: #b88a1f; }
    .line { stroke: #b88a1f; }
    .area { fill: #b88a1f; opacity: 0.15; }
  }
</style>
</head>
<body>

<div class="page">

  <header class="masthead">
    <div class="brand">
      <div class="brand-mark">D</div>
      <span>Data Analyst Agent</span>
    </div>
    <div class="masthead-mid">
      <h1>The leaders, by <em>revenue</em>.</h1>
      <div class="meta-strip">
        <span>RetailSales_Dataset_Analyst.xlsx</span>
        <span><strong id="meta-rows"></strong> cleaned transactions</span>
        <span id="meta-range"></span>
      </div>
    </div>
    <div class="header-tools">
      <button class="icon-btn" id="theme-toggle" title="Toggle theme" aria-label="Toggle theme">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79Z" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
      <button class="icon-btn" id="print-btn" title="Print" aria-label="Print">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
          <path d="M6 9V2h12v7M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2M6 14h12v8H6z" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>
  </header>

  <!-- CONTROL BAR -->
  <div class="controls" role="toolbar" aria-label="Filters">
    <div class="ctrl-group">
      <span class="ctrl-label">Metric</span>
      <div class="seg-btn-group" id="metric-tabs" role="tablist">
        <button class="seg-btn active" data-metric="revenue">Revenue</button>
        <button class="seg-btn" data-metric="profit">Profit</button>
        <button class="seg-btn" data-metric="orders">Orders</button>
        <button class="seg-btn" data-metric="units">Units</button>
      </div>
    </div>
    <div class="ctrl-group">
      <span class="ctrl-label">Year</span>
      <div id="year-chips" style="display:flex; gap:6px;">
        <button class="chip active" data-year="all">All</button>
        <button class="chip" data-year="2022">2022</button>
        <button class="chip" data-year="2023">2023</button>
        <button class="chip" data-year="2024">2024</button>
      </div>
    </div>
    <div class="ctrl-group">
      <span class="ctrl-label">Category</span>
      <div id="cat-chips" style="display:flex; gap:6px; flex-wrap:wrap;"></div>
    </div>
    <button class="reset-btn" id="reset-btn">Reset all</button>
  </div>

  <!-- KPI GRID -->
  <section class="kpi-grid" id="kpi-grid"></section>

  <!-- HERO: Top N -->
  <section>
    <div class="sec-head">
      <span class="sec-num">01 / Leaders</span>
      <h2 class="sec-title">Top 5 sub-categories by <span id="hero-metric-name">revenue</span></h2>
    </div>
    <p class="sec-lede" id="hero-lede"></p>
    <div class="hero">
      <div class="hero-chart-wrap">
        <div class="hero-title-row">
          <h4 class="hero-title">By <span id="hero-metric-name-2">net sales</span> · <span id="hero-year-name">All years</span></h4>
          <span class="hero-sub">click a bar to drill down</span>
        </div>
        <svg class="hero-chart" id="hero-chart"></svg>
      </div>
      <aside class="drilldown" id="drilldown"></aside>
    </div>
  </section>

  <!-- TREND -->
  <section>
    <div class="sec-head">
      <span class="sec-num">02 / Time</span>
      <h2 class="sec-title">Monthly <span class="metric-name">revenue</span> across 36 months</h2>
    </div>
    <p class="sec-lede">Three years of trading. Hover the chart for the underlying numbers.</p>
    <div class="chart-card trend-wrap">
      <svg class="trend-chart" id="trend-chart"></svg>
    </div>
  </section>

  <!-- MULTI -->
  <section>
    <div class="sec-head">
      <span class="sec-num">03 / Distribution</span>
      <h2 class="sec-title">Where the <span class="metric-name">revenue</span> sits</h2>
    </div>
    <p class="sec-lede">By parent category, region, and channel. All click-to-filter.</p>
    <div class="three-up">
      <div class="chart-card">
        <h3>By category</h3>
        <p class="chart-cap">7 categories · Electronics dominates</p>
        <svg id="cat-chart"></svg>
      </div>
      <div class="chart-card">
        <h3>By region</h3>
        <p class="chart-cap">5 regions across India</p>
        <svg id="region-chart"></svg>
      </div>
      <div class="chart-card">
        <h3>By channel</h3>
        <p class="chart-cap">5 channels · mix is even</p>
        <svg id="channel-chart"></svg>
      </div>
    </div>
  </section>

  <!-- TABLE -->
  <section>
    <div class="sec-head">
      <span class="sec-num">04 / Full ranking</span>
      <h2 class="sec-title">All sub-categories · sortable, searchable</h2>
    </div>
    <p class="sec-lede">35 sub-categories ranked by the current metric. Click any column header to re-sort. Type to filter.</p>
    <div class="chart-card table-card">
      <div class="table-head-row">
        <h3>Complete leaderboard</h3>
        <input type="search" class="search" id="search" placeholder="Filter sub-categories…">
      </div>
      <div class="table-scroll">
        <table class="ranking" id="ranking-table">
          <thead>
            <tr>
              <th data-sort="rank" class="num">#<span class="sort-ind">↓</span></th>
              <th data-sort="sub_category">Sub-category<span class="sort-ind">↓</span></th>
              <th data-sort="category">Category<span class="sort-ind">↓</span></th>
              <th data-sort="revenue" class="num sorted">Revenue<span class="sort-ind">↓</span></th>
              <th data-sort="profit" class="num">Profit<span class="sort-ind">↓</span></th>
              <th data-sort="orders" class="num">Orders<span class="sort-ind">↓</span></th>
              <th data-sort="units" class="num">Units<span class="sort-ind">↓</span></th>
              <th data-sort="margin" class="num">Margin<span class="sort-ind">↓</span></th>
              <th data-sort="avg_rating" class="num">Rating<span class="sort-ind">↓</span></th>
              <th>Share</th>
            </tr>
          </thead>
          <tbody id="ranking-body"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- INSIGHTS -->
  <section>
    <div class="sec-head">
      <span class="sec-num">05 / What the numbers say</span>
      <h2 class="sec-title">Six findings, plain English</h2>
    </div>
    <p class="sec-lede" id="insights-headline"></p>
    <div class="insights-grid" id="insights-grid"></div>
  </section>

  <!-- METHODOLOGY -->
  <details class="method">
    <summary>How this was made · methodology + assumptions</summary>
    <div class="method-body">
      <div>
        <h4>Definitions used</h4>
        <ul id="defs-ul"></ul>
      </div>
      <div>
        <h4>Data-quality steps</h4>
        <ul id="hyg-ul"></ul>
      </div>
    </div>
  </details>

  <footer>
    <div class="foot-brand">
      <span class="foot-dot"></span>
      <span>Generated by Data Analyst Agent · vanilla HTML · self-contained</span>
    </div>
    <span id="foot-ts"></span>
  </footer>

</div>

<div id="tooltip" role="tooltip" aria-hidden="true"></div>

<script id="dataset" type="application/json">__DATASET__</script>
<script id="insights" type="application/json">__INSIGHTS__</script>
<script>
"use strict";

// ============================================================
// Data & state
// ============================================================
const DATA = JSON.parse(document.getElementById("dataset").textContent);
const INS  = JSON.parse(document.getElementById("insights").textContent);

const STATE = {
  metric: "revenue",     // revenue | profit | orders | units
  year:   "all",         // all | 2022 | 2023 | 2024
  cats:   new Set(),     // empty = all categories
  drillSub: null,        // currently drilled-down sub-category
  sortCol: "revenue",
  sortDir: -1,           // -1 desc, +1 asc
  search: "",
  highlightSub: null,
};

const METRIC_INFO = {
  revenue: { label: "Revenue",  short: "₹",  unit: "INR",   fmt: fmtINR, name: "net sales" },
  profit:  { label: "Profit",   short: "₹",  unit: "INR",   fmt: fmtINR, name: "net profit" },
  orders:  { label: "Orders",   short: "",   unit: "count", fmt: fmtInt, name: "transactions" },
  units:   { label: "Units",    short: "",   unit: "count", fmt: fmtInt, name: "units sold" },
};

// ============================================================
// Formatters
// ============================================================
function fmtINR(v) {
  if (v == null) return "—";
  const abs = Math.abs(v);
  if (abs >= 1e7) return "₹" + (v / 1e7).toFixed(2) + " Cr";
  if (abs >= 1e5) return "₹" + (v / 1e5).toFixed(2) + " L";
  if (abs >= 1e3) return "₹" + (v / 1e3).toFixed(1) + " K";
  return "₹" + Math.round(v).toLocaleString("en-IN");
}
function fmtInt(v) {
  if (v == null) return "—";
  return Math.round(v).toLocaleString("en-IN");
}
function fmtPct(v, digits=1) { return v.toFixed(digits) + "%"; }
function fmtFloat(v, d=2) { return v == null ? "—" : v.toFixed(d); }

// ============================================================
// Data selectors (apply current filter to the dataset)
// ============================================================
function subList() {
  const key = STATE.year === "all" ? "all" : "y" + STATE.year;
  let rows = DATA.sub_categories[key].slice();
  if (STATE.cats.size > 0) rows = rows.filter(r => STATE.cats.has(r.category));
  return rows;
}

function sortedSubList() {
  const rows = subList().slice();
  const m = STATE.metric;
  // Always re-sort by current metric desc when nothing manually selected
  rows.sort((a, b) => (b[m] || 0) - (a[m] || 0));
  return rows;
}

function topN(n=5) { return sortedSubList().slice(0, n); }

function filteredMonthly() {
  // Sum monthly series for currently-selected sub-categories (after filter)
  const rows = subList();
  const months = DATA.meta.months;
  const out = months.map(m => ({ ym: m, revenue: 0, profit: 0, orders: 0, units: 0 }));
  for (const r of rows) {
    const s = DATA.sub_series[r.sub_category];
    if (!s) continue;
    for (let i = 0; i < months.length; i++) {
      out[i].revenue += s.revenue[i] || 0;
      out[i].profit  += s.profit[i]  || 0;
      out[i].orders  += s.orders[i]  || 0;
      out[i].units   += s.units[i]   || 0;
    }
  }
  if (STATE.year === "all") return out;
  return out.filter(d => d.ym.startsWith(STATE.year));
}

function kpis() {
  const rows = subList();
  const sum = (k) => rows.reduce((a, r) => a + (r[k] || 0), 0);
  const totalRev = sum("revenue");
  const totalProf = sum("profit");
  const totalOrd = sum("orders");
  const totalUnits = sum("units");
  // weighted avg rating + margin
  let wRating = 0, wMargin = 0;
  for (const r of rows) {
    if (r.avg_rating) wRating += r.avg_rating * (r.orders || 0);
    if (r.margin)     wMargin += r.margin * (r.orders || 0);
  }
  const avgRating = totalOrd ? wRating / totalOrd : 0;
  const avgMargin = totalOrd ? wMargin / totalOrd : 0;
  const aov = totalOrd ? totalRev / totalOrd : 0;
  const topShare = rows.length
    ? rows.slice().sort((a,b) => (b[STATE.metric]||0) - (a[STATE.metric]||0))
        .slice(0, 5).reduce((a,r) => a + (r[STATE.metric] || 0), 0) /
      (rows.reduce((a,r) => a + (r[STATE.metric] || 0), 0) || 1) * 100
    : 0;
  return {
    revenue: totalRev, profit: totalProf, orders: totalOrd, units: totalUnits,
    aov, avgMargin, avgRating, topShare,
  };
}

// ============================================================
// Tooltip
// ============================================================
const tt = document.getElementById("tooltip");
function tip(html, x, y) {
  tt.innerHTML = html;
  tt.classList.add("show");
  tt.setAttribute("aria-hidden", "false");
  const pad = 14;
  const rect = tt.getBoundingClientRect();
  let px = x + pad, py = y + pad;
  if (px + rect.width > window.innerWidth - 8) px = x - rect.width - pad;
  if (py + rect.height > window.innerHeight - 8) py = y - rect.height - pad;
  tt.style.left = px + "px";
  tt.style.top  = py + "px";
}
function hideTip() {
  tt.classList.remove("show");
  tt.setAttribute("aria-hidden", "true");
}

// ============================================================
// SVG helpers
// ============================================================
const NS = "http://www.w3.org/2000/svg";
function svgEl(tag, attrs={}, parent) {
  const el = document.createElementNS(NS, tag);
  for (const k in attrs) {
    if (attrs[k] != null) el.setAttribute(k, attrs[k]);
  }
  if (parent) parent.appendChild(el);
  return el;
}
function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); }

// ============================================================
// HERO chart — Top N horizontal bars
// ============================================================
function renderHero() {
  const svg = document.getElementById("hero-chart");
  clear(svg);
  const rows = topN(5);
  if (rows.length === 0) {
    svgEl("text", { x: 20, y: 40, fill: "var(--text-mute)",
      "font-family": "var(--font-mono)", "font-size": 12 }, svg).textContent =
      "No data for this filter combination.";
    return;
  }
  const W = svg.clientWidth || 700, H = 360;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 130, r: 80, t: 14, b: 30 };
  const innerW = W - pad.l - pad.r;
  const innerH = H - pad.t - pad.b;
  const metric = STATE.metric;
  const max = rows.reduce((m, r) => Math.max(m, r[metric] || 0), 0) || 1;
  const total = sortedSubList().reduce((a,r) => a + (r[metric]||0), 0) || 1;
  const barH = innerH / rows.length * 0.62;
  const gap = innerH / rows.length * 0.38;

  // baseline
  svgEl("line", { class: "axis-line", x1: pad.l, y1: pad.t + innerH,
                  x2: pad.l + innerW, y2: pad.t + innerH }, svg);
  // ticks
  for (const f of [0, 0.25, 0.5, 0.75, 1]) {
    const x = pad.l + innerW * f;
    svgEl("line", { class: "grid-line", x1: x, y1: pad.t,
                    x2: x, y2: pad.t + innerH }, svg);
    const label = svgEl("text", { class: "tick-label", x, y: pad.t + innerH + 16,
                                  "text-anchor": "middle" }, svg);
    label.textContent = METRIC_INFO[metric].fmt(max * f);
  }

  rows.forEach((r, i) => {
    const y = pad.t + i * (barH + gap) + gap / 2;
    const w = ((r[metric] || 0) / max) * innerW;
    const share = ((r[metric] || 0) / total) * 100;
    const isHi = STATE.highlightSub === r.sub_category;

    // sub-category name (left)
    const nm = svgEl("text", { class: "bar-name", x: pad.l - 12, y: y + barH/2 + 4,
                               "text-anchor": "end" }, svg);
    nm.textContent = r.sub_category;
    nm.style.fill = isHi ? "var(--gold)" : "var(--text)";

    // bar
    const rect = svgEl("rect", {
      class: "bar" + (STATE.highlightSub && !isHi ? " dim" : ""),
      x: pad.l, y, width: 0, height: barH,
      rx: 2, ry: 2,
    }, svg);
    requestAnimationFrame(() => {
      rect.style.transition = "width 320ms cubic-bezier(.2,.7,.3,1)";
      rect.setAttribute("width", w);
    });

    // value label (right)
    const valLbl = svgEl("text", { class: "bar-label",
      x: pad.l + w + 8, y: y + barH/2 + 4 }, svg);
    valLbl.textContent = METRIC_INFO[metric].fmt(r[metric]);

    // share pill below value
    const sharePill = svgEl("text", { class: "tick-label",
      x: pad.l + w + 8, y: y + barH/2 + 18 }, svg);
    sharePill.textContent = share.toFixed(1) + "%";

    // Hover behaviour
    const hover = (e) => {
      tip(`
        <div class="tt-label">${r.sub_category}</div>
        <div class="tt-row"><span>Category</span><span>${r.category}</span></div>
        <div class="tt-row"><span>Revenue</span><span>${fmtINR(r.revenue)}</span></div>
        <div class="tt-row"><span>Profit</span><span>${fmtINR(r.profit)}</span></div>
        <div class="tt-row"><span>Orders</span><span>${fmtInt(r.orders)}</span></div>
        <div class="tt-row"><span>Units</span><span>${fmtInt(r.units)}</span></div>
        <div class="tt-row"><span>Avg rating</span><span>${fmtFloat(r.avg_rating)}</span></div>
      `, e.clientX, e.clientY);
    };
    rect.addEventListener("mousemove", hover);
    rect.addEventListener("mouseleave", hideTip);
    const click = () => {
      STATE.drillSub = STATE.drillSub === r.sub_category ? null : r.sub_category;
      STATE.highlightSub = STATE.drillSub;
      renderHero();
      renderDrilldown();
      renderTable();
    };
    rect.addEventListener("click", click);
    nm.addEventListener("click", click);
    nm.style.cursor = "pointer";
  });
}

// ============================================================
// DRILLDOWN panel (right side of hero)
// ============================================================
function renderDrilldown() {
  const el = document.getElementById("drilldown");
  const sc = STATE.drillSub;
  if (!sc) {
    // default: KPI explainer
    const top5 = topN(5);
    if (top5.length === 0) { el.innerHTML = ""; return; }
    const leader = top5[0];
    const second = top5[1];
    const gap = leader && second ? leader[STATE.metric] - second[STATE.metric] : 0;
    el.innerHTML = `
      <p class="drill-eyebrow">In focus</p>
      <h3 class="drill-name">${leader.sub_category}</h3>
      <p class="drill-meta">${leader.category} · the current ${METRIC_INFO[STATE.metric].label.toLowerCase()} leader</p>
      <div class="drill-stats">
        <div>
          <div class="drill-stat-label">${METRIC_INFO[STATE.metric].label}</div>
          <div class="drill-stat-value">${METRIC_INFO[STATE.metric].fmt(leader[STATE.metric])}</div>
        </div>
        <div>
          <div class="drill-stat-label">Lead over #2</div>
          <div class="drill-stat-value">${METRIC_INFO[STATE.metric].fmt(gap)}</div>
        </div>
        <div>
          <div class="drill-stat-label">Orders</div>
          <div class="drill-stat-value">${fmtInt(leader.orders)}</div>
        </div>
        <div>
          <div class="drill-stat-label">Avg rating</div>
          <div class="drill-stat-value">${fmtFloat(leader.avg_rating)} <span style="color:var(--text-mute);font-size:11px">/ 5</span></div>
        </div>
      </div>
      <p class="drill-trend-title">Monthly ${METRIC_INFO[STATE.metric].label.toLowerCase()}</p>
      <svg class="drill-trend" id="drill-trend"></svg>
      <p class="drill-hint">Click any bar in the chart to drill down into that sub-category.</p>
    `;
    drawDrillTrend(leader.sub_category);
    return;
  }
  // selected sub-category
  const rec = subList().find(r => r.sub_category === sc) ||
              DATA.sub_categories.all.find(r => r.sub_category === sc);
  if (!rec) { el.innerHTML = ""; return; }
  el.innerHTML = `
    <p class="drill-eyebrow">Drilled-in · click again to clear</p>
    <h3 class="drill-name fade-in">${rec.sub_category}</h3>
    <p class="drill-meta">${rec.category}</p>
    <div class="drill-stats">
      <div>
        <div class="drill-stat-label">Revenue</div>
        <div class="drill-stat-value">${fmtINR(rec.revenue)}</div>
      </div>
      <div>
        <div class="drill-stat-label">Profit</div>
        <div class="drill-stat-value">${fmtINR(rec.profit)}</div>
      </div>
      <div>
        <div class="drill-stat-label">Orders</div>
        <div class="drill-stat-value">${fmtInt(rec.orders)}</div>
      </div>
      <div>
        <div class="drill-stat-label">Margin · Rating</div>
        <div class="drill-stat-value">${fmtFloat(rec.margin, 1)}% · ${fmtFloat(rec.avg_rating)}</div>
      </div>
    </div>
    <p class="drill-trend-title">Monthly ${METRIC_INFO[STATE.metric].label.toLowerCase()}</p>
    <svg class="drill-trend" id="drill-trend"></svg>
    <p class="drill-hint">Tip: Use the metric toggle above to switch the lens.</p>
  `;
  drawDrillTrend(rec.sub_category);
}
function drawDrillTrend(sc) {
  const svg = document.getElementById("drill-trend");
  if (!svg) return;
  clear(svg);
  const series = DATA.sub_series[sc];
  if (!series) return;
  const months = DATA.meta.months;
  const vals = series[STATE.metric];
  const W = svg.clientWidth || 360, H = 100;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 4, r: 4, t: 8, b: 14 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  const max = Math.max(...vals, 1);
  const xs = months.map((_, i) => pad.l + (i / (months.length-1)) * innerW);
  const ys = vals.map(v => pad.t + innerH - (v / max) * innerH);
  // area
  let d = `M${xs[0]},${pad.t + innerH} `;
  xs.forEach((x, i) => { d += `L${x},${ys[i]} `; });
  d += `L${xs[xs.length-1]},${pad.t + innerH} Z`;
  svgEl("path", { class: "area", d }, svg);
  // line
  let dl = `M${xs[0]},${ys[0]}`;
  xs.forEach((x, i) => { if (i>0) dl += ` L${x},${ys[i]}`; });
  svgEl("path", { class: "line", d: dl }, svg);
}

// ============================================================
// TREND chart — interactive with crosshair tooltip
// ============================================================
function renderTrend() {
  const svg = document.getElementById("trend-chart");
  clear(svg);
  const data = filteredMonthly();
  if (data.length === 0) return;
  const W = svg.clientWidth || 1100, H = 280;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 60, r: 24, t: 18, b: 36 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  const m = STATE.metric;
  const vals = data.map(d => d[m]);
  const max = Math.max(...vals, 1) * 1.1;

  // gridlines
  for (const f of [0, 0.25, 0.5, 0.75, 1]) {
    const y = pad.t + innerH - innerH * f;
    svgEl("line", { class: "grid-line", x1: pad.l, y1: y, x2: pad.l + innerW, y2: y }, svg);
    const lb = svgEl("text", { class: "tick-label", x: pad.l - 8, y: y + 4, "text-anchor": "end" }, svg);
    lb.textContent = METRIC_INFO[m].fmt(max * f);
  }

  const xs = data.map((_, i) => pad.l + (i / Math.max(data.length - 1, 1)) * innerW);
  const ys = vals.map(v => pad.t + innerH - (v / max) * innerH);

  // area
  let dArea = `M${xs[0]},${pad.t + innerH} `;
  xs.forEach((x, i) => dArea += `L${x},${ys[i]} `);
  dArea += `L${xs[xs.length-1]},${pad.t + innerH} Z`;
  svgEl("path", { class: "area", d: dArea }, svg);

  // line
  let dLine = `M${xs[0]},${ys[0]}`;
  xs.forEach((x, i) => { if (i > 0) dLine += ` L${x},${ys[i]}`; });
  svgEl("path", { class: "line", d: dLine }, svg);

  // year separators (Jan markers)
  data.forEach((d, i) => {
    if (d.ym.endsWith("-01") && i > 0) {
      const x = xs[i];
      svgEl("line", { x1: x, y1: pad.t, x2: x, y2: pad.t + innerH,
        stroke: "var(--text-mute)", "stroke-width": 1, "stroke-dasharray": "1,4", opacity: 0.35 }, svg);
      const lb = svgEl("text", { class: "axis-label", x: x + 4, y: pad.t + 12 }, svg);
      lb.textContent = d.ym.slice(0, 4);
    }
  });

  // x-axis labels (sparse)
  const xStep = Math.max(1, Math.floor(data.length / 8));
  data.forEach((d, i) => {
    if (i % xStep === 0 || i === data.length - 1) {
      const lb = svgEl("text", { class: "tick-label", x: xs[i], y: pad.t + innerH + 18, "text-anchor": "middle" }, svg);
      lb.textContent = d.ym;
    }
  });

  // dots
  data.forEach((d, i) => {
    svgEl("circle", { cx: xs[i], cy: ys[i], r: 2.6, class: "dot" }, svg);
  });

  // crosshair + hover overlay
  const cx = svgEl("line", { class: "crosshair", id: "trend-cross", x1: 0, y1: pad.t, x2: 0, y2: pad.t + innerH }, svg);
  const overlay = svgEl("rect", {
    x: pad.l, y: pad.t, width: innerW, height: innerH, fill: "transparent",
  }, svg);
  overlay.style.cursor = "crosshair";
  overlay.addEventListener("mousemove", (e) => {
    const rect = svg.getBoundingClientRect();
    const scale = W / rect.width;
    const xPix = (e.clientX - rect.left) * scale;
    // find nearest data point
    let best = 0, bestDx = Infinity;
    for (let i = 0; i < xs.length; i++) {
      const dx = Math.abs(xs[i] - xPix);
      if (dx < bestDx) { bestDx = dx; best = i; }
    }
    const d = data[best];
    cx.setAttribute("x1", xs[best]);
    cx.setAttribute("x2", xs[best]);
    cx.classList.add("show");
    tip(`
      <div class="tt-label">${d.ym}</div>
      <div class="tt-row"><span>Revenue</span><span>${fmtINR(d.revenue)}</span></div>
      <div class="tt-row"><span>Profit</span><span>${fmtINR(d.profit)}</span></div>
      <div class="tt-row"><span>Orders</span><span>${fmtInt(d.orders)}</span></div>
      <div class="tt-row"><span>Units</span><span>${fmtInt(d.units)}</span></div>
    `, e.clientX, e.clientY);
  });
  overlay.addEventListener("mouseleave", () => {
    cx.classList.remove("show");
    hideTip();
  });
}

// ============================================================
// CATEGORY / REGION / CHANNEL — small horizontal-bar cards
// ============================================================
function renderBreakdownChart(svgId, rows, valueKey, nameKey, onClick) {
  const svg = document.getElementById(svgId);
  clear(svg);
  const W = svg.clientWidth || 380, H = 240;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pad = { l: 110, r: 50, t: 10, b: 14 };
  const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
  if (rows.length === 0) return;
  const max = Math.max(...rows.map(r => r[valueKey] || 0)) || 1;
  const total = rows.reduce((a, r) => a + (r[valueKey] || 0), 0) || 1;
  const barH = innerH / rows.length * 0.62;
  const gap = innerH / rows.length * 0.38;
  rows.forEach((r, i) => {
    const y = pad.t + i * (barH + gap) + gap / 2;
    const w = ((r[valueKey] || 0) / max) * innerW;
    const share = ((r[valueKey] || 0) / total * 100).toFixed(1);
    const isActive = onClick && STATE.cats.has(r[nameKey]);
    const lbl = svgEl("text", { class: "bar-name", x: pad.l - 10, y: y + barH/2 + 4, "text-anchor": "end",
      "font-size": 12 }, svg);
    lbl.textContent = r[nameKey];
    if (isActive) lbl.style.fill = "var(--gold)";
    const rect = svgEl("rect", { class: "bar" + (isActive ? "" : (STATE.cats.size && onClick ? " dim" : "")),
      x: pad.l, y, width: 0, height: barH, rx: 2, ry: 2 }, svg);
    requestAnimationFrame(() => {
      rect.style.transition = "width 280ms cubic-bezier(.2,.7,.3,1)";
      rect.setAttribute("width", w);
    });
    const v = svgEl("text", { class: "bar-label", x: pad.l + w + 8, y: y + barH/2 + 4, "font-size": 11 }, svg);
    v.textContent = METRIC_INFO[STATE.metric].fmt(r[valueKey]);
    const s = svgEl("text", { class: "tick-label", x: pad.l + w + 8, y: y + barH/2 + 18 }, svg);
    s.textContent = share + "%";
    const hover = (e) => {
      tip(`<div class="tt-label">${r[nameKey]}</div>
        <div class="tt-row"><span>${METRIC_INFO[STATE.metric].label}</span><span>${METRIC_INFO[STATE.metric].fmt(r[valueKey])}</span></div>
        <div class="tt-row"><span>Share</span><span>${share}%</span></div>`, e.clientX, e.clientY);
    };
    rect.addEventListener("mousemove", hover);
    rect.addEventListener("mouseleave", hideTip);
    if (onClick) {
      rect.addEventListener("click", () => onClick(r[nameKey]));
      lbl.style.cursor = "pointer";
      lbl.addEventListener("click", () => onClick(r[nameKey]));
    }
  });
}

function renderCategories() {
  const m = STATE.metric;
  const rows = DATA.categories.slice().sort((a,b) => (b[m]||0) - (a[m]||0));
  renderBreakdownChart("cat-chart", rows, m, "category", (cat) => {
    if (STATE.cats.has(cat)) STATE.cats.delete(cat); else STATE.cats.add(cat);
    renderAll();
  });
}
function renderRegions() {
  const m = STATE.metric;
  const rows = DATA.regions.slice().sort((a,b) => (b[m]||0) - (a[m]||0));
  renderBreakdownChart("region-chart", rows, m, "region", null);
}
function renderChannels() {
  const m = STATE.metric;
  const rows = DATA.channels.slice().sort((a,b) => (b[m]||0) - (a[m]||0));
  renderBreakdownChart("channel-chart", rows, m, "channel", null);
}

// ============================================================
// KPI grid
// ============================================================
function renderKPIs() {
  const k = kpis();
  const grid = document.getElementById("kpi-grid");
  const yoy23 = DATA.kpis.yoy_23_22_pct;
  const yoy24 = DATA.kpis.yoy_24_23_pct;
  const monthly = filteredMonthly().map(d => d[STATE.metric]);

  const cards = [
    { lbl: "Total Revenue", val: fmtINR(k.revenue),
      sub: `<span class="kpi-delta ${yoy23<0?'neg':''}">${yoy23>0?'↑':'↓'} ${Math.abs(yoy23).toFixed(1)}%</span> YoY 23/22`,
      spark: monthly.map(v => v) },
    { lbl: "Total Profit", val: fmtINR(k.profit),
      sub: `${fmtPct(k.avgMargin)} avg margin`,
      spark: filteredMonthly().map(d => d.profit) },
    { lbl: "Top-5 Share", val: fmtPct(k.topShare),
      sub: `of ${DATA.meta.rows_cleaned} txns · current metric`,
      spark: null },
    { lbl: "Avg Order Value", val: fmtINR(k.aov),
      sub: `${fmtInt(k.orders)} orders`,
      spark: filteredMonthly().map(d => d.orders ? d.revenue / d.orders : 0) },
    { lbl: "Unique Customers", val: fmtInt(DATA.kpis.unique_customers),
      sub: `${(DATA.kpis.total_orders / DATA.kpis.unique_customers).toFixed(1)} orders / cust`,
      spark: null },
    { lbl: "Avg Rating", val: fmtFloat(k.avgRating) + " / 5",
      sub: `${fmtPct(DATA.kpis.return_rate_pct)} return rate`,
      spark: null },
  ];
  grid.innerHTML = "";
  cards.forEach(c => {
    const card = document.createElement("div");
    card.className = "kpi-card";
    card.innerHTML = `
      <p class="kpi-label">${c.lbl}</p>
      <div class="kpi-value">${c.val}</div>
      <div class="kpi-sub">${c.sub}</div>
      ${c.spark ? `<svg class="kpi-spark"></svg>` : ""}
    `;
    grid.appendChild(card);
    if (c.spark) drawSpark(card.querySelector(".kpi-spark"), c.spark);
  });
}

function drawSpark(svg, vals) {
  if (!vals || vals.length === 0) return;
  const W = 140, H = 28;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("preserveAspectRatio", "none");
  const max = Math.max(...vals, 1);
  const min = Math.min(...vals, 0);
  const xs = vals.map((_, i) => (i / Math.max(vals.length - 1, 1)) * W);
  const ys = vals.map(v => H - 2 - ((v - min) / Math.max(max - min, 1)) * (H - 4));
  let d = `M${xs[0]},${ys[0]}`;
  xs.forEach((x, i) => { if (i>0) d += ` L${x},${ys[i]}`; });
  svgEl("path", { d, fill: "none", stroke: "var(--gold)", "stroke-width": 1.4,
    "stroke-linecap": "round", "stroke-linejoin": "round" }, svg);
}

// ============================================================
// RANKING TABLE
// ============================================================
function renderTable() {
  const tbody = document.getElementById("ranking-body");
  tbody.innerHTML = "";
  let rows = subList().slice();
  if (STATE.search) {
    const q = STATE.search.toLowerCase();
    rows = rows.filter(r => r.sub_category.toLowerCase().includes(q) ||
                            r.category.toLowerCase().includes(q));
  }
  const sortCol = STATE.sortCol;
  rows.sort((a, b) => {
    let av = a[sortCol], bv = b[sortCol];
    if (sortCol === "sub_category" || sortCol === "category") {
      return STATE.sortDir * (av < bv ? -1 : av > bv ? 1 : 0);
    }
    if (sortCol === "rank") {
      // by current metric desc
      return (b[STATE.metric] || 0) - (a[STATE.metric] || 0);
    }
    return STATE.sortDir * ((bv || 0) - (av || 0));
  });
  // mark active sort column header
  document.querySelectorAll("#ranking-table th").forEach(th => {
    th.classList.toggle("sorted", th.dataset.sort === sortCol);
    const ind = th.querySelector(".sort-ind");
    if (ind) ind.textContent = STATE.sortDir === -1 ? "↓" : "↑";
  });
  const total = rows.reduce((a,r) => a + (r[STATE.metric]||0), 0) || 1;
  rows.forEach((r, i) => {
    const share = (r[STATE.metric] || 0) / total * 100;
    const tr = document.createElement("tr");
    if (STATE.highlightSub === r.sub_category) tr.classList.add("highlight");
    tr.innerHTML = `
      <td class="num rank">${i + 1}</td>
      <td>${r.sub_category}</td>
      <td><span class="pill" data-cat="${r.category}">${r.category}</span></td>
      <td class="num">${fmtINR(r.revenue)}</td>
      <td class="num">${fmtINR(r.profit)}</td>
      <td class="num">${fmtInt(r.orders)}</td>
      <td class="num">${fmtInt(r.units)}</td>
      <td class="num dim">${fmtFloat(r.margin, 1)}%</td>
      <td class="num dim">${fmtFloat(r.avg_rating)}</td>
      <td>
        <div class="mini-bar-cell">
          <div class="mb-track"><div class="mb-fill" style="width:${share.toFixed(1)}%"></div></div>
          <div class="mb-label">${share.toFixed(1)}%</div>
        </div>
      </td>
    `;
    tr.addEventListener("click", () => {
      STATE.drillSub = STATE.drillSub === r.sub_category ? null : r.sub_category;
      STATE.highlightSub = STATE.drillSub;
      renderHero();
      renderDrilldown();
      renderTable();
    });
    tbody.appendChild(tr);
  });
}

// ============================================================
// INSIGHTS
// ============================================================
function renderInsights() {
  document.getElementById("insights-headline").textContent = INS.headline;
  const grid = document.getElementById("insights-grid");
  grid.innerHTML = "";
  INS.bullets.forEach(b => {
    const c = document.createElement("article");
    c.className = "insight-card";
    c.innerHTML = `<h4 class="insight-title">${b.title}</h4>
                   <p class="insight-body">${b.body}</p>`;
    grid.appendChild(c);
  });
  // method
  document.getElementById("defs-ul").innerHTML = INS.assumptions_surfaced.map(a => `<li>${a}</li>`).join("");
  document.getElementById("hyg-ul").innerHTML  = INS.data_hygiene_notes.map(a => `<li>${a}</li>`).join("");
}

// ============================================================
// CATEGORY CHIPS
// ============================================================
function renderCatChips() {
  const wrap = document.getElementById("cat-chips");
  wrap.innerHTML = "";
  DATA.categories.forEach(c => {
    const b = document.createElement("button");
    b.className = "chip" + (STATE.cats.has(c.category) ? " active" : "");
    b.textContent = c.category;
    b.addEventListener("click", () => {
      if (STATE.cats.has(c.category)) STATE.cats.delete(c.category);
      else STATE.cats.add(c.category);
      renderAll();
    });
    wrap.appendChild(b);
  });
}

// ============================================================
// MASTER RENDER
// ============================================================
function renderAll() {
  // metric name everywhere
  document.querySelectorAll(".metric-name").forEach(el => {
    el.textContent = METRIC_INFO[STATE.metric].label.toLowerCase();
  });
  document.getElementById("hero-metric-name").textContent =
    METRIC_INFO[STATE.metric].label.toLowerCase();
  document.getElementById("hero-metric-name-2").textContent =
    METRIC_INFO[STATE.metric].name;
  document.getElementById("hero-year-name").textContent =
    STATE.year === "all" ? "All years" : STATE.year;
  // lede
  const top5 = topN(5);
  const total = sortedSubList().reduce((a,r) => a + (r[STATE.metric]||0), 0) || 1;
  const share = top5.reduce((a,r) => a + (r[STATE.metric]||0), 0) / total * 100;
  const lede = top5.length === 0
    ? "No data matches the current filters — try clearing one."
    : `${top5[0].sub_category} leads at ${METRIC_INFO[STATE.metric].fmt(top5[0][STATE.metric])}. ` +
      `The top 5 together hold ${share.toFixed(1)}% of total ${METRIC_INFO[STATE.metric].label.toLowerCase()}.`;
  document.getElementById("hero-lede").textContent = lede;
  // tabs / chips active state
  document.querySelectorAll("#metric-tabs .seg-btn").forEach(b => {
    b.classList.toggle("active", b.dataset.metric === STATE.metric);
  });
  document.querySelectorAll("#year-chips .chip").forEach(b => {
    b.classList.toggle("active", b.dataset.year === STATE.year);
  });
  renderCatChips();
  renderKPIs();
  renderHero();
  renderDrilldown();
  renderTrend();
  renderCategories();
  renderRegions();
  renderChannels();
  renderTable();
}

// ============================================================
// EVENT WIRING
// ============================================================
document.getElementById("metric-tabs").addEventListener("click", (e) => {
  const b = e.target.closest("[data-metric]"); if (!b) return;
  STATE.metric = b.dataset.metric;
  STATE.sortCol = STATE.metric;
  STATE.sortDir = -1;
  renderAll();
});
document.getElementById("year-chips").addEventListener("click", (e) => {
  const b = e.target.closest("[data-year]"); if (!b) return;
  STATE.year = b.dataset.year;
  renderAll();
});
document.getElementById("reset-btn").addEventListener("click", () => {
  STATE.metric = "revenue"; STATE.year = "all"; STATE.cats.clear();
  STATE.drillSub = null; STATE.highlightSub = null;
  STATE.sortCol = "revenue"; STATE.sortDir = -1;
  document.getElementById("search").value = ""; STATE.search = "";
  renderAll();
});
document.getElementById("search").addEventListener("input", (e) => {
  STATE.search = e.target.value;
  renderTable();
});
document.querySelectorAll("#ranking-table th").forEach(th => {
  th.addEventListener("click", () => {
    const col = th.dataset.sort; if (!col) return;
    if (STATE.sortCol === col) STATE.sortDir = -STATE.sortDir;
    else { STATE.sortCol = col; STATE.sortDir = -1; }
    renderTable();
  });
});
document.getElementById("theme-toggle").addEventListener("click", () => {
  const cur = document.documentElement.getAttribute("data-theme");
  document.documentElement.setAttribute("data-theme", cur === "dark" ? "light" : "dark");
  renderAll();
});
document.getElementById("print-btn").addEventListener("click", () => window.print());
window.addEventListener("resize", () => { renderAll(); });

// Init meta strip
document.getElementById("meta-rows").textContent =
  Number(DATA.meta.rows_cleaned).toLocaleString("en-IN");
document.getElementById("meta-range").innerHTML =
  `<strong>${DATA.meta.date_range[0]}</strong> → <strong>${DATA.meta.date_range[1]}</strong>`;
document.getElementById("foot-ts").textContent = "__GENERATED__";

renderAll();
</script>
</body>
</html>
"""

# Inject blobs as text children of <script type=application/json> (no escape issues with </script>)
# We do need to escape "</" inside the JSON though to be safe
def js_safe(blob): return blob.replace("</", "<\\/")
out_html = (HTML
            .replace("__DATASET__", js_safe(data_blob))
            .replace("__INSIGHTS__", js_safe(insights_blob))
            .replace("__GENERATED__", generated))

OUT = ROOT / "outputs" / "dashboard.html"
OUT.write_text(out_html, encoding="utf-8")
print(f"# wrote {OUT}  size={OUT.stat().st_size:,} bytes")

# log trace
import json as _json
with (ROOT / "trace.jsonl").open("a", encoding="utf-8") as f:
    f.write(_json.dumps({
        "agent": "report-builder",
        "status": "done",
        "output": "outputs/dashboard.html",
        "rebuild": "v2-interactive",
        "size_bytes": OUT.stat().st_size,
        "ts": datetime.datetime.now(datetime.UTC).isoformat(),
    }) + "\n")
