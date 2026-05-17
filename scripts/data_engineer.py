"""data-engineer phase — reads all sheets, uses Raw_Data as canonical, cleans, writes clean.parquet.

The xlsx contains 7 sheets with different grains:
  - Raw_Data            : 2000 transaction rows (the source-of-truth)
  - Region_Summary      : pre-aggregated by region
  - Category_Channel    : pre-aggregated by category x channel
  - Monthly_Trend       : pre-aggregated by month
  - Sales_Rep_Performance: pre-aggregated by rep
  - Data_Dictionary     : schema metadata
  - Analyst_Tasks       : task list

"Combine into one DataFrame" cannot mean naive concat — the schemas don't align.
Decision: use Raw_Data; keep pre-agg sheets as cross-reference for downstream validation.
"""
import json, datetime, pathlib, re
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "RetailSales_Dataset_Analyst.xlsx"
OUT = ROOT / "data" / "clean.parquet"
SUMMARIES = ROOT / "data" / "summaries.parquet"
TRACE = ROOT / "trace.jsonl"

def snake(s):
    s = re.sub(r"[^0-9A-Za-z]+", "_", str(s)).strip("_").lower()
    return re.sub(r"_+", "_", s) or "col"

if not SRC.exists():
    raise SystemExit(f"FAIL: source not found: {SRC}")

xl = pd.ExcelFile(SRC)
sheets = {name: xl.parse(name) for name in xl.sheet_names}
print(f"# SHEETS : {list(sheets)}")
for name, df in sheets.items():
    print(f"#   {name:<24} shape={df.shape}")

if "Raw_Data" not in sheets:
    raise SystemExit("FAIL: Raw_Data sheet missing")

raw = sheets["Raw_Data"].copy()
raw.columns = [snake(c) for c in raw.columns]

print("\n# DISCOVERY (Raw_Data only — canonical transaction grain)")
print(f"# shape       : {raw.shape}")
print(f"# columns     : {list(raw.columns)}")
print(f"# dtypes      : {dict(raw.dtypes.astype(str))}")
print(f"# null_counts : {raw.isna().sum().to_dict()}")
print("# sample      :")
print(raw.head(3).to_string())

# Parse date columns
for c in [col for col in raw.columns if "date" in col]:
    parsed = pd.to_datetime(raw[c], errors="coerce")
    n_failed = int(parsed.isna().sum() - raw[c].isna().sum())
    print(f"# date_parse  : {c}  newly_null={n_failed}")
    raw[c] = parsed

# Coerce numeric-looking object columns (defensive — most already numeric)
numeric_hints = ("price", "sales", "cost", "profit", "discount", "rating", "quantity",
                 "days", "year", "month", "quarter", "flag", "margin")
for c in raw.columns:
    if any(h in c for h in numeric_hints) and raw[c].dtype == "object":
        raw[c] = pd.to_numeric(raw[c], errors="coerce")

# Trim strings
for c in raw.select_dtypes(include=["object", "string"]).columns:
    raw[c] = raw[c].astype("string").str.strip()

# 1. Drop duplicate order_ids (~10% expected per schema notes)
before = len(raw)
if "order_id" in raw.columns:
    raw = raw.drop_duplicates(subset=["order_id"], keep="first").reset_index(drop=True)
dup_dropped = before - len(raw)

# 2. Fix negative shipping costs (data-entry errors per schema notes)
neg_ship = 0
if "shipping_cost" in raw.columns:
    neg_ship = int((raw["shipping_cost"] < 0).sum())
    raw.loc[raw["shipping_cost"] < 0, "shipping_cost"] = raw["shipping_cost"].abs()

# 3. Quantity outliers: flag, do not drop (legit wholesale possible)
qty_outliers = int((raw["quantity"] > 50).sum()) if "quantity" in raw.columns else 0

# 4. Customer rating ~3% missing: leave as NaN (Rule 9 — don't silently fill)
rating_missing = int(raw["customer_rating"].isna().sum()) if "customer_rating" in raw.columns else 0

# Semantic checks
assert raw.columns.is_unique, "duplicate column names"
required = ["order_id", "order_date", "sub_category", "category", "net_sales", "quantity", "unit_price"]
missing = [c for c in required if c not in raw.columns]
if missing:
    raise SystemExit(f"FAIL: required columns missing: {missing}")
all_null = [c for c in raw.columns if raw[c].isna().all()]
if all_null:
    raise SystemExit(f"FAIL: 100%-null columns after cleaning: {all_null}")

# Write canonical parquet
raw.to_parquet(OUT, engine="pyarrow", index=False)
print(f"\n# wrote canonical : {OUT}  rows={len(raw)}  cols={len(raw.columns)}")

# Stash pre-aggregated sheets as a single parquet keyed by sheet for downstream use
pre = []
for name in ("Region_Summary", "Category_Channel", "Monthly_Trend", "Sales_Rep_Performance"):
    if name in sheets:
        s = sheets[name].copy()
        s.columns = [snake(c) for c in s.columns]
        s["__sheet__"] = name
        pre.append(s)
if pre:
    pd.concat(pre, ignore_index=True, sort=False).to_parquet(SUMMARIES, engine="pyarrow", index=False)
    print(f"# wrote summaries : {SUMMARIES}")

print(f"# cleaning_summary : duplicates_dropped={dup_dropped} "
      f"negative_shipping_fixed={neg_ship} qty_outliers_flagged={qty_outliers} "
      f"rating_missing={rating_missing}")

with TRACE.open("a", encoding="utf-8") as f:
    f.write(json.dumps({
        "agent": "data-engineer", "status": "done",
        "output": "data/clean.parquet",
        "rows": int(len(raw)), "cols": int(len(raw.columns)),
        "sheets_in_workbook": list(sheets),
        "canonical_sheet": "Raw_Data",
        "cleaning": {
            "duplicates_dropped": int(dup_dropped),
            "negative_shipping_fixed": int(neg_ship),
            "qty_outliers_flagged": int(qty_outliers),
            "rating_missing": int(rating_missing),
        },
        "ts": datetime.datetime.utcnow().isoformat() + "Z",
    }) + "\n")
