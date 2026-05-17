"""report-builder phase — assembles outputs/dashboard.html (fully self-contained)."""
import json, datetime, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "dashboard.html"
TRACE = ROOT / "trace.jsonl"

results = json.loads((ROOT / "outputs" / "results.json").read_text(encoding="utf-8"))
charts = json.loads((ROOT / "outputs" / "charts.json").read_text(encoding="utf-8"))
insights = json.loads((ROOT / "outputs" / "insights.json").read_text(encoding="utf-8"))

kpis = results["kpis"]
top5 = results["top5_sub_category_by_revenue"]

def inr_short(v):
    if v >= 1e7: return f"₹{v/1e7:,.2f} Cr"
    if v >= 1e5: return f"₹{v/1e5:,.2f} L"
    if v >= 1e3: return f"₹{v/1e3:,.1f} K"
    return f"₹{v:,.0f}"

def pct(v): return f"{v:.1f}%"
def num(v): return f"{v:,.0f}"

generated_ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

# Build top-5 table rows
top5_rows = "".join(
    f'''<tr>
      <td class="rank">{i+1}</td>
      <td class="name">{html.escape(r["sub_category"])}</td>
      <td class="num">{inr_short(r["revenue"])}</td>
      <td class="num muted">{r["orders"]}</td>
      <td class="num muted">{r["units"]}</td>
      <td class="num">{inr_short(r["profit"])}</td>
      <td class="num muted">{r["avg_rating"]:.2f}</td>
    </tr>'''
    for i, r in enumerate(top5)
)

# Insight bullets
insight_html = "".join(
    f'''<li>
      <span class="bullet-title">{html.escape(b["title"])}</span>
      <span class="bullet-body">{html.escape(b["body"])}</span>
    </li>'''
    for b in insights["bullets"]
)

# Assumptions block
assumptions_html = "".join(
    f"<li>{html.escape(a)}</li>" for a in insights["assumptions_surfaced"]
)
hygiene_html = "".join(
    f"<li>{html.escape(a)}</li>" for a in insights["data_hygiene_notes"]
)

