"""
CodeAlpha Data Analytics Internship - Task 3: Data Visualization (Dashboard)
Dataset: books_dataset.csv (1,000 books scraped from books.toscrape.com)

Install first:  pip install pandas plotly matplotlib scipy
Run:            python dashboard.py     (books_dataset.csv must be in the same folder)

Outputs:
  dashboard.html  -> interactive dashboard (open it in Chrome; hover over the charts)
  dashboard.png   -> static picture of the dashboard (for the README / LinkedIn)
"""

import pandas as pd
import plotly.graph_objects as go
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ------------------------------------------------------------------ settings
BLUE = "#257de0"          # one main hue for all bars (magnitude), grey for context
INK = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"
PLACEHOLDER_CATEGORIES = ["Default", "Add a comment"]   # generic labels on the site, not real genres

# ------------------------------------------------------------------ data
df = pd.read_csv("books_dataset.csv")
real = df[~df["category"].isin(PLACEHOLDER_CATEGORIES)]

n_books = len(df)
avg_price = df["price_gbp"].mean()
median_price = df["price_gbp"].median()
avg_rating = df["rating"].mean()
n_categories = df["category"].nunique()
in_stock_pct = df["in_stock"].mean() * 100
rho = df["price_gbp"].corr(df["rating"], method="spearman")

rating_counts = df["rating"].value_counts().sort_index()

top_cat = real["category"].value_counts().head(10).sort_values()          # ascending for horizontal bars

cat_price = (real.groupby("category")["price_gbp"].agg(["mean", "count"])
                 .query("count >= 10").sort_values("mean", ascending=False).head(10)
                 .sort_values("mean"))

df["price_band"] = pd.cut(df["price_gbp"], bins=[10, 20, 30, 40, 50, 60],
                          labels=["10-20", "20-30", "30-40", "40-50", "50-60"], include_lowest=True)
heat = (df.groupby(["price_band", "rating"], observed=False).size()
          .unstack(fill_value=0))

# ------------------------------------------------------------------ plotly charts
def base_layout(fig, height=330):
    fig.update_layout(
        height=height, margin=dict(l=10, r=20, t=10, b=10),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Segoe UI, Arial, sans-serif", size=13, color=INK),
        showlegend=False, hoverlabel=dict(bgcolor="white", font_size=13),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, automargin=True)
    return fig


# 1) price distribution
fig1 = go.Figure(go.Histogram(
    x=df["price_gbp"], nbinsx=25, marker=dict(color=BLUE, line=dict(color="white", width=1)),
    hovertemplate="Price %{x} GBP<br>%{y} books<extra></extra>"))
fig1.update_xaxes(title_text="Price (GBP)")
fig1.update_yaxes(title_text="Number of books")
base_layout(fig1)

# 2) rating distribution
fig2 = go.Figure(go.Bar(
    x=[f"{r} star" if r == 1 else f"{r} stars" for r in rating_counts.index], y=rating_counts.values,
    marker=dict(color=BLUE), text=rating_counts.values, textposition="outside", cliponaxis=False,
    hovertemplate="%{x}: %{y} books<extra></extra>"))
fig2.update_yaxes(title_text="Number of books", range=[0, rating_counts.max() * 1.15])
base_layout(fig2)

# 3) top categories
fig3 = go.Figure(go.Bar(
    x=top_cat.values, y=top_cat.index, orientation="h", marker=dict(color=BLUE),
    text=top_cat.values, textposition="outside", cliponaxis=False,
    hovertemplate="%{y}: %{x} books<extra></extra>"))
fig3.update_xaxes(title_text="Number of books", range=[0, top_cat.max() * 1.15])
base_layout(fig3, height=360)

# 4) average price by category (with the overall average as a reference line)
fig4 = go.Figure(go.Bar(
    x=cat_price["mean"].round(2), y=cat_price.index, orientation="h", marker=dict(color=BLUE),
    text=[f"{v:.2f}" for v in cat_price["mean"]], textposition="outside", cliponaxis=False,
    customdata=cat_price["count"],
    hovertemplate="%{y}: %{x} GBP average<br>based on %{customdata} books<extra></extra>"))
fig4.add_vline(x=avg_price, line=dict(color=MUTED, width=2, dash="dash"),
               annotation_text=f"All books: {avg_price:.2f}", annotation_position="top",
               annotation_font=dict(color=MUTED, size=12))
