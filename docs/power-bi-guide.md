# Power BI build guide

All data in this project is synthetic. It was generated from a fixed seed to
demonstrate data modelling, DAX, and dashboard design. It does not describe
any real retailer, store, product range, or customer.

## 1. Import the tables

In Power BI Desktop choose Get data, then Text or CSV, and import each file
from the data folder:

| CSV file | Power BI table name | Grain |
| --- | --- | --- |
| dim-date.csv | DimDate | One row per calendar day |
| dim-product.csv | DimProduct | One row per product |
| dim-store.csv | DimStore | One row per store |
| dim-customer.csv | DimCustomer | One row per customer |
| fact-sales.csv | FactSales | One row per order line |

Set data types in Power Query: keys as whole numbers, money columns as fixed
decimal numbers, discount rate as a decimal number, the date column as date,
and the return flag as true or false.

## 2. Create relationships

Create four single direction relationships, each filtering from the dimension
to the fact table:

| From | To | Cardinality |
| --- | --- | --- |
| DimDate date key | FactSales date key | One to many |
| DimProduct product key | FactSales product key | One to many |
| DimStore store key | FactSales store key | One to many |
| DimCustomer customer key | FactSales customer key | One to many |

Hide the key columns in report view. Mark DimDate as the date table using its
date column so time intelligence measures work. Sort month name by month
number and day name by a weekday number if you add one.

## 3. Add the DAX measures

Create an empty table called Measures. Open `dax/measures.dax` and paste each
measure into the Measures table. Format money measures as Saudi Riyal with no
decimal places on cards, percentage measures as percentages with one decimal
place, and counts as whole numbers with thousand separators.

## 4. Build the four report pages

Page 1, Executive Overview: six KPI cards for Total Revenue, Gross Profit,
Gross Margin %, Total Orders, Average Order Value, and Revenue YoY %. Add a
column chart of Total Revenue by year month with Revenue Rolling 3M as a line,
a bar chart of revenue by category, and a donut chart of revenue by region.

Page 2, Sales Trend: line chart of revenue by month, column chart of gross
profit by month, column chart of orders by month, and a column chart of
Revenue YoY % by month with conditional formatting for negative values.

Page 3, Product Performance: bar charts for revenue and gross margin by
category, plus a table of the top 10 products by revenue with units, profit,
and margin. Add a category slicer.

Page 4, Store and Customer: bar chart of revenue by store, donut chart of
revenue by channel, column chart of revenue by customer segment, and a table
of stores with Store Rank, orders, and average order value.

Add slicers for year, region, category, and channel on each page, and sync
them across pages. The PNG files in the assets folder show the intended
layout of each page.

## 5. Design notes

Use a white background, navy headings, teal for primary series, amber for
profit, and coral only for returns or negative growth. Keep one accent colour
per visual, label axes with units, and put the synthetic data note in the
footer of every page.