html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RetailSales — Top 5 Products by Revenue</title>
<style>
  *,*::before,*::after {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; background: #0f0f0f; color: #f0ede8;
                font-family: Georgia, 'Times New Roman', serif; line-height: 1.55; }}
  body {{ padding: 0 0 64px; }}
  .page {{ max-width: 1180px; margin: 0 auto; padding: 0 28px; }}

  /* Header */
  header.top {{
    border-bottom: 1px solid #2a2a2a;
    padding: 40px 0 28px;
    margin-bottom: 32px;
    position: relative;
  }}
  header.top::before {{
    content: "";
    position: absolute; left: 0; right: 0; top: 0; height: 3px;
    background: linear-gradient(90deg, transparent, #e8c97e 30%, #e8c97e 70%, transparent);
  }}
  .eyebrow {{ font-family: 'Courier New', monospace; font-size: 11px; letter-spacing: 0.22em;
              color: #e8c97e; text-transform: uppercase; margin: 0 0 14px; }}
  h1 {{ font-size: 38px; margin: 0 0 8px; font-weight: 400; letter-spacing: -0.5px;
        color: #f0ede8; }}
  h1 .accent {{ color: #e8c97e; font-style: italic; }}
  .subtitle {{ font-family: 'Courier New', monospace; font-size: 12px; color: #888580;
               margin: 4px 0 0; }}
  .meta-row {{ display: flex; gap: 26px; flex-wrap: wrap; margin-top: 18px;
               font-family: 'Courier New', monospace; font-size: 11px;
               color: #888580; }}
  .meta-row span strong {{ color: #cfcac3; font-weight: 600; }}

  /* KPI grid */
  .kpis {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px;
           margin: 0 0 40px; }}
  .kpi {{ background: #1a1a1a; border: 1px solid #262626; border-radius: 4px;
          padding: 18px 18px 16px; position: relative; overflow: hidden; }}
  .kpi::before {{ content: ""; position: absolute; left: 0; top: 0; bottom: 0;
                  width: 2px; background: #e8c97e; opacity: 0.55; }}
  .kpi-label {{ font-family: 'Courier New', monospace; font-size: 10px;
                color: #888580; text-transform: uppercase; letter-spacing: 0.14em;
                margin: 0 0 10px; }}
  .kpi-value {{ font-family: 'Courier New', monospace; font-size: 22px; color: #f0ede8;
                font-weight: 600; line-height: 1.1; }}
  .kpi-sub {{ font-family: 'Courier New', monospace; font-size: 10.5px;
              color: #888580; margin-top: 8px; }}
  .kpi-arrow {{ color: #e8c97e; font-style: normal; }}

  /* Section heading */
  h2 {{ font-size: 22px; font-weight: 400; margin: 36px 0 6px;
        color: #f0ede8; letter-spacing: -0.2px; }}
  h2 .num {{ font-family: 'Courier New', monospace; color: #e8c97e; font-size: 18px;
             padding-right: 8px; }}
  h2 + .lede {{ font-size: 13.5px; color: #888580; margin: 0 0 22px;
                font-family: 'Courier New', monospace; max-width: 720px; }}

  /* The hero: top-5 callout */
  .hero {{ display: grid; grid-template-columns: 1.05fr 1fr; gap: 24px;
           background: #141414; border: 1px solid #2a2a2a; border-radius: 4px;
           padding: 24px; margin: 0 0 40px; }}
  .hero .chart-wrap {{ position: relative; }}
  .hero .chart-caption {{ font-family: 'Courier New', monospace; font-size: 11px;
                          color: #888580; margin-top: 6px; padding-left: 4px; }}
  .top5-table {{ width: 100%; border-collapse: collapse;
                 font-family: 'Courier New', monospace; font-size: 12px; }}
  .top5-table th {{ text-align: left; color: #888580; text-transform: uppercase;
                     font-size: 9.5px; letter-spacing: 0.16em; font-weight: 400;
                     padding: 4px 6px 10px; border-bottom: 1px solid #2a2a2a; }}
  .top5-table td {{ padding: 11px 6px; border-bottom: 1px solid #1f1f1f;
                    color: #cfcac3; }}
  .top5-table td.rank {{ color: #e8c97e; font-weight: 700; width: 24px; }}
  .top5-table td.name {{ color: #f0ede8; font-family: Georgia, serif; font-size: 13.5px; }}
  .top5-table td.num {{ text-align: right; }}
  .top5-table td.muted {{ color: #888580; }}
  .top5-table tr:last-child td {{ border-bottom: none; }}

  /* Two-up chart grid */
  .chart-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
                 margin: 0 0 40px; }}
  .chart-card {{ background: #141414; border: 1px solid #2a2a2a; border-radius: 4px;
                 padding: 20px 22px 18px; }}
  .chart-card h3 {{ font-size: 15px; font-weight: 400; margin: 0 0 4px;
                    color: #f0ede8; letter-spacing: -0.1px; }}
  .chart-card .chart-caption {{ font-family: 'Courier New', monospace;
                                font-size: 10.5px; color: #888580; margin: 0 0 14px; }}
  .chart-card svg {{ display: block; width: 100%; height: auto; max-width: 100%; }}

  /* Insights */
  .insights {{ background: #141414; border: 1px solid #2a2a2a; border-radius: 4px;
               padding: 28px 30px; margin: 0 0 40px; }}
  .insights ul {{ list-style: none; padding: 0; margin: 0; }}
  .insights li {{ padding: 14px 0 14px 26px; border-bottom: 1px solid #1f1f1f;
                  position: relative; }}
  .insights li::before {{ content: "›"; position: absolute; left: 0; top: 12px;
                          color: #e8c97e; font-size: 18px; font-family: Georgia, serif; }}
  .insights li:last-child {{ border-bottom: none; }}
  .bullet-title {{ display: block; font-size: 14.5px; color: #f0ede8;
                   margin-bottom: 4px; }}
  .bullet-body {{ display: block; font-size: 13px; color: #cfcac3;
                  font-family: Georgia, serif; line-height: 1.55; }}

  /* Notes */
  .notes {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin: 0 0 40px; }}
  .notes-card {{ background: #141414; border: 1px solid #2a2a2a; border-radius: 4px;
                 padding: 22px 24px; }}
  .notes-card h4 {{ font-family: 'Courier New', monospace; font-size: 10.5px;
                    color: #e8c97e; letter-spacing: 0.18em; text-transform: uppercase;
                    margin: 0 0 12px; font-weight: 400; }}
  .notes-card ul {{ list-style: none; padding: 0; margin: 0; }}
  .notes-card li {{ font-family: 'Courier New', monospace; font-size: 11.5px;
                    color: #aaa6a0; line-height: 1.65; padding: 5px 0 5px 16px;
                    position: relative; }}
  .notes-card li::before {{ content: "—"; position: absolute; left: 0;
                            color: #5a5a5a; }}

  /* Footer */
  footer {{ border-top: 1px solid #2a2a2a; padding-top: 18px; margin-top: 40px;
            font-family: 'Courier New', monospace; font-size: 10.5px;
            color: #6e6c68; display: flex; justify-content: space-between;
            flex-wrap: wrap; gap: 12px; }}

  /* Responsive */
  @media (max-width: 900px) {{
    .kpis {{ grid-template-columns: repeat(2, 1fr); }}
    .hero, .chart-grid, .notes {{ grid-template-columns: 1fr; }}
    h1 {{ font-size: 28px; }}
  }}

  /* Print */
  @media print {{
    html, body {{ background: #fff; color: #000; }}
    .kpi, .hero, .chart-card, .insights, .notes-card {{
      background: #fff; border-color: #ccc; }}
    .kpi-value, h1, .bullet-title, .top5-table td.name {{ color: #111; }}
    .kpi-label, .meta-row, .top5-table th, .chart-caption,
    .notes-card li, .bullet-body, footer {{ color: #444; }}
    .kpi::before, h2 .num, .kpi-arrow, h4, .insights li::before,
    .top5-table td.rank, .eyebrow, h1 .accent {{ color: #b88a1f; }}
    .chart-card svg [stroke="#e8c97e"], svg [fill="#e8c97e"] {{
      stroke: #b88a1f; fill: #b88a1f; }}
  }}
</style>
</head>
<body>
<div class="page">

  <header class="top">
    <p class="eyebrow">Data Analyst Agent · Retail Analytics</p>
    <h1>Top <span class="accent">5</span> products by revenue</h1>
    <p class="subtitle">RetailSales_Dataset_Analyst.xlsx · {kpis['rows']:,} cleaned transactions · {kpis['date_min']} → {kpis['date_max']}</p>
    <div class="meta-row">
      <span>Dataset · <strong>RetailSales_Dataset_Analyst.xlsx</strong></span>
      <span>Source sheet · <strong>Raw_Data</strong></span>
      <span>Generated · <strong>{generated_ts}</strong></span>
    </div>
  </header>

  <section class="kpis" aria-label="Key metrics">
    <div class="kpi">
      <p class="kpi-label">Total revenue</p>
      <div class="kpi-value">{inr_short(kpis['total_revenue'])}</div>
      <div class="kpi-sub">{kpis['rows']:,} orders</div>
    </div>
    <div class="kpi">
      <p class="kpi-label">Top-5 share</p>
      <div class="kpi-value">{pct(results['top5_revenue_share_pct'])} <span class="kpi-arrow">↑</span></div>
      <div class="kpi-sub">of {kpis['n_sub_categories']} sub-categories</div>
    </div>
    <div class="kpi">
      <p class="kpi-label">Avg order value</p>
      <div class="kpi-value">{inr_short(kpis['avg_order_value'])}</div>
      <div class="kpi-sub">per transaction</div>
    </div>
    <div class="kpi">
      <p class="kpi-label">Unique customers</p>
      <div class="kpi-value">{num(kpis['unique_customers'])}</div>
      <div class="kpi-sub">{kpis['rows']/kpis['unique_customers']:.1f} orders / cust</div>
    </div>
    <div class="kpi">
      <p class="kpi-label">Net profit</p>
      <div class="kpi-value">{inr_short(kpis['total_net_profit'])}</div>
      <div class="kpi-sub">{pct(kpis['avg_profit_margin'])} avg margin</div>
    </div>
  </section>

  <h2><span class="num">01</span>The leaders</h2>
  <p class="lede">{html.escape(insights["headline"])}</p>
  <div class="hero">
    <div class="chart-wrap">
      {charts['top5']}
      <p class="chart-caption">Net_Sales summed by Sub_Category · top 5 of {kpis['n_sub_categories']}</p>
    </div>
    <div>
      <table class="top5-table">
        <thead>
          <tr><th>#</th><th>Sub-category</th><th class="num">Revenue</th>
              <th class="num">Orders</th><th class="num">Units</th>
              <th class="num">Profit</th><th class="num">Rating</th></tr>
        </thead>
        <tbody>{top5_rows}</tbody>
      </table>
    </div>
  </div>

  <h2><span class="num">02</span>Context</h2>
  <p class="lede">Where the top 5 sit inside the wider catalogue, geography, and time.</p>
  <div class="chart-grid">
    <div class="chart-card">
      <h3>Revenue by category</h3>
      <p class="chart-caption">7 product categories · Electronics is the clear leader</p>
      {charts['categories']}
    </div>
    <div class="chart-card">
      <h3>Monthly revenue trend</h3>
      <p class="chart-caption">36 months · 2022-01 to 2024-12</p>
      {charts['trend']}
    </div>
    <div class="chart-card">
      <h3>Revenue by region</h3>
      <p class="chart-caption">5 regions across India · spread is narrow</p>
      {charts['regions']}
    </div>
    <div class="chart-card">
      <h3>Revenue by sales channel</h3>
      <p class="chart-caption">5 channels · Online edges ahead, but mix is even</p>
      {charts['channels']}
    </div>
  </div>

  <h2><span class="num">03</span>What the numbers say</h2>
  <p class="lede">Six findings, plain English, no maths required.</p>
  <div class="insights">
    <ul>{insight_html}</ul>
  </div>

  <h2><span class="num">04</span>How we got here</h2>
  <p class="lede">Assumptions made and cleaning steps applied. Surfaced, not silent.</p>
  <div class="notes">
    <div class="notes-card">
      <h4>Definitions used</h4>
      <ul>{assumptions_html}</ul>
    </div>
    <div class="notes-card">
      <h4>Data-quality steps</h4>
      <ul>{hygiene_html}</ul>
    </div>
  </div>

  <footer>
    <span>Generated by Data Analyst Agent</span>
    <span>{generated_ts}</span>
  </footer>

</div>
</body>
</html>
"""

OUT.write_text(html_doc, encoding="utf-8")
print(f"# wrote dashboard : {OUT}  size={OUT.stat().st_size:,} bytes")

with TRACE.open("a", encoding="utf-8") as f:
    f.write(json.dumps({
        "agent": "report-builder", "status": "done",
        "output": "outputs/dashboard.html",
        "size_bytes": OUT.stat().st_size,
        "ts": datetime.datetime.now(datetime.UTC).isoformat(),
    }) + "\n")
