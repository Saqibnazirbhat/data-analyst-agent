"""Precompute every aggregation the interactive dashboard might need, write outputs/dataset.json."""
import json, datetime, pathlib
import pandas as pd
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
df = pd.read_parquet(ROOT / "data" / "clean.parquet")

df["ym"] = df["order_date"].dt.to_period("M").dt.to_timestamp().dt.strftime("%Y-%m")

# Per-row contribution columns
df["__orders__"] = 1  # one order per row (dedup already enforced)

# --- Sub-category level: revenue + profit + orders + units + rating + parent
def agg_sub(d):
    g = (d.groupby("sub_category", as_index=False)
           .agg(category=("category", "first"),
                revenue=("net_sales", "sum"),
                profit=("net_profit", "sum"),
                orders=("__orders__", "sum"),
                units=("quantity", "sum"),
                avg_rating=("customer_rating", "mean"),
                margin=("profit_margin", "mean"))
           .sort_values("revenue", ascending=False)
           .reset_index(drop=True))
    g["avg_rating"] = g["avg_rating"].round(2)
    g["margin"] = g["margin"].round(2)
    return g

sub_all = agg_sub(df)
sub_2022 = agg_sub(df[df["year"] == 2022])
sub_2023 = agg_sub(df[df["year"] == 2023])
sub_2024 = agg_sub(df[df["year"] == 2024])

# --- Monthly series per sub-category (sparse — only months with data)
sub_monthly = (df.groupby(["sub_category", "ym"], as_index=False)
                 .agg(revenue=("net_sales", "sum"),
                      profit=("net_profit", "sum"),
                      orders=("__orders__", "sum"),
                      units=("quantity", "sum")))

# Pivot to dict of dicts keyed by sub_category
months_idx = sorted(df["ym"].unique())
sub_series = {}
for sc, g in sub_monthly.groupby("sub_category"):
    s = g.drop(columns=["sub_category"]).set_index("ym").reindex(months_idx, fill_value=0)
    sub_series[sc] = {
        "revenue": [float(round(x, 2)) for x in s["revenue"].tolist()],
        "profit":  [float(round(x, 2)) for x in s["profit"].tolist()],
        "orders":  [int(x) for x in s["orders"].tolist()],
        "units":   [int(x) for x in s["units"].tolist()],
    }

# --- Per-category breakdown (for chips & filtering)
cat_all = (df.groupby("category", as_index=False)
             .agg(revenue=("net_sales", "sum"),
                  profit=("net_profit", "sum"),
                  orders=("__orders__", "sum"),
                  units=("quantity", "sum"))
             .sort_values("revenue", ascending=False)
             .reset_index(drop=True))

# --- Region breakdown
region = (df.groupby("region", as_index=False)
            .agg(revenue=("net_sales", "sum"),
                 profit=("net_profit", "sum"),
                 orders=("__orders__", "sum"))
            .sort_values("revenue", ascending=False)
            .reset_index(drop=True))

# --- Channel breakdown
channel = (df.groupby("channel", as_index=False)
             .agg(revenue=("net_sales", "sum"),
                  profit=("net_profit", "sum"),
                  orders=("__orders__", "sum"))
             .sort_values("revenue", ascending=False)
             .reset_index(drop=True))

# --- Customer segment breakdown (bonus)
segment = (df.groupby("customer_segment", as_index=False)
             .agg(revenue=("net_sales", "sum"),
                  profit=("net_profit", "sum"),
                  orders=("__orders__", "sum"))
             .sort_values("revenue", ascending=False)
             .reset_index(drop=True))

# --- Monthly totals (across all data)
monthly_total = (df.groupby("ym", as_index=False)
                   .agg(revenue=("net_sales", "sum"),
                        profit=("net_profit", "sum"),
                        orders=("__orders__", "sum"),
                        units=("quantity", "sum"))
                   .sort_values("ym")
                   .reset_index(drop=True))

# --- Headline KPIs
kpis = {
    "total_revenue": float(df["net_sales"].sum()),
    "total_profit": float(df["net_profit"].sum()),
    "total_orders": int(len(df)),
    "total_units": int(df["quantity"].sum()),
    "unique_customers": int(df["customer_id"].nunique()),
    "avg_order_value": float(df["net_sales"].mean()),
    "avg_margin_pct": float(df["profit_margin"].mean()),
    "avg_rating": float(df["customer_rating"].mean()),
    "return_rate_pct": float(df["return_flag"].mean() * 100),
    "n_sub_categories": int(df["sub_category"].nunique()),
    "n_categories": int(df["category"].nunique()),
    "date_min": str(df["order_date"].min().date()),
    "date_max": str(df["order_date"].max().date()),
}

# YoY for total revenue (deltas for KPI cards)
yearly = df.groupby("year")["net_sales"].sum()
kpis["revenue_2022"] = float(yearly.get(2022, 0))
kpis["revenue_2023"] = float(yearly.get(2023, 0))
kpis["revenue_2024"] = float(yearly.get(2024, 0))
kpis["yoy_23_22_pct"] = (kpis["revenue_2023"] / kpis["revenue_2022"] - 1) * 100 if kpis["revenue_2022"] else 0
kpis["yoy_24_23_pct"] = (kpis["revenue_2024"] / kpis["revenue_2023"] - 1) * 100 if kpis["revenue_2023"] else 0

# Top-5 share by metric
def share_top5(g, col):
    s = g[col].sort_values(ascending=False).values
    return float(s[:5].sum() / s.sum() * 100) if s.sum() else 0
shares = {
    "revenue": share_top5(sub_all, "revenue"),
    "profit":  share_top5(sub_all, "profit"),
    "orders":  share_top5(sub_all, "orders"),
    "units":   share_top5(sub_all, "units"),
}

dataset = {
    "meta": {
        "source_file": "data/RetailSales_Dataset_Analyst.xlsx",
        "source_sheet": "Raw_Data",
        "rows_cleaned": int(len(df)),
        "rows_raw": 2000,
        "duplicates_dropped": 59,
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "date_range": [kpis["date_min"], kpis["date_max"]],
        "months": months_idx,
    },
    "kpis": kpis,
    "shares_top5": shares,
    "sub_categories": {
        "all":   sub_all.to_dict(orient="records"),
        "y2022": sub_2022.to_dict(orient="records"),
        "y2023": sub_2023.to_dict(orient="records"),
        "y2024": sub_2024.to_dict(orient="records"),
    },
    "sub_series": sub_series,
    "categories":  cat_all.to_dict(orient="records"),
    "regions":     region.to_dict(orient="records"),
    "channels":    channel.to_dict(orient="records"),
    "segments":    segment.to_dict(orient="records"),
    "monthly":     monthly_total.to_dict(orient="records"),
}

OUT = ROOT / "outputs" / "dataset.json"
OUT.write_text(json.dumps(dataset, default=str), encoding="utf-8")
print(f"# wrote {OUT}  size={OUT.stat().st_size:,} bytes")
print(f"# sub-categories : {len(sub_all)}")
print(f"# months         : {len(months_idx)} ({months_idx[0]} → {months_idx[-1]})")
print(f"# categories     : {len(cat_all)}")
print(f"# regions        : {len(region)}")
print(f"# channels       : {len(channel)}")
print(f"# segments       : {len(segment)}")
