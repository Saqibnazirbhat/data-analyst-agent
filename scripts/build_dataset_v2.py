"""Extended dataset for BI-style dashboard:
- KPIs per year + prior-year deltas
- by-weekday × metric × year (7 buckets)
- by-month  × metric × year (12 buckets)
- by-segment per year (waterfall)
- by-category per year (lollipop)
- by-region per year (diverging bars with delta vs PY)
- daily time series per metric per year (area chart)
"""
import json, datetime, pathlib
import pandas as pd
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
df = pd.read_parquet(ROOT / "data" / "clean.parquet")
df["weekday_num"] = df["order_date"].dt.weekday  # Mon=0
WEEKDAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTH_NAMES = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

METRICS = ["sales", "profit", "orders", "returns"]
def per_metric(d):
    return {
        "sales":   float(d["net_sales"].sum()),
        "profit":  float(d["net_profit"].sum()),
        "orders":  int(len(d)),
        "returns": int(d["return_flag"].sum()),
    }

YEARS = sorted(df["year"].unique().astype(int).tolist())

# Daily series per year, per metric
def daily(d):
    g = (d.groupby("order_date")
           .agg(sales=("net_sales", "sum"),
                profit=("net_profit", "sum"),
                orders=("__n__", "sum") if "__n__" in d else ("net_sales", "size"),
                returns=("return_flag", "sum"))
           .reset_index()
           .sort_values("order_date"))
    return {
        "dates":   [d.strftime("%Y-%m-%d") for d in g["order_date"]],
        "sales":   [float(round(x, 2)) for x in g["sales"]],
        "profit":  [float(round(x, 2)) for x in g["profit"]],
        "orders":  [int(x) for x in g["orders"]],
        "returns": [int(x) for x in g["returns"]],
    }

def by_weekday(d):
    out = {m: [0]*7 for m in METRICS}
    for w in range(7):
        sub = d[d["weekday_num"] == w]
        m = per_metric(sub)
        for k in METRICS: out[k][w] = m[k]
    return out

def by_month_of_year(d):
    out = {m: [0]*12 for m in METRICS}
    for mo in range(1, 13):
        sub = d[d["month"] == mo]
        m = per_metric(sub)
        for k in METRICS: out[k][mo-1] = m[k]
    return out

def by_segment(d):
    g = d.groupby("customer_segment", as_index=False).agg(
        sales=("net_sales", "sum"),
        profit=("net_profit", "sum"),
        orders=("order_id", "size"),
        returns=("return_flag", "sum"),
    ).sort_values("sales", ascending=False).reset_index(drop=True)
    return g.to_dict(orient="records")

def by_category(d):
    g = d.groupby("category", as_index=False).agg(
        sales=("net_sales", "sum"),
        profit=("net_profit", "sum"),
        orders=("order_id", "size"),
        returns=("return_flag", "sum"),
    ).sort_values("sales", ascending=False).reset_index(drop=True)
    return g.to_dict(orient="records")

def by_region(d):
    g = d.groupby("region", as_index=False).agg(
        sales=("net_sales", "sum"),
        profit=("net_profit", "sum"),
        orders=("order_id", "size"),
        returns=("return_flag", "sum"),
    ).sort_values("sales", ascending=False).reset_index(drop=True)
    return g.to_dict(orient="records")

# Build per-year buckets including a synthetic "all" year
years_data = {}
for y in YEARS:
    d = df[df["year"] == y].copy()
    years_data[str(y)] = {
        "kpi":         per_metric(d),
        "weekday":     by_weekday(d),
        "month":       by_month_of_year(d),
        "segment":     by_segment(d),
        "category":    by_category(d),
        "region":      by_region(d),
        "daily":       daily(d),
        "return_rate": float(d["return_flag"].mean() * 100) if len(d) else 0,
    }
# All-years roll-up
years_data["all"] = {
    "kpi":         per_metric(df),
    "weekday":     by_weekday(df),
    "month":       by_month_of_year(df),
    "segment":     by_segment(df),
    "category":    by_category(df),
    "region":      by_region(df),
    "daily":       daily(df),
    "return_rate": float(df["return_flag"].mean() * 100),
}

# Prior-year deltas — for each year, compute delta vs (year - 1)
def delta(cur, prev):
    if not prev: return None
    return (cur - prev) / prev * 100 if prev != 0 else None

py_deltas = {}
for y in YEARS:
    py = y - 1
    if py in YEARS:
        cur_kpi = years_data[str(y)]["kpi"]
        prev_kpi = years_data[str(py)]["kpi"]
        py_deltas[str(y)] = {
            "py": py,
            "sales":   {"prev": prev_kpi["sales"],   "delta_pct": delta(cur_kpi["sales"],   prev_kpi["sales"])},
            "profit":  {"prev": prev_kpi["profit"],  "delta_pct": delta(cur_kpi["profit"],  prev_kpi["profit"])},
            "orders":  {"prev": prev_kpi["orders"],  "delta_pct": delta(cur_kpi["orders"],  prev_kpi["orders"])},
            "returns": {"prev": prev_kpi["returns"], "delta_pct": delta(cur_kpi["returns"], prev_kpi["returns"])},
        }
        # Per-region PY delta in absolute terms — for the diverging-bars chart
        prev_reg = {r["region"]: r["sales"] for r in years_data[str(py)]["region"]}
        for r in years_data[str(y)]["region"]:
            r["py_sales"] = prev_reg.get(r["region"], 0)
            r["delta_abs"] = r["sales"] - r["py_sales"]
        # Per-segment PY delta absolute
        prev_seg = {r["customer_segment"]: r["sales"] for r in years_data[str(py)]["segment"]}
        for r in years_data[str(y)]["segment"]:
            r["py_sales"] = prev_seg.get(r["customer_segment"], 0)
            r["delta_abs"] = r["sales"] - r["py_sales"]
        # Per-category PY delta absolute
        prev_cat = {r["category"]: r["sales"] for r in years_data[str(py)]["category"]}
        for r in years_data[str(y)]["category"]:
            r["py_sales"] = prev_cat.get(r["category"], 0)
            r["delta_abs"] = r["sales"] - r["py_sales"]
    else:
        py_deltas[str(y)] = None

OUT = ROOT / "outputs" / "dataset.json"
out = {
    "meta": {
        "source_file":   "data/RetailSales_Dataset_Analyst.xlsx",
        "source_sheet":  "Raw_Data",
        "rows_cleaned":  int(len(df)),
        "rows_raw":      2000,
        "duplicates_dropped": 59,
        "generated_at":  datetime.datetime.now().isoformat(timespec="seconds"),
        "date_range":    [str(df["order_date"].min().date()), str(df["order_date"].max().date())],
        "years":         YEARS,
        "weekday_names": WEEKDAY_NAMES,
        "month_names":   MONTH_NAMES,
    },
    "years":     years_data,
    "py_deltas": py_deltas,
}

OUT.write_text(json.dumps(out, default=str, separators=(",", ":")), encoding="utf-8")
print(f"# wrote {OUT}  size={OUT.stat().st_size:,} bytes")
print(f"# years : {YEARS}  +all")
for y in [*map(str, YEARS), "all"]:
    k = years_data[y]["kpi"]
    n_daily = len(years_data[y]["daily"]["dates"])
    print(f"#   {y}: sales=₹{k['sales']:,.0f}  profit=₹{k['profit']:,.0f}  "
          f"orders={k['orders']:,}  returns={k['returns']}  daily_pts={n_daily}")
print(f"# PY deltas computed for : {[y for y, v in py_deltas.items() if v is not None]}")
