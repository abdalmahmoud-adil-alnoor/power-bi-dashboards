"""KPI analysis over the synthetic star schema.

Every number here is computed from the generated CSV files in data/.
The data is synthetic, so the KPIs demonstrate method and dashboard logic
rather than describing a real business.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_tables(data_dir: Path | None = None) -> dict[str, pd.DataFrame]:
    folder = data_dir or ROOT / "data"
    return {
        "date": pd.read_csv(folder / "dim-date.csv", parse_dates=["date"]),
        "product": pd.read_csv(folder / "dim-product.csv"),
        "store": pd.read_csv(folder / "dim-store.csv"),
        "customer": pd.read_csv(folder / "dim-customer.csv"),
        "fact": pd.read_csv(folder / "fact-sales.csv"),
    }


def enriched(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact = tables["fact"].copy()
    fact = fact.merge(tables["date"], on="date_key", how="left")
    fact = fact.merge(tables["product"], on="product_key", how="left",
                      suffixes=("", "_product"))
    fact = fact.merge(tables["store"], on="store_key", how="left")
    fact = fact.merge(tables["customer"], on="customer_key", how="left")
    return fact


def headline_kpis(frame: pd.DataFrame) -> dict:
    revenue = float(frame["net_revenue_sar"].sum())
    profit = float(frame["gross_profit_sar"].sum())
    gross = float(frame["gross_amount_sar"].sum())
    discount = float(frame["discount_amount_sar"].sum())
    orders = int(frame["order_id"].nunique())
    customers = int(frame["customer_key"].nunique())
    units = int(frame["quantity"].sum())
    returns = int(frame["is_return"].sum())
    by_year = frame.groupby("year")["net_revenue_sar"].sum()
    years = sorted(by_year.index.tolist())
    yoy = None
    if len(years) >= 2 and by_year[years[-2]] != 0:
        yoy = float(by_year[years[-1]] / by_year[years[-2]] - 1)
    return {
        "synthetic_data": True,
        "period_start": str(frame["date"].min().date()),
        "period_end": str(frame["date"].max().date()),
        "sales_lines": int(len(frame)),
        "orders": orders,
        "active_customers": customers,
        "units_sold_net": units,
        "net_revenue_sar": round(revenue, 2),
        "gross_profit_sar": round(profit, 2),
        "gross_margin_pct": round(100 * profit / revenue, 2) if revenue else 0.0,
        "average_order_value_sar": round(revenue / orders, 2) if orders else 0.0,
        "revenue_per_active_customer_sar": round(revenue / customers, 2) if customers else 0.0,
        "discount_rate_pct": round(100 * discount / gross, 2) if gross else 0.0,
        "return_lines": returns,
        "return_rate_pct": round(100 * returns / len(frame), 2) if len(frame) else 0.0,
        "revenue_by_year_sar": {str(int(y)): round(float(v), 2) for y, v in by_year.items()},
        "latest_year_revenue_growth_pct": round(100 * yoy, 2) if yoy is not None else None,
    }


def monthly_trend(frame: pd.DataFrame) -> pd.DataFrame:
    grouped = frame.groupby("year_month").agg(
        revenue_sar=("net_revenue_sar", "sum"),
        gross_profit_sar=("gross_profit_sar", "sum"),
        orders=("order_id", "nunique"),
        units=("quantity", "sum"),
    ).reset_index()
    grouped["gross_margin_pct"] = (
        100 * grouped["gross_profit_sar"] / grouped["revenue_sar"]).round(2)
    grouped["average_order_value_sar"] = (
        grouped["revenue_sar"] / grouped["orders"]).round(2)
    grouped["revenue_rolling_3m_sar"] = (
        grouped["revenue_sar"].rolling(3, min_periods=1).mean().round(2))
    grouped["revenue_yoy_pct"] = (
        100 * grouped["revenue_sar"].pct_change(12)).round(2)
    for column in ["revenue_sar", "gross_profit_sar"]:
        grouped[column] = grouped[column].round(2)
    return grouped


def breakdown(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    grouped = frame.groupby(column).agg(
        revenue_sar=("net_revenue_sar", "sum"),
        gross_profit_sar=("gross_profit_sar", "sum"),
        orders=("order_id", "nunique"),
        units=("quantity", "sum"),
    ).reset_index()
    grouped["revenue_share_pct"] = (
        100 * grouped["revenue_sar"] / grouped["revenue_sar"].sum()).round(2)
    grouped["gross_margin_pct"] = (
        100 * grouped["gross_profit_sar"] / grouped["revenue_sar"]).round(2)
    grouped["revenue_sar"] = grouped["revenue_sar"].round(2)
    grouped["gross_profit_sar"] = grouped["gross_profit_sar"].round(2)
    return grouped.sort_values("revenue_sar", ascending=False).reset_index(drop=True)


def top_products(frame: pd.DataFrame, limit: int = 10) -> pd.DataFrame:
    grouped = frame.groupby(["product_name", "category"]).agg(
        revenue_sar=("net_revenue_sar", "sum"),
        gross_profit_sar=("gross_profit_sar", "sum"),
        units=("quantity", "sum"),
    ).reset_index()
    grouped["gross_margin_pct"] = (
        100 * grouped["gross_profit_sar"] / grouped["revenue_sar"]).round(2)
    grouped["revenue_sar"] = grouped["revenue_sar"].round(2)
    grouped["gross_profit_sar"] = grouped["gross_profit_sar"].round(2)
    return grouped.sort_values("revenue_sar", ascending=False).head(limit).reset_index(drop=True)


def analyse(data_dir: Path | None = None, output_dir: Path | None = None) -> dict:
    tables = load_tables(data_dir)
    frame = enriched(tables)
    summary = headline_kpis(frame)
    tables_out = {
        "monthly-trend": monthly_trend(frame),
        "category-performance": breakdown(frame, "category"),
        "region-performance": breakdown(frame, "region"),
        "store-performance": breakdown(frame, "store_name"),
        "segment-performance": breakdown(frame, "segment"),
        "channel-performance": breakdown(frame, "channel"),
        "top-products": top_products(frame),
    }
    summary["best_category"] = str(tables_out["category-performance"].iloc[0]["category"])
    summary["best_region"] = str(tables_out["region-performance"].iloc[0]["region"])
    summary["best_store"] = str(tables_out["store-performance"].iloc[0]["store_name"])
    summary["best_month"] = str(
        tables_out["monthly-trend"].loc[
            tables_out["monthly-trend"]["revenue_sar"].idxmax(), "year_month"])
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "kpi-summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        pd.DataFrame([summary]).drop(
            columns=["revenue_by_year_sar"]).to_csv(
            output_dir / "kpi-summary.csv", index=False)
        for name, table in tables_out.items():
            table.to_csv(output_dir / f"{name}.csv", index=False)
    return {"summary": summary, "tables": tables_out, "frame": frame}


def main() -> None:
    result = analyse(output_dir=ROOT / "outputs")
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
