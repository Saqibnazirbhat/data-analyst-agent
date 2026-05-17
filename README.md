# Data Analyst Agent

A general-purpose data analyst agent. You drop a CSV (or multi-sheet Excel) into `data/`, ask a natural-language question, and the agent produces a professional, fully interactive HTML dashboard.

The pipeline is run by an **orchestrator** (Claude Code) that routes work to specialised sub-agents — each with a narrow, well-defined responsibility — and ends with a critique loop before delivering the dashboard.

![Dashboard](reference/dashboard_screenshot.png)

## What's in this repo

This repo is a worked example: a 3-year retail-sales dataset (`data/RetailSales_Dataset_Analyst.xlsx`, 7 sheets, 2 000 raw rows) put through the full pipeline to answer the question **"What are the top 5 products by revenue?"** — and packaged as an interactive Power BI / Inforiver-style dashboard.

### File layout

```
.
├── CLAUDE.md                       12 rules + dashboard spec (orchestrator instructions)
├── .claude/agents/                 Sub-agent role definitions
│   ├── data-engineer.md
│   ├── eda-analyst.md
│   ├── sql-analyst.md
│   ├── viz-builder.md
│   ├── insight-writer.md
│   ├── report-builder.md
│   ├── critic.md
│   ├── defender.md
│   └── judge.md
├── data/
│   ├── RetailSales_Dataset_Analyst.xlsx     Source workbook (7 sheets)
│   ├── clean.parquet                        Cleaned, deduped canonical data (1 941 × 28)
│   └── summaries.parquet                    Pre-agg sheets for cross-validation
├── scripts/                        Each script is one phase of the pipeline
│   ├── data_engineer.py            Phase 1 — clean + dedupe + parquet
│   ├── sql_analyst.py              Phase 2 — aggregations + KPIs
│   ├── build_dataset_v2.py         Phase 3 — per-year / weekday / segment / daily series
│   ├── build_dashboard_v2.py       Phase 4 — Inforiver-style interactive HTML
│   ├── viz_builder.py              (alt) hand-drawn SVG style
│   ├── report_builder.py           (alt) editorial-style HTML
│   ├── critic.py                   Cross-validates numbers + structural checks
│   ├── verify_dashboard.py         Static checks on the rendered HTML
│   └── snapshot.py                 Headless Chromium render → PNG (Playwright)
├── outputs/
│   ├── dashboard.html              ← THE DELIVERABLE — self-contained, ~120 KB
│   ├── dataset.json                All aggregations embedded in the dashboard
│   ├── results.json                Top-5, KPIs, full ranking, monthly, regional, channel
│   ├── insights.json               6 plain-English findings
│   ├── charts.json                 (alt-style) hand-drawn SVG charts
│   └── critic.json                 Critic verdict (approve / block)
├── reference/
│   ├── dashboard_screenshot.png    Final dashboard rendered headlessly — 2024 view
│   └── dashboard_2022.png          Same dashboard switched to 2022 (the "no PY data" state)
└── trace.jsonl                     Per-phase checkpoint log (Rule 10)
```

## The 12 rules (summary)

CLAUDE.md is the authoritative document. The headlines:

1. **Think before acting** — emit a PLAN block before any sub-agent runs.
2. **Simplicity first** — call the minimum number of sub-agents needed.
3. **Surgical changes** — patch only the gap, don't rebuild the pipeline for a follow-up.
4. **Goal-driven execution** — every task has a done-condition; max 5 self-correction loops.
5. **Model is for judgment** — deterministic work (clean, aggregate, chart) runs as code.
6. **Token budgets** — over 500 rows? Pass schema + summary + 3-row sample only.
7. **Surface conflicts** — if the query and data don't match, stop and present options.
8. **Read before you write** — always discovery pass first.
9. **Tests verify intent** — semantic checks on every sub-agent output.
10. **Checkpoint after every step** — append to `trace.jsonl`.
11. **Match conventions** — `snake_case` columns, established palette, etc.
12. **Fail loud** — never deliver a partial result silently.

