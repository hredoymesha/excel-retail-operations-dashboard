# Excel Retail Operations Dashboard, version 1

> Superseded by version 2. This version has known mistakes, see [CHANGELOG.md](../CHANGELOG.md).

This is my first version. It looks at sales, profit, stock and a simple forecast for a made-up shop, using synthetic 2025 data.

![Dashboard preview](screenshots/dashboard_preview.png)

This screenshot shows the dashboard before the wrong note was replaced.

## Questions

- Which months, regions, and product categories drive revenue?
- How profitable is the business after discounts and unit costs?
- Which inventory items are at risk of stockout or overstock?
- Which products contribute most to total revenue?
- What is the next-month revenue forecast under a demand uplift scenario?

## Workbook Features

- A dashboard sheet with the main figures
- Native Excel charts for revenue, gross profit, region performance, and inventory status
- Transaction-level sales dataset
- SKU and warehouse-level inventory analysis
- Monthly sales and profitability summary
- ABC product contribution analysis
- Three-month moving average forecast model
- Scenario uplift assumption
- Conditional formatting for inventory risk
- Tables, filters and formulas

## Files

| File | Description |
|---|---|
| `Excel_Retail_Operations_Dashboard.xlsx` | Main Excel workbook |
| `data/sales_transactions_2025.csv` | Synthetic transaction-level sales data |
| `data/product_master.csv` | Product, category, cost, price, supplier, and reorder assumptions |
| `data/inventory_snapshot.csv` | SKU and warehouse-level inventory snapshot |
| `screenshots/dashboard_preview.png` | Dashboard preview for GitHub |
| `screenshots/monthly_summary_preview.png` | Monthly summary preview |
| `methodology.md` | Explanation of the analysis logic and model design |

## Key Metrics Included

- Total revenue
- Gross profit
- Gross margin %
- Units sold
- Revenue per order
- Average discount %
- Inventory value
- Days of cover
- Reorder and stockout risk flags
- Product revenue share
- Cumulative revenue contribution
- ABC class
- Scenario-based next-month revenue forecast

## Tools Used

- Microsoft Excel
- Excel formulas
- Structured tables
- Conditional formatting
- Native Excel charts
- CSV-based sample data

## How To Use

1. Download or open `Excel_Retail_Operations_Dashboard.xlsx`.
2. Start from the `Dashboard` sheet.
3. Review `Sales_Data` and `Inventory_Data` for the source data.
4. Change assumptions in the `Assumptions` sheet, especially the scenario demand uplift.
5. Check `Forecast_Model` to see how the forecast changes.
6. Use filters in the data sheets to explore specific regions, channels, categories, products, or warehouses.

## Data Privacy

All data in this project is synthetic and made up for this project. It does not contain real employer, customer, supplier, sales, or fundraising data.
