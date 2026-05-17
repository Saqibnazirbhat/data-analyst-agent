"""sql-analyst phase — aggregations for the dashboard."""
import json, datetime, pathlib
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "clean.parquet"
OUT = ROOT / "outputs" / "results.json"
TRACE = ROOT / "trace.jsonl"

df = pd.read_parquet(SRC)
assert (df["net_sales"] >= 0).all(), "net_sales has negatives"
assert df["order_date"].notna().all(), "order_date has nulls"

# Top 5 products (Sub_Category) by Net_Sales — THE primary answer
top5 = (df.groupby("sub_category", as_index=False)
          .agg(revenue=("net_sales", "sum"),
               orders=("order_id", "nunique"),
               units=("quantity", "sum"),
               profit=("net_profit", "sum"),
               avg_rating=("customer_rating", "mean"))
          .sort_values("revenue", ascending=False)
          .head(5)
          .reset_index(drop=True))

# Full ranking — useful for sense-checking
full_rank = (df.groupby("sub_category", as_index=False)["net_sales"].sum()
               .sort_values("net_sales", ascending=False).reset_index(drop=True))
total_revenue = float(df["net_sales"].sum())
top5_share = float(top5["revenue"].sum() / total_revenue * 100)

# KPI row
kpis = {
    "total_revenue": total_revenue,
    "total_orders": int(df["order_id"].nunique()),
    "unique_customers": int(df["customer_id"].nunique()),
    "avg_order_value": float(df["net_sales"].mean()),
    "total_net_profit": float(df["net_profit"].sum()),
    "avg_profit_margin": float(df["profit_margin"].mean()),
    "date_min": str(df["order_date"].min().date()),
    "date_max": str(df["order_date"].max().date()),
    "rows": int(len(df)),
    "n_sub_categories": int(df["sub_category"].nunique()),
}

# Category breakdown (context chart)
cat = (df.groupby("category", as_index=False)["net_sales"].sum()
         .sort_values("net_sales", ascending=False).reset_index(drop=True))

# Monthly trend (context chart)
trend = (df.assign(ym=df["order_date"].dt.to_period("M").dt.to_timestamp())
           .groupby("ym", as_index=False)["net_sales"].sum()
           .sort_values("ym").reset_index(drop=True))
trend["ym"] = trend["ym"].dt.strftime("%Y-%m")

# Region breakdown (bonus context)
region = (df.groupby("region", as_index=False)
            .agg(revenue=("net_sales", "sum"), orders=("order_id", "nunique"))
            .sort_values("revenue", ascending=False).reset_index(drop=True))

# Channel split (bonus)
channel = (df.groupby("channel", as_index=False)["net_sales"].sum()
             .sort_values("net_sales", ascending=False).reset_index(drop=True))

results = {
    "top5_sub_category_by_revenue": top5.to_dict(orient="records"),
    "top5_revenue_share_pct": round(top5_share, 1),
    "full_sub_category_ranking": full_rank.head(20).to_dict(orient="records"),
    "kpis": kpis,
    "category_breakdown": cat.to_dict(orient="records"),
    "monthly_trend": trend.to_dict(orient="records"),
    "region_breakdown": region.to_dict(orient="records"),
    "channel_breakdown": channel.to_dict(orient="records"),
    "definitions": {
        "product": "Sub_Category — most granular product-level field (no Product_Name in source)",
        "revenue": "Net_Sales — Gross_Sales minus Discount_Amount, before COGS",
    },
}

OUT.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")

print("\n# TOP 5 PRODUCTS (Sub_Category) BY REVENUE")
print(top5.to_string(index=False))
print(f"\n# Top-5 share of total revenue : {top5_share:.1f}%")
print(f"# Total revenue                : INR {total_revenue:,.0f}")
print(f"# Date range                   : {kpis['date_min']} to {kpis['date_max']}")
print(f"# wrote                        : {OUT}")

with TRACE.open("a", encoding="utf-8") as f:
    f.write(json.dumps({
        "agent": "sql-analyst", "status": "done",
        "output": "outputs/results.json",
        "top5_revenue": [(r["sub_category"], r["revenue"]) for r in top5.to_dict(orient="records")],
        "ts": datetime.datetime.now(datetime.UTC).isoformat(),
    }) + "\n")
