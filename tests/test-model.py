"""Tests for the synthetic star schema, KPIs, DAX file, and assets."""

from pathlib import Path

import pandas as pd
import pytest

from generator import generate
from kpis import analyse, enriched, headline_kpis, load_tables

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def tables():
    return load_tables()


@pytest.fixture(scope="module")
def frame(tables):
    return enriched(tables)


def test_dimension_keys_are_unique(tables):
    assert tables["date"]["date_key"].is_unique
    assert tables["product"]["product_key"].is_unique
    assert tables["store"]["store_key"].is_unique
    assert tables["customer"]["customer_key"].is_unique
    assert tables["fact"]["sales_key"].is_unique


def test_fact_foreign_keys_resolve(tables):
    fact = tables["fact"]
    assert set(fact["date_key"]) <= set(tables["date"]["date_key"])
    assert set(fact["product_key"]) <= set(tables["product"]["product_key"])
    assert set(fact["store_key"]) <= set(tables["store"]["store_key"])
    assert set(fact["customer_key"]) <= set(tables["customer"]["customer_key"])


def test_date_dimension_covers_two_full_years(tables):
    dates = tables["date"]
    assert len(dates) == 731
    assert str(dates["date"].min().date()) == "2024-01-01"
    assert str(dates["date"].max().date()) == "2025-12-31"
    assert dates["date"].is_monotonic_increasing


def test_money_arithmetic_reconciles(tables):
    fact = tables["fact"]
    assert (fact["gross_amount_sar"] - fact["discount_amount_sar"]
            - fact["net_revenue_sar"]).abs().max() < 0.02
    assert (fact["net_revenue_sar"] - fact["cost_amount_sar"]
            - fact["gross_profit_sar"]).abs().max() < 0.02


def test_returns_are_signed_and_rare(tables):
    fact = tables["fact"]
    returns = fact[fact["is_return"]]
    assert 0 < len(returns) < 0.06 * len(fact)
    assert (returns["quantity"] < 0).all()
    assert (returns["net_revenue_sar"] < 0).all()
    assert (fact.loc[~fact["is_return"], "net_revenue_sar"] > 0).all()


def test_no_missing_values(tables):
    for name, table in tables.items():
        assert not table.isna().any().any(), name


def test_generator_is_deterministic():
    first = generate(seed=7, order_count=300, customer_count=100)
    second = generate(seed=7, order_count=300, customer_count=100)
    for name in first:
        pd.testing.assert_frame_equal(first[name], second[name])


def test_different_seed_changes_fact():
    first = generate(seed=7, order_count=300, customer_count=100)["fact-sales"]
    second = generate(seed=8, order_count=300, customer_count=100)["fact-sales"]
    assert not first["net_revenue_sar"].equals(second["net_revenue_sar"])


def test_headline_kpis_reconcile(frame):
    summary = headline_kpis(frame)
    assert summary["synthetic_data"] is True
    assert summary["orders"] == frame["order_id"].nunique()
    assert summary["net_revenue_sar"] == pytest.approx(
        frame["net_revenue_sar"].sum(), abs=0.01)
    assert summary["average_order_value_sar"] == pytest.approx(
        summary["net_revenue_sar"] / summary["orders"], abs=0.01)
    assert 0 < summary["gross_margin_pct"] < 80


def test_breakdowns_sum_to_total_revenue():
    result = analyse()
    total = result["summary"]["net_revenue_sar"]
    for name in ["category-performance", "region-performance",
                 "store-performance", "segment-performance",
                 "channel-performance", "monthly-trend"]:
        column = "revenue_sar"
        assert result["tables"][name][column].sum() == pytest.approx(total, abs=1.0), name


def test_dax_measures_documented():
    dax = (ROOT / "dax" / "measures.dax").read_text(encoding="utf-8")
    for measure in ["Total Revenue =", "Gross Margin % =", "Average Order Value =",
                    "Revenue YoY % =", "Revenue Rolling 3M =", "Return Rate % ="]:
        assert measure in dax
    assert "synthetic" in dax.lower()


def test_dashboard_images_exist_and_are_png():
    expected = ["executive-overview.png", "sales-trend.png",
                "product-performance.png", "store-and-customer.png",
                "data-model.png"]
    for name in expected:
        path = ROOT / "assets" / name
        assert path.exists(), name
        assert path.stat().st_size > 20_000, name
        assert path.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", name


def test_readme_has_no_em_dash_or_underscore():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "—" not in readme
    assert "_" not in readme
    assert "synthetic" in readme.lower()