## What the dashboard does

`outputs/dashboard.html` is the deliverable. **Open it directly in any browser** — no server, no build step, no external resources.

**Layout** (matches the Inforiver / Power BI reference):
- Left-rail navigation
- Stylised "**R**etail Sales Performance" serif title + action-icon row
- Year tabs (2022 · 2023 · 2024)
- 4 KPI cards (Sales · Profit · Orders · Return Orders), each with:
  - Big bold number + PY (prior-year) comparison with ▲/▼ delta
  - Embedded mini bar chart (months, with dashed avg line)
  - Weekday bubble row
  - Return Orders card has a donut instead of bars/bubbles
- Tabbed daily time chart (Sales / Profit / Order / Return)
- Right rail with three question-titled panels:
  - *Sales | Segment* — **waterfall** chart
  - *Sales | Category* — **lollipop** chart
  - *Sales | Region* — **diverging bars** with green/red YoY delta segments

**Interactivity:**
- Switching years re-renders every chart, KPI, and PY delta
- Metric tabs on the time chart (Sales / Profit / Order / Return)
- Hover tooltips on every bar, dot, lollipop, segment
- Crosshair + per-day tooltip on the time chart
- Browser print works via the print button

## How to run

### Prerequisites

- Python 3.11+ (tested on 3.14)
- `pandas`, `pyarrow`, `openpyxl`
- `playwright` (optional — for headless screenshots)

```bash
pip install pandas pyarrow openpyxl playwright
python -m playwright install chromium   # only if you want screenshots
```

### Reproduce the pipeline from scratch

```bash
# Phase 1 — load all sheets from xlsx, dedupe, fix dtypes, write clean.parquet
python scripts/data_engineer.py

# Phase 2 — aggregations + KPIs → outputs/results.json
python scripts/sql_analyst.py

# Phase 3 — extended dataset with weekday/month/segment/daily/PY → outputs/dataset.json
python scripts/build_dataset_v2.py

# Phase 4 — build the dashboard → outputs/dashboard.html
python scripts/build_dashboard_v2.py

# Phase 5 — critique (cross-validate numbers, check artifact integrity)
python scripts/critic.py
python scripts/verify_dashboard.py

# Optional — headless screenshot for visual QA
python scripts/snapshot.py
```

Then open `outputs/dashboard.html` in any browser.

### Run with a different CSV / XLSX

1. Replace `data/RetailSales_Dataset_Analyst.xlsx` with your file
2. Adjust column names in `scripts/data_engineer.py` if your schema differs
3. Re-run the pipeline above

The `.claude/agents/*.md` role files describe how a different orchestrator would route work for a brand-new question — they're the contract each phase honours.

## Tech notes

- **Single-file dashboard** — `outputs/dashboard.html` is ~120 KB with the entire dataset (`outputs/dataset.json`, ~75 KB minified) embedded as a `<script type="application/json">`. No CDN dependencies, no fetch calls, no build step.
- **Charts** — all SVG, drawn at runtime by vanilla JS from the embedded dataset. Hover tooltips, crosshairs, animated transitions on year/metric switch.
- **Two themes** — earlier versions had a dark "editorial" theme; the current version is the light "BI" theme that matches the Inforiver reference. The hand-drawn-SVG variant is preserved in `scripts/viz_builder.py` + `scripts/report_builder.py`.
- **Data quality** — the source has known issues (~10% duplicate order IDs, negative shipping costs, ~3% missing ratings). All handled in phase 1 with explicit logging to `trace.jsonl`. Cross-validation against the pre-aggregated `Category_Channel` sheet matches within 2.89% — exactly the dedupe ratio (59/2 000), which validates the cleaning step.

## License

This is a portfolio / demo project. The retail-sales dataset is synthetic.
