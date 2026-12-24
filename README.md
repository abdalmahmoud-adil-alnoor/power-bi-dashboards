# Power BI Retail Sales Dashboards

A complete, open-source business intelligence project: a seeded synthetic
retail dataset in a star schema, documented DAX measures, a step by step
Power BI build guide, KPI analysis in Python, and dashboard preview images
that replicate the four Power BI report pages.

**Honest data note.** Every record in this project is synthetic. The data was
generated in Python from a fixed seed with documented assumptions. It does
not describe any real retailer, store, product range, or customer, and the
results below demonstrate modelling and dashboard method rather than a real
business finding.

![Executive overview dashboard](executive-overview.png)

## Results at a glance

Synthetic period: 1 January 2024 to 31 December 2025, seed 42.

| KPI | Result |
| --- | --- |
| Net revenue | SAR 10,377,327 |
| Gross profit | SAR 3,613,777 |
| Gross margin | 34.8 percent |
| Orders | 19,000 |
| Sales lines | 32,522 |
| Units sold, net of returns | 50,840 |
| Active customers | 2,997 |
| Average order value | SAR 546 |
| Revenue per active customer | SAR 3,463 |
| Revenue in 2024 | SAR 4,885,003 |
| Revenue in 2025 | SAR 5,492,325 |
| Revenue growth, 2025 versus 2024 | 12.4 percent |
| Discount rate | 5.9 percent of gross sales |
| Return rate | 2.5 percent of sales lines |
| Best category | Electronics |
| Best region | Central |
| Best store | Riyadh Central |
| Best month | December 2025 |

## What the dashboards show

These patterns were built into the generator assumptions, so reading them
back checks that the model, measures, and visuals work as intended.

- Electronics leads revenue at SAR 3.78 million, 36.4 percent of the total,
  helped by high ticket items such as laptops. Its gross margin of 29.2
  percent sits below the company average.
- Beauty and Care earns the strongest category margin at 43.7 percent on
  SAR 1.64 million of revenue, followed by Fashion at 41.7 percent.
- Grocery and Pantry sells the most units, 19,142, but at low prices, so it
  contributes 11.8 percent of revenue at a 25.5 percent margin.
- The Central region contributes 36.2 percent of revenue and the Western
  region 35.8 percent. Riyadh Central is the largest single store at
  SAR 1.58 million.
- Physical stores still drive 74.2 percent of revenue. Online adds 13.8
  percent and the mobile app 12.1 percent, so digital channels together
  reach 25.8 percent.
- Mainstream customers contribute 37.6 percent of revenue, ahead of Value at
  30.4 percent, Premium at 17.6 percent, and Family at 14.4 percent.
- Monthly revenue peaks in November and December in both years, matching the
  seasonal weights in the generator, and December 2025 is the best month.

## Dashboard pages

### Page 1: Executive Overview

KPI cards, monthly revenue with a rolling three month average, revenue by
category, and revenue share by region. Shown at the top of this README.

### Page 2: Sales Trend and Growth

### Page 3: Product and Category Performance

### Page 4: Store, Channel, and Customer View

## Data model

The model is a classic star schema with one fact table and four dimension
tables. Relationships filter in a single direction from each dimension into
the fact table.

| Table | Rows | Grain | Contents |
| --- | --- | --- | --- |
| DimDate | 731 | One row per day | Date, month, quarter, year, weekend flag |
| DimProduct | 60 | One row per product | Category, brand, list price, unit cost |
| DimStore | 12 | One row per store | Store, city, region, store type, size |
| DimCustomer | 3,000 | One row per customer | Segment, age band, home city, loyalty tier |
| FactSales | 32,522 | One row per order line | Quantity, price, discount, revenue, cost, profit, channel, payment method, return flag |

Returns are signed lines: quantity, revenue, cost, and profit are negative on
a return, so every total is already net of returns. The Saudi weekend of
Friday and Saturday is flagged in the date table.

## DAX measures

The file `dax/measures.dax` contains 33 documented measures ready to paste
into a Power BI measures table, including:

