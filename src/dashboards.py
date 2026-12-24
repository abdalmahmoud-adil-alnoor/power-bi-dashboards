"""Python dashboard images that replicate the Power BI report pages.

The PNG files in assets/ let anyone preview the report design without a
Power BI licence. They are rendered from the same synthetic CSV files and
the same KPI definitions as the DAX measures in dax/measures.dax.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from kpis import analyse

ROOT = Path(__file__).resolve().parents[1]
NAVY = "#14304d"
TEAL = "#0e7c7b"
AMBER = "#e9a23b"
CORAL = "#d95d39"
SLATE = "#5b6b7a"
LIGHT = "#eef3f6"
PALETTE = [NAVY, TEAL, AMBER, CORAL, "#4a7fb5", "#7fb069", "#8e6cc8", "#c1666b"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def sar(value: float) -> str:
    if abs(value) >= 1_000_000:
        return f"SAR {value / 1_000_000:.2f}m"
    if abs(value) >= 1_000:
        return f"SAR {value / 1_000:.0f}k"
    return f"SAR {value:,.0f}"


def style_axis(axis) -> None:
    axis.spines[["top", "right"]].set_visible(False)
    axis.grid(axis="y", color="#d9e2e8", linewidth=0.7, alpha=0.8)
    axis.set_axisbelow(True)


def header(figure, title: str, subtitle: str) -> None:
    figure.text(0.04, 0.965, title, fontsize=19, fontweight="bold", color=NAVY, va="top")
    figure.text(0.04, 0.925, subtitle, fontsize=10.5, color=SLATE, va="top")
    figure.text(0.96, 0.965, "Synthetic data", fontsize=10, fontweight="bold",
                color="white", ha="right", va="top",
                bbox=dict(boxstyle="round,pad=0.45", facecolor=CORAL, edgecolor="none"))


def save(figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(figure)
    print(f"wrote {path.name}")


def executive_overview(result: dict, assets: Path) -> None:
    summary = result["summary"]
    monthly = result["tables"]["monthly-trend"]
    category = result["tables"]["category-performance"]
    region = result["tables"]["region-performance"]

    figure = plt.figure(figsize=(14, 8))
    header(figure, "Retail Sales Executive Overview",
           "Power BI page 1 replica rendered in Python from the synthetic star schema")
    cards = [
        ("Net revenue", sar(summary["net_revenue_sar"])),
        ("Gross profit", sar(summary["gross_profit_sar"])),
        ("Gross margin", f"{summary['gross_margin_pct']:.1f}%"),
        ("Orders", f"{summary['orders']:,}"),
        ("Average order value", f"SAR {summary['average_order_value_sar']:,.0f}"),
        ("Revenue growth", f"{summary['latest_year_revenue_growth_pct']:+.1f}%"),
    ]
    for index, (label, value) in enumerate(cards):
        axis = figure.add_axes([0.04 + index * 0.157, 0.78, 0.142, 0.10])
        axis.axis("off")
        axis.add_patch(plt.Rectangle((0, 0), 1, 1, transform=axis.transAxes,
                                     facecolor=LIGHT, edgecolor="#c9d6df", linewidth=1))
        axis.text(0.08, 0.72, label, fontsize=9, color=SLATE, transform=axis.transAxes)
        axis.text(0.08, 0.30, value, fontsize=15, fontweight="bold", color=NAVY,
                  transform=axis.transAxes)

    axis = figure.add_axes([0.05, 0.43, 0.57, 0.26])
    x = np.arange(len(monthly))
    axis.bar(x, monthly["revenue_sar"] / 1000, color=TEAL, alpha=0.85, label="Revenue")
    axis.plot(x, monthly["revenue_rolling_3m_sar"] / 1000, color=NAVY,
              linewidth=2.4, label="Rolling 3 month average")
    axis.set_xticks(x[::2], monthly["year_month"].iloc[::2], rotation=45, ha="right")
    axis.set_ylabel("SAR thousands")
    axis.set_title("Monthly net revenue", loc="left", color=NAVY)
    axis.legend(frameon=False, fontsize=9)
    style_axis(axis)

    axis = figure.add_axes([0.69, 0.43, 0.27, 0.26])
    ordered = category.sort_values("revenue_sar")
    axis.barh(ordered["category"], ordered["revenue_sar"] / 1_000_000, color=PALETTE[:len(ordered)])
    axis.set_xlabel("SAR millions")
    axis.set_title("Revenue by category", loc="left", color=NAVY)
    style_axis(axis)
    axis.grid(axis="x", color="#d9e2e8", linewidth=0.7)
    axis.grid(axis="y", visible=False)

    axis = figure.add_axes([0.05, 0.03, 0.28, 0.24])
    axis.pie(region["revenue_sar"], labels=region["region"], colors=PALETTE,
             autopct="%1.0f%%", pctdistance=0.78, wedgeprops=dict(width=0.42, edgecolor="white"),
             textprops=dict(fontsize=9))
    axis.set_title("Revenue share by region", loc="left", color=NAVY)

    axis = figure.add_axes([0.40, 0.03, 0.56, 0.24])
    axis.axis("off")
    notes = [
        f"Best category: {summary['best_category']}",
        f"Best region: {summary['best_region']}   Best store: {summary['best_store']}",
        f"Best month: {summary['best_month']}   Return rate: {summary['return_rate_pct']:.1f}% of lines",
        f"Discount rate: {summary['discount_rate_pct']:.1f}% of gross sales",
        "Every figure comes from seeded synthetic data. See the README for method.",
    ]
    axis.text(0, 0.92, "What the dashboard says", fontsize=12, fontweight="bold",
              color=NAVY, va="top")
    for row, note in enumerate(notes):
        axis.text(0, 0.72 - row * 0.16, note, fontsize=10.5, color="#263746", va="top")
    save(figure, assets / "executive-overview.png")


def sales_trend(result: dict, assets: Path) -> None:
    monthly = result["tables"]["monthly-trend"].copy()
    monthly["label"] = pd.to_datetime(monthly["year_month"] + "-01").dt.strftime("%b %y")
    figure, axes = plt.subplots(2, 2, figsize=(14, 8))
    figure.subplots_adjust(top=0.84, hspace=0.45, wspace=0.22, left=0.06, right=0.97)
    header(figure, "Sales Trend and Growth",
           "Power BI page 2 replica: revenue, profit, orders, and year on year change")
    x = np.arange(len(monthly))

    axis = axes[0, 0]
    axis.plot(x, monthly["revenue_sar"] / 1000, color=TEAL, linewidth=2.4, marker="o", ms=3)
    axis.fill_between(x, monthly["revenue_sar"] / 1000, color=TEAL, alpha=0.15)
    axis.set_title("Net revenue by month", loc="left", color=NAVY)
    axis.set_ylabel("SAR thousands")

    axis = axes[0, 1]
    axis.bar(x, monthly["gross_profit_sar"] / 1000, color=AMBER)
    axis.set_title("Gross profit by month", loc="left", color=NAVY)
    axis.set_ylabel("SAR thousands")

    axis = axes[1, 0]
    axis.bar(x, monthly["orders"], color=NAVY, alpha=0.88)
    axis.set_title("Orders by month", loc="left", color=NAVY)
    axis.set_ylabel("Orders")

    axis = axes[1, 1]
    yoy = monthly.dropna(subset=["revenue_yoy_pct"])
    colours = [TEAL if value >= 0 else CORAL for value in yoy["revenue_yoy_pct"]]
    axis.bar(np.arange(len(yoy)), yoy["revenue_yoy_pct"], color=colours)
    axis.axhline(0, color=NAVY, linewidth=1)
    axis.set_title("Revenue year on year change", loc="left", color=NAVY)
    axis.set_ylabel("Percent")
    axis.set_xticks(np.arange(len(yoy)), yoy["label"], rotation=45, ha="right")

    for axis in axes.flat[:3]:
        axis.set_xticks(x[::2], monthly["label"].iloc[::2], rotation=45, ha="right")
        style_axis(axis)
    style_axis(axes[1, 1])
    save(figure, assets / "sales-trend.png")


def product_performance(result: dict, assets: Path) -> None:
    category = result["tables"]["category-performance"]
    products = result["tables"]["top-products"].sort_values("revenue_sar")
    figure, axes = plt.subplots(1, 3, figsize=(14, 7),
                                gridspec_kw={"width_ratios": [1.15, 0.85, 1.25]})
    figure.subplots_adjust(top=0.82, wspace=0.32, left=0.07, right=0.97, bottom=0.14)
    header(figure, "Product and Category Performance",
           "Power BI page 3 replica: where revenue and margin come from")

    axis = axes[0]
    ordered = category.sort_values("revenue_sar")
    axis.barh(ordered["category"], ordered["revenue_sar"] / 1_000_000,
              color=PALETTE[:len(ordered)])
    axis.set_xlabel("SAR millions")
    axis.set_title("Revenue by category", loc="left", color=NAVY)

    axis = axes[1]
    ordered = category.sort_values("gross_margin_pct")
    axis.barh(ordered["category"], ordered["gross_margin_pct"], color=TEAL)
    axis.set_xlabel("Gross margin percent")
    axis.set_title("Margin by category", loc="left", color=NAVY)

    axis = axes[2]
    axis.barh(products["product_name"], products["revenue_sar"] / 1000, color=NAVY, alpha=0.9)
    axis.set_xlabel("SAR thousands")
    axis.set_title("Top 10 products by revenue", loc="left", color=NAVY)

    for axis in axes:
        style_axis(axis)
        axis.grid(axis="x", color="#d9e2e8", linewidth=0.7)
        axis.grid(axis="y", visible=False)
    save(figure, assets / "product-performance.png")


def store_and_customer(result: dict, assets: Path) -> None:
    store = result["tables"]["store-performance"].sort_values("revenue_sar")
    segment = result["tables"]["segment-performance"]
    channel = result["tables"]["channel-performance"]
    figure = plt.figure(figsize=(14, 8))
    header(figure, "Store, Channel, and Customer View",
           "Power BI page 4 replica: locations, routes to market, and segments")

    axis = figure.add_axes([0.16, 0.14, 0.38, 0.62])
    axis.barh(store["store_name"], store["revenue_sar"] / 1_000_000, color=TEAL)
    axis.set_xlabel("SAR millions")
    axis.set_title("Revenue by store", loc="left", color=NAVY)
    style_axis(axis)
    axis.grid(axis="x", color="#d9e2e8", linewidth=0.7)
    axis.grid(axis="y", visible=False)

    axis = figure.add_axes([0.62, 0.52, 0.33, 0.28])
    axis.pie(channel["revenue_sar"], labels=channel["channel"], colors=PALETTE,
             autopct="%1.0f%%", pctdistance=0.78,
             wedgeprops=dict(width=0.42, edgecolor="white"), textprops=dict(fontsize=10))
    axis.set_title("Revenue by channel", loc="left", color=NAVY)

    axis = figure.add_axes([0.62, 0.14, 0.33, 0.28])
    ordered = segment.sort_values("revenue_sar", ascending=False)
    axis.bar(ordered["segment"], ordered["revenue_sar"] / 1_000_000,
             color=[NAVY, TEAL, AMBER, CORAL][:len(ordered)])
    axis.set_ylabel("SAR millions")
    axis.set_title("Revenue by customer segment", loc="left", color=NAVY)
    style_axis(axis)
    save(figure, assets / "store-and-customer.png")


def data_model(assets: Path) -> None:
    figure, axis = plt.subplots(figsize=(14, 7.5))
    axis.axis("off")
    header(figure, "Star Schema Data Model",
           "One fact table, four dimension tables, single direction filters in Power BI")
    boxes = {
        "DimDate\n731 rows\nDate, month, quarter,\nyear, weekend flag": (0.50, 0.78, NAVY),
        "DimProduct\n60 rows\nCategory, brand,\nlist price, unit cost": (0.16, 0.42, TEAL),
        "FactSales\norder lines\nQuantity, price, discount,\nrevenue, cost, profit": (0.50, 0.42, CORAL),
        "DimStore\n12 rows\nStore, city, region,\ntype, size": (0.84, 0.42, TEAL),
        "DimCustomer\n3,000 rows\nSegment, age band,\ncity, loyalty tier": (0.50, 0.16, NAVY),
    }
    for label, (x, y, colour) in boxes.items():
        axis.text(x, y, label, ha="center", va="center", fontsize=11, color="white",
                  fontweight="bold", linespacing=1.45,
                  bbox=dict(boxstyle="round,pad=0.75", facecolor=colour, edgecolor="none"))
    for start, end in [((0.50, 0.66), (0.50, 0.55)), ((0.27, 0.42), (0.39, 0.42)),
                       ((0.73, 0.42), (0.61, 0.42)), ((0.50, 0.27), (0.50, 0.31))]:
        axis.annotate("", xy=end, xytext=start,
                      arrowprops=dict(arrowstyle="->", color=NAVY, linewidth=2))
    axis.text(0.50, 0.005, "Keys: date, product, store, and customer keys join each dimension to the fact table.",
              ha="center", fontsize=10.5, color=SLATE)
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    save(figure, assets / "data-model.png")


def build_all(assets: Path | None = None) -> dict:
    result = analyse(output_dir=ROOT / "outputs")
    folder = assets or ROOT / "assets"
    executive_overview(result, folder)
    sales_trend(result, folder)
    product_performance(result, folder)
    store_and_customer(result, folder)
    data_model(folder)
    return result["summary"]


def main() -> None:
    summary = build_all()
    print(f"Revenue {sar(summary['net_revenue_sar'])} across {summary['orders']:,} orders")


if __name__ == "__main__":
    main()
