"""viz-builder phase — hand-drawn-style inline SVG charts per CLAUDE.md spec."""
import json, datetime, pathlib, random, math
ROOT = pathlib.Path(__file__).resolve().parent.parent
TRACE = ROOT / "trace.jsonl"

results = json.loads((ROOT / "outputs" / "results.json").read_text(encoding="utf-8"))

GOLD = "#e8c97e"
GOLD_DEEP = "#c9a961"
AXIS = "#5a5a5a"
GRID = "#8a8580"
TEXT = "#cfcac3"
MUTED = "#888580"

rng = random.Random(7)  # deterministic jitter so charts look the same each run

def j(amt=0.6):
    """Hand-drawn jitter."""
    return (rng.random() - 0.5) * amt

def hand_line(x1, y1, x2, y2, stroke=GOLD, width=1.4, opacity=1.0):
    """A 'line' as a slight wobble — uses a cubic bezier with jittered control points."""
    cx1 = x1 + (x2 - x1) * 0.33 + j(2)
    cy1 = y1 + (y2 - y1) * 0.33 + j(2)
    cx2 = x1 + (x2 - x1) * 0.66 + j(2)
    cy2 = y1 + (y2 - y1) * 0.66 + j(2)
    return (f'<path d="M{x1+j():.1f},{y1+j():.1f} C{cx1:.1f},{cy1:.1f} {cx2:.1f},{cy2:.1f} '
            f'{x2+j():.1f},{y2+j():.1f}" stroke="{stroke}" stroke-width="{width}" '
            f'fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>')

def hand_rect_outline(x, y, w, h, stroke=GOLD, width=1.4):
    """A 'rectangle' drawn with four wobbly hand-lines."""
    parts = [
        hand_line(x, y, x+w, y, stroke, width),
        hand_line(x+w, y, x+w, y+h, stroke, width),
        hand_line(x+w, y+h, x, y+h, stroke, width),
        hand_line(x, y+h, x, y, stroke, width),
    ]
    return "".join(parts)

def hatch(x, y, w, h, color=GOLD, spacing=4, angle_deg=45, width=0.9, opacity=0.55):
    """Diagonal hatching inside a rectangle, clipped to the rectangle bounds."""
    out = []
    rad = math.radians(angle_deg)
    dx, dy = math.cos(rad), math.sin(rad)
    # walk along the rectangle's "main diagonal" and emit clipped hatch lines
    diag = (w + h) * 1.5
    for off in range(-int(diag), int(diag), spacing):
        # line through (x+off, y) with direction (dx,dy), clip to rect
        # parametric: P = (x+off,y) + t*(dx,dy)
        pts = []
        # clip against rect edges
        x0, y0 = x + off + j(0.6), y + j(0.6)
        for t in (-diag, diag):
            px, py = x0 + dx*t, y0 + dy*t
            pts.append((px, py))
        (a, b), (c, d) = pts
        # Cohen-Sutherland-ish clip to rect
        def clip(p1, p2):
            x1, y1 = p1; x2, y2 = p2
            t0, t1 = 0.0, 1.0
            ddx, ddy = x2 - x1, y2 - y1
            for edge in (("L", x), ("R", x+w), ("T", y), ("B", y+h)):
                kind, val = edge
                if kind == "L":
                    p, q = -ddx, x1 - val
                elif kind == "R":
                    p, q = ddx, val - x1
                elif kind == "T":
                    p, q = -ddy, y1 - val
                else:
                    p, q = ddy, val - y1
                if p == 0:
                    if q < 0: return None
                    continue
                r = q / p
                if p < 0:
                    if r > t1: return None
                    if r > t0: t0 = r
                else:
                    if r < t0: return None
                    if r < t1: t1 = r
            return (x1 + t0*ddx, y1 + t0*ddy, x1 + t1*ddx, y1 + t1*ddy)
        clipped = clip((a, b), (c, d))
        if clipped:
            xa, ya, xb, yb = clipped
            out.append(f'<line x1="{xa:.1f}" y1="{ya:.1f}" x2="{xb:.1f}" y2="{yb:.1f}" '
                       f'stroke="{color}" stroke-width="{width}" opacity="{opacity}" '
                       f'stroke-linecap="round"/>')
    return "".join(out)

def text(x, y, s, size=11, color=TEXT, anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="Courier New, monospace" '
            f'font-size="{size}" fill="{color}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{s}</text>')

def axis_tick(x1, y1, x2, y2):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{AXIS}" stroke-width="1" stroke-linecap="round"/>'

def fmt_inr(v):
    if v >= 1e7: return f"{v/1e7:.1f}Cr"
    if v >= 1e5: return f"{v/1e5:.1f}L"
    if v >= 1e3: return f"{v/1e3:.0f}K"
    return f"{v:.0f}"

