"""verify_dashboard — static checks for the v2 interactive dashboard."""
import json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
html = (ROOT / "outputs" / "dashboard.html").read_text(encoding="utf-8")
issues = []

# 1. Embedded JSON must round-trip
def extract_json_script(html, sid):
    m = re.search(rf'<script id="{sid}" type="application/json">(.*?)</script>', html, re.DOTALL)
    if not m: return None
    return m.group(1)

ds_raw = extract_json_script(html, "dataset")
ins_raw = extract_json_script(html, "insights")
for label, raw in (("dataset", ds_raw), ("insights", ins_raw)):
    if raw is None:
        issues.append(("HIGH", f"missing embedded script #{label}"))
        continue
    # un-escape the </ we replaced in js_safe
    unescaped = raw.replace("<\\/", "</")
    try:
        obj = json.loads(unescaped)
        print(f"# OK  embedded {label} parses ({len(unescaped):,} chars)")
    except json.JSONDecodeError as e:
        issues.append(("HIGH", f"#{label} JSON parse error: {e}"))

# 2. Structural sanity — every section/control wired
must = [
    ("masthead h1",            "<h1>"),
    ("metric tabs",            'id="metric-tabs"'),
    ("year chips",             'id="year-chips"'),
    ("category chips holder",  'id="cat-chips"'),
    ("reset button",           'id="reset-btn"'),
    ("KPI grid",               'id="kpi-grid"'),
    ("hero chart",             'id="hero-chart"'),
    ("drilldown",              'id="drilldown"'),
    ("trend chart",            'id="trend-chart"'),
    ("category chart",         'id="cat-chart"'),
    ("region chart",           'id="region-chart"'),
    ("channel chart",          'id="channel-chart"'),
    ("ranking table body",     'id="ranking-body"'),
    ("search box",             'id="search"'),
    ("theme toggle",           'id="theme-toggle"'),
    ("print button",           'id="print-btn"'),
    ("insights grid",          'id="insights-grid"'),
    ("methodology details",    "<details class=\"method\""),
    ("tooltip div",            'id="tooltip"'),
    ("foot timestamp",         'id="foot-ts"'),
]
for label, needle in must:
    if needle in html:
        print(f"# OK  {label}")
    else:
        issues.append(("HIGH", f"missing: {label}  needle={needle!r}"))

# 3. JS function presence
fns = ["renderHero", "renderDrilldown", "renderTrend", "renderCategories",
       "renderRegions", "renderChannels", "renderKPIs", "renderTable",
       "renderInsights", "renderAll", "fmtINR", "fmtInt"]
for fn in fns:
    if f"function {fn}" in html:
        print(f"# OK  fn defined: {fn}")
    else:
        issues.append(("HIGH", f"missing function: {fn}"))

# 4. Theme tokens present
for tok in ["--bg", "--surface", "--gold", "--text", '[data-theme="light"]']:
    if tok in html:
        print(f"# OK  theme token: {tok}")
    else:
        issues.append(("MEDIUM", f"theme token missing: {tok}"))

# 5. Self-contained (no http/https external resources)
ext = re.findall(r'(?:href|src)=["\']https?://[^"\']+', html)
if ext:
    issues.append(("HIGH", f"external resources referenced: {ext[:3]}"))
else:
    print("# OK  no external resources (fully self-contained)")

# 6. Print stylesheet preserved
if "@media print" in html:
    print("# OK  print stylesheet present")
else:
    issues.append(("LOW", "print stylesheet missing"))

# 7. Responsive
if "@media (max-width:" in html:
    print("# OK  responsive @media rules present")

print(f"\n# size : {len(html):,} bytes")
print(f"# total issues : {len(issues)}")
for sev, msg in issues:
    print(f"# [{sev}] {msg}")