fig4.update_xaxes(title_text="Average price (GBP)", range=[0, cat_price["mean"].max() * 1.15])
base_layout(fig4, height=360)
fig4.update_layout(margin=dict(l=10, r=20, t=30, b=10))

# 5) price by rating (box plot)
fig5 = go.Figure()
for r in sorted(df["rating"].unique()):
    fig5.add_trace(go.Box(
        y=df.loc[df["rating"] == r, "price_gbp"], name=f"{r}", boxpoints=False,
        marker=dict(color=BLUE), line=dict(color=BLUE, width=2), fillcolor="rgba(37,125,224,0.18)",
        hovertemplate="Rating " + str(r) + "<br>%{y} GBP<extra></extra>"))
fig5.update_xaxes(title_text="Star rating")
fig5.update_yaxes(title_text="Price (GBP)")
base_layout(fig5)

# 6) heatmap: price band x rating
fig6 = go.Figure(go.Heatmap(
    z=heat.values, x=[f"{c} star" if c == 1 else f"{c} stars" for c in heat.columns], y=list(heat.index),
    colorscale=[[0, "#cce3fd"], [1, "#6aabf1"]], showscale=False, xgap=2, ygap=2,
    text=heat.values, texttemplate="%{text}", textfont=dict(color=INK, size=13),
    hovertemplate="Price %{y} GBP, %{x}<br>%{z} books<extra></extra>"))
fig6.update_yaxes(title_text="Price band (GBP)", autorange="reversed")
base_layout(fig6)

cards = [
    ("Price distribution", f"Prices range from {df.price_gbp.min():.2f} to {df.price_gbp.max():.2f} GBP and are spread fairly evenly.", fig1),
    ("Books per star rating", "No rating dominates: the five groups are close in size.", fig2),
    ("Top 10 categories by number of books", "Placeholder categories (Default, Add a comment) are excluded.", fig3),
    ("Average price by category", "Categories with at least 10 books. Dashed line = average of all books.", fig4),
    ("Price by star rating", f"Price and rating are practically unrelated (Spearman correlation = {rho:.2f}).", fig5),
    ("Books by price band and rating", "Every combination holds a similar number of books.", fig6),
]

kpis = [
    ("Books", f"{n_books:,}"),
    ("Average price", f"{avg_price:.2f} GBP"),
    ("Median price", f"{median_price:.2f} GBP"),
    ("Average rating", f"{avg_rating:.2f} / 5"),
    ("Categories", f"{n_categories}"),
    ("In stock", f"{in_stock_pct:.0f}%"),
]

kpi_html = "".join(f'<div class="kpi"><div class="kpi-label">{l}</div><div class="kpi-value">{v}</div></div>'
                   for l, v in kpis)

card_html = ""
for i, (title, note, fig) in enumerate(cards):
    chart = fig.to_html(full_html=False, include_plotlyjs=(True if i == 0 else False),
                        config={"displaylogo": False, "responsive": True})
    card_html += f'<section class="card"><h2>{title}</h2><p class="note">{note}</p>{chart}</section>'

html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Books Dashboard - CodeAlpha Task 3</title>
<style>
  :root {{ color-scheme: light; --bg:#f4f5f7; --card:#ffffff; --ink:#191919; --muted:#666666; --line:#e6e6e6; --accent:#257de0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink); font-family:"Segoe UI", Arial, sans-serif; }}
  header {{ padding:28px 16px 8px; max-width:1240px; margin:0 auto; }}
  h1 {{ margin:0 0 4px; font-size:26px; }}
  .sub {{ margin:0; color:var(--muted); font-size:14px; }}
  main {{ max-width:1240px; margin:0 auto; padding:16px; }}
  .kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin-bottom:16px; }}
  .kpi {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 16px; }}
  .kpi-label {{ color:var(--muted); font-size:13px; }}
  .kpi-value {{ font-size:26px; font-weight:600; margin-top:4px; }}
  .grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:16px; min-width:0; }}
  .card h2 {{ margin:0; font-size:16px; }}
  .note {{ margin:4px 0 8px; color:var(--muted); font-size:13px; }}
  footer {{ max-width:1240px; margin:0 auto; padding:8px 16px 32px; color:var(--muted); font-size:12px; }}
  @media (max-width:820px) {{ .grid {{ grid-template-columns:1fr; }} }}
</style></head>
<body>
<header>
  <h1>Books Dashboard</h1>
  <p class="sub">1,000 books scraped from books.toscrape.com | CodeAlpha Data Analytics Internship, Task 3</p>