# ============================================================
# CHART 1 — Top 5 products by revenue (horizontal bars)
# ============================================================
def chart_top5(top5):
    W, H = 460, 280
    pad_l, pad_r, pad_t, pad_b = 110, 50, 22, 30
    plot_w = W - pad_l - pad_r
    plot_h = H - pad_t - pad_b
    max_rev = max(r["revenue"] for r in top5)
    n = len(top5)
    bar_h = plot_h / n * 0.6
    gap_h = plot_h / n * 0.4
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">',
             '<title>Top 5 products (Sub_Category) by Net_Sales revenue</title>']
    # x-axis baseline
    parts.append(hand_line(pad_l, pad_t + plot_h, pad_l + plot_w, pad_t + plot_h, AXIS, 1.2, 0.9))
    # bars
    for i, r in enumerate(top5):
        y = pad_t + i*(bar_h + gap_h) + gap_h/2
        w_full = (r["revenue"] / max_rev) * plot_w
        parts.append(hatch(pad_l, y, w_full, bar_h, GOLD, spacing=5, angle_deg=35, width=0.9, opacity=0.55))
        parts.append(hand_rect_outline(pad_l, y, w_full, bar_h, GOLD, 1.5))
        # label left
        parts.append(text(pad_l - 8, y + bar_h/2 + 4, r["sub_category"], 11, TEXT, anchor="end"))
        # value right
        parts.append(text(pad_l + w_full + 6, y + bar_h/2 + 4,
                          f"₹{fmt_inr(r['revenue'])}", 11, GOLD_DEEP, weight=600))
    # x scale ticks (3 marks)
    for f in (0, 0.5, 1.0):
        x = pad_l + plot_w * f
        parts.append(axis_tick(x, pad_t + plot_h, x, pad_t + plot_h + 4))
        parts.append(text(x, pad_t + plot_h + 18, f"₹{fmt_inr(max_rev*f)}", 10, MUTED, "middle"))
    parts.append("</svg>")
    return "".join(parts)

# ============================================================
# CHART 2 — Category breakdown (vertical bars)
# ============================================================
def chart_categories(cat):
    W, H = 460, 260
    pad_l, pad_r, pad_t, pad_b = 50, 20, 22, 60
    plot_w = W - pad_l - pad_r
    plot_h = H - pad_t - pad_b
    max_v = max(c["net_sales"] for c in cat)
    n = len(cat)
    bar_w = plot_w / n * 0.65
    gap_w = plot_w / n * 0.35
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">',
             '<title>Revenue by product Category</title>']
    # y-axis
    parts.append(hand_line(pad_l, pad_t, pad_l, pad_t + plot_h, AXIS, 1.2, 0.9))
    parts.append(hand_line(pad_l, pad_t + plot_h, pad_l + plot_w, pad_t + plot_h, AXIS, 1.2, 0.9))
    # gridlines (dashed faint)
    for f in (0.25, 0.5, 0.75, 1.0):
        gy = pad_t + plot_h - plot_h * f
        parts.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{pad_l+plot_w}" y2="{gy:.1f}" '
                     f'stroke="{GRID}" stroke-width="0.7" stroke-dasharray="3,3" opacity="0.18"/>')
        parts.append(text(pad_l - 4, gy + 3, f"₹{fmt_inr(max_v*f)}", 9, MUTED, "end"))
    for i, c in enumerate(cat):
        x = pad_l + i*(bar_w + gap_w) + gap_w/2
        h = (c["net_sales"] / max_v) * plot_h
        y = pad_t + plot_h - h
        parts.append(hatch(x, y, bar_w, h, GOLD, spacing=5, angle_deg=45, width=0.9, opacity=0.5))
        parts.append(hand_rect_outline(x, y, bar_w, h, GOLD, 1.4))
        # x-label rotated
        cx = x + bar_w/2
        parts.append(f'<g transform="translate({cx:.1f},{pad_t+plot_h+10}) rotate(-30)">' +
                     text(0, 0, c["category"], 10, TEXT, "end") + '</g>')
    parts.append("</svg>")
    return "".join(parts)