- Core sales: Total Revenue, Gross Profit, Gross Margin percent, Total
  Orders, Units Sold, Average Order Value, Revenue per Customer.
- Discounts and returns: Discount Rate percent, Return Lines, Return Rate
  percent, Returned Revenue.
- Time intelligence: Revenue MTD, QTD, and YTD, Revenue Previous Year,
  Revenue YoY and YoY percent, rolling three month and twelve month revenue.
- Share and ranking: category and region revenue share, store rank, product
  rank, online revenue share.

The Python KPI code uses the same definitions, so the preview images and the
Power BI report agree.

## Build it in Power BI

1. Import the five CSV files from the `data` folder with Get data, then Text
   or CSV.
2. Rename the tables to DimDate, DimProduct, DimStore, DimCustomer, and
   FactSales.
3. Create the four one to many relationships from each dimension key to the
   matching fact key, with single direction filtering.
4. Mark DimDate as the date table so time intelligence works.
5. Paste the measures from `dax/measures.dax` into a measures table.
6. Build the four pages from the layout notes in `docs/power-bi-guide.md`,
   using the PNG files in `assets` as the visual reference.

A machine readable model specification lives in `powerbi/model-spec.json`.

## Run the Python pipeline

Install the dependencies, then regenerate the data, KPI outputs, and images
from the fixed seed:

```bash
pip install -r requirements.txt
python src/pipeline.py
```

Run the test suite:

```bash
python -m pytest -q
```

Useful options: `python src/pipeline.py --seed 7 --orders 5000` builds a
smaller dataset from a different seed. The individual steps also run on
their own: `python src/generator.py`, `python src/kpis.py`, and
`python src/dashboards.py`.

## Project layout

```text
power-bi-dashboards
  assets        dashboard preview images in PNG format
  data          star schema CSV files
  dax           documented DAX measures
  docs          Power BI build guide
  outputs       KPI summary and breakdown tables
  powerbi       machine readable model specification
  src           generator, KPI analysis, dashboards, pipeline
  tests         pytest test suite
  LICENSE       MIT licence
  README.md     this file
  requirements.txt
```

## Method and assumptions

- Orders are drawn across 2024 and 2025 with monthly seasonal weights, a
  gentle upward trend, and higher weekend volume.
- Each order has one to four lines. Product choice follows category demand
  weights with mild product level variation, so grocery sells often at low
  prices and electronics sells less often at high prices.
- Prices sit in realistic Saudi Riyal ranges per product, with small line
  level variation. Unit cost follows a category cost ratio.
- Discounts range from zero to 30 percent, with about half of lines at full
  price. About 2.5 percent of lines are returns.
- Stores carry fixed traffic weights, with flagship stores in Riyadh, Jeddah,
  and Dammam drawing the most orders. One of the twelve stores is the online
  store.
- Customers have a segment, age band, home city, and loyalty tier. No real
  personal data is used anywhere.

## Limitations

- The data is synthetic, so no result here supports a real commercial
  decision. The value is in the reusable model, measures, and report design.
- Customer behaviour is not modelled over time: there is no churn, cohort, or
  repeat purchase logic beyond random assignment to orders.
- Costs cover product cost only. Rent, labour, delivery, and marketing are
  out of scope, so gross margin is not operating profit.
- Prices and costs stay flat across the two years, with no inflation or
  supplier change.

## Licence

Released under the MIT licence. See the `LICENSE` file for the full text.

Built by Abdalmahmoud Adil Alnoor Suliman as an open-source portfolio project
in data analysis and business intelligence.

## Portfolio

Project page: [Power BI Dashboards by Abdalmahmoud Adil Alnoor Suliman](https://abdalmahmoud-adil.pages.dev/en/projects/power-bi-dashboards/) · [Arabic project page](https://abdalmahmoud-adil.pages.dev/ar/projects/power-bi-dashboards/) · [Portfolio](https://abdalmahmoud-adil.pages.dev/en/)
