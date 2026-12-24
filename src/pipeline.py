"""Run the full project: generate data, compute KPIs, render dashboards."""

from __future__ import annotations

import argparse
from pathlib import Path

from dashboards import build_all
from generator import DEFAULT_SEED, generate, write_tables

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the synthetic Power BI dashboard project.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--orders", type=int, default=19000)
    args = parser.parse_args()

    tables = generate(seed=args.seed, order_count=args.orders)
    write_tables(tables, ROOT / "data")
    for name, frame in tables.items():
        print(f"{name}.csv: {len(frame):,} rows")
    summary = build_all()
    print(f"Net revenue SAR {summary['net_revenue_sar']:,.2f}")
    print(f"Gross margin {summary['gross_margin_pct']:.2f}%")
    print("Synthetic data only. No real retailer or customer is represented.")


if __name__ == "__main__":
    main()