# ============================================================
# CHART 3 — Monthly revenue trend (line)
# ============================================================
def chart_trend(trend):
    W, H = 460, 240
    pad_l, pad_r, pad_t, pad_b = 50, 20, 18, 36
    plot_w = W - pad_l - pad_r
    plot_h = H - pad_t - pad_b
    vals = [t["net_sales"] for t in trend]
    max_v = max(vals)
    min_v = min(vals)
    n = len(vals)
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">',
             '<title>Monthly revenue trend</title>']
    # axes
    parts.append(hand_line(pad_l, pad_t, pad_l, pad_t + plot_h, AXIS, 1.2, 0.9))
    parts.append(hand_line(pad_l, pad_t + plot_h, pad_l + plot_w, pad_t + plot_h, AXIS, 1.2, 0.9))
    # faint gridlines
    for f in (0.25, 0.5, 0.75, 1.0):
        gy = pad_t + plot_h - plot_h * f
        parts.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{pad_l+plot_w}" y2="{gy:.1f}" '
                     f'stroke="{GRID}" stroke-width="0.7" stroke-dasharray="3,3" opacity="0.15"/>')
        parts.append(text(pad_l - 4, gy + 3, f"₹{fmt_inr(max_v*f)}", 9, MUTED, "end"))
    # data points
    xs = [pad_l + (i/(n-1)) * plot_w for i in range(n)]
    ys = [pad_t + plot_h - ((v - 0)/(max_v - 0)) * plot_h for v in vals]
    # poly-line as chained hand-lines
    for i in range(n - 1):
        parts.append(hand_line(xs[i], ys[i], xs[i+1], ys[i+1], GOLD, 1.5, 0.95))
    # dots at each point
    for x, y in zip(xs, ys):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{GOLD}" opacity="0.85"/>')
    # x-axis labels: just first, mid, last and year markers
    label_idx = [0, n//4, n//2, 3*n//4, n-1]
    for i in label_idx:
        parts.append(axis_tick(xs[i], pad_t+plot_h, xs[i], pad_t+plot_h+4))
        parts.append(text(xs[i], pad_t+plot_h+18, trend[i]["ym"], 9, MUTED, "middle"))
    parts.append("</svg>")
    return "".join(parts)

# ============================================================
# CHART 4 — Regional revenue (horizontal bars, compact)
# ============================================================
def chart_regions(region):
    W, H = 460, 240
    pad_l, pad_r, pad_t, pad_b = 80, 80, 18, 30
    plot_w = W - pad_l - pad_r
    plot_h = H - pad_t - pad_b
    max_v = max(r["revenue"] for r in region)
    n = len(region)
    bar_h = plot_h / n * 0.55
    gap_h = plot_h / n * 0.45
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">',
             '<title>Revenue by Region</title>']
    parts.append(hand_line(pad_l, pad_t + plot_h, pad_l + plot_w, pad_t + plot_h, AXIS, 1.2, 0.9))
    for i, r in enumerate(region):
        y = pad_t + i*(bar_h + gap_h) + gap_h/2
        w_full = (r["revenue"] / max_v) * plot_w
        parts.append(hatch(pad_l, y, w_full, bar_h, GOLD, spacing=5, angle_deg=-35, width=0.9, opacity=0.5))
        parts.append(hand_rect_outline(pad_l, y, w_full, bar_h, GOLD, 1.4))
        parts.append(text(pad_l - 8, y + bar_h/2 + 4, r["region"], 11, TEXT, "end"))
        parts.append(text(pad_l + w_full + 6, y + bar_h/2 + 4,
                          f"₹{fmt_inr(r['revenue'])}", 10, GOLD_DEEP, weight=600))
    parts.append("</svg>")
    return "".join(parts)

# ============================================================
# CHART 5 — Channel breakdown (donut-style stacked horizontal)
# ============================================================
def chart_channels(channel):
    W, H = 460, 240
    pad_l, pad_r, pad_t, pad_b = 110, 70, 18, 30
    plot_w = W - pad_l - pad_r
    plot_h = H - pad_t - pad_b
    max_v = max(c["net_sales"] for c in channel)
    n = len(channel)
    bar_h = plot_h / n * 0.55
    gap_h = plot_h / n * 0.45
    parts = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img">',
             '<title>Revenue by Sales Channel</title>']
    parts.append(hand_line(pad_l, pad_t + plot_h, pad_l + plot_w, pad_t + plot_h, AXIS, 1.2, 0.9))
    for i, c in enumerate(channel):
        y = pad_t + i*(bar_h + gap_h) + gap_h/2
        w_full = (c["net_sales"] / max_v) * plot_w
        parts.append(hatch(pad_l, y, w_full, bar_h, GOLD, spacing=5, angle_deg=20, width=0.9, opacity=0.5))
        parts.append(hand_rect_outline(pad_l, y, w_full, bar_h, GOLD, 1.4))
        parts.append(text(pad_l - 8, y + bar_h/2 + 4, c["channel"], 11, TEXT, "end"))
        parts.append(text(pad_l + w_full + 6, y + bar_h/2 + 4,
                          f"₹{fmt_inr(c['net_sales'])}", 10, GOLD_DEEP, weight=600))
    parts.append("</svg>")
    return "".join(parts)

# Build all charts
charts = {
    "top5": chart_top5(results["top5_sub_category_by_revenue"]),
    "categories": chart_categories(results["category_breakdown"]),
    "trend": chart_trend(results["monthly_trend"]),
    "regions": chart_regions(results["region_breakdown"]),
    "channels": chart_channels(results["channel_breakdown"]),
}

(ROOT / "outputs" / "charts.json").write_text(json.dumps(charts), encoding="utf-8")
print(f"# wrote charts.json with {len(charts)} charts: {list(charts)}")
for k, v in charts.items():
    print(f"#   {k:<12} len={len(v):>6} bytes")

with TRACE.open("a", encoding="utf-8") as f:
    f.write(json.dumps({
        "agent": "viz-builder", "status": "done",
        "output": "outputs/charts.json",
        "charts": list(charts),
        "ts": datetime.datetime.now(datetime.UTC).isoformat(),
    }) + "\n")
