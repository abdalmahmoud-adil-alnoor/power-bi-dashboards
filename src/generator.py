"""Synthetic retail sales data generator.

All data produced here is synthetic. It is generated from a fixed seed with
documented assumptions and does not describe any real retailer, customer,
store, or transaction. The output follows a star schema that loads directly
into Power BI, Excel, or any SQL warehouse.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

DEFAULT_SEED = 42
START_DATE = "2024-01-01"
END_DATE = "2025-12-31"

CATEGORIES = {
    "Electronics": (
        [("Wireless Earbuds", 149, 549), ("Smart Watch", 299, 1299),
         ("Bluetooth Speaker", 129, 599), ("Laptop", 1899, 4499),
         ("Tablet", 799, 2199), ("Mechanical Keyboard", 199, 649),
         ("Wireless Mouse", 79, 349), ("Monitor", 549, 1599),
         ("Power Bank", 69, 249), ("Noise Cancelling Headphones", 399, 1199)],
        0.68, 0.55,
    ),
    "Home and Kitchen": (
        [("Air Fryer", 249, 699), ("Coffee Maker", 199, 899),
         ("Knife Set", 99, 399), ("Storage Box Set", 49, 179),
         ("Desk Lamp", 69, 249), ("Bedding Set", 149, 549),
         ("Vacuum Flask", 39, 129), ("Dinner Set", 129, 449),
         ("Humidifier", 99, 349), ("Curtain Pair", 89, 329)],
        0.58, 0.85,
    ),
    "Beauty and Care": (
        [("Hair Dryer", 99, 399), ("Electric Toothbrush", 129, 499),
         ("Skin Care Set", 89, 349), ("Perfume 50ml", 149, 549),
         ("Beard Trimmer", 79, 299), ("Makeup Brush Set", 49, 199),
         ("Sunscreen", 35, 119), ("Hair Straightener", 119, 449),
         ("Body Lotion", 29, 99), ("Nail Care Kit", 39, 149)],
        0.52, 1.05,
    ),
    "Fashion": (
        [("Running Shoes", 199, 649), ("Cotton Hoodie", 99, 299),
         ("Denim Jacket", 149, 399), ("Sports Leggings", 79, 229),
         ("Leather Wallet", 89, 299), ("Sunglasses", 99, 449),
         ("Backpack", 119, 399), ("Formal Shirt", 99, 299),
         ("Summer Dress", 129, 399), ("Cap", 39, 129)],
        0.55, 1.0,
    ),
    "Sports and Fitness": (
        [("Yoga Mat", 59, 199), ("Dumbbell Pair", 99, 399),
         ("Resistance Bands", 39, 129), ("Water Bottle", 29, 99),
         ("Fitness Tracker Band", 99, 299), ("Cycling Gloves", 49, 149),
         ("Tennis Racket", 199, 699), ("Foam Roller", 49, 149),
         ("Gym Bag", 89, 279), ("Jump Rope", 25, 89)],
        0.60, 0.75,
    ),
    "Grocery and Pantry": (
        [("Coffee Beans 500g", 45, 120), ("Olive Oil 1L", 35, 95),
         ("Honey Jar", 40, 140), ("Mixed Nuts 400g", 35, 110),
         ("Dates Box", 30, 120), ("Tea Selection", 25, 85),
         ("Protein Bars Pack", 60, 160), ("Pasta Pack", 12, 45),
         ("Spice Set", 35, 110), ("Chocolate Box", 40, 150)],
        0.72, 1.55,
    ),
}

BRANDS = ["Nordica", "Sahara Living", "Vertex", "Lumina", "Atlas", "Palm and Pine",
          "Orbit", "Meridian", "Kite", "Solace"]

STORES = [
    ("Riyadh Central", "Riyadh", "Central", "Flagship", 4200),
    ("Riyadh North", "Riyadh", "Central", "Standard", 2600),
    ("Riyadh East", "Riyadh", "Central", "Standard", 2300),
    ("Jeddah Corniche", "Jeddah", "Western", "Flagship", 3900),
    ("Jeddah South", "Jeddah", "Western", "Standard", 2100),
    ("Makkah Central", "Makkah", "Western", "Standard", 2400),
    ("Madinah Central", "Madinah", "Western", "Standard", 2000),
    ("Dammam Central", "Dammam", "Eastern", "Flagship", 3400),
    ("Khobar Seafront", "Khobar", "Eastern", "Standard", 2200),
    ("Abha Central", "Abha", "Southern", "Standard", 1700),
    ("Tabuk Central", "Tabuk", "Northern", "Standard", 1600),
    ("Online Store", "Online", "Online", "Online", 0),
]

CITIES = ["Riyadh", "Jeddah", "Makkah", "Madinah", "Dammam", "Khobar",
          "Abha", "Tabuk", "Qassim", "Hail"]
SEGMENTS = ["Value", "Mainstream", "Premium", "Family"]
AGE_BANDS = ["18 to 24", "25 to 34", "35 to 44", "45 to 54", "55 plus"]
LOYALTY_TIERS = ["Member", "Silver", "Gold", "Platinum"]
CHANNELS = ["Store", "Online", "Mobile App"]
PAYMENT_METHODS = ["Card", "Cash", "Apple Pay", "Mada", "Tabby", "Tamara"]


def build_date_dimension(start: str = START_DATE, end: str = END_DATE) -> pd.DataFrame:
    dates = pd.date_range(start, end, freq="D")
    frame = pd.DataFrame({"date": dates})
    frame["date_key"] = frame["date"].dt.strftime("%Y%m%d").astype(int)
    frame["year"] = frame["date"].dt.year
    frame["quarter"] = frame["date"].dt.quarter
    frame["quarter_label"] = "Q" + frame["quarter"].astype(str)
    frame["month"] = frame["date"].dt.month
    frame["month_name"] = frame["date"].dt.strftime("%B")
    frame["month_short"] = frame["date"].dt.strftime("%b")
    frame["year_month"] = frame["date"].dt.strftime("%Y-%m")
    frame["week_of_year"] = frame["date"].dt.isocalendar().week.astype(int)
    frame["day"] = frame["date"].dt.day
    frame["day_name"] = frame["date"].dt.strftime("%A")
    # Saudi weekend is Friday and Saturday.
    frame["is_weekend"] = frame["date"].dt.dayofweek.isin([4, 5])
    frame["date"] = frame["date"].dt.date
    columns = ["date_key", "date", "year", "quarter", "quarter_label", "month",
               "month_name", "month_short", "year_month", "week_of_year", "day",
               "day_name", "is_weekend"]
    return frame[columns]


def build_product_dimension(rng: np.random.Generator) -> pd.DataFrame:
    rows = []
    key = 1
    for category, (items, cost_ratio, demand) in CATEGORIES.items():
        for index, (name, low, high) in enumerate(items):
            list_price = round(float(rng.uniform(low, high)), 2)
            ratio = float(np.clip(rng.normal(cost_ratio, 0.05), 0.35, 0.85))
            rows.append({
                "product_key": key,
                "sku": f"SKU-{key:04d}",
                "product_name": name,
                "category": category,
                "subcategory": category,
                "brand": BRANDS[(key + index) % len(BRANDS)],
                "list_price_sar": list_price,
                "unit_cost_sar": round(list_price * ratio, 2),
                "demand_weight": demand,
            })
            key += 1
    return pd.DataFrame(rows)


def build_store_dimension() -> pd.DataFrame:
    rows = []
    for key, (name, city, region, store_type, size) in enumerate(STORES, start=1):
        rows.append({
            "store_key": key,
            "store_name": name,
            "city": city,
            "region": region,
            "store_type": store_type,
            "size_sqm": size,
        })
    return pd.DataFrame(rows)


def build_customer_dimension(rng: np.random.Generator, count: int = 3000) -> pd.DataFrame:
    join_dates = pd.to_datetime("2022-01-01") + pd.to_timedelta(
        rng.integers(0, 900, size=count), unit="D")
    return pd.DataFrame({
        "customer_key": np.arange(1, count + 1),
        "customer_id": [f"CUST-{i:05d}" for i in range(1, count + 1)],
        "segment": rng.choice(SEGMENTS, size=count, p=[0.30, 0.38, 0.17, 0.15]),
        "age_band": rng.choice(AGE_BANDS, size=count, p=[0.20, 0.34, 0.26, 0.13, 0.07]),
        "home_city": rng.choice(CITIES, size=count,
                                 p=[0.34, 0.20, 0.08, 0.07, 0.10, 0.06, 0.05, 0.04, 0.04, 0.02]),
        "loyalty_tier": rng.choice(LOYALTY_TIERS, size=count, p=[0.55, 0.25, 0.14, 0.06]),
        "join_date": join_dates.date,
    })


def build_fact_sales(rng: np.random.Generator, dates: pd.DataFrame,
                     products: pd.DataFrame, stores: pd.DataFrame,
                     customers: pd.DataFrame, order_count: int = 19000) -> pd.DataFrame:
    """Generate order lines with seasonality, growth, discounts, and returns."""
    all_dates = pd.to_datetime(dates["date"])
    # Monthly seasonality plus a gentle upward trend across the two years.
    month_weight = {1: 0.88, 2: 0.90, 3: 1.05, 4: 1.02, 5: 0.98, 6: 0.94,
                    7: 0.92, 8: 0.95, 9: 1.04, 10: 1.06, 11: 1.22, 12: 1.18}
    weights = all_dates.dt.month.map(month_weight).to_numpy(dtype=float)
    weights *= np.linspace(0.92, 1.14, len(all_dates))
    weekend = all_dates.dt.dayofweek.isin([4, 5]).to_numpy()
    weights = np.where(weekend, weights * 1.18, weights)
    weights = weights / weights.sum()

    order_dates = rng.choice(all_dates.to_numpy(), size=order_count, p=weights)
    lines_per_order = rng.choice([1, 2, 3, 4], size=order_count, p=[0.52, 0.30, 0.13, 0.05])
    total_lines = int(lines_per_order.sum())

    order_ids = np.repeat(np.arange(1, order_count + 1), lines_per_order)
    line_dates = np.repeat(order_dates, lines_per_order)
    line_dates = pd.to_datetime(line_dates)

    # Category demand plus mild product level variation. Grocery sells
    # often at low prices, electronics sells less often at high prices.
    popularity = (products["demand_weight"].to_numpy(dtype=float)
                  * rng.lognormal(mean=0.0, sigma=0.45, size=len(products)))
    popularity = popularity / popularity.sum()
    product_keys = rng.choice(products["product_key"].to_numpy(),
                              size=total_lines, p=popularity)
    product_lookup = products.set_index("product_key")
    list_price = product_lookup.loc[product_keys, "list_price_sar"].to_numpy(dtype=float)
    unit_cost = product_lookup.loc[product_keys, "unit_cost_sar"].to_numpy(dtype=float)

    store_weights = np.array([0.16, 0.11, 0.10, 0.13, 0.08, 0.08, 0.06,
                              0.10, 0.06, 0.04, 0.03, 0.05])
    store_weights = store_weights / store_weights.sum()
    order_store = rng.choice(stores["store_key"].to_numpy(), size=order_count, p=store_weights)
    store_keys = np.repeat(order_store, lines_per_order)

    customer_keys = np.repeat(
        rng.integers(1, len(customers) + 1, size=order_count), lines_per_order)

    channel_by_store = np.where(order_store == len(stores), "Online",
                                rng.choice(CHANNELS, size=order_count, p=[0.78, 0.10, 0.12]))
    channels = np.repeat(channel_by_store, lines_per_order)
    payments = np.repeat(
        rng.choice(PAYMENT_METHODS, size=order_count,
                   p=[0.34, 0.12, 0.20, 0.22, 0.06, 0.06]), lines_per_order)

    quantity = rng.choice([1, 2, 3, 4, 5], size=total_lines,
                          p=[0.62, 0.22, 0.09, 0.04, 0.03]).astype(float)
    unit_price = np.round(list_price * rng.uniform(0.97, 1.03, size=total_lines), 2)
    discount_rate = rng.choice([0.0, 0.05, 0.10, 0.15, 0.20, 0.30],
                               size=total_lines, p=[0.48, 0.18, 0.16, 0.10, 0.05, 0.03])
    is_return = rng.random(total_lines) < 0.025
    sign = np.where(is_return, -1.0, 1.0)

    gross = quantity * unit_price
    discount = gross * discount_rate
    net = gross - discount
    cost = quantity * unit_cost
    profit = net - cost

    frame = pd.DataFrame({
        "sales_key": np.arange(1, total_lines + 1),
        "order_id": [f"ORD-{i:06d}" for i in order_ids],
        "date_key": line_dates.strftime("%Y%m%d").astype(int),
        "product_key": product_keys,
        "store_key": store_keys,
        "customer_key": customer_keys,
        "channel": channels,
        "payment_method": payments,
        "quantity": (quantity * sign).astype(int),
        "unit_price_sar": unit_price,
        "unit_cost_sar": unit_cost,
        "discount_rate": discount_rate,
        "gross_amount_sar": np.round(gross * sign, 2),
        "discount_amount_sar": np.round(discount * sign, 2),
        "net_revenue_sar": np.round(net * sign, 2),
        "cost_amount_sar": np.round(cost * sign, 2),
        "gross_profit_sar": np.round(profit * sign, 2),
        "is_return": is_return,
    })
    return frame.sort_values(["date_key", "order_id", "sales_key"]).reset_index(drop=True)


def generate(seed: int = DEFAULT_SEED, order_count: int = 19000,
             customer_count: int = 3000) -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    dates = build_date_dimension()
    products = build_product_dimension(rng)
    stores = build_store_dimension()
    customers = build_customer_dimension(rng, count=customer_count)
    fact = build_fact_sales(rng, dates, products, stores, customers,
                            order_count=order_count)
    return {
        "dim-date": dates,
        "dim-product": products.drop(columns=["demand_weight"]),
        "dim-store": stores,
        "dim-customer": customers,
        "fact-sales": fact,
    }


def write_tables(tables: dict[str, pd.DataFrame], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, frame in tables.items():
        frame.to_csv(output_dir / f"{name}.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic retail star schema CSV files.")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--orders", type=int, default=19000)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[1] / "data")
    args = parser.parse_args()
    tables = generate(seed=args.seed, order_count=args.orders)
    write_tables(tables, args.output)
    for name, frame in tables.items():
        print(f"{name}.csv: {len(frame):,} rows")
    print("Synthetic data only. No real retailer or customer is represented.")


if __name__ == "__main__":
    main()