</header>
<main>
  <div class="kpis">{kpi_html}</div>
  <div class="grid">{card_html}</div>
</main>
<footer>Source: books.toscrape.com (practice website). Prices are in British pounds. Hover over any chart to see exact values.</footer>
</body></html>"""

with open("dashboard.html", "w", encoding="utf-8") as f:
    f.write(html)

# ------------------------------------------------------------------ static PNG (same story, matplotlib)
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False,
                     "axes.spines.right": False})
fig, axes = plt.subplots(2, 3, figsize=(17, 9.5), facecolor="white")
fig.suptitle("Books Dashboard - CodeAlpha Data Analytics Internship, Task 3", x=0.01, ha="left",
             fontsize=17, fontweight="bold", color=INK)
kpi_line = "   |   ".join(f"{l}: {v}" for l, v in kpis)
fig.text(0.01, 0.925, kpi_line, ha="left", fontsize=11.5, color=MUTED)

ax = axes[0, 0]
ax.hist(df["price_gbp"], bins=25, color=BLUE, edgecolor="white")
ax.set_title("Price distribution", loc="left", fontweight="bold")
ax.set_xlabel("Price (GBP)"); ax.set_ylabel("Number of books")

ax = axes[0, 1]
bars = ax.bar([str(r) for r in rating_counts.index], rating_counts.values, color=BLUE)
ax.bar_label(bars, padding=2)
ax.set_title("Books per star rating", loc="left", fontweight="bold")
ax.set_xlabel("Star rating"); ax.set_ylabel("Number of books")
ax.set_ylim(0, rating_counts.max() * 1.15)

ax = axes[0, 2]
bars = ax.barh(top_cat.index, top_cat.values, color=BLUE)
ax.bar_label(bars, padding=3)
ax.set_title("Top 10 categories (placeholders excluded)", loc="left", fontweight="bold")
ax.set_xlabel("Number of books"); ax.set_xlim(0, top_cat.max() * 1.15)

ax = axes[1, 0]
bars = ax.barh(cat_price.index, cat_price["mean"], color=BLUE)
ax.axvline(avg_price, color=MUTED, linestyle="--", linewidth=1.5, zorder=1)
ax.bar_label(bars, fmt="%.2f", padding=3, bbox=dict(facecolor="white", edgecolor="none", pad=1))
ax.set_title(f"Average price by category, 10+ books (dashed = all books, {avg_price:.2f})",
             loc="left", fontweight="bold", fontsize=10.5)
ax.set_xlabel("Average price (GBP)"); ax.set_xlim(0, cat_price["mean"].max() * 1.15)

ax = axes[1, 1]
data = [df.loc[df["rating"] == r, "price_gbp"] for r in sorted(df["rating"].unique())]
bp = ax.boxplot(data, tick_labels=[str(r) for r in sorted(df["rating"].unique())], patch_artist=True,
                showfliers=False, medianprops=dict(color=BLUE, linewidth=2))
for box in bp["boxes"]:
    box.set(facecolor="#d3e5fa", edgecolor=BLUE, linewidth=1.5)
for part in ("whiskers", "caps"):
    for line in bp[part]:
        line.set(color=BLUE, linewidth=1.5)
ax.set_title(f"Price by star rating (Spearman = {rho:.2f})", loc="left", fontweight="bold")
ax.set_xlabel("Star rating"); ax.set_ylabel("Price (GBP)")

ax = axes[1, 2]
ax.imshow(heat.values, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#cce3fd", "#6aabf1"]),
          aspect="auto")
ax.set_xticks(range(heat.shape[1])); ax.set_xticklabels([str(c) for c in heat.columns])
ax.set_yticks(range(heat.shape[0])); ax.set_yticklabels([str(i) for i in heat.index])
for (i, j), v in __import__("numpy").ndenumerate(heat.values):
    ax.text(j, i, str(v), ha="center", va="center", color=INK)
ax.set_title("Books by price band and rating", loc="left", fontweight="bold")
ax.set_xlabel("Star rating"); ax.set_ylabel("Price band (GBP)")
for s in ax.spines.values():
    s.set_visible(False)

fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig("dashboard.png", dpi=130, facecolor="white")

print("Done.")
print("  dashboard.html -> open it in Chrome (interactive)")
print("  dashboard.png  -> static picture for the README / LinkedIn")
